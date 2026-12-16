"""Two complete, independently verified repeat searches must differ only by shape."""
import json

import pytest

from nasolve.cli import main
from .test_pre_mr import work_mtz
from .test_pre_mr_borrow import recipient, evidence, borrow_args
from .test_pre_mr_placements import install_test_launcher

gemmi = pytest.importorskip("gemmi")


@pytest.fixture
def matched(recipient, tmp_path, monkeypatch, request):
    from nasolve import pre_mr_borrow

    descriptor = tmp_path / "repeat.json"
    body = "body_002"   # original physical ID, although the packet renumbers it body_001
    assert main(["premr", "repeat", "--parts", str(recipient), "--centre", "G",
                 "--body", body, "--out", str(descriptor)]) == 0
    mtz = work_mtz(tmp_path / "work.mtz")
    data = gemmi.read_mtz_file(str(mtz))
    data.spacegroup = gemmi.find_spacegroup_by_name("P 3")
    data.set_cell_for_all(gemmi.UnitCell(60, 60, 90, 90, 90, 120))
    inputs = ["--work-mtz", str(mtz)]
    if getattr(request, "param", None) == "observed":
        import numpy as np
        data.add_column("FreeR_flag", "I")
        data.set_data(np.array([[1, 2, 3, 10, 1, 5], [1, 2, 4, 12, 1, 0]], dtype="float32"))
        inputs = ["--observed-mtz", str(mtz), "--free-label", "FreeR_flag", "--test-flag-value", "0"]
    data.write_to_file(str(mtz))
    donor = evidence(recipient, .11)
    monkeypatch.setattr(pre_mr_borrow, "read_donor", lambda *_: donor)
    shape = tmp_path / "shape"
    args = borrow_args(recipient, shape)
    args[args.index("--body") + 1] = body
    assert main(args) == 0
    install_test_launcher(tmp_path, monkeypatch, "rigid-triangle")

    def make(name, bent, changed=False):
        packet = tmp_path / name
        options = ["--bent-body", body, str(shape)] if bent else []
        if changed:
            data.column_with_label("F").array[0] += 0.5
            data.write_to_file(str(mtz))
        assert main(["premr", "prepare", "--parts", str(recipient), "--asu-repeat", str(descriptor),
                     *options, *inputs, "--out", str(packet)]) == 0
        assert main(["premr", "run", str(packet)]) == 0
        return packet

    return make("original", False), make("curved", True), make


def command(parent, trial):
    return ["premr", "compare-repeats", str(parent), str(trial), "--straight-run", "1", "--bent-run", "1"]


def test_complete_comparison_covers_all_states_moves_and_replays(matched, tmp_path, capsys):
    original, curved, _ = matched
    dest = tmp_path / "duplexes"
    assert main([*command(original, curved), "--out", str(dest)]) == 0
    text = capsys.readouterr().out
    assert text.count("short contacts between arms") == 2
    assert text.count("of 5 crossings in range") == 2
    assert text.count("RECONSTRUCTION_REQUIRED") == 2
    report = json.loads((dest / "comparison.json").read_bytes())
    assert report["schema"] == "nasolve.pre-mr-repeat-comparison/1"
    limits = report["limits"]["backbone_reach"]
    assert limits["family"] == "DNA" and len(limits["reference_sha256"]) == 64
    assert limits["O3_O5_max_A"] == pytest.approx(2.6731446164)
    assert limits["C3_C5_max_A"] == pytest.approx(5.6470446164)
    assert report["motion"]["donor"] == "donor"
    assert report["motion"]["anchor_slot"] == 6
    assert report["comparison_scope"] == "placement_and_reconstruction_review"
    assert report["work"]["count"] > 0
    for role in ("straight", "bent"):
        ranks = report[role]["ranks"]
        assert [row["rank"] for row in ranks] == [1, 2]
        for row in ranks:
            assert row["same_signed_indices"] is True
            images = row["assemblies"]
            assert images[row["closest_index"]]["maximum_A"] == min(v["maximum_A"] for v in images)
            assert len({arm["operation"] for arm in images}) == 2
            for assembly in images:
                assert len(assembly["backbone_links"]) == 53
                assert len(assembly["crossovers"]) == 5
                assert assembly["opening"]["at_junction"]
                assert assembly["opening"]["after"] == 18
                assert assembly["opening"]["O3_O5_A"] > 0
                assert "reach" not in assembly["opening"]
                assert all("reach" not in x for x in assembly["backbone_links"])
                for link in assembly["crossovers"]:
                    measure = link["reach"]
                    assert measure["carbon_floor_A"] == pytest.approx(
                        max(0, (measure["C3_C5_A"] - limits["C3_C5_max_A"]) / 2))
                    assert measure["oxygen_floor_A"] == pytest.approx(
                        max(0, (measure["O3_O5_A"] - limits["O3_O5_max_A"]) / 2))
                assert all(link["after"] != 18 for link in assembly["backbone_links"])
                assert len(assembly["sites"]) == 60
                assert len(assembly["images"]) == 3
                assert len(assembly["terminal_phosphates_removed"]) == 1
                assert assembly["maximum_A"] == max(x["distance_A"] for x in assembly["crossovers"])
                assert assembly["maximum_A"] > 2.1
                assert assembly["status"] == "RECONSTRUCTION_REQUIRED"
    expected = dest / "index.html"
    raw = expected.read_bytes()
    assert b'id="allowance"' in raw and b'id="rebuild"' in raw
    assert b"comparison.json" in raw and b"3 junctions" in raw
    assert not any(str(tmp_path).encode() in p.read_bytes() for p in dest.iterdir())
    assert main([*command(original, curved), "--out", str(dest)]) == 2
    moved = tmp_path / "moved"
    moved.mkdir()
    old, new = (path.rename(moved / path.name) for path in (original, curved))
    dest.rename(moved / "report")
    checked = [*command(old, new), "--check", str(moved / "report")]
    assert main(checked) == 0
    page = moved / "report/index.html"
    page.write_bytes(raw + b" ")
    assert main(checked) == 2
    assert page.read_bytes() == raw + b" "


def test_bridge_movement_is_a_lower_bound_and_does_not_depend_on_current_phosphorus():
    from nasolve.pre_mr_repeat_geometry import _reach

    limits = {"C3_C5_max_A": 6., "O3_O5_max_A": 3.}
    start = {"C3": [0., 0., 3.], "O3": [1., 2., 0.]}
    end = {"C5": [6., 8., 3.], "O5": [1., 2., 7.], "P": [40., 20., 25.]}
    m = _reach(start, end, limits)
    assert m == {"C3_C5_A": 10., "O3_O5_A": 7., "carbon_floor_A": 2., "oxygen_floor_A": 2.}
    end.update(C5=[1., 2., 3.], O5=[1., 2., 3.])
    within = _reach(start, end, limits)
    assert within["carbon_floor_A"] == within["oxygen_floor_A"] == 0


def test_do_not_compare_different_work_or_two_parents(matched, tmp_path):
    first, second, make = matched
    changed = make("changed", True, True)
    for a, b in [(first, first), (second, first), (first, changed)]:
        dest = tmp_path / "refusal"
        assert main([*command(a, b), "--out", str(dest)]) == 2
        assert not dest.exists()


def test_reject_tamper_to_even_a_secondary_rank(matched, tmp_path):
    first, second, _ = matched
    model = second / "searches/run_001/PHASER.2.pdb"
    model.write_bytes(model.read_bytes() + b" ")
    dest = tmp_path / "blocked"
    assert main([*command(first, second), "--out", str(dest)]) == 2
    assert not dest.exists()


def test_one_unmeasured_extra_map_row_cannot_hide_behind_symmetry(matched, monkeypatch, tmp_path):
    from nasolve import pre_mr_repeat_comparison as reader

    first, second, _ = matched
    read = reader.read_written_poses

    def extra(*args, **kwargs):
        result, poses = read(*args, **kwargs)
        poses[-1]["map_frame"]["reflections"] += 1
        return result, poses

    monkeypatch.setattr(reader, "read_written_poses", extra)
    output = tmp_path / "unmatched"
    assert main([*command(first, second), "--out", str(output)]) == 2
    assert not output.exists()


@pytest.mark.parametrize("matched", ["observed"], indirect=True)
def test_reopen_rechecks_flags_when_requested(matched, tmp_path):
    first, second, _ = matched
    out = tmp_path / "cohort"
    mtz = tmp_path / "work.mtz"
    args = [*command(first, second), "--observed-mtz", str(mtz)]
    assert main([*args, "--out", str(out)]) == 0
    assert json.loads((out / "comparison.json").read_bytes())["work"]["original_flags_rechecked"]
    assert main([*args, "--check", str(out)]) == 0
    data = gemmi.read_mtz_file(str(mtz))
    data.column_with_label("FreeR_flag").array[0] = 0
    data.write_to_file(str(mtz))
    assert main([*args, "--check", str(out)]) == 2


def test_unknown_program_versions_cannot_confirm_a_match(matched, tmp_path, monkeypatch):
    from nasolve import pre_mr_repeat_comparison as reader

    first, second, _ = matched
    read = reader.read_written_poses

    def missing(*args, **kwargs):
        result, poses = read(*args, **kwargs)
        result["phaser_version"] = None
        return result, poses

    monkeypatch.setattr(reader, "read_written_poses", missing)
    output = tmp_path / "bad"
    assert main([*command(first, second), "--out", str(output)]) == 2
    assert not output.exists()
