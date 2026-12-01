"""The chemistry source chooses the departing atom; the numerical source owns the forces."""
from hashlib import sha256
from itertools import combinations
from math import dist
from pathlib import Path

import pytest

from nasolve.cif_internal_phosphorothioate import prepare_internal_phosphorothioate
from nasolve.cif_linked_preparation import _prune, _render, atom_rows, component_values, hydrogen_neighbors
from nasolve.cif_stereochemistry_audit import _coordinates, _volume

PUBLIC_DG = Path(__file__).parent / "fixtures" / "public_ccd" / "DG.cif"
CODE = "XPS"


def sources(tmp_path, leave="OP3", sulfur="S2P"):
    """A fictional deoxy nucleotide with the two observed naming conventions."""
    source = component_values(PUBLIC_DG, "DG")
    rename = {"OP1": sulfur, "OP2": "OP1", "OP3": leave}
    for key, col in source.items():
        if "atom_id" in key:
            source[key] = [rename.get(n, n) for n in col]
        elif key.endswith((".comp_id", ".three_letter_code")) or key == "_chem_comp.id":
            source[key] = [CODE] * len(col)
    i = source["_chem_comp_atom.atom_id"].index(sulfur)
    source["_chem_comp_atom.type_symbol"][i] = "S"
    source["_chem_comp.name"] = ["Synthetic thionophosphate geometry fixture"]
    src = tmp_path / "chemical.cif"
    src.write_text(_render(source, CODE))

    reference = _prune(source, {hydrogen_neighbors(source, n)[0] for n in ("OP1", leave)}, outgoing=False)
    xyz = _coordinates({key.lower(): value for key, value in reference.items()}, source=True)[1]
    atoms = atom_rows(reference)
    ids = list(atoms)
    v = {"_chem_comp.id": [CODE], "_chem_comp.three_letter_code": [CODE],
         "_chem_comp.name": ["Numerical control"], "_chem_comp.group": ["NON-POLYMER"]}
    for tag in ("comp_id", "atom_id", "type_symbol", "charge"):
        v["_chem_comp_atom."+tag] = [atoms[n][tag] for n in ids]
    v["_chem_comp_atom.charge"] = ["-1" if n in (leave, "OP1") else atoms[n]["charge"] for n in ids]
    v["_chem_comp_atom.type_energy"] = [atoms[n]["type_symbol"] for n in ids]
    for axis, name in enumerate("xyz"):
        v["_chem_comp_atom."+name] = [str(xyz[n][axis]) for n in ids]
    for tag in ("comp_id", "atom_id_1", "atom_id_2", "value_order"):
        v["_chem_comp_bond."+tag] = reference["_chem_comp_bond."+tag]
    bonds = list(zip(v["_chem_comp_bond.atom_id_1"], v["_chem_comp_bond.atom_id_2"]))
    v["_chem_comp_bond.value_dist"] = [
        "1.949" if set(pair) == {"P",sulfur} else "1.497" if set(pair) == {"P","OP1"}
        else str(dist(*(xyz[a] for a in pair))) for pair in bonds]
    v["_chem_comp_bond.value_dist_esd"] = ["0.0143" if set(pair) == {"P","OP1"} else "0.020" for pair in bonds]
    angles = [(a,"P",b) for a,b in combinations(("OP1", leave, sulfur, "O5'"), 2)]
    for j in range(3):
        v["_chem_comp_angle.atom_id_"+str(j+1)] = [q[j] for q in angles]
    for tag, value in (("comp_id",CODE),("value_angle","109.5"),("value_angle_esd","2.5")):
        v["_chem_comp_angle."+tag] = [value]*len(angles)
    chirs = [("P",sulfur,"O5'","OP1"),("C1'","O4'","C2'","N9"),
             ("C3'","C2'","C4'","O3'"),("C4'","C3'","O4'","C5'")]
    for j,tag in enumerate(("atom_id_centre","atom_id_1","atom_id_2","atom_id_3")):
        v["_chem_comp_chir."+tag] = [q[j] for q in chirs]
    v["_chem_comp_chir.comp_id"] = [CODE]*4
    v["_chem_comp_chir.id"] = ["s"+str(i) for i in range(4)]
    v["_chem_comp_chir.volume_sign"] = [
        "both" if n=="P" else "positive" if _volume(xyz,n,neighbors)>0 else "negative"
        for n,*neighbors in chirs]
    v["_pdbx_chem_comp_descriptor.comp_id"] = [CODE]
    v["_pdbx_chem_comp_descriptor.type"] = ["SMILES"]
    v["_pdbx_chem_comp_descriptor.descriptor"] = ["isolated-source-only"]
    num = tmp_path / "reference.cif"
    num.write_text(_render(v, CODE))
    return src,num


@pytest.mark.parametrize("leave,sulfur", [("OP3","S2P"),("OP2","SP")])
def test_internal_component_uses_source_names_and_reference_widths(tmp_path, leave, sulfur):
    src,num=sources(tmp_path,leave,sulfur)
    snapshots=[p.read_bytes() for p in (src,num)]
    result=prepare_internal_phosphorothioate(src,num,CODE)
    assert result["status"]=="PREPARED",result
    assert result["roles"]=={"phosphorus":"P","sulfur":sulfur,"retained_oxygen":"OP1","leaving_oxygen":leave,
                             "carbon_linked_oxygen":"O5'"}
    assert result["formal_charge"]==-1 and result["automatic_adoption"] is False
    assert result["native_qualification"]=="NOT_RUN" and len(result["retained_phosphate_terms"])==6
    dest=tmp_path/"internal.cif"
    written=prepare_internal_phosphorothioate(src,num,CODE,output=dest)
    assert written["output_sha256"]==sha256(dest.read_bytes()).hexdigest()==result["output_sha256"]
    assert dest.read_text()==result["cif_text"] and "cif_text" not in written
    v=component_values(dest,CODE);names=atom_rows(v)
    assert leave not in names and sulfur in names and "OP1" in names
    assert not hydrogen_neighbors(v,"O3'") and names["O3'"]["type_energy"]=="OC2"
    assert set(v["_chem_comp_chir.atom_id_centre"])=={"C1'","C3'","C4'"}
    assert "isolated-source-only" not in result["cif_text"]
    keep,=[r for r in result["retained_phosphate_terms"] if r["kind"]=="bond" and "retained_oxygen" in r["roles"]]
    assert (keep["target"],keep["sigma"])==(1.497,0.0143)
    with pytest.raises(FileExistsError):
        prepare_internal_phosphorothioate(src,num,CODE,output=dest)
    assert snapshots==[p.read_bytes() for p in (src,num)]


@pytest.mark.parametrize("mistake", ["leaving_flags","sulfur_valence","sugar_sign","sugar_label","p_sign",
                                     "duplicate_P_angle","invalid_width","retained_charge","wrong_component","base_bond",
                                     "unbonded_sugar_torsion","flat_sugar_plane","partial_charge"])
def test_ambiguous_or_contradictory_sources_remain_review(tmp_path,mistake):
    src,num=sources(tmp_path)
    path=src if mistake in ("leaving_flags","sugar_label") else num
    v=component_values(path,CODE)
    ids=v["_chem_comp_atom.atom_id"]
    if mistake=="leaving_flags":
        v["_chem_comp_atom.pdbx_leaving_atom_flag"][ids.index("OP1")]="Y"
    elif mistake=="sugar_label":
        v["_chem_comp_atom.pdbx_stereo_config"][ids.index("C3'")]="R"
    elif mistake=="sulfur_valence":
        i=next(i for i,(a,b) in enumerate(zip(v["_chem_comp_bond.atom_id_1"],v["_chem_comp_bond.atom_id_2"])) if {a,b}=={"P","S2P"})
        v["_chem_comp_bond.value_order"][i]="SING"
    elif mistake in ("sugar_sign","p_sign"):
        center="P" if mistake=="p_sign" else "C3'"
        i=v["_chem_comp_chir.atom_id_centre"].index(center)
        sign=v["_chem_comp_chir.volume_sign"][i]
        v["_chem_comp_chir.volume_sign"][i]="negative" if sign=="positive" else "positive"
    elif mistake=="duplicate_P_angle":
        for field,col in v.items():
            if field.startswith("_chem_comp_angle."):
                col.append(col[1])
    elif mistake=="invalid_width":
        v["_chem_comp_angle.value_angle_esd"][1]="nan"
    elif mistake=="retained_charge":
        v["_chem_comp_atom.charge"][ids.index("OP1")]="0"
    elif mistake=="base_bond":
        i=next(i for i,(a,b) in enumerate(zip(v["_chem_comp_bond.atom_id_1"],v["_chem_comp_bond.atom_id_2"])) if {a,b}=={"C6","O6"})
        v["_chem_comp_bond.value_order"][i]="SING"
    elif mistake=="unbonded_sugar_torsion":
        for tag,value in {"comp_id":CODE,"id":"C2e-nyu0","atom_id_1":"C4'","atom_id_2":"O4'",
                          "atom_id_3":"C1'","atom_id_4":"C2","value_angle":"18","value_angle_esd":"4","period":"1"}.items():
            v["_chem_comp_tor."+tag]=[value]
    elif mistake=="flat_sugar_plane":
        atoms=["C4'","O4'","C3'","C5'"]
        for tag,col in {"comp_id":[CODE]*4,"plane_id":["flat"]*4,"atom_id":atoms,"dist_esd":["0.01"]*4}.items():
            v["_chem_comp_plane_atom."+tag]=col
    elif mistake=="partial_charge":
        v["_chem_comp_atom.partial_charge"]=["0.1"]*len(ids)
    if mistake=="wrong_component":
        for field,col in v.items():
            if field=="_chem_comp.id" or field.endswith((".comp_id",".three_letter_code")):
                v[field]=["BAD"]*len(col)
        path.write_text(_render(v,"BAD"))
    else:
        path.write_text(_render(v,CODE))
    dest=tmp_path/"declined.cif"
    report=prepare_internal_phosphorothioate(src,num,CODE,output=dest)
    assert report["status"]=="REVIEW" and report["review_reasons"]
    assert "output_sha256" not in report and not dest.exists()


def test_matching_thioacid_sources_need_their_own_chemistry(tmp_path):
    source, reference = sources(tmp_path)
    for path in (source, reference):
        values = component_values(path, CODE)
        one, two = (values["_chem_comp_bond.atom_id_" + str(n)] for n in (1, 2))
        orders = values["_chem_comp_bond.value_order"]
        for i, pair in enumerate(zip(one, two)):
            if set(pair) == {"P", "S2P"}:
                orders[i] = "SING"
            if set(pair) == {"P", "OP1"}:
                orders[i] = "DOUB"
        if path == source:
            hydrogen, = hydrogen_neighbors(values, "OP1")
            i = next(i for i, pair in enumerate(zip(one, two)) if set(pair) == {"OP1", hydrogen})
            (one if one[i] == "OP1" else two)[i] = "S2P"
        else:
            ids = values["_chem_comp_atom.atom_id"]
            values["_chem_comp_atom.charge"][ids.index("OP1")] = "0"
            oxygen_h, = hydrogen_neighbors(values, "O3'")
            i = ids.index(oxygen_h)
            for field, col in values.items():
                if field.startswith("_chem_comp_atom."):
                    col.append("HSP" if field.endswith(".atom_id") else col[i])
            for field, new in {"atom_id_1": "S2P", "atom_id_2": "HSP", "comp_id": CODE, "value_order": "SING",
                               "value_dist": "1.34", "value_dist_esd": "0.02"}.items():
                values["_chem_comp_bond."+field].append(new)
        path.write_text(_render(values, CODE))
    report = prepare_internal_phosphorothioate(source, reference, CODE)
    assert report["status"] == "REVIEW" and "double-bonded sulfur" in report["review_reasons"][0]


def test_same_inputs_under_new_parent_render_identically(tmp_path):
    first = tmp_path/"first"
    first.mkdir()
    source, reference = sources(first)
    original = prepare_internal_phosphorothioate(source, reference, CODE)
    moved = tmp_path/"moved"
    first.rename(moved)
    assert not first.exists()
    assert prepare_internal_phosphorothioate(moved/source.name, moved/reference.name, CODE) == original


def test_phosphate_atom_names_and_reference_ambiguity(tmp_path):
    source, reference = sources(tmp_path)
    names = {"P": "PX", "OP1": "KEEP", "OP3": "TIP", "S2P": "SUL"}
    for path in (source, reference):
        values = component_values(path, CODE)
        for key, column in values.items():
            if "atom_id" in key:
                values[key] = [names.get(atom, atom) for atom in column]
        path.write_text(_render(values, CODE))
    report = prepare_internal_phosphorothioate(source, reference, CODE)
    assert report["status"] == "PREPARED" and report["roles"]["phosphorus"] == "PX"
    assert report["removed_atoms"][0] == "TIP"
    values = component_values(reference, CODE)
    values["_chem_comp_atom.pdbx_leaving_atom_flag"] = [
        "Y" if name == "KEEP" else "N" for name in values["_chem_comp_atom.atom_id"]]
    reference.write_text(_render(values, CODE))
    report = prepare_internal_phosphorothioate(source, reference, CODE)
    assert report["status"] == "REVIEW" and "leaving-atom roles" in report["review_reasons"][0]
