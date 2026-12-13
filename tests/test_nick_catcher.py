"""Known omitted, displaced and intact phosphorus sites with observed map coefficients."""
import json
from pathlib import Path

import pytest

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")

from nasolve.nick_catcher import main, scan_nicks


CELL = gemmi.UnitCell(48, 48, 48, 90, 90, 90)
SITES = [(5, 7, 10), (19, 22, 23), (35, 36, 32)]


def residue(number, position, *, phosphorus=True, name="DT"):
    r = gemmi.Residue()
    r.name, r.seqid = name, gemmi.SeqId(number, " ")
    atoms = [("C1'", (1, 2, 2)), ("C3'", (0, 2, 1)), ("C4'", (0, 3, 1)),
             ("O4'", (1, 3, 1)), ("C5'", (0, 2, 0)), ("O5'", (0, 1, 0))]
    if phosphorus:
        atoms += [("P", (0, 0, 0)), ("OP1", (1, 0, 0)), ("OP2", (0, -1, 0))]
    for label, delta in atoms:
        a = gemmi.Atom()
        a.name, a.element, a.occ, a.b_iso = label, gemmi.Element(label[0]), 1, 20
        a.pos = gemmi.Position(*(np.asarray(position) + delta))
        r.add_atom(a)
    return r


def write_model(path, *, shift=0, cif=False):
    st = gemmi.Structure()
    st.cell, st.spacegroup_hm = CELL, "P 1"
    model, chain = gemmi.Model("1"), gemmi.Chain("G")
    chain.add_residue(residue(1, (shift + 2, 2, 2), phosphorus=False))
    for i, xyz in enumerate(SITES, 2):
        chain.add_residue(residue(i, (shift + xyz[0], *xyz[1:])))
    model.add_chain(chain)
    st.add_model(model)
    if cif:
        st.make_mmcif_document().write_file(str(path))
    else:
        st.write_pdb(str(path))
    return path


def write_map(path):
    # True minus modeled density: remove one Gaussian PO3 group, displace a
    # second by 3.5 Å. The third is identical and cancels. Truncate the signed
    # Fourier field to 3.4 Å resolution before sampling the reconstructed map.
    real = gemmi.FloatGrid(72, 72, 72)
    real.unit_cell, real.spacegroup = CELL, gemmi.find_spacegroup_by_name("P 1")
    axes = np.ogrid[:72, :72, :72]
    rho = np.zeros(real.shape)
    def group(xyz, sign):
        for delta, weight in [((0, 0, 0), 15), ((1, 0, 0), 8), ((0, -1, 0), 8)]:
            p = np.array(xyz) + delta
            d2 = sum(((axis * (48 / 72) - q + 24) % 48 - 24) ** 2
                     for axis, q in zip(axes, p))
            rho[:] += sign * weight * np.exp(-d2 / (2 * .95 ** 2))
    group(SITES[0], -1)
    group(SITES[1], -1)
    group(np.add(SITES[1], (3.5, 0, 0)), 1)
    np.asarray(real)[:] = rho
    fourier = gemmi.transform_map_to_f_phi(real).prepare_asu_data(dmin=3.4)
    tab = gemmi.Mtz(with_base=True)
    tab.spacegroup = real.spacegroup
    tab.set_cell_for_all(CELL)
    tab.add_dataset("synthetic")
    tab.add_column("DELF", "F")
    tab.add_column("PHDEL", "P")
    tab.set_data(fourier)
    tab.write_to_file(str(path))
    return path


@pytest.fixture()
def inputs(tmp_path):
    return write_model(tmp_path / "model.pdb"), write_map(tmp_path / "diff.mtz")


def scan(paths, **options):
    return scan_nicks(*paths, amplitude="DELF", phase="PHDEL", **options)


def test_signed_map_distinguishes_excess_from_displacement_and_intact(inputs):
    report = scan(inputs)
    sites = {row["residue_number"]: row for row in report["sites"]}
    assert set(sites) == {2, 3, 4}
    assert sites[2]["negative_at_p"] and sites[3]["negative_at_p"]
    assert not sites[4]["negative_at_p"]
    assert sites[2]["nearby_positive_peak"]["sigma"] < 3
    assert sites[3]["nearby_positive_peak"]["sigma"] >= 3
    assert sites[3]["nearby_positive_peak"]["offset_A"] == pytest.approx((3.5, 0, 0), abs=1)
    assert sites[2]["p_sigma"] < -3 and sites[2]["phosphate_mean_sigma"] < -3
    assert "O5'" in sites[2]["sugar_sigma"]
    assert [r["residue_number"] for r in report["unscored_sites"]] == [1]
    assert [r["p_sigma"] for r in report["sites"]] == sorted(r["p_sigma"] for r in report["sites"])
    assert report["map"]["crystal_grid"] and report["map"]["sigma"] > 0
    assert all("sha256" in row for row in report["sources"].values())


def model_phased_control(inputs, tmp_path):
    # Keep an identical deterministically generated scattering background in
    # both models. The map gets only the true amplitudes and the model phases.
    st = gemmi.read_structure(str(inputs[0]))
    rng = np.random.default_rng(8334)
    background = gemmi.Chain("H")
    for i in range(80):
        r = gemmi.Residue()
        r.name, r.seqid = "GLY", gemmi.SeqId(i + 1, " ")
        origin = rng.uniform(0, 48, 3)
        for name in ("C", "N", "O", "CA"):
            a = gemmi.Atom()
            a.name, a.element, a.b_iso = name, gemmi.Element(name[0]), 40
            a.pos = gemmi.Position(*(origin + rng.uniform(-2, 2, 3)))
            r.add_atom(a)
        background.add_residue(r)
    st[0].add_chain(background)
    model = tmp_path / "scattering-model.pdb"
    st.write_pdb(str(model))
    st = gemmi.read_structure(str(model))
    truth = st[0].clone()
    absent, displaced = truth[0][1], truth[0][2]
    for j in reversed(range(len(absent))):
        if absent[j].name in ("P", "OP1", "OP2"):
            del absent[j]
    for a in displaced:
        if a.name in ("P", "OP1", "OP2"):
            a.pos.x += 4
    sg = st.find_spacegroup()
    hkl = gemmi.make_miller_array(CELL, sg, dmin=6.39)
    calc = gemmi.StructureFactorCalculatorX(CELL)
    fc = np.array([calc.calculate_sf_from_model(st[0], row) for row in hkl.tolist()])
    fo = np.abs([calc.calculate_sf_from_model(truth, row) for row in hkl.tolist()])
    tab = gemmi.Mtz(with_base=True)
    tab.spacegroup = sg
    tab.add_dataset("model-phased")
    tab.set_cell_for_all(CELL)
    tab.add_column("DELF", "F")
    tab.add_column("PHDEL", "P")
    tab.set_data(np.column_stack((hkl, fo - abs(fc), np.rad2deg(np.angle(fc)))).astype(np.float32))
    mtz = tmp_path / "model-phased.mtz"
    tab.write_to_file(str(mtz))
    return model, mtz


def test_model_phased_amplitude_difference_at_low_resolution(inputs, tmp_path):
    sites = {r["residue_number"]: r for r in scan(model_phased_control(inputs, tmp_path))["sites"]}
    assert sites[2]["negative_at_p"] and not sites[2]["positive_lobe_in_shell"]
    assert sites[3]["negative_at_p"] and sites[3]["positive_lobe_in_shell"]
    assert sites[3]["nearby_positive_peak"]["offset_A"][0] > 2
    assert not sites[4]["negative_at_p"]


def test_periodic_translation_and_mmcif(inputs, tmp_path):
    moved = write_model(tmp_path / "shifted.cif", shift=48, cif=True)
    before = scan(inputs)["sites"]
    after = scan((moved, inputs[1]))["sites"]
    assert [r["p_sigma"] for r in before] == pytest.approx([r["p_sigma"] for r in after], abs=2e-5)
    assert [r["negative_at_p"] for r in before] == [r["negative_at_p"] for r in after]


def test_cli_json_and_readable_table(inputs, capsys):
    args = [*map(str, inputs), "--amplitude", "DELF", "--phase", "PHDEL"]
    assert main([*args, "--json"]) == 0
    assert len(json.loads(capsys.readouterr().out)["sites"]) == 3
    assert main(args) == 0
    assert "G" in capsys.readouterr().out


def test_documented_installed_arguments(inputs, tmp_path, capsys):
    guide = Path(__file__).resolve().parents[1] / "docs/current-behavior.json"
    command = json.loads(guide.read_text())["workflows"]["phosphate_nick_screen"]["argv"]
    assert command[0] == "nasolve-nick-catcher"
    mtz = gemmi.read_mtz_file(str(inputs[1]))
    mtz.column_with_label("DELF").label = "FOFCWT"
    mtz.column_with_label("PHDEL").label = "PHFOFCWT"
    reflect = tmp_path / "example.mtz"
    mtz.write_to_file(str(reflect))
    paths = {"MODEL.pdb": str(inputs[0]), "MAP.mtz": str(reflect)}
    assert main([paths.get(word, word) for word in command[1:]]) == 0
    assert json.loads(capsys.readouterr().out)["negative_at_P_count"] == 2


def test_alternates_insertion_codes_aliases_and_zero_occupancy(inputs, tmp_path):
    st = gemmi.read_structure(str(inputs[0]))
    split_p, shared_p, zero = list(st[0][0])[1:]
    split_p.seqid = gemmi.SeqId(4, "B")
    for r, names in [(split_p, ("P", "OP1")), (shared_p, ("OP1",))]:
        for key in names:
            a = r.find_atom(key, "*")
            a.altloc, a.occ = "A", .3
            duplicate = a.clone()
            duplicate.altloc, duplicate.occ, duplicate.pos.x = "B", .7, a.pos.x + 1
            r.add_atom(duplicate)
    for a in shared_p:
        if a.name == "OP1":
            a.name = "O1P"
        if a.name == "C1'":
            a.name = "C1*"
    zero.find_atom("P", "*").occ = 0
    ligand = gemmi.Residue()
    ligand.name, ligand.seqid = "PO4", gemmi.SeqId(1, " ")
    p = gemmi.Atom()
    p.name, p.element, p.pos = "P", gemmi.Element("P"), gemmi.Position(*SITES[0])
    ligand.add_atom(p)
    chain = gemmi.Chain("L")
    chain.add_residue(ligand)
    st[0].add_chain(chain)
    model = tmp_path / "alt.pdb"
    st.write_pdb(str(model))
    report = scan((model, inputs[1]))
    rows = report["sites"]
    assert len(rows) == 3 and all(r["chain"] == "G" for r in rows)
    split = sorted((r for r in rows if r["residue_number"] == 4), key=lambda r: r["altloc"])
    assert [r["altloc"] for r in split] == ["A", "B"]
    assert all(r["insertion_code"] == "B" for r in split)
    assert [r["p_occupancy"] for r in split] == pytest.approx([.3, .7])
    shared = next(r for r in rows if r["residue_number"] == 3)
    assert shared["altloc"] == "" and set(shared["phosphate_sigma"]) == {"P", "OP1", "OP2"}
    assert "C1'" in shared["sugar_sigma"]
    alts = shared["alternate_context"]["OP1"]
    assert shared["phosphate_sigma"]["OP1"] == pytest.approx(.3 * alts[0]["sigma"] + .7 * alts[1]["sigma"])
    assert sorted(r["reason"] for r in report["unscored_sites"]) == ["P_not_modeled", "P_zero_occupancy"]


def test_explicit_ensemble_numbers_and_missing_model(inputs, tmp_path):
    st = gemmi.read_structure(str(inputs[0]))
    new = st[0].clone()
    new.num = 3
    st.add_model(new)
    model = tmp_path / "ensemble.cif"
    st.make_mmcif_document().write_file(str(model))
    with pytest.raises(ValueError, match="model-number"):
        scan((model, inputs[1]))
    assert scan((model, inputs[1]), model_number=3)["model_number"] == 3
    with pytest.raises(ValueError, match="numbered 2"):
        scan((model, inputs[1]), model_number=2)


@pytest.mark.parametrize("bad", ["cell", "group", "label", "type", "infinite", "empty", "constant", "repeat_hkl"])
def test_invalid_pair_or_frame_is_rejected(inputs, tmp_path, bad):
    m = gemmi.read_mtz_file(str(inputs[1]))
    if bad == "cell":
        m.set_cell_for_all(gemmi.UnitCell(46, 48, 48, 90, 90, 90))
    if bad == "group":
        m.spacegroup = gemmi.find_spacegroup_by_name("P -1")
    if bad == "label":
        m.column_with_label("PHDEL").label = "PHIMODEL"
    if bad == "type":
        m.column_with_label("PHDEL").type = "R"
    if bad == "infinite":
        m.column_with_label("DELF").array[0] = float("inf")
    if bad == "empty":
        m.column_with_label("DELF").array[:] = float("nan")
    if bad == "constant":
        m.column_with_label("DELF").array[:] = 0
    if bad == "repeat_hkl":
        m.set_data(np.vstack((m.array, m.array[0])))
    path = tmp_path / "invalid.mtz"
    m.write_to_file(str(path))
    with pytest.raises(ValueError):
        scan((inputs[0], path))


def test_coefficient_dataset_and_missing_pair_accounting(inputs, tmp_path):
    m = gemmi.read_mtz_file(str(inputs[1]))
    first_id = m.column_with_label("DELF").dataset_id
    second = m.add_dataset("other")
    second.cell = CELL
    second_id = second.id
    m.add_column("DELF", "F", dataset_id=second_id).array[:] = 0
    m.column_with_label("PHDEL").array[1] = np.nan
    path = tmp_path / "ambiguous.mtz"
    m.write_to_file(str(path))
    with pytest.raises(ValueError, match="disambiguate"):
        scan((inputs[0], path))
    report = scan((inputs[0], path), dataset_id=first_id)
    assert report["map"]["rows_without_pair"] == 1 and report["map"]["dataset_id"] == first_id
    m.columns[-1].label = "OTHER_F"
    m.write_to_file(str(path))
    with pytest.raises(ValueError, match="different MTZ datasets"):
        scan_nicks(inputs[0], path, amplitude="OTHER_F", phase="PHDEL")


def test_explicit_pdb_fractional_transform_is_respected(inputs, tmp_path):
    # Atom coordinates are translated +12 Å along X. PDB SCALE converts
    # them to the original fractional coordinates by subtracting 0.25.
    model = write_model(tmp_path / "other-frame.pdb", shift=12)
    lines = model.read_text().splitlines(keepends=True)
    matrix = []
    for i in range(3):
        row = [1 / 48 if i == j else 0 for j in range(3)]
        matrix.append(f"SCALE{i + 1:1}    {row[0]:10.6f}{row[1]:10.6f}{row[2]:10.6f}"
                      f"     {(-.25 if i == 0 else 0):10.5f}\n")
    model.write_text("".join([lines[0], *matrix, *lines[1:]]))
    before = scan(inputs)
    after = scan((model, inputs[1]))
    assert after["map"]["cartesian_to_fractional"]["source"] == "explicit coordinate-file transform"
    assert [r["p_sigma"] for r in before["sites"]] == pytest.approx(
        [r["p_sigma"] for r in after["sites"]], abs=.03)
    assert [r["nearby_positive_peak"]["sigma"] for r in before["sites"]] == pytest.approx(
        [r["nearby_positive_peak"]["sigma"] for r in after["sites"]], abs=.03)


def test_model_wide_phosphorus_context_includes_all_scored_conformers(inputs, tmp_path, capsys):
    model, mtz = inputs
    result = scan(inputs)
    values = [r["p_sigma"] for r in result["sites"]]
    dist = result["phosphorus_distribution"]
    assert dist["occupied_P_conformers"] == 3
    assert dist["at_or_below_contour"] == 2 and dist["fraction_at_or_below_contour"] == pytest.approx(2 / 3)
    assert dist["quantiles_sigma"] == pytest.approx({
        "min": values[0], "q25": (values[0] + values[1]) / 2, "median": values[1],
        "q75": (values[1] + values[2]) / 2, "max": values[2]})
    args = [str(model), str(mtz), "--amplitude", "DELF", "--phase", "PHDEL"]
    assert main(args) == 0
    assert "median" in capsys.readouterr().out
    structure = gemmi.read_structure(str(model))
    for r in structure[0][0]:
        for a in r:
            if a.name == "P":
                a.occ = 0
    empty = tmp_path / "unoccupied.pdb"
    structure.write_pdb(str(empty))
    none = scan((empty, mtz))["phosphorus_distribution"]
    assert none["occupied_P_conformers"] == none["at_or_below_contour"] == 0
    assert none["fraction_at_or_below_contour"] is None and none["quantiles_sigma"] is None
