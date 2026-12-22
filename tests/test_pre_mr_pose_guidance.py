"""The pose viewer can lead to a drawing check without promoting an arm placement."""
import json
from pathlib import Path
import shlex

import pytest

from nasolve import pre_mr_pose
from nasolve.cli import main
from nasolve.pre_mr import _reference
from .test_pre_mr_stitch_register import drawing


def test_translational_ncs_advice_checks_full_body_and_current_files(tmp_path, capsys):
    from nasolve.pre_mr_placements import _pose
    from nasolve.pre_mr_pose_guidance import show_repeated_body

    atom = "ATOM      1  C1'  DA A   1       1.000   2.000   3.000  1.00 20.00           C\n"
    source, model = tmp_path / "input.pdb", tmp_path / "out.pdb"
    source.write_text(atom)
    poses = [f"a EULER 0 0 0 FRAC {i} 0 0" for i in (0, 0.3)]
    header = "REMARK RFZ=4 +TNCS PAK=7 LLG=46\n" + "".join(f"REMARK ENSEMBLE {p}\n" for p in poses)
    model.write_text(header + atom + atom.replace(" A   1", " B   1"))
    row = dict(poses=list(map(_pose, poses)), rank=2, nucleotides=2, model=_reference(model, tmp_path))
    result = dict(status="OUTPUT_REVIEW", placements=[row])
    body = dict(id="a", nucleotides=1, model=_reference(source, tmp_path))
    search = dict(target_nucleotides=1, target_copies=1, bodies=[body])

    def shows(**kwargs):
        show_repeated_body(tmp_path, result, {**search, **kwargs})
        return bool(capsys.readouterr().out)

    assert shows()
    assert not shows(target_copies=2)
    assert not shows(target_nucleotides=2)
    assert not shows(bodies=[body, body])
    source.write_text(atom + "END\n")
    assert not shows()
    source.write_text(atom)
    model.write_text(model.read_text() + "END\n")
    assert not shows()


@pytest.fixture
def placement(tmp_path, monkeypatch):
    packet = tmp_path / "A lab's $trial"
    packet.mkdir()
    drawing(packet, y="ACACAC")
    receipt = packet / "bend-body_002.json"
    receipt.write_text(json.dumps({"motion": {"turn_degrees": -25, "azimuth_degrees": 270,
                                               "anchor_slot": 3, "windows": [[1, 2], [4, 6]]}}))
    bend = {"receipt_sha256": _reference(receipt, packet)["sha256"]}
    report = {
        "schema": "nasolve.pre-mr-pose/5", "map_frame": {"space_group": "P 1"},
        "target": _reference(packet / "target.txt", packet), "target_copies": 1, "target_nucleotides": 24,
        "sources": {f.name: _reference(f, packet) for f in (packet / "layout.json", receipt)},
        "bent_bodies": {"body_002": bend}, "unplaced_bodies": [],
        "bodies": [
            dict(id="body_001", library_body="body_002", axis="Y", nucleotides=12, bend=bend,
                 max_error_A=0, matched_heavy_atoms=240),
            dict(id="body_002", library_body="body_001", axis="X", nucleotides=12,
                 max_error_A=0, matched_heavy_atoms=240),
        ],
        "strand_crossings": [{"strand": s, "after": 3, "as_written_distance_A": d}
                             for s, d in (("A", 16.1251), ("C", 21.37))],
    }
    monkeypatch.setattr(pre_mr_pose, "read_pose", lambda *args, **kwargs: report)
    return packet, report, ["premr", "pose", str(packet), "--run", "1", "--rank", "1"]


def test_pose_prints_each_reciprocal_design_check_once_and_preserves_saved_pose(placement, tmp_path, capsys, monkeypatch):
    packet, report, args = placement
    original = pre_mr_pose.report_bytes(report)
    out = tmp_path / "saved pose.json"
    assert main(args + ["--out", str(out)]) == 0
    text = capsys.readouterr().out
    assert out.read_bytes() == original
    assert "for inspection" in text and "drawing only" in text
    assert "arm Y" in text and "-25°" in text and "270°" in text
    assert "anchor 3" in text and "1–2, 4–6" in text
    assert "16.13 Å" in text and "21.37 Å" in text and "as written" in text
    assert text.count("NONCANONICAL_PAIRS") == 2
    command, = [line.strip() for line in text.splitlines() if "nasolve premr stitch-register" in line]
    executable, *words = shlex.split(command)
    assert executable == "nasolve" and words[words.index("--after") + 1] == "A:3"
    destination = Path(words[words.index("--out") + 1])
    assert not destination.exists() and not destination.is_relative_to(packet.resolve())
    monkeypatch.chdir(tmp_path.parent)
    assert main(words) == 0
    assert (destination / "register.json").is_file()
    capsys.readouterr()
    assert main(args) == 0
    second, = [line.strip() for line in capsys.readouterr().out.splitlines() if "nasolve premr stitch-register" in line]
    assert shlex.split(second)[:-1] == shlex.split(command)[:-1]
    assert not Path(shlex.split(second)[-1]).exists()


@pytest.mark.parametrize("case", ["partial", "subset", "missing", "nonreciprocal", "multiple", "repeat", "core"])
def test_pose_omits_unsupported_followups(placement, case, capsys):
    packet, report, args = placement
    if case == "partial":
        report["unplaced_bodies"] = ["body_002"]
    elif case == "subset":
        report["bodies"].pop()
    elif case == "missing":
        report["strand_crossings"][1]["as_written_distance_A"] = None
    elif case == "nonreciprocal":
        report["strand_crossings"][0]["after"] = 2
    elif case == "multiple":
        report["target_copies"] = 2
    elif case == "repeat":
        report["asu_repeat"] = {}
    else:
        report["paired_core"] = {}
    assert main(args) == 0
    text = capsys.readouterr().out
    assert "for inspection" in text
    assert "nasolve premr" not in text
    if case == "repeat":
        assert "pose --repeat-orbits" in text
        assert "body_001 (parts body_002), arm Y" in text
        assert "compare-repeats" in text
        assert "as written, unmeasured" not in text


def test_tied_operators_each_get_their_own_full_command(tmp_path, capsys):
    from types import SimpleNamespace
    from nasolve.pre_mr_pose_guidance import show_repeat_images
    args = SimpleNamespace(packet=tmp_path / "packet", observed_mtz=None, run=1, rank=4)
    pair = ["-y,x-y,z", "-y+1,x-y,z"]
    pose = {"asu_repeat": {}, "repeat_orbits": {
        "coordinate_basis": "written", "by_operation": [
            {"distances_A": [2., 3.], "generator": pair[0], "tied_generators": pair[1:]}]}}
    show_repeat_images(args, pose)
    commands = [shlex.split(line.strip()) for line in capsys.readouterr().out.splitlines()
                if line.strip().startswith("nasolve ")]
    assert [next(a for a in cmd if a.startswith("--generator=")) for cmd in commands] == [
        "--generator=" + g for g in pair]
    assert commands[0][-1] != commands[1][-1]
