import json
from itertools import product
from pathlib import Path
import shutil

import pytest

pytest.importorskip("gemmi")
pytest.importorskip("numpy")

from .test_register_recovery import construction


def test_accepted_rank_keeps_unchanged_cut_after_relocation(tmp_path):
    from nasolve.register_recovery import prepare
    old = construction(tmp_path, target=1)
    moved = tmp_path / "relocated"
    old.parent.rename(moved)
    job = prepare(moved/old.name, unchanged_rank=True)
    assert job["new_edge"] is None and len(job["joins"]) == 17
    assert len(job["mapping"]) == 24
    with pytest.raises(ValueError, match="one centre recut"):
        prepare(moved/old.name)


def test_rank_path_refuses_an_actual_recut(tmp_path):
    from nasolve.register_recovery import prepare
    with pytest.raises(ValueError, match="unchanged"):
        prepare(construction(tmp_path, target=3), unchanged_rank=True)


def test_an_unchanged_sugar_cannot_hide_a_moved_phosphate(tmp_path):
    import gemmi
    from nasolve.drawn_register_constructor import construct_register
    from nasolve.register_rank_refinement import _verify_coordinates
    from .test_drawn_register_constructor import inputs
    parent, drawing, order, _, _ = inputs(tmp_path, target=1)
    native = gemmi.read_structure(str(parent))
    for site in native[0].all():
        site.atom.occ = 1
    native.make_mmcif_document().write_file(str(parent))
    construct_register(parent, drawing, order, axes=list("BDF"), rod_shift=0, out=tmp_path/"constructed")
    p = tmp_path/"constructed/construction.json"
    rec = json.loads(p.read_text())
    paths = {k: p.parent / v["path"] for k,v in rec["artifacts"].items()}
    source = paths["model"]
    seed = paths["seed_model"]
    sites = json.loads(paths["seed_receipt"].read_text())["sites"]
    n = rec["source_model_number"]
    assert _verify_coordinates(source, source, seed, n, sites) >= len(sites)
    st = gemmi.read_structure(str(seed))
    phosphorus = next(a for chain in st[0] for residue in chain for a in residue if a.name == "P")
    phosphorus.pos.x += .4
    changed = tmp_path / "changed.cif"
    st.make_mmcif_document().write_file(str(changed))
    with pytest.raises(ValueError, match="placed atom"):
        _verify_coordinates(source, source, changed, n, sites)


def test_processing_mtz_checks_each_original_I_and_work_bin(tmp_path):
    from .test_register_refinement import _native_mtz
    from nasolve.register_rank_refinement import _direct_intensities, _verify_products
    from nasolve.register_diffraction_data import observations
    f_names = ["F", "SIGF", "FLAG"]
    i_names = ["I", "SIGI", "FLAG"]
    f = tmp_path / "f.mtz"
    i = tmp_path / "i.mtz"
    raw = tmp_path / "original.mtz"
    _native_mtz(f,list(zip(f_names,"FQI")),[[1,2,-3,2,.8,7], [0,1,2,5,1,3]])
    _native_mtz(i,list(zip(i_names,"JQI")),[[1,2,-3,-1,2,7], [0,1,2,25,4,3]])
    cols = list(zip(["F","SIGF","I","SIGI","FLAG"],"FQJQI"))
    rows = [[1,2,-3,2,.8,-1,2,7], [0,1,2,5,1,25,4,3]]
    _native_mtz(raw,cols,rows)
    meta, values = observations(i,["I","SIGI"],"FLAG",7)
    assert _verify_products(f,raw,f_names,values,meta)["signed_original_rows"] == 2
    assert _direct_intensities(raw, values, meta)["signed_original_rows"] == 2
    with pytest.raises(ValueError, match="processing-mtz"):
        _verify_products(f,f,f_names,values,meta)
    for col in (5,7):
        edited = [r.copy() for r in rows]
        edited[1][col] += 1
        _native_mtz(raw,cols,edited)
        with pytest.raises(ValueError, match="common processing"):
            _verify_products(f,raw,f_names,values,meta)
        with pytest.raises(ValueError, match="accepted AutoMR"):
            _direct_intensities(raw, values, meta)


def test_portable_postmr_source_refuses_a_changed_writer(tmp_path):
    from nasolve.model_assessment import file_sha256
    from nasolve.register_rank_refinement import _postmr
    original = tmp_path / "original"
    run = original / "AutoMR/run_001"
    (run/"PostMR/Model").mkdir(parents=True)
    (run/"Phaser").mkdir()
    rank = run/"Phaser/rank.pdb"
    rank.write_text("placed\n")
    digest = file_sha256(rank)
    prepared = run/"PostMR/Model/prepared.pdb"
    shutil.copyfile(rank,prepared)
    post = {"status":"POSTMR_READY","input_sha256":digest,
            "prepared_model":str(prepared),"prepared_sha256":digest}
    full = {"postmr":post,"execution":{"phaser":{"solution_pdb_sha256":digest,
            "solution_pdb":{"anchor":"run","relative_path":"Phaser/rank.pdb","sha256":digest}}}}
    (run/"report.json").write_text(json.dumps(full))
    (run/"PostMR/report.json").write_text(json.dumps(post))
    moved = tmp_path / "moved"
    original.rename(moved)
    relocated = moved/"AutoMR/run_001"
    received = _postmr(relocated/"PostMR/report.json",digest)
    assert received[3] == relocated/"PostMR/Model/prepared.pdb"
    received[3].write_text("changed\n")
    with pytest.raises(ValueError,match="missing or changed"):
        _postmr(relocated/"PostMR/report.json",digest)


def test_both_halves_of_an_end_share_one_crystal_image():
    import gemmi
    import numpy as np
    from nasolve.register_rank_interfaces import best_image
    cell = gemmi.UnitCell(10, 50, 50, 90, 90, 90)
    coords = np.array([[0.,0,0], [0.,0,0]])
    partner = np.array([[-9.,0,0], [9.,0,0]])
    got = best_image(cell, gemmi.SpaceGroup("P 1"), coords, partner)
    assert got["rms_A"] == pytest.approx(181**.5)
    assert sorted(got["distances_A"]) == pytest.approx([1,19])
    assert set(got["equally_close_images"]) == {"x-1,y,z","x+1,y,z"}


def test_skew_lattice_end_image_matches_direct_enumeration():
    import gemmi
    import numpy as np
    from nasolve.register_rank_interfaces import best_image
    cell = gemmi.UnitCell(12, 15, 19, 78, 70, 45)
    basis = np.asarray(cell.orth.mat)
    left = np.array([[3., 8., 2.], [2., 11., 15.]])
    right = np.array([[-12., -2., -5.], [-13., 1., 1.]])
    scores = []
    for n in product(range(-4, 5), repeat=3):
        if any(n):
            delta = left - right - basis @ n
            scores.append(np.sqrt(np.mean((delta * delta).sum(axis=1))))
    got = best_image(cell, gemmi.SpaceGroup("P 1"), left, right)
    assert got["rms_A"] == pytest.approx(min(scores))
    assert got["reciprocal"] == gemmi.Op(got["operator"]).inverse().triplet()


def test_periodic_trial_is_explicit_and_only_for_one_unchanged_rank(tmp_path, monkeypatch):
    from nasolve import register_refinement as rr
    root = tmp_path / "in"
    root.mkdir()
    (root / "packet.json").write_text("{}")
    monkeypatch.setattr(rr, "_packet", lambda *_: {"schema": "nasolve.register-diffraction/1"})
    with pytest.raises(ValueError, match="unchanged rank"):
        rr.run_pair(root / "packet.json", out=tmp_path / "out", phenix=tmp_path, try_periodic_clashes=True)
    assert not (tmp_path / "out").exists()

    calls = []
    monkeypatch.setattr(rr, "run_pair", lambda *a, **k: calls.append(k) or {})
    cmd = ["run", str(root / "packet.json"), "--phenix", str(tmp_path), "--out", str(tmp_path / "x")]
    assert rr.main(cmd) == 0
    assert rr.main([*cmd, "--try-periodic-clashes"]) == 0
    assert [k["try_periodic_clashes"] for k in calls] == [False, True]


def test_only_periodic_short_contacts_can_be_tried():
    from nasolve.register_diffraction_geometry import _check_start
    hit = {"source": ["A", 13, "C1'"], "target": ["C", 1, "O5'"],
           "image": "x-y,x,z-1/6", "distance_A": 1.425}
    base = {"sugar_issues": [], "phosphate_issues": [], "internal_contacts": {"below_2_2": 0},
            "directed_periodic_contacts_under_2_2_A": [hit]}
    with pytest.raises(ValueError, match="periodic"):
        _check_start(base, try_periodic_clashes=False)
    _check_start(base, try_periodic_clashes=True)
    for defect in ({"sugar_issues": ["A"]}, {"phosphate_issues": ["P"]}, {"internal_contacts": {"below_2_2": 1}}):
        with pytest.raises(ValueError):
            _check_start({**base, **defect}, try_periodic_clashes=True)


def test_a_periodic_trial_cannot_reopen_as_a_regular_writer():
    from nasolve.register_refinement import _check_trial
    normal = {"status": "RANK_NATIVE_WRITER_CLOSED"}
    trial = {"status": "RANK_CONTACT_TRIAL_CLOSED", "try_periodic_clashes": True}
    for record, token, allowed in [(normal, {}, False), (trial, {"try_periodic_clashes": True}, True)]:
        assert _check_trial(record, token, pair=False) is allowed
    for record, token, pair in [(normal, {"try_periodic_clashes": True}, False), (trial, {}, False),
                                 (trial, {"try_periodic_clashes": True}, True),
                                 ({**normal, "try_periodic_clashes": True}, {"try_periodic_clashes": True}, False)]:
        with pytest.raises(ValueError):
            _check_trial(record, token, pair=pair)
