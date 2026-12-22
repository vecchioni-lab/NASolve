"""The public training experiment is tied to its drawing and original flags."""
import json
from pathlib import Path

import pytest

from nasolve.cli import main

INPUT = Path(__file__).resolve().parents[1] / "examples" / "899" / "inputs"


def test_training_case_has_no_implicit_run(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(SystemExit):
        main(["solve", "899"])
    assert not list(tmp_path.iterdir())
    assert "--auto" in capsys.readouterr().err


def test_training_preparation_uses_only_the_drawing_and_signed_work(tmp_path, monkeypatch):
    pytest.importorskip("gemmi")
    from nasolve.training_899 import prepare, read_plan
    from nasolve.pre_mr_reflections import indexed_amplitudes
    import gemmi

    monkeypatch.chdir(tmp_path)
    out = tmp_path / "lab's trial"
    out.mkdir()
    details = prepare(INPUT, out)
    assert (details["work"], details["withheld"]) == (2228, 136)
    assert {p.name for p in out.iterdir()} == {"target.fa", "drawing.json", "work.mtz"}
    plan, drawing, pairs = read_plan(out)
    assert len(pairs) == 57 and len({site for pair in pairs for site in pair}) == 114
    assert drawing.starts["G"] == 1 and drawing.strands["G"].startswith("ATCC")
    assert [p["axis"] for p in plan] == list("BDF")
    assert len(drawing.donors) == 6
    actual = gemmi.read_mtz_file(str(out / "work.mtz"))
    assert actual.column_labels() == ["H", "K", "L", "F", "SIGF"]
    expected = gemmi.read_mtz_file(str(INPUT / "9N.mtz"))
    assert indexed_amplitudes(actual, "F", "SIGF") == {
        tuple(map(int, row[:3])): tuple(row[3:5]) for row in expected.array if row[5] != 0
    }


@pytest.mark.parametrize("name", ["drawing.json", "9N.mtz"])
def test_training_refuses_relabelled_or_edited_inputs(tmp_path, name):
    from nasolve.training_899 import prepare
    out = tmp_path / "work"
    out.mkdir()
    for filename in ("9N.mtz", "drawing.json"):
        (tmp_path / filename).write_bytes((INPUT / filename).read_bytes())
    (tmp_path / name).write_bytes(b"modified")
    with pytest.raises(ValueError, match="original"):
        prepare(tmp_path, out)
    assert not list(out.iterdir())


def test_training_recipe_does_not_switch_off_purges_or_clone_a_rod():
    from nasolve.training_899 import search_recipe
    text = search_recipe()
    assert text.count("copies = 1") == 3
    assert text.count("purge_") == 2 and "enable = False" not in text
    assert "tncs.use = False" in text
    assert "jobs = 1" in text and "nres = 126" in text


def test_training_restraints_are_internal_only(tmp_path):
    pytest.importorskip("gemmi")
    pytest.importorskip("scipy")
    from nasolve.training_899 import prepare, read_plan
    from nasolve.training_fit import restraint_text
    prepare(INPUT, tmp_path)
    _, design, pairs = read_plan(tmp_path)
    text, inside, stacks = restraint_text(design, pairs)
    assert len(stacks) == 113
    assert len(inside) == 57
    assert all(int(name.split(":")[1]) > 2 or name[0] == "G" for row in inside for name in row)
    assert text.count("parallelity {") == 170
    assert text.count("bond {") == 148 and text.count("angle {") == 250
    with pytest.raises(ValueError):
        restraint_text(design, pairs[1:] + [pairs[1]])


def test_training_reopen_after_move_and_reject_drift(tmp_path, monkeypatch, capsys):
    pytest.importorskip("gemmi")
    pytest.importorskip("scipy")
    import nasolve.training_session as session
    called = []
    def work(stage, lab, folder, args):
        called.append(stage)
        (folder / "result").write_text(stage)
        if stage == "place":
            return {"score_kind": "TFZ", "llg": 10., "tfz": 2.}
        return {"assignments": 1, "bridges": 3}
    monkeypatch.setattr(session, "_step", work)
    out = tmp_path / "old"
    assert main(["solve", "899", "--through", "place", "--out", str(out)]) == 0
    moved = out.rename(tmp_path / "new lab")
    cmd = ["solve", "899", "--out", str(moved)]
    assert main(cmd + ["--check"]) == 0
    assert main(cmd + ["--through", "build"]) == 0
    assert main(cmd + ["--through", "build"]) == 0
    assert called == ["place", "build"]
    (moved / "place/.DS_Store").write_bytes(b"Finder window state")
    assert main(cmd + ["--check"]) == 0
    (moved / "place/result").write_text("changed")
    assert main(cmd + ["--auto"]) == 2
    assert main(cmd + ["--check"]) == 2
    assert not (moved / "repair").exists()
    assert "HOLD" in capsys.readouterr().out



def test_automatic_route_ranks_directed_paths_before_repair_and_holds_ties():
    from nasolve.training_899 import shortlist
    def candidate(name, span, register=None):
        return dict(id=name, spans=[span] * 6, register=register or name)
    rows = [candidate("bottom", 13.), candidate("top", 8.), candidate("alternative", 8.1, "top"),
            candidate("A", 11.), candidate("B", 10.), candidate("C", 11.05)]
    assert shortlist(rows) == ["top", "B", "A"]
    rows.append(candidate("tie", 11.002))
    with pytest.raises(ValueError, match="tie"):
        shortlist(rows)



def test_auto_owns_its_registers_and_reuses_only_the_pose(tmp_path, monkeypatch, capsys):
    pytest.importorskip("gemmi")
    pytest.importorskip("scipy")
    from nasolve import training_session as session, training_899 as lesson
    calls = []
    rows = [{"id": i, "register": str(i), "spans": [float(i)] * 6} for i in (5, 3, 4, 1)]
    monkeypatch.setattr(lesson, "offers", lambda folder: rows)
    def work(stage, lab, folder, args, *, choice=None, place=None):
        calls.append((stage, choice))
        (folder / "result").write_text(stage)
        if stage == "place":
            return {"score_kind": "TFZ", "llg": 10., "tfz": 2.}
        if stage == "repair":
            return {"model": "result"}
        if stage == "fit":
            return {"summary": "example", "Rwork": .42, "work": 2228}
        return {"assignments": 4, "bridges": 3}
    monkeypatch.setattr(session, "_step", work)
    out = tmp_path / "a"
    cmd = ["solve", "899", "--out", str(out)]
    assert main(cmd + ["--auto"]) == 0
    assert [k for s, k in calls if s == "build"] == [1, 3, 4]
    assert not (out / "build").exists()
    assert main(cmd + ["--auto"]) == 0
    assert main(cmd + ["--through", "build"]) == 0
    assert [k for s, k in calls if s == "build"] == [1, 3, 4, None]
    assert calls.count(("place", None)) == 1
    out = out.rename(tmp_path / "moved")
    cmd[-1] = str(out)
    assert main(cmd + ["--check"]) == 0
    (out / "auto/rank-2/fit/.DS_Store").write_bytes(b"Finder")
    assert main(cmd + ["--check"]) == 0
    (out / "auto/rank-2/fit/result").write_text("changed")
    assert main(cmd + ["--check"]) == 2
    assert main(cmd + ["--auto"]) == 2
    assert "HOLD" in capsys.readouterr().out


def test_edited_training_summary_cannot_advance(tmp_path, monkeypatch):
    pytest.importorskip("gemmi")
    pytest.importorskip("scipy")
    import nasolve.training_session as session
    def simulate(stage, lab, folder, args):
        (folder / "some").write_text("file")
        return {"score_kind": "TFZ", "tfz": 2, "llg": 9}
    monkeypatch.setattr(session, "_step", simulate)
    out = tmp_path / "new"
    assert main(["solve", "899", "--out", str(out), "--through", "place"]) == 0
    path = out / "place/complete.json"
    saved = json.loads(path.read_text())
    saved["result"]["llg"] = 1000
    path.write_text(json.dumps(saved))
    assert main(["solve", "899", "--out", str(out), "--check"]) == 2



def test_training_flags_membership_and_one_common_observation_scale(tmp_path):
    import copy
    gemmi = pytest.importorskip("gemmi")
    from nasolve.training_fit import _observation_scale
    from nasolve.training_899 import prepare
    prepare(INPUT, tmp_path)
    m = gemmi.read_mtz_file(str(tmp_path / "work.mtz"))
    source = [[*map(int, r[:3]), float(r[3]), float(r[4]), False] for r in m.array]
    assert _observation_scale(source, m, True) == 1
    rows = [[*r[:3], r[3]*14.95, r[4]*14.95, False] for r in reversed(source)]
    assert _observation_scale(rows, m, False) == pytest.approx(14.95)
    with pytest.raises(ValueError):
        _observation_scale(rows, m, True)
    for c in (0, 3, 4, 5):
        altered = copy.deepcopy(rows)
        altered[-1][c] += 1
        with pytest.raises(ValueError):
            _observation_scale(altered, m, False)
    with pytest.raises(ValueError):
        _observation_scale(rows[:-1] + rows[:1], m, False)


def test_native_k1_can_explain_only_one_global_multiplier():
    np = pytest.importorskip("numpy")
    from nasolve.topostitch_helix import _check_printed_factors
    fields = {k: np.ones(3, dtype=float) for k in ("K_ISOTROPIC", "K_ANISOTROPIC", "FCALC", "FMODEL")}
    fields.update({k: np.zeros(3) for k in ("K_MASK", "FMASK", "PHIFCALC", "PHIFMASK", "PHIFMODEL")})
    combined = fields["FCALC"].astype(complex)
    fields["FMODEL"] *= 1.125
    def read(k):
        return _check_printed_factors(fields.get, fields["FMODEL"], np.ones(3), combined,
                                      fields["PHIFMODEL"], 1., k1=k)
    assert read(1.125)["printed_Rwork"] == pytest.approx(.125)
    with pytest.raises(ValueError):
        read(1.)
    fields["FMODEL"][2] += .001
    with pytest.raises(ValueError):
        read(1.125)


def test_matched_899_policy_and_named_close_contact():
    from nasolve.training_fit import CYCLES, _short_warning

    assert "number_of_macro_cycles = 5\n" in CYCLES
    assert "max_number_of_iterations = 200\n" in CYCLES
    assert "wxc_scale = 0.1\n" in CYCLES and "tls" not in CYCLES
    assert "optimize_xyz_weight = False" in CYCLES
    assert "optimize_adp_weight = False" in CYCLES
    assert "nproc = 1" in CYCLES
    assert _short_warning({"closest": None}) == ""
    pair = {"atoms": [["F", 8, "O4"], ["G", 22, "N6"]], "distance_A": 1.199037}
    warning = _short_warning({"closest": pair})
    assert "F8 O4" in warning and "G22 N6" in warning
    assert "1.199 Å" in warning and "clash" in warning.lower()
