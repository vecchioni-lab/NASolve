"""Directed terminal tracks and physical, whole-base half-turns for sticky-end review."""
from __future__ import annotations

import math

from .cif_base_rotation_audit import rotate_group
from .fixed_track_register import _model_residues
from .junction_population_reference import _BACKBONE, _BASE_ATOMS
from .nick_catcher import _alt, _name
from .phosphate import _MAX_PO, _MIN_PO
from .topostitch_contacts import _angle, _planes
from .topostitch_coordinates import _CANONICAL


def label(key):
    return f"{key[0]}:{key[1]}{key[2]}"


def _atoms(residue):
    base = _CANONICAL.get(residue.name)
    if not base:
        raise ValueError("Only canonical DA, DC, DG and DT tips are supported")
    atoms = {_name(a): a for a in residue}
    allowed = _BACKBONE.union(_BASE_ATOMS[base].split())
    if (len(atoms) != len(residue) or set(atoms) - (allowed | {"OP3"})
            or (allowed - {"P", "OP1", "OP2"}) - atoms.keys()
            or any(_alt(a) or a.occ != 1 or a.element.name != k[0] for k, a in atoms.items())):
        raise ValueError(f"Need a complete, single, full-occupancy heavy-atom base and sugar at {residue}")
    return atoms


def directed_track(model, keys, gemmi):
    """Test actual strand direction from author order, chain boundaries and the P bridges."""
    if len(keys) < 2 or len(keys) != len(set(keys)):
        raise ValueError("Need at least two distinct paired sites per strand to establish polarity")
    residues = _model_residues(model, gemmi)
    if any(k not in residues for k in keys):
        raise ValueError("An assigned sticky site is absent from the input model")
    records = [residues[k] for k in keys]
    parts = {index[:2] for _, index in records}
    steps = [index[-1] for _, index in records]
    sense = steps[1]-steps[0]
    if len(parts) != 1 or abs(sense) != 1 or steps != [steps[0]+sense*i for i in range(len(keys))]:
        raise ValueError("A sticky track must be contiguous within one physical strand")
    ordinals = [i[-1] for _, i in residues.values() if i[:2] in parts]
    ends = []
    if min(steps) == min(ordinals):
        ends.append("5-prime")
    if max(steps) == max(ordinals):
        ends.append("3-prime")
    if not ends:
        raise ValueError("Internal sites cannot be assigned as a sticky end")
    ordered = [_atoms(r) for r, _ in records[::sense]]
    if any(("P" in a) != ("OP1" in a) or ("P" in a) != ("OP2" in a)
           or "OP3" in a and (i or "P" not in a) for i, a in enumerate(ordered)):
        raise ValueError("Incomplete phosphate or internal cap at a sticky track")
    spans = []
    for a, b in zip(ordered, ordered[1:]):
        if not {"P", "OP1", "OP2"} <= b.keys():
            raise ValueError("Missing joining phosphate in a sticky track")
        lengths = [o.pos.dist(b["P"].pos) for o in (a["O3'"], b["O5'"])]
        if not all(_MIN_PO <= d <= _MAX_PO for d in lengths):
            raise ValueError("Observed O3′–P–O5′ path disagrees with the declared strand")
        spans.append(lengths)
    return {"paired_order": list(map(label, keys)), "terminal_boundaries": ends,
            "direction": sense, "o3_p_and_p_o5_A_in_chemical_order": spans}


def _frame(residue):
    purine = residue.name in ("DA", "DG")
    return ("O4'", "C1'", "N9", "C4") if purine else ("O4'", "C1'", "N1", "C2")


def torsion(residue, key, gemmi):
    atoms = _atoms(residue)
    names = _frame(residue)
    positions = [atoms[n].pos for n in names]
    if any(abs(math.sin(gemmi.calculate_angle(*positions[i:i+3]))) < .01 for i in (0, 1)):
        raise ValueError("Degenerate glycosidic frame")
    value = math.degrees(gemmi.calculate_dihedral(*positions))
    if not math.isfinite(value) or not 1.15 < positions[1].dist(positions[2]) < 1.85:
        raise ValueError("Unresolved C1′ to base attachment")
    return {"site": label(key), "base": residue.name, "chi_atoms": list(names), "chi_deg": value,
            "chi_class": "anti" if abs(value) > 90 else "syn" if abs(value) < 90 else "boundary",
            "near_boundary": abs(abs(value)-90) <= 10}


def half_turn(residue, gemmi):
    """Rotate the complete named base about the C1′–N bond in the source ASU."""
    atoms = _atoms(residue)
    atoms_list = list(atoms)
    names = _BASE_ATOMS[_CANONICAL[residue.name]].split()
    anchor = _frame(residue)[2]
    scope = {"origin_index": atoms_list.index("C1'"), "attachment_index": atoms_list.index(anchor),
             "i_seqs": [atoms_list.index(n) for n in names]}
    result = rotate_group([a.pos.tolist() for a in atoms.values()], scope, math.pi)
    for name in names:
        if name != anchor:
            atoms[name].pos = gemmi.Position(*result[atoms_list.index(name)])


def geometry(st, left, right, op, gemmi):
    residues = _model_residues(st[0], gemmi)
    a, b = residues[left][0], residues[right][0]
    lhs, rhs = torsion(a, left, gemmi), torsion(b, right, gemmi)
    cell = st.cell

    def image(xyz):
        frac = cell.fractionalize(gemmi.Position(*xyz))
        return cell.orthogonalize(gemmi.Fractional(*op.apply_to_xyz(list(frac)))).tolist()

    first = {k: v.pos.tolist() for k, v in _atoms(a).items()}
    second = {k: v.pos.tolist() for k, v in _atoms(b).items()}
    pair = {a.name: first, b.name: {k: image(p) for k, p in second.items()}}
    data = {"left": lhs, "right": rhs, "planes": _planes(first, second, image),
            "c1_separation_A": math.dist(first["C1'"], image(second["C1'"]))}
    data["sugar_to_base_angles_deg"] = [
        _angle([first["C1'"], first[_frame(a)[2]], image(second["C1'"])]),
        _angle([image(second["C1'"]), image(second[_frame(b)[2]]), first["C1'"]]),
    ]
    if set(pair) == {"DA", "DT"}:
        purine, pyrimidine = pair["DA"], pair["DT"]
        wc, other = ["N6-O4", "N1-N3"], ["N7-N3", "N6-O2", "N6-N3"]
    elif set(pair) == {"DG", "DC"}:
        purine, pyrimidine = pair["DG"], pair["DC"]
        wc, other = ["O6-N4", "N1-N3", "N2-O2"], ["N7-N3", "N1-N4", "N2-N4"]
    else:
        return {**data, "wc_A": {}, "competing_A": {}}
    for key, names in (("wc_A", wc), ("competing_A", other)):
        data[key] = {s: math.dist(purine[p], pyrimidine[q]) for s in names for p, q in [s.split("-")]}
    # N6/N4 and imino N3/N1 are donors only under the usual protonation assumption.
    donors = ["N6-N3"] if a.name == "DA" or b.name == "DA" else ["N1-N4", "N2-N4"]
    data["donor_donor_A"] = {k: data["competing_A"][k] for k in donors}
    return data


def base_shorts(st, keys, gemmi):
    """Local nonbonded heavy atoms, including crystal neighbours and the same sugar."""
    st.setup_cell_images()
    search = gemmi.NeighborSearch(st, 2.2).populate(include_h=False)
    residues = _model_residues(st[0], gemmi)
    found = []
    for key in keys:
        residue, (ci, _, ri) = residues[key]
        base = _BASE_ATOMS[_CANONICAL[residue.name]].split()
        for name in base:
            if name == _frame(residue)[2]:
                continue  # glycosidic N stays on the rotation axis
            atom = residue[name][0]
            for mark in search.find_atoms(atom.pos, radius=2.2):
                other = mark.to_cra(st[0])
                if other.atom.occ <= 0:
                    continue
                mate = st.cell.find_nearest_pbc_image(atom.pos, other.atom.pos, mark.image_idx)
                if (mate.same_asu() and (ci, ri) == (mark.chain_idx, mark.residue_idx)
                        and _name(other.atom) in [*base, "C1'"]):
                    continue
                if mate.dist() < 2.2:
                    found.append({"atom": [label(key), name], "other": str(other),
                                  "image": mate.symmetry_code(), "distance_A": mate.dist()})
    return sorted(found, key=lambda row: row["distance_A"])
