"""Fixed-frame ASU phosphate scenes from a model and its own map coefficients."""
import base64
import json

import pytest

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")

from nasolve.nick_catcher import scan_nicks
from nasolve.nick_density_scene import density_scenes, source_landmarks
from .test_nick_catcher import write_map, write_model
from .test_nick_register import comparison_inputs


def _scan(model, mtz):
    return scan_nicks(model, mtz, amplitude="DELF", phase="PHDEL")


def test_phosphate_is_centered_in_oblique_frame_without_a_false_terminal_bond(tmp_path):
    model, mtz, *_ = comparison_inputs(tmp_path)
    scan = _scan(model, mtz)
    marks = source_landmarks(model, scan, {"internal": ["V", 102, ""], "terminal": ["P", 100, ""]})
    basis = np.asarray(marks["internal"]["basis"])
    assert np.allclose(basis @ basis.T, np.eye(3)) and np.linalg.det(basis) > 0
    panes = density_scenes(model, mtz, scan, marks)
    json.dumps(panes, allow_nan=False)
    scene = panes["internal"]
    tagged = {atom[4]: i for i, atom in enumerate(scene["atoms"]) if atom[4]}
    assert set(tagged) == {"P", "O3′", "O5′"}
    assert scene["atoms"][tagged["P"]][:3] == [0, 0, 0]
    assert scene["atoms"][tagged["O3′"]][5].startswith("V101B ")
    assert scene["atoms"][tagged["O3′"]][0] < scene["atoms"][tagged["O5′"]][0]
    assert {tagged["O3′"], tagged["P"]} in [set(b) for b in scene["bonds"]]
    assert scene["blue"] == "" and scene["red"]
    lines = np.frombuffer(base64.b64decode(scene["red"]), "<i2").reshape(-1, 2, 3) / 1000
    assert np.max(np.linalg.norm(lines, axis=2)) <= 7.351
    tip = panes["terminal"]
    p, = [i for i, atom in enumerate(tip["atoms"]) if atom[4] == "P"]
    assert not any(p in edge and any(tip["atoms"][i][5].endswith(" O3'") for i in edge)
                   for edge in tip["bonds"])


def test_renumbered_writer_stays_in_source_frame_and_reports_missing_or_distant_p(tmp_path):
    model, mtz = write_model(tmp_path / "source.pdb"), write_map(tmp_path / "difference.mtz")
    scan = _scan(model, mtz)
    marks = source_landmarks(model, scan, {"left": ["G", 2, ""], "right": ["G", 3, ""],
                                           "end": ["G", 1, ""]})
    before = density_scenes(model, mtz, scan, marks)
    assert "unavailable" in before["end"]
    assert before["right"]["red"] and before["right"]["green"]
    st = gemmi.read_structure(str(model))
    chain = st[0][0]
    chain.name = "LONG"
    chain[1].find_atom("P", "*").occ = 0
    chain[2].seqid = gemmi.SeqId(9, "B")
    chain[2].find_atom("P", "*").pos.x += 1
    writer = tmp_path / "child.cif"
    st.make_mmcif_document().write_file(str(writer))
    child = _scan(writer, mtz)
    assigned = {
        "lost": dict(marks["left"], address=["LONG", 2, ""]),
        "far": dict(marks["right"], address=["LONG", 4, ""]),
        "moved": dict(marks["right"], address=["LONG", 9, "B"]),
    }
    after = density_scenes(writer, mtz, child, assigned)
    assert "unavailable" in after["lost"] and "outside" in after["far"]["unavailable"]
    p, = [a for a in after["moved"]["atoms"] if a[4] == "P"]
    assert p[5] == "LONG9B T P" and np.linalg.norm(p[:3]) == pytest.approx(1, abs=.0001)
    for color in ("red", "green"):
        assert after["moved"][color] == before["right"][color]


def test_real_ter_blocks_covalent_ink_even_for_a_close_incoming_oxygen(tmp_path):
    model, mtz, *_ = comparison_inputs(tmp_path)
    st = gemmi.read_structure(str(model))
    path = tmp_path / "split.pdb"
    lines = st.make_pdb_string().splitlines()
    index = next(i for i, line in enumerate(lines) if line.startswith("ATOM") and line[21:26] == "V 102")
    lines.insert(index, "TER")
    path.write_text("\n".join(lines) + "\n")
    scan = _scan(path, mtz)
    marks = source_landmarks(path, scan, {"split": ["V", 102, ""]})
    scene = density_scenes(path, mtz, scan, marks)["split"]
    tagged = {atom[4]: i for i, atom in enumerate(scene["atoms"]) if atom[4]}
    assert 1.5 < np.linalg.norm(scene["atoms"][tagged["O3′"]][:3]) < 1.7
    assert not scene["atoms"][tagged["O3′"]][-1]
    assert {tagged["O3′"], tagged["P"]} not in [set(b) for b in scene["bonds"]]


def test_main_map_uses_own_dataset_and_rejects_invalid_frames_and_scans(tmp_path):
    model, mtz = write_model(tmp_path / "source.pdb"), write_map(tmp_path / "difference.mtz")
    table = gemmi.read_mtz_file(str(mtz))
    values = table.array[:, 3:5].copy()
    main_id = table.add_dataset("main").id
    table.add_column("MAIN", "F", dataset_id=main_id).array[:] = values[:, 0]
    table.add_column("PHMAIN", "P", dataset_id=main_id).array[:] = values[:, 1]
    other_id = table.add_dataset("also").id
    table.add_column("MAIN", "F", dataset_id=other_id).array[:] = 0
    table.write_to_file(str(mtz))
    scan = _scan(model, mtz)
    marks = source_landmarks(model, scan, {"focus": ["G", 3, ""]})
    with pytest.raises(ValueError, match="disambiguate"):
        density_scenes(model, mtz, scan, marks, main=("MAIN", "PHMAIN"))
    panel = density_scenes(model, mtz, scan, marks, main=("MAIN", "PHMAIN", main_id))["focus"]
    assert panel["blue"] and panel["blue"] != panel["green"]
    with pytest.raises(ValueError, match="basis"):
        density_scenes(model, mtz, scan, {"x": dict(marks["focus"], basis=np.diag([1, 1, -1]))})
    bad_scan = dict(scan, map=dict(scan["map"], sigma=0))
    with pytest.raises(ValueError, match="normalization"):
        density_scenes(model, mtz, bad_scan, marks)
    with pytest.raises(ValueError, match="model differs"):
        source_landmarks(write_model(tmp_path / "different.pdb", shift=1), scan, {})
    with pytest.raises(ValueError, match="coefficients differ"):
        density_scenes(model, write_map(tmp_path / "different.mtz"), scan, marks)


def test_explicit_coordinate_transform_moves_the_contour_with_its_atom(tmp_path):
    mtz = write_map(tmp_path / "difference.mtz")
    shifted = write_model(tmp_path / "shifted.pdb", shift=12)
    lines = shifted.read_text().splitlines(keepends=True)
    scale = []
    for i in range(3):
        a, b, c = np.eye(3)[i] / 48
        scale.append(f"SCALE{i + 1}    {a:10.6f}{b:10.6f}{c:10.6f}     {(-.25 if i == 0 else 0):10.5f}\n")
    shifted.write_text("".join([lines[0], *scale, *lines[1:]]))
    scan = _scan(shifted, mtz)
    marks = source_landmarks(shifted, scan, {"blob": ["G", 2, ""]})
    scene = density_scenes(shifted, mtz, scan, marks)["blob"]
    assert scene["red"] and not scene["green"]
    assert not any(a[4] == "O3′" for a in scene["atoms"])
    points = np.frombuffer(base64.b64decode(scene["red"]), "<i2").reshape(-1, 3) / 1000
    assert np.linalg.norm(points.mean(axis=0)) < .5


def test_ambiguous_phosphorus_cannot_anchor_a_scene(tmp_path):
    model, mtz = write_model(tmp_path / "source.pdb"), write_map(tmp_path / "difference.mtz")
    st = gemmi.read_structure(str(model))
    site = st[0][0][1]
    atom = site.find_atom("P", "*")
    atom.altloc, atom.occ = "A", .6
    alternative = atom.clone()
    alternative.altloc, alternative.occ = "B", .4
    alternative.pos.x += 1
    site.add_atom(alternative)
    st.write_pdb(str(model))
    scan = _scan(model, mtz)
    marks = source_landmarks(model, scan, {"split": ["G", 2, ""], "good": ["G", 3, ""]})
    assert "unavailable" in marks["split"]
    scenes = density_scenes(model, mtz, scan, marks)
    assert set(scenes["split"]) == {"unavailable"} and scenes["good"]["green"]
