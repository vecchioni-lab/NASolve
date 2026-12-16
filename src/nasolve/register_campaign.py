"""Read a stopped campaign placement into a separate drawing and contact review."""
import json
from pathlib import Path

from .automr_input import read_sequence_file
from .campaign_execution import execution_status
from .campaign_records import job_relative, path_in, read_record, verify_artifact


def _writer(root, entry, state):
    """Resolve only the selected Phaser pair recorded under this exact run."""
    config = entry["effective_config"]
    inputs = entry["inputs"]
    if (config["mode"] != "nonstandard" or "sequence_source" not in inputs
            or (config.get("sequence_source") or {}).get("kind") != "sequence-file"):
        raise ValueError("Plan a nonstandard campaign with sequence_file naming a separate seven-strand order")
    folder = job_relative(entry["id"], state["attempts"][-1]["number"], "phaser")
    receipt = read_record(path_in(root, folder + "/result.json"))
    if (state["last_stage_receipt"] != {"stage": "phaser", "record_sha256": receipt["record_sha256"]}
            or receipt["status"] != "MR_SUCCESS" or receipt["run"] != state["run"]):
        raise ValueError("Review requires a paused successful Phaser writer")
    snapshot = receipt["run_report_snapshot"]
    verify_artifact(root, snapshot)
    report = json.loads(path_in(root, snapshot["relative_path"]).read_bytes())
    if report["stage"] != "phaser" or report["status"] != "MR_SUCCESS":
        raise ValueError("Missing original successful Phaser report")
    model, order, evidence = {}, inputs["sequence_source"], {}
    for kind in ("pdb", "mtz"):
        key = state["run"] + "/Phaser/mr_solution." + kind
        matches = [r for r in receipt["artifacts"] if r["relative_path"] == key]
        if len(matches) != 1 or matches[0]["sha256"] != report["execution"]["phaser"][f"solution_{kind}_sha256"]:
            raise ValueError(f"The recorded Phaser {kind} writer is inconsistent")
        verify_artifact(root, matches[0])
        model[kind] = path_in(root, key)
        evidence["model" if kind == "pdb" else "map"] = matches[0]["sha256"]
    verify_artifact(root, order)
    source = path_in(root, order["relative_path"])
    sequences = read_sequence_file(source)
    if len(sequences) != 7 or sequences != entry["effective_config"]["sequences"]:
        raise ValueError("The frozen sequence file must describe all seven physical strands")
    return model, source, sequences, evidence


def campaign_inputs(root, case, out):
    """Reconcile against the original job, its inputs and its immutable stage receipt."""
    import gemmi
    root = Path(root).resolve()
    if Path(out).resolve().is_relative_to(root):
        raise ValueError("Choose a new review folder outside the campaign")
    report = execution_status(root)
    state = report.get("execution") or {}
    choices = [item for item in state.get("datasets", []) if item["id"] == case]
    if (len(choices) != 1 or choices[0]["status"] != "PAUSED" or choices[0]["next_stage"] != "postmr"
            or choices[0]["live_process"]):
        raise ValueError("Use a verified dataset paused after Phaser and before PostMR")
    item = choices[0]
    entry = next(row for row in report["datasets"] if row["id"] == case)
    if entry.get("integrity") != "OK":
        raise ValueError("Resolve campaign input drift before reviewing a placement")
    model, source, sequences, digests = _writer(root, entry, item)
    data = entry["inputs"]["reflections"]
    verify_artifact(root, data)
    original = gemmi.read_mtz_file(str(path_in(root, data["relative_path"])))
    written = gemmi.read_mtz_file(str(model["mtz"]))
    if (not written.spacegroup or not original.spacegroup
            or original.spacegroup.operations() != written.spacegroup.operations()
            or not original.cell.is_similar(written.cell, 1e-4, .02)):
        raise ValueError("The written Phaser setting differs from the indexed data. Review the crystal frame.")
    origin = {"dataset": case, "run": item["run"], "plan_fingerprint": report["fingerprint"],
              "stage_record_sha256": item["last_stage_receipt"]["record_sha256"],
              "order_sha256": entry["inputs"]["sequence_source"]["sha256"],
              "observations_sha256": data["sha256"], "writers": digests,
              "provisional": item["provisional"], "working_only_established": False}
    return model, source, sequences, origin


def require_local_cut(decision, prepared, target):
    """Never turn a rod rotation or a different map candidate into a recut."""
    next_step = decision["next"]
    if next_step["action"] not in {"TEST_LOCAL_CENTRE_CUT", "COMPARE_ORDERED_CENTRE_CUT"}:
        raise ValueError("No supported local centre cut was proposed. Keep the register review.")
    trial = decision["trials"][next_step["trial_index"]]
    if (trial["action"] != next_step["action"] or trial["target_centre_start"] != target
            or trial["rod_shift"] or trial["changed_bases"] or trial["new_crossovers"]
            or trial["added_joins"] != 1 or trial["removed_joins"] != 1
            or prepared["source_model_sha256"] != decision["parent"]["sha256"]
            or trial["seed_sha256s"] != [prepared["seed_model_sha256"]]):
        raise ValueError("The proposed join does not match the explicit single centre recut")
    return trial


def try_join(folder, report, phenix):
    """Test one requested local change outside the campaign. No diffraction fitting."""
    from .phenix_runtime import installation_from_candidate
    from .register_recovery import _member, prepare, recover
    from .register_refinement_policy import build_policies
    from .register_triage import followup

    if not report.get("map_review") or not report.get("construction"):
        raise ValueError("No comparable map and ordered construction. Inspect doctor.json first.")
    folder = folder.resolve()
    packet = path_in(folder, report["map_review"]["packet"])
    construction = _member(folder, report["construction"], report["construction_sha256"])
    job = prepare(construction)
    require_local_cut(followup(packet), job, report["target_centre_start"])
    programs = installation_from_candidate(phenix).executables
    if not programs.get("phenix.python"):
        raise ValueError("The selected Phenix installation needs phenix.python")
    forces, out = folder / "restraints", folder / "recovered"
    policy = build_policies(construction, out=forces, ready_set=programs["phenix.ready_set"])
    if policy["seed_model_sha256"] != job["seed_model_sha256"]:
        raise ValueError("Restraints belong to a different seed")
    result = recover(construction, geometry_phil=forces / "geometry.phil",
                     force_policy=forces / "physical-policy.json",
                     phenix_python=programs["phenix.python"], out=out)
    if result["status"] != "UNTESTED":
        after = followup(packet, [out / "recovery.json"])
        with (folder / "followup.json").open("x", encoding="utf-8") as handle:
            json.dump(after, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
    return result
