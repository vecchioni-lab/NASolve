"""Direct point samples against an analytic screw-symmetric Fourier series."""
import json
import math

import pytest

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")

from nasolve.nick_catcher import main, scan_nicks
from .test_nick_catcher import residue
from .test_nick_register import comparison_inputs, compare
from .test_nick_register_report import _payload


def screw_data(tmp_path):
    cell = gemmi.UnitCell(45, 51, 60, 90, 107, 90)
    group = gemmi.find_spacegroup_by_name("P 1 21 1")
    st = gemmi.Structure()
    st.cell, st.spacegroup_hm = cell, group.xhm()
    mod, chain = gemmi.Model("1"), gemmi.Chain("G")
    chain.add_residue(residue(1, (1, 1, 1), phosphorus=False))
    for n, f in enumerate([(0.13, 0.14, 0.21), (.241, .33, .16), (.72, .35, -.18)], 2):
        chain.add_residue(residue(n, cell.orthogonalize(gemmi.Fractional(*f)).tolist()))
    chain[-1].find_atom("P", "*").occ = 0
    mod.add_chain(chain)
    st.add_model(mod)
    model = tmp_path/"shifted.pdb"
    st.write_pdb(str(model))
    # Test the actual serialized skew SCALE rows with a nonzero origin offset.
    shift = (.135, -.073, .291)
    lines = model.read_text().splitlines(keepends=True)
    scale = [f"SCALE{i+1}    " + "".join(f"{v:10.6f}" for v in row) + f"     {shift[i]:10.5f}\n"
             for i, row in enumerate(cell.frac.mat.tolist())]
    model.write_text("".join([lines[0], *scale, *(l for l in lines[1:] if not l.startswith("SCALE"))]))
    mtz = gemmi.Mtz(with_base=True)
    mtz.spacegroup = group
    mtz.add_dataset("selected")
    mtz.set_cell_for_all(cell)
    mtz.add_column("F", "F")
    mtz.add_column("PH", "P")
    # One acentric orbit, one centric orbit, one axial orbit, a DC term,
    # a true screw absence with zero amplitude and a missing phase.
    mtz.set_data(np.array([[1,1,2,-8,47], [2,0,1,5,180], [0,2,0,3,29], [0,0,0,4,0],
                           [0,1,0,0,81], [3,1,1,80,np.nan]], dtype="f"))
    path = tmp_path/"signed.mtz"
    mtz.write_to_file(str(path))
    written = gemmi.read_structure(str(model))
    coordinates = {r.seqid.num: r.find_atom("P", "*").pos for r in written[0][0] if r.find_atom("P", "*")}
    ref = {}
    for n, p in coordinates.items():
        x,y,z = np.array(cell.frac.mat.tolist()).round(6) @ np.array(p.tolist()) + shift
        phase = 2*math.pi
        ref[n] = (4 - 16*(math.cos(phase*(x+y+2*z)-math.radians(47))
                          - math.cos(phase*(-x+y-2*z)-math.radians(47)))
                  + 10*math.cos(phase*(2*x+z)-math.pi) + 6*math.cos(phase*2*y-math.radians(29)))/cell.volume
    return model, path, ref


def test_fourier_point_matches_analytic_orbits_and_preserves_interpolated_context(tmp_path, capsys):
    model, mtz, ref = screw_data(tmp_path)
    options = dict(amplitude="F", phase="PH")
    grid = scan_nicks(model, mtz, **options)
    assert grid == scan_nicks(model, mtz, **options, p_sampling="grid")
    exact = scan_nicks(model, mtz, **options, p_sampling="fourier")
    assert exact["map"] == grid["map"] and exact["map"]["rows_without_pair"] == 1
    assert exact["sampling"]["nonzero_systematic_absence_pairs"] == 0
    assert exact["unscored_sites"] == grid["unscored_sites"]
    assert {r["reason"] for r in exact["unscored_sites"]} == {"P_not_modeled", "P_zero_occupancy"}
    prior = {r["residue_number"]: r for r in grid["sites"]}
    for r in exact["sites"]:
        n = r["residue_number"]
        analytical = (ref[n]-grid["map"]["mean"])/grid["map"]["sigma"]
        assert r["p_sigma"] == r["p_sigma_fourier"] == pytest.approx(analytical, abs=2e-6)
        assert r["p_sigma_grid"] == prior[n]["p_sigma"]
        assert r["phosphate_sigma"]["P"] == r["p_sigma"]
        assert r["phosphate_mean_sigma"] == pytest.approx(np.mean(list(r["phosphate_sigma"].values())))
        for field in ["nearby_positive_peak", "local_negative_peak", "preceding_O3", "sugar_sigma"]:
            assert r[field] == prior[n][field]
    neg = next(s for s in exact["sites"] if s["p_sigma"] < s["p_sigma_grid"] < 0)
    threshold = -0.5*(neg["p_sigma"]+neg["p_sigma_grid"])
    assert main([str(model),str(mtz),"--amplitude","F","--phase","PH","--threshold",str(threshold),
                 "--p-sampling","fourier","--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    hit = next(s for s in out["sites"] if s["residue_number"] == neg["residue_number"])
    assert hit["negative_at_p"] and not hit["negative_at_p_grid"]
    assert out["sampling"]["p_sampling"] == "fourier" and hit["contour_disagreement"]
    assert sum(s["negative_at_p"] for s in out["sites"]) == out["negative_at_P_count"]
    assert out["sampling"]["grid_at_or_below_contour"] == sum(s["negative_at_p_grid"] for s in out["sites"])


def test_selected_p_sampling_flows_through_register_and_leaves_opening_probes_unchanged(tmp_path):
    paths = comparison_inputs(tmp_path)
    a,b = tmp_path/"grid", tmp_path/"fourier"
    grid = compare(paths,a)
    direct = compare(paths,b,p_sampling="fourier")
    assert "p_sampling" not in grid["settings"] and direct["settings"]["p_sampling"] == "fourier"
    screen = json.loads((b/"phosphate-screen.json").read_text())
    flagged = {s["rank"]: s for s in screen["sites"] if s["negative_at_p"]}
    for old,new in zip(grid["candidates"],direct["candidates"]):
        assert (a/old["links"]["Opening density"]).read_bytes() == (b/new["links"]["Opening density"]).read_bytes()
        for f in new["flagged_phosphates"]:
            assert f["p_sigma"] == flagged[f["rank"]]["p_sigma_fourier"]
        assert len(new["flagged_phosphates"]) == len(flagged)
    html = (b/"index.html").read_text()
    flags = _payload(html)["flags"]
    assert [r["gridSigma"] for r in flags] == [r["p_sigma_grid"] for r in flagged.values()]
    assert [r["sigma"] for r in flags] == [r["p_sigma_fourier"] for r in flagged.values()]
    assert "Fourier" in html and "trilinear" in html
    assert "__GRID_READING__" not in html and "__P_SAMPLING__" not in html


def test_signed_symmetry_related_hkl_and_duplicate_labels(tmp_path):
    model, native, _ = screw_data(tmp_path)
    original = scan_nicks(model, native, amplitude="F", phase="PH", p_sampling="fourier")
    mtz = gemmi.read_mtz_file(str(native))
    values = mtz.array.copy()
    # Same coefficient in the other screw image: translation is half b.
    values[0, :3] = [-1,1,-2]
    values[0, 4] += 180
    mtz.set_data(values)
    chosen = mtz.column_with_label("F").dataset_id
    distractor = mtz.add_dataset("different-data").id
    mtz.add_column("F", "F", dataset_id=distractor).array[:] = 1.
    mtz.add_column("PH", "P", dataset_id=distractor).array[:] = 90.
    moved = tmp_path/"other-index.mtz"
    mtz.write_to_file(str(moved))
    with pytest.raises(ValueError, match="disambiguate"):
        scan_nicks(model, moved, amplitude="F", phase="PH", p_sampling="fourier")
    replay = scan_nicks(model, moved, amplitude="F", phase="PH", dataset_id=chosen, p_sampling="fourier")
    assert [r["p_sigma"] for r in replay["sites"]] == pytest.approx([r["p_sigma"] for r in original["sites"]],abs=2e-6)
    assert replay["map"]["coefficient_pairs"] == 5 and replay["map"]["rows_without_pair"] == 1


def test_fourier_alternate_p_and_absent_sites_preserve_chemical_identity(tmp_path):
    model, signed, _ = screw_data(tmp_path)
    st = gemmi.read_structure(str(model))
    negative, positive = st[0][0][1], st[0][0][2]
    pa = negative.find_atom("P","*")
    pa.altloc, pa.occ = "A", .25
    pb = pa.clone()
    pb.altloc, pb.occ, pb.pos = "B", .75, positive.find_atom("P","*").pos
    negative.add_atom(pb)
    alternate = tmp_path/"alternate.pdb"
    st.write_pdb(str(alternate))
    scan = scan_nicks(alternate,signed,amplitude="F",phase="PH",p_sampling="fourier",threshold=.5)
    p = {r["altloc"]:r for r in scan["sites"] if r["residue_number"] == 2}
    assert p["A"]["negative_at_p"] and p["A"]["p_sigma"] < 0
    assert not p["B"]["negative_at_p"] and p["B"]["p_sigma"] > 0
    assert scan["negative_at_P_count"] == 1
    assert sorted((r["residue_number"],r["reason"]) for r in scan["unscored_sites"]) == [
        (1,"P_not_modeled"),(4,"P_zero_occupancy")]
    for strand in st[0]:
        for residue_ in strand:
            for atom in residue_:
                if atom.name == "P":
                    atom.occ = 0
    st.write_pdb(str(alternate))
    empty = scan_nicks(alternate,signed,amplitude="F",phase="PH",p_sampling="fourier")
    assert empty["sites"] == [] and empty["phosphorus_distribution"]["quantiles_sigma"] is None
    assert empty["sampling"]["grid_at_or_below_contour"] == empty["negative_at_P_count"] == 0


def test_nonzero_forbidden_coefficient_is_visible_and_gemmi_grid_nodes_replay(tmp_path):
    model, signed, _ = screw_data(tmp_path)
    mtz = gemmi.read_mtz_file(str(signed))
    # This is deliberately a physically inconsistent P2₁ map. Both samplers
    # receive the supplied table; never silently replace an archived coefficient.
    mtz.column_with_label("F").array[4] = 9
    mtz.write_to_file(str(signed))
    st = gemmi.read_structure(str(model))
    st[0][0][1].find_atom("P","*").pos = gemmi.Position(0,0,0)
    st.write_pdb(str(model))
    model.write_text("".join(s for s in model.read_text().splitlines(keepends=True) if not s.startswith("SCALE")))
    result = scan_nicks(model,signed,amplitude="F",phase="PH",p_sampling="fourier")
    assert result["sampling"]["nonzero_systematic_absence_pairs"] == 1
    origin = next(r for r in result["sites"] if r["residue_number"] == 2)
    assert origin["p_sigma_grid"] == pytest.approx(origin["p_sigma_fourier"],abs=2e-6)
