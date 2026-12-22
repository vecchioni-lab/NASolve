"""Early trial order may use original working amplitudes, never the held-out amplitudes or fitted R values."""
from hashlib import sha256
import json

import pytest

from nasolve.cli import main
from nasolve.pre_mr_reflections import OriginalFlags, select_work

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")


def experiment(tmp_path, *, work=72, flat=False, test=10):
    m = gemmi.Mtz(with_base=True)
    m.spacegroup = gemmi.find_spacegroup_by_name("P 1")
    m.set_cell_for_all(gemmi.UnitCell(55, 56, 57, 90, 90, 90))
    d = m.add_dataset("original")
    for name, kind in (("Fo", "F"), ("sFo", "Q"), ("flags", "I")):
        m.add_column(name, kind, d.id)
    rows = [[1 + i % 5, (i // 5) % 5, i // 25 + 1,
             21 if flat else 15 + i % 17, 1, i % 7 + 1] for i in range(work)]
    rows.append([3, 8, 4, test, 1, 0])
    m.set_data(np.asarray(rows, dtype=np.float32))
    path = tmp_path / "input.mtz"
    m.write_to_file(str(path))
    return path, select_work(path, OriginalFlags("Fo", "sFo", "flags", 0))


def position(tmp_path, turn, x, *, setting="P 1"):
    p = tmp_path / str(turn)
    p.mkdir()
    model = p / "unrepaired.cif"
    content = (f"CRYST1   55.000   56.000   57.000  90.00  90.00  90.00 {setting:<11}\n"
               f"ATOM      1  P    DA A   1    {x:8.3f}  12.000   6.000  1.00 40.00           P  \n"
               "ATOM      2  C1'  DA A   1      24.100  31.600  12.000  1.00 40.00           C  \nEND\n")
    gemmi.read_pdb_string(content).make_mmcif_document().write_file(str(model))
    record = p / "construction.json"
    record.write_text(json.dumps({"model": {"path": model.name, "sha256": sha256(model.read_bytes()).hexdigest()}}))
    return dict(minimum=1, rotation_degrees=turn, step=0, path=str(record.relative_to(tmp_path)),
                status="REQUIRES_REPAIR", sha256=sha256(record.read_bytes()).hexdigest())


def test_work_order_replays_the_placed_model_and_ignores_test_amplitudes(tmp_path):
    from nasolve.pre_mr_trace_order import work_order
    rows = [position(tmp_path, a, x) for a, x in [(0, 17.), (120, 20.), (240, 17.)]]
    obs, proof = experiment(tmp_path)
    original = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    first = work_order(tmp_path, rows, obs, proof)
    assert first["status"] == "MEASURED" and first["work"] == 72 and first["withheld"] == 1
    assert {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == original
    by_turn = {r["rotation_degrees"]: r for r in first["trials"]}
    assert by_turn[0]["rank"] == by_turn[240]["rank"] != by_turn[120]["rank"]
    assert len(by_turn[0]["shell_cc"]) == 6
    scores = [r["mean_shell_cc"] for r in first["trials"]]
    assert scores == sorted(scores, reverse=True)
    assert scores[0] == pytest.approx(np.mean(first["trials"][0]["shell_cc"]))
    new, altered = experiment(tmp_path, test=1000000)
    assert altered["source_sha256"] != proof["source_sha256"]
    assert work_order(tmp_path, rows, new, altered)["trials"] == first["trials"]
    with pytest.raises(ValueError, match="selection|observations"):
        work_order(tmp_path, rows, new, proof)


@pytest.mark.parametrize("work,flat", [(59, False), (72, True)])
def test_missing_work_variation_cannot_silently_rank(tmp_path, work, flat):
    from nasolve.pre_mr_trace_order import work_order
    rows = [position(tmp_path, 0, 10.)]
    obs, proof = experiment(tmp_path, work=work, flat=flat)
    result = work_order(tmp_path, rows, obs, proof)
    assert result["status"] == "UNASSESSED"
    assert result["trials"][0]["reason"] and result["trials"][0]["rank"] is None


def test_preserve_unmeasurable_trial_and_refuse_changed_input(tmp_path):
    from nasolve.pre_mr_trace_order import work_order
    rows = [position(tmp_path, 0, 14.), position(tmp_path, 120, 19., setting="P 2"),
            dict(minimum=1, rotation_degrees=240, step=0, status="NO_SEED", reason="no bridge")]
    obs, proof = experiment(tmp_path)
    result = work_order(tmp_path, rows, obs, proof)
    assert result["status"] == "PARTIAL"
    good, wrong, missing = result["trials"]
    assert good["rank"] == 1 and wrong["rank"] is missing["rank"] is None
    assert "setting" in wrong["reason"] and "no bridge" in missing["reason"]
    (tmp_path / "0/unrepaired.cif").write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        work_order(tmp_path, rows, obs, proof)


@pytest.mark.parametrize("extra", [[], ["--observed-mtz", "obs"], ["--cuts", "new"]])
def test_score_needs_both_coordinates_and_original_observations(tmp_path, capsys, extra):
    assert main(["premr", "trace", str(tmp_path), "--run", "1", "--rank", "1",
                 "--score-work", *extra]) == 2
    error = capsys.readouterr().err
    assert "requires --cuts and --observed-mtz" in error
    assert not list(tmp_path.iterdir())


def test_work_shells_break_resolution_ties_by_signed_index():
    from nasolve.pre_mr_trace_order import _correlations
    # Every shell boundary runs through one resolution tie. A different file order
    # must result in the same correlations on the same signed indices.
    class Coefficients:
        nreflections = 72
        def make_d_array(self):
            return np.ones(self.nreflections)

    table = Coefficients()
    i = np.arange(table.nreflections, dtype=float)
    table.array = np.column_stack((i % 3, i % 4, i - 36, i % 5, i * 0 + 1, i % 7, i * 0))
    original = _correlations(table)
    table.array = table.array[::-1]
    assert _correlations(table) == original
    table.array[0, 5] = np.nan
    with pytest.raises(ValueError, match="finite"):
        _correlations(table)


def test_refuse_changed_construction_before_ordering(tmp_path):
    from nasolve.pre_mr_trace_order import work_order
    rows = [position(tmp_path, 0, 14.)]
    obs, proof = experiment(tmp_path)
    (tmp_path / rows[0]["path"]).write_text("{}")
    with pytest.raises(ValueError, match="construction record changed"):
        work_order(tmp_path, rows, obs, proof)


def test_reach_first_never_calculates_deferred_scores_but_checks_all_files(tmp_path, monkeypatch):
    from nasolve import pre_mr_trace_order as module
    trials = [position(tmp_path, a, x) for a, x in [(0, 14.), (120, 19.), (240, 17.)]]
    obs, proof = experiment(tmp_path)
    full = module.work_order(tmp_path, trials, obs, proof)
    original, calls = module.placed_work_phases, []

    def counted(model, *args):
        calls.append(model.parent.name)
        return original(model, *args)

    monkeypatch.setattr(module, "placed_work_phases", counted)
    quick = module.work_order(tmp_path, trials, obs, proof, deferred={(1, 120, 0)})
    assert quick["status"] == "PARTIAL" and calls == ["0", "240"]
    scores = {r["rotation_degrees"]: r["shell_cc"] for r in full["trials"]}
    assert quick["trials"][-1]["reason"] and quick["trials"][-1]["rank"] is None
    for r in quick["trials"][:-1]:
        assert r["shell_cc"] == scores[r["rotation_degrees"]]
    (tmp_path / "120/unrepaired.cif").write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        module.work_order(tmp_path, trials, obs, proof, deferred={(1, 120, 0)})
