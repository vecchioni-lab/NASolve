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
