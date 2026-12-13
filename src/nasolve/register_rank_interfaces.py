"""Measure complementary two-base ends of one placed molecule in its crystal."""
from __future__ import annotations

from itertools import combinations_with_replacement, product
from pathlib import Path

import numpy as np

from .fixed_track_junctions import _end_assignments
from .model_assessment import file_sha256
from .register_recovery import _read, prepare
from .register_refinement_policy import _artifact
from .topostitch_contacts import _canonical_catalog


def _in_image(cell, operator, coordinates):
    import gemmi
    fractional = [cell.fractionalize(gemmi.Position(*xyz)) for xyz in coordinates]
    return np.asarray([cell.orthogonalize(gemmi.Fractional(*operator.apply_to_xyz(f.tolist()))).tolist()
                       for f in fractional])


def _measure(left, right):
    distances = np.linalg.norm(left - right, axis=1)
    return {"distances_A": distances.tolist(), "span_A": [float(min(distances)), float(max(distances))],
            "rms_A": float(np.sqrt(np.mean(distances ** 2)))}


def best_image(cell, group, left, right):
    """Minimize all named contact distances together, using one proper external image."""
    import gemmi
    left, right = np.asarray(left, dtype=float), np.asarray(right, dtype=float)
    if (left.shape != right.shape or left.ndim != 2 or left.shape[1] != 3 or not len(left)
            or not np.isfinite(left).all() or not np.isfinite(right).all() or not cell.is_crystal()):
        raise ValueError("Whole-end crystal contact measurement needs two finite (N,3) arrays and a cell")
    lattice = np.asarray(cell.orth.mat)
    inverse_row_norms = np.linalg.norm(np.asarray(cell.frac.mat), axis=1)
    candidates = []
    for op in group.operations():
        if op.det_rot() <= 0:
            continue
        transformed = _in_image(cell, op, right)
        # The squared contact RMS is a constant plus the squared distance from
        # the mean difference vector to one lattice point. Bound every lattice
        # integer that could improve a trial, including in a nonorthogonal cell.
        centre = (left - transformed).mean(axis=0)
        fractional = np.asarray(cell.fractionalize(gemmi.Position(*centre)).tolist())
        rounded = np.rint(fractional).astype(int)
        identity = op.triplet() == "x,y,z"
        if identity and not np.any(rounded):
            units = np.concatenate([np.eye(3, dtype=int), -np.eye(3, dtype=int)])
            radius = min(np.linalg.norm(centre - lattice @ unit) for unit in units)
        else:
            radius = np.linalg.norm(centre - lattice @ rounded)
        extent = radius * inverse_row_norms + 1e-8
        low, high = np.ceil(fractional - extent).astype(int), np.floor(fractional + extent).astype(int)
        for shift in product(*(range(a, b + 1) for a, b in zip(low, high))):
            if identity and not any(shift):
                continue
            if np.linalg.norm(centre - lattice @ shift) > radius + 1e-8:
                continue
            image = op.translated([int(i) * op.DEN for i in shift])
            candidates.append(dict(_measure(left, transformed + lattice @ shift),
                                   operator=image.triplet(), reciprocal=image.inverse().triplet()))
    if not candidates:
        raise ValueError("No proper external crystal image was available for the terminal contacts")
    smallest = min(row["rms_A"] for row in candidates)
    tied = sorted((row for row in candidates if row["rms_A"] <= smallest + 1e-8), key=lambda row: row["operator"])
    return dict(tied[0], equally_close_images=[row["operator"] for row in tied])


def _named_contacts(first, partner, sequences, catalog):
    contacts = []
    for left, right in zip(first.overhang_sites, reversed(partner.overhang_sites), strict=True):
        a = sequences[left.chain][left.residue_number - 1]
        b = sequences[right.chain][right.residue_number - 1]
        family = {"AT": "AT", "TA": "AT", "GC": "GC", "CG": "GC"}.get(a + b)
        if not family:
            return []
        for one, two, _, _ in catalog["recipes"][family]["bonds"]:
            roles = dict(role.split(".") for role in (one, two))
            contacts.append([[left.chain, left.residue_number, "D" + a, catalog["atom_roles"]["D" + a][roles[a]]],
                             [right.chain, right.residue_number, "D" + b, catalog["atom_roles"]["D" + b][roles[b]]]])
    return contacts


def _positions(atom_rows, contacts):
    return [np.asarray([atom_rows[c, n, "", component, atom, ""][2] for c, n, component, atom in ends])
            for ends in zip(*contacts)]


def inspect_interfaces(construction, start, writer):
    """Keep register, contacts, crystal frame and three-dimensional positions auditable."""
    import gemmi
    from .register_rank_refinement import _atoms

    construction = Path(construction).resolve()
    receipt = prepare(construction, unchanged_rank=True)
    if file_sha256(start) != receipt["seed_model_sha256"]:
        raise ValueError("The supplied register does not generate this rank's B40 start")
    record = _read(construction)
    preview = _read(_artifact(construction.parent, record, "identity_preview"))
    by_linear = {tuple(site["target_linear"]): site for site in preview["sites"]}
    by_track = {tuple(site["old_track"]): site for site in preview["sites"]}
    ends, unknown = _end_assignments(preview, by_linear, by_track)
    catalog = _canonical_catalog()
    start_structure, start_atoms = _atoms(start)
    final_structure, final_atoms = _atoms(writer)
    group = start_structure.find_spacegroup()
    final_group = final_structure.find_spacegroup()
    if (not group or not final_group or group.operations() != final_group.operations()
            or not start_structure.cell.is_similar(final_structure.cell, 1e-4, .02)
            or start_atoms.keys() != final_atoms.keys()):
        raise ValueError("Written contacts require the same placed atoms and indexed crystal frame")
    pairs = []
    partners = {end.end_id: [] for end in ends}
    for first, partner in combinations_with_replacement(ends, 2):
        contacts = _named_contacts(first, partner, preview["target_sequences"], catalog["effective_catalog"])
        if not contacts:
            continue
        name, mate = first.end_id, partner.end_id
        partners[name].append(mate)
        if name != mate:
            partners[mate].append(name)
        before = best_image(start_structure.cell, group, *_positions(start_atoms, contacts))
        final_left, final_right = _positions(final_atoms, contacts)
        after = best_image(final_structure.cell, group, final_left, final_right)
        transported = _in_image(final_structure.cell, gemmi.Op(before["operator"]), final_right)
        pairs.append({"ends": [name, mate], "named_contacts": contacts, "start": before, "written": after,
                      "written_in_start_image": dict(_measure(final_left, transported), operator=before["operator"])})
    return {"schema": "nasolve.register-rank-terminal-interfaces/1",
            "construction_sha256": file_sha256(construction), "start_sha256": file_sha256(start),
            "written_sha256": file_sha256(writer), "space_group": group.xhm(),
            "contact_catalog_sha256": catalog["effective_catalog_sha256"],
            "method": "All named canonical contacts of both 5′ overhang bases share one proper external crystal image.",
            "unassessed_ends": unknown, "sequence_compatible_partners": partners, "pairs": pairs}
