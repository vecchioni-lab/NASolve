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
                                         _start, _starts, add_design_arguments, construct_register)
from .fixed_track_ledger import _assignments, _author_inventory, _write_json
from .model_assessment import file_sha256
from .nick_catcher import _name
from .nick_register import _snapshot, compare_nick_registers
from .phosphate import _MIN_PO, _MAX_PO
from .pre_mr_drawing import parse_starts
from .register_triage import followup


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
            target_starts, accepted, model_number, mtz, amplitude, phase, dataset_id, p_sampling, include_reversed):
    refs = {role: _snapshot(stage, role, source) for role, source in
            (("model", model), ("design", design), ("target", target))}
    drawn, centre, axes, _ = _design_tracks(stage, Path(design), refs, axes, centre, layout_order, accepted, target_starts)
    if len(drawn) != 7 or len(axes) != 3:
        raise ValueError("Expected seven strands and three directed duplex axes")
    observed, ordered = (stage / refs[k]["path"] for k in ("model", "target"))
    target_sequences = read_sequence_file(ordered)
    if target_sequences.keys() != drawn.keys() or any(target_sequences[c] != drawn[c] for c in drawn if c != centre):
        raise ValueError("The ordered outer strands must match the drawing from their 5′ ends")
    starts = _starts(drawn[centre], target_sequences[centre])
    if not starts:
        raise ValueError("The ordered centre must match a rotation of the design")
    inventory = _author_inventory(observed, model_number)
    measured = _backbone(inventory)
    lengths = {chain: len(seq) for chain, seq in drawn.items()}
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
    if (measured["broken_steps"] or
            Counter(p["length"] for p in measured["parts"]) != Counter(lengths.values())):
        return {**report, "action": "REVIEW_BACKBONE_PATHS"}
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
           phase=None, dataset_id=None, p_sampling="grid", include_reversed=False):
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
                         p_sampling=p_sampling, include_reversed=include_reversed)
        _write_json(stage / "doctor.json", report)
        if out.exists() or out.is_symlink():
            raise ValueError(f"Destination appeared during assessment: {out}")
        stage.rename(out)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    get = sub.add_parser("assess", help="Inspect a source model against the drawing and physical order")
    add_design_arguments(get)
    get.add_argument("--model-number", type=int)
    get.add_argument("--map", dest="mtz", type=Path, help="Signed difference coefficients in the source model frame")
    get.add_argument("--amplitude")
    get.add_argument("--phase")
    get.add_argument("--dataset-id", type=int)
    get.add_argument("--p-sampling", choices=("grid", "fourier"), default="grid")
    get.add_argument("--include-reversed", action="store_true")
    get.add_argument("--out", type=Path, required=True)
    ret = sub.add_parser("followup", help="Reassess a completed register packet and any returned geometry trials")
    ret.add_argument("packet", type=Path)
    ret.add_argument("--recovery", type=Path, action="append", default=[])
    ret.add_argument("--out", type=Path, help="New JSON decision file (otherwise stdout)")
    args = parser.parse_args(argv)
    try:
        if args.command == "followup":
            decision = followup(args.packet, args.recovery)
            payload = json.dumps(decision, indent=2, allow_nan=False) + "\n"
            if args.out is None:
                print(payload, end="")
            else:
                with args.out.open("x", encoding="utf-8") as f:
                    f.write(payload)
        else:
            data = vars(args).copy()
            del data["command"]
            data["chain_map"] = _assignments(data.pop("chain"))
            data["source_starts"] = parse_starts(data.pop("source_strand_start"))
            data["target_starts"] = parse_starts(data.pop("strand_start"))
            data["accepted"] = data.pop("accept_issue")
            report = assess(**data)
            print(f"{report['action']} · {args.out / 'doctor.json'}")
    except (ValueError, OSError, RuntimeError, ImportError) as exc:
        print(f"Register assessment failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
