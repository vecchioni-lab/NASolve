"""Trace an ordered seven-strand DNA design over explicitly assigned fixed duplex sites."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

from .automr_input import read_sequence_file
from .model_assessment import file_sha256
from .nick_catcher import _atoms_by_name, _compatible_atoms, _nucleic_acid, _read_model
from .pre_mr_drawing import _strands
from .topostitch_inspect import _keys, _unique_object


class UnmatchedTrackSlot(ValueError):
    """The proposed rod permutation has no physical site for a target slot."""


def _drawing_paths(sequences, centre, start):
    if type(start) is not int or not 1 <= start <= len(sequences[centre]):
        raise ValueError("Centre start must be a one-based position in the drawn centre strand")
    paths = {}
    for chain, seq in sequences.items():
        positions = list(range(1, len(seq) + 1))
        if chain == centre:
            positions = positions[start - 1:] + positions[:start - 1]
        paths[chain] = [(chain, position) for position in positions]
    return paths


def _site_ledger(ledger, target, centre_start):
    _keys(ledger, {"schema", "model_sha256", "rods", "centre", "source_centre_start",
                   "drawing_sequences", "five_prime", "sites"})
    if ledger["schema"] != "nasolve.fixed-track-ledger/1":
        raise ValueError("Expected a nasolve.fixed-track-ledger/1 design-slot ledger")
    seq, rods, centre = ledger["drawing_sequences"], ledger["rods"], ledger["centre"]
    if (not isinstance(seq, dict) or len(seq) != 7 or not isinstance(centre, str) or centre not in seq
            or not isinstance(rods, list) or len(rods) != 3 or not all(isinstance(r, str) for r in rods)
            or len(set(rods)) != 3 or centre in rods or not set(rods) <= seq.keys()):
        raise ValueError("Supply seven drawing strands, the centre strand and three distinct ordered rod strands")
    five = ledger["five_prime"]
    if not isinstance(five, dict) or five.keys() != seq.keys() or any(v not in ("OH", "P") for v in five.values()):
        raise ValueError("Give every drawing strand its terminal 5′ group (OH or P)")
    # Use the same ordered-strand validator as the NAPrep duplex builder.
    rows = [dict(chain=c, strand=i, sequence=s, closed_loop_in_drawing=c == centre)
            for i, (c, s) in enumerate(seq.items(), 1)]
    _strands({"strands": rows}, target, {centre: centre_start})
    source_paths = _drawing_paths(seq, centre, ledger["source_centre_start"])
    target_paths = _drawing_paths(seq, centre, centre_start)
    expected_sites = {s for path in source_paths.values() for s in path}

    sites, by_track, physical = {}, {}, set()
    if not isinstance(ledger["sites"], list):
        raise ValueError("sites must be an array")
    for row in ledger["sites"]:
        _keys(row, {"drawing", "track", "model"}, {"altloc"})
        d, t, m, alt = row["drawing"], row["track"], row["model"], row.get("altloc")
        if (not isinstance(d, list) or len(d) != 2 or not isinstance(d[0], str) or type(d[1]) is not int
                or tuple(d) not in expected_sites or not isinstance(t, list) or len(t) != 3
                or t[0] not in rods or t[1] not in ("A", "B") or type(t[2]) is not int
                or not isinstance(m, list) or len(m) != 3 or not isinstance(m[0], str)
                or type(m[1]) is not int or not isinstance(m[2], str) or len(m[2]) > 1
                or (alt is not None and (not isinstance(alt, str) or len(alt) != 1 or alt.isspace()))):
            raise ValueError(f"Invalid drawing position, physical track, author residue or altloc in {row}")
        d, t, m = tuple(d), tuple(t), tuple(m)
        if d in sites or t in by_track or m in physical:
            raise ValueError("Drawing positions, fixed track slots and author residues must each be one-to-one")
        if (d[0] in rods and t[:2] != (d[0], "A")) or (d[0] not in rods and t[1] != "B"):
            raise ValueError(f"Directed rod strand must occupy its own A face; return strands use B: {d}")
        sites[d] = dict(track=t, model=m, altloc=alt)
        by_track[t] = d
        physical.add(m)
    if sites.keys() != expected_sites:
        raise ValueError("Incomplete drawing-site coverage")
    for path in target_paths.values():
        _check_polarity(path, sites)
    for path in source_paths.values():
        _check_polarity(path, sites)
    return sites, by_track, source_paths, target_paths


def _check_polarity(path, sites):
    for a, b in zip(path, path[1:]):
        r, face, slot = sites[a]["track"]
        next_rod, next_face, next_slot = sites[b]["track"]
        if r == next_rod and (face != next_face or next_slot - slot != (1 if face == "A" else -1)):
            raise ValueError(f"Fixed track polarity or slot order disagrees with 5′→3′ at {a} → {b}")


def _model_residues(model, gemmi):
    residues = {}
    for part, chain in enumerate(model):
        for ordinal, residue in enumerate(chain):
            if not _nucleic_acid(residue, gemmi):
                continue
            key = (chain.name, residue.seqid.num, residue.seqid.icode.strip())
            if key in residues:
                raise ValueError(f"Ambiguous author chain/number/insertion code {key} in the selected model")
            residues[key] = (residue, (part, residue.subchain, ordinal))
    return residues


def _read_sites(model, gemmi, ledger, sites, paths):
    residues = _model_residues(model, gemmi)
    if {site["model"] for site in sites.values()} != residues.keys():
        raise ValueError("Ledger must cover every nucleotide in the selected model exactly once")
    occupied_segments = set()
    for chain, path in paths.items():
        segment = residues[sites[path[0]]["model"]][1][:2]
        if segment in occupied_segments:
            raise ValueError("Separate source strands share one physical chain segment; check the assembled input")
        occupied_segments.add(segment)
        last = None
        for i, d in enumerate(path):
            site = sites[d]
            residue, ordinal = residues[site["model"]]
            if last is not None and (last[:2] != ordinal[:2] or last[2] + 1 != ordinal[2]):
                raise ValueError(f"Author residue order or physical strand boundary disagrees with 5′→3′ at {d}")
            last = ordinal
            base = ledger["drawing_sequences"][chain][d[1] - 1]
            if residue.name != f"D{base}":
                raise ValueError(f"Source sequence mismatch at {d}: expected D{base}, found {residue.name}")
            atoms = _atoms_by_name(residue, extra_names=("OP3",))
            conformers = {alt for (_, alt), atom in atoms.items() if alt and atom.occ > 0}
            alt = site["altloc"]
            if alt is None:
                if len(conformers) > 1:
                    raise ValueError(f"Choose the ledger altloc for multiple occupied conformers at {d}")
                alt = next(iter(conformers), "")
            elif alt not in conformers:
                raise ValueError(f"Requested altloc {alt} is absent at {d}")
            xyz = {}
            for name in ("C1'", "O3'", "O5'", "P", "OP1", "OP2", "OP3"):
                selected = [a for a in _compatible_atoms(atoms, name, alt) if a.occ > 0]
                if len(selected) > 1 or (not selected and name in ("C1'", "O3'", "O5'")):
                    raise ValueError(f"Expected one occupied {name} for {d}, altloc {alt!r}")
                if selected:
                    xyz[name] = selected[0].pos.tolist()
            expected_p = i > 0 or ledger["five_prime"][chain] == "P"
            if ("P" in xyz) != expected_p:
                raise ValueError(f"Modeled phosphate inventory disagrees with source strand at {d}")
            if not expected_p and {"OP1", "OP2", "OP3"} & xyz.keys():
                raise ValueError(f"5′ OH site retains an occupied phosphate oxygen at {d}")
            if i and "OP3" in xyz:
                raise ValueError(f"Declared internal nucleotide still carries a terminal OP3 at {d}")
            site.update(base=base, xyz=xyz, altloc=alt)


def _distances(up, down, sites):
    a, b = sites[up], sites[down]
    o3, o5, p = a["xyz"]["O3'"], b["xyz"]["O5'"], b["xyz"].get("P")
    return {"source_drawing": [list(up), list(down)], "model_sites": [list(a["model"]), list(b["model"])],
            "crossover": a["track"][0] != b["track"][0],
            "raw_O3_O5_A": math.dist(o3, o5), "raw_O3_to_existing_P_A": math.dist(o3, p) if p else None}


def preview_register(model_path, ledger_path, target_path, *, centre_start, rod_shift=None, rod_order=None, model_number=None):
    """Overlay target strands on raw Cartesian model sites. Return a JSON-serializable preview."""
    try:
        import gemmi
    except ImportError as exc:
        raise RuntimeError("Install NASolve[topology] to use the fixed-track register preview") from exc

    if (rod_shift is None) == (rod_order is None):
        raise ValueError("Supply exactly one of rod_shift and rod_order")
    if rod_shift is not None and (type(rod_shift) is not int or rod_shift not in (0, 1, 2)):
        raise ValueError("rod_shift must be 0, 1 or 2 in the declared cyclic rod order")
    paths = {k: Path(p) for k, p in (("model", model_path), ("ledger", ledger_path), ("target", target_path))}
    sources = {k: {"file_name": p.name, "sha256": file_sha256(p)} for k, p in paths.items()}
    ledger = json.loads(paths["ledger"].read_text(), object_pairs_hook=_unique_object)
    target = read_sequence_file(paths["target"])
    sites, by_track, source_paths, target_paths = _site_ledger(ledger, target, centre_start)
    if ledger["model_sha256"] != sources["model"]["sha256"]:
        raise ValueError("Ledger model SHA-256 differs from the supplied coordinate file")
    _, model = _read_model(paths["model"], model_number, gemmi)
    _read_sites(model, gemmi, ledger, sites, source_paths)
    rods, centre = ledger["rods"], ledger["centre"]
    cyclic_orders = [rods[i:] + rods[:i] for i in range(3)]
    if rod_order is None:
        order = cyclic_orders[rod_shift]
    else:
        if (not isinstance(rod_order, (list, tuple)) or len(rod_order) != 3
                or not all(isinstance(rod, str) for rod in rod_order) or set(rod_order) != set(rods)):
            raise ValueError("rod_order must be a permutation of the three target rod labels")
        order = list(rod_order)
        rod_shift = cyclic_orders.index(order) if order in cyclic_orders else None
    rotated = dict(zip(rods, order))
    old_edges = {(a, b) for path in source_paths.values() for a, b in zip(path, path[1:])}
    new_edges, lookup = set(), {}
    rows, edges, removed_p, restored_p, five = [], [], [], [], {}
    for chain, path in sorted(target_paths.items()):
        for i, d in enumerate(path, 1):
            r, face, slot = sites[d]["track"]
            host_track = (rotated[r], face, slot)
            if host_track not in by_track:
                raise UnmatchedTrackSlot(f"No matching fixed slot {host_track} for target drawing {d}")
            host = by_track[host_track]
            lookup[d] = host
            site = sites[host]
            target_base = target[chain][i - 1]
            has_p = "P" in site["xyz"]
            needs_p = i > 1 or ledger["five_prime"][chain] == "P"
            row = {"target_linear": [chain, i], "target_drawing": list(d), "source_drawing": list(host),
                   "target_track": list(sites[d]["track"]), "old_track": list(host_track),
                   "model": list(site["model"]), "altloc": site["altloc"], "C1_A": site["xyz"]["C1'"],
                   "old_base": site["base"], "target_base": target_base, "changed_base": site["base"] != target_base,
                   "old_phosphate": has_p, "target_phosphate": needs_p,
                   "old_phosphate_atoms": [k for k in ("P", "OP1", "OP2", "OP3") if k in site["xyz"]]}
            rows.append(row)
            if has_p and not needs_p:
                removed_p.append(row["model"])
            elif needs_p and not has_p:
                restored_p.append(row["model"])
            if i == 1:
                five[chain] = {**row, "group": ledger["five_prime"][chain]}
        for i, (a, b) in enumerate(zip(path, path[1:]), 1):
            edge = (lookup[a], lookup[b])
            edges.append({**_distances(*edge, sites), "target_linear": [[chain, i], [chain, i + 1]],
                          "target_drawing": [list(a), list(b)], "conserved": edge in old_edges})
            new_edges.add(edge)
    if set(lookup.values()) != sites.keys():
        raise ValueError("Requested rethreading failed to cover all fixed physical sites")
    cp = target_paths[centre]
    cut = _distances(lookup[cp[-1]], lookup[cp[0]], sites)
    removed = [_distances(a, b, sites) for a, b in sorted(old_edges - new_edges)]
    added = [e for e in edges if not e["conserved"]]
    changed = sum(row["changed_base"] for row in rows)
    if any(file_sha256(path) != sources[key]["sha256"] for key, path in paths.items()):
        raise ValueError("An input changed while reading this preview")
    return {"schema": "nasolve.fixed-track-preview/1", "sources": sources, "model_number": model.num,
            "rod_shift": rod_shift, "target_rod_to_source_rod": rotated, "centre": centre,
            "rod_assignment": "reversed_cyclic_order" if rod_shift is None else "declared_cyclic_order",
            "source_centre_start": ledger["source_centre_start"], "target_centre_start": centre_start,
            "target_sequences": target, "sites": rows, "changed_bases": changed, "directed_edges": edges,
            "conserved_edges": len(old_edges & new_edges), "new_edges": added, "removed_edges": removed,
            "restored_phosphate_sites": sorted(restored_p), "removed_phosphate_sites": sorted(removed_p),
            "same_material_on_fixed_sites": not (changed or removed or added or removed_p or restored_p),
            "five_prime_sites": five, "centre_cut": cut}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", type=Path, help="Assembled PDB or mmCIF")
    p.add_argument("ledger", type=Path, help="Model-bound fixed-track drawing ledger JSON")
    p.add_argument("target", type=Path, help="Physical target strands in 5′→3′ order (FASTA or CHAIN=SEQ)")
    rods = p.add_mutually_exclusive_group(required=True)
    rods.add_argument("--rod-shift", type=int, choices=(0, 1, 2))
    rods.add_argument("--cyclic", action="store_true",
                      help="Compare 0°, 120° and 240° on the same sites, including unavailable assignments")
    p.add_argument("--protect", action="append", default=[], metavar="CHAIN:POSITION",
                   help="With --cyclic, flag a change to this source drawing site or either incident join")
    rods.add_argument("--rod-order", nargs=3, metavar=("ROD1", "ROD2", "ROD3"),
                      help="Physical rods assigned respectively to the three target rods in ledger order")
    p.add_argument("--centre-start", type=int, required=True)
    p.add_argument("--model-number", type=int)
    output = p.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--html", action="store_true",
                        help="With --cyclic, print a standalone HTML drawing of the three register choices")
    p.add_argument("--out", type=Path, metavar="FILE",
                   help="save --html or --json to a new file instead of printing it")
    args = p.parse_args(argv)
    try:
        from .pre_mr_pose import show_or_save

        if args.out is not None and not (args.json or args.html):
            raise ValueError("Choose --json or --html with --out.")
        if args.cyclic:
            from .register_cyclic import compare_cyclic, print_summary
            report = compare_cyclic(args.model, args.ledger, args.target, centre_start=args.centre_start,
                                    model_number=args.model_number, protect=args.protect)
            if args.html:
                from .register_cyclic import render_html
                show_or_save(render_html(report), args.out)
            elif args.json:
                show_or_save(json.dumps(report, indent=2, allow_nan=False), args.out)
            else:
                print_summary(report)
            return 0
        if args.html or args.protect:
            raise ValueError("--html and --protect require --cyclic")
        report = preview_register(args.model, args.ledger, args.target, rod_shift=args.rod_shift,
                                  centre_start=args.centre_start, rod_order=args.rod_order, model_number=args.model_number)
        if args.json:
            show_or_save(json.dumps(report, indent=2, allow_nan=False), args.out)
            return 0
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        print(f"Register preview failed: {exc}", file=sys.stderr)
        return 2
    else:
        print(f"Rod assignment  {report['rod_assignment']}  {report['target_rod_to_source_rod']}")
        print(f"{report['changed_bases']} base identities change across {len(report['sites'])} fixed sites")
        print(f"{report['conserved_edges']} conserved joins; {len(report['new_edges'])} added, "
              f"{len(report['removed_edges'])} removed")
        for chain, row in report["five_prime_sites"].items():
            author, number, ins = row["model"]
            print(f"{chain} 5′ {row['group']} on {author}:{number}{ins} at fixed slot {row['old_track']}")
        for key in ("removed_edges", "new_edges"):
            for edge in report[key]:
                distance = edge["raw_O3_to_existing_P_A"]
                p_distance = f"{distance:.3f} Å" if distance is not None else "P absent"
                print(f"{key} {edge['model_sites']}   O3′–O5′ {edge['raw_O3_O5_A']:.3f} Å   O3′–P {p_distance}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
