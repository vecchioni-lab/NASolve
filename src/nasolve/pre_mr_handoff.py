"""Receive one deliberately chosen complete DNA placement into a fresh ordinary AutoMR run."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import shutil

from .automr import prepare_automr
from .automr_input import read_intent, read_sequence_file, resolve_automr_input
from .model_assessment import file_sha256
from .phaser import complete_phaser_log, tfz_status
from .pre_mr_pose import read_pose
from .pre_mr_reflections import OriginalFlags, handoff_selection, select_work
from .pre_mr_scaffold import _read_product, _validated_residue, _link
from .run_context import RUN_ANCHOR, artifact_reference, resolve_artifact_path


def _packet_file(packet, reference):
    path = resolve_artifact_path(reference, packet)
    if reference.get("anchor") != RUN_ANCHOR or not reference.get("sha256") or path is None:
        raise ValueError("A required file differs from its frozen PreMR packet reference.")
    return path


def _whole_model(model, strands):
    """Verify actual residue order, physical ends, sugar hands and within-strand covalent continuity."""
    sites = _read_product(model, strands)
    lengths = []
    for chain, sequence in strands.items():
        for number, base in enumerate(sequence, 1):
            atoms = sites[chain, number]
            _validated_residue("D" + base, atoms, number)
            if number > 1:
                lengths.append(_link(sites[chain, number - 1], atoms, f"{chain}:{number}"))
    return {"strand_lengths": {c: len(seq) for c, seq in strands.items()},
            "five_prime": "hydroxyl", "internal_links": len(lengths),
            "O3_prime_P_range_A": [min(lengths), max(lengths)] if lengths else None}


def _publish_report(path, report):
    pending = path.with_suffix(".premr-pending")
    pending.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    pending.replace(path)


def handoff_placement(packet: Path, number: int, rank: int, dataset: Path, *,
                      original_flags: OriginalFlags | None = None, slice_folder: Path | None = None,
                      parts: Path | None = None, mutation_card: Path | None = None, generator: str | None = None) -> Path:
    """Audit before allocating; copying and publishing never changes the sending run or active checkpoint."""
    dataset, packet = Path(dataset).resolve(strict=True), Path(packet).resolve(strict=True)
    config = dataset / "nasolve.txt"
    resolved = resolve_automr_input(dataset, read_intent(config if config.is_file() else None))
    if resolved.mode != "nonstandard" or resolved.mirror:
        raise ValueError("Use a nonstandard dataset configured with the same unmirrored search model.")
    observations = resolved.dataset.reflections
    if not observations.resolve().is_relative_to(dataset):
        raise ValueError("The authoritative observed MTZ must travel with the receiving dataset.")
    pose = read_pose(packet, number, rank)
    if (slice_folder is None) != (parts is None) or (slice_folder is None and (mutation_card is not None or generator is not None)):
        raise ValueError("A drawing handoff needs both --slice and --parts. A physical card or image belongs to that slice.")
    if ("paired_core" in pose or len(pose["bodies"]) != 1 or pose["unplaced_bodies"] or pose["target_copies"] != 1
            or (slice_folder is None and ("asu_repeat" in pose or pose.get("strand_crossings")))):
        raise ValueError("The ordinary handoff needs original measured flags and one complete physical target model.")
    frame = pose["map_frame"]
    if (not frame["same_input_cell"] or not frame["same_input_setting"]
            or frame["work_observations"]["status"] not in ("EXACT", "SUBSET")):
        raise ValueError("The placement must use the original reflection setting and indexed work amplitudes.")
    body = pose["bodies"][0]
    if file_sha256(resolved.model) != body["model"]["sha256"]:
        raise ValueError("The receiving dataset must name the same complete unplaced search model.")
    if resolved.mutations or resolved.allow_op3_sites or resolved.backbone_sites or resolved.phosphorothioate_recipe:
        raise ValueError("This canonical DNA handoff requires the measured strand chemistry.")
    model = _packet_file(packet, pose["model"])
    maps = _packet_file(packet, pose["map"])
    if slice_folder is None:
        strands = read_sequence_file(_packet_file(packet, pose["target"]))
        if body["nucleotides"] != pose["target_nucleotides"] or resolved.sequences != strands:
            raise ValueError("The receiving strand sequences must match this complete canonical 5′-OH model.")
        chemistry = _whole_model(model, strands)
    else:
        from .pre_mr_junctions import ranked_slice_review
        design, junctions = ranked_slice_review(slice_folder, parts, packet, pose, mutation_card=mutation_card,
                                                generator=generator)
        # Canonical sequences in the receiving card are the written ASU fragments.
        # The design separately supplies the physical strands and their termini.
        intent = read_intent(slice_folder / "nasolve.txt")
        strands = intent.sequences
        if resolved.sequences != strands or resolved.restraint_scope != intent.restraint_scope:
            raise ValueError("The receiving sequences and restraint scope must match the replayed slice card.")
        chemistry = {"kind": "drawing_slice", "design": design, "junctions": junctions}
    proof, proof_origin = handoff_selection(pose, _packet_file(packet, pose["work_mtz"]),
                                           observations, original_flags)
    status = tfz_status(pose["tfz"])
    preflight = prepare_automr(dataset, resolved_input=resolved)
    run = preflight.run_directory
    directory = run / "Phaser"
    directory.mkdir()  # Same exclusive claim as the ordinary Phaser executor.
    report = json.loads(preflight.report_path.read_bytes())
    report["preflight"] = {"status": preflight.status, "message": preflight.message}
    report.update(stage="premr_handoff", status="PREMR_HANDOFF_PENDING",
                  message="A chosen PreMR rank is being copied. If interrupted, repeat the handoff to create a fresh run.")
    report["execution"] = {"phaser_ran": False, "placement_source": "premr",
                           "source_selection": {"run": number, "rank": rank, "result_sha256": pose["result"]["sha256"]}}
    _publish_report(preflight.report_path, report)
    if (report["inputs"]["reflections_sha256"] != proof["source_sha256"]
            or report["inputs"]["model_sha256"] != body["model"]["sha256"]
            or file_sha256(run / "Model" / "input_model.pdb") != body["model"]["sha256"]
            or (resolved.sequence_file and read_sequence_file(resolved.sequence_file) != strands)):
        raise ValueError("The ordinary preflight and chosen PreMR rank no longer have the same inputs.")
    products = {}
    for key, source, original in (("solution_pdb", model, pose["model"]),
                                  ("solution_mtz", maps, pose["map"])):
        path = directory / ("mr_solution" + source.suffix)
        shutil.copyfile(source, path)
        if file_sha256(path) != original["sha256"]:
            raise ValueError("A selected Phaser product changed during the transfer.")
        products[key] = {**artifact_reference(path, run), "sha256": original["sha256"]}
        products[key + "_sha256"] = original["sha256"]
    receipt = directory / "premr-placement.json"
    receipt.write_text(json.dumps({"schema": "nasolve.pre-mr-handoff/1" if slice_folder is None else "nasolve.pre-mr-handoff/2",
                                   "pose": pose, "chemistry": chemistry,
                                   "pose_reference_root": "original_pre_mr_packet",
                                   "work_selection": proof, "work_selection_origin": proof_origin,
                                   "original_observations": {**artifact_reference(observations, run),
                                                             "sha256": proof["source_sha256"]}},
                                  indent=2, allow_nan=False) + "\n", encoding="utf-8")
    receipt_ref = {**artifact_reference(receipt, run), "sha256": file_sha256(receipt)}
    message = f"Received PreMR run {number}, rank {rank}, TFZ {pose['tfz']:.2f}"
    if pose["llg"] is not None:
        message += f", LLG {pose['llg']:.2f}"
    message += "."
    report.update(stage="phaser", status=status, message=message, updated_utc=datetime.now(timezone.utc).isoformat())
    report["execution"]["phaser"] = {
        "selected_rank": rank, "imported_placement": receipt_ref,
        "phenix_version": pose["phenix_version"], "phaser_version": pose["phaser_version"],
        "best_tfz": pose["tfz"], "best_llg": pose["llg"],
        "score_evidence": {"source": "selected_premr_rank", "rank": rank, "tfz": pose["tfz"],
                           "llg": pose["llg"], "score_kind": pose["score_kind"]}, **products,
    }
    complete_phaser_log(run / "automr.log", [message, f"Status: {status}",
                         "Original measured data and Free R assignments retained."], imported=True)
    _publish_report(preflight.report_path, report)
    return run


def _received_record(report, run):
    execution = report.get("execution")
    if not isinstance(execution, dict) or execution.get("placement_source") != "premr":
        raise ValueError("The transfer record lacks its PreMR source declaration.")
    phaser = report["execution"].get("phaser")
    if not isinstance(phaser, dict):
        raise ValueError("The transferred Phaser placement is missing from the receiving run.")
    reference = phaser.get("imported_placement")
    if run is None or not isinstance(reference, dict) or reference.get("anchor") != RUN_ANCHOR or not reference.get("sha256"):
        raise ValueError("The imported placement needs its original run and checked transfer record.")
    path = resolve_artifact_path(reference, run)
    if path is None:
        raise ValueError("The imported placement record is missing or changed.")
    record = json.loads(path.read_bytes())
    pose = record["pose"]
    if record["schema"] == "nasolve.pre-mr-handoff/2":
        from .pre_mr_pose import report_bytes
        chemistry = record["chemistry"]
        design, junctions = chemistry["design"], chemistry["junctions"]
        if (chemistry.get("kind") != "drawing_slice" or junctions.get("schema") != "nasolve.pre-mr-junctions/2"
                or junctions["slice_sha256"] != sha256(report_bytes(design)).hexdigest()
                or junctions["source_sha256"] != pose["bodies"][0]["model"]["sha256"]
                or junctions["measured_model_sha256"] != pose["model"]["sha256"]
                or junctions["map_sha256"] != pose["map"]["sha256"] or junctions["work_sha256"] != pose["work_mtz"]["sha256"]
                or junctions["ranked_search"]["result_sha256"] != pose["result"]["sha256"]
                or junctions["ranked_search"]["rank"] != pose["rank"] or junctions["ranked_search"]["run"] != pose["run"]):
            raise ValueError("The saved drawing, placement and numbered search no longer agree.")
    elif record["schema"] != "nasolve.pre-mr-handoff/1":
        raise ValueError("Unknown ordinary placement handoff format.")
    if (phaser["selected_rank"] != pose["rank"]
            or phaser["best_tfz"] != pose["tfz"] or phaser["best_llg"] != pose["llg"]):
        raise ValueError("The receiving run no longer identifies the recorded native rank.")
    selection = report["execution"].get("source_selection")
    if selection is not None and selection != {"run": pose["run"], "rank": pose["rank"],
                                                "result_sha256": pose["result"]["sha256"]}:
        raise ValueError("The selected search and rank differ from the original request.")
    for field, original in (("solution_pdb", "model"), ("solution_mtz", "map")):
        product = phaser[field]
        if (not isinstance(product, dict) or product.get("anchor") != RUN_ANCHOR
                or product.get("sha256") != phaser[field + "_sha256"]
                or product.get("sha256") != pose[original]["sha256"]):
            raise ValueError("The local model or map reference differs from the native placement.")
    return record


def received_selection(report, run, observations):
    """Replay the original indexed flag assignment from the local, checksum-bound transfer."""
    record = _received_record(report, run)
    measured = record["original_observations"]
    original_proof = record["pose"]["work_selection"]
    proof = record.get("work_selection", original_proof)
    if not isinstance(proof, dict) or (original_proof is not None and original_proof != proof):
        raise ValueError("The observed selection differs from the flags recorded at preparation.")
    if (not isinstance(measured, dict) or measured.get("anchor") != "dataset"
            or measured.get("sha256") != proof["source_sha256"]
            or report["inputs"]["reflections_sha256"] != proof["source_sha256"]
            or resolve_artifact_path(measured, run) != observations.resolve()):
        raise ValueError("Refinement requires the receiving dataset’s original measured observations.")
    selection = OriginalFlags(proof["amplitude"], proof["sigma"], proof["flag_label"], proof["test_value"])
    if select_work(observations, selection) != proof:
        raise ValueError("The measured amplitudes and original Free R assignments differ from the selected search.")
    return selection
