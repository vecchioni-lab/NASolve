"""Receive and refine an external canonical DNA model for review in Phenix."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

from .campaign_records import path_in, read_record, write_record
from .model_assessment import file_sha256
from .pre_mr_reflections import OriginalFlags, _mean_columns, _measured_rows
from .run_context import RUN_ANCHOR, artifact_reference, resolve_artifact_path

KIND = "nasolve.prepared-source-review"
PREFLIGHT_KIND = "nasolve.prepared-source-review-preflight"
REFINEMENT_KIND = "nasolve.prepared-source-review-refinement"
ROOT_RECORD = "prepared-source.json"
CHECKPOINT = "refine-001"
IDENTITY_ROTATION = [1, 0, 0, 0, 1, 0, 0, 0, 1]


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _reference(path, root):
    return {**artifact_reference(path, root), "sha256": file_sha256(path)}


def _file(root, reference):
    _require(isinstance(reference, dict) and reference.get("anchor") == RUN_ANCHOR
             and isinstance(reference.get("sha256"), str), "Expected a checksum-bound local file")
    path = resolve_artifact_path(reference, root)
    _require(path is not None and path == path_in(root, reference["relative_path"]),
             "A frozen prepared-source file is missing, redirected or changed")
    return path


def _copy(path, destination):
    source = Path(path).expanduser().resolve(strict=True)
    _require(source.is_file(), f"Expected a file: {source}")
    shutil.copyfile(source, destination)
    return destination


def _measure_model(model):
    from .pre_mr_scaffold import _link, _read_product, _validated_residue
    from .topostitch_recipe import model_atom_rows

    rows = model_atom_rows(model.read_bytes())
    residues = defaultdict(dict)
    for row in rows:
        chain, number, code = row["chain"], row["residue_number"], row["residue_code"]
        _require(chain and not row["altloc"] and not row["insertion_code"]
                 and code in ("DA", "DC", "DG", "DT"),
                 "Use a canonical DNA PDB with explicit chain IDs and no alternate sites")
        _require(residues[chain].setdefault(number, code) == code,
                 f"Inconsistent residue at {chain}:{number}")
    _require(bool(residues), "The model contains no DNA strands")
    for chain, sites in residues.items():
        _require(list(sites) == list(range(1, len(sites) + 1)),
                 f"Number strand {chain} consecutively from its real 5′ end")
    strands = {chain: "".join(code[-1] for code in sites.values()) for chain, sites in residues.items()}
    atoms = _read_product(model, strands)
    links = []
    for chain, seq in strands.items():
        for position, base in enumerate(seq, 1):
            _validated_residue("D" + base, atoms[chain, position], position)
            if position > 1:
                _link(atoms[chain, position - 1], atoms[chain, position], f"{chain}:{position}")
                links.append([chain, position - 1, position])
    return {"atoms": len(rows), "strand_lengths": {c: len(s) for c, s in strands.items()},
            "five_prime_hydroxyls": [[chain, 1] for chain in strands], "backbone_links": links}


def _reflection_table(path, flags):
    import gemmi

    table = gemmi.read_mtz_file(str(path))
    f, sig = _mean_columns(table, flags.amplitude, flags.sigma)
    _require(table.column_labels().count(flags.flag_label) == 1, "Expected one original Free R column")
    indicator = table.column_with_label(flags.flag_label)
    _require(indicator.type == "I", "Original Free R flags must be integral")
    rows = {}
    for index, hkl, (amplitude, sigma) in _measured_rows(table, f, sig):
        flag = float(indicator.array[index])
        _require(flag.is_integer() and 0 <= flag < 2**31, f"Invalid Free R flag at {hkl}")
        rows[hkl] = (amplitude, sigma, int(flag))
    return table, rows


def _measure_data(model, original, observations, flags):
    import gemmi

    def rotations(group):
        return {tuple(value for row in op.rot for value in row) for op in group.operations().sym_ops}

    source, raw = _reflection_table(original, flags)
    effective, selected = _reflection_table(observations, flags)
    placed = gemmi.read_structure(str(model))
    group = gemmi.find_spacegroup_by_name(placed.spacegroup_hm)
    _require(group == effective.spacegroup and placed.cell.is_similar(effective.cell, 1e-4, 0.01),
             "The PDB needs the same written crystal frame as the refinement observations")
    _require(source.cell.is_similar(effective.cell, 1e-6, 1e-4)
             and rotations(source.spacegroup) == rotations(effective.spacegroup),
             "The original and refinement observations need the same cell and reciprocal rotation setting")
    _require(all(raw.get(hkl) == values for hkl, values in selected.items()),
             "A refinement observation differs in HKL, amplitude, sigma or original Free R flag")
    omitted = sorted(raw.keys() - selected.keys())
    operations = effective.spacegroup.operations()
    _require(all(operations.is_systematically_absent(hkl) for hkl in omitted)
             and not any(operations.is_systematically_absent(hkl) for hkl in selected),
             "The refinement table may omit only measured absences of its declared screw group")
    counts = Counter(row[2] for row in selected.values())
    test = counts[flags.test_value]
    work = len(selected) - test
    _require(work > 0 and test > 0, "The declared test value needs both working and original test reflections")
    return {"original_group": source.spacegroup.xhm(), "refinement_group": effective.spacegroup.xhm(),
            "work": work, "test": test, "original_flag_bins": {str(k): v for k, v in sorted(Counter(r[2] for r in raw.values()).items())},
            "refinement_flag_bins": {str(k): v for k, v in sorted(counts.items())},
            "omitted_absences": [{"hkl": list(hkl), "original_flag": raw[hkl][2]} for hkl in omitted]}


def _declared_recipe(model, pair_spec):
    from .topostitch_coordinates import ResidueSite
    from .topostitch_recipe import PairImage, prepare_pair_recipe

    rows = json.loads(pair_spec.read_text())
    _require(isinstance(rows, list) and len(rows) > 0, "Give a nonempty array of declared image pairs")
    pairs = []
    for item in rows:
        _require(isinstance(item, dict) and set(item) == {"id", "source", "target", "image"},
                 "Each pair needs id, source, target and image")
        for site in (item["source"], item["target"]):
            _require(isinstance(site, list) and len(site) == 2
                     and isinstance(site[0], str) and type(site[1]) is int,
                     "Name each physical site as [chain, residue_number]")
        pairs.append(PairImage(item["id"], ResidueSite(*item["source"]),
                               ResidueSite(*item["target"]), item["image"]))
    return prepare_pair_recipe(model, pairs, expected_sha256=file_sha256(model))


def _intent(model, recipe, source):
    from .refinement_counted import prepare_intent

    intent = prepare_intent(recipe, source, model)
    return file_sha256(recipe), json.loads(intent["current-recipe.json"])


def _require_standalone_restraints(restraints):
    for path in restraints:
        if path.suffix in {".phil", ".eff"}:
            _require(all(line.lstrip().split()[:1] != ["include"]
                         for line in path.read_text().splitlines()),
                     "Supply standalone PHIL restraints with included declarations expanded")


def _evidence(model, original, observations, flags, recipe, source):
    chemistry = _measure_model(model)
    data = _measure_data(model, original, observations, flags)
    recipe_sha, rebound = _intent(model, recipe, source)
    from .topostitch_recipe import recipe_digest
    evidence = {"chemistry": chemistry, "observations": data, "source_recipe_sha256": recipe_sha,
                "current_recipe_sha256": recipe_digest(rebound)}
    return evidence


def prepare(output, *, model, observations, original_observations, flags, restraints, source_label,
            source_records=(), pair_spec=None, pair_recipe=None, pair_model=None):
    """Freeze an explicit source only after readback of its coordinate and reflection inputs."""
    root = Path(output).expanduser().absolute()
    _require(not root.exists() and not root.is_symlink(), f"Prepared-source directory already exists: {root}")
    _require(bool(source_label.strip()) and bool(restraints), "Give a source label and ordered Phenix restraints")
    _require((pair_spec is not None and pair_recipe is None and pair_model is None)
             or (pair_spec is None and pair_recipe is not None and pair_model is not None),
             "Supply a pair specification or a recipe with its exact source model")
    with tempfile.TemporaryDirectory(prefix=".prepared-source-", dir=root.parent) as temp:
        stage = Path(temp)
        inputs = stage / "inputs"
        inputs.mkdir()
        model_path = _copy(model, inputs / "model.pdb")
        obs = _copy(observations, inputs / "observations.mtz")
        original = _copy(original_observations, inputs / "original-observations.mtz")
        restraint_paths = []
        for i, restraint in enumerate(restraints, 1):
            suffix = Path(restraint).suffix.lower()
            _require(suffix in {".phil", ".eff", ".cif"}, "Use ordered .phil, .eff or .cif restraint files")
            restraint_paths.append(_copy(restraint, inputs / f"restraints-{i:03d}{suffix}"))
        _require_standalone_restraints(restraint_paths)
        sources = [_copy(path, inputs / f"source-record-{i:03d}{Path(path).suffix or '.txt'}")
                   for i, path in enumerate(source_records, 1)]
        recipe = inputs / "pairs.json"
        spec = None
        if pair_spec is not None:
            spec = _copy(pair_spec, inputs / "declared-pairs.json")
            generated = _declared_recipe(model_path, spec)
            recipe.write_text(json.dumps(generated, sort_keys=True, allow_nan=False, indent=2) + "\n")
            recipe_model = model_path
        else:
            _copy(pair_recipe, recipe)
            recipe_model = _copy(pair_model, inputs / "pair-source.pdb")
        evidence = _evidence(model_path, original, obs, flags, recipe, recipe_model)
        refs = {"model": _reference(model_path, stage), "original_observations": _reference(original, stage),
                "observations": _reference(obs, stage), "pair_recipe": _reference(recipe, stage),
                "pair_model": _reference(recipe_model, stage),
                "pair_spec": _reference(spec, stage) if spec is not None else None,
                "restraints": [_reference(path, stage) for path in restraint_paths],
                "source_records": [_reference(path, stage) for path in sources]}
        write_record(stage / ROOT_RECORD, {"schema_version": 1, "kind": KIND, "status": "PREPARED_REVIEW",
                     "source_label": source_label.strip(), "files": refs,
                     "flags": {"amplitude": flags.amplitude, "sigma": flags.sigma,
                               "flag_label": flags.flag_label, "test_value": flags.test_value},
                     "evidence": evidence})
        root.mkdir()
        inputs.rename(root / "inputs")
        (stage / ROOT_RECORD).rename(root / ROOT_RECORD)
    return _read(root)[0]


def _read(root):
    record = read_record(path_in(root, ROOT_RECORD))
    _require(record.get("kind") == KIND and record.get("schema_version") == 1
             and record.get("status") == "PREPARED_REVIEW", "Unsupported prepared-source root")
    refs = record["files"]
    _require(isinstance(refs, dict) and set(refs) == {"model", "original_observations", "observations",
             "pair_recipe", "pair_model", "pair_spec", "restraints", "source_records"}
             and isinstance(refs["restraints"], list) and bool(refs["restraints"])
             and isinstance(refs["source_records"], list), "Incomplete prepared-source input inventory")
    paths = {}
    for role, reference in refs.items():
        if isinstance(reference, list):
            paths[role] = [_file(root, item) for item in reference]
        elif reference is not None:
            paths[role] = _file(root, reference)
    _require_standalone_restraints(paths["restraints"])
    if "pair_spec" in paths:
        generated = _declared_recipe(paths["model"], paths["pair_spec"])
        _require(paths["pair_model"] == paths["model"]
                 and json.loads(paths["pair_recipe"].read_text()) == generated,
                 "Saved pair recipe differs from its reviewed declaration")
    flags = OriginalFlags(**record["flags"])
    evidence = _evidence(paths["model"], paths["original_observations"], paths["observations"],
                         flags, paths["pair_recipe"], paths["pair_model"])
    _require(evidence == record["evidence"], "Saved prepared-source evidence or pair intent changed")
    return record, paths, flags


def _native_inventory(attempt, admission, chemistry):
    from .cif_runtime_evidence import expanded_runtime_evidence

    archived = _file(attempt, admission["prepared_archive"])
    with expanded_runtime_evidence(archived, admission["prepared_archive"]["sha256"]) as view:
        prepared = json.loads((view / "evidence/prepared.json").read_text())
    observation = prepared["native_observation"]
    links = set()
    for term in observation["terms"]:
        if term["kind"] != "bond":
            continue
        images = term["atoms"]
        left, right = (json.loads(row["atom"]) for row in images)
        if {left["atom_name"], right["atom_name"]} != {"O3'", "P"}:
            continue
        donor, acceptor = (left, right) if left["atom_name"] == "O3'" else (right, left)
        _require(donor["chain"] == acceptor["chain"]
                 and all(row["rotation"] == IDENTITY_ROTATION
                         and all(Fraction(t) == 0 for t in row["translation"]) for row in images),
                 "Phenix interpreted an unexpected cross-strand or image backbone O3′–P")
        edge = (donor["chain"], donor["residue_number"], acceptor["residue_number"])
        _require(edge not in links, "Phenix returned a repeated O3′–P backbone term")
        links.add(edge)
    _require(links == {tuple(edge) for edge in chemistry["backbone_links"]},
             "The Phenix O3′–P graph differs from the frozen prepared model")
    return {"backbone_links": len(links), "native_terms": len(observation["terms"]),
            "native_term_sha256": observation["terms_sha256"],
            "image_terms": len(prepared["provider_selection"]["additive"])}


def _attempt_path(root, number, phase="preflight"):
    _require(type(number) is int and number > 0, f"Use a positive {phase} attempt number")
    return path_in(root, f"{phase}_{number:03d}")


def _native_request(attempt, reference, source, paths):
    from . import refinement_parallelity as execution

    request = execution.read_execution_request(attempt, reference, checkpoint=CHECKPOINT)
    expected_inputs = [paths["observations"], paths["model"], *paths["restraints"],
                       attempt / "AutoRefine/round_001/autorefine.params"]
    _require(request["parent"] == "prepared-source" and request["policy_id"] == execution.V15_POLICY_ID
             and request["counted_intent"]["current_recipe_sha256"]
             == source["evidence"]["current_recipe_sha256"]
             and [resolve_artifact_path(ref, attempt) for ref in request["inputs"]] == expected_inputs,
             "The native request does not use the frozen source and ordered restraints")
    return request


def _inspect_preflight(root, source, paths, number):
    from . import refinement_parallelity as execution
    from .refinement_counted import read_admission

    attempt = _attempt_path(root, number)
    report = read_record(path_in(attempt, "preflight.json"))
    _require(report.get("kind") == PREFLIGHT_KIND and report.get("schema_version") == 1
             and report.get("attempt") == number
             and report.get("source_receipt_sha256") == source["record_sha256"],
             "The native preflight does not belong to this prepared source")
    _file(attempt, report["log"])
    runtime = path_in(attempt, execution._root(CHECKPOINT))
    _require(not (runtime / "refine").exists() and not (runtime / "refinement-launch.json").exists(),
             "A prepared-source preflight must contain zero refinement launches")
    if report["request"] is not None:
        _native_request(attempt, report["request"], source, paths)
    admission = None
    if report["status"] == "PREFLIGHT_ADMITTED_REVIEW":
        admission = read_admission(attempt, report["request"], report["admission"], checkpoint=CHECKPOINT)
        _require(report["native_inventory"] == _native_inventory(attempt, admission, source["evidence"]["chemistry"]),
                 "The saved native inventory changed")
    else:
        _require(report["status"] == "PREFLIGHT_REFUSED", "Unsupported prepared-source preflight outcome")
    return report, admission


def _final_pairs(attempt, report, source, paths):
    """Label the existing final-state measurements with the admitted pair images."""
    from .refinement_pair_geometry import summary
    from .refinement_parallelity import read_execution_pair_geometry
    from .topostitch_recipe import recipe_digest

    _require(report["status"] == "REFINEMENT_WRITTEN_REVIEW",
             "Pair geometry needs a written refinement. Inspect the refusal without --pair-geometry.")
    model = report["child"]["model"]
    observed = read_execution_pair_geometry(
        attempt, report["execution"], checkpoint=CHECKPOINT, parent="prepared-source",
        model=_file(attempt, model))
    _require(observed is not None, "This refinement has no saved final pair capture.")
    # The original pair model can differ from the coordinates presented to Phenix.
    _, recipe = _intent(paths["model"], paths["pair_recipe"], paths["pair_model"])
    _require(observed["source_model_sha256"] == source["files"]["model"]["sha256"]
             and observed["recipe_sha256"] == recipe_digest(recipe) == source["evidence"]["current_recipe_sha256"],
             "Saved pair geometry does not match the prepared model and current image recipe.")
    rows = {row["pair_id"]: row for row in observed["pairs"]}
    _require(len(rows) == len(observed["pairs"]) == len(recipe["pairs"])
             and set(rows) == {p["pair_id"] for p in recipe["pairs"]},
             "Saved pair identities differ from the prepared image recipe.")
    pairs = []
    for pair in recipe["pairs"]:
        row = rows[pair["pair_id"]]
        _require(row["purpose"] == pair["purpose"], "Saved pair purpose changed.")
        pairs.append({**row, "sites": pair["sites"], "target_operator_xyz": pair["target_operator_xyz"]})
    return {**summary(observed), "pairs": pairs, "written_model_sha256": model["sha256"],
            "source_model_sha256": observed["source_model_sha256"], "recipe_sha256": observed["recipe_sha256"]}


def inspect(directory, *, attempt_number=None, refinement_number=None, pair_geometry=False):
    """Reopen the frozen source and optional native attempt without starting a tool."""
    root = Path(directory).resolve(strict=True)
    source, paths, flags = _read(root)
    _require(attempt_number is None or refinement_number is None, "Inspect one native attempt at a time")
    _require(not pair_geometry or refinement_number is not None, "Use --pair-geometry with --refinement N.")
    if refinement_number is not None:
        report = _inspect_refinement(root, source, paths, flags, refinement_number)
        result = {"prepared_source": source, "refinement": report}
        if pair_geometry:
            attempt = _attempt_path(root, refinement_number, "refinement")
            result["final_pairs"] = _final_pairs(attempt, report, source, paths)
        return result
    if attempt_number is not None:
        report, _ = _inspect_preflight(root, source, paths, attempt_number)
        return {"prepared_source": source, "preflight": report}
    return source


def _discover_native(phenix_root):
    from .config import load_config
    from .phenix_runtime import discover_phenix

    phenix = discover_phenix(load_config(), explicit=phenix_root)
    _require("phenix.python" in phenix.executables, "Prepared-source review requires phenix.python")
    return phenix


def _prepare_native_attempt(attempt, paths, flags, phenix):
    from . import refinement_parallelity as execution
    from .autorefine import (ReflectionPlan, build_refine_command, reflection_selector_policy,
                             write_recipe_parameters)
    from .refinement_counted import COMPACT_CONTROL_PROTOCOL

    round_dir = path_in(attempt, "AutoRefine/round_001")
    round_dir.mkdir(parents=True)
    parameters = round_dir / "autorefine.params"
    plan = ReflectionPlan((flags.amplitude, flags.sigma), flags.flag_label, flags.test_value,
                          False, (), None, False, False, None)
    _, rebound = _intent(paths["model"], paths["pair_recipe"], paths["pair_model"])
    write_recipe_parameters(parameters, selector_policy=reflection_selector_policy(phenix.version),
                            observations=paths["observations"], reflection_plan=plan, macro_cycles=1,
                            processor_count=1, anomalous_atom_selections=(), real_space_sites=False,
                            adp_mode="none", refine_occupancies=False, anomalous_mode="off",
                            refine_coordinates=True, optimize_weights=False,
                            counted_protocol=COMPACT_CONTROL_PROTOCOL, counted_crystal=rebound["crystal"])
    command = build_refine_command(phenix.executables["phenix.refine"], paths["model"],
                                   paths["observations"], paths["restraints"], parameters, plan,
                                   counted_protocol=COMPACT_CONTROL_PROTOCOL)
    return execution.prepare_execution(
        attempt, checkpoint=CHECKPOINT, parent="prepared-source",
        inputs=[paths["observations"], paths["model"], *paths["restraints"], parameters],
        command=command, python_executable=phenix.executables["phenix.python"], macro_cycles=1,
        runtime_policy=execution.V15_POLICY_ID,
        counted_pair_request={"recipe": paths["pair_recipe"], "source_model": paths["pair_model"]})


def preflight(directory, *, phenix_root=None, attempt_number=1, timeout=600):
    """Run the existing native model-only read exactly once in a fresh attempt."""
    from .cif_generation import _terminate_owned_group
    from .refinement_counted import read_admission, seal_admission

    _require(math.isfinite(timeout) and timeout > 0, "Use a finite positive preflight timeout")
    root = Path(directory).resolve(strict=True)
    record, paths, flags = _read(root)
    phenix = _discover_native(phenix_root)
    attempt = _attempt_path(root, attempt_number)
    attempt.mkdir()
    round_dir = path_in(attempt, "AutoRefine/round_001")
    log = attempt / "launcher.log"
    request = admission_ref = native_inventory = returncode = error = pid = None
    started = time.monotonic()
    with log.open("xb") as stream:
        try:
            request, command, _ = _prepare_native_attempt(attempt, paths, flags, phenix)
            process = subprocess.Popen(command, cwd=round_dir, env=phenix.environment, stdout=stream,
                                       stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                       start_new_session=sys.platform != "win32")
            pid = process.pid
            try:
                returncode = process.wait(timeout=timeout)
            except BaseException:
                _terminate_owned_group(process)
                returncode = process.returncode
                raise
            _require(returncode == 0, f"Phenix preflight stopped with exit code {returncode}")
            admission_ref = seal_admission(attempt, request, checkpoint=CHECKPOINT, preflight_returncode=0)
            admission = read_admission(attempt, request, admission_ref, checkpoint=CHECKPOINT)
            native_inventory = _native_inventory(attempt, admission, record["evidence"]["chemistry"])
        except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
            error = str(exc)
    write_record(attempt / "preflight.json", {"kind": PREFLIGHT_KIND, "schema_version": 1,
                 "attempt": attempt_number, "source_receipt_sha256": record["record_sha256"],
                 "status": "PREFLIGHT_REFUSED" if error is not None else "PREFLIGHT_ADMITTED_REVIEW",
                 "phenix_version": phenix.version, "timeout_seconds": timeout, "returncode": returncode,
                 "pid": pid, "elapsed_seconds": time.monotonic() - started,
                 "request": request, "admission": admission_ref, "log": _reference(log, attempt),
                 "native_inventory": native_inventory, "error": error})
    return inspect(root, attempt_number=attempt_number)


def _reference_preflight(root, source, paths, number):
    report, admission = _inspect_preflight(root, source, paths, number)
    _require(report["status"] == "PREFLIGHT_ADMITTED_REVIEW",
             "Select an admitted zero-cycle preflight before starting refinement")
    receipt = _reference(path_in(_attempt_path(root, number), "preflight.json"), root)
    return receipt, report["native_inventory"], admission


def _same_force_policy(inventory, admission, reference):
    _, prior_inventory, prior_admission = reference
    _require(inventory == prior_inventory and all(admission[key] == prior_admission[key]
             for key in ("scope", "compiled_binding_sha256", "provider_selection_sha256")),
             "Fresh native admission differs from the selected preflight force policy")


def _atomic_adps(data):
    """Read B, occupancy and the six optional PDB tensor fields in atom order."""
    rows = []
    previous = None
    for line in data.splitlines():
        if line.startswith((b"ATOM  ", b"HETATM")):
            q, b = float(line[54:60]), float(line[60:66])
            _require(math.isfinite(q) and math.isfinite(b), "Invalid atomic B or occupancy")
            rows.append((q, b, None))
            previous = line[6:27]
        else:
            if line.startswith(b"ANISOU"):
                _require(previous == line[6:27] and len(line) >= 70, "Detached or incomplete PDB ANISOU")
                u = tuple(int(line[i:i + 7]) for i in range(28, 70, 7))
                rows[-1] = (*rows[-1][:2], u)
            previous = None
    return rows


def _check_fixed_adps(source, child):
    # Phenix can rewrite B from the rounded PDB tensor. The incoming B
    # may have been printed from the original, higher-precision tensor.
    for (q, b, u), (q2, b2, u2) in zip(_atomic_adps(source), _atomic_adps(child), strict=True):
        _require(q == q2 and u == u2, "Fixed-B/Q refinement changed occupancy or ANISOU")
        if b != b2:
            _require(u is not None, "Fixed-B/Q refinement changed an isotropic B")
            equivalent = 8 * math.pi**2 * sum(u[:3]) / 30000
            half_b = .005 + 1e-9
            half_u_as_b = 8 * math.pi**2 * .00005
            _require(abs(b - equivalent) <= half_b + half_u_as_b and abs(b2 - equivalent) <= half_b,
                     "Fixed-B/Q refinement changed B beyond ANISOU printing precision")


def _written_child(attempt, source, paths, flags):
    import gemmi
    from . import refinement_parallelity as execution
    from .topostitch_recipe import model_atom_rows

    native = json.loads(path_in(attempt, execution._root(CHECKPOINT) + "/refine/result.json").read_text())
    model = path_in(attempt, "AutoRefine/round_001/refined_001.pdb")
    mtz = path_in(attempt, "AutoRefine/round_001/refined_001.mtz")
    written = native["written_model"]
    model_bytes = model.read_bytes()
    _require(written["sha256"] == file_sha256(model) and written["size"] == len(model_bytes),
             "Refined PDB differs from the completed native writer evidence")
    source_bytes = paths["model"].read_bytes()
    _require(model_atom_rows(model_bytes) == model_atom_rows(source_bytes),
             "Refined PDB changed the frozen atom identities or order")
    _check_fixed_adps(source_bytes, model_bytes)
    _require(_measure_model(model) == source["evidence"]["chemistry"],
             "Refined PDB changed the frozen strand and backbone inventory")
    effective, expected = _reflection_table(paths["observations"], flags)
    placed = gemmi.read_structure(str(model))
    _require(gemmi.find_spacegroup_by_name(placed.spacegroup_hm) == effective.spacegroup
             and placed.cell.is_similar(effective.cell, 1e-4, 0.01),
             "Refined PDB changed the written crystal frame")
    for suffix in ("", "-filtered"):
        native_flags = OriginalFlags("F-obs" + suffix, "SIGF-obs" + suffix, "R-free-flags", flags.test_value)
        output, rows = _reflection_table(mtz, native_flags)
        _require(output.spacegroup == effective.spacegroup
                 and output.cell.is_similar(effective.cell, 1e-6, 1e-4) and rows == expected,
                 "Written Phenix observations differ in crystal frame, membership, F/SIGF or original Free R flags")
    data = source["evidence"]["observations"]
    return {"model": _reference(model, attempt), "native_mtz": _reference(mtz, attempt),
            "work": data["work"], "test": data["test"]}


def _trial_diagnostics(attempt):
    from . import refinement_parallelity as execution

    runtime = execution._root(CHECKPOINT)
    names = ("preflight.log", "preflight-process.json", "refine.log", "refine-process.json",
             runtime + "/preflight/result.json", runtime + "/refinement-launch.json",
             runtime + "/refine/result.json")
    return [_reference(path, attempt) for name in names if (path := path_in(attempt, name)).is_file()]


def _inspect_refinement(root, source, paths, flags, number):
    from . import refinement_parallelity as execution
    from .refinement_counted import read_admission

    attempt = _attempt_path(root, number, "refinement")
    report = read_record(path_in(attempt, "refinement.json"))
    _require(report.get("kind") == REFINEMENT_KIND and report.get("schema_version") == 1
             and report.get("attempt") == number
             and report.get("source_receipt_sha256") == source["record_sha256"],
             "The refinement does not belong to this prepared source")
    prior = _reference_preflight(root, source, paths, report["reference_preflight"])
    _require(report["reference_preflight_receipt"] == prior[0], "The selected preflight receipt changed")
    _require(report["diagnostics"] == _trial_diagnostics(attempt), "Saved refinement diagnostics changed")
    if report["request"] is not None:
        _native_request(attempt, report["request"], source, paths)
    successful = report["status"] == "REFINEMENT_WRITTEN_REVIEW"
    if report["execution"] is not None:
        stopped = execution.validate_execution(attempt, report["execution"], checkpoint=CHECKPOINT,
                                               parent="prepared-source", usable=successful)
        _require(stopped["request"] == report["request"]
                 and stopped.get("counted_admission") == report["admission"],
                 "Refinement execution differs from the recorded request or force admission")
    if successful:
        _require(report["execution"] is not None and report["error"] is None,
                 "Written child lacks a completed counted execution")
        admission = read_admission(attempt, report["request"], report["admission"], checkpoint=CHECKPOINT)
        inventory = _native_inventory(attempt, admission, source["evidence"]["chemistry"])
        _same_force_policy(inventory, admission, prior)
        _require(report["native_inventory"] == inventory and report["child"] == _written_child(attempt, source, paths, flags),
                 "Written child or native force inventory changed")
    else:
        _require(report["status"] == "REFINEMENT_REFUSED" and report["child"] is None
                 and isinstance(report["error"], dict), "Unsupported prepared-source refinement outcome")
    return report


def _run_trial_phase(attempt, phase, command, phenix, deadline):
    from .campaign_process import run_owned_command

    remaining = deadline - time.monotonic()
    _require(remaining > 0, "Prepared-source refinement exhausted its total native time budget")
    return run_owned_command(command, log_path=attempt / f"{phase}.log",
                             cwd=path_in(attempt, "AutoRefine/round_001"),
                             environment=phenix.environment, timeout_seconds=remaining,
                             on_process=lambda identity: write_record(attempt / f"{phase}-process.json", identity))


def refine(directory, *, reference_preflight, phenix_root=None, attempt_number=1, timeout=780):
    """Run a fresh counted XYZ cycle and bind the native written child for review."""
    from . import refinement_parallelity as execution
    from .campaign_process import CampaignProcessError
    from .refinement_counted import read_admission, refinement_command, seal_admission

    _require(math.isfinite(timeout) and timeout > 0, "Use a finite positive refinement timeout")
    started = time.monotonic()
    deadline = started + timeout
    root = Path(directory).resolve(strict=True)
    source, paths, flags = _read(root)
    prior = _reference_preflight(root, source, paths, reference_preflight)
    phenix = _discover_native(phenix_root)
    attempt = _attempt_path(root, attempt_number, "refinement")
    attempt.mkdir()
    request = admission_ref = native_inventory = execution_ref = child = error = None
    phase = "prepare"
    try:
        request, preflight_command, _ = _prepare_native_attempt(attempt, paths, flags, phenix)
        phase = "preflight"
        code = _run_trial_phase(attempt, phase, preflight_command, phenix, deadline)
        _require(code == 0, f"Phenix preflight stopped with exit code {code}")
        phase = "admission"
        admission_ref = seal_admission(attempt, request, checkpoint=CHECKPOINT, preflight_returncode=0)
        admission = read_admission(attempt, request, admission_ref, checkpoint=CHECKPOINT)
        native_inventory = _native_inventory(attempt, admission, source["evidence"]["chemistry"])
        _native_request(attempt, request, source, paths)
        _same_force_policy(native_inventory, admission, prior)
        phase = "refine"
        with refinement_command(attempt, request, admission_ref, checkpoint=CHECKPOINT,
                                python_executable=phenix.executables["phenix.python"]) as command:
            code = _run_trial_phase(attempt, phase, command, phenix, deadline)
        execution_ref = execution.finish_execution(attempt, request, checkpoint=CHECKPOINT,
            preflight_returncode=0, refinement_returncode=code, counted_admission=admission_ref)
        _require(code == 0, f"Phenix refinement stopped with exit code {code}")
        phase = "write"
        child = _written_child(attempt, source, paths, flags)
    except (OSError, ValueError, RuntimeError, KeyError, CampaignProcessError,
            subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        error = {"phase": phase, "type": type(exc).__name__,
                 "message": str(exc) or "Prepared-source refinement interrupted",
                 "process_stop_verified": getattr(exc, "stopped_verified", None)}
    write_record(attempt / "refinement.json", {"kind": REFINEMENT_KIND, "schema_version": 1,
                 "attempt": attempt_number, "source_receipt_sha256": source["record_sha256"],
                 "status": "REFINEMENT_WRITTEN_REVIEW" if child is not None else "REFINEMENT_REFUSED",
                 "reference_preflight": reference_preflight, "reference_preflight_receipt": prior[0],
                 "phenix_version": phenix.version,
                 "timeout_seconds": timeout, "elapsed_seconds": time.monotonic() - started,
                 "request": request, "admission": admission_ref, "execution": execution_ref,
                 "native_inventory": native_inventory, "diagnostics": _trial_diagnostics(attempt),
                 "child": child, "error": error})
    return inspect(root, refinement_number=attempt_number)


def _pair_table(result):
    """Distances in this table are deviations from the declared contact targets."""
    observed = result["final_pairs"]

    def site(row):
        return f"{row['chain']}{row['residue_number']}{row['insertion_code']}"

    def metric(row, key):
        if not row["count"]:
            return "—"
        return f"{row[key]:.3f} ({row['count']})"

    lines = [
        f"Refinement {result['refinement']['attempt']} · REVIEW · declared pairs {observed['pair_count']}",
        "Final state written by Phenix. The image applies to the second site.",
        "RMS deviations from targets (term counts) · — means no measured terms.",
        "Sites · second image · distance Å · angle ° · pair ID",
    ]
    for pair in observed["pairs"]:
        first, second = map(site, pair["sites"])
        geometry = pair["geometry"]
        lines.append(" · ".join([f"{first} → {second}", pair["target_operator_xyz"],
                                 metric(geometry["bond"], "rms_deviation_angstrom"),
                                 metric(geometry["angle"], "rms_deviation_degrees"),
                                 json.dumps(pair["pair_id"])]))
    lines.append("Covalent geometry UNASSESSED. No model approval. For plane measures use --pair-geometry json.")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("prepare", help="freeze a reviewed external DNA model and original data")
    build.add_argument("directory", type=Path)
    for name in ("model", "observations", "original-observations"):
        build.add_argument("--" + name, type=Path, required=True)
    build.add_argument("--restraint", type=Path, action="append", required=True)
    build.add_argument("--source-label", required=True)
    build.add_argument("--source-record", type=Path, action="append", default=[])
    build.add_argument("--amplitude", default="F")
    build.add_argument("--sigma", default="SIGF")
    build.add_argument("--free-label", default="FreeR_flag")
    build.add_argument("--test-value", type=int, required=True)
    pair = build.add_mutually_exclusive_group(required=True)
    pair.add_argument("--pair-spec", type=Path, help="JSON array of explicitly reviewed pairs and images")
    pair.add_argument("--pair-recipe", type=Path, help="Existing canonical image-pair recipe")
    build.add_argument("--pair-model", type=Path, help="Exact model bound by an existing recipe")
    read = commands.add_parser("inspect", help="reopen and check a relocated preparation")
    read.add_argument("directory", type=Path)
    read.add_argument("--pair-geometry", choices=("table", "json"), nargs="?", const="table",
                      help="With --refinement N, show the measured pairs and images (default table, or json)")
    inspect_attempt = read.add_mutually_exclusive_group()
    inspect_attempt.add_argument("--attempt", type=int, help="Numbered zero-cycle preflight")
    inspect_attempt.add_argument("--refinement", type=int, help="Numbered prepared-source refinement")
    run = commands.add_parser("preflight", help="read the native Phenix forces without optimizing")
    run.add_argument("directory", type=Path)
    run.add_argument("--attempt", type=int, default=1)
    run.add_argument("--phenix-root", type=Path)
    run.add_argument("--timeout", type=float, default=600)
    trial = commands.add_parser("refine", help="Run one fixed-weight XYZ cycle and retain a REVIEW child")
    trial.add_argument("directory", type=Path)
    trial.add_argument("--preflight", type=int, required=True, help="Admitted zero-cycle force inventory to match")
    trial.add_argument("--attempt", type=int, default=1)
    trial.add_argument("--phenix-root", type=Path)
    trial.add_argument("--timeout", type=float, default=780, help="Combined preflight and refinement time budget in seconds")

    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            result = prepare(args.directory, model=args.model, observations=args.observations,
                             original_observations=args.original_observations,
                             flags=OriginalFlags(args.amplitude, args.sigma, args.free_label, args.test_value),
                             restraints=args.restraint, source_label=args.source_label, source_records=args.source_record,
                             pair_spec=args.pair_spec, pair_recipe=args.pair_recipe, pair_model=args.pair_model)
        elif args.command == "preflight":
            result = preflight(args.directory, phenix_root=args.phenix_root,
                               attempt_number=args.attempt, timeout=args.timeout)
        elif args.command == "refine":
            result = refine(args.directory, reference_preflight=args.preflight, phenix_root=args.phenix_root,
                            attempt_number=args.attempt, timeout=args.timeout)
        else:
            result = inspect(args.directory, attempt_number=args.attempt,
                             refinement_number=args.refinement, pair_geometry=args.pair_geometry is not None)
            if args.pair_geometry == "table":
                print(_pair_table(result))
                return 0
        print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
        refused = (result.get("preflight", {}).get("status") == "PREFLIGHT_REFUSED"
                   or result.get("refinement", {}).get("status") == "REFINEMENT_REFUSED")
        return 2 if refused else 0
    except (OSError, ValueError, RuntimeError, KeyError, ImportError) as exc:
        print(f"Prepared-source review refused: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
