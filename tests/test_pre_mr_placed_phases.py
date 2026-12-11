"""Model phases in the supplied indexed crystal frame, with original Free R rows withheld."""
import cmath
from hashlib import sha256
import json
import math

import pytest

from nasolve.cli import main

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")


def inputs(tmp_path, group="P 1", z=3.75):
    cell = gemmi.UnitCell(20, 24, 30, 90, 90, 90)
    mtz = gemmi.Mtz(with_base=True)
    mtz.spacegroup = gemmi.find_spacegroup_by_name(group)
    mtz.set_cell_for_all(cell)
    data = mtz.add_dataset("measured")
    for label, kind in (("Fo", "F"), ("sFo", "Q"), ("original", "I"), ("PHImock", "P")):
        mtz.add_column(label, kind, data.id)
    mtz.set_data(np.array([(1, 0, 0, 12, 1, 2, 55), (0, -1, 0, 14, 1.2, 1, 55),
                           (0, 0, 1, 16, 1.1, 3, 55), (1, 1, 1, 20, 1.3, 0, 55)], dtype="float32"))
    observations = tmp_path / "data.mtz"
    mtz.write_to_file(str(observations))
    model = tmp_path / "position.pdb"
    model.write_text(f"CRYST1   20.000   24.000   30.000  90.00  90.00  90.00 {group:<11}\n"
                     f"ATOM      1  P    DA A   1       5.000   4.000{z:8.3f}  0.70 25.00           P  \nEND\n")
    return model, observations


def phase(model, observations, out):
    return main(["premr", "placed-phases", "--asu-model", str(model), "--observed-mtz", str(observations),
                 "--amplitudes", "Fo", "sFo", "--free-label", "original", "--test-flag-value", "0", "--out", str(out)])


def test_known_atom_phase_uses_written_hkl_and_original_work_only(tmp_path):
    model, observed = inputs(tmp_path)
    original = model.read_bytes()
    out = tmp_path / "maps"
    assert phase(model, observed, out) == 0
    assert model.read_bytes() == original
    record = json.loads((out / "phases.json").read_bytes())
    assert record["model_sha256"] == sha256(original).hexdigest()
    assert record["work_selection"]["withheld"] == 1
    product = out / record["coefficients"]["file"]
    assert sha256(product.read_bytes()).hexdigest() == record["coefficients"]["sha256"]
    mtz = gemmi.read_mtz_file(str(product))
    assert mtz.column_labels() == ["H", "K", "L", "FWORK", "SIGFWORK", "FCMODEL", "PHIMODEL"]
    assert [tuple(h) for h in mtz.array[:, :3]] == [(1, 0, 0), (0, -1, 0), (0, 0, 1)]
    assert list(mtz.array[:, 3]) == [12, 14, 16]
    for h, k, l, _, _, magnitude, phase_deg in mtz.array:
        hkl = list(map(int, (h, k, l)))
        stol2 = mtz.cell.calculate_1_d2(hkl) / 4
        f0 = gemmi.Element("P").it92.calculate_sf(stol2)
        expected = .7 * f0 * math.exp(-25 * stol2) * cmath.exp(2j * math.pi * (h / 4 + k / 6 + l / 8))
        assert abs(magnitude * cmath.exp(1j * math.radians(phase_deg)) - expected) < 2e-5
    assert np.isfinite(np.asarray(mtz.transform_f_phi_to_map("FWORK", "PHIMODEL", sample_rate=3))).all()
    assert phase(model, observed, out) == 2


def test_screw_symmetry_and_systematic_absence_are_explicit(tmp_path):
    model, observed = inputs(tmp_path, "P 1 21 1")
    out = tmp_path / "maps"
    assert phase(model, observed, out) == 0
    result = json.loads((out / "phases.json").read_bytes())
    assert result["coefficients"]["systematic_absences"] == 1
    mtz = gemmi.read_mtz_file(str(out / result["coefficients"]["file"]))
    by_hkl = {tuple(row[:3]): row for row in mtz.array}
    assert math.isnan(by_hkl[0, -1, 0][-1])
    # The real screw mate is (-x, y+1/2, -z). For 001 the imaginary terms cancel.
    assert abs(by_hkl[0, 0, 1][-1]) < 1e-5
    # The 100 amplitudes cancel for atoms at x=1/4 and -1/4.
    assert math.isnan(by_hkl[1, 0, 0][-1])
    assert result["coefficients"]["numerically_zero_factors"] == 1


def test_anisotropic_scatterer_retains_its_direction_dependent_attenuation(tmp_path):
    model, observed = inputs(tmp_path)
    structure = gemmi.read_structure(str(model))
    atom = structure[0][0][0][0]
    atom.aniso = gemmi.SMat33f(.62, .38, .26, .07, .02, .03)
    structure.write_pdb(str(model))
    out = tmp_path / "anisotropic"
    assert phase(model, observed, out) == 0
    mtz = gemmi.read_mtz_file(str(out / "working-phases.mtz"))
    matrix = np.array([[.62, .07, .02], [.07, .38, .03], [.02, .03, .26]])
    for h, k, l, _, _, amplitude, _ in mtz.array:
        reciprocal = np.asarray([h/20, k/24, l/30])
        attenuation = math.exp(-2 * math.pi**2 * reciprocal @ matrix @ reciprocal)
        f0 = gemmi.Element("P").it92.calculate_sf(reciprocal @ reciprocal / 4)
        assert amplitude == pytest.approx(.7 * f0 * attenuation, rel=2e-6)


def test_expanded_symmetry_mate_would_count_the_same_scattering_twice(tmp_path):
    model, data = inputs(tmp_path, "P 1 2 1")
    header, atom, _ = model.read_text().splitlines()
    mate = atom[:21] + "B" + atom[22:30] + f"{15.:8.3f}{4.:8.3f}{26.25:8.3f}" + atom[54:]
    model.write_text("\n".join((header, atom, "TER", mate, "END", "")))
    assert phase(model, data, tmp_path / "twice") == 2
    assert not (tmp_path / "twice").exists()


def test_whole_unit_translation_cannot_duplicate_the_asu(tmp_path):
    model, observed = inputs(tmp_path)
    header, atom, _ = model.read_text().splitlines()
    mate = atom[:21] + "B" + atom[22:30] + f"{25.:8.3f}" + atom[38:]
    model.write_text("\n".join((header, atom, "TER", mate, "END", "")))
    assert phase(model, observed, tmp_path / "expanded") == 2
    assert not (tmp_path / "expanded").exists()


@pytest.mark.parametrize("issue", ["cell", "group", "two-models", "missing-crystal", "occupancy", "special-position"])
def test_unknown_or_incompatible_placement_leaves_no_map(tmp_path, issue):
    model, observed = inputs(tmp_path, group="P 1 2 1" if issue == "special-position" else "P 1")
    raw = model.read_text()
    if issue == "cell":
        raw = raw.replace(" 20.000 ", " 21.000 ", 1)
    elif issue == "group":
        raw = raw.replace("P 1        ", "P 21 21 21 ")
    elif issue == "two-models":
        row = raw.splitlines()[1]
        raw = raw.splitlines()[0] + "\nMODEL        1\n" + row + "\nENDMDL\nMODEL        2\n" + row + "\nENDMDL\n"
    elif issue == "missing-crystal":
        raw = raw.split("\n", 1)[1]
    elif issue == "occupancy":
        raw = raw.replace("  0.70", "  1.70")
    else:
        raw = raw.replace("   5.000   4.000   3.750", "   0.000   4.000   0.000")
    model.write_text(raw)
    assert phase(model, observed, tmp_path / "bad") == 2
    assert not (tmp_path / "bad").exists()


def cif_model(tmp_path, group="P 1"):
    pdb, observed = inputs(tmp_path, group)
    doc = gemmi.read_structure(str(pdb)).make_mmcif_document()
    return doc, doc.sole_block(), tmp_path / "placed.cif", observed


def test_mmcif_uses_written_model_scattering_and_original_work(tmp_path):
    pdb, observed = inputs(tmp_path)
    structure = gemmi.read_structure(str(pdb))
    atom = structure[0][0][0][0]
    atom.aniso = gemmi.SMat33f(.62, .38, .26, .07, .02, .03)
    doc = structure.make_mmcif_document()
    block = doc.sole_block()
    block.find_values("_atom_site.occupancy")[0] = "0.666666666667"
    block.find_values("_atom_site.Cartn_x")[0] = "5.000417"
    model = tmp_path / "partial.cif"
    doc.write_file(str(model))
    before = model.read_bytes()
    out = tmp_path / "work"
    assert phase(model, observed, out) == 0
    info = json.loads((out / "phases.json").read_bytes())
    assert info["model_sha256"] == sha256(before).hexdigest()
    assert model.read_bytes() == before
    assert info["work_selection"]["withheld"] == 1
    mtz = gemmi.read_mtz_file(str(out / "working-phases.mtz"))
    assert list(map(tuple, mtz.make_miller_array())) == [(1, 0, 0), (0, -1, 0), (0, 0, 1)]
    assert list(mtz.column_with_label("FWORK").array) == [12, 14, 16]
    matrix = atom.aniso.as_mat33().tolist()
    for h, k, l, _, _, amplitude, angle in mtz.array:
        q = np.array([h / 20, k / 24, l / 30])
        value = gemmi.Element("P").it92.calculate_sf(q @ q / 4)
        value *= (2 / 3) * math.exp(-2 * math.pi**2 * q @ matrix @ q)
        expected = value * cmath.exp(2j * math.pi * q @ [5.000417, 4, 3.75])
        assert abs(amplitude * cmath.exp(1j * math.radians(angle)) - expected) < 2e-5


def test_mmcif_and_pdb_give_identical_coefficients_for_same_scatterers(tmp_path):
    doc, _, model, observed = cif_model(tmp_path, "P 1 21 1")
    doc.write_file(str(model))
    for path in (tmp_path / "position.pdb", model):
        assert phase(path, observed, tmp_path / path.suffix[1:]) == 0
    assert (tmp_path / "pdb/working-phases.mtz").read_bytes() == (tmp_path / "cif/working-phases.mtz").read_bytes()


@pytest.mark.parametrize("issue", ["second-block", "second-model", "missing-cell", "conflicting-group",
                                   "wrong-setting", "wrong-symops", "partial-scale", "shifted-scale",
                                   "missing-occupancy", "missing-b", "bad-occupancy", "partial-aniso",
                                   "orphan-aniso", "alternate-occupancy", "duplicate-image", "special-site",
                                   "unwritten-ncs"])
def test_ambiguous_or_incompatible_mmcif_is_refused(tmp_path, issue):
    group = "P 1 2 1" if issue in ("special-site", "duplicate-image", "wrong-setting") else "P 1"
    doc, block, path, observed = cif_model(tmp_path, group)
    loop = block.find_loop("_atom_site.id").get_loop()
    row = list(block.find_mmcif_category("_atom_site.")[0])
    def add_atom(**changes):
        modified = list(row)
        for tag, val in changes.items():
            modified[loop.tags.index("_atom_site." + tag)] = val
        loop.add_row(modified)
    if issue == "second-block":
        doc.add_new_block("second")
    elif issue == "second-model":
        add_atom(id="2", pdbx_PDB_model_num="2")
    elif issue == "missing-cell":
        block.set_pair("_cell.angle_gamma", "?")
    elif issue == "conflicting-group":
        block.set_pair("_space_group.name_H-M_alt", "'P 21 21 21'")
    elif issue == "wrong-setting":
        block.set_pair("_symmetry.space_group_name_H-M", "'P 1 1 2'")
    elif issue == "wrong-symops":
        block.set_pair("_space_group_symop.operation_xyz", "'-x,y,-z'")
    elif issue in ("partial-scale", "shifted-scale"):
        block.set_pair("_atom_sites.fract_transf_vector[1]", "0.1")
        if issue == "shifted-scale":
            transform = gemmi.UnitCell(20, 24, 30, 90, 90, 90).frac
            for i, matrow in enumerate(transform.mat.tolist(), 1):
                for j, v in enumerate(matrow, 1):
                    block.set_pair(f"_atom_sites.fract_transf_matrix[{i}][{j}]", str(v))
            for i in (2, 3):
                block.set_pair(f"_atom_sites.fract_transf_vector[{i}]", "0")
    elif issue in ("missing-occupancy", "missing-b", "bad-occupancy"):
        tag = "B_iso_or_equiv" if issue == "missing-b" else "occupancy"
        block.find_values("_atom_site." + tag)[0] = "1.7" if issue == "bad-occupancy" else "?"
    elif issue in ("partial-aniso", "orphan-aniso"):
        block.set_pair("_atom_site_anisotrop.id", "9" if issue == "orphan-aniso" else "1")
        axes = [(1, 1)] if issue == "partial-aniso" else [(1, 1), (2, 2), (3, 3), (1, 2), (1, 3), (2, 3)]
        for i, j in axes:
            block.set_pair(f"_atom_site_anisotrop.U[{i}][{j}]", "0.3" if i == j else "0")
    elif issue == "alternate-occupancy":
        block.find_values("_atom_site.label_alt_id")[0] = "A"
        add_atom(id="2", label_alt_id="B", Cartn_x="5.125")
    elif issue == "duplicate-image":
        add_atom(id="2", auth_asym_id="B", Cartn_x="15", Cartn_z="26.25")
    elif issue == "special-site":
        block.find_values("_atom_site.Cartn_x")[0] = "0"
        block.find_values("_atom_site.Cartn_z")[0] = "0"
    elif issue == "unwritten-ncs":
        block.set_pair("_struct_ncs_oper.id", "1")
        block.set_pair("_struct_ncs_oper.code", "generate")
        for i in (1, 2, 3):
            for j in (1, 2, 3):
                block.set_pair(f"_struct_ncs_oper.matrix[{i}][{j}]", str(int(i == j)))
            block.set_pair(f"_struct_ncs_oper.vector[{i}]", str(i * 2))
    doc.write_file(str(path))
    assert phase(path, observed, tmp_path / "bad") == 2
    assert not (tmp_path / "bad").exists()


def test_mmcif_disorder_uses_both_partial_scatterers(tmp_path):
    doc, block, path, observed = cif_model(tmp_path)
    block.find_values("_atom_site.label_alt_id")[0] = "A"
    block.find_values("_atom_site.occupancy")[0] = "0.25"
    loop = block.find_loop("_atom_site.id").get_loop()
    row = list(block.find_mmcif_category("_atom_site.")[0])
    for tag, value in [("id", "2"), ("label_alt_id", "B"), ("occupancy", "0.75"), ("Cartn_x", "9.0")]:
        row[loop.tags.index("_atom_site." + tag)] = value
    loop.add_row(row)
    doc.write_file(str(path))
    assert phase(path, observed, tmp_path / "split") == 0
    mtz = gemmi.read_mtz_file(str(tmp_path / "split/working-phases.mtz"))
    for h, k, l, _, _, amplitude, angle in mtz.array:
        q = np.array([h / 20, k / 24, l / 30])
        f0 = gemmi.Element("P").it92.calculate_sf(q @ q / 4) * math.exp(-25 * (q @ q) / 4)
        expected = sum(w * cmath.exp(2j * math.pi * q @ [x, 4, 3.75]) for w, x in ((.25, 5), (.75, 9)))
        assert abs(amplitude * cmath.exp(1j * math.radians(angle)) - f0 * expected) < 2e-5
