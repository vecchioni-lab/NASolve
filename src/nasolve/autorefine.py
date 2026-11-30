"""Quiet, guarded Phenix refinement with immutable checkpoint lineage."""

from __future__ import annotations

from collections import Counter
from contextlib import nullcontext
from itertools import combinations
import json
import math
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Mapping, Sequence

if TYPE_CHECKING:
    from .refinement_parameter_scope import ParameterScope

from .ligand_profiles import validate_model_phosphate_policy
from .phosphate import PhosphateError, requested_op3_sites
from .checkpoints import (
    CheckpointError,
    _inherited_paths_for_autorefine,
    append_checkpoint,
    inherited_paths,
    initialize_registry,
    read_registry,
    next_checkpoint_id,
    resolve_checkpoint,
)
from .model_assessment import file_sha256
from .run_context import artifact_reference, resolve_artifact_path

if TYPE_CHECKING:
    from .refinement_phosphate import PhosphateRequest
    from .refinement_mixed_autorefine import MixedRequest


class AutoRefineError(RuntimeError):
    """Raised when a guarded refinement cannot be prepared safely."""


@dataclass(frozen=True)
class ReflectionPlan:
    observation_labels: tuple[str, ...]
    free_r_label: str
    free_r_test_value: int
    anomalous: bool
    phase_labels: tuple[str, ...]
    phase_file: Path | None
    anomalous_fallback: bool
    fallback_is_error: bool
    resolution_limit: float | None


@dataclass(frozen=True)
class ReflectionSelectorPolicy:
    """Version-gated Phenix reflection-array selection behavior."""

    phenix_version: str
    mode: str

    @property
    def use_data_manager(self) -> bool:
        if self.mode == DATA_MANAGER_FILE_SCOPED:
            return True
        if self.mode == LEGACY_EXPLICIT:
            return False
        raise AutoRefineError(f"Unsupported reflection-selector mode: {self.mode}")


@dataclass(frozen=True)
class AutoRefineResult:
    status: str
    message: str
    exit_code: int
    run_directory: Path
    round_directory: Path
    checkpoint_id: str
    parent_checkpoint: str
    report_path: Path
    log_path: Path
    model_path: Path | None
    model_cif: Path | None
    reflection_cif: Path | None
    map_coefficients: Path | None
    statistics: dict[str, object]
    selected_as_current: bool


@dataclass(frozen=True)
class _VerifiedPhase:
    """An approved phase file and the identity verified before refinement."""

    path: Path
    sha256: str
    size: int
    identity: tuple[int, int, int, int, int]


ANOMALOUS_F_LABELS = ("F(+)", "SIGF(+)", "F(-)", "SIGF(-)")
MEAN_LABEL_SETS = (
    ("IMEAN", "SIGIMEAN"),
    ("F", "SIGF"),
    ("FP", "SIGFP"),
    ("I", "SIGI"),
)
HL_LABEL_SETS = (
    ("HLAM", "HLBM", "HLCM", "HLDM"),
    ("HLA", "HLB", "HLC", "HLD"),
    ("HL_A", "HL_B", "HL_C", "HL_D"),
)
FREE_R_LABELS = ("FreeR_flag", "R-free-flags", "FREE", "FreeR")
DATA_MANAGER_FILE_SCOPED = "data-manager-file-scoped"
LEGACY_EXPLICIT = "legacy-explicit"
_TERMINAL_GEOMETRY_REVIEW_SIGMA = 5.0
_PHOSPHATE_OXYGENS = ("O5'", "OP1", "OP2", "OP3")
_TERMINAL_P_ANGLES = {(left, "P", right) for left, right in combinations(_PHOSPHATE_OXYGENS, 2)}
_TERMINAL_GEOMETRY_TERMS = (
    _TERMINAL_P_ANGLES | {(oxygen, "P") for oxygen in _PHOSPHATE_OXYGENS} | {("C5'", "O5'", "P")}
)
_GEO_ATOM = re.compile(r'pdb="\s*([^"]+?)\s*"')
_PHENIX_VERSION = re.compile(
    r"(?:Phenix\s+)?(\d+)\.(\d+)(?:\.(\d+))?"
    r"(?:[-._][A-Za-z0-9][A-Za-z0-9._-]*)?",
    re.I,
)


def reflection_selector_policy(phenix_version: str) -> ReflectionSelectorPolicy:
    """Choose only a reflection-selector mode validated for this Phenix family."""
    if not isinstance(phenix_version, str):
        raise AutoRefineError(
            "Phenix version is missing; NASolve will not guess selector support"
        )
    normalized = phenix_version.strip()
    match = _PHENIX_VERSION.fullmatch(normalized)
    if match is None:
        raise AutoRefineError(
            f"Could not interpret Phenix version {phenix_version!r}; NASolve will not "
            "guess reflection-selector support"
        )
    family = (int(match.group(1)), int(match.group(2)))
    if family == (1, 20):
        mode = LEGACY_EXPLICIT
    elif family in {(2, 1), (2, 2)}:
        # Phenix 2.2 exposes the same file-scoped selector schema.
        # Parameter acceptance is still checked by each run's preflight.
        mode = DATA_MANAGER_FILE_SCOPED
    else:
        raise AutoRefineError(
            f"Phenix {normalized} has no supported NASolve reflection-selector policy; "
            "supported families are 1.20.x, 2.1.x and 2.2.x"
        )
    return ReflectionSelectorPolicy(normalized, mode)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _run_report(run: Path) -> dict[str, object]:
    try:
        report = json.loads((run / "report.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AutoRefineError(f"Could not read NASolve run report: {exc}") from exc
    if not isinstance(report, dict):
        raise AutoRefineError("NASolve run report is not a JSON object")
    if report.get("workflow") != "automr" or not isinstance(report.get("postmr"), Mapping):
        raise AutoRefineError("AutoRefine requires a completed NASolve PostMR run")
    return report


def _run_mtz_dump(
    path: Path,
    executable: Path,
    environment: Mapping[str, str] | None,
) -> str:
    try:
        completed = subprocess.run(
            [str(executable.expanduser().resolve()), str(path)],
            env=dict(environment) if environment is not None else None,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
            timeout=120,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AutoRefineError(f"Could not inspect reflection file {path}: {exc}") from exc
    if completed.returncode:
        raise AutoRefineError(f"phenix.mtz.dump failed for {path.name}")
    return completed.stdout


def _has_label(output: str, label: str) -> bool:
    return re.search(rf"(?<!\S){re.escape(label)}(?!\S)", output, re.I) is not None


def _first_label_set(output: str, candidates: Sequence[Sequence[str]]) -> tuple[str, ...] | None:
    for labels in candidates:
        if all(_has_label(output, label) for label in labels):
            return tuple(labels)
    return None


def _free_r_label(output: str) -> str:
    for label in FREE_R_LABELS:
        if _has_label(output, label):
            return label
    raise AutoRefineError(
        "Authoritative STARANISO reflections contain no recognized Free-R label; "
        "NASolve will not generate a new test set"
    )


def _resolution_limit(output: str) -> float | None:
    match = re.search(
        r"Resolution range:\s*([0-9]+(?:\.[0-9]+)?)\s+([0-9]+(?:\.[0-9]+)?)",
        output,
        re.I,
    )
    if match is None:
        return None
    return min(float(match.group(1)), float(match.group(2)))


def _anomalous_candidates(report: Mapping[str, object]) -> list[dict[str, object]]:
    postmr = report.get("postmr")
    anomalous = postmr.get("anomalous") if isinstance(postmr, Mapping) else None
    candidates = anomalous.get("candidates") if isinstance(anomalous, Mapping) else None
    if not isinstance(candidates, list):
        return []
    return [dict(candidate) for candidate in candidates if isinstance(candidate, Mapping)]


def build_reflection_plan(
    report: Mapping[str, object],
    observations: Path,
    mtz_dump_executable: Path,
    environment: Mapping[str, str] | None = None,
    phase_file: Path | None = None,
) -> ReflectionPlan:
    """Select observations without ever regenerating Free-R flags."""
    dump = _run_mtz_dump(observations, mtz_dump_executable, environment)
    free_r = _free_r_label(dump)
    candidates = _anomalous_candidates(report)
    anomalous_labels = _first_label_set(dump, (ANOMALOUS_F_LABELS,))
    mean_labels = _first_label_set(dump, MEAN_LABEL_SETS)
    if not candidates:
        if mean_labels is None:
            raise AutoRefineError("No supported mean observation labels were found")
        anomalous = False
        selected = mean_labels
        fallback = False
    elif anomalous_labels is not None:
        anomalous = True
        selected = anomalous_labels
        fallback = False
    else:
        if mean_labels is None:
            raise AutoRefineError(
                "PostMR found a heavy atom, but the STARANISO MTZ has neither a complete "
                "F(+)/F(-) quartet nor supported mean observations"
            )
        anomalous = False
        selected = mean_labels
        fallback = True

    phases: tuple[str, ...] = ()
    approved_autosol = False
    autosol = report.get("autosol")
    if isinstance(autosol, Mapping) and autosol.get("use_for_refinement") is True:
        approved_autosol = True
    if phase_file is not None:
        phase_dump = _run_mtz_dump(phase_file, mtz_dump_executable, environment)
        discovered = _first_label_set(phase_dump, HL_LABEL_SETS)
        if discovered is None:
            raise AutoRefineError(
                f"Approved phase file has no complete Hendrickson-Lattman quartet: {phase_file}"
            )
        phases = discovered
    return ReflectionPlan(
        observation_labels=selected,
        free_r_label=free_r,
        free_r_test_value=0,
        anomalous=anomalous,
        phase_labels=phases,
        phase_file=phase_file,
        anomalous_fallback=fallback,
        fallback_is_error=fallback and approved_autosol,
        resolution_limit=_resolution_limit(dump),
    )


def anomalous_selections(report: Mapping[str, object]) -> tuple[str, ...]:
    selections: list[str] = []
    for candidate in _anomalous_candidates(report):
        site = candidate.get("site")
        atom = candidate.get("atom_name")
        alternate = candidate.get("alternate")
        if not isinstance(site, str) or ":" not in site or not isinstance(atom, str):
            raise AutoRefineError("PostMR anomalous candidate is malformed")
        chain, residue = site.split(":", 1)
        if not chain or not residue or not atom:
            raise AutoRefineError("PostMR anomalous candidate has an empty selection field")
        selection = f"chain {chain} and resid {residue} and name {atom}"
        if isinstance(alternate, str) and alternate:
            selection += f" and altloc {alternate}"
        selections.append(selection)
    return tuple(selections)


def write_recipe_parameters(
    path: Path,
    *,
    selector_policy: ReflectionSelectorPolicy,
    observations: Path,
    reflection_plan: ReflectionPlan,
    macro_cycles: int,
    processor_count: int,
    anomalous_atom_selections: Sequence[str],
    real_space_sites: bool = True,
    adp_mode: str = "group",
    refine_occupancies: bool = True,
    anomalous_mode: str = "refine",
    refine_coordinates: bool = True,
    xyz_wxc_scale: float = 0.5,
    anomalous_groups: Mapping[str, Mapping[str, object]] | None = None,
    counted_protocol: str | None = None,
    counted_crystal: Mapping[str, object] | None = None,
    parameter_scope: ParameterScope | None = None,
    scope_model: bytes | None = None,
) -> tuple[str, ...]:
    """Write one recipe; optional exact parameter selections never widen defaults.

    The explicit scope is a serialization API only. Its caller must separately
    authenticate source/scattering/phase ancestry and observe actual native
    compiled selections and optimizer state throughout execution. No ordinary
    caller or CLI enables this option implicitly.
    """
    scoped = None
    if parameter_scope is not None or scope_model is not None:
        from .refinement_parameter_text import selection_text
        try:
            scoped = selection_text(parameter_scope, scope_model)
        except (TypeError, ValueError) as exc:
            raise AutoRefineError(str(exc)) from exc
        if not (
            counted_protocol is None and adp_mode == "group"
            and refine_coordinates is True and refine_occupancies is False
            and type(real_space_sites) is bool and real_space_sites == scoped.real_space
            and anomalous_mode in {"off", "fixed"}
        ):
            raise AutoRefineError(
                "Explicit parameter scope requires matching XYZ/real-space, group B, "
                "fixed occupancy/scattering choices and no counted control"
            )
    if counted_protocol is not None:
        from .refinement_counted import control_iteration_cap
        try:
            counted_cap = control_iteration_cap(counted_protocol)
        except ValueError as exc:
            raise AutoRefineError(str(exc)) from exc
    if macro_cycles < 1:
        raise AutoRefineError("AutoRefine requires at least one macrocycle")
    if adp_mode not in {"group", "individual", "none"}:
        raise AutoRefineError("ADP mode must be group, individual, or none")
    if anomalous_mode not in {"refine", "off", "fixed", "fdp-only"}:
        raise AutoRefineError("Anomalous mode must be refine, off, fixed, or fdp-only")
    if anomalous_mode in {"fixed", "fdp-only"}:
        if not reflection_plan.anomalous or not anomalous_atom_selections:
            raise AutoRefineError("Explicit scattering modes require anomalous observations and atom selections")
        if anomalous_groups is None or set(anomalous_groups) != set(anomalous_atom_selections):
            raise AutoRefineError("Explicit scattering values must match every anomalous selection")
        for group in anomalous_groups.values():
            if not isinstance(group, Mapping) or any(
                isinstance(group.get(key), bool)
                or not isinstance(group.get(key), (int, float))
                or not math.isfinite(group[key])
                for key in ("f_prime", "f_double_prime")
            ):
                raise AutoRefineError("Anomalous scattering values must be finite numbers")
            if group["f_double_prime"] < 0:
                raise AutoRefineError("Calculated f_double_prime must not be negative")
    elif anomalous_groups:
        raise AutoRefineError("Explicit scattering values require fixed or fdp-only mode")
    if real_space_sites and not refine_coordinates:
        raise AutoRefineError("Real-space coordinate refinement requires refine_coordinates")
    if (
        isinstance(xyz_wxc_scale, bool)
        or not isinstance(xyz_wxc_scale, (int, float))
        or not math.isfinite(xyz_wxc_scale)
        or xyz_wxc_scale <= 0
    ):
        raise AutoRefineError("X-ray/stereochemistry wxc_scale must be a positive finite number")
    strategies = ["individual_sites"] if refine_coordinates else []
    if real_space_sites:
        strategies.append("individual_sites_real_space")
    if adp_mode == "group":
        strategies.append("group_adp")
    elif adp_mode == "individual":
        strategies.append("individual_adp")
    if refine_occupancies:
        strategies.append("occupancies")
    if anomalous_atom_selections and anomalous_mode in {"refine", "fdp-only"}:
        strategies.append("group_anomalous")
    if not strategies:
        raise AutoRefineError("A refinement recipe must enable at least one strategy")

    observations = observations.expanduser().resolve()
    reflection_arrays: list[tuple[Path, list[str]]] = [
        (
            observations,
            [
                ",".join(reflection_plan.observation_labels),
                reflection_plan.free_r_label,
            ],
        )
    ]
    if reflection_plan.phase_labels:
        if reflection_plan.phase_file is None:
            raise AutoRefineError("Selected experimental phases have no reflection file")
        phase_file = reflection_plan.phase_file.expanduser().resolve()
        phase_labels = ",".join(reflection_plan.phase_labels)
        if phase_file == observations:
            reflection_arrays[0][1].append(phase_labels)
        else:
            reflection_arrays.append((phase_file, [phase_labels]))

    lines: list[str] = []
    if scoped is not None:
        lines.extend([
            "# Explicit parameter-scope SHA-256: " + scoped.scope_sha256,
            "# Source-model SHA-256: " + scoped.source_sha256,
            "# Selection text only; native binding/observation and ancestry remain required.",
        ])
    if selector_policy.use_data_manager:
        lines.append("data_manager {")
        for reflection_file, label_sets in reflection_arrays:
            escaped_file = str(reflection_file).replace("\\", "\\\\").replace('"', '\\"')
            lines.extend([
                "  miller_array {",
                f'    file = "{escaped_file}"',
            ])
            for labels in label_sets:
                escaped_labels = labels.replace("\\", "\\\\").replace('"', '\\"')
                lines.extend([
                    "    labels {",
                    f'      name = "{escaped_labels}"',
                    "    }",
                ])
            lines.append("  }")
        lines.extend(["}", ""])
    lines.extend([
        "refinement {",
        *([
            "  crystal_symmetry {",
            "    unit_cell = " + ",".join(format(v, '.17g') for v in counted_crystal['cell_parameters']),
            '    space_group = "' + counted_crystal['space_group'] + '"',
            "  }",
        ] if counted_crystal is not None else []),
        "  main {",
        f"    number_of_macro_cycles = {macro_cycles}",
        '    target = "ml"' if counted_protocol is not None else '    target = "auto"',
        "    scattering_table = n_gaussian",
        f"    nproc = {processor_count}",
        *([
            f"    max_number_of_iterations = {counted_cap}",
            "    random_seed = 1",
            "    bulk_solvent_and_scale = False",
            "    place_ions = False",
            "    update_ss = off",
            "    ias = False",
            "    apply_overall_isotropic_scale_to_adp = False",
            "    find_and_add_hydrogens = False",
        ] if counted_protocol is not None else []),
        *([
            "    apply_overall_isotropic_scale_to_adp = False",
            "    find_and_add_hydrogens = False",
        ] if scoped is not None else []),
        "  }",
        *([
            "  bulk_solvent_and_scale {",
            "    apply_back_trace = False",
            "  }",
        ] if scoped is not None else []),
        "  refine {",
        "    strategy = " + " ".join(f"*{strategy}" for strategy in strategies),
        "    sites {",
        "      individual = " + (json.dumps(scoped.xyz) if scoped is not None else "all"),
        "    }",
    ])
    if adp_mode == "group":
        lines.extend([
            "    adp {",
            "      group_adp_refinement_mode = " + (
                "group_selection" if scoped is not None else "one_adp_group_per_residue"),
            *(["      group = " + json.dumps(group) for group in scoped.groups]
              if scoped is not None else ["      group = all"]),
            "    }",
        ])
    elif adp_mode == "individual":
        lines.extend([
            "    adp {",
            "      individual {",
            "        isotropic = all",
            "      }",
            "    }",
        ])
    for selection in anomalous_atom_selections if anomalous_mode != "off" else ():
        escaped = selection.replace('"', '\\"')
        group = anomalous_groups[selection] if anomalous_groups else {}
        lines.extend([
            "    anomalous_scatterers {",
            "      group {",
            f'        selection = "{escaped}"',
            f"        f_prime = {group.get('f_prime', 0)}",
            f"        f_double_prime = {group.get('f_double_prime', 0)}",
            ("        refine = None" if scoped is not None and anomalous_mode == "fixed"
             else "        refine = f_prime *f_double_prime" if anomalous_mode == "fdp-only"
             else "        refine = *f_prime *f_double_prime"),
            "      }",
            "    }",
        ])
    lines.extend([
        "  }",
        "  target_weights {",
        f"    optimize_xyz_weight = {False if counted_protocol is not None else refine_coordinates}",
        f"    optimize_adp_weight = {adp_mode != 'none'}",
        f"    wxc_scale = {xyz_wxc_scale:g}",
        *([
            "    fix_wxc = 1.0",
            "    wc = 1.0",
            "    force_optimize_weights = False",
            "    shake_sites = False",
        ] if counted_protocol is not None else []),
        "  }",
        *([
            "  pdb_interpretation.sort_atoms = False",
            "  pdb_interpretation.restraints_library.cdl = False",
            "  pdb_interpretation.restraints_library.cdl_nucleotides.enable = False",
        ] if counted_protocol is not None else []),
        *(["  pdb_interpretation.sort_atoms = False"] if scoped is not None else []),
        "  output {",
        "    write_final_geo_file = True",
        "  }",
        "}",
        "",
    ])
    path.write_text("\n".join(lines), encoding="utf-8")
    return tuple(strategies)


def build_refine_command(
    executable: Path,
    model: Path,
    observations: Path,
    restraints: Sequence[Path],
    parameters: Path,
    plan: ReflectionPlan,
    *,
    counted_protocol: str | None = None,
) -> list[str]:
    command = [
        str(executable.expanduser().resolve()),
        str(observations),
        str(model),
        *(str(path) for path in restraints),
    ]
    if plan.phase_file is not None:
        command.append(str(plan.phase_file))
    command.extend([
        str(parameters),
        "--overwrite",
        f"xray_data.file_name={observations}",
        'xray_data.labels=' + ",".join(plan.observation_labels),
        f"xray_data.r_free_flags.file_name={observations}",
        f"xray_data.r_free_flags.label={plan.free_r_label}",
        f"xray_data.r_free_flags.test_flag_value={plan.free_r_test_value}",
        "xray_data.r_free_flags.generate=False",
        'main.target="ml"' if counted_protocol is not None else 'main.target="auto"',
        "ordered_solvent=False",
        "simulated_annealing=False",
        "output.prefix=refined",
        "output.write_model_cif_file=True",
        "output.write_reflection_cif_file=True",
        "output.export_final_f_model=True",
    ])
    if plan.phase_labels:
        command.append(f"experimental_phases.file_name={plan.phase_file}")
        command.append("experimental_phases.labels=" + ",".join(plan.phase_labels))
    if plan.anomalous:
        command.append("xray_data.force_anomalous_flag_to_be_equal_to=True")
    else:
        command.append("xray_data.force_anomalous_flag_to_be_equal_to=False")
    return command


_R_PAIR = re.compile(
    r"r[_ -]?work\s*[=:]\s*([0-9]*\.?[0-9]+).*?"
    r"r[_ -]?free\s*[=:]\s*([0-9]*\.?[0-9]+)",
    re.I,
)
_RECAP_R_PAIR = r"R-work[ \t]*=[ \t]*([0-9]+(?:\.[0-9]+)?),[ \t]*R-free[ \t]*=[ \t]*([0-9]+(?:\.[0-9]+)?)"
_NATIVE_R_RECAP = re.compile(
    rf"^[ \t]*Start[ \t]+{_RECAP_R_PAIR}[ \t]*\r?\n"
    rf"[ \t]*Final[ \t]+{_RECAP_R_PAIR}[ \t]*\r?$",
    re.I | re.M,
)
_BONDS_ANGLES = re.compile(
    r"bonds?\s*[=:]\s*([0-9]*\.?[0-9]+).*?"
    r"angles?\s*[=:]\s*([0-9]*\.?[0-9]+)",
    re.I,
)
_CLASHSCORE = re.compile(r"clashscore\s*[=:]\s*([0-9]*\.?[0-9]+)", re.I)
_ANOMALOUS_GROUP = re.compile(
    r'Anomalous scatterer group:\s*Selection:\s*"([^"]+)".*?'
    r"f_prime:\s*([-+0-9.eE]+)\s*f_double_prime:\s*([-+0-9.eE]+)",
    re.I | re.S,
)


def _final_anomalous_values(log_text: str) -> dict[str, float]:
    values: dict[str, float] = {}
    for match in _ANOMALOUS_GROUP.finditer(log_text):
        values[match.group(1)] = float(match.group(3))
    return values


def calculated_anomalous_groups(
    report: Mapping[str, object],
    refine_executable: Path,
    environment: Mapping[str, str] | None,
) -> dict[str, dict[str, object]]:
    """Obtain explicit Henke values using the recorded AutoSol wavelength."""
    autosol = report.get("autosol")
    wavelength = autosol.get("wavelength") if isinstance(autosol, Mapping) else None
    if (
        isinstance(wavelength, bool) or not isinstance(wavelength, (int, float))
        or not math.isfinite(wavelength) or wavelength <= 0
    ):
        raise AutoRefineError("No finite positive AutoSol wavelength is recorded for scattering calculation")
    selections = anomalous_selections(report)
    elements = {}
    for candidate, selection in zip(_anomalous_candidates(report), selections):
        site, atom, element = candidate.get("site"), candidate.get("atom_name"), candidate.get("element")
        if not isinstance(site, str) or ":" not in site or not isinstance(atom, str):
            continue
        if not isinstance(element, str) or re.fullmatch(r"[A-Za-z]{1,2}", element) is None:
            raise AutoRefineError(f"Unknown anomalous element at {site}")
        if selection in elements and elements[selection] != element.upper():
            raise AutoRefineError(f"Conflicting anomalous elements at {site}")
        elements[selection] = element.upper()
    if not selections or set(elements) != set(selections):
        raise AutoRefineError("Could not resolve every anomalous scattering selection")
    script = (
        "import json\nfrom cctbx.eltbx import henke\nvalues = {}\n"
        f"for element in {sorted(set(elements.values()))!r}:\n"
        f"    value = henke.table(element).at_angstrom({float(wavelength)!r})\n"
        "    values[element] = [value.fp(), value.fdp()]\n"
        "print('NASOLVE_SCATTERING_JSON:' + json.dumps(values))\n"
    )
    python = refine_executable.expanduser().resolve().parent / "phenix.python"
    try:
        completed = subprocess.run(
            [str(python), "-c", script],
            env=dict(environment) if environment is not None else None,
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            check=False, timeout=30,
        )
        matches = re.findall(r"^NASOLVE_SCATTERING_JSON:(\{.*\})$", completed.stdout, re.M)
        if completed.returncode or len(matches) != 1:
            raise ValueError("Phenix returned no unique scattering result")
        values = json.loads(matches[0])
        result = {}
        for selection, element in elements.items():
            pair = values.get(element) if isinstance(values, dict) else None
            if not isinstance(pair, list) or len(pair) != 2 or any(
                isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v)
                for v in pair
            ) or pair[1] < 0:
                raise ValueError(f"Invalid calculated scattering values for {element}")
            result[selection] = {
                "f_prime": pair[0], "f_double_prime": pair[1], "element": element,
                "wavelength": wavelength, "source": "cctbx-henke",
                "wavelength_source": "autosol.wavelength",
            }
        return result
    except (OSError, subprocess.TimeoutExpired, ValueError) as exc:
        raise AutoRefineError(f"Cannot calculate anomalous scattering: {exc}") from exc


def _henke_f_double_prime(
    refine_executable: Path,
    element: str,
    wavelength: float,
    environment: Mapping[str, str] | None,
) -> float | None:
    phenix_python = refine_executable.expanduser().resolve().parent / "phenix.python"
    if not phenix_python.is_file():
        return None
    script = (
        "from cctbx.eltbx import henke; "
        f"print(henke.table({element!r}).at_angstrom({wavelength!r}).fdp())"
    )
    try:
        completed = subprocess.run(
            [str(phenix_python), "-c", script],
            env=dict(environment) if environment is not None else None,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if completed.returncode:
        return None
    matches = re.findall(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?", completed.stdout)
    return float(matches[-1]) if matches else None


def anomalous_scatterer_diagnostics(
    log_text: str,
    model_path: Path | None,
    report: Mapping[str, object],
    refine_executable: Path,
    environment: Mapping[str, str] | None,
    resolution_limit: float | None,
    *,
    anomalous_mode: str = "refine",
    anomalous_groups: Mapping[str, Mapping[str, object]] | None = None,
) -> list[dict[str, object]]:
    """Compare refined anomalous strength with wavelength-calculated values."""
    if model_path is None or not model_path.is_file():
        return []
    autosol = report.get("autosol")
    wavelength_value = autosol.get("wavelength") if isinstance(autosol, Mapping) else None
    wavelength = float(wavelength_value) if isinstance(wavelength_value, (int, float)) else None
    refined_values = _final_anomalous_values(log_text)
    final_primes = {match.group(1): float(match.group(2)) for match in _ANOMALOUS_GROUP.finditer(log_text)}
    lines = model_path.read_text(encoding="utf-8", errors="replace").splitlines()
    results: list[dict[str, object]] = []
    for candidate in _anomalous_candidates(report):
        site = candidate.get("site")
        atom_name = candidate.get("atom_name")
        element_value = candidate.get("element")
        if not isinstance(site, str) or ":" not in site or not isinstance(atom_name, str):
            continue
        chain, residue = site.split(":", 1)
        selection = f"chain {chain} and resid {residue} and name {atom_name}"
        alternate = candidate.get("alternate")
        if isinstance(alternate, str) and alternate:
            selection += f" and altloc {alternate}"
        record = next(
            (
                line for line in lines
                if (identity := _record_identity(line)) is not None
                and identity[0] == chain and identity[1] == residue
                and line[12:16].strip() == atom_name
                and (not alternate or line[16:17].strip() == alternate)
            ),
            None,
        )
        if record is None:
            continue
        try:
            occupancy = float(record[54:60])
            b_factor = float(record[60:66])
        except ValueError:
            continue
        element = (
            str(element_value).strip().upper()
            if isinstance(element_value, str) and element_value.strip()
            else record[76:78].strip().upper()
        )
        final_value = refined_values.get(selection)
        refined = final_value if anomalous_mode in {"refine", "fdp-only"} else None
        final_prime = final_primes.get(selection)
        calculated = (
            _henke_f_double_prime(refine_executable, element, wavelength, environment)
            if wavelength is not None and element else None
        )
        attenuation = (
            math.exp(-b_factor / (4.0 * resolution_limit * resolution_limit))
            if resolution_limit is not None and resolution_limit > 0 else None
        )
        results.append({
            "site": site,
            "atom_name": atom_name,
            "element": element,
            "wavelength": wavelength,
            "resolution_limit": resolution_limit,
            "refined_f_double_prime": refined,
            "refined_f_prime": final_prime if anomalous_mode == "refine" else None,
            "final_f_double_prime": final_value,
            "final_f_prime": final_prime,
            "parameter_mode": anomalous_mode,
            "input_scattering": dict(anomalous_groups.get(selection, {})) if anomalous_groups else None,
            "calculated_f_double_prime": calculated,
            "model_occupancy": occupancy,
            "b_factor": b_factor,
            "calculated_f_double_prime_at_occupancy": (
                calculated * occupancy if calculated is not None else None
            ),
            "refined_f_double_prime_at_occupancy": (
                refined * occupancy if refined is not None else None
            ),
            "apparent_anomalous_occupancy": (
                refined * occupancy / calculated
                if refined is not None and calculated not in {None, 0.0} else None
            ),
            "b_attenuation_at_resolution_limit": attenuation,
            "calculated_contribution_at_resolution_limit": (
                calculated * occupancy * attenuation
                if calculated is not None and attenuation is not None else None
            ),
            "refined_contribution_at_resolution_limit": (
                refined * occupancy * attenuation
                if refined is not None and attenuation is not None else None
            ),
        })
    return results


def audit_terminal_phosphate_geometry(
    geometry_file: Path | None,
    sites: Sequence[str],
    *,
    sigma_threshold: float = _TERMINAL_GEOMETRY_REVIEW_SIGMA,
) -> dict[str, object]:
    """Audit declared 5'-terminal phosphates against Phenix's own final restraints.

    No ideal values are encoded here. The final .geo file supplies ideal, model,
    and sigma values. A future 3'-phosphate implementation can reuse the same
    normalized-deviation gate with its own restraint-block selector.
    """
    if (
        isinstance(sigma_threshold, bool)
        or not isinstance(sigma_threshold, (int, float))
        or not math.isfinite(sigma_threshold)
        or sigma_threshold <= 0
    ):
        raise AutoRefineError("Terminal-geometry sigma threshold must be positive and finite")

    requested = tuple(sites)
    if not requested:
        return {
            "status": "NOT_REQUESTED",
            "requires_review": False,
            "sigma_threshold": float(sigma_threshold),
            "sites": [],
        }

    if geometry_file is None or not geometry_file.is_file():
        return {
            "status": "REVIEW",
            "requires_review": True,
            "reason": "final-geometry-file-missing",
            "sigma_threshold": float(sigma_threshold),
            "sites": [
                {
                    "site": site,
                    "restraint_count": 0,
                    "expected_restraint_count": len(_TERMINAL_GEOMETRY_TERMS),
                    "max_sigma_deviation": None,
                    "severe_restraints": [],
                    "restraints": [],
                }
                for site in requested
            ],
        }

    lines = geometry_file.read_text(encoding="utf-8", errors="replace").splitlines()
    aliases = {"O1P": "OP1", "O2P": "OP2", "O3P": "OP3"}
    rows_by_site: dict[str, list[dict[str, object]]] = {site: [] for site in requested}
    for start, line in enumerate(lines):
        if not line.startswith(("bond ", "angle ")):
            continue
        kind = line.split(None, 1)[0]
        atom_count = 2 if kind == "bond" else 3
        value_line = start + atom_count + 1
        if value_line >= len(lines):
            continue
        # Each Phenix row has one label per atom followed by its own header
        # and numbers. The next section may begin with a dihedral or a plane.
        labels = [_GEO_ATOM.search(label) for label in lines[start:start + atom_count]]
        if not all(labels):
            continue
        fields = [label[1].split() for label in labels]
        if any(len(atom) < 4 for atom in fields):
            continue
        site = ":".join(fields[0][-2:])
        if site not in rows_by_site or any(atom[-2:] != fields[0][-2:] for atom in fields[1:]):
            continue
        names = tuple(aliases.get(atom[0], atom[0]) for atom in fields)
        if min(names, names[::-1]) not in _TERMINAL_GEOMETRY_TERMS:
            continue

        columns = lines[value_line - 1].split()
        values = lines[value_line].split()
        if len(columns) != len(values) or len(set(columns)) != len(columns):
            continue
        printed = dict(zip(columns, values))
        if printed.get("sym.op.", "x,y,z") != "x,y,z":
            continue
        try:
            ideal, model, delta, sigma = (float(printed[key]) for key in ("ideal", "model", "delta", "sigma"))
        except (KeyError, ValueError):
            continue
        if sigma <= 0 or not all(math.isfinite(v) for v in (ideal, model, delta, sigma)):
            continue
        sigma_deviation = abs(delta) / sigma
        rows_by_site[site].append({
            "kind": kind, "atoms": list(names), "ideal": ideal, "model": model,
            "delta": delta, "sigma": sigma, "sigma_deviation": sigma_deviation,
            "severe": sigma_deviation >= sigma_threshold,
        })

    site_reports: list[dict[str, object]] = []
    requires_review = False

    for site in requested:
        restraints = rows_by_site[site]
        severe = [row for row in restraints if row["severe"] is True]
        identities = Counter(min(tuple(row["atoms"]), tuple(reversed(row["atoms"]))) for row in restraints)
        missing = sorted(_TERMINAL_GEOMETRY_TERMS - identities.keys())
        duplicated = sorted(names for names, count in identities.items() if count > 1)
        complete = not missing and not duplicated
        maximum = max(
            (float(row["sigma_deviation"]) for row in restraints),
            default=None,
        )
        site_review = (not complete) or bool(severe)
        requires_review = requires_review or site_review
        site_reports.append({
            "site": site,
            "restraint_count": len(restraints),
            "expected_restraint_count": len(_TERMINAL_GEOMETRY_TERMS),
            "max_sigma_deviation": maximum,
            "severe_restraints": severe,
            "restraints": restraints,
            **({"missing_restraints": [list(names) for names in missing]} if missing else {}),
            **({"duplicate_restraints": [list(names) for names in duplicated]} if duplicated else {}),
            "requires_review": site_review,
        })

    return {
        "status": "REVIEW" if requires_review else "PASS",
        "requires_review": requires_review,
        "sigma_threshold": float(sigma_threshold),
        "geometry_file": str(geometry_file),
        "sites": site_reports,
    }


def write_terminal_phosphate_protection(
    audit: Mapping[str, object],
    destination: Path,
    *,
    sigma: float = 1.0,
    protect_sites: Sequence[str] | None = None,
    ideal_source: str = "source-checkpoint-final-phenix-geometry-audit",
) -> dict[str, object]:
    """Write local action=change restraints from Phenix's audited native ideals."""
    if (
        isinstance(sigma, bool)
        or not isinstance(sigma, (int, float))
        or not math.isfinite(sigma)
        or sigma <= 0
    ):
        raise AutoRefineError(
            "Terminal-geometry protection sigma must be positive and finite"
        )

    if not isinstance(ideal_source, str) or not ideal_source.strip():
        raise AutoRefineError(
            "Terminal-geometry protection ideal source must be a non-empty string"
        )
    ideal_source = ideal_source.strip()

    site_records = audit.get("sites")
    if not isinstance(site_records, list):
        raise AutoRefineError("Terminal-geometry audit has no site records")

    requested_sites: tuple[str, ...] | None = None
    if protect_sites is not None:
        requested_sites = tuple(protect_sites)
        if (
            not requested_sites
            or any(not isinstance(site, str) or ":" not in site for site in requested_sites)
            or len(set(requested_sites)) != len(requested_sites)
        ):
            raise AutoRefineError(
                "Explicit terminal-phosphate protection sites must be unique chain:resid values"
            )

    lines = ["refinement.geometry_restraints.edits {"]
    protected_sites: list[str] = []
    angle_count = 0
    allowed = {"P", "OP1", "OP2", "OP3", "O5'"}

    for item in site_records:
        if not isinstance(item, Mapping):
            continue

        site = item.get("site")
        if requested_sites is None:
            if item.get("requires_review") is not True:
                continue
        elif site not in requested_sites:
            continue
        restraints = item.get("restraints")
        if (
            not isinstance(site, str)
            or ":" not in site
            or not isinstance(restraints, list)
        ):
            raise AutoRefineError("Malformed terminal-geometry site record")

        chain, resid = site.split(":", 1)
        angles: list[tuple[tuple[str, str, str], float]] = []

        for row in restraints:
            if not isinstance(row, Mapping) or row.get("kind") != "angle":
                continue

            atoms = row.get("atoms")
            ideal = row.get("ideal")

            if (
                not isinstance(atoms, list)
                or len(atoms) != 3
                or not all(isinstance(atom, str) for atom in atoms)
            ):
                continue

            # Protect only the six P-centered internal phosphate angles.
            if atoms[1] != "P":
                continue

            atom_tuple = (atoms[0], atoms[1], atoms[2])
            if (
                any(atom not in allowed for atom in atom_tuple)
                or isinstance(ideal, bool)
                or not isinstance(ideal, (int, float))
                or not math.isfinite(ideal)
            ):
                raise AutoRefineError(
                    f"Malformed native terminal-phosphate angle at {site}"
                )

            angles.append((atom_tuple, float(ideal)))

        unique = {min(atoms, atoms[::-1]) for atoms, unused in angles}
        if len(angles) != len(_TERMINAL_P_ANGLES) or unique != _TERMINAL_P_ANGLES:
            raise AutoRefineError(
                f"Terminal phosphate {site}: expected six native P-centered "
                f"angles, found {len(angles)}"
            )

        protected_sites.append(site)

        for atoms, ideal in angles:
            lines.extend([
                "  angle {",
                "    action = *change",
                f"    atom_selection_1 = chain {chain} and resid {resid} and name {atoms[0]}",
                f"    atom_selection_2 = chain {chain} and resid {resid} and name {atoms[1]}",
                f"    atom_selection_3 = chain {chain} and resid {resid} and name {atoms[2]}",
                f"    angle_ideal = {ideal:.6g}",
                f"    sigma = {float(sigma):.6g}",
                "  }",
            ])
            angle_count += 1

    if not protected_sites:
        raise AutoRefineError(
            "Terminal-geometry trigger contains no protectable phosphate site"
        )
    if requested_sites is not None and set(protected_sites) != set(requested_sites):
        missing = sorted(set(requested_sites) - set(protected_sites))
        raise AutoRefineError(
            "Terminal-phosphate protection audit is incomplete for: "
            + ", ".join(missing)
        )

    lines.extend(["}", ""])
    destination.write_text("\n".join(lines), encoding="utf-8")

    return {
        "schema_version": 1,
        "kind": "terminal-phosphate-protection",
        "path": str(destination),
        "sites": protected_sites,
        "angle_count": angle_count,
        "sigma": float(sigma),
        "ideal_source": ideal_source,
        "mechanism": "phenix-action-change",
    }


def _validate_terminal_geometry_protection(
    value: object,
    *,
    require_path: bool,
) -> dict[str, object] | None:
    """Validate semantic terminal-phosphate protection provenance."""
    if value is None:
        return None
    if not isinstance(value, Mapping):
        raise AutoRefineError("Terminal-geometry protection provenance is malformed")

    record = dict(value)
    if record.get("schema_version") != 1:
        raise AutoRefineError("Unsupported terminal-geometry protection schema")
    if record.get("kind") != "terminal-phosphate-protection":
        raise AutoRefineError("Terminal-geometry protection kind is malformed")

    sites = record.get("sites")
    if (
        not isinstance(sites, list)
        or not sites
        or any(not isinstance(site, str) or ":" not in site for site in sites)
        or len(set(sites)) != len(sites)
    ):
        raise AutoRefineError(
            "Terminal-geometry protection sites must be unique chain:resid values"
        )

    angle_count = record.get("angle_count")
    if (
        isinstance(angle_count, bool)
        or not isinstance(angle_count, int)
        or angle_count != 6 * len(sites)
    ):
        raise AutoRefineError(
            "Terminal-geometry protection must record six P-centered angles per site"
        )

    sigma = record.get("sigma")
    if (
        isinstance(sigma, bool)
        or not isinstance(sigma, (int, float))
        or not math.isfinite(sigma)
        or sigma <= 0
    ):
        raise AutoRefineError(
            "Terminal-geometry protection sigma must be positive and finite"
        )

    if record.get("mechanism") != "phenix-action-change":
        raise AutoRefineError("Terminal-geometry protection mechanism is malformed")

    ideal_source = record.get("ideal_source")
    if not isinstance(ideal_source, str) or not ideal_source.strip():
        raise AutoRefineError(
            "Terminal-geometry protection ideal source must be a non-empty string"
        )

    if require_path:
        path = record.get("path")
        if not isinstance(path, str) or not path:
            raise AutoRefineError(
                "Terminal-geometry protection has no restraint artifact path"
            )
    else:
        restraint = record.get("restraint")
        if not isinstance(restraint, Mapping):
            raise AutoRefineError(
                "Inherited terminal-geometry protection has no restraint artifact"
            )

    return record


def _reported_geometry(log_text: str) -> tuple[float | None, float | None]:
    """Read native summaries, not initial-only blocks or weight-search candidates."""
    observations = [
        (match.start(), (float(match[1]), float(match[2])))
        for match in _BONDS_ANGLES.finditer(log_text)
    ]
    header = "stage r-work r-free bonds angles b_min b_max b_ave n_water shift".split()
    in_table = False
    offset = 0
    for line in log_text.splitlines(keepends=True):
        position = offset
        offset += len(line)
        if line.split() == header:
            in_table = True
            continue
        if not in_table:
            continue
        stage, separator, fields = line.strip().partition(":")
        if not separator or not re.fullmatch(r"(?:[0-9]+(?:_[a-z_][a-z0-9_]*)?|end)", stage.strip()):
            in_table = False
            continue
        values = fields.split()
        if stage.strip() != "end":
            continue
        in_table = False
        if len(values) != len(header) - 1:
            continue
        try:
            numbers = [float(value) for value in values]
        except ValueError:
            continue
        bond, angle = numbers[2:4]
        if all(math.isfinite(value) for value in numbers) and bond >= 0 and angle >= 0:
            observations.append((position, (bond, angle)))
    return max(observations, key=lambda item: item[0])[1] if observations else (None, None)


def _weight_table(lines: list[str], start: int) -> list[list[str]]:
    if lines[start+1:start+2] != ["work free delta bonds angl"]:
        return []
    rows = []
    for line in lines[start+2:]:
        if not line:
            break
        fields = line.split()
        if len(fields) != 10:
            return []
        try:
            for index, token in enumerate(fields):
                if 3 <= index <= 8 and token in {"-", "none"}:
                    continue
                if not math.isfinite(float(token)):
                    return []
            if float(fields[-1]) < 0:
                return []
        except ValueError:
            return []
        rows.append(fields)
    return rows


_PRINTED_REFINEMENT_SECTION = re.compile(r"(?m)^[ \t]*={3,}[ \t]+([^=\r\n]+?)[ \t]+={3,}[ \t]*\r?$")


def _reported_diffraction_targets(log_text: str) -> list[dict[str, object]]:
    """Read the target announcement within each named Phenix macrocycle."""
    if "using refinement target" not in log_text:
        return []
    cycles = re.split(r"(?m)^[ \t]*\*{3,}[ \t]+REFINEMENT MACRO_CYCLE\b([^*\r\n]*)\*{3,}[ \t]*\r?$", log_text)
    reported = []
    for banner, body in zip(cycles[1::2], cycles[2::2]):
        numbers = re.fullmatch(r"([1-9][0-9]*)[ \t]+OF[ \t]+([1-9][0-9]*)", banner.strip())
        if not numbers:
            continue
        try:
            cycle, total = map(int, numbers.groups())
        except ValueError:
            continue
        if cycle > total:
            continue
        body = re.split(r"(?m)^[ \t]*Job complete[ \t]*\r?$", body, maxsplit=1)[0]
        sections = _PRINTED_REFINEMENT_SECTION.split(body)
        announcements = [
            part for title, part in zip(sections[1::2], sections[2::2]) if title == "Set refinement target"
        ]
        if len(announcements) != 1:
            continue
        lines = [line.strip() for line in announcements[0].splitlines()]
        lines = [line for line in lines if line.startswith("using refinement target")]
        if len(lines) == 1:
            target = re.fullmatch(r"using refinement target[ \t]+([A-Za-z0-9_][A-Za-z0-9_.-]*)", lines[0])
            if target:
                reported.append({"macro_cycle": cycle, "total_cycles": total, "target": target[1]})
    return reported


def _reported_coordinate_weights(log_text: str) -> list[dict[str, object]]:
    """Read the chosen XYZ weight at printed precision, without recreating Phenix's selector."""
    heading = "XYZ individual (reciprocal space)"
    if heading not in log_text:
        return []
    sections = _PRINTED_REFINEMENT_SECTION.split(log_text)
    steps = []
    for title, body in zip(sections[1::2], sections[2::2]):
        if title != heading:
            continue
        lines = [" ".join(line.split()) for line in body.splitlines()]
        starts = [i for i, line in enumerate(lines) if line == "R-FACTORS RMSD CLASH RAMA ROTA CBET WEIGHT"]
        choices = [i for i, line in enumerate(lines) if line == "Best weight:"]
        step = {"step": len(steps)+1, "source": "unreported", "trial_count": None, "weight": None}
        steps.append(step)
        if not starts:
            continue
        trials = _weight_table(lines, starts[0])
        if len(starts) == 2 and len(choices) == 1 and starts[0] < choices[0] < starts[1]:
            chosen = _weight_table(lines, starts[1])
            if len(chosen) == 1 and chosen[0] in trials:
                step.update(source="best_weight", trial_count=len(trials), weight=float(chosen[0][-1]))
        elif len(starts) == 1 and len(trials) == 1 and not choices:
            # An interrupted multi-trial table can end immediately after its first row.
            if any(line.startswith("Number of minimizer iterations:") for line in lines[starts[0]+2:]):
                step.update(source="single_trial", trial_count=1, weight=float(trials[0][-1]))
    return steps


def parse_refinement_statistics(log_text: str, model_text: str = "") -> dict[str, object]:
    recaps = list(_NATIVE_R_RECAP.finditer(log_text))
    recap = recaps[0] if len(recaps) == 1 and not _R_PAIR.search(log_text, recaps[0].end()) else None
    history = log_text[:recap.start()] if recap else log_text
    pairs = [(float(a), float(b)) for a, b in _R_PAIR.findall(history)]
    if recap:
        # Phenix reports its scaled start again after the last cycle.
        initial_work, initial_free, final_work, final_free = map(float, recap.groups())
        if not pairs:
            pairs.append((initial_work, initial_free))
        pairs.append((final_work, final_free))
    else:
        initial_work, initial_free = pairs[0] if pairs else (None, None)
    # Logs repeat some summaries; preserve changes while collapsing immediate duplicates.
    series: list[dict[str, float | int]] = []
    for work, free in pairs:
        if series and series[-1]["r_work"] == work and series[-1]["r_free"] == free:
            continue
        series.append({"index": len(series), "r_work": work, "r_free": free})
    clash_values = [float(value) for value in _CLASHSCORE.findall(log_text + "\n" + model_text)]
    final = series[-1] if series else None
    final_geometry = _reported_geometry(log_text)
    diagnostics: list[str] = []
    for line in log_text.splitlines():
        stripped = line.strip()
        if re.match(r"^(?:WARNING\b|ERROR\b|Sorry\b|FATAL\b)", stripped, re.I):
            if stripped not in diagnostics:
                diagnostics.append(stripped)
    statistics = {
        "initial_r_work": initial_work,
        "initial_r_free": initial_free,
        "r_work": final["r_work"] if final else None,
        "r_free": final["r_free"] if final else None,
        "r_free_minus_r_work": (
            round(float(final["r_free"]) - float(final["r_work"]), 6)
            if final else None
        ),
        "bond_rmsd": final_geometry[0],
        "angle_rmsd": final_geometry[1],
        "clashscore": clash_values[-1] if clash_values else None,
        "cycle_series": series,
        "diagnostics": diagnostics,
    }
    coordinate_weights = _reported_coordinate_weights(log_text)
    if coordinate_weights:
        statistics["coordinate_weight_steps"] = coordinate_weights
    diffraction_targets = _reported_diffraction_targets(history)
    if diffraction_targets:
        statistics["diffraction_target_steps"] = diffraction_targets
    return statistics


def _write_metrics_tsv(path: Path, statistics: Mapping[str, object]) -> None:
    series = statistics.get("cycle_series")
    lines = ["index\tr_work\tr_free"]
    if isinstance(series, list):
        for item in series:
            if isinstance(item, Mapping):
                lines.append(f"{item.get('index')}\t{item.get('r_work')}\t{item.get('r_free')}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _discover_output(round_directory: Path, pattern: str) -> Path | None:
    candidates = sorted(
        (path.resolve() for path in round_directory.glob(pattern) if path.is_file()),
        key=lambda path: (path.stat().st_mtime_ns, path.name),
    )
    return candidates[-1] if candidates else None


def _discover_filtered_output(
    round_directory: Path,
    pattern: str,
    *,
    include: Callable[[Path], bool],
) -> Path | None:
    candidates = sorted(
        (
            path.resolve()
            for path in round_directory.glob(pattern)
            if path.is_file() and include(path)
        ),
        key=lambda path: (path.stat().st_mtime_ns, path.name),
    )
    return candidates[-1] if candidates else None


def _record_identity(line: str) -> tuple[str, str, str, str] | None:
    if line[0:6].strip().upper() not in {"ATOM", "HETATM"} or len(line) < 27:
        return None
    return (
        line[21:22].strip(),
        line[22:26].strip(),
        line[26:27].strip(),
        line[17:20].strip(),
    )


def validate_refined_model(
    path: Path, report: Mapping[str, object], *, run: Path | None = None, run_directory: Path | None = None,
) -> dict[str, object]:
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        raise AutoRefineError(f"Could not inspect refined model {path}: {exc}") from exc
    records = [line for line in lines if _record_identity(line) is not None]
    if not records:
        raise AutoRefineError("Refined model contains no coordinate records")
    postmr = report.get("postmr")
    actions = postmr.get("mutation_actions") if isinstance(postmr, Mapping) else None
    missing: list[str] = []
    if isinstance(actions, list):
        for action in actions:
            if not isinstance(action, Mapping):
                continue
            site, expected = action.get("site"), action.get("after")
            if not isinstance(site, str) or ":" not in site or not isinstance(expected, str):
                continue
            chain, residue = site.split(":", 1)
            if not any(
                (identity := _record_identity(line)) is not None
                and identity[0] == chain and identity[1] == residue and identity[3] == expected
                for line in records
            ):
                missing.append(f"{site} {expected}")
    for candidate in _anomalous_candidates(report):
        site, atom = candidate.get("site"), candidate.get("atom_name")
        if not isinstance(site, str) or ":" not in site or not isinstance(atom, str):
            continue
        chain, residue = site.split(":", 1)
        if not any(
            (identity := _record_identity(line)) is not None
            and identity[0] == chain and identity[1] == residue
            and line[12:16].strip() == atom
            for line in records
        ):
            missing.append(f"{site} atom {atom}")
    if missing:
        raise AutoRefineError(
            "Refined model is not checkpoint-compatible; missing " + ", ".join(missing)
        )
    try:
        phosphate_audit = validate_model_phosphate_policy(path, report, run=run, run_directory=run_directory)
    except PhosphateError as exc:
        raise AutoRefineError(f"Refined model phosphate validation failed: {exc}") from exc
    return {"validated": True, "coordinate_record_count": len(records), "required_items": missing,
            "phosphate_policy": phosphate_audit}


def _file_reference(path: Path, run: Path) -> dict[str, object]:
    return {
        **artifact_reference(path, run),
        "sha256": file_sha256(path),
        "size": path.stat().st_size,
    }


def _cached_file_referencer(
    run: Path,
) -> Callable[[Path], dict[str, object]]:
    """Build artifact references while hashing each resolved file only once."""
    cache: dict[Path, dict[str, object]] = {}

    def reference(path: Path) -> dict[str, object]:
        resolved = path.expanduser().resolve()
        if resolved not in cache:
            cache[resolved] = _file_reference(resolved, run)
        # Callers may annotate a reference; never expose the cached dictionary.
        return dict(cache[resolved])

    return reference


def _file_identity(path: Path) -> tuple[int, int, int, int, int]:
    status = path.stat()
    return (
        status.st_dev,
        status.st_ino,
        status.st_size,
        status.st_mtime_ns,
        status.st_ctime_ns,
    )


def _verify_phase_file(
    path: Path,
    expected_sha256: object,
    *,
    mismatch_message: str,
) -> _VerifiedPhase:
    try:
        identity_before = _file_identity(path)
        actual_sha256 = file_sha256(path)
        identity_after = _file_identity(path)
    except OSError as exc:
        raise AutoRefineError(f"Could not verify approved phase data {path}: {exc}") from exc
    if identity_before != identity_after:
        raise AutoRefineError(
            f"Approved phase data changed while it was being verified: {path}"
        )
    if (
        isinstance(expected_sha256, str)
        and actual_sha256 != expected_sha256.casefold()
    ):
        raise AutoRefineError(mismatch_message)
    return _VerifiedPhase(
        path=path,
        sha256=actual_sha256,
        size=identity_after[2],
        identity=identity_after,
    )


def _require_unchanged_phase(phase: _VerifiedPhase) -> None:
    try:
        identity = _file_identity(phase.path)
    except OSError as exc:
        raise AutoRefineError(
            f"Approved phase data disappeared while Phenix was running: {phase.path}"
        ) from exc
    if identity != phase.identity:
        raise AutoRefineError(
            f"Approved phase data changed while Phenix was running: {phase.path}"
        )


def _effective_phase(
    report: Mapping[str, object], inherited: Mapping[str, object], run: Path
) -> _VerifiedPhase | None:
    from .autosol_reference import validate_result_reference
    try:
        validate_result_reference(run, report)
    except (OSError, ValueError, RuntimeError) as exc:
        raise AutoRefineError(str(exc)) from exc
    inherited_phase = inherited.get("phases")
    if isinstance(inherited_phase, Path) and inherited_phase.is_file():
        metadata = inherited.get("phase_metadata")
        expected = metadata.get("sha256") if isinstance(metadata, Mapping) else None
        return _verify_phase_file(
            inherited_phase,
            expected,
            mismatch_message=(
                f"Checkpoint phase data changed after it was frozen: {inherited_phase}"
            ),
        )
    autosol = report.get("autosol")
    outputs = autosol.get("outputs") if isinstance(autosol, Mapping) else None
    value = outputs.get("refinement_data") if isinstance(outputs, Mapping) else None
    if (
        isinstance(autosol, Mapping)
        and autosol.get("use_for_refinement") is True
    ):
        resolved = resolve_artifact_path(value, run)
        if resolved is None:
            raise AutoRefineError(
                "Approved AutoSol phase data is missing or failed checksum validation"
            )
        expected = outputs.get("refinement_data_sha256")
        embedded_expected = value.get("sha256") if isinstance(value, Mapping) else None
        if expected is None:
            expected = embedded_expected
        elif (
            isinstance(expected, str)
            and isinstance(embedded_expected, str)
            and expected.casefold() != embedded_expected.casefold()
        ):
            raise AutoRefineError("Approved AutoSol phase checksums disagree")
        if expected is not None and (
            not isinstance(expected, str)
            or re.fullmatch(r"[0-9a-fA-F]{64}", expected) is None
        ):
            raise AutoRefineError("Approved AutoSol phase checksum is malformed")
        return _verify_phase_file(
            resolved,
            expected,
            mismatch_message=(
                "Approved AutoSol phase data failed checksum validation"
            ),
        )
    return None


def _prepare_terminal_phosphate_protection(
    model: Path,
    restraints: Sequence[Path],
    refine_executable: Path,
    environment: Mapping[str, str] | None,
    sites: Sequence[str],
) -> dict[str, object]:
    """Harvest Phenix terminal-phosphate ideals before creating a refine round."""
    requested = tuple(sites)
    if not requested:
        raise AutoRefineError(
            "Pre-refinement terminal protection requires at least one declared site"
        )

    refine_path = Path(refine_executable).expanduser()
    candidates = [
        refine_path.parent / "phenix.pdb_interpretation",
        refine_path.resolve().parent / "phenix.pdb_interpretation",
    ]
    interpreter = next(
        (candidate for candidate in dict.fromkeys(candidates) if candidate.is_file()),
        None,
    )
    if interpreter is None:
        raise AutoRefineError(
            "Declared terminal phosphate requires proactive protection, but "
            "phenix.pdb_interpretation was not found beside phenix.refine"
        )

    with tempfile.TemporaryDirectory(
        prefix="nasolve-terminal-geometry-"
    ) as directory:
        work = Path(directory)
        command = [
            str(interpreter),
            str(model),
            *(str(path) for path in restraints),
            "write_geo=True",
        ]
        try:
            completed = subprocess.run(
                command,
                cwd=work,
                env=dict(environment) if environment is not None else None,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                check=False,
            )
        except OSError as exc:
            raise AutoRefineError(
                f"Could not launch phenix.pdb_interpretation for terminal "
                f"protection: {exc}"
            ) from exc

        log_text = completed.stdout
        if completed.returncode:
            tail = "\n".join(log_text.splitlines()[-10:])
            detail = f"\n{tail}" if tail else ""
            raise AutoRefineError(
                "phenix.pdb_interpretation failed while preparing proactive "
                f"terminal-phosphate protection with status "
                f"{completed.returncode}{detail}"
            )

        geometry_files = sorted(
            path.resolve() for path in work.glob("*.geo") if path.is_file()
        )
        if len(geometry_files) != 1:
            raise AutoRefineError(
                "phenix.pdb_interpretation did not produce exactly one .geo "
                f"file for proactive terminal-phosphate protection; found "
                f"{len(geometry_files)}"
            )

        geometry_file = geometry_files[0]
        audit = audit_terminal_phosphate_geometry(
            geometry_file,
            requested,
        )
        site_records = audit.get("sites")
        if not isinstance(site_records, list):
            raise AutoRefineError(
                "Pre-refinement terminal-geometry audit has no site records"
            )
        incomplete = [
            str(item.get("site"))
            for item in site_records
            if not isinstance(item, Mapping)
            or item.get("restraint_count") != 11
        ]
        if incomplete:
            raise AutoRefineError(
                "Phenix pre-refinement geometry is incomplete for declared "
                "terminal phosphate site(s): " + ", ".join(incomplete)
            )

        protection_file = work / "terminal_phosphate_protection.phil"
        record = write_terminal_phosphate_protection(
            audit,
            protection_file,
            protect_sites=requested,
            ideal_source=(
                "pre-refinement-phenix.pdb_interpretation-geometry"
            ),
        )

        return {
            "geometry_text": geometry_file.read_text(
                encoding="utf-8", errors="replace"
            ),
            "log_text": log_text,
            "protection_text": protection_file.read_text(encoding="utf-8"),
            "record": {
                key: value for key, value in record.items() if key != "path"
            },
        }


def _update_run_report(run: Path, round_payload: Mapping[str, object]) -> None:
    report = _run_report(run)
    history = report.setdefault("autorefine_history", [])
    if not isinstance(history, list):
        raise AutoRefineError("Run report has malformed AutoRefine history")
    history.append(dict(round_payload))
    report["stage"] = "autorefine"
    report["status"] = round_payload["status"]
    report["message"] = round_payload["message"]
    report["updated_utc"] = round_payload["created_utc"]
    report["autorefine"] = dict(round_payload)
    _write_json(run / "report.json", report)


def _allocate_round(run: Path, registry: Mapping[str, object], *, skip_existing: bool = False):
    """Reserve an immutable ordinary round; explicit mixed retries may skip attempts."""
    checkpoint_id = next_checkpoint_id(registry, "refine")
    number = int(checkpoint_id.rsplit("-", 1)[1])
    while True:
        directory = run / "AutoRefine" / f"round_{number:03d}"
        try:
            directory.mkdir(parents=True)
        except FileExistsError as exc:
            if skip_existing:
                number += 1
                continue
            raise AutoRefineError(
                f"Refinement round already exists; refusing to overwrite {directory}"
            ) from exc
        return f"refine-{number:03d}", directory


def execute_autorefine(
    run_directory: Path,
    refine_executable: Path,
    mtz_dump_executable: Path,
    *,
    phenix_version: str,
    environment: Mapping[str, str] | None = None,
    from_checkpoint: str | None = None,
    expected_registry_sha256: str | None = None,
    recipe: str = "AutoRefine/default",
    macro_cycles: int = 5,
    processor_count: int | None = None,
    use_experimental_phases: bool = True,
    real_space_sites: bool = True,
    adp_mode: str = "group",
    refine_occupancies: bool = True,
    anomalous_mode: str = "refine",
    refine_coordinates: bool = True,
    anomalous_groups: Mapping[str, Mapping[str, object]] | None = None,
    extra_restraints: Sequence[Path] = (),
    terminal_geometry_protection: Mapping[str, object] | None = None,
    auto_select_success: bool = True,
    correct_native_parallelity: bool = False,
    phenix_python_executable: Path | None = None,
    counted_protocol: str | None = None,
    counted_pair_request: Mapping[str, Path] | None = None,
    counted_frame: str | None = None,
    counted_pair_geometry: bool = False,
    observe_declared_sites: bool = False,
    phosphate_request: PhosphateRequest | None = None,
    metal_mixed_request: MixedRequest | None = None,
    progress: Callable[[str, Path], None] | None = None,
) -> AutoRefineResult:
    """Run one quiet refinement round and append an immutable checkpoint.

    An expected registry digest pins a caller's already-admitted saved choice;
    that path never initializes a missing registry. Ordinary callers retain the
    existing initialization behavior. Later saves still use the registry guard.
    """
    if metal_mixed_request is not None:
        from .refinement_mixed_autorefine import execute
        return execute(run_directory, metal_mixed_request, phenix_version=phenix_version,
            environment=environment, from_checkpoint=from_checkpoint,
            expected_registry_sha256=expected_registry_sha256, recipe=recipe,
            macro_cycles=macro_cycles, processor_count=processor_count,
            use_experimental_phases=use_experimental_phases, real_space_sites=real_space_sites,
            adp_mode=adp_mode, refine_occupancies=refine_occupancies, anomalous_mode=anomalous_mode,
            refine_coordinates=refine_coordinates, anomalous_groups=anomalous_groups,
            extra_restraints=extra_restraints, terminal_geometry_protection=terminal_geometry_protection,
            auto_select_success=auto_select_success, correct_native_parallelity=correct_native_parallelity,
            phenix_python_executable=phenix_python_executable, counted_protocol=counted_protocol,
            counted_pair_request=counted_pair_request, counted_frame=counted_frame,
            counted_pair_geometry=counted_pair_geometry, observe_declared_sites=observe_declared_sites,
            phosphate_request=phosphate_request, progress=progress)
    from .refinement_parallelity import (
        V6_POLICY_ID, V7_POLICY_ID, V8_POLICY_ID, V9_POLICY_ID, V11_POLICY_ID, V12_POLICY_ID, require_runtime_continuation,
        validate_declared_site_choice, validate_runtime_choice,
    )
    from .refinement_counted import LONG_CONTROL_PROTOCOL, control_iteration_cap
    if type(counted_pair_geometry) is not bool or (counted_pair_geometry and counted_protocol is None):
        raise AutoRefineError('Final pair geometry requires an explicit counted control')
    counted_policy = V7_POLICY_ID if counted_pair_geometry else V6_POLICY_ID
    if counted_protocol == LONG_CONTROL_PROTOCOL:
        if not counted_pair_geometry:
            raise AutoRefineError('Longer counted control requires final pair geometry capture')
        counted_policy = V8_POLICY_ID
    phosphate_intent = None
    backbone_trial = None
    backbone_reference = None
    if phosphate_request is not None:
        from .refinement_phosphate import PhosphateRequest
        if (not isinstance(phosphate_request, PhosphateRequest) or not correct_native_parallelity
                or counted_protocol is not None or processor_count not in (None, 1)):
            raise AutoRefineError("Registered phosphate requires ordinary checked refinement with one native worker")
        processor_count = 1
        if phosphate_request.prepared_backbone_source is not None and (
                not from_checkpoint or (not phosphate_request.registration_checkpoint and from_checkpoint != "postmr")
                or phosphate_request.registered is None
                or extra_restraints or terminal_geometry_protection is not None):
            raise AutoRefineError("A prepared backbone trial needs the recorded postmr construction or named starting and registration checkpoints with the captured restraints")
    runtime_policy = counted_policy if counted_protocol is not None else V9_POLICY_ID if observe_declared_sites else None
    runtime_options = {"runtime_policy": runtime_policy} if runtime_policy is not None else {}
    from .refinement_counted import validate_autorefine_control
    try:
        validate_declared_site_choice(observe_declared_sites, checked=correct_native_parallelity,
                                      counted_protocol=counted_protocol)
        validate_autorefine_control(counted_protocol, counted_pair_request,
            enabled=correct_native_parallelity, macro_cycles=macro_cycles,
            processor_count=processor_count, real_space_sites=real_space_sites,
            adp_mode=adp_mode, refine_occupancies=refine_occupancies,
            anomalous_mode=anomalous_mode, refine_coordinates=refine_coordinates)
        if phosphate_request is None:
            validate_runtime_choice(correct_native_parallelity, phenix_python_executable, **runtime_options)
    except ValueError as exc:
        raise AutoRefineError(str(exc)) from exc
    if counted_frame is not None and (counted_protocol is None or counted_frame != 'recipe'):
        raise AutoRefineError('Counted working frame must explicitly select recipe or retain native choice')
    counted_crystal = None
    if counted_protocol is not None:
        recipe = 'AutoRefine/' + counted_protocol
    counted_pair_request = dict(counted_pair_request) if counted_pair_request is not None else None
    counted_identity = None
    counted_projection_identity = None
    counted_extra_references = None
    xyz_wxc_scale = (1.0 if counted_protocol is not None else
        0.1 if recipe == "AutoRefine/geometry-conservative" else 0.5)

    selector_policy = reflection_selector_policy(phenix_version)
    if expected_registry_sha256 is not None and (
        not isinstance(expected_registry_sha256, str)
        or re.fullmatch(r"[0-9a-f]{64}", expected_registry_sha256) is None
    ):
        raise AutoRefineError("Malformed expected checkpoint registry checksum")
    try:
        verified_preparations = None
        if correct_native_parallelity:
            from .checkpoints import _read_registry_with_preparations, _initialize_registry_with_preparations
            registry_reader = _read_registry_with_preparations if expected_registry_sha256 is not None else _initialize_registry_with_preparations
            run, registry, verified_preparations = registry_reader(run_directory)
        else:
            registry_reader = read_registry if expected_registry_sha256 is not None else initialize_registry
            run, registry = registry_reader(run_directory)
        if expected_registry_sha256 is not None and registry.get("record_sha256") != expected_registry_sha256:
            raise AutoRefineError("Checkpoint registry changed before refinement; preserve newer choices")
        parent = resolve_checkpoint(registry, from_checkpoint)
        if parent.get("usable") is not True:
            raise AutoRefineError(f"Checkpoint {parent.get('id')} is not reusable")
        try:
            require_runtime_continuation(registry, parent, correct_native_parallelity, run=run,
                **({'allow_counted': True} if counted_protocol is not None else {}),
                **({'registered_phosphate': True} if phosphate_request is not None else {}),
                **({'observe_declared_sites':True} if observe_declared_sites else {}))
        except ValueError as exc:
            raise AutoRefineError(str(exc)) from exc
        inherited = (
            _inherited_paths_for_autorefine(parent, run)
            if use_experimental_phases
            else inherited_paths(parent, run)
        )
    except CheckpointError as exc:
        raise AutoRefineError(str(exc)) from exc
    chemistry_projections = []
    if correct_native_parallelity:
        from .refinement_chemistry import prepare_chemistry_scope
        try:
            chemistry_projections = prepare_chemistry_scope(run,registry,verified_preparations,parent,
                **({'include_nontriple':True} if observe_declared_sites or phosphate_request is not None else {}))
        except (OSError,ValueError,RuntimeError) as exc:
            raise AutoRefineError(f'Checked chemistry scope is inconsistent: {exc}') from exc
    report = _run_report(run)
    try:
        terminal_phosphate_sites = requested_op3_sites(report)
    except PhosphateError as exc:
        raise AutoRefineError(f"Malformed frozen terminal-phosphate intent: {exc}") from exc
    verified_phase = (
        _effective_phase(report, inherited, run)
        if use_experimental_phases
        else None
    )
    phase_file = verified_phase.path if verified_phase is not None else None
    observations = inherited["observations"]
    model = inherited["model"]
    restraints = inherited["restraints"]
    assert isinstance(observations, Path) and isinstance(model, Path)
    assert isinstance(restraints, list)

    parent_restraint_records = parent.get("restraints", [])
    if not isinstance(parent_restraint_records, list):
        raise AutoRefineError("Parent checkpoint restraint provenance is malformed")

    inherited_terminal_protection = _validate_terminal_geometry_protection(
        parent.get("terminal_geometry_protection"),
        require_path=False,
    )
    requested_terminal_protection = _validate_terminal_geometry_protection(
        terminal_geometry_protection,
        require_path=True,
    )
    if inherited_terminal_protection is not None:
        inherited_ref = inherited_terminal_protection.get("restraint")
        if inherited_ref not in parent_restraint_records:
            raise AutoRefineError(
                "Inherited terminal-geometry protection restraint is not present "
                "in the parent checkpoint restraint bundle"
            )
    if (
        inherited_terminal_protection is not None
        and requested_terminal_protection is not None
    ):
        raise AutoRefineError(
            "Parent checkpoint already carries terminal-geometry protection; "
            "refusing to stack another protection record"
        )

    seen_restraints = {
        path.expanduser().resolve()
        for path in restraints
        if isinstance(path, Path)
    }
    resolved_extra_restraints: list[Path] = []
    for value in extra_restraints:
        path = Path(value).expanduser().resolve()
        if not path.is_file():
            raise AutoRefineError(
                f"Additional refinement restraint does not exist: {path}"
            )
        if path in seen_restraints:
            continue
        seen_restraints.add(path)
        resolved_extra_restraints.append(path)

    restraints = [*restraints, *resolved_extra_restraints]
    if phosphate_request is not None:
        from .refinement_phosphate import prepare_intent
        try:
            phosphate_intent = prepare_intent(run, registry, parent, phosphate_request, phenix_version=phenix_version,
                                             python_executable=phenix_python_executable)
            runtime_options = {"runtime_policy": V12_POLICY_ID if "inspections" in phosphate_intent else V11_POLICY_ID}
            validate_runtime_choice(correct_native_parallelity, phenix_python_executable, **runtime_options)
            if phosphate_request.prepared_backbone_source is not None:
                from .refinement_prepared_backbone import prepare_trial
                backbone_trial = prepare_trial(phosphate_request.prepared_backbone_source, report, parent,
                                               inherited, phosphate_request, phosphate_intent)
        except (OSError, ValueError, RuntimeError, TypeError, KeyError) as exc:
            raise AutoRefineError(f"Registered phosphate could not be verified: {exc}") from exc

    requested_terminal_protection_path: Path | None = None
    if requested_terminal_protection is not None:
        requested_terminal_protection_path = Path(
            str(requested_terminal_protection["path"])
        ).expanduser().resolve()
        protection_reference = artifact_reference(
            requested_terminal_protection_path,
            run,
        )
        if protection_reference.get("anchor") == "absolute":
            raise AutoRefineError(
                "Terminal-geometry protection artifact must be stored inside "
                "the NASolve run for portable checkpoint provenance"
            )
        if requested_terminal_protection_path not in resolved_extra_restraints:
            raise AutoRefineError(
                "Terminal-geometry protection artifact must be supplied as a new "
                "extra refinement restraint"
            )

    if counted_protocol is not None:
        if phase_file is not None:
            raise AutoRefineError('Counted control does not yet support experimental phases; no phase input was dropped')
        if requested_terminal_protection is not None:
            raise AutoRefineError('Counted control does not yet support new terminal protection')
        # Bind explicit sources before round allocation; reuse the ordinary input
        # adapter to verify these exact bytes before freezing the native request.
        counted_extra_references = [_file_reference(path, run) for path in resolved_extra_restraints]
        if any(ref.get('anchor') not in ('run', 'dataset', 'repository')
               for ref in counted_extra_references):
            raise AutoRefineError('Counted extra restraints require declared portable anchors')
        if terminal_phosphate_sites and inherited_terminal_protection is None:
            raise AutoRefineError('Counted control requires already recorded terminal-phosphate protection')
        from .refinement_counted import validate_autorefine_intent
        try:
            from .refinement_chemistry import _projection_scope
            from .refinement_counted import _projection_identity
            _projection_scope(run, chemistry_projections)
            counted_projection_identity = _projection_identity(chemistry_projections)
            counted_identity, declared_crystal = validate_autorefine_intent(
                run, registry, parent, counted_pair_request, model,
                chemistry_projections=chemistry_projections, runtime_policy=counted_policy)
            if counted_frame == 'recipe':
                counted_crystal = declared_crystal
        except (OSError, ValueError, RuntimeError, TypeError) as exc:
            raise AutoRefineError(f'Counted original intent is inconsistent: {exc}') from exc
    validate_refined_model(model, report, run=run)
    plan = build_reflection_plan(
        report,
        observations,
        mtz_dump_executable,
        environment,
        phase_file,
    )
    selections = anomalous_selections(report) if plan.anomalous else ()

    automatic_terminal_seed: dict[str, object] | None = None
    captured_terminal_index = None
    if (
        terminal_phosphate_sites
        and inherited_terminal_protection is None
        and requested_terminal_protection is None
    ):
        automatic_terminal_seed = _prepare_terminal_phosphate_protection(
            model,
            [p for p in restraints if p.suffix.casefold() == ".cif"] if backbone_trial is not None else restraints,
            refine_executable,
            environment,
            terminal_phosphate_sites,
        )

    if phosphate_intent is not None:
        from .refinement_phosphate import bind_planned_inputs
        try:
            source_paths = [observations, model, *restraints, *([phase_file] if phase_file is not None else [])]
            if any(artifact_reference(path, run).get("anchor") not in ("run", "dataset", "repository")
                   for path in source_paths):
                raise ValueError("Registered phosphate needs refinement inputs inside a declared run, dataset or repository")
            protection = automatic_terminal_seed["protection_text"] if automatic_terminal_seed else None
            if backbone_trial is not None:
                if protection is not None:
                    from .refinement_prepared_backbone import terminal_input_index
                    captured_terminal_index = terminal_input_index(backbone_trial.supplements, protection)
                bind_planned_inputs(phosphate_intent, model, restraints, supplemental_phils=backbone_trial.supplements)
            else:
                bind_planned_inputs(phosphate_intent, model, restraints, terminal_protection=protection)
        except (OSError, ValueError, RuntimeError) as exc:
            raise AutoRefineError(f"Registered phosphate starting inputs differ: {exc}") from exc
    checkpoint_id, round_directory = _allocate_round(run, registry)

    pre_refinement_geometry: Path | None = None
    pre_refinement_geometry_log: Path | None = None
    if backbone_trial is not None:
        from .refinement_prepared_backbone import write_trial
        captured_paths, backbone_reference = write_trial(run, checkpoint_id, parent["id"], backbone_trial)
        resolved_extra_restraints.extend(captured_paths)
        restraints.extend(captured_paths)
    if automatic_terminal_seed is not None:
        geometry_text = automatic_terminal_seed.get("geometry_text")
        geometry_log_text = automatic_terminal_seed.get("log_text")
        protection_text = automatic_terminal_seed.get("protection_text")
        seed_record = automatic_terminal_seed.get("record")
        if (
            not isinstance(geometry_text, str)
            or not isinstance(geometry_log_text, str)
            or not isinstance(protection_text, str)
            or not isinstance(seed_record, Mapping)
        ):
            raise AutoRefineError(
                "Internal proactive terminal-protection preparation record "
                "is malformed"
            )

        pre_refinement_geometry = (
            round_directory / "terminal_geometry_pre_refine.geo"
        )
        pre_refinement_geometry_log = (
            round_directory / "terminal_geometry_pre_refine.log"
        )
        protection_path = (captured_paths[captured_terminal_index] if captured_terminal_index is not None
                           else round_directory / "terminal_phosphate_protection.phil")
        pre_refinement_geometry.write_text(
            geometry_text,
            encoding="utf-8",
        )
        pre_refinement_geometry_log.write_text(
            geometry_log_text,
            encoding="utf-8",
        )
        if captured_terminal_index is None:
            protection_path.write_text(protection_text, encoding="utf-8")
            resolved_extra_restraints.append(protection_path)
            restraints.append(protection_path)

        requested_terminal_protection = (
            _validate_terminal_geometry_protection(
                {
                    **dict(seed_record),
                    "path": str(protection_path),
                },
                require_path=True,
            )
        )
        if requested_terminal_protection is None:
            raise AutoRefineError(
                "Automatic terminal protection unexpectedly produced no record"
            )
        requested_terminal_protection_path = protection_path

    parameters = round_directory / "autorefine.params"
    nproc = max(1, processor_count if processor_count is not None else (os.cpu_count() or 1))
    strategies = write_recipe_parameters(
        parameters,
        selector_policy=selector_policy,
        observations=observations,
        reflection_plan=plan,
        macro_cycles=macro_cycles,
        processor_count=nproc,
        anomalous_atom_selections=selections,
        real_space_sites=real_space_sites,
        adp_mode=adp_mode,
        refine_occupancies=refine_occupancies,
        anomalous_mode=anomalous_mode,
        refine_coordinates=refine_coordinates,
        xyz_wxc_scale=xyz_wxc_scale,
        anomalous_groups=anomalous_groups,
        **({'counted_protocol': counted_protocol, 'counted_crystal': counted_crystal}
           if counted_protocol is not None else {}),
    )
    from .refinement_inputs import prepare_refinement_inputs, validate_refinement_inputs
    execution_restraint_records = [*parent_restraint_records,
        *(counted_extra_references if counted_extra_references is not None else
          [_file_reference(path, run) for path in resolved_extra_restraints])]
    try:
        execution_restraints, refinement_input_reference = prepare_refinement_inputs(
            run, execution_restraint_records, checkpoint=checkpoint_id)
        if phosphate_intent is not None:
            from .refinement_phosphate import bind_execution_inputs
            bind_execution_inputs(phosphate_intent, model, execution_restraints)
    except (OSError, ValueError, RuntimeError) as exc:
        raise AutoRefineError(f"Refinement input preparation failed: {exc}") from exc

    parallelity_request = None
    def require_refinement_inputs_unchanged() -> None:
        if parallelity_request is not None:
            try:
                from .refinement_parallelity import read_execution_request
                request = read_execution_request(run, parallelity_request, checkpoint=checkpoint_id)
                if counted_identity is not None:
                    from .refinement_counted import _original_identity, _projection_identity
                    if _projection_identity(request.get('chemistry_projections')) != counted_projection_identity:
                        raise ValueError('Counted chemistry scope changed after its pre-allocation check')
                    if _original_identity(request) != counted_identity:
                        raise ValueError('Counted original intent changed after its pre-allocation check')
            except (OSError, ValueError, RuntimeError) as exc:
                raise AutoRefineError(f'Parallelity execution inputs changed: {exc}') from exc
        if refinement_input_reference is not None:
            try:
                validate_refinement_inputs(run, execution_restraint_records,
                    refinement_input_reference, checkpoint=checkpoint_id)
            except (OSError, ValueError, RuntimeError) as exc:
                raise AutoRefineError(f"Refinement input evidence changed: {exc}") from exc
    command = build_refine_command(
        refine_executable,
        model,
        observations,
        execution_restraints,
        parameters,
        plan,
        **({'counted_protocol': counted_protocol} if counted_protocol is not None else {}),
    )
    log_path = round_directory / "phenix.refine.log"
    preflight_log = round_directory / "phenix.refine.preflight.log"
    preflight_command = [command[0], "--dry_run", *command[1:]]
    if correct_native_parallelity:
        from .refinement_parallelity import prepare_execution
        try:
            parallelity_request, preflight_command, command = prepare_execution(
                run, checkpoint=checkpoint_id, parent=parent['id'],
                inputs=[observations, model, *execution_restraints,
                        *([phase_file] if phase_file is not None else []), parameters],
                command=command, python_executable=phenix_python_executable, macro_cycles=macro_cycles,
                chemistry_projections=chemistry_projections,
                **runtime_options,
                **({'counted_pair_request': counted_pair_request} if counted_protocol is not None else {}),
                **({'phosphate': phosphate_intent} if phosphate_intent is not None else {}))
        except (OSError, ValueError, RuntimeError) as exc:
            raise AutoRefineError(f'Parallelity execution preparation failed: {exc}') from exc
    if counted_protocol is not None:
        require_refinement_inputs_unchanged()
    if progress is not None:
        progress(checkpoint_id, log_path)
    preflight_failed = False
    admission_refusal = None
    counted_admission = None
    try:
        with preflight_log.open("w", encoding="utf-8") as preflight_handle:
            preflight = subprocess.run(
                preflight_command,
                cwd=round_directory,
                env=dict(environment) if environment is not None else None,
                text=True,
                stdout=preflight_handle,
                stderr=subprocess.STDOUT,
                check=False,
            )
    except OSError as exc:
        preflight_log.write_text(
            f"NASolve could not launch phenix.refine preflight: {exc}\n", encoding="utf-8"
        )
        log_path.write_text(
            f"Refinement preflight failed; see {preflight_log}\n", encoding="utf-8"
        )
        completed_returncode = 127
        preflight_failed = True
    else:
        if preflight.returncode:
            log_path.write_text(
                f"Refinement preflight failed with status {preflight.returncode}; "
                f"see {preflight_log}\n",
                encoding="utf-8",
            )
            completed_returncode = preflight.returncode
            preflight_failed = True
        else:
            require_refinement_inputs_unchanged()
            if parallelity_request is not None:
                from .refinement_parallelity import validate_preflight
                try:
                    if counted_protocol is not None:
                        from .refinement_counted import seal_admission
                        counted_admission = seal_admission(run, parallelity_request,
                            checkpoint=checkpoint_id, preflight_returncode=0)
                    else:
                        validate_preflight(run, parallelity_request, checkpoint=checkpoint_id)
                except (OSError, ValueError, RuntimeError) as exc:
                    admission_refusal = dict(stage='preflight_evidence',
                        error=dict(type=type(exc).__name__, message=str(exc)))
                    log_path.write_text(
                        f'Phenix preflight completed with exit status 0; refinement not launched: '
                        f'NASolve refused preflight evidence: {exc}\n', encoding='utf-8')
                    completed_returncode = None
            if admission_refusal is None:
                try:
                    if counted_protocol is not None:
                        from .refinement_counted import refinement_command
                        command_view = refinement_command(run, parallelity_request, counted_admission,
                            checkpoint=checkpoint_id, python_executable=phenix_python_executable)
                    else:
                        command_view = nullcontext(command)
                    with command_view as actual_command:
                        command = actual_command
                        with log_path.open("w", encoding="utf-8") as log_handle:
                            completed = subprocess.run(
                                command,
                                cwd=round_directory,
                                env=dict(environment) if environment is not None else None,
                                text=True,
                                stdout=log_handle,
                                stderr=subprocess.STDOUT,
                                check=False,
                            )
                except (ValueError, RuntimeError) as exc:
                    if counted_protocol is None:
                        raise
                    raise AutoRefineError(
                        f'Counted refinement command/lifetime refused; preserve the attempt and '
                        f'its launch evidence before considering a fresh attempt: {exc}') from exc
                except OSError as exc:
                    log_path.write_text(
                        f"NASolve could not launch phenix.refine: {exc}\n", encoding="utf-8"
                    )
                    completed_returncode = 127
                else:
                    completed_returncode = completed.returncode
    require_refinement_inputs_unchanged()
    parallelity_execution_reference = None
    if parallelity_request is not None:
        from .refinement_parallelity import finish_execution
        try:
            parallelity_execution_reference = finish_execution(run, parallelity_request,
                checkpoint=checkpoint_id,
                preflight_returncode=completed_returncode if preflight_failed else 0,
                refinement_returncode=None if preflight_failed else completed_returncode,
                admission_refusal=admission_refusal,
                **({'counted_admission': counted_admission} if counted_admission is not None else {}))
        except (OSError, ValueError, RuntimeError) as exc:
            detail = ('; original preflight admission refusal: '
                      + admission_refusal['error']['type'] + ': '
                      + admission_refusal['error']['message']) if admission_refusal is not None else ''
            raise AutoRefineError(f'Parallelity execution evidence is incomplete: {exc}{detail}') from exc
    log_text = log_path.read_text(encoding="utf-8", errors="replace")
    output_model = _discover_output(round_directory, "refined_*.pdb")
    model_cif = _discover_filtered_output(
        round_directory,
        "refined_*.cif",
        include=lambda path: "reflection" not in path.name.casefold(),
    )
    reflection_cif = _discover_filtered_output(
        round_directory,
        "refined_*.cif",
        include=lambda path: "reflection" in path.name.casefold(),
    )
    map_coefficients = _discover_output(round_directory, "refined_*map_coeffs.mtz")
    if map_coefficients is None and output_model is not None:
        legacy_map = output_model.with_suffix(".mtz")
        if legacy_map.is_file():
            map_coefficients = legacy_map.resolve()
    output_reflections = _discover_filtered_output(
        round_directory,
        "refined_*.mtz",
        include=lambda path: "map_coeffs" not in path.name.casefold(),
    )
    final_geometry = _discover_output(round_directory, "refined_*_final.geo")
    terminal_geometry_audit = audit_terminal_phosphate_geometry(
        final_geometry,
        terminal_phosphate_sites,
    )
    model_text = (
        output_model.read_text(encoding="utf-8", errors="replace")
        if output_model is not None else ""
    )
    statistics = parse_refinement_statistics(log_text, model_text)
    statistics["terminal_geometry_audit"] = terminal_geometry_audit
    chemistry_review = False
    link_review = None
    if observe_declared_sites and parallelity_execution_reference is not None:
        from .refinement_link_geometry import review_round_links
        try:
            link_review = review_round_links(
                run, registry, verified_preparations, parent, checkpoint_id, parallelity_execution_reference,
                output_model if completed_returncode == 0 else None, final_geometry,
            )
        except (OSError, ValueError, RuntimeError) as exc:
            raise AutoRefineError(f"Refinement bond evidence is inconsistent: {exc}") from exc
        if link_review is not None:
            statistics["inter_residue_bonds"] = link_review
    if parallelity_execution_reference is not None and completed_returncode == 0 and output_model is not None:
        from .refinement_parallelity import read_execution_chemistry
        try:
            chemistry = read_execution_chemistry(run,parallelity_execution_reference,
                checkpoint=checkpoint_id,parent=parent['id'],model=output_model)
        except (OSError,ValueError,RuntimeError) as exc:
            raise AutoRefineError(f'Refinement chemistry evidence is inconsistent: {exc}') from exc
        if chemistry is not None:
            statistics['chemical_geometry'] = chemistry
            chemistry_review = chemistry['status'] == 'REVIEW'
    if counted_pair_geometry and parallelity_execution_reference is not None and completed_returncode==0 and output_model is not None:
        from .refinement_parallelity import read_execution_pair_geometry
        from .refinement_pair_geometry import summary
        try:
            pair_report=read_execution_pair_geometry(run,parallelity_execution_reference,
                checkpoint=checkpoint_id,parent=parent['id'],model=output_model)
            statistics['pair_geometry']=summary(pair_report)
        except (OSError,ValueError,RuntimeError) as exc:
            raise AutoRefineError(f'Final pair geometry evidence is inconsistent: {exc}') from exc
    statistics["anomalous_scatterers"] = anomalous_scatterer_diagnostics(
        log_text,
        output_model,
        report,
        refine_executable,
        environment,
        plan.resolution_limit,
        anomalous_mode=anomalous_mode,
        anomalous_groups=anomalous_groups,
    ) if plan.anomalous else []
    _write_metrics_tsv(round_directory / "metrics.tsv", statistics)
    compatibility: dict[str, object] = {"validated": False}
    compatibility_error: str | None = None
    if output_model is not None:
        try:
            compatibility = validate_refined_model(output_model, report, run=run)
        except AutoRefineError as exc:
            compatibility_error = str(exc)

    file_reference = _cached_file_referencer(run)
    model_reference = file_reference(output_model) if output_model is not None else None
    extra_restraint_references = [
        file_reference(path) for path in resolved_extra_restraints
    ]

    terminal_protection_record: dict[str, object] | None
    if requested_terminal_protection is not None:
        assert requested_terminal_protection_path is not None
        terminal_protection_record = {
            key: value
            for key, value in requested_terminal_protection.items()
            if key != "path"
        }
        terminal_protection_record["restraint"] = file_reference(
            requested_terminal_protection_path
        )
        if pre_refinement_geometry is not None:
            terminal_protection_record["source_geometry"] = file_reference(
                pre_refinement_geometry
            )
        if pre_refinement_geometry_log is not None:
            terminal_protection_record["source_log"] = file_reference(
                pre_refinement_geometry_log
            )
    elif inherited_terminal_protection is not None:
        terminal_protection_record = dict(inherited_terminal_protection)
    else:
        terminal_protection_record = None

    output_references = {
        **({"prepared_backbone": backbone_reference} if backbone_reference is not None else {}),
        **({"parallelity_execution": parallelity_execution_reference} if parallelity_execution_reference is not None else {}),
        **({"refinement_inputs": refinement_input_reference} if refinement_input_reference is not None else {}),
        "model_cif": file_reference(model_cif) if model_cif else None,
        "reflection_cif": file_reference(reflection_cif) if reflection_cif else None,
        "map_coefficients": (
            file_reference(map_coefficients) if map_coefficients else None
        ),
        "refinement_reflections": (
            file_reference(output_reflections) if output_reflections else None
        ),
        "final_geometry": (
            file_reference(final_geometry) if final_geometry else None
        ),
        "terminal_geometry_pre_refine": (
            file_reference(pre_refinement_geometry)
            if pre_refinement_geometry is not None
            else None
        ),
        "terminal_geometry_pre_refine_log": (
            file_reference(pre_refinement_geometry_log)
            if pre_refinement_geometry_log is not None
            else None
        ),
        "metrics_tsv": file_reference(round_directory / "metrics.tsv"),
        "full_log": file_reference(log_path),
        "preflight_log": file_reference(preflight_log),
    }

    phase_error: str | None = None
    if verified_phase is not None:
        try:
            _require_unchanged_phase(verified_phase)
        except AutoRefineError as exc:
            phase_error = str(exc)

    r_work = statistics.get("r_work")
    r_free = statistics.get("r_free")
    numerical_success = (
        isinstance(r_work, float)
        and isinstance(r_free, float)
        and r_work < r_free
        and r_work < 0.30
    )
    if phase_error is not None:
        status = "AUTOREFINE_FAILED"
        message = phase_error
        checkpoint_status = "FAILED"
        usable = False
        exit_code = 2
    elif admission_refusal is not None:
        status = 'AUTOREFINE_FAILED'
        message = ('Phenix preflight completed; refinement not launched because NASolve '
                   'refused preflight evidence: ' + admission_refusal['error']['message'])
        checkpoint_status = 'FAILED'
        usable = False
        exit_code = 2
    elif completed_returncode != 0 or output_model is None:
        status = "AUTOREFINE_FAILED"
        message = (
            f"Phenix refinement preflight failed with exit status {completed_returncode}"
            if preflight_failed
            else f"Phenix refinement failed with exit status {completed_returncode}"
        )
        checkpoint_status = "FAILED"
        usable = False
        exit_code = 2
    elif compatibility_error is not None:
        status = "AUTOREFINE_FAILED"
        message = compatibility_error
        checkpoint_status = "FAILED"
        usable = False
        exit_code = 2
    elif plan.fallback_is_error:
        status = "AUTOREFINE_ANOMALOUS_FALLBACK"
        message = (
            "Refinement completed with mean observations, but validated AutoSol phases "
            "were available and F(+)/F(-) amplitudes were missing; user action is required"
        )
        checkpoint_status = "REVIEW"
        usable = True
        exit_code = 2
    elif terminal_geometry_audit["requires_review"] is True:
        status = "AUTOREFINE_REVIEW"
        message = (
            "Refinement completed. Inspect the declared terminal-phosphate geometry "
            "for missing, repeated or outlying Phenix restraints."
        )
        checkpoint_status = "REVIEW"
        usable = True
        exit_code = 0
    elif chemistry_review:
        status = "AUTOREFINE_REVIEW"
        message = "Refinement completed, but declared triple-bond chemistry requires inspection"
        checkpoint_status = "REVIEW"
        usable = True
        exit_code = 0
    elif link_review is not None and link_review["requires_review"]:
        status = "AUTOREFINE_REVIEW"
        message = "Refinement completed. Inspect the inter-residue bonds in the preflight and final geometry."
        checkpoint_status = "REVIEW"
        usable = True
        exit_code = 0
    elif phosphate_intent is not None:
        status = "AUTOREFINE_REVIEW"
        subject = "each registered crystal phosphate" if "inspections" in phosphate_intent else "the registered crystal phosphate"
        message = f"Refinement completed. Inspect {subject} before selecting this checkpoint."
        checkpoint_status = "REVIEW"
        usable = True
        exit_code = 0
    elif counted_protocol is not None:
        status = "AUTOREFINE_REVIEW"
        message = "Explicit counted-coordinate control completed; inspect the model before selection"
        checkpoint_status = "REVIEW"
        usable = True
        exit_code = 0
    elif numerical_success:
        status = "AUTOREFINE_READY"
        message = "Numerical refinement criteria passed; inspect the model and maps"
        checkpoint_status = "SUCCESS"
        usable = True
        exit_code = 0
    else:
        status = "AUTOREFINE_REVIEW"
        message = "Refinement completed, but numerical acceptance criteria were not met"
        checkpoint_status = "REVIEW"
        usable = True
        exit_code = 0
    created = _now()
    phase_reference = (
        {
            **artifact_reference(verified_phase.path, run),
            "sha256": verified_phase.sha256,
            "size": verified_phase.size,
        }
        if verified_phase is not None and phase_error is None
        else None
    )
    if phase_reference is not None:
        phase_reference["labels"] = list(plan.phase_labels)
        phase_reference["source"] = "validated-autosol"
    checkpoint_payload = {
        "id": checkpoint_id,
        "parent": parent["id"],
        "kind": "refinement",
        "status": checkpoint_status,
        "usable": usable,
        "created_utc": created,
        "recipe": recipe,
        "phenix_version": selector_policy.phenix_version,
        "reflection_selector_mode": selector_policy.mode,
        "label": None,
        "model": model_reference,
        # Keep observations authoritative across every branch; output MTZ is evidence only.
        "observations": parent.get("observations"),
        "phases": phase_reference or parent.get("phases"),
        "restraints": [
            *parent_restraint_records,
            *extra_restraint_references,
        ],
        **(
            {"terminal_geometry_protection": terminal_protection_record}
            if terminal_protection_record is not None
            else {}
        ),
        "metrics": {
            key: value
            for key, value in statistics.items()
            if key not in {"cycle_series", "coordinate_weight_steps", "diffraction_target_steps", "diagnostics"}
        },
        "compatibility": {
            **compatibility,
            "error": compatibility_error,
        },
        "outputs": output_references,
    }
    selected = auto_select_success and status == "AUTOREFINE_READY"
    try:
        if counted_protocol is not None or phosphate_intent is not None:
            from .refinement_parallelity import validate_checkpoint_execution
            validate_checkpoint_execution(run, checkpoint_payload,
                dict(registry, checkpoints=[*registry['checkpoints'], checkpoint_payload]))
        append_checkpoint(run, registry, checkpoint_payload, select=selected)
    except (CheckpointError, OSError, ValueError, RuntimeError) as exc:
        raise AutoRefineError(str(exc)) from exc
    round_payload = {
        "status": status,
        "message": message,
        "created_utc": created,
        "checkpoint": checkpoint_id,
        "parent_checkpoint": parent["id"],
        "selected_as_current": selected,
        "recipe": recipe,
        "phenix_version": selector_policy.phenix_version,
        "reflection_selector_mode": selector_policy.mode,
        "macro_cycles": macro_cycles,
        "processor_count": nproc,
        "command": command,
        "preflight_command": preflight_command,
        "parameters": str(parameters),
        "terminal_geometry_protection": terminal_protection_record,
        "inputs": {
            "model": str(model),
            "authoritative_observations": str(observations),
            "observation_labels": list(plan.observation_labels),
            "free_r_label": plan.free_r_label,
            "free_r_test_value": plan.free_r_test_value,
            "phase_file": str(phase_file) if phase_file else None,
            "phase_labels": list(plan.phase_labels),
            "restraints": [str(path) for path in restraints],
            **({"execution_restraints": [str(path) for path in execution_restraints]}
               if refinement_input_reference is not None else {}),
            "extra_restraints": [
                str(path) for path in resolved_extra_restraints
            ],
        },
        "refinement": {
            "target": "ml" if counted_protocol is not None else "automatic",
            **({"counted_protocol": counted_protocol, "random_seed": 1, "max_iterations": control_iteration_cap(counted_protocol),
                "working_frame": {"choice": counted_frame or "native", "crystal": counted_crystal}}
               if counted_protocol is not None else {}),
            "strategies": list(strategies),
            "anomalous": plan.anomalous,
            "anomalous_selections": list(selections),
            "anomalous_parameter_mode": anomalous_mode,
            "anomalous_groups": dict(anomalous_groups) if anomalous_groups else {},
            "anomalous_fallback": plan.anomalous_fallback,
            "use_experimental_phases": use_experimental_phases,
            "real_space_sites": real_space_sites,
            "adp_mode": adp_mode,
            "refine_occupancies": refine_occupancies,
            "refine_coordinates": refine_coordinates,
            "weights": {
                "optimize_xyz": False if counted_protocol is not None else refine_coordinates,
                **({"fix_wxc": 1.0, "wc": 1.0} if counted_protocol is not None else {}),
                "optimize_adp": adp_mode != "none",
                "wxc_scale": xyz_wxc_scale,
            },
            "ordered_solvent": False,
            "simulated_annealing": False,
        },
        "statistics": statistics,
        "acceptance": {
            "r_work_less_than_r_free": (
                r_work < r_free if isinstance(r_work, float) and isinstance(r_free, float) else False
            ),
            "r_work_less_than_0_30": r_work < 0.30 if isinstance(r_work, float) else False,
            "numerical_success": numerical_success,
            "terminal_geometry_review": terminal_geometry_audit["requires_review"],
            "chemical_geometry_review": chemistry_review,
            **({"inter_residue_bond_review": link_review["requires_review"]} if link_review is not None else {}),
            "visual_inspection_required": True,
        },
        "outputs": {
            "model": str(output_model) if output_model else None,
            "model_cif": str(model_cif) if model_cif else None,
            "reflection_cif": str(reflection_cif) if reflection_cif else None,
            "map_coefficients": str(map_coefficients) if map_coefficients else None,
            "refinement_reflections": str(output_reflections) if output_reflections else None,
            "final_geometry": str(final_geometry) if final_geometry else None,
            "metrics_tsv": str(round_directory / "metrics.tsv"),
            "log": str(log_path),
            "preflight_log": str(preflight_log),
            **({"refinement_inputs": str(round_directory / "refinement_inputs.json")}
               if refinement_input_reference is not None else {}),
        },
        "compatibility": compatibility,
        "phenix_exit_code": completed_returncode,
        "preflight_failed": preflight_failed,
        **({"preflight_exit_code": 0, "admission_refusal": admission_refusal}
           if admission_refusal is not None else {}),
    }
    report_path = round_directory / "report.json"
    _write_json(report_path, round_payload)
    _update_run_report(run, round_payload)
    return AutoRefineResult(
        status=status,
        message=message,
        exit_code=exit_code,
        run_directory=run,
        round_directory=round_directory,
        checkpoint_id=checkpoint_id,
        parent_checkpoint=str(parent["id"]),
        report_path=report_path,
        log_path=log_path,
        model_path=output_model,
        model_cif=model_cif,
        reflection_cif=reflection_cif,
        map_coefficients=map_coefficients,
        statistics=statistics,
        selected_as_current=selected,
    )


__all__ = [
    "AutoRefineError",
    "AutoRefineResult",
    "DATA_MANAGER_FILE_SCOPED",
    "LEGACY_EXPLICIT",
    "ReflectionPlan",
    "ReflectionSelectorPolicy",
    "anomalous_selections",
    "anomalous_scatterer_diagnostics",
    "audit_terminal_phosphate_geometry",
    "build_refine_command",
    "build_reflection_plan",
    "execute_autorefine",
    "parse_refinement_statistics",
    "reflection_selector_policy",
    "validate_refined_model",
    "write_recipe_parameters",
    "write_terminal_phosphate_protection",
]
