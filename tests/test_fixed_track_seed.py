from hashlib import sha256
import json
from pathlib import Path

import pytest

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")

from nasolve.fixed_track_seed import build_register_seed, main
from nasolve.pre_mr_parts import _BASE_ATOMS, _required_atoms
from .test_fixed_track_register import triangle
from .test_phosphate_duplex import FRAMES


def complete_triangle(tmp_path, *, centre_start=1, source_centre_start=1, symmetric=False, as_cif=False,
                      terminal_phosphate=False):
    paths = triangle(tmp_path, centre_start=centre_start, source_centre_start=source_centre_start,
                     symmetric=symmetric, as_cif=as_cif, terminal_phosphate=terminal_phosphate)
    # Build a complete synthetic triangle inventory using measured standard DNA
    # monomers. All seven chains use the same contiguous six-site sugar trace.
    # Three independent measured sugar markers place each desired source base.
    model, ledger, sequence = paths
    structure = gemmi.read_structure(str(model))
    public = gemmi.read_structure(str(FRAMES / "C_G.pdb"))[0][0]
    reference = {}
    for r in public:
        if r.name[1:] in "ACGT" and r.name not in reference:
            reference[r.name] = {a.name: np.array(a.pos.tolist()) for a in r if a.element.name not in ("H", "D")}
    for j, chain in enumerate(structure[0]):
        for i, residue in enumerate(chain):
            old = {a.name for a in residue}
            while len(residue):
                del residue[0]
            measured = {a.name: np.array(a.pos.tolist()) for a in public[5+i] if a.element.name not in ("H", "D")}
            base = residue.name[1]
            donor = reference[residue.name]
            anchors = ["C1'", "O4'", "C2'"]
            p, q = (np.array([d[k] for k in anchors]) for d in (donor, measured))
            u, _, v = np.linalg.svd((p-p.mean(0)).T @ (q-q.mean(0)))
            rot = u @ np.diag([1,1,np.linalg.det(u @ v)]) @ v
            translation = np.array([j * 7, 0, 0]) + (.000231 if as_cif else 0)
            for name in sorted(_required_atoms(base, 2 if "P" in old else 1)):
                xyz = measured[name] if name not in _BASE_ATOMS[base].split() else (donor[name]-p.mean(0))@rot+q.mean(0)
                a = gemmi.Atom()
                a.name, a.element, a.b_iso, a.occ = name, gemmi.Element(name[0]), 20+i, .9
                a.pos = gemmi.Position(*(xyz + translation))
                residue.add_atom(a)
            if i == 0 and "P" in old:
                a = gemmi.Atom()
                a.name, a.element, a.b_iso, a.occ = "OP3", gemmi.Element("O"), 20, 1
                a.pos = gemmi.Position(*(np.array(public[4].find_atom("O3'", "*").pos.tolist()) + translation))
                residue.add_atom(a)
    if as_cif:
        structure.make_mmcif_document().write_file(str(model))
    else:
        structure.write_pdb(str(model))
    data = json.loads(ledger.read_bytes())
    data["model_sha256"] = sha256(model.read_bytes()).hexdigest()
    ledger.write_text(json.dumps(data))
    return paths


def atoms(model):
    return {(c.name, r.seqid.num, r.seqid.icode.strip(), a.name):
            (a.pos.tolist(), a.occ, a.b_iso, r.name)
            for c in gemmi.read_structure(str(model))[0] for r in c for a in r}


@pytest.mark.parametrize("symmetric,start,shift,as_cif", [
    (False,1,0,False), (False,3,0,True), (False,1,1,False), (True,5,1,False)])
def test_seven_strand_writer_resequences_fixed_sites_and_preserves_c1(tmp_path, symmetric, start, shift, as_cif):
    model, ledger, target = complete_triangle(tmp_path, centre_start=start, symmetric=symmetric, as_cif=as_cif)
    old = atoms(model)
    out = tmp_path / "product"
    result = build_register_seed(model, ledger, target, centre_start=start, rod_shift=shift, out=out)
    assert json.loads((out/"seed.json").read_bytes()) == result
    path = out/result["written_model"]["file_name"]
    assert path.suffix == (".cif" if as_cif else ".pdb")
    assert result["written_model"]["sha256"] == sha256(path.read_bytes()).hexdigest()
    new = atoms(path)
    assert result["status"] == "COORDINATE_SEED_FOR_GEOMETRY_REVIEW"
    assert len(result["sites"]) == 24 and len(result["written_joins"]) == 17
    for row in result["sites"]:
        c, i = row["target_linear"]
        host = tuple(row["source_model"])
        assert new[c,i,"","C1'"][0] == old[(*host,"C1'")][0]
        names = {name for cc,ii,_,name in new if (c,i) == (cc,ii)}
        assert names == _required_atoms(row["target_base"], i)
        assert all(new[c,i,"",name][1:] == (1.,40.,"D"+row["target_base"]) for name in names)
    assert all(1.2 < edge["O3_P_A"] < 2.1 for edge in result["written_joins"])
    assert all(edge["named_order_kept"] for edge in result["written_joins"])
    if shift == 0 and start == 1 or symmetric:
        assert result["new_bridges"] == []
        for row in result["sites"]:
            c,i = row["target_linear"]
            assert all(new[c,i,"",name][0] == old[(*row["source_model"],name)][0]
                       for name in _required_atoms(row["target_base"], i))
    elif shift == 0:
        bridge, = result["new_bridges"]
        assert bridge["target_edge"] == [["G",4],["G",5]]
        assert bridge["raw_existing_P_A"] is None
    else:
        assert result["changed_bases"] > 0 and len(result["new_bridges"]) > 0
        assert all(x["base_transfer"]["determinant"] == pytest.approx(1) for x in result["sites"] if x["base_transfer"])


def test_unsupported_chemistry_fails_without_touching_destination(tmp_path):
    paths = triangle(tmp_path)
    out = tmp_path / "absent"
    with pytest.raises(ValueError, match="inventory"):
        build_register_seed(*paths, centre_start=1, rod_shift=1, out=out)
    assert not out.exists()


def test_moved_terminal_phosphate_keeps_the_fourth_oxygen(tmp_path):
    paths = complete_triangle(tmp_path, terminal_phosphate=True)
    out = tmp_path / "phosphorylated"
    result = build_register_seed(*paths, centre_start=1, rod_shift=1, out=out)
    assert result["five_prime_sites"]["A"]["group"] == "P"
    q = atoms(out/result["written_model"]["file_name"])
    assert ("A",1,"","OP3") in q
    assert not any(n == "OP3" and (c,i) != ("A",1) for c,i,_,n in q)


def test_terminal_group_preserves_only_observed_named_oxygens(tmp_path):
    paths = complete_triangle(tmp_path, terminal_phosphate=True)
    model, ledger, _ = paths
    st = gemmi.read_structure(str(model))
    res = st[0][0][0]
    del res[next(i for i, a in enumerate(res) if a.name == "OP3")]
    st.write_pdb(str(model))
    d = json.loads(ledger.read_bytes())
    d["model_sha256"] = sha256(model.read_bytes()).hexdigest()
    ledger.write_text(json.dumps(d))
    out = tmp_path / "partial-terminal"
    r = build_register_seed(*paths, centre_start=1, rod_shift=1, out=out)
    assert r["terminal_phosphate_inventory"]["A"] == ["P", "OP1", "OP2"]
    q = atoms(out/r["written_model"]["file_name"])
    assert all(("A",1,"",name) in q for name in ("P","OP1","OP2"))
    assert not any(n == "OP3" for _,_,_,n in q)
    assert r["sites"][0]["terminal_phosphate_transfer"]["atom_names"] == ["P","OP1","OP2"]


def test_new_bridges_report_written_sugar_strain_and_each_base_replays_from_its_donor(tmp_path):
    paths = complete_triangle(tmp_path)
    out = tmp_path/"rethread"
    data = build_register_seed(*paths, centre_start=1, rod_shift=1, out=out)
    old, new = atoms(paths[0]), atoms(out/data["written_model"]["file_name"])
    for site in data["sites"]:
        transfer = site["base_transfer"]
        if transfer is None:
            continue
        donor = tuple(transfer["source_model"])
        c,i = site["target_linear"]
        host = tuple(site["source_model"])
        anchor = np.array(old[(*donor,"C1'")][0]); host_point = np.array(old[(*host,"C1'")][0])
        r = np.array(transfer["row_rotation"])
        assert r @ r.T == pytest.approx(np.eye(3))
        assert r.T @ r == pytest.approx(np.eye(3))
        for label in _BASE_ATOMS[site["target_base"]].split():
            predicted = (old[(*donor,label)][0] - anchor) @ r + host_point
            assert np.linalg.norm(new[c,i,"",label][0] - predicted) <= .00087
    assert data["max_new_attachment_change_A"] > 1
    for b in data["new_bridges"]:
        (a,i),(c,j) = b["target_edge"]
        for side,base,idx,u,v in (("C3_O3",a,i,"C3'","O3'"),("C5_O5",c,j,"C5'","O5'")):
            measured = np.linalg.norm(np.array(new[base,idx,"",u][0]) - new[base,idx,"",v][0])
            assert measured == pytest.approx(b["written_" + side + "_A"])
    old_hash = (out/"seed.json").read_bytes()
    args = [str(v) for v in paths] + ["--centre-start","1","--rod-shift","1","--out",str(out)]
    assert main(args) == 2
    assert (out/"seed.json").read_bytes() == old_hash


def test_source_explicit_fractional_transform_survives_register_seed(tmp_path):
    paths = complete_triangle(tmp_path)
    model, ledger, _ = paths
    st = gemmi.read_structure(str(model))
    rows = model.read_text().splitlines(keepends=True)
    scale = []
    for i in range(3):
        row = [1/st.cell.parameters[i] if i == j else 0 for j in range(3)]
        scale.append(f"SCALE{i + 1}    {row[0]:10.6f}{row[1]:10.6f}{row[2]:10.6f}     "
                     f"{(.2 if i == 1 else 0):10.5f}\n")
    for i, row in enumerate(rows):
        if row.startswith("CRYST1"):
            rows = rows[:i+1] + scale + [r for r in rows[i+1:] if not r.startswith("SCALE")]
            break
    model.write_text("".join(rows))
    d = json.loads(ledger.read_bytes()); d["model_sha256"] = sha256(model.read_bytes()).hexdigest()
    ledger.write_text(json.dumps(d))
    out = tmp_path/"frame"
    r = build_register_seed(*paths, centre_start=1, rod_shift=0, out=out)
    after = gemmi.read_structure(str(out/r["written_model"]["file_name"]))
    assert list(after.cell.frac.vec) == pytest.approx([0.,.2,0.])
