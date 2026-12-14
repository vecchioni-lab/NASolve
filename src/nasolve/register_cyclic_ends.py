"""Read terminal frames on the original author atoms of a cyclic strand assignment."""
from __future__ import annotations

from itertools import combinations_with_replacement
import math

from .fixed_track_junctions import _end_assignments
from .fixed_track_register import _model_residues
from .nick_catcher import _atoms_by_name, _compatible_atoms
from .register_rank_interfaces import _in_image, _named_contacts, best_image


def crystal_frame(structure, sites):
    """Avoid counting a crystallographic expansion of the input as independent mates."""
    import numpy as np

    group, cell = structure.find_spacegroup(), structure.cell
    if not group or not cell.is_crystal() or not cell.is_compatible_with_spacegroup(group):
        return {"status": "NO_CRYSTAL_FRAME", "reason": "A compatible unit cell and space group are required."}
    frame = {"cell": list(cell.parameters), "space_group": group.xhm()}
    keys = sorted(sites)
    cart = np.asarray([sites[k]["xyz"]["C1'"] for k in keys])
    fractional = cart @ np.asarray(cell.frac.mat).T
    # A near-coincident C1′ under a nonidentity image can be a repeated
    # occurrence of the same atom or a serious overlap. Neither justifies
    # interpreting the expanded list as an independent ASU.
    for op in group.operations():
        image = np.array([op.apply_to_xyz(x.tolist()) for x in fractional])
        for i, origin in enumerate(fractional):
            delta = origin - image
            shifts = np.rint(delta)
            near = np.linalg.norm((delta - shifts) @ np.asarray(cell.orth.mat).T, axis=1)
            for j in np.flatnonzero(near <= .01):
                shift = shifts[j].astype(int).tolist()
                if op.triplet() == "x,y,z" and not any(shift):
                    continue
                return {**frame, "status": "REVIEW_REPEATED_SITES",
                        "reason": "Two sugar occurrences coincide across symmetry. Resolve the ASU before measuring mates.",
                        "source_sites": [keys[i], keys[j]], "distance_A": float(near[j]),
                        "operator": op.translated([s * op.DEN for s in shift]).triplet()}
    return {**frame, "status": "CRYSTAL_FRAME"}


def _address(site):
    return (site.chain, site.residue_number)


def _opening(end, mate, lookup, sites, cell, operator):
    """Use the 3′ sugar opposite this tip and the 5′ sugar of its partner."""
    import gemmi

    def site(residue):
        return sites[tuple(lookup[_address(residue)]["source_drawing"])]

    last = site(end.terminal_pair[1])
    first = site(mate.overhang_sites[0])
    o5 = _in_image(cell, gemmi.Op(operator), [first["xyz"]["O5'"]])[0]
    return {"ends": [end.end_id, mate.end_id], "operator": operator,
            "O3_author": last["model"], "O5_author": first["model"],
            "O3_O5_A": math.dist(last["xyz"]["O3'"], o5)}


def _named_positions(contacts, lookup, residues):
    points = [[], []]
    for bond in contacts:
        for side, (chain, number, component, name) in enumerate(bond):
            row = lookup[chain, number]
            if row["changed_base"]:
                return None, "RESEQUENCE_BEFORE_CONTACTS"
            residue = residues[tuple(row["model"])][0]
            atoms = _atoms_by_name(residue, {name})
            valid = [a for a in _compatible_atoms(atoms, name, row["altloc"] or "") if a.occ > 0]
            if residue.name != component or len(valid) != 1:
                return None, "REVIEW_CONTACT_ATOMS"
            points[side].append(valid[0].pos.tolist())
    return points, None


def _apertures_from_original(reference, current):
    """Copy only the oxygen probes of an identical physical tip and partner.

    The model may carry different bases. Never reuse named contact distances
    under those changed identities. A reversed edge needs the reciprocal mate.
    """
    def anchors(f):
        return tuple(tuple(atom) for key in ("overhang", "first_pair", "second_pair") for atom in f[key])

    old = {anchors(f): f["end"] for f in reference["frames"]}
    labels = {f["end"]: old.get(anchors(f)) for f in current["frames"]}
    previous = {}
    for p in reference["pairs"]:
        if "image" not in p:
            continue
        a, b = p["ends"]
        previous[a, b] = p["openings"]
        if a != b:
            previous[b, a] = p["openings"][::-1]
    for pair in current["pairs"]:
        a, b = (labels[label] for label in pair["ends"])
        if (a, b) in previous:
            pair["parent_apertures"] = {"source_ends": [a, b], "openings": previous[a, b]}


def inspect_ends(structure, model, frame, sites, preview, catalog, reference):
    """Report all sequence-compatible two-base partners. No end pairing is chosen."""
    import gemmi

    linear = {tuple(r["target_linear"]): r for r in preview["sites"]}
    tracks = {tuple(r["old_track"]): r for r in preview["sites"]}
    declared, unknown = _end_assignments(preview, linear, tracks)
    seqs = preview["target_sequences"]
    ends, frames = [], []
    for end in declared:
        outer, inward = end.terminal_pair[1], end.inner_pair[1]
        if (outer.chain != inward.chain or outer.residue_number != inward.residue_number + 1
                or outer.residue_number != len(seqs[outer.chain])):
            unknown.append({"end_id": end.end_id,
                            "reason": "The two inward pairs do not locate a continuous opposite 3′ end."})
            continue
        ends.append(end)
        def authors(sequence):
            return [linear[_address(site)]["model"] for site in sequence]
        frames.append({"end": end.end_id, "overhang": authors(end.overhang_sites),
                       "first_pair": authors(end.terminal_pair), "second_pair": authors(end.inner_pair)})
    partners = {e.end_id: [] for e in ends}
    residues = _model_residues(model, gemmi)
    pairs = []
    for first, second in combinations_with_replacement(ends, 2):
        names = _named_contacts(first, second, seqs, catalog["effective_catalog"])
        if not names:
            continue
        left, right = first.end_id, second.end_id
        partners[left].append(right)
        if left != right:
            partners[right].append(left)
        row = {"ends": [left, right], "named_contacts": names}
        pairs.append(row)
        if frame["status"] != "CRYSTAL_FRAME":
            row["status"] = frame["status"]
            continue
        points, reason = _named_positions(names, linear, residues)
        if reason:
            row["status"] = reason
            continue
        # Minimize the combined distance on the whole two-base tip. The
        # reverse opening must use the inverse, even if another image ties.
        cell = structure.cell
        image = best_image(cell, structure.find_spacegroup(), *points)
        row.update(status="MEASURED_PARENT_ATOMS", image=image, openings=[
            _opening(first, second, linear, sites, cell, image["operator"]),
            _opening(second, first, linear, sites, cell, image["reciprocal"])])
    if unknown:
        status = "INCOMPLETE_END_FRAMES"
    elif frame["status"] != "CRYSTAL_FRAME":
        status = frame["status"]
    elif not all(partners.values()):
        status = "MISSING_PARTNERS"
    elif any(len(v) > 1 for v in partners.values()):
        status = "AMBIGUOUS_PARTNERS"
    elif any(p["status"] == "RESEQUENCE_BEFORE_CONTACTS" for p in pairs):
        status = "RESEQUENCE_BEFORE_CONTACTS"
    elif any("image" not in pair for pair in pairs):
        status = "REVIEW_CONTACT_ATOMS"
    elif any(len(pair["image"]["equally_close_images"]) > 1 for pair in pairs):
        status = "AMBIGUOUS_IMAGES"
    else:
        status = "MEASURED_PARENT_ATOMS"
    result = {"status": status, "unassessed_ends": unknown, "frames": frames, "partners": partners,
              "pairs": pairs, "contact_catalog_sha256": catalog["effective_catalog_sha256"]}
    if reference is not None:
        _apertures_from_original(reference, result)
    return result
