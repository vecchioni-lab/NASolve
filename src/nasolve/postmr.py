"""Post-MR model preparation, restraint generation, and ReadySet execution."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from collections import OrderedDict
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from math import dist, isfinite, sqrt
from pathlib import Path
from typing import Callable, Mapping, Sequence, TypeVar

from .curated_ligands import (
    CURATED_LIGANDS,
    dictionary_ideal_bond_length,
    ligand_definition,
    ligand_dictionary,
    validate_ligand_dictionary,
)
from .cif_doctor import assess_dictionaries, source_stereocentre_conflicts
from .component_normalization import (
    POLICY as COMPONENT_POLICY, PREFERRED_COMPONENTS,
    normalize_model as normalize_component_model, preparation_targets,
    target_changes as component_target_changes, validate_preferred_dictionary,
)
from .frame_postmr import frame_postmr_spec, restraint_data_directory
from .frame_secondary_overlay import (
    FrameSecondaryOverlayError, prepare_frame_modified_secondary_overlay,
)
from .model_assessment import file_sha256
from .phosphate import PhosphateError, sanitize_phosphates, requested_op3_sites
from .backbone import (
    BackboneError, ensure_five_prime_phosphates, requested_backbone_policy,
)
from .ligand_profiles import (
    AUTHORITATIVE_CODES, LINKED_PROFILE_CODES,
    combine_dictionary_inputs, effective_restraints,
    normalize_ccp4_torsion_alternates, freeze_dictionary_audits,
    _parameterized_codes,
    frozen_reference, validate_model_phosphate_policy, write_linked_profile,
)
from .phaser import recorded_phaser_model
from .run_context import artifact_reference, resolve_artifact_path
from .phenix_runtime import PhenixInstallation
from .sequence_reference import SequenceReferenceError
from .sequence_syntax import SequenceSyntaxError, sequence_residue_codes
from .sequence_family import (
    load_frozen_sequence_family, audit_sequence_family_model, sequence_family_inventory,
)


class PostMRPreparationError(RuntimeError):
    """Raised when a Phaser solution cannot be prepared safely."""


class MissingMutationParent(PostMRPreparationError):
    """The ordinary base-change route could not choose a parent for this site."""

    def __init__(self, site, current, target, message):
        super().__init__(message)
        self.site, self.current, self.target = site, current, target


@dataclass(frozen=True)
class MutationAction:
    site: str
    before: str
    after: str
    method: str
    parent_code: str | None = None
    deposition_code: str | None = None


FURANOSE_METHOD = "base-anchored-furanose"
SULFUR_METHOD = "source-placed-phosphorothioate"


@dataclass(frozen=True)
class PostMRResult:
    """A usable preparation; checked results expose their receipt and actual status.

    readyset_log is optional because the checked route retains the native logs
    through its immutable request, not a synthetic legacy log at the run root.
    """
    status: str
    message: str
    run_directory: Path
    postmr_directory: Path
    report_path: Path
    model_path: Path
    readyset_log: Path | None
    restraint_paths: tuple[Path, ...]
    readyset_status: str | None = None
    preparation_notes: tuple[str, ...] = ()


_COOT_BASES = frozenset({"DA", "DC", "DG", "DT", "A", "C", "G", "U"})
_MIRRORED_CANONICAL_CODES = {
    "DA": "0DA", "DC": "0DC", "DG": "0DG", "DT": "0DT",
    "A": "0A", "C": "0C", "G": "0G", "U": "0U",
}
_CANONICAL_NUCLEOTIDE_CODES = frozenset({
    "DA", "DC", "DG", "DT", "DU", "A", "C", "G", "U",
    *_MIRRORED_CANONICAL_CODES.values(),
})
_DNA_SEQUENCE_CODES = {"A": "DA", "C": "DC", "G": "DG", "T": "DT"}
_RNA_SEQUENCE_CODES = {"A": "A", "C": "C", "G": "G", "U": "U"}
DEFAULT_ANOMALOUS_ELEMENTS = frozenset({"I", "BR", "SE"})
_REQUIRED_PARENT_ATOM_GROUPS = (
    frozenset({"P"}),
    frozenset({"OP1", "O1P"}),
    frozenset({"OP2", "O2P"}),
    frozenset({"O5'"}),
    frozenset({"C5'"}),
    frozenset({"C4'"}),
    frozenset({"O4'"}),
    frozenset({"C3'"}),
    frozenset({"O3'"}),
    frozenset({"C2'"}),
    frozenset({"C1'"}),
)


def _read_report(run_directory: Path) -> tuple[Path, dict[str, object]]:
    run = run_directory.expanduser().resolve()
    report_path = run if run.name == "report.json" else run / "report.json"
    run = report_path.parent
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PostMRPreparationError(f"Could not read AutoMR report {report_path}: {exc}") from exc
    if not isinstance(report, dict):
        raise PostMRPreparationError(
            f"AutoMR report is not a JSON object: {report_path}"
        )
    if report.get("workflow") != "automr":
        raise PostMRPreparationError("PostMR requires a completed Phaser report")
    if report.get("stage") == "postmr" and report.get("status") == "POSTMR_READY":
        raise PostMRPreparationError(
            f"PostMR is already complete; refusing to overwrite {run / 'PostMR'}"
        )
    if report.get("stage") != "phaser":
        raise PostMRPreparationError("PostMR requires a completed Phaser report")
    return run, report


def _solution_model(run: Path, report: Mapping[str, object]) -> Path:
    model = recorded_phaser_model(run, report)
    if model is None:
        raise PostMRPreparationError("The Phaser solution PDB is missing or differs from its recorded placement")
    return model


def _site_parts(site: str) -> tuple[str, str]:
    if site.count(":") != 1:
        raise PostMRPreparationError(f"Invalid mutation site {site!r}")
    chain, resid = (part.strip() for part in site.split(":", 1))
    if not chain or not resid:
        raise PostMRPreparationError(f"Invalid mutation site {site!r}")
    return chain, resid


def _coordinate_records(path: Path) -> list[str]:
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True)
    except OSError as exc:
        raise PostMRPreparationError(f"Could not read coordinate model {path}: {exc}") from exc


def _record_identity(line: str) -> tuple[str, str, str] | None:
    if line[0:6].strip().upper() not in {"ATOM", "HETATM"} or len(line) < 27:
        return None
    chain = line[21:22].strip() or "_"
    resid = line[22:26].strip() + line[26:27].strip()
    residue = line[17:20].strip()
    return chain, resid, residue


def residue_name(path: Path, site: str) -> str:
    chain, resid = _site_parts(site)
    names = {
        identity[2]
        for line in _coordinate_records(path)
        if (identity := _record_identity(line)) is not None
        and identity[0] == chain
        and identity[1] == resid
    }
    if not names:
        raise PostMRPreparationError(f"Mutation target {site} is absent from {path.name}")
    if len(names) != 1:
        raise PostMRPreparationError(
            f"Mutation target {site} has multiple residue names: {', '.join(sorted(names))}"
        )
    return next(iter(names))


def _rewrite_codes(source: Path, destination: Path, code_map: Mapping[str, str]) -> None:
    output: list[str] = []
    for line in _coordinate_records(source):
        identity = _record_identity(line)
        if identity is not None and identity[2] in code_map:
            line = line[:17] + f"{code_map[identity[2]]:>3s}" + line[20:]
        output.append(line)
    destination.write_text("".join(output), encoding="utf-8")


def _chain_is_rna(model: Path, chain: str, residue_ids: set[str]) -> bool:
    atom_names = {
        line[12:16].strip()
        for line in _coordinate_records(model)
        if (identity := _record_identity(line)) is not None
        and identity[0] == chain
        and identity[1] in residue_ids
    }
    return "O2'" in atom_names


def _sequence_targets(
    report: Mapping[str, object],
    model: Path,
    sequences: Mapping[str, object],
) -> OrderedDict[str, str]:
    assessment = report.get("model_assessment")
    residue_ids_by_chain = (
        assessment.get("polymer_residue_ids_by_chain")
        if isinstance(assessment, Mapping) else None
    )
    if not isinstance(residue_ids_by_chain, Mapping):
        raise PostMRPreparationError(
            "Full-sequence mutation requires the frozen polymer-residue inventory"
        )
    targets: OrderedDict[str, str] = OrderedDict()
    for chain, sequence_value in sequences.items():
        if not isinstance(chain, str) or not isinstance(sequence_value, str):
            raise PostMRPreparationError("Malformed frozen sequence plan")
        residue_values = residue_ids_by_chain.get(chain)
        if not isinstance(residue_values, list) or not all(
            isinstance(value, str) for value in residue_values
        ):
            raise PostMRPreparationError(
                f"Sequence chain {chain!r} has no frozen residue inventory"
            )
        is_rna = _chain_is_rna(model, chain, set(residue_values))
        polymer = "RNA" if is_rna else "DNA"
        try:
            codes = sequence_residue_codes(
                sequence_value, polymer, context=f"Sequence for {polymer} chain {chain}"
            )
        except SequenceSyntaxError as exc:
            raise PostMRPreparationError(str(exc)) from exc
        if len(codes) != len(residue_values):
            raise PostMRPreparationError(
                f"Sequence for chain {chain} has length {len(codes)}, but the "
                f"frozen model inventory contains {len(residue_values)} residues"
            )
        for resid, code in zip(residue_values, codes):
            targets[f"{chain}:{resid}"] = code
    return targets


def _target_sites(
    report: Mapping[str, object],
    model: Path,
    *, run_directory: Path | None = None,
) -> OrderedDict[str, str]:
    plan = report.get("post_mr_plan")
    if not isinstance(plan, Mapping):
        raise PostMRPreparationError("Frozen report is missing its post-MR plan")
    try:
        family = load_frozen_sequence_family(report, run_directory)
    except SequenceReferenceError as exc:
        raise PostMRPreparationError(str(exc)) from exc
    if family is not None:
        try:
            sequence_family_inventory(
                family, model, extra_codes=tuple(_MIRRORED_CANONICAL_CODES.values()),
            )
        except SequenceReferenceError as exc:
            raise PostMRPreparationError(str(exc)) from exc
        for chain in family.reference.chains:
            observed_rna = _chain_is_rna(model, chain.chain, set(chain.residue_ids))
            if observed_rna != (chain.polymer == "RNA"):
                raise PostMRPreparationError(
                    f"Sequence-family polymer type disagrees with the model at chain {chain.chain}"
                )
        targets = OrderedDict(family.codes)
    else:
        sequences = plan.get("sequences")
        targets = (
            _sequence_targets(report, model, sequences)
            if isinstance(sequences, Mapping) and sequences
            else OrderedDict()
        )
    standard_pair = plan.get("standard_pair")
    if isinstance(standard_pair, Mapping):
        frame = report.get("frame")
        frame_name = frame.get("name") if isinstance(frame, Mapping) else None
        if not isinstance(frame_name, str):
            raise PostMRPreparationError("Standard PostMR run has no frame name")
        try:
            spec = frame_postmr_spec(frame_name)
        except KeyError as exc:
            raise PostMRPreparationError(str(exc)) from exc
        codes = standard_pair.get("ligand_codes")
        if (
            not isinstance(codes, list)
            or len(codes) != 2
            or not all(isinstance(code, str) for code in codes)
        ):
            raise PostMRPreparationError("Standard PostMR plan has no ordered ligand-code pair")
        requested = standard_pair.get("requested")
        requested_tokens = requested.split(":") if isinstance(requested, str) else []
        # Normalize only known historical aliases.  Official CCD 8RO has a
        # different sulfur-ring topology, so NASolve's 4-thiothymidine remains
        # the laboratory PDB-compatible component DE throughout refinement.
        if len(requested_tokens) == 2:
            codes = [
                (
                    "DE"
                    if token.strip() == "E" and code in {"DE", "8RO"}
                    else "DF"
                    if token.strip() == "F" and code in {"DF", "A1AAZ"}
                    else code
                )
                for token, code in zip(requested_tokens, codes)
            ]
        targets[spec.sites[0].text] = codes[0]
        targets[spec.sites[1].text] = codes[1]
    mutations = plan.get("mutations")
    if isinstance(mutations, Mapping):
        for site, request in mutations.items():
            if not isinstance(site, str) or not isinstance(request, Mapping):
                raise PostMRPreparationError("Malformed explicit mutation plan")
            code = request.get("ligand_code")
            if not isinstance(code, str):
                raise PostMRPreparationError(f"Mutation {site} has no ligand code")
            if request.get("requested") == "E" and code in {"DE", "8RO"}:
                code = "DE"
            elif request.get("requested") == "F" and code in {"DF", "A1AAZ"}:
                code = "DF"
            targets[site] = code
    if family is not None and dict(targets) != family.codes:
        raise PostMRPreparationError("Frozen sequence-family target and executable site declarations disagree")
    inputs = report.get("inputs")
    if isinstance(inputs, Mapping) and inputs.get("mirror") is True:
        targets = OrderedDict(
            (site, _MIRRORED_CANONICAL_CODES.get(code, code))
            for site, code in targets.items()
        )
    return targets


def _explicit_construction_sources(choices, targets, *, mirrored=False):
    """Validate source/temporary-parent choices without registering chemical roles."""
    if choices is None:
        return {}
    from .cif_dictionary_sites import _read
    from .cif_linked_preparation import component_values
    from .cif_stereochemistry_audit import _stereo
    from .postmr_conformation import parent_conformation_plan

    if not isinstance(choices, Mapping) or not 1 <= len(choices) <= 16:
        raise PostMRPreparationError("Require one to sixteen explicit construction sources")
    if mirrored:
        raise PostMRPreparationError("Explicit construction sources need a reviewed mirrored route")
    selected = {}
    requested = set(targets.values())
    for code, choice in choices.items():
        if (not isinstance(code, str) or re.fullmatch(r"[A-Z0-9]{1,3}", code) is None
                or code not in requested
                or code in CURATED_LIGANDS or code in _COOT_BASES
                or code in _MIRRORED_CANONICAL_CODES.values()):
            raise PostMRPreparationError("Explicit construction source must name a requested non-curated modified target")
        if not isinstance(choice, (tuple, list)) or len(choice) != 2:
            raise PostMRPreparationError("Construction choice requires (source dictionary, canonical parent)")
        dictionary, parent = choice
        if not isinstance(dictionary, (str, os.PathLike)) or not isinstance(parent, str):
            raise PostMRPreparationError("Invalid construction source path or parent")
        path = Path(dictionary).absolute()
        try:
            original = _read(path)
            validate_ligand_dictionary(code, path)
            stereo = _stereo(component_values(path, code))
            if tuple(stereo.get(n) for n in ("C1'", "C3'", "C4'")) != ('R', 'S', 'R'):
                raise ValueError("Require explicitly declared beta-D-deoxy source stereochemistry")
            plan = parent_conformation_plan(path, code, parent)
            if plan['status'] != 'MATCH_PARENT_CHI':
                raise ValueError(plan['reason'])
            if _read(path) != original:
                raise ValueError("Construction source changed during validation")
        except (OSError, UnicodeError, ValueError, KeyError) as exc:
            raise PostMRPreparationError(f"Explicit construction target {code} failed: {exc}") from exc
        selected[code] = (parent, path, original)
    return selected


def build_mutation_plan(
    report: Mapping[str, object], model: Path, *, run_directory: Path | None = None,
    construction_sources: Mapping[str, tuple[Path, str]] | None = None,
    furanose_target: tuple[str, str] | None = None,
    furanose_targets: Mapping[str, str] | None = None,
    sulfur_targets: Mapping[str, str] | None = None,
) -> tuple[MutationAction, ...]:
    """Plan ordinary mutations, optionally using exact explicit source/parent choices.

    Non-curated choices bypass catalogue lookup only for their named targets.
    Existing source DNA graph and chi-frame rules check the temporary parent;
    explicit D-deoxy stereochemistry is required. This is construction planning,
    not native dictionary qualification, target registration or base-pair intent.
    Frozen source-selection paths may be supplied without their original source.
    A selected internal furanose becomes its own construction action on the
    phosphate-prepared frame. The ordinary caller binds its qualified dictionary.
    """
    actions: list[MutationAction] = []
    raw_targets = _target_sites(report, model, run_directory=run_directory)
    try:
        targets = preparation_targets(raw_targets, model)
    except (OSError, UnicodeError, ValueError) as exc:
        raise PostMRPreparationError(f"Component target preparation failed: {exc}") from exc
    # The frozen request stays raw; these are the explicitly normalized targets
    # for a NEW PostMR derivative. Existing completed reports are not re-read
    # through this policy during checkpoint inspection or refinement.
    inputs = report.get("inputs")
    if furanose_target is not None:
        if (furanose_targets is not None or not isinstance(furanose_target, tuple)
                or len(furanose_target) != 2 or not all(isinstance(v, str) for v in furanose_target)):
            raise PostMRPreparationError("Require one unambiguous set of exact furanose targets")
        site, component = furanose_target
        furanose_targets = {site: component}
    if furanose_targets is None:
        furanose_targets = {}
    if not isinstance(furanose_targets, Mapping) or any(
            not isinstance(k, str) or not isinstance(v, str) for k, v in furanose_targets.items()):
        raise PostMRPreparationError("Require a mapping from exact furanose sites to their components")
    sugar_codes = set(furanose_targets.values())
    if furanose_targets and (
            dict(furanose_targets) != {site: code for site, code in targets.items() if code in sugar_codes}
            or (isinstance(inputs, Mapping) and inputs.get("mirror") is True)
            or sugar_codes.intersection(construction_sources or ())):
        raise PostMRPreparationError("Require one exact unmirrored furanose target per site, distinct from Coot choices")
    sulfur_targets = {} if sulfur_targets is None else sulfur_targets
    if sulfur_targets:
        if (not isinstance(sulfur_targets, Mapping)
                or any(targets.get(site) != code for site, code in sulfur_targets.items())
                or (isinstance(inputs, Mapping) and inputs.get("mirror") is True)
                or sugar_codes.intersection(sulfur_targets.values())
                or set(sulfur_targets.values()).intersection(construction_sources or ())):
            raise PostMRPreparationError("Phosphorothioate placement requires its exact, unmirrored targets and exclusive chemistry")
    if (isinstance(inputs, Mapping) and inputs.get("mirror") is True
            and (component_target_changes(raw_targets) or any(
                residue_name(model, site) in PREFERRED_COMPONENTS for site in targets))):
        raise PostMRPreparationError("Preferred-component conversion of mirrored models needs a reviewed L-sugar route")
    explicit = _explicit_construction_sources(construction_sources, targets,
        mirrored=isinstance(inputs, Mapping) and inputs.get("mirror") is True)
    for site, target in targets.items():
        if len(target) > 3:
            raise PostMRPreparationError(
                f"Target ligand {target} at {site} is registered, but a literal "
                "four/five-character code cannot fit the three-character PDB "
                "residue field; use an explicitly reviewed compatible PDB "
                "refinement code rather than truncating its identity"
            )
        current = residue_name(model, site)
        parent_code: str | None = None
        deposition_code: str | None = None
        if site in sulfur_targets:
            method = SULFUR_METHOD
        elif site in furanose_targets:
            if current == target:
                raise PostMRPreparationError("Requested furanose substitution is already present")
            method = FURANOSE_METHOD
        elif current == target:
            method = "none"
        elif PREFERRED_COMPONENTS.get(current) == target:
            # Reviewed identity heavy-atom map; no canonical scaffold hop is
            # needed to replace a source chemical definition already placed.
            method = "component-normalization"
            deposition_code = target
        elif target in _MIRRORED_CANONICAL_CODES.values():
            raise PostMRPreparationError(
                f"Mirrored mutation {site} {current}->{target} requires the guarded "
                "unmirror/Coot/remirror pathway, which is not configured yet"
            )
        elif target in _COOT_BASES:
            method = "coot-mutate-base"
        elif target in explicit:
            method = "coot-parent-overlap"
            parent_code = explicit[target][0]
        else:
            try:
                ligand = ligand_definition(target)
            except (KeyError, ValueError) as exc:
                raise MissingMutationParent(site, current, target,
                    f"Mutation {site} {current}->{target} has no usable canonical parent: {exc}"
                ) from exc
            if ligand.parent_code is None:
                raise MissingMutationParent(site, current, target,
                    f"Mutation {site} {current}->{target} has no canonical parent"
                )
            method = "coot-parent-overlap"
            parent_code = ligand.parent_code
            deposition_code = ligand.deposition_code
        actions.append(
            MutationAction(
                site,
                current,
                target,
                method,
                parent_code=parent_code,
                deposition_code=deposition_code,
            )
        )
    if explicit:
        from .cif_dictionary_sites import _read
        try:
            if any(_read(path) != data for _, path, data in explicit.values()):
                raise ValueError("Construction source changed during mutation planning")
        except (OSError, ValueError) as exc:
            raise PostMRPreparationError(str(exc)) from exc
    return tuple(actions)


def _coot_script(
    input_model: Path,
    output_model: Path,
    actions: tuple[MutationAction, ...],
    dictionary_paths: Mapping[str, Path],
    parent_models: Mapping[str, Path],
    *,
    conformation_plans: Mapping[str, dict] | None = None,
    verify_mutation_identity: bool = False,
    site_dictionary_paths: Mapping[str, Path] | None = None,
) -> str:
    # Default options preserve exact historical script generation for replay.
    from .postmr_conformation import native_helpers, native_match_lines, native_overlap_check_lines
    lines = [
        "import coot",
    ]
    if conformation_plans and any(p["status"] == "MATCH_PARENT_CHI" for p in conformation_plans.values()):
        lines.extend(native_helpers())
        if any("named_rotation" in p for p in conformation_plans.values()):
            from .postmr_named_rotation import native_rotation_helpers
            lines.extend(native_rotation_helpers())
    for code, dictionary in dictionary_paths.items():
        lines.extend([
            f"dictionary_status = coot.read_cif_dictionary({json.dumps(str(dictionary))})",
            f"print('NASOLVE_DICTIONARY', {code!r}, dictionary_status)",
            "if not dictionary_status:",
            f"    raise RuntimeError('Coot could not load the {code} dictionary')",
        ])
    lines.extend([
        f"imol = coot.handle_read_draw_molecule({json.dumps(str(input_model))})",
        "if imol < 0:",
        "    raise RuntimeError('Coot could not read the PostMR model')",
    ])
    def identity_lines(site, chain, residue, expected):
        if not verify_mutation_identity:
            return []
        return [
            f"result_name = coot.residue_name(imol, {chain!r}, {residue}, '')",
            f"print('NASOLVE_MUTATION_IDENTITY', {site!r}, {expected!r}, result_name)",
            f"if result_name != {expected!r}:",
            f"    raise RuntimeError('Coot did not produce {expected} at {site}')",
        ]
    for action in actions:
        chain, resid = _site_parts(action.site)
        try:
            residue_number = int(resid)
        except ValueError as exc:
            raise PostMRPreparationError(
                f"Coot mutation currently requires an integer residue number: {action.site}"
            ) from exc
        if action.method == "coot-mutate-base":
            lines.extend([
                (
                    "status = coot.mutate_base("
                    f"imol, {chain!r}, {residue_number}, '', {action.after!r})"
                ),
                f"print('NASOLVE_COOT_MUTATE', {action.site!r}, status)",
                "if status != 1:",
                f"    raise RuntimeError('Coot mutation failed at {action.site}')",
            ])
            lines.extend(identity_lines(action.site, chain, residue_number, action.after))
            continue
        if action.method != "coot-parent-overlap" or action.parent_code is None:
            raise PostMRPreparationError(
                f"Unsupported Coot mutation method {action.method!r} at {action.site}"
            )
        if action.before != action.parent_code:
            lines.extend([
                (
                    "status = coot.mutate_base("
                    f"imol, {chain!r}, {residue_number}, '', {action.parent_code!r})"
                ),
                f"print('NASOLVE_PARENT_MUTATE', {action.site!r}, {action.parent_code!r}, status)",
                "if status != 1:",
                f"    raise RuntimeError('Coot parent mutation failed at {action.site}')",
            ])
            lines.extend(identity_lines(action.site, chain, residue_number, action.parent_code))
        if site_dictionary_paths is not None:
            # Coot dictionaries are global by component code. Reload even a
            # fallback so an earlier site's end state cannot leak into this one.
            dictionary = site_dictionary_paths.get(action.site, dictionary_paths[action.after])
            lines.extend([
                f"dictionary_status = coot.read_cif_dictionary({json.dumps(str(dictionary))})",
                f"print('NASOLVE_SITE_DICTIONARY', {action.site!r}, {action.after!r}, dictionary_status)",
                "if not dictionary_status:",
                f"    raise RuntimeError('Coot could not load the dictionary for {action.site}')",
            ])
        lines.extend([
            f"coot.write_pdb_file(imol, {json.dumps(str(parent_models[action.site]))})",
            f"ligand_imol = coot.get_monomer_from_dictionary({action.after!r}, 0)",
            f"print('NASOLVE_MONOMER', {action.after!r}, ligand_imol)",
            "if ligand_imol < 0:",
            f"    raise RuntimeError('Coot could not build {action.after} from its dictionary')",
        ])
        plan = conformation_plans.get(action.site) if conformation_plans is not None else None
        if plan is not None:
            lines.extend(native_match_lines(plan, action.site, chain, residue_number))
        lines.extend([
            (
                "overlap_status = coot.overlap_ligands_py("
                f"ligand_imol, imol, {chain!r}, {residue_number})"
            ),
            f"print('NASOLVE_OVERLAP', {action.site!r}, overlap_status)",
            "if not overlap_status:",
            f"    raise RuntimeError('Coot overlap failed at {action.site}')",
        ])
        if plan is not None:
            lines.extend(native_overlap_check_lines(plan, action.site))
        lines.extend([
            (
                "replacement_imol = coot.add_ligand_delete_residue_copy_molecule("
                f"ligand_imol, 'A', 1, imol, {chain!r}, {residue_number})"
            ),
            f"print('NASOLVE_REPLACEMENT', {action.site!r}, replacement_imol)",
            "if replacement_imol < 0:",
            f"    raise RuntimeError('Coot replacement failed at {action.site}')",
            "imol = replacement_imol",
            f"result_name = coot.residue_name(imol, {chain!r}, {residue_number}, '')",
            f"print('NASOLVE_RESULT', {action.site!r}, result_name)",
            f"if result_name != {action.after!r}:",
            f"    raise RuntimeError('Coot produced the wrong residue at {action.site}')",
        ])
    lines.extend([
        "removed_hydrogens = coot.delete_hydrogen_atoms(imol)",
        "print('NASOLVE_REMOVED_HYDROGENS', removed_hydrogens)",
        f"coot.write_pdb_file(imol, {json.dumps(str(output_model))})",
        "coot.coot_no_state_real_exit(0)",
        "",
    ])
    return "\n".join(lines)


def _coot_identity_failure(transcript: str, actions: tuple[MutationAction, ...]) -> str | None:
    """Explain a verified residue mismatch from our own native script."""
    planned = {action.site: action for action in actions}
    for line in transcript.splitlines():
        fields = line.split()
        if len(fields) not in (3, 4) or fields[1] not in planned:
            continue
        marker, site = fields[:2]
        action = planned[site]
        if marker == "NASOLVE_MUTATION_IDENTITY" and len(fields) == 4:
            expected = action.parent_code if action.method == "coot-parent-overlap" else action.after
            if fields[2] != expected:
                continue
        elif marker == "NASOLVE_RESULT" and len(fields) == 3:
            expected = action.after
        else:
            continue
        observed = fields[-1]
        if observed != expected and re.fullmatch(r"[A-Za-z0-9_+-]{1,8}", observed):
            return f"NASolve requested {expected} at {site}, but Coot read back {observed}"
    return None


def _run_coot(
    input_model: Path,
    output_model: Path,
    actions: tuple[MutationAction, ...],
    coot_executable: Path,
    coot_directory: Path,
    environment: Mapping[str, str] | None,
    dictionary_paths: Mapping[str, Path],
    parent_models: Mapping[str, Path],
    *,
    timeout_seconds: float | None = None,
    site_dictionary_paths: Mapping[str, Path] | None = None,
    ribose_templates: Mapping[str, Path] | None = None,
) -> tuple[Path, Path]:
    if timeout_seconds is not None and (isinstance(timeout_seconds, bool) or not isfinite(timeout_seconds) or timeout_seconds <= 0):
        raise PostMRPreparationError("Coot timeout must be finite and positive")
    script = coot_directory / "mutate.py"
    log = coot_directory / "coot.log"
    from .postmr_conformation import parent_conformation_plan
    plans = {action.site: parent_conformation_plan((site_dictionary_paths or {}).get(action.site, dictionary_paths[action.after]),
        action.after, action.parent_code, recover_named_chi=True,
        **({"ribose_template": ribose_templates[action.site]} if action.site in (ribose_templates or {}) else {}))
        for action in actions
        if action.method == "coot-parent-overlap"}
    backups = coot_directory / "backups"
    backups.mkdir()
    script.write_text(
        _coot_script(
            input_model,
            output_model,
            actions,
            dictionary_paths,
            parent_models,
            conformation_plans=plans,
            verify_mutation_identity=True,
            site_dictionary_paths=site_dictionary_paths,
        ),
        encoding="utf-8",
    )
    env = dict(os.environ if environment is None else environment)
    env["COOT_BACKUP_DIR"] = str(backups)
    env["NASOLVE_COOT_INPUT"] = str(input_model)
    env["NASOLVE_COOT_OUTPUT"] = str(output_model)
    env["NASOLVE_COOT_PLAN"] = json.dumps([asdict(action) for action in actions])
    command = [
        str(coot_executable),
        "--no-graphics",
        "--no-state-script",
        "--no-startup-scripts",
        "--no-guano",
        "--script",
        str(script),
    ]
    try:
        completed = subprocess.run(
            command,
            cwd=coot_directory,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
            **({"timeout": timeout_seconds} if timeout_seconds is not None else {}),
        )
    except subprocess.TimeoutExpired as exc:
        captured = exc.stdout or ""
        if isinstance(captured, bytes):
            captured = captured.decode("utf-8", errors="replace")
        log.write_text(captured + "\nNASolve: bounded Coot construction timed out.\n", encoding="utf-8")
        raise PostMRPreparationError(
            f"Coot construction exceeded {timeout_seconds:g} seconds; inspect {log}"
        ) from exc
    except OSError as exc:
        raise PostMRPreparationError(f"Could not launch Coot: {exc}") from exc
    log.write_text(completed.stdout, encoding="utf-8")
    if completed.returncode or not output_model.is_file():
        identity_failure = _coot_identity_failure(completed.stdout, actions)
        if identity_failure:
            raise PostMRPreparationError(f"{identity_failure}. Inspect {log}")
        if not output_model.is_file():
            raise PostMRPreparationError(
                f"Coot exited with status {completed.returncode} without writing the requested model. Inspect {log}"
            )
        raise PostMRPreparationError(f"Coot mutation failed with status {completed.returncode}. Inspect {log}")
    return script, log


def _atom_identity(line: str) -> tuple[str, str, str, str] | None:
    identity = _record_identity(line)
    if identity is None or len(line) < 17:
        return None
    atom_name = line[12:16].strip()
    alternate = line[16:17].strip()
    return identity[0], identity[1], atom_name, alternate


def _canonical_atom_name(atom_name: str) -> str:
    return {"O1P": "OP1", "O2P": "OP2"}.get(atom_name, atom_name)


def _atom_element(line: str) -> str:
    return _atom_element_with_source(line)[0]


def _atom_element_with_source(line: str) -> tuple[str, str]:
    if len(line) >= 78 and line[76:78].strip():
        return line[76:78].strip().upper(), "pdb-element-column"
    letters = "".join(
        character for character in line[12:16] if character.isalpha()
    ).upper()
    for two_letter in ("BR", "SE"):
        if letters.startswith(two_letter):
            return two_letter, "atom-name-fallback"
    return letters[:1], "atom-name-fallback"


def _atom_coordinates(line: str) -> tuple[float, float, float]:
    try:
        return tuple(float(line[start:end]) for start, end in ((30, 38), (38, 46), (46, 54)))
    except ValueError as exc:
        raise PostMRPreparationError("Invalid coordinates in Coot PDB output") from exc


def scan_anomalous_candidates(
    path: Path,
    elements: frozenset[str] = DEFAULT_ANOMALOUS_ELEMENTS,
) -> list[dict[str, object]]:
    """Find configured anomalous elements within nucleotide-like residues."""
    normalized = frozenset(element.strip().upper() for element in elements)
    residues: dict[tuple[str, str, str], list[str]] = {}
    for line in _coordinate_records(path):
        identity = _record_identity(line)
        if identity is not None:
            residues.setdefault(identity, []).append(line)

    candidates: list[dict[str, object]] = []
    for (chain, resid, residue), lines in residues.items():
        atom_names = {
            atom[2]
            for line in lines
            if (atom := _atom_identity(line)) is not None
        }
        nucleotide_like = "C1'" in atom_names and bool(
            atom_names & {"C2'", "C3'", "O4'"}
        )
        if not nucleotide_like:
            continue
        for line in lines:
            atom = _atom_identity(line)
            if atom is None:
                continue
            element, source = _atom_element_with_source(line)
            if element not in normalized:
                continue
            candidates.append({
                "site": f"{chain}:{resid}",
                "residue": residue,
                "atom_name": atom[2],
                "alternate": atom[3] or None,
                "element": element,
                "element_source": source,
                "coordinates": [round(value, 3) for value in _atom_coordinates(line)],
            })
    return candidates


def _unique_named_atom(
    atoms: Mapping[tuple[str, str, str, str], str],
    chain: str,
    resid: str,
    atom_name: str,
    context: str,
) -> tuple[tuple[str, str, str, str], str]:
    matches = [
        (key, line)
        for key, line in atoms.items()
        if key[:3] == (chain, resid, atom_name)
    ]
    if len(matches) != 1:
        raise PostMRPreparationError(
            f"Expected one {atom_name} atom at {chain}:{resid} in {context}, "
            f"found {len(matches)}"
        )
    return matches[0]


def _restore_shared_parent_coordinates(
    raw_model: Path,
    output_model: Path,
    actions: tuple[MutationAction, ...],
    parent_models: Mapping[str, Path],
    dictionary_paths: Mapping[str, Path] | None = None,
    *, displacement_reference: Path | None = None, site_dictionary_paths: Mapping[str, Path] | None = None,
    ribose_templates: Mapping[str, Path] | None = None, ribose_displacement_reference: Path | None = None,
    initialize_methylated_base_b: bool = False,
    initialize_replacement_base_b: bool = False,
) -> dict[str, object]:
    """Restore supported DNA scaffolds without copying partial same-name bases.

    Explicit curated substitution/ring placements retain their declared legacy
    rule. Every other overlap uses the source connectivity and one intact base
    transport, or retains the entire raw site automatically with a note.
    """
    from tempfile import TemporaryDirectory
    from .postmr_restoration import POLICY_ID, restore_graph_site

    raw_model, output_model = Path(raw_model), Path(output_model)
    if output_model.exists() or output_model.is_symlink():
        raise FileExistsError(output_model)
    modified = tuple(a for a in actions if a.method == "coot-parent-overlap")
    if len({a.site for a in modified}) != len(modified):
        raise PostMRPreparationError("Duplicate selected restoration sites")
    records = _coordinate_records(raw_model)
    from .postmr_scaffold_displacement import HostDisplacement
    host = HostDisplacement(displacement_reference, records) if displacement_reference is not None else None
    ribose_host = (HostDisplacement(ribose_displacement_reference, records, canonical_ribose=True)
                   if ribose_displacement_reference is not None else None)
    report: dict[str, object] = {}
    special = tuple(a for a in modified if (ligand := CURATED_LIGANDS.get(a.after)) is not None
                    and (ligand.atom_substitutions or ligand.ring_substituents))
    if special:
        # Only explicit curated metadata authorizes the historical placement
        # rule; a graph failure must never fall through to name-based copying.
        with TemporaryDirectory(prefix="nasolve-curated-restoration-") as temporary:
            intermediate = Path(temporary) / "curated.pdb"
            report.update(_restore_curated_parent_coordinates(
                raw_model, intermediate, special, parent_models, dictionary_paths))
            records = _coordinate_records(intermediate)
        for action in special:
            report[action.site].update(status="CURATED_DECLARED_PLACEMENT",
                policy_id="postmr-curated-declared-placement-v1", requires_cif_review=False)
    for action in modified:
        if action in special:
            continue
        chain, resid = _site_parts(action.site)
        indices = [i for i,line in enumerate(records)
                   if (identity := _record_identity(line)) is not None and identity[:2] == (chain,resid)]
        try:
            if not dictionary_paths or action.after not in dictionary_paths:
                raise ValueError("No explicit construction source dictionary was supplied")
            if action.site not in parent_models or not action.parent_code:
                raise ValueError("No explicit canonical parent snapshot was supplied")
            parent_records = [line for line in _coordinate_records(Path(parent_models[action.site]))
                if (identity := _record_identity(line)) is not None and identity[:2] == (chain,resid)]
            replacements, item = restore_graph_site([records[i] for i in indices], parent_records,
                (site_dictionary_paths or {}).get(action.site, dictionary_paths[action.after]),
                action.after, action.parent_code, ribose_template=(ribose_templates or {}).get(action.site))
        except (OSError, ValueError, KeyError, PostMRPreparationError) as exc:
            item = {"policy_id": POLICY_ID, "component": action.after,
                "status": "RAW_SITE_RETAINED", "count": 0, "atoms": [],
                "substitutions": [], "reason": str(exc), "requires_cif_review": False,
                "notes": ["The complete raw Coot site was retained because this DNA transport rule does not support its graph or coordinate context."]}
        else:
            if action.site in (ribose_templates or {}) and ribose_host is not None:
                replacements = ribose_host.apply(replace(action, before=action.parent_code), replacements, item)
                if initialize_methylated_base_b:
                    from .postmr_base_displacement import initialize_methylated_base
                    starting = replacements
                    replacements, item["base_displacement"] = initialize_methylated_base(
                        starting, (ribose_host.original or {}).get((chain, resid), ()), item, action.site,
                        action.parent_code, ribose_templates[action.site],
                        (site_dictionary_paths or {}).get(action.site, dictionary_paths[action.after]))
                    if replacements != starting:
                        item["metadata_preserved"] = False
            elif host is not None:
                replacements = host.apply(action, replacements, item)
                if initialize_replacement_base_b:
                    from .postmr_base_displacement import initialize_replacement_base
                    starting = replacements
                    replacements, item["replacement_base_displacement"] = initialize_replacement_base(
                        starting, host, item, action,
                        (site_dictionary_paths or {}).get(action.site, dictionary_paths[action.after]))
                    if replacements != starting:
                        item["metadata_preserved"] = False
            for index,line in zip(indices,replacements):
                records[index] = line
        report[action.site] = item
    with output_model.open("x", encoding="utf-8") as handle:
        handle.write("".join(records))
    return report


def _restore_curated_parent_coordinates(
    raw_model: Path,
    output_model: Path,
    actions: tuple[MutationAction, ...],
    parent_models: Mapping[str, Path],
    dictionary_paths: Mapping[str, Path] | None = None,
) -> dict[str, object]:
    """Restore coordinates for atoms shared with each clean canonical parent."""
    modified = tuple(action for action in actions if action.method == "coot-parent-overlap")
    raw_records = _coordinate_records(raw_model)
    raw_atoms = {
        atom: line
        for line in raw_records
        if (atom := _atom_identity(line)) is not None
    }
    parent_atoms: dict[tuple[str, str, str, str], str] = {}
    parent_names: dict[str, set[str]] = {}
    for action in modified:
        parent_path = parent_models[action.site]
        if not parent_path.is_file():
            raise PostMRPreparationError(
                f"Coot did not write the canonical-parent snapshot for {action.site}"
            )
        chain, resid = _site_parts(action.site)
        names: set[str] = set()
        for line in _coordinate_records(parent_path):
            atom = _atom_identity(line)
            if atom is not None and atom[:2] == (chain, resid):
                parent_atoms[atom] = line
                names.add(atom[2])
        missing_parent = sorted(
            "/".join(sorted(group))
            for group in _REQUIRED_PARENT_ATOM_GROUPS
            if names.isdisjoint(group)
        )
        if missing_parent:
            raise PostMRPreparationError(
                f"Canonical parent at {action.site} is missing protected atom(s): "
                + ", ".join(missing_parent)
            )
        parent_names[action.site] = names

    parent_atoms_by_canonical_name: dict[
        tuple[str, str, str, str], str
    ] = {}
    for atom, line in parent_atoms.items():
        canonical_atom = (
            atom[0], atom[1], _canonical_atom_name(atom[2]), atom[3]
        )
        if canonical_atom in parent_atoms_by_canonical_name:
            raise PostMRPreparationError(
                f"Canonical parent has duplicate atom aliases at {atom[0]}:{atom[1]}: "
                f"{atom[2]}"
            )
        parent_atoms_by_canonical_name[canonical_atom] = line

    substitution_positions: dict[
        tuple[str, str, str, str],
        tuple[tuple[float, float, float], str],
    ] = {}
    substitution_reports: dict[str, list[dict[str, object]]] = {
        action.site: [] for action in modified
    }
    for action in modified:
        chain, resid = _site_parts(action.site)
        ligand = ligand_definition(action.after)
        for substitution in ligand.atom_substitutions:
            _, parent_anchor = _unique_named_atom(
                parent_atoms,
                chain,
                resid,
                substitution.anchor_atom,
                "canonical parent",
            )
            _, parent_replaced = _unique_named_atom(
                parent_atoms,
                chain,
                resid,
                substitution.parent_atom,
                "canonical parent",
            )
            _, raw_anchor = _unique_named_atom(
                raw_atoms,
                chain,
                resid,
                substitution.anchor_atom,
                "raw Coot model",
            )
            target_key, raw_target = _unique_named_atom(
                raw_atoms,
                chain,
                resid,
                substitution.target_atom,
                "raw Coot model",
            )
            raw_bond_length = dist(
                _atom_coordinates(raw_anchor), _atom_coordinates(raw_target)
            )
            if not 0.5 <= raw_bond_length <= 3.0:
                raise PostMRPreparationError(
                    f"Implausible {substitution.anchor_atom}-{substitution.target_atom} "
                    f"distance {raw_bond_length:.3f} at {action.site}"
                )
            anchor_xyz = _atom_coordinates(parent_anchor)
            replaced_xyz = _atom_coordinates(parent_replaced)
            direction = tuple(b - a for a, b in zip(anchor_xyz, replaced_xyz))
            direction_length = sqrt(sum(value * value for value in direction))
            if direction_length < 0.5:
                raise PostMRPreparationError(
                    f"Invalid parent {substitution.anchor_atom}-{substitution.parent_atom} "
                    f"vector at {action.site}"
                )
            target_xyz = tuple(
                anchor + raw_bond_length * vector / direction_length
                for anchor, vector in zip(anchor_xyz, direction)
            )
            substitution_positions[target_key] = (target_xyz, parent_replaced)
            substitution_reports[action.site].append({
                "parent_atom": substitution.parent_atom,
                "target_atom": substitution.target_atom,
                "anchor_atom": substitution.anchor_atom,
                "bond_length": round(raw_bond_length, 3),
                "placement": "canonical-parent-vector",
            })
        for substituent in ligand.ring_substituents:
            _, parent_anchor = _unique_named_atom(
                parent_atoms,
                chain,
                resid,
                substituent.anchor_atom,
                "canonical parent",
            )
            parent_neighbor_lines = [
                _unique_named_atom(
                    parent_atoms,
                    chain,
                    resid,
                    neighbor,
                    "canonical parent",
                )[1]
                for neighbor in substituent.ring_neighbors
            ]
            _, raw_anchor = _unique_named_atom(
                raw_atoms,
                chain,
                resid,
                substituent.anchor_atom,
                "raw Coot model",
            )
            target_key, raw_target = _unique_named_atom(
                raw_atoms,
                chain,
                resid,
                substituent.target_atom,
                "raw Coot model",
            )
            if dictionary_paths is None or action.after not in dictionary_paths:
                raise PostMRPreparationError(
                    f"Ideal-coordinate dictionary is required to place "
                    f"{substituent.target_atom} at {action.site}"
                )
            try:
                bond_length = dictionary_ideal_bond_length(
                    dictionary_paths[action.after],
                    substituent.anchor_atom,
                    substituent.target_atom,
                )
            except (OSError, ValueError) as exc:
                raise PostMRPreparationError(str(exc)) from exc
            if not (
                substituent.minimum_bond_length
                <= bond_length
                <= substituent.maximum_bond_length
            ):
                raise PostMRPreparationError(
                    f"Implausible ideal {substituent.anchor_atom}-"
                    f"{substituent.target_atom} distance {bond_length:.3f} "
                    f"at {action.site}"
                )
            anchor_xyz = _atom_coordinates(parent_anchor)
            neighbor_coordinates = [
                _atom_coordinates(line) for line in parent_neighbor_lines
            ]
            midpoint = tuple(
                sum(coordinate[axis] for coordinate in neighbor_coordinates) / 2.0
                for axis in range(3)
            )
            direction = tuple(
                anchor - center for anchor, center in zip(anchor_xyz, midpoint)
            )
            direction_length = sqrt(sum(value * value for value in direction))
            if direction_length < 0.5:
                names = "/".join(substituent.ring_neighbors)
                raise PostMRPreparationError(
                    f"Invalid parent {names}-{substituent.anchor_atom} ring geometry "
                    f"at {action.site}"
                )
            target_xyz = tuple(
                anchor + bond_length * vector / direction_length
                for anchor, vector in zip(anchor_xyz, direction)
            )
            substitution_positions[target_key] = (target_xyz, parent_anchor)
            substitution_reports[action.site].append({
                "target_atom": substituent.target_atom,
                "anchor_atom": substituent.anchor_atom,
                "ring_neighbors": list(substituent.ring_neighbors),
                "bond_length": round(bond_length, 3),
                "bond_length_source": "dictionary-ideal-coordinates",
                "placement": "canonical-ring-outward-bisector",
            })

    restored: dict[str, list[str]] = {action.site: [] for action in modified}
    output: list[str] = []
    for line in raw_records:
        atom = _atom_identity(line)
        if atom is not None and atom in substitution_positions:
            coordinates, parent_replaced = substitution_positions[atom]
            line = (
                line[:30]
                + "".join(f"{value:8.3f}" for value in coordinates)
                + parent_replaced[54:66]
                + line[66:]
            )
        elif atom is not None and (
            parent := parent_atoms_by_canonical_name.get((
                atom[0], atom[1], _canonical_atom_name(atom[2]), atom[3]
            ))
        ) is not None:
            if _atom_element(line) == _atom_element(parent):
                line = line[:30] + parent[30:66] + line[66:]
                site = f"{atom[0]}:{atom[1]}"
                restored[site].append(atom[2])
        output.append(line)

    for action in modified:
        restored_names = set(restored[action.site])
        missing_protected = sorted(
            "/".join(sorted(group))
            for group in _REQUIRED_PARENT_ATOM_GROUPS
            if restored_names.isdisjoint(group)
        )
        if missing_protected:
            raise PostMRPreparationError(
                f"Modified residue at {action.site} lost protected parent atom(s): "
                + ", ".join(missing_protected)
            )
    output_model.write_text("".join(output), encoding="utf-8")
    return {
        site: {
            "count": len(set(names)),
            "atoms": sorted(set(names)),
            "parent_atom_count": len(parent_names[site]),
            "substitutions": substitution_reports[site],
        }
        for site, names in restored.items()
    }


def _restore_canonical_mutation_backbones(
    source_model: Path,
    mutated_model: Path,
    output_model: Path,
    actions: tuple[MutationAction, ...],
) -> dict[str, object]:
    """Keep the original sugar/phosphate while allowing Coot to replace bases."""
    canonical_actions = tuple(
        action for action in actions if action.method == "coot-mutate-base"
    )
    if not canonical_actions:
        shutil.copyfile(mutated_model, output_model)
        return {}
    protected_names = {
        _canonical_atom_name(name)
        for group in _REQUIRED_PARENT_ATOM_GROUPS
        for name in group
    }
    source_atoms = {
        (atom[0], atom[1], _canonical_atom_name(atom[2]), atom[3]): line
        for line in _coordinate_records(source_model)
        if (atom := _atom_identity(line)) is not None
    }
    mutated_records = _coordinate_records(mutated_model)
    mutated_atoms = {
        (atom[0], atom[1], _canonical_atom_name(atom[2]), atom[3]): line
        for line in mutated_records
        if (atom := _atom_identity(line)) is not None
    }
    replacements: dict[tuple[str, str, str, str], str] = {}
    reports: dict[str, object] = {}
    for action in canonical_actions:
        chain, resid = _site_parts(action.site)
        expected = {
            key: line
            for key, line in source_atoms.items()
            if key[:2] == (chain, resid) and key[2] in protected_names
        }
        if not expected:
            raise PostMRPreparationError(
                f"Canonical mutation at {action.site} has no protected backbone atoms"
            )
        missing = sorted(
            key[2] for key in expected if key not in mutated_atoms
        )
        if missing:
            raise PostMRPreparationError(
                f"Canonical mutation at {action.site} lost original backbone atom(s): "
                + ", ".join(missing)
            )
        restored: list[str] = []
        for key, source_line in expected.items():
            mutated_line = mutated_atoms[key]
            if _atom_element(source_line) != _atom_element(mutated_line):
                raise PostMRPreparationError(
                    f"Canonical mutation changed the element of {key[2]} at {action.site}"
                )
            replacements[key] = source_line
            restored.append(key[2])
        reports[action.site] = {
            "source": "pre-Coot input model",
            "count": len(set(restored)),
            "atoms": sorted(set(restored)),
        }
    output: list[str] = []
    for line in mutated_records:
        atom = _atom_identity(line)
        key = (
            atom[0], atom[1], _canonical_atom_name(atom[2]), atom[3]
        ) if atom is not None else None
        source_line = replacements.get(key) if key is not None else None
        if source_line is not None:
            line = line[:30] + source_line[30:66] + line[66:]
        output.append(line)
    output_model.write_text("".join(output), encoding="utf-8")
    return reports


def _patch_narestraints_records(
    records: list[dict[str, object]],
    required_codes: set[str],
) -> tuple[list[dict[str, object]], list[dict[str, str]]]:
    """Apply reviewed, process-local corrections to NARestraints records."""
    patched = [dict(record) for record in records]
    corrections: list[dict[str, str]] = []
    from .component_records import resolve_component_record
    for code in sorted(required_codes):
        matches = [r for r in patched if str(r.get('Ligand code')) == code]
        if len(matches) > 1:
            try:
                selected, proof = resolve_component_record(matches, code)
            except ValueError as exc:
                raise PostMRPreparationError(str(exc)) from exc
            first = next(i for i, r in enumerate(patched) if str(r.get('Ligand code')) == code)
            patched = [r for r in patched if str(r.get('Ligand code')) != code]
            patched.insert(first, selected)
            corrections.append({'ligand_code':code,'canonical_atom':'equivalent-role-records',
                'before':str(proof['matching_records']),'after':'1','scope':'process-local'})
    correction_specs = (
        ("DF", "O2", "S1", frozenset({"S1", "S2"})),
        ("S6G", "C5", "C5", frozenset({"C5", "C5 "})),
    )
    for code, canonical_atom, expected, accepted in correction_specs:
        if code not in required_codes:
            continue
        matches = [
            record
            for record in patched
            if str(record.get("Ligand code")) == code
        ]
        if len(matches) != 1:
            raise PostMRPreparationError(
                f"NARestraints must contain exactly one {code} record, "
                f"found {len(matches)}"
            )
        record = matches[0]
        existing = str(record.get(canonical_atom))
        if existing not in accepted:
            choices = " or ".join(repr(value) for value in sorted(accepted))
            raise PostMRPreparationError(
                f"Unexpected NARestraints {code} mapping "
                f"{canonical_atom}->{existing!r}; expected {choices}"
            )
        if existing != expected:
            record[canonical_atom] = expected
            corrections.append({
                "ligand_code": code,
                "canonical_atom": canonical_atom,
                "before": existing,
                "after": expected,
                "scope": "process-local",
            })
    return patched, corrections


def _restraint_geometry_override(
    report: Mapping[str, object],
    frame_name: str | None,
) -> tuple[dict[str, str], dict[str, object] | None]:
    """Resolve a frozen standard-pair recipe override without changing identity."""
    plan = report.get("post_mr_plan")
    if not isinstance(plan, Mapping):
        raise PostMRPreparationError("Frozen report is missing its post-MR plan")
    value = plan.get("restraint_geometry_override")
    if value is None:
        return {}, None
    if not isinstance(value, Mapping):
        raise PostMRPreparationError("Frozen restraint geometry override is malformed")
    expected_fields = {
        "schema_version", "source", "requested", "base_classes",
        "scope", "changes_residue_identity",
    }
    if set(value) != expected_fields:
        raise PostMRPreparationError("Frozen restraint geometry override has unexpected fields")
    classes = value.get("base_classes")
    if (
        value.get("schema_version") != 1
        or value.get("source") != "force"
        or value.get("scope") != "standard_pair"
        or value.get("changes_residue_identity") is not False
        or not isinstance(classes, list)
        or len(classes) != 2
        or not all(
            isinstance(item, str) and re.fullmatch(r"[ATGCDBSZPKXI]", item)
            for item in classes
        )
        or value.get("requested") != ":".join(classes)
    ):
        raise PostMRPreparationError("Frozen restraint geometry override is inconsistent")
    if not isinstance(frame_name, str):
        raise PostMRPreparationError(
            "Restraint geometry override requires a configured standard frame"
        )
    try:
        spec = frame_postmr_spec(frame_name)
    except KeyError as exc:
        raise PostMRPreparationError(str(exc)) from exc
    site_classes = {
        spec.sites[0].text: classes[0],
        spec.sites[1].text: classes[1],
    }
    normalized = {
        "schema_version": 1,
        "source": "force",
        "requested": value["requested"],
        "base_classes": list(classes),
        "scope": "standard_pair",
        "sites": [spec.sites[0].text, spec.sites[1].text],
        "changes_residue_identity": False,
    }
    return site_classes, normalized


def _apply_restraint_geometry_override(
    first: object,
    second: object,
    site_classes: Mapping[str, str],
) -> tuple[object, object, dict[str, object] | None]:
    """Override only PairResidue.base_class for the intended pair."""
    if not site_classes:
        return first, second, None
    for residue in (first, second):
        if not all(hasattr(residue, name) for name in ("chain", "resid", "base_class")):
            raise PostMRPreparationError("NARestraints returned a malformed pair residue")
    first_site = f"{getattr(first, 'chain')}:{getattr(first, 'resid')}"
    second_site = f"{getattr(second, 'chain')}:{getattr(second, 'resid')}"
    force_sites = set(site_classes)
    present = {first_site, second_site} & force_sites
    if not present:
        return first, second, None
    if present != force_sites:
        raise PostMRPreparationError(
            "Forced restraint-geometry sites are not paired together in the "
            "NARestraints stretch"
        )
    before = [str(getattr(first, "base_class")), str(getattr(second, "base_class"))]
    forced_first = replace(first, base_class=site_classes[first_site])
    forced_second = replace(second, base_class=site_classes[second_site])
    audit = {
        "sites": [first_site, second_site],
        "actual_base_classes": before,
        "forced_base_classes": [
            site_classes[first_site], site_classes[second_site],
        ],
    }
    return forced_first, forced_second, audit


def _default_narestraints_builder(
    pdb: Path,
    pairs: Path,
    output: Path,
    *,
    force_classes_by_site: Mapping[str, str] | None = None,
    include_stacking: bool = True,
) -> object:
    try:
        from restraints import builder
        from restraints.base_pairs import read_base_pair_file
        from restraints.residue_library import load_residue_records
    except ImportError as exc:
        raise PostMRPreparationError("NARestraints is not installed") from exc
    required_codes = {
        identity[2]
        for line in _coordinate_records(pdb)
        if (identity := _record_identity(line)) is not None
    }
    records, corrections = _patch_narestraints_records(
        load_residue_records(), required_codes
    )
    force_classes = dict(force_classes_by_site or {})
    original_loader = builder.load_residue_records
    original_generate = None
    applications: list[dict[str, object]] = []
    builder.load_residue_records = lambda: records
    if force_classes:
        original_generate = getattr(builder, "generate_pair_restraints", None)
        if not callable(original_generate):
            raise PostMRPreparationError(
                "Installed NARestraints does not expose the pair-recipe hook "
                "required for force = restraint geometry"
            )

        def generate_with_forced_geometry(first, second, **kwargs):
            forced_first, forced_second, audit = _apply_restraint_geometry_override(
                first, second, force_classes
            )
            block = original_generate(forced_first, forced_second, **kwargs)
            if audit is not None:
                if block is None:
                    raise PostMRPreparationError(
                        "NARestraints has no recipe for the requested forced pair geometry"
                    )
                applications.append(audit)
            return block

        builder.generate_pair_restraints = generate_with_forced_geometry
    try:
        builder.build_phil_from_pdb(
            pdb,
            read_base_pair_file(pairs),
            output,
            include_stacking=include_stacking,
        )
    finally:
        builder.load_residue_records = original_loader
        if original_generate is not None:
            builder.generate_pair_restraints = original_generate
    if force_classes:
        if len(applications) != 1:
            raise PostMRPreparationError(
                "Forced restraint geometry must apply exactly once to the intended "
                f"standard pair; applied {len(applications)} time(s)"
            )
        return {
            "compatibility_corrections": corrections,
            "force_application": applications[0],
        }
    return corrections


def _modified_nucleotide_sites(path: Path) -> set[str]:
    residues: dict[tuple[str, str, str], set[str]] = {}
    for line in _coordinate_records(path):
        identity = _record_identity(line)
        atom = _atom_identity(line)
        if identity is not None and atom is not None:
            residues.setdefault(identity, set()).add(atom[2])
    return {
        f"{chain}:{resid}"
        for (chain, resid, residue), atom_names in residues.items()
        if residue not in _CANONICAL_NUCLEOTIDE_CODES
        and "C1'" in atom_names
        and bool(atom_names & {"C2'", "C3'", "O4'"})
    }


def _candidate_site(residue: object) -> str:
    chain = getattr(residue, "chain", None)
    resid = getattr(residue, "resid", None)
    if not isinstance(chain, str) or not isinstance(resid, str):
        raise PostMRPreparationError("NARestraints guesser returned a malformed residue")
    return f"{chain}:{resid}"


def _default_modified_pair_restraints_builder(
    prepared_pdb: Path,
    compatibility_pdb: Path,
    pair_output: Path,
    restraint_output: Path,
) -> dict[str, object]:
    try:
        from restraints import builder, guesser
        from restraints.base_pairs import read_base_pair_file
        from restraints.residue_library import load_residue_records
    except ImportError as exc:
        raise PostMRPreparationError("NARestraints is not installed") from exc
    modified_sites = _modified_nucleotide_sites(prepared_pdb)
    required_codes = {
        identity[2]
        for line in _coordinate_records(compatibility_pdb)
        if (identity := _record_identity(line)) is not None
    }
    records, corrections = _patch_narestraints_records(
        load_residue_records(), required_codes
    )
    original_builder_loader = builder.load_residue_records
    original_guesser_loader = guesser.load_residue_records
    builder.load_residue_records = lambda: records
    guesser.load_residue_records = lambda: records
    try:
        candidates, warnings = guesser.guess_pairs(
            compatibility_pdb,
            allow_noncanonical=True,
        )
        selected = [
            candidate
            for candidate in candidates
            if _candidate_site(candidate.first) in modified_sites
            or _candidate_site(candidate.second) in modified_sites
        ]
        guesser.write_guess(pair_output, selected)
        if selected:
            builder.build_phil_from_pdb(
                compatibility_pdb,
                read_base_pair_file(pair_output),
                restraint_output,
                include_stacking=False,
            )
    finally:
        builder.load_residue_records = original_builder_loader
        guesser.load_residue_records = original_guesser_loader
    return {
        "mode": "modified-pairs-only",
        "modified_sites": sorted(modified_sites),
        "allow_noncanonical_guessing": True,
        "include_stacking": False,
        "guesser_warnings": list(warnings),
        "guessed_pair_count": len(candidates),
        "retained_pair_count": len(selected),
        "retained_pairs": [
            {
                "first": _candidate_site(candidate.first),
                "second": _candidate_site(candidate.second),
                "recipe": str(candidate.recipe),
                "score": float(candidate.score),
                "noncanonical": bool(candidate.noncanonical),
            }
            for candidate in selected
        ],
        "compatibility_corrections": corrections,
    }


def _selection_site(text: str, base: str) -> str | None:
    match = re.search(
        rf"\b{re.escape(base)}\s*=\s*chain\s+['\"]?([^\s'\"]+)['\"]?"
        rf"\s+and\s+resid\s+([^\s}}]+)",
        text,
        re.I,
    )
    return f"{match.group(1)}:{match.group(2)}" if match else None


def _filter_scaffold_overlaps(
    source: Path,
    destination: Path,
    retained_pairs: list[Mapping[str, object]],
) -> dict[str, object]:
    """Remove project-EFF base-pair blocks superseded by generated PHIL pairs."""
    overlaps = {
        frozenset((str(pair["first"]), str(pair["second"])))
        for pair in retained_pairs
        if isinstance(pair.get("first"), str) and isinstance(pair.get("second"), str)
    }
    lines = source.read_text(encoding="utf-8").splitlines(keepends=True)
    output: list[str] = []
    removed: list[dict[str, str]] = []
    index = 0
    while index < len(lines):
        if not re.search(r"\bbase_pair\s*\{", lines[index]):
            output.append(lines[index])
            index += 1
            continue
        block: list[str] = []
        depth = 0
        started = False
        while index < len(lines):
            line = lines[index]
            block.append(line)
            depth += line.count("{") - line.count("}")
            started = started or "{" in line
            index += 1
            if started and depth == 0:
                break
        text = "".join(block)
        first = _selection_site(text, "base1")
        second = _selection_site(text, "base2")
        if first is not None and second is not None and frozenset((first, second)) in overlaps:
            removed.append({"first": first, "second": second})
        else:
            output.extend(block)
    destination.write_text("".join(output), encoding="utf-8")
    return {
        "source": str(source.resolve()),
        "output": str(destination.resolve()),
        "generated_phil_is_authoritative": True,
        "removed_overlap_count": len(removed),
        "removed_overlaps": removed,
    }


def _atom_counts(path: Path) -> tuple[int, int, int]:
    atoms = heteroatoms = hydrogens = 0
    for line in _coordinate_records(path):
        record = line[0:6].strip().upper()
        if record not in {"ATOM", "HETATM"}:
            continue
        atoms += 1
        heteroatoms += record == "HETATM"
        element = line[76:78].strip().upper() if len(line) >= 78 else ""
        atom_name = line[12:16].strip().upper()
        if element == "H" or (not element and atom_name.startswith("H")):
            hydrogens += 1
    return atoms, heteroatoms, hydrogens


def _run_readyset(
    model: Path,
    ready_set_executable: Path,
    readyset_directory: Path,
    ligand_cif: Path | Sequence[Path] | None,
    environment: Mapping[str, str] | None,
    *,
    phosphate_sites: tuple[str, ...] = (),
    allow_op3_sites: tuple[str, ...] = (),
    passthrough_sites: tuple[str, ...] = (),
    process_runner=None,
) -> tuple[Path, Path, Path | None, list[str], dict[str, object]]:
    command = [
        str(ready_set_executable),
        str(model),
        "ready_set.actions.hydrogens=False",
        "ready_set.actions.ligands=True",
        "ready_set.actions.optimise_ligand_geometry=False",
    ]
    if ligand_cif is not None:
        # ReadySet registers one molecule id per input file. Preserve the
        # existing single-file form; explicit sequences supply separate inputs.
        cifs = list(ligand_cif) if isinstance(ligand_cif, (list, tuple)) else [ligand_cif]
        if not 1 <= len(cifs) <= 64 or any(not isinstance(p, (str, Path)) for p in cifs):
            raise ValueError("Require one to 64 explicit ReadySet CIF paths")
        if len({str(p) for p in cifs}) != len(cifs):
            raise ValueError("Duplicate ReadySet CIF input")
        command.extend(f"ready_set.input.cif_file_name={p}" for p in cifs)
    log = readyset_directory / "ready_set.log"
    try:
        completed = (subprocess.run if process_runner is None else process_runner)(
            command,
            cwd=readyset_directory,
            env=dict(environment) if environment is not None else None,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
    except OSError as exc:
        raise PostMRPreparationError(f"Could not launch ReadySet: {exc}") from exc
    log.write_text(completed.stdout, encoding="utf-8")
    updated = readyset_directory / f"{model.stem}.updated.pdb"
    generated_cif = readyset_directory / f"{model.stem}.ligands.cif"
    if completed.returncode:
        raise PostMRPreparationError(
            f"ReadySet failed with status {completed.returncode}; inspect {log}"
        )
    readyset_source = updated
    readyset_output_mode = "updated-model"
    if not updated.is_file():
        if re.search(r"\bNo unknown residues\b", completed.stdout, re.I):
            # Phenix 2.2 may return success without writing an updated PDB when
            # ReadySet has nothing to modify. Preserve the already-prepared
            # model, but still run the same phosphate and atom-count audits.
            readyset_source = model
            readyset_output_mode = "successful-noop"
        else:
            raise PostMRPreparationError(
                "ReadySet exited successfully but did not write its expected updated model; "
                f"inspect {log}"
            )
    before = _atom_counts(model)
    raw_counts = _atom_counts(readyset_source)
    if raw_counts[2]:
        raise PostMRPreparationError(
            f"ReadySet added {raw_counts[2]} hydrogen atom(s) despite hydrogens=False"
        )
    checked = readyset_directory / f"{model.stem}.phosphate_checked.pdb"
    try:
        phosphate_audit = sanitize_phosphates(
            readyset_source, checked, reference_model=model, check_sites=phosphate_sites,
            allow_op3_sites=allow_op3_sites, passthrough_sites=passthrough_sites,
        )
        phosphate_audit["readyset_output_mode"] = readyset_output_mode
    except PhosphateError as exc:
        raise PostMRPreparationError(f"ReadySet phosphate validation failed: {exc}") from exc
    after = _atom_counts(checked)
    if after[:2] != before[:2]:
        raise PostMRPreparationError(
            "ReadySet changed the total or HETATM atom count unexpectedly"
        )
    return checked, log, generated_cif if generated_cif.is_file() else None, command, phosphate_audit


def _require_generic_parameterization(
    sources: Mapping[str, Mapping[str, object]],
    generated_cif: Path | None,
    readyset_log: Path,
    *,
    failure_report: Path | None = None,
    source_components: Sequence[dict] = (),
) -> None:
    """Quarantine unusable generated numerics for generic source-only graphs.

    Every source-only input must be backed by usable ReadySet numerical rows
    of the same ID, including named curated chemical sources. A catalogue or
    curated designation does not supply numerical restraint qualification.
    Dictionary assessment elsewhere remains report-only. This generation gate
    never edits targets, adopts a candidate or judges supplier chemical identity.
    """
    required = sorted(code for code, source_info in sources.items()
                      if not source_info["parameterized"])
    if not required:
        return  # Explicit parameterized inputs have established precedence.
    parse_error = None
    try:
        generated = (
            _parameterized_codes(generated_cif)
            if generated_cif is not None else set()
        )
    except (OSError, ValueError, TypeError) as exc:
        generated = set()
        parse_error = type(exc).__name__
    assessment = assess_dictionaries([generated_cif], stage="postmr-generated") if generated_cif else None
    findings = assessment["findings"] if assessment else []
    components = {component["component_id"] for component in assessment["components"]} if assessment else set()
    conflicts = source_stereocentre_conflicts(source_components, assessment["components"],
                                               planes=True, bonds=True) if assessment else []
    stereo_failures = {code: [r for r in conflicts if r["component_id"] == code and
                              (r["code"] == "aromatic-bond-at-source-stereocentre" or
                               r["measurements"].get("plane_as_tight_as_local_bonds"))] for code in required}
    affected = []
    for code in required:
        selected = [finding for finding in findings if finding.get("component_id") == code
                    and finding["rule_id"] == "NUM-01"]
        failures = [finding for finding in selected if finding["status"] in {"FAIL", "ERROR"}]
        if code in generated and not failures and not stereo_failures[code]:
            continue
        reasons = failures
        if code not in generated:
            reasons = [finding for finding in selected
                       if finding["status"] in {"FAIL", "ERROR", "REVIEW", "NOT_RUN"}]
            missing = generated_cif is None or not generated_cif.is_file()
            reason_code = ("missing-generated-dictionary" if missing else
                           "missing-generated-component" if code not in components else
                           "unusable-numerical-parameterization")
            reasons = [{"rule_id": "GEN-01", "status": "FAIL", "code": reason_code,
                        "message": "The required generated component does not satisfy the numerical parameterization gate.",
                        "measurements": {"component_id": code, "parse_error_type": parse_error}},
                       *reasons]
        affected.append({"component_id": code, "legacy_parameterization_passed": code in generated,
                         "reasons": reasons + stereo_failures[code]})
    if not affected:
        return
    if failure_report is not None:
        policy = "generic-generated-numerics-v2"
        if any(stereo_failures.values()):
            policy = "generic-generated-source-planes-v3"
        if any(r["code"] == "aromatic-bond-at-source-stereocentre"
               for rows in stereo_failures.values() for r in rows):
            policy = "generic-generated-source-stereochemistry-v4"
        payload = {"schema_version": 1, "audit_kind": "readyset_generic_generation_failure",
                   "status": "QUARANTINED", "policy": policy,
                   "affected_components": affected, "assessment": assessment,
                   "action": "regenerate-whole-component-from-frozen-chemical-source",
                   "input_handling": "Original source and generated CIFs are preserved; no target numbers were patched."}
        try:
            with failure_report.open("x", encoding="utf-8") as handle:
                handle.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
        except OSError as exc:
            raise PostMRPreparationError(
                "ReadySet could not supply usable parameterized ligand restraints for "
                + ", ".join(item["component_id"] for item in affected)
                + f"; cannot write exclusive generation-failure receipt {failure_report}: {exc}. "
                "Original CIFs and any existing receipt are preserved."
            ) from exc
    diagnostics = []
    for item in affected:
        for finding in item["reasons"]:
            details = finding["measurements"]
            atoms = "–".join(details.get("atoms", []))
            key = finding["code"]
            if key == "missing-generated-dictionary":
                description = "numerical output dictionary is absent"
            elif key == "missing-generated-component":
                description = "generated dictionary omits the component"
            elif key == "coincident-bonded-heavy-atoms":
                description = f"coincident bonded heavy atoms {atoms} in {details['coordinate_set']}"
            elif key in {"plane-through-source-stereocentre", "aromatic-bond-at-source-stereocentre"}:
                description = finding["message"]
            elif key in {"numeric-domain-violation", "invalid-numeric-value"}:
                raw = details.get("value")
                try:
                    value = float(raw)
                    adjective = "non-finite" if not isfinite(value) else "zero" if value == 0 else "invalid"
                except (ValueError, TypeError, OverflowError):
                    adjective = "unusable"
                description = f"{adjective} numerical parameter {atoms} {details.get('field')}={raw}"
            else:
                description = key
            diagnostics.append(f"{item['component_id']}: {description}")
    raise PostMRPreparationError(
        "ReadySet could not supply usable parameterized ligand restraints for "
        + ", ".join(item["component_id"] for item in affected)
        + "; " + "; ".join(diagnostics)
        + ". Regenerate the affected whole component dictionary from its frozen chemical source; "
        "do not patch individual target numbers. Original CIFs are preserved; "
        + f"inspect {readyset_log}"
        + (f" and {failure_report}" if failure_report is not None else "")
    )


def _write_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _cif_doctor_assessment(
    paths: list[Path], run: Path, *, stage: str, model: Path | None = None,
) -> dict[str, object]:
    """Attach exact portable references to a read-only dictionary assessment."""
    assessment = assess_dictionaries(paths, stage=stage, model=model)
    inputs = []
    for index, path in enumerate(paths):
        item = assessment["inputs"][index]
        reference = frozen_reference(path, run)
        if any(item.get(key) != reference[key] for key in ("sha256", "size")):
            raise PostMRPreparationError(
                f"Dictionary input changed while binding CIF Doctor assessment: {path}"
            )
        inputs.append({**item, **reference})
    assessment["inputs"] = inputs
    if model is not None:
        item = assessment.get("model") or {}
        reference = frozen_reference(model, run)
        if any(item.get(key) != reference[key] for key in ("sha256", "size")):
            raise PostMRPreparationError(
                f"Model changed while binding CIF Doctor assessment: {model}"
            )
        assessment["model"] = {**item, **reference}
    return assessment


def _cif_doctor_receipt(
    path: Path, assessment: Mapping[str, object], run: Path,
) -> dict[str, object]:
    """Describe the report without turning findings into a readiness gate."""
    from .cif_doctor_selection import assessment_report_summary

    return {
        "report": frozen_reference(path, run),
        "status": assessment["status"],
        "summary": assessment["summary"],
        "solution_report": assessment_report_summary(assessment),
    }


def _construction_site_dictionaries(actions, dictionaries, choices, passthrough_sites=()):
    """Check an explicit site mapping; numerical/context qualification is upstream."""
    from .cif_dictionary_sites import _read
    from .postmr_conformation import parent_conformation_plan
    if not isinstance(choices, Mapping) or not choices:
        raise PostMRPreparationError("Require a nonempty site dictionary mapping")
    by_site = {a.site: a for a in actions}
    selected = {}
    try:
        snapshots = {Path(p).absolute(): _read(p) for p in dictionaries.values()}
        for site, value in choices.items():
            action = by_site.get(site)
            if (action is None or action.method != 'coot-parent-overlap'
                    or action.after in CURATED_LIGANDS or site in passthrough_sites):
                raise ValueError("Site dictionaries require selected non-curated overlap sites")
            path = Path(value).absolute()
            data = _read(path)
            if path in snapshots and snapshots[path] != data:
                raise ValueError("Site dictionary changed during validation")
            snapshots[path] = data
            validate_ligand_dictionary(action.after, path)
            plan = parent_conformation_plan(path, action.after, action.parent_code)
            if plan['status'] != 'MATCH_PARENT_CHI':
                raise ValueError(plan['reason'])
            if _read(path) != data:
                raise ValueError("Site dictionary changed during validation")
            selected[site] = path
        if any(_read(path) != data for path, data in snapshots.items()):
            raise ValueError("Site dictionary changed during validation")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise PostMRPreparationError(f"Invalid site dictionary choice: {exc}") from exc
    return selected, snapshots


def _check_constructed_site_dictionaries(model, actions, dictionaries, choices, snapshots):
    """Check the actual Coot atoms; a global same-code cache is not authority."""
    from .cif_dictionary_sites import _read
    from .cif_construction_provenance import _pdb_inventory
    from .cif_linked_preparation import atom_rows, component_values
    try:
        if any(_read(p) != data for p, data in snapshots.items()):
            raise ValueError("Construction dictionary changed during Coot execution")
        inventory = _pdb_inventory(model)
        for action in actions:
            if action.method != 'coot-parent-overlap':
                continue
            dictionary = choices.get(action.site, dictionaries[action.after])
            atoms = atom_rows(component_values(dictionary, action.after))
            expected = {name: row['type_symbol'].upper() for name, row in atoms.items()
                        if row['type_symbol'].upper() not in {'H', 'D'}}
            selected = [(key, row) for key, row in inventory.items()
                        if key[0]+':'+key[1]+key[2] == action.site]
            actual = {key[-1]: row['element'] for key, row in selected}
            if (actual != expected or len(actual) != len(selected)
                    or any(key[3] or row['code'] != action.after for key, row in selected)):
                raise ValueError("Coot atom inventory differs from the selected dictionary at " + action.site)
    except (OSError, ValueError, KeyError) as exc:
        raise PostMRPreparationError(str(exc)) from exc


def construct_postmr_model(
    input_model: Path,
    actions: tuple[MutationAction, ...],
    dictionary_paths: Mapping[str, Path],
    output_model: Path,
    *,
    coot_executable: Path | None = None,
    environment: Mapping[str, str] | None = None,
    coot_directory: Path | None = None,
    inherit_scaffold_b: bool = False,
    initialize_methylated_base_b: bool = False,
    initialize_replacement_base_b: bool = False,
    reference_model: Path | None = None,
    timeout_seconds: float | None = None,
    allow_op3_sites: tuple[str, ...] = (),
    passthrough_sites: tuple[str, ...] = (),
    canonical_seed_dictionaries: Mapping[str, tuple[Path, Path]] | None = None,
    site_dictionary_paths: Mapping[str, Path] | None = None,
) -> dict[str, object]:
    """Run the ordinary PostMR Coot construction stage without MR/MTZ state.

    This shared stage writes a separate model and retains raw output and parent
    snapshots. Existing phosphate policy proves only selected internal OP3
    context deletion before intact-base transport. It does not run NARestraints, ReadySet,
    optimization, or claim a completed PostMR run. The optional external-process
    budget leaves default production invocation behavior unchanged. Explicit
    canonical_seed_dictionaries maps a site to (incoming source, canonical template).
    It prepares a frozen canonical seed before this same Coot stage; ordinary
    context/restoration still uses the original model and declared actions.
    Optional site_dictionary_paths selects exact dictionaries per overlap site;
    Coot reloads them before each monomer and actual heavy-atom inventories must
    agree. The same choices feed context/restoration and are returned for lineage.
    Their upstream source/end-state/numerical qualification remains separate.
    Fresh ordinary PostMR sets inherit_scaffold_b to carry isotropic B factors
    from the original model for coordinate-identical restored scaffold atoms.
    initialize_methylated_base_b also initializes a graph-verified newly placed
    methylated base from its canonical ribose parent. Fresh ordinary PostMR also
    enables initialize_replacement_base_b: a complete, uniformly seeded DNA base
    receives its canonical host nucleotide's median B. Restored scaffold B stays
    exact. This is a starting estimate; XYZ/B refinement remains free afterward.
    """
    if (initialize_methylated_base_b or initialize_replacement_base_b) and not inherit_scaffold_b:
        raise PostMRPreparationError("Base displacement initialization needs the verified host scaffold")
    if any(action.method == FURANOSE_METHOD for action in actions):
        raise PostMRPreparationError("Whole-furanose construction requires the ordinary phosphate-prepared frame")
    input_model, output_model = Path(input_model), Path(output_model)
    reference_model = Path(reference_model) if reference_model is not None else input_model
    if output_model.exists() or output_model.is_symlink():
        raise FileExistsError(output_model)
    inputs = [input_model, reference_model, *map(Path, dictionary_paths.values())]
    if output_model.resolve() in {p.resolve() for p in inputs}:
        raise PostMRPreparationError("Construction output must be separate from every input")
    coot_actions = tuple(a for a in actions if a.method in {"coot-mutate-base", "coot-parent-overlap"})
    if len({a.site for a in coot_actions}) != len(coot_actions):
        raise PostMRPreparationError("Duplicate Coot construction sites")
    site_options, site_snapshots = {}, {}
    if site_dictionary_paths is not None:
        site_dictionary_paths, site_snapshots = _construction_site_dictionaries(
            coot_actions, dictionary_paths, site_dictionary_paths, passthrough_sites)
        site_options = {"site_dictionary_paths": site_dictionary_paths}
        inputs.extend(site_dictionary_paths.values())
        if output_model.resolve() in {p.resolve() for p in inputs}:
            raise PostMRPreparationError("Construction output must be separate from site dictionaries")
    seed_plan = None
    if canonical_seed_dictionaries is not None:
        from .postmr_canonical_input import canonical_input_plan
        seed_plan = canonical_input_plan(coot_actions, canonical_seed_dictionaries, passthrough_sites)
        inputs.extend(p for _, source, template in seed_plan for p in (source, template))
        if output_model.resolve() in {p.resolve() for p in inputs}:
            raise PostMRPreparationError("Construction output must be separate from seed dictionaries")
    output_model.parent.mkdir(parents=True, exist_ok=True)
    if not coot_actions:
        with output_model.open("xb") as handle:
            handle.write(input_model.read_bytes())
        return {"model": output_model, "raw_model": None, "geometry_model": None,
                "parent_models": {}, "coot_log": None, "coordinate_restoration": {},
                "restoration_input": None, "context_receipt": None,
                "context_shadow": None, "context_sanitized_shadow": None, "context_rechecked_model": None}
    if coot_executable is None:
        sites = ", ".join(a.site for a in coot_actions)
        raise PostMRPreparationError(f"Coot is required for supported mutation site(s) {sites}")
    overlap_actions = tuple(a for a in coot_actions if a.method == "coot-parent-overlap")
    canonical_actions = tuple(a for a in coot_actions if a.method == "coot-mutate-base")
    coot_directory = Path(coot_directory) if coot_directory is not None else output_model.parent / "Coot"
    raw_model = output_model.with_name(output_model.stem + "_raw.pdb")
    geometry_model = output_model.with_name(output_model.stem + "_geometry.pdb")
    parent_models = {a.site: coot_directory / f"parent_{a.site.replace(':', '_')}_{a.parent_code}.pdb"
                     for a in overlap_actions}
    for path in [raw_model, geometry_model, coot_directory / "mutate.py",
                 coot_directory / "coot.log", *parent_models.values()]:
        if path.exists() or path.is_symlink():
            raise FileExistsError(path)
        if path.resolve() in {p.resolve() for p in inputs}:
            raise PostMRPreparationError("Construction intermediates must be separate from every input")
    coot_dictionaries = {a.after: Path(dictionary_paths[a.after]) for a in overlap_actions}
    coot_directory.mkdir(parents=True, exist_ok=True)
    native_input, native_actions, seeded = input_model, coot_actions, None
    ribose_options = {}
    if seed_plan is not None:
        from .postmr_canonical_input import prepare_canonical_parent_input
        seeded = prepare_canonical_parent_input(input_model, seed_plan, coot_directory / "canonical_seeds")
        native_input = seeded["model"]
        from .postmr_canonical_input import frozen_ribose_templates
        ribose_templates = frozen_ribose_templates(seeded)
        if ribose_templates:
            ribose_options["ribose_templates"] = ribose_templates
        selected = {a.site for a, _, _ in seed_plan}
        native_actions = tuple(replace(a, before=a.parent_code) if a.site in selected else a
                               for a in coot_actions)
    _, coot_log = _run_coot(native_input, raw_model, native_actions, coot_executable,
        coot_directory, environment, coot_dictionaries, parent_models,
        **({"timeout_seconds": timeout_seconds} if timeout_seconds is not None else {}), **site_options, **ribose_options)
    if ribose_options:
        from .postmr_canonical_input import verify_native_ribose_parents
        verify_native_ribose_parents(seeded, parent_models)
    if site_dictionary_paths is not None:
        _check_constructed_site_dictionaries(raw_model, coot_actions, dictionary_paths,
            site_dictionary_paths, site_snapshots)
    from .postmr_context import (COMPONENT_PADDING_POLICY_ID, CANONICAL_SERIAL_POLICY_ID,
                                 prepare_construction_context)
    context = prepare_construction_context(raw_model, reference_model, coot_actions,
        dictionary_paths, parent_models, output_model.with_name(output_model.stem + "_context.pdb"),
        allow_op3_sites=allow_op3_sites, passthrough_sites=passthrough_sites,
        serial_identity_policy=COMPONENT_PADDING_POLICY_ID,
        canonical_serial_policy=CANONICAL_SERIAL_POLICY_ID, **site_options, **ribose_options)
    restoration_input = context["model"]
    restoration_options = {**site_options, **ribose_options}
    if inherit_scaffold_b:
        restoration_options["displacement_reference"] = reference_model
        if initialize_replacement_base_b:
            restoration_options["initialize_replacement_base_b"] = True
        if ribose_options:
            restoration_options["ribose_displacement_reference"] = native_input
            if initialize_methylated_base_b:
                restoration_options["initialize_methylated_base_b"] = True
    restoration_actions = tuple(a for a in overlap_actions if a.site not in passthrough_sites)
    if restoration_actions:
        restoration = _restore_shared_parent_coordinates(restoration_input, geometry_model,
            restoration_actions, parent_models, dictionary_paths, **restoration_options)
    else:
        shutil.copyfile(restoration_input, geometry_model)
        restoration = {}
    for action in overlap_actions:
        if action.site in passthrough_sites:
            restoration[action.site] = {"status": "RAW_SITE_RETAINED", "count": 0,
                "atoms": [], "substitutions": [], "requires_cif_review": False,
                "reason": "Frozen experimental backbone passthrough is preserved.",
                "notes": ["The raw site was retained under its explicit frozen backbone policy."]}
    if canonical_actions:
        restoration.update(_restore_canonical_mutation_backbones(reference_model,
            geometry_model, output_model, canonical_actions))
    else:
        shutil.copyfile(geometry_model, output_model)
    rechecked = None
    if context["receipt"]["status"] == "CONTEXT_PREPARED":
        rechecked = output_model.with_name(output_model.stem + "_context_rechecked.pdb")
        if rechecked.exists() or rechecked.is_symlink():
            raise FileExistsError(rechecked)
        try:
            final_check = sanitize_phosphates(output_model, rechecked, reference_model=reference_model,
                check_sites=tuple(row["site"] for row in context["receipt"]["removed_atoms"]),
                allow_op3_sites=allow_op3_sites, passthrough_sites=passthrough_sites)
            if final_check["removed"] or rechecked.read_bytes() != output_model.read_bytes():
                raise PhosphateError("Final context recheck changed the restored model")
        except (OSError, ValueError) as exc:
            # Roll back only the new context stage. Replay the established
            # curated/canonical restoration from immutable raw Coot records so
            # a failed new proof cannot discard their legitimate behavior.
            rollback_geometry = output_model.with_name(output_model.stem + "_context_rollback_geometry.pdb")
            if restoration_actions:
                restoration = _restore_shared_parent_coordinates(raw_model, rollback_geometry,
                    restoration_actions, parent_models, dictionary_paths, **restoration_options)
            else:
                shutil.copyfile(raw_model, rollback_geometry)
                restoration = {}
            for action in overlap_actions:
                if action.site in passthrough_sites:
                    restoration[action.site] = {"status": "RAW_SITE_RETAINED", "count": 0,
                        "atoms": [], "substitutions": [], "requires_cif_review": False,
                        "reason": "Frozen experimental backbone passthrough is preserved.",
                        "notes": ["The raw site was retained under its explicit frozen backbone policy."]}
            if canonical_actions:
                restoration.update(_restore_canonical_mutation_backbones(reference_model,
                    rollback_geometry, output_model, canonical_actions))
            else:
                shutil.copyfile(rollback_geometry, output_model)
            attempted_geometry = geometry_model
            geometry_model = rollback_geometry
            rechecked = rechecked if rechecked.is_file() else None
            restoration_input = raw_model
            context["receipt"].update(status="RAW_CONTEXT_RETAINED", reason=str(exc),
                attempted_serial_repairs=context["receipt"]["serial_repairs"],
                attempted_removed_atoms=context["receipt"]["removed_atoms"],
                serial_repairs=[], removed_atoms=[],
                restoration_input_sha256=file_sha256(raw_model),
                attempted_geometry_sha256=file_sha256(attempted_geometry),
                notes=["The new context changes were discarded after final phosphate revalidation failed; established ordinary restoration was retained."])
            if "canonical_serial_scope" in context["receipt"]:
                context["receipt"]["attempted_canonical_serial_scope"] = context["receipt"].pop("canonical_serial_scope")
        else:
            context["receipt"]["final_sanitizer_recheck"] = final_check
    result = {"model": output_model, "raw_model": raw_model, "geometry_model": geometry_model,
            "parent_models": parent_models, "coot_log": coot_log,
            "coordinate_restoration": restoration, "restoration_input": restoration_input,
            "context_receipt": context["receipt"], "context_shadow": context["shadow"],
            "context_sanitized_shadow": context["sanitized_shadow"], "context_rechecked_model": rechecked}

    if seeded is not None:
        result["canonical_parent_input"] = seeded
    if site_dictionary_paths is not None:
        from .cif_dictionary_sites import _read
        if any(_read(p) != data for p, data in site_snapshots.items()):
            raise PostMRPreparationError("Construction dictionary changed before return")
        result["site_dictionary_paths"] = site_dictionary_paths
    return result


@dataclass(frozen=True)
class _PreparedDictionaryInputs:
    """Live ordinary-stage boundary, never a separate artifact or process owner."""
    run_directory: Path
    run_report: dict
    model_path: Path
    components: tuple[str, ...]
    supplementary_phils: tuple[Path, ...]
    furanose_entry_id: str | None = None
    explicit_na_policy: Path | None = None
    phosphorothioates: dict | None = None
    furanose_entries: dict[str, str] | None = None


_PostMRReturn = TypeVar("_PostMRReturn")


def _selected_postmr_environment(ready_set_executable, phenix_installation, environment):
    """Validate the supplied installation without rediscovery or filesystem writes."""
    if phenix_installation is not None:
        try:
            selected_ready = Path(phenix_installation.executables["phenix.ready_set"]).expanduser().resolve(strict=True)
            if selected_ready != Path(ready_set_executable).expanduser().resolve(strict=True):
                raise ValueError("ReadySet dispatcher differs")
            selected_environment = dict(phenix_installation.environment)
            if environment is not None and dict(environment) != selected_environment:
                raise ValueError("Execution environment differs")
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            raise PostMRPreparationError(f"PostMR selected Phenix configuration is inconsistent: {exc}") from exc
        environment = selected_environment
    return environment


def prepare_postmr(
    run_directory: Path,
    ready_set_executable: Path,
    *,
    phenix_installation: PhenixInstallation | None = None,
    checked_preparation: bool = False,
    automatic_plane_support: bool = False,
    bond_targets: dict | None = None,
    automatic_bond_targets: bool = False,
    dictionary_input_policy: str | None = None,
    locked_sugar_site: str | tuple[str, ...] | None = None,
    coot_executable: Path | None = None,
    environment: Mapping[str, str] | None = None,
    allow_mr_review: bool = False,
    modified_pairs_only: bool = False,
    restraint_scope: str | None = None,
    exclude_secondary_sites: tuple[str, ...] = (),
    allow_unreviewed_backbone: bool = False,
    data_root: Path | None = None,
    narestraints_builder: Callable[[Path, Path, Path], object] | None = None,
    modified_pair_builder: Callable[[Path, Path, Path, Path], object] | None = None,
) -> PostMRResult:
    """Prepare a Phaser solution through the established or explicit checked route.

    Checked preparation uses the existing immutable request and publishes one
    review checkpoint. Partial work must continue through its saved owner, never
    by repeating this constructor. The default and explicit-path API stay intact.
    Explicit bond_targets requires the checked route and names source-neighborhood
    atom pairs, not target lengths. The selected native library supplies any
    supported reference; qualification and independently checked fallback remain.
    Alternatively automatic_bond_targets requests source/library-selected proposals
    through that same owner. Both choices require the checked route and cannot mix.
    """
    if type(checked_preparation) is not bool:
        raise PostMRPreparationError('checked_preparation must be a boolean')
    if type(automatic_plane_support) is not bool:
        raise PostMRPreparationError('automatic_plane_support must be a boolean')
    if automatic_plane_support and not checked_preparation:
        raise PostMRPreparationError('automatic_plane_support requires checked_preparation')
    from .cif_prepared_bond_discovery import bond_discovery_fields
    try:
        bond_discovery_fields(automatic_bond_targets,bond_targets)
    except ValueError as exc:
        raise PostMRPreparationError(str(exc)) from exc
    if automatic_bond_targets and not checked_preparation:
        raise PostMRPreparationError('automatic_bond_targets requires checked_preparation')
    if bond_targets is not None:
        if not checked_preparation:
            raise PostMRPreparationError('bond_targets requires checked_preparation')
        from .cif_prepared_repair_execution import _bond_target_declarations
        try:
            bond_targets = _bond_target_declarations(bond_targets)
        except ValueError as exc:
            raise PostMRPreparationError(str(exc)) from exc
    if locked_sugar_site is not None and not checked_preparation:
        raise PostMRPreparationError('locked_sugar_site requires checked_preparation')
    from .cif_generation_input import ordinary_generation_options
    try:
        generation_options = ordinary_generation_options(dictionary_input_policy)
    except ValueError as exc:
        raise PostMRPreparationError(str(exc)) from exc
    if generation_options and not checked_preparation:
        raise PostMRPreparationError('dictionary_input_policy requires checked_preparation')
    options = dict(coot_executable=coot_executable, allow_mr_review=allow_mr_review,
        modified_pairs_only=modified_pairs_only, restraint_scope=restraint_scope,
        allow_unreviewed_backbone=allow_unreviewed_backbone, data_root=data_root,
        narestraints_builder=narestraints_builder, modified_pair_builder=modified_pair_builder)
    if exclude_secondary_sites:
        options['exclude_secondary_sites'] = exclude_secondary_sites
    if checked_preparation:
        if phenix_installation is None:
            raise PostMRPreparationError('Checked preparation requires a selected Phenix installation')
        _selected_postmr_environment(ready_set_executable, phenix_installation, environment)
        from .cif_ordinary_postmr import prepare_published_postmr
        from .campaigns import CampaignError
        from .checkpoints import CheckpointError
        try:
            return prepare_published_postmr(run_directory, phenix_installation,
                **({"locked_sugar_site": locked_sugar_site} if locked_sugar_site is not None else {}),
                **({"automatic_plane_support": True} if automatic_plane_support else {}),
                **({"bond_targets": bond_targets} if bond_targets is not None else {}),
                **({"automatic_bond_targets": True} if automatic_bond_targets else {}),
                **({"generation_options": generation_options} if generation_options else {}), **options)
        except (OSError, ValueError, CampaignError, CheckpointError) as exc:
            raise PostMRPreparationError(f'Checked preparation could not complete: {exc}') from exc
    return _prepare_postmr(run_directory, ready_set_executable,
        phenix_installation=phenix_installation, environment=environment, **options)


def _prepare_postmr(
    run_directory: Path,
    ready_set_executable: Path,
    *,
    phenix_installation: PhenixInstallation | None = None,
    coot_executable: Path | None = None,
    environment: Mapping[str, str] | None = None,
    allow_mr_review: bool = False,
    modified_pairs_only: bool = False,
    restraint_scope: str | None = None,
    exclude_secondary_sites: tuple[str, ...] = (),
    allow_unreviewed_backbone: bool = False,
    data_root: Path | None = None,
    narestraints_builder: Callable[[Path, Path, Path], object] | None = None,
    modified_pair_builder: Callable[[Path, Path, Path, Path], object] | None = None,
    _dictionary_handler: Callable[[_PreparedDictionaryInputs], _PostMRReturn] | None = None,
    _construction_inputs: dict | None = None,
    _furanose_input=None,
    _missing_parent_selector=None,
) -> PostMRResult | _PostMRReturn:
    """Prepare a completed Phaser solution without modifying the MR outputs.

    CLI/campaign callers retain their selected Phenix installation. Explicit-path
    callers remain supported without one. When supplied, its ReadySet dispatcher
    and environment must agree before any preparation output is created; the
    existing cache adapter consumes that same installation without rediscovery.
    This does not enable the separate owned repair/adoption engine.
    """
    if any(v is not None for v in (_construction_inputs, _furanose_input, _missing_parent_selector)) and _dictionary_handler is None:
        raise PostMRPreparationError("Explicit projected construction requires the owned dictionary request")
    environment = _selected_postmr_environment(ready_set_executable, phenix_installation, environment)
    run, report = _read_report(run_directory)
    from .phosphorothioate_recipe import frozen_phosphorothioate_inputs
    try:
        sulfur = frozen_phosphorothioate_inputs(run, report)
    except (OSError, ValueError) as exc:
        raise PostMRPreparationError(f"Phosphorothioate recipe cannot be reopened: {exc}") from exc
    if sulfur and _dictionary_handler is None:
        raise PostMRPreparationError("An explicit phosphorothioate recipe requires checked dictionary preparation")
    from .automr_input import validate_restraint_scope, AutoMRInputError
    plan = report.get("post_mr_plan", {})
    try:
        recorded_scope = validate_restraint_scope(plan.get("restraint_scope"))
        selected_scope = validate_restraint_scope(restraint_scope) or recorded_scope
    except (AutoMRInputError, AttributeError) as exc:
        raise PostMRPreparationError(f"Invalid restraint scope: {exc}") from exc
    if exclude_secondary_sites and selected_scope != "all":
        raise PostMRPreparationError("Secondary-site exclusions require restraint_scope = all")
    if selected_scope == "all" and modified_pairs_only:
        raise PostMRPreparationError("Full-model restraint_scope conflicts with --modified-pairs-only")
    if selected_scope == "all" and plan.get("restraint_geometry_override") is not None:
        raise PostMRPreparationError("Full-model restraint_scope cannot discard a frame-specific force override")
    mr_status = report.get("status")
    if mr_status == "MR_REVIEW" and not allow_mr_review:
        raise PostMRPreparationError(
            "MR_REVIEW requires explicit --allow-mr-review before PostMR preparation"
        )
    if mr_status not in ({"MR_SUCCESS", "MR_REVIEW"} if allow_mr_review else {"MR_SUCCESS"}):
        raise PostMRPreparationError(f"PostMR requires an accepted Phaser result, not {mr_status}")
    try:
        allowed_op3 = requested_op3_sites(report)
        backbone_policy = requested_backbone_policy(report)
    except (PhosphateError, BackboneError) as exc:
        raise PostMRPreparationError(str(exc)) from exc
    passthrough_sites = tuple(backbone_policy["experimental_passthrough_sites"])
    if passthrough_sites and not (
        backbone_policy["allow_unreviewed"] or allow_unreviewed_backbone
    ):
        raise PostMRPreparationError(
            "Non-standard backbone site(s) require explicit experimental passthrough consent: "
            + ", ".join(passthrough_sites)
            + ". Set [automr] allow_unreviewed_backbone = true before a new run, "
              "or use --allow-unreviewed-backbone for this PostMR attempt."
        )
    if set(passthrough_sites) & set(allowed_op3):
        raise PostMRPreparationError(
            "A site cannot simultaneously request standard 5'-phosphate construction "
            "and experimental backbone passthrough"
        )
    source_model = _solution_model(run, report)
    try:
        family = load_frozen_sequence_family(report, run)
    except SequenceReferenceError as exc:
        raise PostMRPreparationError(str(exc)) from exc
    # Validate opt-in frozen targets and mutation routes before creating PostMR.
    explicit_planning = {}
    if sulfur:
        explicit_planning['sulfur_targets'] = {site: code for code, entry in sulfur.items() for site in entry['hands']}
    sugars = () if _furanose_input is None else _furanose_input
    if not isinstance(sugars, tuple):
        sugars = (sugars,)
    sugar_targets = {s.site: s.code for s in sugars}
    if sugars:
        if len(sugar_targets) != len(sugars):
            raise PostMRPreparationError("Each sugar must have its own declared site")
        if sugar_targets.keys() & (set(allowed_op3) | set(passthrough_sites)):
            raise PostMRPreparationError("Furanose substitution requires two ordinary internal backbone links")
        explicit_planning['furanose_targets'] = sugar_targets
    if _construction_inputs is not None:
        explicit_planning['construction_sources'] = {
            code: (_construction_inputs['selection']['sources'][code]['source'], row['parent'])
            for code, row in _construction_inputs['choices'].items()}
    family_actions = None
    if family is not None or explicit_planning or _missing_parent_selector is not None:
        try:
            family_actions = build_mutation_plan(report, source_model, run_directory=run, **explicit_planning)
        except MissingMutationParent as missing:
            if _missing_parent_selector is None:
                raise
            if missing.site in set(allowed_op3) | set(passthrough_sites):
                raise PostMRPreparationError("Furanose substitution requires two ordinary internal backbone links") from missing
            # The site-only fit can own one unresolved pairing-edge sugar. Check
            # every other action before opening a dictionary or reserving PostMR.
            family_actions = build_mutation_plan(report, source_model, run_directory=run,
                **{**explicit_planning, 'furanose_targets': {**sugar_targets, missing.site: missing.target}})
            try:
                missing_sugar = _missing_parent_selector(missing)
                if (missing_sugar.site, missing_sugar.code) != (missing.site, missing.target):
                    raise ValueError("Selected sugar differs from the frozen mutation request")
                sugars = (*sugars, missing_sugar)
            except (OSError, KeyError, ValueError) as exc:
                raise PostMRPreparationError(f"{missing}. The source-checked sugar route also stopped: {exc}") from exc
    postmr = run / "PostMR"
    try:
        postmr.mkdir()
    except FileExistsError as exc:
        raise PostMRPreparationError(
            f"PostMR directory already exists; refusing to overwrite {postmr}"
        ) from exc
    model_dir = postmr / "Model"
    coot_dir = postmr / "Coot"
    restraints_dir = postmr / "Restraints"
    readyset_dir = postmr / "ReadySet"
    for directory in (model_dir, coot_dir, restraints_dir, readyset_dir):
        directory.mkdir()

    original = model_dir / "mr_solution.pdb"
    shutil.copyfile(source_model, original)
    if sugars:
        from .postmr_furanose import acquire_substitutions
        try:
            sugars = acquire_substitutions(sugars, coot_dir)
        except (OSError, ValueError, RuntimeError) as exc:
            raise PostMRPreparationError(str(exc)) from exc
    sugar_by_code = {s.code: s for s in sugars}
    actions = (
        family_actions if family_actions is not None
        else build_mutation_plan(report, original)
    )
    target_ligand_codes = sorted({
        action.after for action in actions
        if action.method in {"coot-parent-overlap", "component-normalization", FURANOSE_METHOD, SULFUR_METHOD}
    })
    staged = None
    if _construction_inputs is not None:
        replacements = {action.site: action.after for action in actions}
        resulting_codes = {
            replacements.get(f"{identity[0]}:{identity[1]}", identity[2])
            for line in _coordinate_records(original)
            if (identity := _record_identity(line)) is not None
        }
        required_sources = (resulting_codes & set(CURATED_LIGANDS)) | (resulting_codes & set(target_ligand_codes))
        if set(_construction_inputs['selection']['sources']) != required_sources:
            raise PostMRPreparationError("Frozen source selection differs from planned prepared components")
        from .cif_ordinary_postmr import _stage_construction_inputs
        staged = _stage_construction_inputs(_construction_inputs, run)
    explicit_codes = set(_construction_inputs['choices']) if _construction_inputs is not None else set()
    explicit_codes.update(sulfur)
    explicit_codes.update(sugar_by_code)
    ligand_specs = {code: ligand_definition(code) for code in target_ligand_codes if code not in explicit_codes}
    ligand_sources: dict[str, Path] = {}
    initial_dictionary_hashes: dict[str, str] = {}
    for code in target_ligand_codes:
        try:
            if code in sulfur:
                dictionary = sulfur[code]['source']
            elif code in sugar_by_code:
                sugar = sugar_by_code[code]
                sugar.verify()
                dictionary = sugar.snapshot/'entry/source.cif'
            elif staged is not None:
                if code not in staged['sources']:
                    raise ValueError("Construction target lacks its frozen source: " + code)
                dictionary = staged['dictionaries'].get(code, staged['sources'][code]['source'])
            else:
                dictionary = ligand_dictionary(
                    code, data_root, ready_set_executable=ready_set_executable
                ).resolve()
            validate_ligand_dictionary(code, dictionary)
        except (KeyError, FileNotFoundError, ValueError) as exc:
            raise PostMRPreparationError(str(exc)) from exc
        ligand_sources[code] = dictionary
        initial_dictionary_hashes[code] = file_sha256(dictionary)

    # Construction and restoration consume the same verified bytes recorded by
    # the mutation audit. Keep the original paths for source-change/provenance
    # checks at the existing post-construction dictionary boundary.
    construction_sources: dict[str, Path] = {}
    mutation_doctor: dict[str, object] | None = None
    if ligand_sources:
        mutation_snapshots = coot_dir / "source_dictionaries"
        mutation_snapshots.mkdir()
        mutation_inputs = []
        for code, source in ligand_sources.items():
            snapshot = mutation_snapshots / f"{code}.cif"
            shutil.copyfile(source, snapshot)
            if (file_sha256(snapshot) != initial_dictionary_hashes[code]
                    or file_sha256(source) != initial_dictionary_hashes[code]):
                raise PostMRPreparationError(
                    f"Dictionary changed while screening mutation {code}"
                )
            construction_sources[code] = snapshot
            mutation_inputs.append(snapshot)
        mutation_assessment = _cif_doctor_assessment(
            mutation_inputs, run, stage="postmr-mutation-source",
        )
        mutation_assessment["mutation_targets"] = [
            asdict(action) for action in actions
            if action.after in ligand_sources
        ]
        mutation_report = restraints_dir / "cif_doctor_mutation.json"
        _write_json(mutation_report, mutation_assessment)
        mutation_doctor = _cif_doctor_receipt(mutation_report, mutation_assessment, run)

    raw_targets = _target_sites(report, original, run_directory=run)
    requested_changes = component_target_changes(raw_targets)
    conversions = {action.site: (action.before, action.after) for action in actions
                   if action.method == "component-normalization"}
    component_record = None
    coot_input = original
    if requested_changes or conversions:
        component_record = {
            "schema_version": 1, "policy": COMPONENT_POLICY,
            "requested_target_changes": requested_changes,
            "coordinate_conversion": None,
            "frozen_input_intent_unchanged": True,
            "ph_conditioned": False,
        }
    if conversions:
        coot_input = model_dir / "component_normalized.pdb"
        try:
            for target in sorted({after for before, after in conversions.values()}):
                validate_preferred_dictionary(target, ligand_sources[target])
            converted = normalize_component_model(original, coot_input, conversions)
        except (OSError, UnicodeError, ValueError) as exc:
            raise PostMRPreparationError(f"Component normalization failed: {exc}") from exc
        assert component_record is not None
        component_record["coordinate_conversion"] = {
            **converted,
            "source": frozen_reference(original, run),
            "output": frozen_reference(coot_input, run),
        }

    from .postmr_lineage import begin_postmr_construction, finish_postmr_construction, RECORD_PATH
    from .campaigns import CampaignError
    try:
        construction_start = begin_postmr_construction(run, coot_input, original,
            construction_sources, actions, allow_op3_sites=allowed_op3,
            passthrough_sites=passthrough_sites,
            **({k:staged[k] for k in ('site_dictionary_paths','construction_projections')} if staged is not None else {}))
    except (OSError, ValueError, CampaignError) as exc:
        raise PostMRPreparationError(f"Construction dictionary/model lineage failed: {exc}") from exc
    after_coot = model_dir / "after_coot.pdb"
    coot_plan = tuple(action for action in actions if action.method not in {FURANOSE_METHOD, SULFUR_METHOD})
    staged_codes = {action.after for action in actions if action.method in {FURANOSE_METHOD, SULFUR_METHOD}}
    coot_sources = {code: source for code, source in construction_sources.items() if code not in staged_codes}
    from .postmr_canonical_input import ordinary_ribose_inputs
    ribose_choices, ribose_review = ordinary_ribose_inputs(coot_plan, coot_sources,
        data_root=data_root, ready_set_executable=ready_set_executable, passthrough_sites=passthrough_sites,
        site_dictionary_paths=staged['site_dictionary_paths'] if staged is not None else None,
        mirrored=isinstance(report.get('inputs'), Mapping) and report['inputs'].get('mirror') is True)
    construction = construct_postmr_model(
        coot_input, coot_plan, coot_sources, after_coot,
        coot_executable=coot_executable, environment=environment,
        coot_directory=coot_dir, reference_model=original, inherit_scaffold_b=True,
        initialize_replacement_base_b=True,
        allow_op3_sites=allowed_op3, passthrough_sites=passthrough_sites,
        **({'site_dictionary_paths':staged['site_dictionary_paths']} if staged is not None else {}),
        **({'canonical_seed_dictionaries': ribose_choices, 'initialize_methylated_base_b': True}
           if ribose_choices else {}),
    )
    coot_actions = tuple(a for a in actions if a.method in {"coot-mutate-base", "coot-parent-overlap"})
    coot_log = construction["coot_log"]
    coordinate_restoration = construction["coordinate_restoration"]
    for site, reason in ribose_review.items():
        coordinate_restoration[site]["ribose_parent_review"] = reason

    terminal_ready = model_dir / "terminal_phosphate_model.pdb"
    try:
        terminal_phosphate = ensure_five_prime_phosphates(
            after_coot, terminal_ready, allowed_op3
        ) if allowed_op3 else None
        if terminal_phosphate is None:
            shutil.copyfile(after_coot, terminal_ready)
    except BackboneError as exc:
        raise PostMRPreparationError(f"5'-terminal phosphate construction failed: {exc}") from exc
    prepared = model_dir / "prepared_model.pdb"
    sulfur_parent = model_dir / "before_phosphorothioate.pdb" if sulfur else prepared
    scaffold = model_dir/'before_furanose.pdb' if sugars else sulfur_parent
    try:
        phosphate_before = sanitize_phosphates(
            terminal_ready, scaffold, reference_model=original,
            allow_op3_sites=allowed_op3, passthrough_sites=passthrough_sites,
        )
    except PhosphateError as exc:
        raise PostMRPreparationError(f"PostMR phosphate validation failed: {exc}") from exc
    if sugars:
        from .postmr_furanose import build_substitutions
        try:
            # The sugar constructor inspects the physical host before the sulfur substitution.
            sugar_report = report
            if sulfur:
                sugar_report = {**report, 'post_mr_plan': {k: v for k, v in plan.items()
                                                         if k != 'phosphorothioate_recipe'}}
            build_substitutions(sugars, scaffold, sulfur_parent, run, sugar_report)
            if len(sugars) > 1:
                construction["furanose_sites"] = [s.site for s in sugars]
        except (OSError, ValueError) as exc:
            sites = ", ".join(s.site for s in sugars)
            raise PostMRPreparationError(f"Internal sugar substitution failed at {sites}: {exc}") from exc
    if sulfur:
        from .postmr_phosphorothioate import construct_substitutions
        try:
            receipts = construct_substitutions(sulfur_parent, prepared, sulfur)
            construction['phosphorothioate_substitution'] = {
                'recipe': plan['phosphorothioate_recipe'], 'products': receipts,
            }
        except (OSError, ValueError) as exc:
            raise PostMRPreparationError(f"Internal phosphorothioate placement failed: {exc}") from exc
    for action in actions:
        if residue_name(prepared, action.site) != action.after:
            raise PostMRPreparationError(
                f"Prepared model does not contain {action.after} at {action.site}"
            )

    try:
        finish_postmr_construction(run, construction_start, prepared, construction)
    except (OSError, ValueError, CampaignError) as exc:
        raise PostMRPreparationError(f"Construction dictionary/model lineage failed: {exc}") from exc

    restraint_paths: list[Path] = []
    narestraints_report: dict[str, object] = {
        "mode": "none",
        "compatibility_corrections": [],
    }
    frame = report.get("frame")
    frame_name = frame.get("name") if isinstance(frame, Mapping) else None
    force_classes_by_site, force_record = _restraint_geometry_override(
        report, frame_name
    )
    if force_record is not None and modified_pairs_only:
        raise PostMRPreparationError(
            "force = restraint geometry requires the standard frame-template "
            "NARestraints path; it cannot be combined with --modified-pairs-only"
        )
    compatibility = restraints_dir / "narestraints_input.pdb"
    compatibility_codes = {
        code: ligand.narestraints_label for code, ligand in CURATED_LIGANDS.items()
    }
    explicit_na_policy = None
    if selected_scope == "all":
        from .full_model_restraints import prepare_full_model_restraints
        full_root = restraints_dir / "full_model"
        try:
            narestraints_report = prepare_full_model_restraints(
                prepared, full_root, data_root=data_root,
                ready_set_executable=ready_set_executable,
                **({"exclude_secondary_sites": exclude_secondary_sites} if exclude_secondary_sites else {}),
            )
        except (ValueError, OSError, KeyError) as exc:
            raise PostMRPreparationError(f"Full-model NARestraints preparation failed: {exc}") from exc
        narestraints = full_root / narestraints_report["restraint_file"]
        narestraints_report["restraint_file"] = frozen_reference(narestraints, run)
        compiler_receipt = full_root / narestraints_report["compiler_receipt"]
        explicit_na_policy = compiler_receipt.parent
        narestraints_report["compiler_receipt"] = frozen_reference(compiler_receipt, run)
        narestraints_report["scope_source"] = "explicit-postmr-override" if restraint_scope is not None else "frozen-input-card"
        restraint_paths.append(narestraints)
    elif modified_pairs_only:
        _rewrite_codes(prepared, compatibility, compatibility_codes)
        pair_file = restraints_dir / "guessed_modified_pairs.txt"
        narestraints = restraints_dir / "narestraints_modified_pairs.phil"
        try:
            if modified_pair_builder is None:
                builder_result = _default_modified_pair_restraints_builder(
                    prepared, compatibility, pair_file, narestraints,
                )
            else:
                builder_result = modified_pair_builder(
                    prepared, compatibility, pair_file, narestraints
                )
        except PostMRPreparationError:
            raise
        except Exception as exc:
            raise PostMRPreparationError(f"NARestraints pair guessing failed: {exc}") from exc
        if not isinstance(builder_result, Mapping):
            raise PostMRPreparationError(
                "Modified-pair NARestraints builder returned no structured report"
            )
        narestraints_report = dict(builder_result)
        narestraints_report.setdefault("mode", "modified-pairs-only")

        narestraints_report["pair_file"] = str(pair_file)
        narestraints_report["restraint_file"] = (
            str(narestraints) if narestraints.is_file() else None
        )
        retained_count = narestraints_report.get("retained_pair_count")
        if (
            not isinstance(retained_count, int)
            or isinstance(retained_count, bool)
            or retained_count < 0
        ):
            raise PostMRPreparationError(
                "Modified-pair NARestraints report has no valid retained-pair count"
            )
        if retained_count and not narestraints.is_file():
            raise PostMRPreparationError(
                "NARestraints retained modified pairs but did not create its expected output"
            )
        if narestraints.is_file():
            restraint_paths.append(narestraints)
        if isinstance(frame_name, str):
            try:
                spec = frame_postmr_spec(frame_name)
            except KeyError as exc:
                raise PostMRPreparationError(str(exc)) from exc
            secondary_source = restraint_data_directory(data_root) / spec.secondary_structure_file
            if not secondary_source.is_file():
                raise PostMRPreparationError(
                    f"Packaged restraint resources are missing for frame {frame_name}"
                )
            secondary = restraints_dir / spec.secondary_structure_file
            retained_pairs = narestraints_report.get("retained_pairs")
            if not isinstance(retained_pairs, list) or not all(
                isinstance(pair, Mapping) for pair in retained_pairs
            ):
                raise PostMRPreparationError(
                    "Modified-pair report has no structured retained-pair list"
                )
            overlay = _filter_scaffold_overlaps(
                secondary_source,
                secondary,
                retained_pairs,  # type: ignore[arg-type]
            )
            narestraints_report["project_scaffold"] = overlay
            restraint_paths.append(secondary)
    elif isinstance(frame_name, str):
        try:
            spec = frame_postmr_spec(frame_name)
        except KeyError as exc:
            raise PostMRPreparationError(str(exc)) from exc
        resource_dir = restraint_data_directory(data_root)
        pair_source = resource_dir / spec.pair_file
        secondary_source = resource_dir / spec.secondary_structure_file
        if not pair_source.is_file() or not secondary_source.is_file():
            raise PostMRPreparationError(
                f"Packaged restraint resources are missing for frame {frame_name}"
            )
        pair_file = restraints_dir / "Std_padd.txt"
        secondary = restraints_dir / spec.secondary_structure_file
        shutil.copyfile(pair_source, pair_file)
        _rewrite_codes(prepared, compatibility, compatibility_codes)
        try:
            secondary_overlay = prepare_frame_modified_secondary_overlay(
                prepared, compatibility, secondary_source, secondary, pair_file,
                patch_records=_patch_narestraints_records,
            )
        except (FrameSecondaryOverlayError, ValueError, OSError) as exc:
            raise PostMRPreparationError(
                f"Modified W secondary-structure chemistry is not reviewable: {exc}"
            ) from exc
        narestraints_report["frame_secondary_overlay"] = secondary_overlay
        narestraints = restraints_dir / "narestraints_Std_padd.phil"
        try:
            if narestraints_builder is None:
                builder_result = _default_narestraints_builder(
                    compatibility, pair_file, narestraints,
                    force_classes_by_site=force_classes_by_site,
                )
            else:
                if force_record is not None:
                    raise PostMRPreparationError(
                        "A custom NARestraints builder cannot apply the frozen "
                        "force = restraint-geometry override"
                    )
                builder_result = narestraints_builder(
                    compatibility, pair_file, narestraints
                )
        except PostMRPreparationError:
            raise
        except Exception as exc:
            raise PostMRPreparationError(f"NARestraints failed: {exc}") from exc
        if isinstance(builder_result, list) and all(
            isinstance(item, dict) for item in builder_result
        ):
            narestraints_report["compatibility_corrections"] = builder_result
        elif isinstance(builder_result, Mapping):
            corrections = builder_result.get("compatibility_corrections")
            application = builder_result.get("force_application")
            if (
                not isinstance(corrections, list)
                or not all(isinstance(item, dict) for item in corrections)
            ):
                raise PostMRPreparationError(
                    "NARestraints builder returned malformed compatibility corrections"
                )
            narestraints_report["compatibility_corrections"] = corrections
            if force_record is not None:
                if not isinstance(application, Mapping):
                    raise PostMRPreparationError(
                        "Forced restraint geometry was not audited by NARestraints"
                    )
                narestraints_report["restraint_geometry_override"] = {
                    **force_record,
                    "application": dict(application),
                }
            elif application is not None:
                raise PostMRPreparationError(
                    "NARestraints reported an unexpected forced geometry application"
                )
        elif builder_result is not None:
            raise PostMRPreparationError("NARestraints builder returned an unsupported report")
        if force_record is not None and "restraint_geometry_override" not in narestraints_report:
            raise PostMRPreparationError(
                "Forced restraint geometry was not recorded in the PostMR report"
            )
        if not narestraints.is_file():
            raise PostMRPreparationError("NARestraints did not create its expected output")
        narestraints_report.update({
            "mode": "frame-template",
            "frame": frame_name,
            "pair_file": str(pair_file),
            "restraint_file": str(narestraints),
            "include_stacking": True,

            "secondary_structure_file": str(secondary),
        })
        restraint_paths.extend([narestraints, secondary])

    residue_codes = {
        identity[2]
        for line in _coordinate_records(prepared)
        if (identity := _record_identity(line)) is not None
    }
    ligand_codes = sorted(
        (residue_codes & set(CURATED_LIGANDS))
        | (residue_codes & set(ligand_sources))
    )
    if _dictionary_handler is not None:
        return _dictionary_handler(_PreparedDictionaryInputs(
            run, report, prepared, tuple(ligand_codes), tuple(restraint_paths),
            sugars[0].entry_id if len(sugars) == 1 else None,
            explicit_na_policy=explicit_na_policy, phosphorothioates=sulfur,
            furanose_entries={s.site: s.entry_id for s in sugars} if len(sugars) > 1 else None))

    copied_cifs: list[Path] = []
    dictionary_input_audit: list[dict] = []
    dictionary_source_provenance: dict[str, dict[str, object]] = {}
    from .cif_postmr_cache import prepare_postmr_dictionaries, read_postmr_dictionaries
    reuse_directory = restraints_dir / "dictionary_reuse"
    try:
        reuse_report = prepare_postmr_dictionaries(
            ligand_codes, ready_set_executable, reuse_directory,
            data_root=data_root, environment=environment,
            installation=phenix_installation,
        )
        reused_dictionaries = read_postmr_dictionaries(reuse_directory)
    except (OSError, ValueError, KeyError) as exc:
        raise PostMRPreparationError(f"Dictionary acquisition failed: {exc}") from exc
    for code in ligand_codes:
        try:
            source = ligand_sources.get(code) or ligand_dictionary(
                code, data_root, ready_set_executable=ready_set_executable
            ).resolve()
            validate_ligand_dictionary(code, source)
        except (KeyError, FileNotFoundError, ValueError) as exc:
            raise PostMRPreparationError(str(exc)) from exc
        ligand_specs.setdefault(code, ligand_definition(code))
        destination = restraints_dir / source.name
        # Retain the exact input separately from its runtime representation.
        source_directory = restraints_dir / "source_dictionaries"
        source_directory.mkdir(exist_ok=True)
        source_snapshot = source_directory / f"{code}.cif"
        source_sha = file_sha256(source)
        if code in initial_dictionary_hashes:
            try:
                preserved = (source_sha == initial_dictionary_hashes[code]
                    and file_sha256(construction_sources[code]) == initial_dictionary_hashes[code])
            except OSError as exc:
                raise PostMRPreparationError(
                    f"Frozen construction dictionary for {code} is unreadable: {exc}"
                ) from exc
            if not preserved:
                raise PostMRPreparationError(
                    f"Source dictionary for {code} changed since Coot mutation"
                )
        dictionary_source_provenance[code] = {
            "origin": str(source),
            "sha256": source_sha,
            "kind": (
                "installed-phenix-ccd" if code not in CURATED_LIGANDS
                and source.name == f"data_{code}.cif" else "local-verified"
            ),
            "source_parameterized": code in _parameterized_codes(source),
            "parameterized": code in _parameterized_codes(reused_dictionaries[code]["dictionary"]),
            "local_dictionary_reuse": reused_dictionaries[code]["report"]["status"],
        }
        shutil.copyfile(source, source_snapshot)
        if (file_sha256(source_snapshot) != source_sha
                or file_sha256(source) != source_sha
                or file_sha256(reused_dictionaries[code]["source"]) != source_sha):
            raise PostMRPreparationError(f"Dictionary changed while freezing {code}")
        try:
            normalize_ccp4_torsion_alternates(
                reused_dictionaries[code]["dictionary"], destination, audit=dictionary_input_audit)
        except (PhosphateError, ValueError, OSError) as exc:
            raise PostMRPreparationError(f"Dictionary preparation failed for {code}: {exc}") from exc
        copied_cifs.append(destination)
        restraint_paths.append(destination)
    readyset_cif: Path | None = None
    if copied_cifs:
        readyset_cif = restraints_dir / "curated_ligands.cif"
        try:
            combine_dictionary_inputs(copied_cifs, readyset_cif)
        except PhosphateError as exc:
            raise PostMRPreparationError(str(exc)) from exc

    profile = None
    if set(ligand_codes) & LINKED_PROFILE_CODES:
        try:
            profile, modification_paths = write_linked_profile(
                prepared, restraints_dir, allow_op3_sites=allowed_op3,
                passthrough_sites=passthrough_sites,
                profile_codes=(AUTHORITATIVE_CODES | (set(ligand_codes) & LINKED_PROFILE_CODES)))
        except PhosphateError as exc:
            raise PostMRPreparationError(f"Linked dictionary profile failed: {exc}") from exc
        restraint_paths.extend(modification_paths)

    source_assessment = _cif_doctor_assessment(
        [restraints_dir / "source_dictionaries" / f"{code}.cif" for code in ligand_codes],
        run, stage="postmr-source", model=prepared,
    )
    source_assessment["runtime_assessment"] = _cif_doctor_assessment(
        restraint_paths, run, stage="postmr-runtime-source", model=prepared,
    )
    site_context = {
        "phosphate_policy": "op3-explicit-opt-in-v1",
        "allow_op3_sites": list(allowed_op3),
        "experimental_passthrough_sites": list(passthrough_sites),
    }
    source_assessment["declared_site_context"] = site_context
    source_assessment["readyset_dictionary_input"] = (
        frozen_reference(readyset_cif, run) if readyset_cif is not None else None
    )
    # Preserve the combined compatibility artifact above, but register each
    # selected component independently with ReadySet. Its native reader binds
    # one molecule id per supplied file; a combined container can be skipped.
    source_assessment["readyset_dictionary_input_policy"] = "per-component-files-v1"
    source_assessment["readyset_dictionary_inputs"] = [
        frozen_reference(path, run) for path in copied_cifs
    ]
    source_report = restraints_dir / "cif_doctor_source.json"
    _write_json(source_report, source_assessment)

    updated, readyset_log, generated_cif, readyset_command, phosphate_after = _run_readyset(
        prepared,
        ready_set_executable.expanduser().resolve(),
        readyset_dir,
        tuple(copied_cifs) if copied_cifs else None,
        environment,
        phosphate_sites=tuple(item["site"] for item in phosphate_before["removed"]),
        allow_op3_sites=allowed_op3, passthrough_sites=passthrough_sites,
    )
    _require_generic_parameterization(
        dictionary_source_provenance, generated_cif, readyset_log,
        failure_report=readyset_dir / "cif_doctor_generation_failure.json",
        source_components=source_assessment["components"],
    )
    final_model = model_dir / "readyset_model.pdb"
    shutil.copyfile(updated, final_model)
    family_audit = None
    if family is not None:
        try:
            # Recheck frozen evidence after the external tools, not just before.
            checked_family = load_frozen_sequence_family(report, run)
            assert checked_family is not None
            family_audit = audit_sequence_family_model(
                checked_family, final_model,
                {action.site: action.after for action in actions}, run,
            )
        except SequenceReferenceError as exc:
            raise PostMRPreparationError(f"Sequence-family identity audit failed: {exc}") from exc
    for action in actions:
        if residue_name(final_model, action.site) != action.after:
            raise PostMRPreparationError(
                f"ReadySet output lost {action.after} at {action.site}"
            )
    phosphate_policy = {"mode": "op3-explicit-opt-in-v1", "allow_op3_sites": list(allowed_op3)}
    try:
        validate_model_phosphate_policy(final_model, {
            "post_mr_plan": {"allow_op3_sites": list(allowed_op3)},
            "postmr": {"phosphate_policy": phosphate_policy, "linked_phosphate_profile": profile},
        })
    except PhosphateError as exc:
        raise PostMRPreparationError(f"ReadySet phosphate/profile validation failed: {exc}") from exc
    dictionary_effective_audit: list[dict] = []
    try:
        effective, view_dictionaries = effective_restraints(
            restraint_paths, generated_cif, restraints_dir,
            normalize_effective=True, audit=dictionary_effective_audit,
            prefer_parameterized_inputs=True)
    except (PhosphateError, ValueError, OSError) as exc:
        raise PostMRPreparationError(f"Cannot prepare effective dictionary inputs: {exc}") from exc
    effective_assessment = _cif_doctor_assessment(
        effective, run, stage="postmr-effective", model=final_model,
    )
    effective_assessment["declared_site_context"] = site_context
    effective_assessment["dictionary_precedence"] = {
        "policy": "parameterized-inputs-over-readyset-v2",
        "authoritative_codes": sorted(
            (set(ligand_codes) & AUTHORITATIVE_CODES)
            | {code for path in copied_cifs for code in _parameterized_codes(path)}
        ),
        "normalized_inputs": [frozen_reference(path, run) for path in copied_cifs],
        "effective_dictionaries": [frozen_reference(path, run) for path in view_dictionaries],
        "raw_readyset_dictionary": (
            frozen_reference(generated_cif, run) if generated_cif is not None else None
        ),
    }
    effective_report = restraints_dir / "cif_doctor_effective.json"
    _write_json(effective_report, effective_assessment)
    cif_doctor = {
        "schema_version": 1,
        "mode": "report-only",
        "coordinate_changes": False,
        "native_interpretation": "UNASSESSED",
        "source": _cif_doctor_receipt(source_report, source_assessment, run),
        "effective": _cif_doctor_receipt(effective_report, effective_assessment, run),
        "dictionary_reuse": {
            "policy_id": reuse_report["policy_id"],
            "report": frozen_reference(reuse_directory / "postmr_dictionaries.json", run),
            "reused_components": [c for c, row in reuse_report["components"].items()
                                  if row["status"] == "REUSED"],
            "solution_report": {
                "requires_cif_review": False, "pdf_status": "PLANNED",
                "text": "Qualified local dictionaries were reused where the selected source and current native consumer match; ordinary preparation was retained otherwise.",
                "notes": {c: row["notes"] for c, row in reuse_report["components"].items()},
                "current_links_and_model": "ORDINARY_PIPELINE_CHECKS; ISOLATED_CACHE_IS_NOT_MODEL_QUALIFICATION",
            },
        },
    }
    if mutation_doctor is not None:
        cif_doctor["mutation"] = mutation_doctor
    anomalous_candidates = scan_anomalous_candidates(final_model)
    from .anomalous_expectations import audit_iodine_targets
    iodine_expectations = audit_iodine_targets(final_model, anomalous_candidates)

    postmr_payload = {
        "status": "POSTMR_READY",
        "message": "Post-MR model, restraints, and ReadySet outputs are ready for refinement",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "input_model": str(source_model),
        "input_sha256": file_sha256(source_model),
        "mutation_actions": [asdict(action) for action in actions],
        "construction_lineage": frozen_reference(run / RECORD_PATH, run),
        "coot": {
            "ran": construction["raw_model"] is not None,
            "executable": str(coot_executable) if coot_executable else None,
            "log": str(coot_log) if coot_log else None,
            "shared_parent_coordinates_restored": coordinate_restoration,
            "parent_context": construction["context_receipt"],
            "restoration_input": (frozen_reference(construction["restoration_input"], run)
                if construction["restoration_input"] is not None else None),
        },
        "phosphate_policy": phosphate_policy,
        **({"sequence_family_audit": family_audit} if family_audit is not None else {}),
        "phosphate_cleanup": {
            "terminal_phosphate_ensure": terminal_phosphate,
            "before_restraints": phosphate_before,
            "after_readyset": phosphate_after,
        },
        "backbone_chemistry": {
            "schema_version": 1,
            "default": "standard_phosphodiester",
            "sites": dict(backbone_policy["sites"]),
            "experimental_passthrough_sites": list(passthrough_sites),
            "user_authorized": bool(
                backbone_policy["allow_unreviewed"] or allow_unreviewed_backbone
            ),
            "authorization_source": (
                "frozen-input" if backbone_policy["allow_unreviewed"]
                else "postmr-cli-override" if allow_unreviewed_backbone else None
            ),
            "review_required": bool(passthrough_sites),
            "review_status": (
                "UNREVIEWED_NONSTANDARD_BACKBONE" if passthrough_sites else "NOT_REQUIRED"
            ),
        },
        "component_identity": {
            code: {
                "refinement_code": code,
                "deposition_code": ligand_specs[code].deposition_code,
                "description": ligand_specs[code].description,
            }
            for code in ligand_codes
        },
        "restraints": [str(path) for path in restraint_paths],
        "cif_doctor": cif_doctor,
        "narestraints": narestraints_report,
        "readyset": {
            "command": readyset_command,
            "hydrogens": False,
            "log": str(readyset_log),
            "output_mode": phosphate_after.get("readyset_output_mode"),
            "updated_model": (
                str(readyset_dir / f"{prepared.stem}.updated.pdb")
                if phosphate_after.get("readyset_output_mode") == "updated-model"
                else None
            ),
            "phosphate_checked_model": {
                **artifact_reference(updated, run), "sha256": file_sha256(updated),
            },
            "generated_ligand_cif": str(generated_cif) if generated_cif else None,
        },
        "anomalous": {
            "trigger_elements": sorted(DEFAULT_ANOMALOUS_ELEMENTS),
            "iodine_expectations": iodine_expectations,
            "autosol_required": bool(anomalous_candidates),
            "candidates": anomalous_candidates,
        },
        "prepared_model": str(final_model),
        "prepared_sha256": file_sha256(final_model),
    }
    if component_record is not None:
        normalized_codes = {item["prepared_code"] for item in requested_changes}
        normalized_codes.update(after for before, after in conversions.values())
        component_record["target_dictionaries"] = {
            code: frozen_reference(restraints_dir / "source_dictionaries" / f"{code}.cif", run)
            for code in sorted(normalized_codes)
        }
        postmr_payload["component_normalization"] = component_record
    if profile is not None:
        postmr_payload["linked_phosphate_profile"] = profile
    # These lists are independent of the linked-phosphate profile. A native,
    # dictionary-free model needs no empty manifest (legacy readers reject it).
    if effective:
        postmr_payload["refinement_restraints"] = [frozen_reference(path, run) for path in effective]
    if view_dictionaries:
        postmr_payload["view_dictionaries"] = [frozen_reference(path, run) for path in view_dictionaries]
    postmr_payload["dictionary_compatibility"] = {
        "schema_version": 1,
        "input_adaptations": freeze_dictionary_audits(dictionary_input_audit, run),
        "effective_adaptations": freeze_dictionary_audits(dictionary_effective_audit, run),
        "policy": "ccp4-alternates-primary-sigma-v2",
    }
    postmr_payload["dictionary_precedence"] = {
        "policy": "parameterized-inputs-over-readyset-v2",
        "input_source_provenance": dictionary_source_provenance,
        "authoritative_codes": sorted(
            (set(ligand_codes) & AUTHORITATIVE_CODES)
            | {code for path in copied_cifs for code in _parameterized_codes(path)}),
        "sources": {path.stem: frozen_reference(path, run) for path in copied_cifs},
        "effective_dictionaries": [frozen_reference(path, run) for path in view_dictionaries],
    }
    postmr_report = postmr / "report.json"
    _write_json(postmr_report, postmr_payload)
    (postmr / "postmr.log").write_text(
        "\n".join([
            "NASolve PostMR preparation",
            "Status: POSTMR_READY",
            f"Input model: {source_model}",
            *(
                f"Mutation: {action.site} {action.before}->{action.after} ({action.method})"
                for action in actions
            ),
            f"Coot executed: {'yes' if coot_actions else 'no'}",
            "Internal phosphate extras removed before restraints: " + (
                ", ".join(f"{item['site']} {item['atom']}" for item in phosphate_before["removed"])
                or "none"
            ),
            "Internal phosphate extras removed after ReadySet: " + (
                ", ".join(f"{item['site']} {item['atom']}" for item in phosphate_after["removed"])
                or "none"
            ),
            f"NARestraints mode: {narestraints_report['mode']}",
            "ReadySet hydrogens: False",
            f"CIF Doctor source assessment: {source_assessment['status']} (report-only)",
            f"CIF Doctor effective assessment: {effective_assessment['status']} (report-only)",
            "CIF Doctor native interpretation: UNASSESSED",
            f"Prepared model: {final_model}",
            "",
        ]),
        encoding="utf-8",
    )
    report["stage"] = "postmr"
    report["status"] = "POSTMR_READY"
    report["message"] = postmr_payload["message"]
    report["updated_utc"] = postmr_payload["created_utc"]
    report["postmr"] = postmr_payload
    _write_json(run / "report.json", report)
    return PostMRResult(
        status="POSTMR_READY",
        message=postmr_payload["message"],
        run_directory=run,
        postmr_directory=postmr,
        report_path=postmr_report,
        model_path=final_model,
        readyset_log=readyset_log,
        restraint_paths=tuple(restraint_paths),
    )


__all__ = [
    "DEFAULT_ANOMALOUS_ELEMENTS",
    "MutationAction",
    "PostMRPreparationError",
    "PostMRResult",
    "build_mutation_plan",
    "prepare_postmr",
    "residue_name",
    "scan_anomalous_candidates",
]
