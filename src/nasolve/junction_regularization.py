"""Compare registered phosphates after complete, unselected Phenix branches."""
from __future__ import annotations

from hashlib import sha256
import json
import math

from .autorefine import _reported_diffraction_targets, build_reflection_plan, execute_autorefine
from .campaign_records import path_in, write_record
from .checkpoint_native import capture_checkpoint_native
from .checkpoints import _ref_path, read_registry, resolve_checkpoint
from .cif_phosphate_oxygen_order import read_named_oxygen_order
from .refine_doctor import audit_free_r_flags
from .refinement_phosphate import PhosphateRequest, _inspections, _prior_intent, saved_refinement


_CYCLES = 5


def _require_complete(steps):
    if steps != [(n, _CYCLES) for n in range(1, _CYCLES + 1)]:
        raise ValueError("Could not verify all five macrocycles in order. No Rwork comparison.")


def compare_work(control, trial, steps):
    """Only compare native endpoints on the same observed file and indexed work/test split."""
    _require_complete(steps)
    for key in ("observations_sha256", "selector"):
        if not control.get(key) or control[key] != trial.get(key):
            return {"status": "UNASSESSED", "reason": "Input file or reflection selector differs"}
    for key in ("flags_sha256", "work", "free"):
        if not control["finish"].get(key) or control["finish"][key] != trial["finish"].get(key):
            return {"status": "UNASSESSED", "reason": "Final signed reflection indices or Free roles differ"}
    first, last = control.get("r_work"), trial.get("r_work")
    if not all(type(x) in (int, float) and math.isfinite(x) for x in (first, last)):
        return {"status": "UNASSESSED", "reason": "Missing final Rwork"}
    return {"status": "MEASURED", "change": last - first, "crossed_030": first <= .30 < last}


def _link(run, checkpoint, identifier):
    ancestor, _, saved = saved_refinement(
        run, checkpoint, identifier=identifier, restraint_deviations=True, flanking_geometry=True,
    )
    joint = saved["written_restraint_geometry"]
    flank = saved["flanking_residue_geometry"]
    if flank["status"] != "OBSERVED":
        raise ValueError(f"Inspect incomplete flanking geometry for continuation {identifier}")
    oxygen = read_named_oxygen_order(
        _ref_path(checkpoint["model"], "final model", run), joint["written_model_sha256"],
        joint["phosphate_site"], joint["o3_site"], joint["oxygen_operator_xyz"],
    )
    terms = [
        dict(atoms=[atom[1] for atom in term["atoms"]], kind=term["kind"], target=term["target"],
             width=term["restraint_width"], **term["written"])
        for term in joint["terms"]
    ]
    # Keep local sugar and phosphate strain visible even if the crossing angles recover.
    adjacent = []
    for site in flank["sites"]:
        if site["site"] not in flank["junction"]:
            continue
        for family in ("bonds", "angles"):
            for row in site[family]["rows"]:
                if (row["origin"] == "covalent geometry" and row["weight"] > 0 and not row.get("slack")
                        and row["signed_widths"] is not None):
                    adjacent.append(dict(site=site["site"], atoms=row["atoms"], value=row["measured"],
                                         target=row["target"], width=row["sigma"],
                                         delta_in_widths=row["signed_widths"]))
    if {row["site"] for row in adjacent} != set(flank["junction"]):
        raise ValueError(f"Missing covalent neighbours at continuation {identifier}")
    return dict(continuation_id=identifier, ancestor=ancestor, sites=flank["junction"],
                oxygen_operator_xyz=joint["oxygen_operator_xyz"], oxygen_sign=oxygen.get("sign"),
                reference_terms_sha256=joint["reference_terms_sha256"], terms=terms,
                flanking_geometry_sha256=flank["geometry_sha256"], adjacent=adjacent,
                joint_gradient_calls=saved["full_gradient_calls"]), saved["reflections"]["finish"]


def _snapshot(run, registry, checkpoint):
    prior = _prior_intent(run, registry, checkpoint)
    if prior is None or not _inspections(prior):
        raise ValueError("Choose a completed refinement with registered crystal phosphates. See nasolve guide junctions.")
    identifiers = [item["registered_continuation"]["continuation_id"] for item in _inspections(prior)]
    links = []
    for identifier in identifiers:
        link, finish = _link(run, checkpoint, identifier)
        links.append(link)
    metrics = checkpoint["metrics"]
    return dict(checkpoint=checkpoint["id"], model_sha256=checkpoint["model"]["sha256"],
                observations_sha256=checkpoint["observations"]["sha256"],
                selector=checkpoint["reflection_selector_mode"], finish=finish, links=links,
                r_work=metrics.get("r_work"), r_free=metrics.get("r_free"), clashscore=metrics.get("clashscore"))


def _literal(registry, identifier):
    checkpoint = resolve_checkpoint(registry, identifier)
    if checkpoint["id"] != identifier:
        raise ValueError("Use an unambiguous checkpoint ID, without bookmark redirection")
    return checkpoint


def _branch(run, parent, current, recipe, installed, receipt, progress):
    _, registry = read_registry(run)
    if registry["current"] != current or _literal(registry, parent["id"]) != parent:
        raise ValueError("Checkpoint selection or starting inputs changed before the junction comparison")
    result = execute_autorefine(
        run, installed.executables["phenix.refine"], installed.executables["phenix.mtz.dump"],
        phenix_version=installed.version, environment=installed.environment,
        from_checkpoint=parent["id"], expected_registry_sha256=registry.get("record_sha256"),
        recipe=recipe, macro_cycles=_CYCLES, long_junction_fit=True,
        correct_native_parallelity=True, phenix_python_executable=installed.executables["phenix.python"],
        phosphate_request=PhosphateRequest(receipt),
        progress=lambda name, path: progress(recipe, name, path),
    )
    _, registry = read_registry(run)
    child = _literal(registry, result.checkpoint_id)
    if (child.get("parent") != parent["id"] or not child.get("usable") or result.selected_as_current
            or registry["current"] != current or child.get("recipe") != recipe):
        raise ValueError(f"Inspect incomplete junction trial {result.checkpoint_id}. No comparison was made.")
    log = _ref_path(child["outputs"]["full_log"], "completed refinement log", run)
    targets = _reported_diffraction_targets(log.read_text(encoding="utf-8", errors="replace"))
    steps = [(row["macro_cycle"], row["total_cycles"]) for row in targets]
    _require_complete(steps)
    measured = _snapshot(run, registry, child)
    measured.update(recipe=recipe, cycles=steps, log_sha256=child["outputs"]["full_log"]["sha256"])
    return measured


def _same_junctions(parent, result):
    keys = ("ancestor", "continuation_id", "sites", "oxygen_operator_xyz", "reference_terms_sha256")
    return [[row[k] for k in keys] for row in parent["links"]] == [
        [row[k] for k in keys] for row in result["links"]
    ]


def regularize_junctions(run_directory, checkpoint, output, installed, progress):
    """Capture once. Test both weights from one verified parent without selecting either child."""
    if not checkpoint:
        raise ValueError("Name the exact starting refinement with --from")
    run, registry = read_registry(run_directory)
    parent = _literal(registry, checkpoint)
    if "phenix.python" not in installed.executables:
        raise ValueError("The junction comparison needs phenix.python")
    start = _snapshot(run, registry, parent)
    observations = _ref_path(parent["observations"], "original observations", run)
    plan = build_reflection_plan(
        json.loads((run / "report.json").read_text(encoding="utf-8")), observations,
        installed.executables["phenix.mtz.dump"], installed.environment, phase_file=None, run_directory=run,
    )
    folder = output.expanduser().resolve()
    # Capture creates the fresh directory outside the run. Never repurpose a previous review.
    capture = capture_checkpoint_native(run, checkpoint, folder, installed)
    pin = capture["receipt"]
    receipt = path_in(folder, pin["relative_path"])
    if (capture["model_sha256"] != start["model_sha256"] or capture["checkpoint"] != checkpoint
            or sha256(receipt.read_bytes()).hexdigest() != pin["sha256"]):
        raise ValueError("The new native reading does not match this starting checkpoint")
    audit = audit_free_r_flags(observations, plan.free_r_label, plan.free_r_test_value,
                               installed.executables["phenix.python"], folder, installed.environment)
    if audit.valid is not True:
        raise ValueError(f"Inspect the Free-R audit before refinement at {audit.log_path}")
    branches = []
    for recipe in ("AutoRefine/default", "AutoRefine/geometry-conservative"):
        if sha256(receipt.read_bytes()).hexdigest() != pin["sha256"]:
            raise ValueError("The native receipt changed during the comparison")
        branch = _branch(run, parent, registry["current"], recipe, installed, receipt, progress)
        if not _same_junctions(start, branch):
            raise ValueError("The source, image or reference terms changed. No junction comparison was made.")
        branches.append(branch)
    control, trial = branches
    return write_record(folder / "junctions-review.json", {
        "kind": "junction-regularization", "schema_version": 1, "status": "INSPECTION_REQUIRED",
        "phenix_version": installed.version, "native_receipt_sha256": pin["sha256"],
        "current": registry["current"], "start": start, "standard": control, "conservative": trial,
        "free_audit": {"status": audit.status, "warnings": list(audit.warnings)},
        "r_work": compare_work(control, trial, trial["cycles"]),
    })


def summary_lines(report):
    yield "INSPECTION_REQUIRED    Five cycles each. Both trials remain unselected."
    states = [report[key] for key in ("start", "standard", "conservative")]
    yield "Columns are parent | standard | geometry-conservative     " + " | ".join(
        s["checkpoint"] for s in states)
    for group in zip(*(s["links"] for s in states), strict=True):
        label = " → ".join(group[0]["sites"]) + "   O3′ image " + group[0]["oxygen_operator_xyz"]
        yield label
        for terms in zip(*(row["terms"] for row in group), strict=True):
            first = terms[0]
            if first["kind"] == "angle":
                atoms = "–".join(first["atoms"]).replace("'", "′")
                readings = " | ".join(f"{row['value']:.2f}°" for row in terms)
                yield f"  {atoms}   {readings}    target {first['target']:g}°"
        worst = [max(abs(item["delta_in_widths"]) for item in row["adjacent"]) for row in group]
        yield "  Largest adjacent covalent deviation   " + " | ".join(f"{v:.2f}σ" for v in worst)
        if any(not g["oxygen_sign"] or g["oxygen_sign"] != group[0]["oxygen_sign"] for g in group):
            yield "  Check phosphate oxygen order. It changed or could not be measured."
    comparison = report["r_work"]
    if comparison["status"] == "MEASURED":
        yield (f"Final Rwork   {states[1]['r_work']:.4f} | {states[2]['r_work']:.4f}   "
               f"geometry minus standard {comparison['change']:+.4f} on {states[2]['finish']['work']} working reflections")
        if comparison["crossed_030"]:
            yield "Rwork rose through 0.30. Hold the repair for review."
    else:
        yield "Rwork comparison unavailable. " + comparison["reason"]
    for warning in report["free_audit"]["warnings"]:
        yield "Free-R audit   " + warning
    yield "Inspect both models, maps, contacts and flanking sugars before choosing a checkpoint."
