"""Decide which strand-repair experiment a placed DNA model and its drawing can support."""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import nullcontext
import json
import math
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .automr_input import read_sequence_file
from .campaign_process import exclusive_lock
from .drawn_register_constructor import (AmbiguousRegister, UnmatchedSequence, _chain_binding, _design_tracks,
                                         _start, _starts, add_design_arguments, add_register_options,
                                         construct_register)
from .fixed_track_ledger import _assignments, _author_inventory, _write_json
from .model_assessment import file_sha256
from .nick_catcher import _name
from .nick_register import _snapshot, compare_nick_registers
from .phosphate import _MIN_PO, _MAX_PO
from .pre_mr_drawing import parse_starts
from .register_paths import bind_path_chains, ordered_pairs, physical_pairs, propose_paths
from .register_triage import followup
from .topostitch_inspect import _unique_object


def _atom(residue, name):
    atoms = [a for a in residue if a.occ > 0 and _name(a) == name]
    return atoms[0] if len(atoms) == 1 else None


def _backbone(inventory):
    residues, _ = inventory
    parts, broken, noncanonical = [], [], []
    previous = None
    joined = 0
    for key, (residue, ordinal) in residues.items():
        if previous is None or previous[1][:2] != ordinal[:2] or previous[1][2] + 1 != ordinal[2]:
            ends = sorted({_name(a) for a in residue if a.occ > 0 and _name(a) in ("P", "OP1", "OP2", "OP3")})
            parts.append({"chain": key[0], "first": list(key), "length": 0, "sequence": "",
                          "five_prime_atoms": ends, "five_prime_O5_present": _atom(residue, "O5'") is not None})
        else:
            prev, _, prior_site = previous
            oxygen, p = _atom(prev, "O3'"), _atom(residue, "P")
            distance = oxygen.pos.dist(p.pos) if oxygen is not None and p is not None else None
            if distance is not None and math.isfinite(distance) and _MIN_PO <= distance <= _MAX_PO:
                joined += 1
            else:
                broken.append({"sites": [list(prior_site), list(key)],
                               "O3_P_A": distance if distance is not None and math.isfinite(distance) else None})
        part = parts[-1]
        base = residue.name
        if base not in ("DA", "DC", "DG", "DT"):
            noncanonical.append({"site": list(key), "name": base})
        part["sequence"] += base[1] if base in ("DA", "DC", "DG", "DT") else "?"
        part["last"] = list(key)
        part["length"] += 1
        previous = residue, ordinal, key
    return {"site_count": len(residues), "author_chain_count": len({p["chain"] for p in parts}),
            "physical_segment_count": len(parts), "parts": parts, "joined_steps": joined, "broken_steps": broken,
            "O3_P_range_A": [_MIN_PO, _MAX_PO], "noncanonical": noncanonical}


def _assess(stage, model, design, target, *, axes, centre, layout_order, pins, source_starts,
            target_starts, accepted, model_number, mtz, amplitude, phase, dataset_id, p_sampling, include_reversed, max_path_comparisons):
    refs = {role: _snapshot(stage, role, source) for role, source in
            (("model", model), ("design", design), ("target", target))}
    observed, ordered = (stage / refs[k]["path"] for k in ("model", "target"))
    target_sequences = read_sequence_file(ordered)
    inventory = _author_inventory(observed, model_number)
    measured = _backbone(inventory)
    lengths = {s: len(seq) for s, seq in target_sequences.items()}
    binding = bind_path_chains(target_sequences, inventory[1], pins)
    unequal_lengths = Counter(p["length"] for p in measured["parts"]) != Counter(lengths.values())
    if binding and pins:
        unequal_lengths |= any(len(inventory[1][binding[s]]) != lengths[s] for s in pins)
    card = json.loads((stage / refs["design"]["path"]).read_bytes(), object_pairs_hook=_unique_object)
    literal = (isinstance(card, dict) and card.get("schema") == "nasolve.duplex-layout/1"
               and unequal_lengths and measured["site_count"] == sum(lengths.values())
               and layout_order is None and not accepted and not target_starts and not source_starts)
    if literal:
        # Literal physical pair ordinals remain investigable when an order and
        # drawing disagree on a letter. This path cannot emit a chemical seed.
        if not centre or centre not in lengths or centre in card.get("axes", []):
            raise ValueError("Give the non-axis centre strand of the physical layout")
        if axes and list(axes) != card.get("axes"):
            raise ValueError("The given duplex axes disagree with the supplied layout")
        axes = card.get("axes")
        physical = physical_pairs(card, target_sequences, refs["target"]["sha256"])
        drawn, tracks = target_sequences, {}
    else:
        drawn, centre, axes, tracks = _design_tracks(stage, Path(design), refs, axes, centre, layout_order,
                                                    accepted, target_starts)
        physical = None
    if len(drawn) != 7 or len(axes) != 3:
        raise ValueError("Expected seven strands and three directed duplex axes")
    if target_sequences.keys() != drawn.keys() or any(target_sequences[c] != drawn[c] for c in drawn if c != centre):
        raise ValueError("The ordered outer strands must match the drawing from their 5′ ends")
    starts = _starts(drawn[centre], target_sequences[centre])
    if not starts:
        raise ValueError("The ordered centre must match a rotation of the design")
    expected = sum(lengths.values())
    report = {"schema": "nasolve.register-doctor/1", "parent": refs["model"], "inputs": refs,
              "design": {"target_site_count": expected, "target_join_count": expected-len(drawn),
                         "target_lengths": lengths, "axes": axes, "centre": centre,
                         "expected_five_prime_group": "OH"},
              "model": measured, "source_centre_start": None, "target_centre_start": None,
              "construction": None, "map_review": None, "adopted": False}
    if mtz is not None:
        refs["map"] = _snapshot(stage, "map", mtz)
        report["map_provenance"] = {"amplitude": amplitude, "phase": phase, "dataset_id": dataset_id,
                                    "reflection_membership": "not established from map coefficients"}
    if measured["site_count"] != expected:
        return {**report, "action": "CHECK_ASU_COVERAGE"}
    if measured["noncanonical"]:
        return {**report, "action": "REVIEW_COMPONENT_CHEMISTRY"}
    if measured["broken_steps"] or unequal_lengths:
        if measured["broken_steps"] or len(measured["parts"]) != len(drawn):
            return {**report, "action": "REVIEW_BACKBONE_PATHS",
                    "path_review": {"status": "REVIEW_INTERRUPTED_PATHS"}}
        if physical is None:
            try:
                start = _start(centre, starts, target_starts, "--strand-start")
            except AmbiguousRegister as exc:
                return {**report, "action": "REVIEW_BACKBONE_PATHS",
                        "path_review": {"status": "NEED_CENTRE_START", "reason": str(exc)}}
            physical = ordered_pairs(tracks, centre, start, len(drawn[centre]))
        try:
            path_report = propose_paths(observed, model_number, inventory, measured, target_sequences,
                                        physical, binding, pins, refs["model"]["sha256"], max_path_comparisons)
        except ValueError as exc:
            return {**report, "action": "REVIEW_BACKBONE_PATHS",
                    "path_review": {"status": "REVIEW_SOURCE_GEOMETRY", "reason": str(exc)}}
        if path_report["status"] != "PROPOSED_PATHS":
            return {**report, "action": "REVIEW_BACKBONE_PATHS", "path_review": path_report}
        member = stage / "terminal-paths.json"
        _write_json(member, path_report)
        return {**report, "action": "REVIEW_TERMINAL_TRANSFERS",
                "path_review": {"path": member.name, "sha256": file_sha256(member),
                                "status": path_report["status"], "candidate_count": len(path_report["candidates"]),
                                "assessment_options": {"axes": axes, "centre": centre, "chain_map": pins,
                                    "source_starts": source_starts, "target_starts": target_starts,
                                    "accepted": list(accepted), "model_number": model_number,
                                    "max_path_comparisons": max_path_comparisons}}}

    if any(p["five_prime_atoms"] or not p["five_prime_O5_present"] for p in measured["parts"]):
        return {**report, "action": "REVIEW_TERMINAL_CHEMISTRY"}
    try:
        _, _, src_options = _chain_binding(drawn, centre, inventory, pins, source_starts)
        src = _start(centre, src_options, source_starts, "--source-strand-start")
        target_start = _start(centre, starts, target_starts, "--strand-start")
    except AmbiguousRegister as exc:
        return {**report, "action": "RESOLVE_CHAIN_REGISTER", "reason": str(exc)}
    except UnmatchedSequence as exc:
        return {**report, "action": "CHECK_CHAIN_BINDING" if pins or source_starts else "RETHREAD_SEQUENCE",
                "reason": str(exc)}
    report.update(source_centre_start=src, target_centre_start=target_start)
    directory = stage / "construction"
    # Keep the constructor packet independently usable by the local geometry receiver.
    design_copy = stage / refs["design"]["path"]
    bound_layout_order = stage / refs["layout_order"]["path"] if "layout_order" in refs else None
    try:
        build = construct_register(observed, design_copy, ordered, rod_shift=0, out=directory,
                                   axes=axes, centre=centre, layout_order=bound_layout_order,
                                   chain_map=pins, source_starts=source_starts, target_starts=target_starts,
                                   accepted=accepted, model_number=model_number)
    except ValueError as exc:
        return {**report, "action": "INSPECT_SOURCE_OR_SEED_GEOMETRY", "reason": str(exc)}
    report["construction"] = "construction/construction.json"
    report["construction_sha256"] = file_sha256(directory / "construction.json")
    action = "COMPARE_ORDERED_CENTRE_CUT" if src != target_start else "MEASURE_DIFFERENCE_MAP"
    if mtz is not None:
        artifacts = build["artifacts"]
        alternatives = [(src, directory / artifacts["model_order"]["path"])]
        if target_start != src:
            alternatives.append((target_start, ordered))
        packet_dir = stage / "register-review"
        packet = compare_nick_registers(observed, stage / refs["map"]["path"],
                                        directory / artifacts["ledger"]["path"], alternatives,
                                        amplitude=amplitude, phase=phase, out=packet_dir, model_number=model_number,
                                        dataset_id=dataset_id, p_sampling=p_sampling, include_reversed=include_reversed)
        decision = json.loads((packet_dir / packet["repair_decision"]).read_bytes())
        report["map_review"] = {"packet": "register-review/packet.json", "viewer": "register-review/index.html",
                                "decision": "register-review/" + packet["repair_decision"]}
        action = decision["next"]["action"]
    return {**report, "action": action}


def assess(model, design, target, *, axes=None, centre=None, out, layout_order=None, chain_map=None,
           source_starts=None, target_starts=None, accepted=(), model_number=None, mtz=None, amplitude=None,
           phase=None, dataset_id=None, p_sampling="grid", include_reversed=False, max_path_comparisons=5_000_000,
           campaign_case=None):
    if campaign_case is not None:
        from .register_campaign import campaign_inputs
        if any(v is not None for v in (mtz, amplitude, phase, dataset_id, model_number)):
            raise ValueError("Campaign review uses only the recorded Phaser model and map")
        pair, order, sequences, origin = campaign_inputs(model, campaign_case, out)
        model, mtz, amplitude, phase = pair["pdb"], pair["mtz"], "DELFWT", "PHDELWT"
        if target is None:
            target = order
            origin["writers"]["target"] = origin["order_sha256"]
    if type(max_path_comparisons) is not int or max_path_comparisons < 1:
        raise ValueError("The path comparison budget must be a positive integer")
    if bool(mtz) != bool(amplitude and phase) or (mtz is None and (amplitude or phase or dataset_id is not None)):
        raise ValueError("Supply a signed map and both its amplitude and phase labels together")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    lock = exclusive_lock(out.parent / ("." + out.name + ".register-doctor.lock")) if os.name == "posix" else nullcontext()
    with lock, TemporaryDirectory(dir=out.parent, prefix=".register-doctor-") as temp:
        if out.exists() or out.is_symlink():
            raise ValueError(f"Choose a new output directory: {out}")
        stage = Path(temp) / "packet"
        report = _assess(stage, model, design, target, axes=axes, centre=centre, layout_order=layout_order,
                         pins=dict(chain_map or {}), source_starts=dict(source_starts or {}),
                         target_starts=dict(target_starts or {}), accepted=accepted, model_number=model_number,
                         mtz=mtz, amplitude=amplitude, phase=phase, dataset_id=dataset_id,
                         p_sampling=p_sampling, include_reversed=include_reversed, max_path_comparisons=max_path_comparisons)
        if campaign_case is not None:
            if any(report["inputs"][k]["sha256"] != v for k, v in origin["writers"].items()):
                raise ValueError("A campaign writer changed during register review")
            parts = report["model"]["parts"]
            if len(parts) != len(sequences) or {p["chain"]: p["sequence"] for p in parts} != sequences:
                raise ValueError("Phaser chains do not preserve the exact frozen campaign sequences")
            report["campaign_source"] = origin
        _write_json(stage / "doctor.json", report)
        if out.exists() or out.is_symlink():
            raise ValueError(f"Destination appeared during assessment: {out}")
        stage.rename(out)
    return report


def _show_bond_review(report, path):
    status = report["status"]
    totals = f"{report['matched_count']}/{report['expected_count']}"
    basis = "ordered joins" if report["strand_to_author"] is not None else "author-path joins"
    print(f"{status} · {totals} {basis} in the native table · {path}")
    if status == "CONFIRMED_WRITTEN_BACKBONE":
        print("Directed backbone verified. Check local chemistry, crystal contacts and density separately.")
        return
    actions = {
        "REVIEW_NATIVE_GRAPH": "Inspect missing, unexpected and out-of-range links and the strand sequences.",
        "REVIEW_UNREGISTERED_GRAPH": "Resolve the physical order and author chain assignments first.",
        "REVIEW_NATIVE_PROVENANCE": "Check that the model and main covalent table came from the same final writer.",
    }
    print("HOLD · " + actions[status])
    if report["missing"]:
        row = report["missing"][0]
        sites = " → ".join(f"{chain}{number}{code}" for chain, number, code in row["author"])
        length = row["written_O3_P_A"]
        distance = "unmeasured" if length is None else f"{length:.3f} Å"
        print(f"First missing link · {sites} · written O3′–P {distance}")
    print("Use nasolve guide --route bonds to distinguish the standalone and registered checks.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    get = sub.add_parser("assess", help="Inspect a source model against the drawing and physical order")
    add_design_arguments(get)
    campaign = sub.add_parser("campaign", help="Review a verified nonstandard campaign stopped after Phaser")
    campaign.add_argument("model", metavar="ROOT", type=Path, help="Campaign root")
    campaign.add_argument("campaign_case", metavar="CASE", help="One paused dataset ID")
    campaign.add_argument("design", type=Path, help="Matching NAPrep drawing or NASolve duplex layout")
    campaign.add_argument("--compare-order", dest="target", type=Path, help="Also test a rotated centre order")
    add_register_options(campaign)
    campaign.add_argument("--out", required=True, type=Path, help="New folder outside the campaign")
    campaign.add_argument("--try-join", type=Path, metavar="PHENIX",
                          help="With --compare-order, test one proposed local centre join using this Phenix installation")
    campaign.set_defaults(p_sampling="fourier")
    get.add_argument("--model-number", type=int)
    get.add_argument("--map", dest="mtz", type=Path, help="Signed difference coefficients in the source model frame")
    get.add_argument("--amplitude")
    get.add_argument("--phase")
    get.add_argument("--dataset-id", type=int)
    get.add_argument("--p-sampling", choices=("grid", "fourier"), default="grid")
    get.add_argument("--include-reversed", action="store_true")
    get.add_argument("--max-path-comparisons", type=int, default=5_000_000,
                     help="Maximum site and drawn-pair comparisons across terminal block proposals")
    get.add_argument("--out", type=Path, required=True)
    seed = sub.add_parser("path-seed", help="Rethread one measured terminal-transfer proposal for local rebuilding")
    seed.add_argument("doctor", type=Path)
    seed.add_argument("--candidate", type=int, help="Candidate ID from terminal-paths.json (default: unique leading route)")
    seed.add_argument("--out", type=Path, required=True)
    bonds = sub.add_parser("verify-bonds", help="Compare ordered strands with the written native backbone table")
    bonds.add_argument("model", type=Path)
    bonds.add_argument("order", type=Path)
    bonds.add_argument("geometry", type=Path)
    bonds.add_argument("--chain", action="append", default=[], metavar="DRAWING=AUTHOR")
    bonds.add_argument("--model-number", type=int)
    bonds.add_argument("--out", type=Path, help="New JSON evidence file (otherwise stdout)")

    rec = sub.add_parser("path-recover", help="Test the chemistry of the new joins in a terminal-path seed")
    rec.add_argument("seed", type=Path, metavar="PATH-SEED", help="path-seed.json or its directory")
    rec.add_argument("--phenix-python", required=True, help="Path to the installed phenix.python")
    rec.add_argument("--release-local-sugars", action="store_true",
                     help="If new attachment bonds exceed 4 sigma, retry from the seed with adjacent sugars mobile")
    rec.add_argument("--timeout", type=float, default=360, help="Total native wall-clock limit in seconds")
    rec.add_argument("--out", type=Path, required=True, help="New output directory")
    ret = sub.add_parser("followup", help="Reassess a completed register packet and any returned geometry trials")
    ret.add_argument("packet", type=Path)
    ret.add_argument("--recovery", type=Path, action="append", default=[])
    ret.add_argument("--out", type=Path, help="New JSON decision file (otherwise stdout)")
    args = parser.parse_args(argv)
    try:
        if args.command == "path-recover":
            from .register_path_recovery import recover_path
            from .register_recovery import PASS
            result = recover_path(args.seed, phenix_python=args.phenix_python, out=args.out,
                                  release_local_sugars=args.release_local_sugars, timeout=args.timeout)
            print(f"{result['status']} · {result['reason']} · {args.out / 'recovery.json'}")
            return 0 if result["status"] == PASS else 2
        if args.command == "path-seed":
            from .register_path_seed import build_path_seed
            report = build_path_seed(args.doctor, args.candidate, args.out)
            print(f"{report['status']} · {args.out / 'path-seed.json'}")
        elif args.command in ("verify-bonds", "followup"):
            if args.command == "verify-bonds":
                from .register_written_bonds import verify_bonds
                decision = verify_bonds(args.model, args.order, args.geometry, _assignments(args.chain), args.model_number)
            else:
                decision = followup(args.packet, args.recovery)
            payload = json.dumps(decision, indent=2, allow_nan=False) + "\n"
            if args.out is None:
                print(payload, end="")
            else:
                with args.out.open("x", encoding="utf-8") as f:
                    f.write(payload)
                if args.command == "verify-bonds":
                    _show_bond_review(decision, args.out)
        else:
            data = vars(args).copy()
            del data["command"]
            phenix = data.pop("try_join", None)
            if phenix and data["target"] is None:
                raise ValueError("--try-join requires a separately reviewed --compare-order")
            data["chain_map"] = _assignments(data.pop("chain"))
            data["source_starts"] = parse_starts(data.pop("source_strand_start"))
            data["target_starts"] = parse_starts(data.pop("strand_start"))
            data["accepted"] = data.pop("accept_issue")
            report = assess(**data)
            print(f"{report['action']} · {args.out / 'doctor.json'}")
            if report.get("campaign_source"):
                print("Selected Phaser model and difference map · test reflections may be present. "
                      "Campaign unchanged.")
            if report.get("map_review"):
                from .register_triage import show_sticky
                packet = args.out / report["map_review"]["packet"]
                show_sticky(packet.parent, json.loads(packet.read_bytes()))
            if phenix:
                from .register_campaign import try_join
                from .register_recovery import PASS
                result = try_join(args.out, report, phenix)
                print(f"{result['status']} · {result['reason']} · {args.out / 'recovered/recovery.json'}")
                print("Local geometry only. Review sticky contacts separately. No refinement or adoption.")
                return 0 if result["status"] == PASS else 2
            if report["action"] == "CHECK_ASU_COVERAGE":
                print("Check how much of the physical molecule this ASU represents. For a verified "
                      "one-arm search, use nasolve guide --route repeat.")
            elif report.get("path_review", {}).get("status") == "REVIEW_INTERRUPTED_PATHS":
                print("HOLD · Trace the interrupted strands before any register edit. For a verified "
                      "repeat expansion, use nasolve guide --route repeat to inspect the physical joins.")
    except (ValueError, OSError, RuntimeError, ImportError) as exc:
        print(f"Register assessment failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
