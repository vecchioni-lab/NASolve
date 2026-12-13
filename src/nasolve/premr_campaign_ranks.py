"""Interpret written ranks against their drawn physical strands without selecting a solution."""
from __future__ import annotations

import re

from .automr_input import read_sequence_file
from .campaign_records import path_in
from .phosphate import _MAX_PO, _MIN_PO
from .pre_mr import verify_search
from .pre_mr_handoff import _whole_model
from .pre_mr_placements import read_numbered_search
from .pre_mr_pose import measure_pose


def _packing(log):
    """Keep native packing-table acceptance counts scoped to that Phaser module."""
    active = table = False
    counts = []
    with log.open(encoding="utf-8", errors="replace") as stream:
        for line in stream:
            line = line.strip()
            if line.startswith("*** Phaser Module:"):
                active = line.startswith("*** Phaser Module: MOLECULAR REPLACEMENT PACKING ANALYSIS")
                table = False
            elif active and line == "Packing Table":
                table = True
            elif table and (match := re.fullmatch(r"(\d+) accepted of (\d+) solutions?", line)):
                counts.append({"accepted": int(match[1]), "considered": int(match[2])})
                table = False
    return counts


def inspect_run(parent, native_packet, number, role):
    target = verify_search(parent)
    _, result = read_numbered_search(native_packet, number)
    log = path_in(native_packet, result["log"]["relative_path"])
    checks = _packing(log)
    status = result["status"]
    written = []
    for row in result["placements"]:
        entry = {key: row[key] for key in ("rank", "tfz", "llg", "score_kind", "model", "map",
                                             "map_frame", "nucleotides", "problems")}
        entry["action"] = "REVIEW_NATIVE_OUTPUT"
        if not row["problems"] and row["model"] and row["map"]:
            try:
                pose = measure_pose(native_packet, target, row)
                entry["unplaced_bodies"] = pose["unplaced_bodies"]
                if (pose["unplaced_bodies"] or target["target_copies"] != 1
                        or row["nucleotides"] != target["target_nucleotides"]):
                    entry["action"] = "REVIEW_ASU_COVERAGE"
                elif role == "whole":
                    entry["physical_model"] = _whole_model(path_in(native_packet, row["model"]["relative_path"]),
                                                           read_sequence_file(parent / "inputs/target.txt"))
                    entry["action"] = ("INSPECT_COMPLETE_RANK" if status == "PLACEMENTS_RECORDED"
                                       else "REVIEW_NATIVE_OUTPUT")
                else:
                    cuts = pose["strand_crossings"]
                    entry["crossovers_in_written_image"] = cuts
                    distances = [edge["as_written_distance_A"] for edge in cuts]
                    if None in distances:
                        entry["action"] = "REVIEW_UNMEASURED_CONNECTIONS"
                    elif any(not _MIN_PO <= d <= _MAX_PO for d in distances):
                        entry["action"] = "REVIEW_DISCONNECTED_STRANDS"
                    else:
                        entry["action"] = "CONSTRUCT_PHYSICAL_STRANDS"
            except (OSError, RuntimeError, ValueError) as exc:
                entry.update(action="REVIEW_PLACED_GEOMETRY", reason=str(exc))
        written.append(entry)

    trigger = None
    if status == "NO_PLACEMENT":
        trigger = "NO_PLACEMENT"
    if (status in ("NO_PLACEMENT", "NATIVE_FAILED") and not written and checks
            and checks[-1]["considered"] > 0 and checks[-1]["accepted"] == 0):
        trigger = "NO_ACCEPTED_PACKING_IN_LAST_TABLE"
    if status == "PLACEMENTS_RECORDED" and written and all(
            row["action"] == "REVIEW_DISCONNECTED_STRANDS" for row in written):
        trigger = "ALL_WRITTEN_RANKS_HAVE_INCOMPATIBLE_CROSSOVERS"
    return {"status": status, "selected_rank": None, "fallback_reason": trigger,
            "phaser_version": result["phaser_version"], "phenix_version": result["phenix_version"],
            "number": number, "target_copies": target["target_copies"],
            "native_exit_status": result["native_exit_status"],
            "native_solution_count": result["native_solution_count"], "native_written_count": result["native_written_count"],
            "packing_tables": checks, "ranks": written, "summary_only": result["summary_only"],
            "unprinted_ranks": result.get("unprinted_ranks"), "problems": result["problems"],
            "O3_P_screen_A": [_MIN_PO, _MAX_PO]}
