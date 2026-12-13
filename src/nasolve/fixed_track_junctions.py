"""Measure directed junctions and periodic sticky ends for a fixed-track register."""
from __future__ import annotations

from dataclasses import asdict
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .fixed_track_register import _check_polarity, _drawing_paths, _read_sites
from .model_assessment import file_sha256
from .nick_catcher import _alt, _name, _read_model
from .pre_mr_parts import _required_atoms
from .topostitch_coordinates import EndAssignment, ResidueSite
from .topostitch_inspect import _unique_object

_PHOSPHATE = ("P", "OP1", "OP2", "OP3")


def _overlay(preview, model, gemmi):
    """Reread the original author sites and recover their two true strand graphs."""
    centre = preview["centre"]
    target = preview["target_sequences"]
    source_paths = _drawing_paths(target, centre, preview["source_centre_start"])
    target_paths = _drawing_paths(target, centre, preview["target_centre_start"])
    rows = preview["sites"]
    source = {tuple(r["source_drawing"]): r for r in rows}
    physical = {tuple(r["old_track"]): r for r in rows}
    linear = {tuple(r["target_linear"]): r for r in rows}
    drawn = {tuple(r["target_drawing"]): r for r in rows}
    addresses = {site for path in source_paths.values() for site in path}
    expected = {(c, i) for c, sequence in target.items() for i in range(1, len(sequence) + 1)}
    if (len(rows) != len(addresses) or len(physical) != len(rows)
            or source.keys() != addresses or drawn.keys() != addresses or linear.keys() != expected):
        raise ValueError("Preview must cover every physical, drawn and linear site exactly once")
    old_sequences = {c: "".join(source[c, i]["old_base"] for i in range(1, len(s) + 1)) for c, s in target.items()}
    old_sites = {d: {"model": tuple(row["model"]), "altloc": row["altloc"] or None,
                     "track": tuple(row["old_track"])} for d, row in source.items()}
    _read_sites(model, gemmi, {"drawing_sequences": old_sequences,
                               "five_prime": {c: r["group"] for c, r in preview["five_prime_sites"].items()}},
                old_sites, source_paths)
    for path in source_paths.values():
        _check_polarity(path, old_sites)
    rotation = preview["target_rod_to_source_rod"]
    if len(rotation) != 3 or set(rotation) != set(rotation.values()):
        raise ValueError("Preview must bind a permutation of three physical rods")
    for c, path in target_paths.items():
        _check_polarity(path, old_sites)
        for i, d in enumerate(path, 1):
            row = drawn[d]
            host = old_sites[tuple(row["source_drawing"])]
            rod, side, slot = row["target_track"]
            if (row != linear[c, i] or row["target_base"] != target[c][i - 1]
                    or (rod, side, slot) != old_sites[d]["track"]
                    or (rotation.get(rod), side, slot) != host["track"]
                    or row["C1_A"] != host["xyz"]["C1'"] or row["old_phosphate"] != ("P" in host["xyz"])
                    or row["target_phosphate"] != (i > 1 or preview["five_prime_sites"][c]["group"] == "P")):
                raise ValueError("Inconsistent site, sequence, polarity or fixed C1′ in preview")
    return source_paths, target_paths, old_sites, physical, linear


def _site(row, model_number):
    chain, number, ins = row["model"]
    return {**{k: row[k] for k in ("target_drawing", "target_linear", "source_drawing", "target_track",
                                    "old_track", "model", "old_base", "target_base")},
            "author": {"model_number": model_number, "chain": chain, "residue_number": number,
                       "insertion_code": ins, "residue": "D" + row["old_base"], "altloc": row["altloc"]}}


def _opposite(track):
    rod, side, slot = track
    return rod, {"A": "B", "B": "A"}[side], slot


def _distances(a, b):
    return {"O3_P_A": math.dist(a["O3'"], b["P"]) if "P" in b else None,
            "O3_O5_A": math.dist(a["O3'"], b["O5'"])}


def _junctions(preview, paths, target_paths, sites, physical, linear):
    source_by_id = {tuple(r["source_drawing"]): _site(r, preview["model_number"]) for r in linear.values()}
    old_successor = {a: b for path in paths.values() for a, b in zip(path, path[1:])}
    old_predecessor = {b: a for a, b in old_successor.items()}

    def edge(first, last, is_bond):
        a, b = (tuple(linear[key]["source_drawing"]) for key in (first, last))
        partners = []
        for s in (a, b):
            other = physical.get(_opposite(sites[s]["track"]))
            partners.append(source_by_id[tuple(other["source_drawing"])] if other else None)
        occupied = old_successor.get(a) == b
        crosses = sites[a]["track"][0] != sites[b]["track"][0]
        return {"upstream": source_by_id[a], "downstream": source_by_id[b],
                "is_target_bond": is_bond, "crosses_physical_rods": crosses, "source_edge_present": occupied,
                "retained_physical_crossover": is_bond and occupied and crosses,
                "downstream_predecessor_changed": old_predecessor.get(b) != (a if is_bond else None),
                "upstream_successor_changed": old_successor.get(a) != (b if is_bond else None),
                "old_downstream_predecessor": source_by_id.get(old_predecessor.get(b)),
                "old_upstream_successor": source_by_id.get(old_successor.get(a)),
                "upstream_paired_site": partners[0], "downstream_paired_site": partners[1],
                "source_geometry": _distances(sites[a]["xyz"], sites[b]["xyz"]), "written_geometry": None}

    crossovers = []
    for c, path in sorted(target_paths.items()):
        for i in range(1, len(path)):
            a, b = (c, i), (c, i + 1)
            if linear[a]["old_track"][0] != linear[b]["old_track"][0]:
                crossovers.append(edge(a, b, True))
    centre = preview["centre"]
    opening = edge((centre, len(target_paths[centre])), (centre, 1), False)
    opening["five_prime_group"] = preview["five_prime_sites"][centre]["group"]
    old_cross = [(a, b) for a, b in old_successor.items() if sites[a]["track"][0] != sites[b]["track"][0]]
    retained = {(tuple(e["upstream"]["source_drawing"]), tuple(e["downstream"]["source_drawing"]))
                for e in crossovers if e["retained_physical_crossover"]}
    removed = [{"upstream": source_by_id[a], "downstream": source_by_id[b],
                "source_geometry": _distances(sites[a]["xyz"], sites[b]["xyz"])}
               for a, b in old_cross if (a, b) not in retained]
    return crossovers, opening, removed


def _read_seed(folder, preview, linear, original, gemmi):
    receipt = folder / "seed.json"
    receipt_sha = file_sha256(receipt)
    record = json.loads(receipt.read_bytes(), object_pairs_hook=_unique_object)
    source_digests = {k: v["sha256"] for k, v in preview["sources"].items()}
    recorded_digests = {k: v["sha256"] for k, v in record.get("sources", {}).items()}
    shared = ("rod_shift", "centre", "target_rod_to_source_rod", "target_sequences", "five_prime_sites")
    if (record.get("schema") != "nasolve.fixed-track-seed/1" or recorded_digests != source_digests
            or any(record.get(key) != preview[key] for key in shared)
            or record.get("centre_start") != preview["target_centre_start"]
            or record.get("source_model_number") != preview["model_number"]):
        raise ValueError("Seed receipt and preview describe different models or registers")
    info = record["written_model"]
    if info["file_name"] not in ("seed.cif", "seed.pdb"):
        raise ValueError("Unsupported seed coordinate member")
    path = folder / info["file_name"]
    if file_sha256(path) != info["sha256"]:
        raise ValueError("Seed coordinates differ from the written SHA-256")
    structure, model = _read_model(path, None, gemmi)
    if (structure.find_spacegroup() != original.find_spacegroup()
            or not structure.cell.is_similar(original.cell, .0001, .02)
            or not structure.cell.frac.approx(original.cell.frac, 1e-6)):
        raise ValueError("Seed crystal frame differs from its registered input")
    mapping = {tuple(r["target_linear"]): r for r in record["sites"]}
    if len(record["sites"]) != len(linear) or mapping.keys() != linear.keys():
        raise ValueError("Seed provenance has incomplete physical-site coverage")
    atoms, inventory = {}, {}
    for chain in model:
        c = chain.name
        if c in inventory or c not in preview["target_sequences"]:
            raise ValueError("Unexpected or repeated seed chain")
        coords = {}
        for i, r in enumerate(chain, 1):
            key = c, i
            row = linear.get(key)
            if (row is None or r.seqid.num != i or r.seqid.icode.strip() or r.name != "D" + row["target_base"]
                    or mapping[key]["target_drawing"] != row["target_drawing"]
                    or mapping[key]["source_model"] != row["model"]
                    or mapping[key]["target_base"] != row["target_base"]
                    or mapping[key]["source_base"] != row["old_base"]):
                raise ValueError("Seed residue order, base or physical origin differs from preview")
            named = {_name(a): a for a in r}
            if (len(named) != len(r) or any(_alt(a) or a.occ != 1 or a.b_iso != 40 or a.aniso.nonzero()
                                            or a.element.name != name[0] for name, a in named.items())):
                raise ValueError("Seed atoms differ from the canonical B40/Q1 writer fields")
            expected = _required_atoms(row["target_base"], i)
            if i == 1:
                expected = expected | set(record["terminal_phosphate_inventory"][c])
            if expected != named.keys():
                raise ValueError("Written canonical atom inventory differs from the registered seed")
            coords = {name: a.pos.tolist() for name, a in named.items()}
            if (coords.get("C1'") != row["C1_A"] or any(n not in coords for n in ("O3'", "O5'", "C3'", "C5'"))
                    or ("P" in coords) != row["target_phosphate"]
                    or not all(math.isfinite(x) for pos in coords.values() for x in pos)):
                raise ValueError("Seed sugar positions or phosphate inventory differ from the fixed track")
            atoms[key] = coords
            if i == 1:
                phos = [name for name in _PHOSPHATE if name in coords]
                if phos != record["terminal_phosphate_inventory"][c]:
                    raise ValueError("Written terminal phosphate disagrees with the seed receipt")
                inventory[c] = {"five_prime": {"site": _site(row, preview["model_number"]),
                                               "group": "P" if phos else "OH", "phosphate_atoms": phos}}
        if not coords or len(chain) != len(preview["target_sequences"][c]):
            raise ValueError("Seed strand length differs from preview")
        inventory[c]["three_prime"] = {"site": _site(linear[c, len(chain)], preview["model_number"]),
                                       "O3_present": "O3'" in coords}
    if atoms.keys() != linear.keys() or file_sha256(receipt) != receipt_sha:
        raise ValueError("Incomplete seed coverage or changing receipt")
    bridges, changes = [], []
    for bridge in record["new_bridges"]:
        a, b = (atoms[tuple(k)] for k in bridge["target_edge"])
        measured = {"written_C3_O3_A": math.dist(a["C3'"], a["O3'"]),
                    "written_C5_O5_A": math.dist(b["C5'"], b["O5'"])}
        for name, value in measured.items():
            if name in bridge and not math.isclose(value, bridge[name], rel_tol=1e-9):
                raise ValueError("A measured bridge attachment differs from the seed receipt")
            before = bridge.get(name.replace("written_", "source_"))
            if before is not None:
                changes.append(abs(value - before))
        bridges.append({**bridge, **measured})
    # Earlier schema-1 receipts recorded attachment lengths without the donor
    # comparison. A missing reference leaves its change unknown.
    max_change = max(changes, default=0.) if len(changes) == 2 * len(bridges) else None
    seed = {"status": record["status"], "receipt_sha256": receipt_sha, "written_model": info,
            "terminal_inventory": inventory, "written_sugar_hand_issues": record["written_sugar_hand_issues"],
            "geometry_review_required": True, "new_bridges": bridges, "max_new_attachment_change_A": max_change}
    return path, structure, atoms, seed


def _end_assignments(preview, linear, physical):
    good, unknown = [], []
    for c in sorted(set(preview["target_sequences"]) - {preview["centre"]}):
        first = [linear.get((c, i)) for i in range(1, 5)]
        if not all(first):
            unknown.append({"end_id": c, "reason": "Fewer than four sites on this strand"})
            continue
        tracks = [r["old_track"] for r in first]
        rod, side, slot = tracks[0]
        step = 1 if side == "A" else -1
        partners = [physical.get(_opposite(t)) for t in tracks]
        if (any(t != [rod, side, slot + i * step] for i, t in enumerate(tracks))
                or any(partners[:2]) or not all(partners[2:])):
            unknown.append({"end_id": c, "reason": "Slots do not establish two 5′ overhang bases and two inward pairs"})
            continue
        a, b = (r["target_linear"] for r in partners[2:])
        try:
            assignment = EndAssignment(c, (ResidueSite(c, 1), ResidueSite(c, 2)),
                                       (ResidueSite(c, 3), ResidueSite(*a)), (ResidueSite(c, 4), ResidueSite(*b)),
                                       polarity="5prime")
        except ValueError as exc:
            unknown.append({"end_id": c, "reason": str(exc)})
            continue
        good.append(assignment)
    return good, unknown


def _carrier(source_path, structure, folder, seed_sha, gemmi):
    if source_path.suffix == ".pdb":
        return source_path, {"kind": "authoritative_pdb", "source_sha256": seed_sha, "carrier_sha256": seed_sha,
                             "max_site_component_error_A": 0., "max_cell_length_error_A": 0.,
                             "max_cell_angle_error_deg": 0.}
    if not structure.cell.is_crystal() or not structure.find_spacegroup():
        raise ValueError("No explicit seed unit cell and space group")
    canonical = gemmi.UnitCell(*structure.cell.parameters)
    if not structure.cell.frac.approx(canonical.frac, 1e-9):
        raise ValueError("The authoritative fractional transform is outside the conventional TopoStitch frame")
    path = folder / "carrier.pdb"
    structure.write_pdb(str(path), preserve_serial=True, numbered_ter=False)
    reread, model = _read_model(path, None, gemmi)
    if reread.find_spacegroup() != structure.find_spacegroup():
        raise ValueError("The PDB carrier changed the space-group setting")
    delta = [abs(a - b) for a, b in zip(reread.cell.parameters, structure.cell.parameters)]
    if max(delta[:3]) > .000501 or max(delta[3:]) > .005001:
        raise ValueError("The unit cell exceeds PDB rounding precision")
    def fields(m):
        return {(c.name, r.seqid.num, r.seqid.icode.strip(), r.name, _name(a), _alt(a), a.serial,
                 a.element.name, a.charge, a.occ, a.b_iso): a.pos.tolist() for c in m for r in c for a in r}
    original, written = fields(structure[0]), fields(model)
    if original.keys() != written.keys():
        raise ValueError("PDB carrier changed atom identities, occupancies or B factors")
    maximum = max(abs(a - b) for key, pos in original.items() for a, b in zip(pos, written[key]))
    if maximum > .000501:
        raise ValueError("PDB carrier coordinates exceed PDB rounding precision")
    return path, {"kind": "temporary_verified_pdb", "source_sha256": seed_sha, "carrier_sha256": file_sha256(path),
                  "max_site_component_error_A": maximum, "max_cell_length_error_A": max(delta[:3]),
                  "max_cell_angle_error_deg": max(delta[3:])}

def _authoritative_contacts(report, assignments, structure, coords, radius, gemmi):
    """Check the same physical images and sample the named pairs in the original cell."""
    from .topostitch import DuplexEnd
    from .topostitch_contacts import _measure, _planes
    from .topostitch_coordinates import _Unassessed, _frame
    from .topostitch_periodic import propose_periodic_connections

    residues = {ResidueSite(c.name, r.seqid.num): r.name for c in structure[0] for r in c}
    points = {site: coords[site.chain, site.residue_number] for site in residues}
    inventory = {s: {0: [(name, residues[s], "", pos, 1.) for name, pos in atom_map.items()]}
                 for s, atom_map in points.items()}
    catalog = report["contact_assessment"]["library"]["effective_catalog"]

    def pair(left, right, end_ids, transform):
        letters = residues[left][1] + residues[right][1]
        if letters not in ("AT", "TA", "GC", "CG"):
            return {"assessment": "UNSUPPORTED_PAIR", "sites": [asdict(left), asdict(right)]}
        recipe = "AT" if "A" in letters else "GC"
        categories = {letter: (end, site, residues[site], image)
                      for letter, site, end, image in zip(letters, (left, right), end_ids, ("source", "target"))}
        return {"recipe": recipe, "sites": [asdict(left), asdict(right)],
                **{kind: [_measure(row, kind, categories, inventory, catalog["atom_roles"], transform)
                          for row in catalog["recipes"][recipe][kind]] for kind in ("bonds", "angles")},
                "plane_observation": _planes(points[left], points[right], transform)}

    inner, available = {}, []
    for end in assignments:
        inner[end.end_id] = {name: pair(*getattr(end, name), (end.end_id, end.end_id), lambda x: x)
                             for name in ("terminal_pair", "inner_pair")}
        if any("recipe" not in p for p in inner[end.end_id].values()):
            continue
        try:
            frame = _frame([points[s] for s in end.terminal_pair], [points[s] for s in end.inner_pair])
        except _Unassessed:
            continue
        sequence = "".join(residues[s][1] for s in end.overhang_sites)
        available.append(DuplexEnd(end.end_id, sequence, end.polarity, tuple(frame["origin"]), end.state))
    carrier_ids = {e["end_id"] for e in report["coordinate_assessment"]["ends"] if e["assessment"] == "FRAME_AVAILABLE"}
    if carrier_ids != {e.end_id for e in available}:
        raise ValueError("End-frame availability changed when coordinates were rounded for the PDB carrier")
    screen = report["periodic_screening"]
    exact = propose_periodic_connections(available, cell_parameters=structure.cell.parameters,
                                         space_group=structure.spacegroup_hm,
                                         source_model_sha256=report["contact_assessment"]["authoritative_model_sha256"],
                                         max_distance_angstrom=radius)
    def signature(edges):
        return {(tuple(e["ends"]), e["target_image"]["operator_xyz"]) for e in edges}
    if signature(exact["candidates"]) != signature(screen["candidates"]):
        raise ValueError("Search-radius membership changed between the authoritative cell and the PDB carrier")
    exact_distance = {(tuple(e["ends"]), e["target_image"]["operator_xyz"]): e["distance_angstrom"]
                      for e in exact["candidates"]}
    for edge in screen["candidates"]:
        key = tuple(edge["ends"]), edge["target_image"]["operator_xyz"]
        edge["authoritative_distance_angstrom"] = exact_distance[key]
    max_error = {"bonds": 0., "angles": 0.}
    for edge in report["contact_assessment"]["candidates"]:
        op = gemmi.Op(edge["target_image"]["operator_xyz"])
        def transform(xyz):
            f = structure.cell.fractionalize(gemmi.Position(*xyz))
            return structure.cell.orthogonalize(gemmi.Fractional(*op.apply_to_xyz(list(f)))).tolist()
        for obs in edge["residue_pairs"]:
            left, right = (ResidueSite(**s) for s in obs["sites"])
            original = pair(left, right, edge["ends"], transform)
            for kind in ("bonds", "angles"):
                for item, source in zip(obs[kind], original[kind], strict=True):
                    if item["atoms"] != source["atoms"]:
                        raise ValueError("The original and carrier contact atom identities differ")
                    item["authoritative_observed"] = source["observed"]
                    if item["observed"] is not None and source["observed"] is not None:
                        max_error[kind] = max(max_error[kind], abs(source["observed"] - item["observed"]))
            obs["authoritative_plane_observation"] = original["plane_observation"]
    return inner, max_error


def _unassessed(radius, reason):
    return {"status": "unassessed", "complete_end_coverage": False, "reason": reason, "radius_A": radius, "end_count": 0,
            "candidate_count": 0, "ambiguous_end_count": 0, "unassessed_ends": []}


def _sticky(path, structure, seed_sha, preview, linear, physical, coords, radius, gemmi):
    from .topostitch_contacts import inspect_end_contacts

    assignments, unknown = _end_assignments(preview, linear, physical)
    if not assignments:
        return {**_unassessed(radius, "No physically supported two-base 5′ end manifest"), "unassessed_ends": unknown}
    evidence = {}
    for end in assignments:
        outer, inward = end.terminal_pair[1], end.inner_pair[1]
        evidence[end.end_id] = {
            name: [_site(linear[s.chain, s.residue_number], preview["model_number"]) for s in getattr(end, name)]
            for name in ("overhang_sites", "terminal_pair", "inner_pair")}
        evidence[end.end_id]["opposite_backbone_consecutive"] = (
            outer.chain == inward.chain and outer.residue_number == inward.residue_number + 1)
    try:
        with TemporaryDirectory(prefix="nasolve-junction-") as folder:
            carrier, provenance = _carrier(path, structure, Path(folder), seed_sha, gemmi)
            report = inspect_end_contacts(carrier, assignments, expected_sha256=provenance["carrier_sha256"],
                                          max_distance_angstrom=radius, periodic=True)
            report["contact_assessment"]["authoritative_model_sha256"] = seed_sha
            inner, differences = _authoritative_contacts(report, assignments, structure, coords, radius, gemmi)
    except (OSError, ValueError, RuntimeError, ImportError, UnicodeError) as exc:
        return {**_unassessed(radius, str(exc)), "assignment_evidence": evidence, "unassessed_ends": unknown + [
            {"end_id": e.end_id, "reason": str(exc)} for e in assignments]}
    ends = report["periodic_screening"]["ends"]
    unavailable = [e for e in report["coordinate_assessment"]["ends"] if e["assessment"] != "FRAME_AVAILABLE"]
    return {"status": "measured" if ends else "unassessed",
            "complete_end_coverage": not (unknown or unavailable),
            "reason": None if ends else "All supplied terminal frames are unassessed",
            "radius_A": radius, "end_count": len(ends), "unassessed_ends": unknown + unavailable,
            "candidate_count": len(report["periodic_screening"]["candidates"]),
            "ambiguous_end_count": sum(e["status"] == "COMPETING_CANDIDATES" for e in ends),
            "carrier": provenance, "assignment_evidence": evidence, "candidate_images_match_authoritative_cell": True,
            "max_contact_rounding_error_A": differences["bonds"],
            "max_angle_rounding_error_deg": differences["angles"],
            "intraduplex_pairs": inner, "topostitch": report}


def inspect_register_junctions(model_path: Path, preview: dict, seed_dir: Path | None = None, *,
                               sticky_radius: float = 20.0) -> dict:
    """Trace a reviewed register on its source and optionally inspect the exact written seed.

    Distances use the existing physical occurrence of each complete nucleotide.
    The noncovalent centre opening is separate even if its downstream end has a
    terminal phosphate. The sticky-end search admits a single crystal operator
    per entire candidate tip and preserves alternatives inside the stated radius.
    """
    try:
        import gemmi
    except ImportError as exc:
        raise RuntimeError("Install NASolve[topology] to inspect fixed-track junctions") from exc
    if type(sticky_radius) not in (float, int) or not math.isfinite(sticky_radius) or sticky_radius <= 0:
        raise ValueError("The sticky-end search radius must be positive and finite")
    if preview.get("schema") != "nasolve.fixed-track-preview/1":
        raise ValueError("Expected a nasolve.fixed-track-preview/1 register")
    model_path = Path(model_path)
    digest = file_sha256(model_path)
    if digest != preview["sources"]["model"]["sha256"]:
        raise ValueError("Fixed-track source model SHA-256 disagrees with the preview")
    original, model = _read_model(model_path, preview["model_number"], gemmi)
    paths, target_paths, sites, physical, linear = _overlay(preview, model, gemmi)
    crossed, cut, removed = _junctions(preview, paths, target_paths, sites, physical, linear)
    seed, sticky = None, _unassessed(sticky_radius, "A resequenced seed is needed to measure the proposed end identities")
    if seed_dir is not None:
        folder = Path(seed_dir)
        path, structure, atoms, seed = _read_seed(folder, preview, linear, original, gemmi)
        for row in [*crossed, cut]:
            a, b = (atoms[tuple(row[k]["target_linear"])] for k in ("upstream", "downstream"))
            row["written_geometry"] = {**_distances(a, b), "C3_O3_A": math.dist(a["C3'"], a["O3'"]),
                                       "C5_O5_A": math.dist(b["C5'"], b["O5'"])}
        sticky = _sticky(path, structure, seed["written_model"]["sha256"], preview, linear, physical,
                         atoms, sticky_radius, gemmi)
        if file_sha256(path) != seed["written_model"]["sha256"] or file_sha256(folder / "seed.json") != seed["receipt_sha256"]:
            raise ValueError("Seed or receipt changed during junction inspection")
    if file_sha256(model_path) != digest:
        raise ValueError("Source model changed during junction inspection")
    conserved = sum(e["retained_physical_crossover"] for e in crossed)
    return {"schema": "nasolve.fixed-track-junctions/1",
            "status": "written_seed_for_geometry_review" if seed else "fixed_track_preview",
            "source_model": {"sha256": digest, "model_number": model.num}, "sources": preview["sources"],
            "target_rod_to_source_rod": preview["target_rod_to_source_rod"],
            "target_centre_start": preview["target_centre_start"],
            "summary": {"crossover_count": len(crossed), "retained_physical_crossovers": conserved,
                        "new_physical_crossovers": len(crossed) - conserved, "lost_physical_crossovers": len(removed)},
            "crossovers": crossed, "removed_physical_crossovers": removed, "centre_opening": cut,
            "seed": seed, "sticky_ends": sticky}
