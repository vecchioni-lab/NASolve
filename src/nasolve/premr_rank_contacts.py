"""Measure nonbonded nucleotide contacts on an identity-mapped, written Phaser rank."""
import json

from .model_assessment import file_sha256


def rank_contacts(model, preview, ledger_path):
    """Use actual author coordinates, with covalent neighbours defined by physical strand order."""
    import gemmi
    import numpy as np
    from .fixed_track_register import _model_residues
    from .fixed_track_seed import _source_coordinates
    from .nick_catcher import _nucleic_acid, _read_model
    from .pre_mr_whole_geometry import close_contacts
    from .register_recovery_geometry import packing

    ledger = json.loads(ledger_path.read_bytes())
    model_sha = file_sha256(model)
    if (not preview.get("same_material_on_fixed_sites") or preview["rod_shift"] != 0
            or model_sha != ledger["model_sha256"] or model_sha != preview["sources"]["model"]["sha256"]
            or file_sha256(ledger_path) != preview["sources"]["ledger"]["sha256"]):
        raise ValueError("The written model and identity register must bind the same complete nucleotide inventory.")
    structure, selected = _read_model(model, preview["model_number"], gemmi)
    _, authors, coords, omitted = _source_coordinates(selected, preview, ledger, gemmi, np)
    residues = _model_residues(selected, gemmi)
    if len(authors) != len(residues) or set(authors.values()) != set(residues):
        raise ValueError("The identity register does not account for every nucleotide in the written model.")
    other = [(chain, residue) for chain in selected for residue in chain if not _nucleic_acid(residue, gemmi)]
    omitted["non_nucleotide_residues_omitted"] = [
        [c.name, r.seqid.num, r.seqid.icode.strip(), r.name] for c, r in other]
    omitted["non_nucleotide_occupied_heavy_atoms"] = sum(
        1 for _, r in other for atom in r if atom.occ > 0 and atom.element.name not in {"H", "D", "T"})
    omitted["zero_occupancy_atoms"] = sum(1 for c in selected for r in c for atom in r if atom.occ == 0)
    rows = sorted(preview["sites"], key=lambda r: tuple(r["target_linear"]))
    intended = {(chain, pos) for chain, seq in preview["target_sequences"].items() for pos in range(1, len(seq)+1)}
    rods = {}
    mapping = []
    atom_authors = {}
    keys = []
    xyz = []
    for row in rows:
        site = tuple(row["target_linear"])
        d = tuple(row["source_drawing"])
        if (site in rods or row["target_drawing"] != row["source_drawing"] or row["target_track"] != row["old_track"]
                or row["model"] != list(authors[d])):
            raise ValueError("The physical site, residue order or rod changes within the stated identity mapping.")
        rods[site] = row["old_track"][0]
        mapping.append({"physical": list(site), "source_drawing": list(d), "author": list(authors[d]), "rod": rods[site]})
        for atom, point in coords[d].items():
            key = (*site, atom)
            keys.append(key)
            xyz.append(point)
            atom_authors[key] = [*authors[d], atom]
    if set(rods) != intended or len(authors) != len(rows):
        raise ValueError("The physical atom correspondence does not cover the complete ordered target.")
    xyz = np.asarray(xyz)
    internal = close_contacts(keys, xyz, rods, cutoff=2.2)
    for pair in internal:
        pair["author_atoms"] = [atom_authors[tuple(k)] for k in pair["atoms"]]
    group = structure.find_spacegroup()
    result = {"model_sha256": model_sha, "model_number": selected.num, "nucleotide_residues": len(mapping),
              "occupied_nucleotide_heavy_atoms": len(keys), "omitted": omitted, "cutoff_A": 2.2,
              "site_mapping": mapping, "asymmetric_unit": internal, "asu_count": len(internal),
              "internal_scope": "interresidue heavy atoms, excluding direct and two-bond covalent neighbours",
              "periodic_scope": "directed nucleotide-atom contacts to every eligible nonidentity crystal image",
              "periodic_directed": None, "periodic_directed_count": None,
              "frame": {"cell": list(structure.cell.parameters), "space_group": group.xhm() if group else None}}
    if not structure.cell.is_crystal() or group is None:
        return {**result, "status": "PARTIAL", "action": "REVIEW_RANK_ATOM_COVERAGE",
                "reason": "The written model lacks a usable crystal cell or assigned space group for periodic contacts."}
    periodic = packing(structure, keys, xyz)
    for hit in periodic:
        for side in ("source", "target"):
            hit[side + "_author"] = atom_authors[tuple(hit[side])]
            hit[side] = list(hit[side])
    result.update(periodic_directed=periodic, periodic_directed_count=len(periodic))
    if internal or periodic:
        action = "REVIEW_SHORT_CONTACTS"
    elif omitted["non_nucleotide_residues_omitted"]:
        action = "REVIEW_RANK_ATOM_COVERAGE"
        result["reason"] = "Non-nucleotide residues lie outside the nucleotide contact calculation."
    else:
        action = "CONTACT_SCREEN_CLEAR"
    return {**result, "status": "NUCLEOTIDES_MEASURED", "action": action}
