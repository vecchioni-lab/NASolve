"""Trace a reviewed threefold drawing through a written Phaser placement."""
from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .automr_input import read_intent, read_sequence_file
from .construct_registration import build_identity_registration
from .model_assessment import file_sha256, inspect_pdb
from .pre_mr import _work_observations
from .pre_mr_assembly import _selected_images
from .pre_mr_handoff import _packet_file
from .pre_mr_placements import _map_frame, _pose
from .pre_mr_pose import _rigid_placement, heavy_atoms_from_pdb, read_pose, read_written_poses, report_bytes, write_new_outputs
from .pre_mr_reflections import indexed_amplitudes
from .pre_mr_repeat_images import closest_closed_images
from .pre_mr_slice import plan_slice
from .topostitch_graph import build_registered_periodic_graph
from .topostitch_periodic import crystal_from_pdb_bytes
from .topostitch_transport import crystallographic_image


def _replay_slice(folder, parts, mutation_card):
    raw = (folder / "slice.json").read_bytes()
    saved = json.loads(raw)
    request = saved.get("request") if isinstance(saved, dict) else None
    fields = {"body", "junction", "after_slot", "protect_sites", "keep_duplexes"}
    if (not isinstance(request, dict) or set(request) != fields or not isinstance(saved.get("centre"), str)
            or any(not isinstance(request[k], list) or not all(isinstance(v, str) for v in request[k])
                   for k in ("protect_sites", "keep_duplexes"))
            or any(request[k] is not None and not isinstance(request[k], str) for k in ("body", "junction"))):
        raise ValueError("Supply the complete original PreMR slice and its declared inputs.")
    if (mutation_card is None) != (saved.get("mutation_card_sha256") is None):
        raise ValueError("Use the same physical mutation card that qualified the cut.")
    report, model, card = plan_slice(parts, saved["centre"], mutation_card=mutation_card, **request)
    if saved.get("schema") == "nasolve.pre-mr-slice/2":
        from .pre_mr_bend import apply_bend

        motion = saved.get("bend")
        fields = ("turn_degrees", "azimuth_degrees", "max_shift_A", "anchor_slot", "windows")
        if not isinstance(motion, dict) or not all(k in motion for k in fields):
            raise ValueError("The bent slice is missing its original paired-slot motion.")
        report, model = apply_bend(report, model, **{k: motion[k] for k in fields})
    if (raw != report_bytes(report) or (folder / "model.pdb").read_bytes() != model
            or (folder / "nasolve.txt").read_bytes() != card):
        raise ValueError("The search body, its physical intent or its drawing register changed after preparation.")
    return report, model


def _placed_model(run, work, slice_folder, search):
    import gemmi
    import numpy as np

    run_record = json.loads((run / "report.json").read_bytes())
    if not isinstance(run_record, dict) or not isinstance(run_record.get("execution"), dict):
        raise ValueError("Supply the original ordinary AutoMR report with a completed Phaser execution.")
    inputs = run_record.get("inputs")
    native = run_record["execution"].get("phaser")
    if not isinstance(inputs, dict) or not isinstance(native, dict):
        raise ValueError("The AutoMR report lacks the search inputs or the Phaser return.")
    pdb = run / "Phaser/mr_solution.pdb"
    mtz = run / "Phaser/mr_solution.mtz"
    source_hash = sha256(search).hexdigest()
    if (run_record.get("mode") != "nonstandard" or native.get("return_code") != 0
            or native.get("ensemble_count") != 1 or native.get("search_copies") != 1
            or inputs.get("model_sha256") != source_hash or (run / "Model/input_model.pdb").read_bytes() != search
            or inputs.get("reflections_sha256") != file_sha256(work)):
        raise ValueError("This ordinary run did not search the same single slice and working observations.")
    effective = read_intent(run / "nasolve.input.txt")
    intended = read_intent(slice_folder / "nasolve.txt")
    if effective.mode != intended.mode or effective.sequences != intended.sequences or effective.mirror:
        raise ValueError("The ordinary run has different strand sequences or a different search mode.")
    raw = pdb.read_bytes()
    pins = {"model": sha256(raw).hexdigest(), "map": file_sha256(mtz), "work": inputs["reflections_sha256"]}
    if pins["model"] != native.get("solution_pdb_sha256") or pins["map"] != native.get("solution_mtz_sha256"):
        raise ValueError("The written Phaser model or map differs from the numbered run.")
    _, cell, _ = crystal_from_pdb_bytes(raw)
    observations = _work_observations(work)
    indexed = indexed_amplitudes(gemmi.read_mtz_file(str(work)), *observations["labels"][3:5])
    frame = _map_frame(mtz, pdb, {"observations": observations}, indexed)
    if frame["work_observations"]["status"] != "EXACT":
        raise ValueError("The Phaser map must reproduce all submitted work amplitudes in their original setting.")
    poses = [_pose(line.removeprefix("REMARK ENSEMBLE ")) for line in raw.decode("ascii").splitlines()
             if line.startswith("REMARK ENSEMBLE ")]
    if len(poses) != 1 or poses[0]["ensemble"] != native.get("ensemble_id"):
        raise ValueError("Require the single complete native ensemble transform for this slice.")
    before, after = heavy_atoms_from_pdb(search), heavy_atoms_from_pdb(raw)
    if before.keys() != after.keys():
        raise ValueError("The placed model must contain the same complete heavy-atom inventory.")
    transform = _rigid_placement(np.asarray(list(before.values())), np.asarray([after[k] for k in before]),
                                 poses[0], cell)
    points = {(f"{chain}:{n}", atom): xyz for (chain, n, insertion, residue, atom, element), xyz in after.items()}
    return pdb, points, frame, pins, transform


def _end_kind(sites, physical_ends):
    ends = sum(s in physical_ends for s in sites)
    if ends == len(sites):
        return "chemical"
    return "unknown" if ends else "representation"


def _ordered_chains(representatives):
    chains = defaultdict(list)
    for row in representatives:
        chain, number = row["model_site"].split(":")
        chains[chain].append((int(number), row))
    return {chain: [row for _, row in sorted(positions)] for chain, positions in sorted(chains.items())}


def _mixed_template_adjacencies(slice_record, points):
    """Report local model steps whose physical-strand interpretation depends on the copy."""
    ends = slice_record["ends"]
    mixed = []
    for chain in _ordered_chains(slice_record["representatives"]).values():
        for left, right in zip(chain, chain[1:]):
            copies = []
            pairs = zip(left["physical_sites_by_image"], right["physical_sites_by_image"], strict=True)
            for image, (donor, acceptor) in enumerate(pairs):
                strand, number = donor.split(":")
                other, next_number = acceptor.split(":")
                if strand != other:
                    relation = "different_strands"
                elif [acceptor, donor] == ends[strand]:
                    relation = "across_declared_ends"
                elif int(next_number) == int(number) + 1:
                    relation = "consecutive"
                else:
                    relation = "nonconsecutive"
                copies.append({"image": image, "from": donor, "to": acceptor, "relation": relation})
            if all(edge["relation"] == "consecutive" for edge in copies):
                continue
            source, target = left["model_site"], right["model_site"]
            oxygen, phosphorus = points.get((source, "O3'")), points.get((target, "P"))
            distance = None if oxygen is None or phosphorus is None else math.dist(oxygen, phosphorus)
            mixed.append({"model_from": source, "model_to": target, "physical_copies": copies, "distance_A": distance})
    return mixed


def _discovery(slice_record, registration, model_hash):
    reps = slice_record["representatives"]
    starts, ends = map(set, zip(*slice_record["ends"].values()))
    routes, free = [], []
    for chain, ordered in _ordered_chains(reps).items():
        sites = [row["model_site"] for row in ordered]
        first = _end_kind(ordered[0]["physical_sites_by_image"], starts)
        last = _end_kind(ordered[-1]["physical_sites_by_image"], ends)
        routes.append({"strand_id": chain, "sites": sites, "five_prime_boundary": first, "three_prime_boundary": last})
        free.extend(s for s, kind in [(sites[0], first), (sites[-1], last)] if kind == "chemical")
    protected = set(slice_record["protected_sites"])
    axes = set(slice_record["protected_duplexes"])
    protected_sites = [row["model_site"] for row in reps
                       if protected.intersection(row["physical_sites_by_image"])
                       or axes.intersection(row["physical_axes_by_image"])]
    return {"schema_version": 1, "kind": "topostitch-end-discovery-input", "copy_id": "threefold_asu",
            "model_sha256": model_hash, "registration_sha256": sha256(registration).hexdigest(),
            "strands": routes, "duplex_pairs": slice_record["model_pairs"], "pairing_inventory_complete": True,
            "protected_sites": sorted(protected_sites), "do_not_connect_sites": sorted(set(free))}


def _measure(edges, points, operators, images):
    rows = []
    for edge in edges:
        step = edge["image_step"]
        donor = points.get((edge["source_site"], "O3'"))
        acceptor = points.get((edge["target_site"], "P"))
        distance = None if donor is None or acceptor is None else math.dist(donor, images[step].apply(acceptor))
        rows.append({**edge, "operator": operators[step], "distance_A": distance,
                     "status": "measured" if distance is not None else "endpoint_atom_absent"})
    return rows


def _continuation_groups(seams):
    grouped = defaultdict(list)
    for edge in seams:
        grouped[edge["source_site"], edge["target_site"], edge["operator"]].append(edge)
    complete, incomplete = [], []
    for (source, target, operator), edges in sorted(grouped.items()):
        row = {"source_site": source, "target_site": target, "target_operator_xyz": operator}
        physical = [[e["from"], e["to"]] for e in edges]
        evidence = {**row, "represented_edges": physical}
        if (len(physical) == 3 and {e["source_image"] for e in edges} == {0, 1, 2}
                and all(e["distance_A"] is not None for e in edges)):
            complete.append(evidence)
        else:
            incomplete.append({**evidence, "missing_model_endpoint": any(e["distance_A"] is None for e in edges)})
    definitions = [{"continuation_id": i, "source_site": r["source_site"], "target_site": r["target_site"],
                    "target_operator_xyz": r["target_operator_xyz"]} for i, r in enumerate(complete, 1)]
    return complete, incomplete, definitions


def _registered_inputs(pdb, model_hash, slice_record, seams, stage):
    target = {"kind": "sequence-family-target", "schema_version": 1,
              "sites": [{"site": r["model_site"], "residue_code": "D"+r["base"]}
                        for r in slice_record["representatives"]]}
    registration = report_bytes(build_identity_registration(inspect_pdb(pdb), target, copy_id="threefold_asu"))
    discovery = _discovery(slice_record, registration, model_hash)
    complete, incomplete, definitions = _continuation_groups(seams)
    data = {"registration.json": registration, "discovery.json": report_bytes(discovery),
            "continuations.json": report_bytes(definitions)}
    for name, content in data.items():
        (stage / name).write_bytes(content)
    graph = build_registered_periodic_graph(pdb, stage/"discovery.json", stage/"registration.json",
                                            backbone_continuations=definitions)
    return data, complete, incomplete, graph["report_sha256"]


def _fresh_output(out, *inputs):
    if out.exists() or out.is_symlink() or any(out.resolve().is_relative_to(p.resolve(strict=True)) for p in inputs):
        raise ValueError("Choose a fresh output directory outside the frozen inputs.")


def inspect_junctions(folder: Path, parts: Path, run: Path, work: Path, out: Path, *, mutation_card=None, generator=None):
    """Measure the model returned by ordinary AutoMR against the drawing."""
    _fresh_output(out, folder, parts, run)
    slice_record, model = _replay_slice(folder, parts, mutation_card)
    placed = _placed_model(run, work, folder, model)
    return _inspect_placement(slice_record, placed, out, generator)


def inspect_ranked_junctions(folder: Path, parts: Path, packet: Path, number: int, rank: int, out: Path,
                             *, work=None, observed_mtz=None, mutation_card=None, generator=None):
    """Measure one complete, unselected PreMR slice at its actual written rank."""
    _fresh_output(out, folder, parts, packet)
    pose = read_pose(packet, number, rank, observed_mtz=observed_mtz)
    _, result = ranked_slice_review(folder, parts, packet, pose, out=out, work=work,
                                    mutation_card=mutation_card, generator=generator)
    return result


def ranked_slice_review(folder, parts, packet, pose, *, out=None, work=None, mutation_card=None, generator=None):
    """Bind an authenticated numbered pose to its complete source slice and physical strand register."""
    slice_record, model = _replay_slice(folder, parts, mutation_card)
    return slice_record, _review_slice_pose(slice_record, model, packet, pose, out, work, generator)


def inspect_all_ranks(folder, parts, packet, number, out, *, work=None, observed_mtz=None, mutation_card=None):
    """Keep every written rank and closed image alternative together for comparison."""
    _fresh_output(out, folder, parts, packet)
    drawing, model = _replay_slice(folder, parts, mutation_card)
    run, poses = read_written_poses(packet, number, observed_mtz=observed_mtz)
    placements = [_review_slice_pose(drawing, model, packet, pose, None, work, None) for pose in poses]
    result = {"schema": "nasolve.pre-mr-junction-ranks/1", "run": number,
              "slice_sha256": placements[0]["slice_sha256"], "result_sha256": poses[0]["result"]["sha256"],
              "setup_sha256": poses[0]["setup"]["sha256"], "work_sha256": poses[0]["work_mtz"]["sha256"],
              "placements": placements, "summary_only": run["summary_only"],
              "unprinted_ranks": run.get("unprinted_ranks"), "selected_rank": None}
    out.mkdir()
    try:
        write_new_outputs([(out / "all-ranks.json", report_bytes(result))])
    except BaseException:
        if not any(out.iterdir()):
            out.rmdir()
        raise
    return result


def _review_slice_pose(slice_record, model, packet, pose, out, work, generator):
    if len(pose["bodies"]) != 1 or pose["unplaced_bodies"] or pose["target_copies"] != 1:
        raise ValueError("The ranked placement must search a single slice as one ASU copy.")
    body = pose["bodies"][0]
    reps = slice_record["representatives"]
    if body["nucleotides"] != len(reps) or _packet_file(packet, body["model"]).read_bytes() != model:
        raise ValueError("The ranked search body differs from the complete drawing-derived slice.")
    if "asu_repeat" in pose:
        if (pose["target"]["sha256"] != slice_record["target_sha256"]
                or pose["sources"]["layout.json"]["sha256"] != slice_record["layout_sha256"]
                or pose["asu_repeat"]["nucleotides"] != len(reps)):
            raise ValueError("The packet and slice refer to different physical repeat designs.")
    else:
        strands = read_sequence_file(_packet_file(packet, pose["target"]))
        if Counter("".join(strands.values())) != Counter(row["base"] for row in reps):
            raise ValueError("The packet's ASU composition differs from the bases in the complete slice.")
    frame = pose["map_frame"]
    if not frame["same_input_setting"] or not frame["same_input_cell"] or frame["work_observations"]["status"] != "EXACT":
        raise ValueError("The ranked map must reproduce all submitted work amplitudes in their original setting.")
    if work is not None and file_sha256(work) != pose["work_mtz"]["sha256"]:
        raise ValueError("The supplied work MTZ differs from the packet that produced this rank.")
    pdb = _packet_file(packet, pose["model"])
    after = heavy_atoms_from_pdb(pdb.read_bytes())
    points = {(f"{chain}:{number}", atom): xyz for (chain, number, _, _, atom, _), xyz in after.items()}
    pins = {"model": pose["model"]["sha256"], "map": pose["map"]["sha256"], "work": pose["work_mtz"]["sha256"]}
    ranked = {"run": pose["run"], "rank": pose["rank"], "setup_sha256": pose["setup"]["sha256"],
              "result_sha256": pose["result"]["sha256"], "target_sha256": pose["target"]["sha256"],
              "tfz": pose["tfz"], "llg": pose["llg"], "score_kind": pose["score_kind"]}
    return _inspect_placement(slice_record, (pdb, points, frame, pins, body), out, generator, ranked=ranked)


def _inspect_placement(slice_record, placed, out, generator, *, ranked=None):
    """Only complete physical edge orbits can enter Pine's registered graph."""
    pdb, points, frame, pins, transform = placed
    pairs, unmeasurable = [], []
    for edge in slice_record["seams"]:
        ends = (points.get((edge["source_site"], "O3'")), points.get((edge["target_site"], "P")))
        if any(x is None for x in ends):
            unmeasurable.append({"from": edge["from"], "to": edge["to"], "source_site": edge["source_site"],
                                 "target_site": edge["target_site"]})
            continue
        pairs.append(ends if edge["image_step"] == 1 else ends[::-1])
    if not pairs:
        raise ValueError("No representation seam has both O3′ and P present for measuring crystal images.")
    orbits = closest_closed_images(frame["cell"], frame["space_group"], pairs)
    orbits["criterion"] = "smallest maximum physical seam distance per threefold operation"
    result = {"schema": "nasolve.pre-mr-junctions/1", "role": "placement_review",
              "slice_sha256": sha256(report_bytes(slice_record)).hexdigest(), "source_sha256": slice_record["model_sha256"],
              "measured_model_sha256": pins["model"], "map_sha256": pins["map"], "work_sha256": pins["work"],
              "observations": frame["work_observations"], "frame": frame, "rigid_placement": transform,
              "cut_protection": {"mode": slice_record["mode"], "declared_sites": slice_record["protected_sites"],
                                 "held_duplexes": slice_record["protected_duplexes"],
                                 "boundary_conflicts": slice_record["cut_conflicts"]},
              "mixed_template_adjacencies": _mixed_template_adjacencies(slice_record, points),
              "physical_ends": slice_record["ends"], "unmeasurable_seams": unmeasurable, "images": orbits}
    if ranked is not None:
        result.update(schema="nasolve.pre-mr-junctions/2", ranked_search=ranked)
    data = {}
    if generator is not None:
        operators, _ = _selected_images(orbits, generator)
        images = [crystallographic_image(frame["cell"], frame["space_group"], op) for op in operators]
        seams = _measure(slice_record["seams"], points, operators, images)
        with TemporaryDirectory() as tmp:
            data, complete, incomplete, graph_hash = _registered_inputs(pdb, pins["model"], slice_record, seams, Path(tmp))
        result.update(operators=operators, physical_seams=seams,
                      design_crossovers=_measure(slice_record["design_crossovers"], points, operators, images),
                      complete_continuations=complete, incomplete_continuations=incomplete,
                      registered_graph_sha256=graph_hash, native_refinement_run=False)
    if file_sha256(pdb) != pins["model"]:
        raise ValueError("The measured model changed while its junctions were being bound.")
    if out is None:
        return result
    out.mkdir()
    try:
        data["junctions.json"] = report_bytes(result)
        write_new_outputs([(out/name, raw) for name, raw in data.items()])
    except BaseException:
        if not any(out.iterdir()):
            out.rmdir()
        raise
    return result
