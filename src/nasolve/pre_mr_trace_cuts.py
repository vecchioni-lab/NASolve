"""Recut placed duplexes into the ordered strands. Write trial coordinates, never a selection."""
from __future__ import annotations

from contextlib import nullcontext
import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from .campaign_process import exclusive_lock
from .fixed_track_ledger import _write_json
from .fixed_track_seed import _build_sites, _new_bridges, _write_model, _written_geometry
from .model_assessment import file_sha256
from .pre_mr_parts import _required_atoms
from .pre_mr_pose import read_pose
from .pre_mr_slice import _label
from .pre_mr_trace import _input


def paths_on_hosts(design):
    """Intact steps in the placed bodies. A chain label can cover several pieces."""
    paths = {}
    for strand, sequence in design.strands.items():
        for n in range(1, len(sequence) + 1):
            if n == 1 or (strand, n - 1) in design.donors:
                paths[strand, n] = current = []
            current.append((strand, n))
    return paths


def assignments(design, labels, rows):
    """Preserve an incoming PO₄ only with the same predecessor in the same image."""
    target = {_label(site): site for site in design.slots}
    original = {_label(label): site for site, label in labels.items()}
    hosts = {target[r["physical"]]: (original[r["written"]], r["operator"]) for r in rows}
    if (len(rows) != len(target) or hosts.keys() != design.slots.keys()
            or {h for h, op in hosts.values()} != design.slots.keys()):
        raise ValueError("Each target and each source nucleotide must occur exactly once.")
    intact = {(a, b) for path in paths_on_hosts(design).values() for a, b in zip(path, path[1:])}
    links = []
    for s, seq in design.strands.items():
        for n in range(1, len(seq)):
            a, b = (s, n), (s, n + 1)
            (first, x), (second, y) = hosts[a], hosts[b]
            if a in design.donors:
                kind = "crossover"
            elif x != y:
                kind = "axial_wrap"
            elif (first, second) not in intact:
                kind = "new_predecessor"
            else:
                kind = "conserved"
            links.append({"target_linear": [a, b], "source_drawing": [first, second],
                          "conserved": kind == "conserved", "kind": kind,
                          "crossover": kind == "crossover"})
    return hosts, links


def _construct(folder, parent, design, labels, original, trial, crystal):
    import gemmi
    import numpy as np

    hosts, joins = assignments(design, labels, trial["sites"])
    placed = {}
    rows = []
    for site, (host, image) in sorted(hosts.items()):
        op = gemmi.Op(image)
        placed[host] = {n: crystal.apply(p, op) for n, p in original[host].items()}
        rows.append({"target_linear": site, "source_drawing": host, "target_drawing": site,
                     "old_base": design.strands[host[0]][host[1]-1],
                     "target_base": design.strands[site[0]][site[1]-1]})
    for edge in joins:
        a, b = (placed[h] for h in edge["source_drawing"])
        edge.update(raw_O3_O5_A=math.dist(a["O3'"], b["O5'"]),
                    raw_O3_to_existing_P_A=math.dist(a["O3'"], b["P"]) if "P" in b else None)

    # Existing register constructors use the drawing address as a key. Here
    # the common key is the physical, 5′-first position in the original packet.
    register = {"sites": rows, "directed_edges": joins, "target_sequences": design.strands,
                "five_prime_sites": dict.fromkeys(design.strands, {"group": "OH"})}
    paths = paths_on_hosts(design)
    atoms, records = _build_sites(register, placed, labels, paths, np)
    if sum(r["base_transfer"] is not None for r in records) != trial["changed_letters"]:
        raise ValueError("The number of base transfers differs from the trace.")
    op_by_source = dict(hosts.values())
    for record in records:
        key = tuple(record["target_linear"])
        record["target_drawing"] = list(design.drawing(key))
        record["operator"] = hosts[key][1]
        if record["base_transfer"]:
            # The donor carries the target letter at its own original locus.
            record["base_transfer"]["source_image"] = op_by_source[key]
    refs, bridges = _new_bridges(register, atoms, original, labels, paths, np)
    # A site may already contain P and still need a new bridge. Report both
    # membership changes and changes of predecessor in the target graph.
    phosphates = {"removed": 0, "inserted": 0, "replaced": 0, "retained": 0}
    for (strand, n), (source, _) in hosts.items():
        if n == 1 and "P" in original[source]:
            phosphates["removed"] += 1
    for edge in joins:
        _, acceptor = edge["source_drawing"]
        if edge["conserved"]:
            phosphates["retained"] += 1
        elif "P" in original[acceptor]:
            phosphates["replaced"] += 1
        else:
            phosphates["inserted"] += 1
    if phosphates["inserted"] + phosphates["replaced"] != len(bridges):
        raise ValueError("Rebuilt phosphate count does not match the incoming strands.")
    output = folder / "unrepaired.cif"
    _write_model(output, parent, design.strands, atoms, gemmi)
    measured, sugar = _written_geometry(output, parent, register, placed, atoms, refs,
                                        dict.fromkeys(design.strands, ()), gemmi)
    for bond, edge in zip(measured, joins, strict=True):
        bond["type"] = edge["kind"]
    ends = [{"strand": c, "first": _label(design.drawing((c, 1))),
             "last": _label(design.drawing((c, len(seq))))} for c, seq in sorted(design.strands.items())]
    _write_json(folder / "construction.json", {
        "schema": "nasolve.premr-cut/1", "status": "REQUIRES_REPAIR",
        "rotation_degrees": trial["rotation_degrees"], "step": trial["step"],
        "model": {"path": output.name, "sha256": file_sha256(output)},
        "sites": records, "ends": ends, "restored_bridges": bridges, "phosphates": phosphates,
        "written_joins": measured, "sugar_issues": sugar,
        "scattering": {"occupancy": 1., "isotropic_B_A2": 40.},
        "refined": False, "adopted": False})
    return {"status": "REQUIRES_REPAIR", "path": folder.name + "/construction.json",
            "sha256": file_sha256(folder / "construction.json"), "bridges": len(bridges),
            "phosphates": phosphates,
            "sugar_issues": len(sugar), "joins": len(measured),
            "maximum_C_O_A": max(max(m["C3_O3_A"], m["C5_O5_A"]) for m in measured)}


def destination(path, packet):
    path = Path(path)
    if path.resolve().is_relative_to(packet.resolve()):
        raise ValueError("Write the trial cuts outside the source packet.")
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise ValueError("Give a new --cuts directory in an existing folder.")


def write_cuts(out, minimum, packet, observed, pose, design, labels, points, crystal, trace, *, score_work=False, reach_first=None):
    import gemmi
    import numpy as np

    destination(out, packet)
    if minimum is not None and not 1 <= minimum <= len(trace["trials"]):
        raise ValueError("Choose a minimum listed by premr trace for this run and rank.")
    if not trace["trials"]:
        raise ValueError("No complete assignment in the search window. No cuts written.")
    original = {}
    for site, address in design.slots.items():
        base = design.strands[site[0]][site[1]-1]
        if points[address].keys() != _required_atoms(base, site[1]):
            raise ValueError("Trial cuts require complete canonical DNA and seven 5′ hydroxyls.")
        original[site] = {n: np.asarray(v) for n, v in points[address].items()}
    parent = gemmi.read_structure(str(_input(packet, pose["model"])))
    lock = exclusive_lock(out.parent / f".{out.name}.cut.lock") if os.name == "posix" else nullcontext()
    result = []
    with lock, TemporaryDirectory(dir=out.parent) as temporary:
        stage = Path(temporary) / "series"
        stage.mkdir()
        for index, group in enumerate(trace["trials"], 1):
            if minimum is not None and index != minimum:
                continue
            for trial in group:
                turn, step = trial["rotation_degrees"], trial["step"]
                name = f"minimum-{index}_turn-{turn:03d}_step{step:+d}"
                folder = Path(temporary) / name
                folder.mkdir()
                try:
                    case = _construct(folder, parent, design, labels, original, trial, crystal)
                except ValueError as exc:
                    case = {"status": "NO_SEED", "reason": str(exc)}
                else:
                    folder.rename(stage / name)
                result.append({"minimum": index, "rotation_degrees": turn, "step": step, **case})
        if score_work:
            from .pre_mr_trace_order import work_order

            from .pre_mr_shortlist import attach_work, geometry, reach_screen, write_decision

            data = geometry(packet, pose, design, labels, points, crystal, trace, result)
            deferred = set()
            if reach_first is not None:
                screen = reach_screen(data["rows"], result, reach_first)
                trace["reach_screen"] = data["reach_screen"] = screen
                deferred = set(map(tuple, screen["deferred"]))
            trace["work_order"] = work_order(stage, result, Path(observed), pose["work_selection"],
                                             deferred=deferred)
            attach_work(data, trace["work_order"])
            scores = stage / "cut-scores.json"
            _write_json(scores, data)
            trace["cut_scores"] = {"path": scores.name, "sha256": file_sha256(scores)}
            write_decision(stage, data, limit=reach_first or 3, distinct=reach_first is not None)
        if read_pose(packet, pose["run"], pose["rank"], observed_mtz=observed) != pose:
            raise ValueError("Source changed during cut construction.")
        _write_json(stage / "trace.json", dict(trace, cuts=result))
        destination(out, packet)
        stage.rename(out)
    return result
