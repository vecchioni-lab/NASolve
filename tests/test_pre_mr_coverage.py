"""Fixed-cost repair invitations, including ties, missing data and true contests."""
import copy
import json

import pytest

from nasolve import pre_mr_cut_order as policy
from nasolve import pre_mr_shortlist as panel


def row(name, path, rms, cc, label=None):
    return dict(id=name, register=path, chemical=label or name,
                spans=None if rms is None else [rms] * 6,
                shell_cc=None if cc is None else [cc] * 6)


def trials():
    return [row("a", "short", 8., .40), row("b", "short", 8., .39),
            row("c", "short", 8., .45), row("d", "next", 9., .41),
            row("e", "far", 12., .56), row("f", "other", 10., .40)]


def order(rows, limit=3, **kwargs):
    return policy.schedule(rows, version="coverage-0.1.0", limit=limit, **kwargs)


def test_buy_two_different_registers_then_compare_labels():
    rows = trials()
    before = copy.deepcopy(rows)
    assert policy.CURRENT == "register-0.1.0"
    assert policy.schedule(rows)["proposals"] == ["c"]
    assert policy.schedule(rows, version=policy.LABELS)["proposals"] == ["a", "b", "c"]
    assert policy.schedule(rows, version=policy.LEGACY)["proposals"] == ["e", "c", "d"]
    r = order(rows)
    assert r["first"] == r["proposals"] == ["c", "e", "a"]
    assert r["selected"] is None and r["registers"] == 4
    assert r["coverage"]["registers_offered"] == 2
    assert [v["basis"] for v in r["coverage"]["rounds"][:3]] == ["reach", "work", "label"]
    assert r["coverage"]["next_register"] == {"offers": ["d"], "extra_models": 1}
    assert order(rows, 2)["coverage"]["next_register"] == {"offers": ["d"], "extra_models": 2}
    assert order(rows, distinct=True)["proposals"] == ["c", "e", "d"]
    assert set(order(rows, 10, distinct=True)["proposals"]) == set("cdef")
    assert order(rows, 10)["proposals"] == list("ceadbf")
    assert order(rows, 10)["coverage"]["next_register"] is None
    assert rows == before


def test_agreement_protects_new_reach_and_does_not_buy_an_alias():
    rows = trials()
    rows[2]["shell_cc"] = [.60] * 6
    rows += [row("z", "short", 8., .60, "c")]
    for deck in [rows, rows[::-1]]:
        r = order(deck)
        assert r["proposals"] == list("cda")
        assert r["coverage"]["aliases"] == {"c": ["z"]}
        assert len(set(r["order"])) == len(deck) and r["order"][-1] == "z"
        assert order(deck, 6)["proposals"] == list("cdafbe")
    assert order(rows[2:6])["proposals"] == ["c", "d", "f"]


def test_all_boundary_ties_charged_including_chemical_competitors():
    rows = [row("a", "p", 8., .55), row("b", "p", 8., .55000001),
            row("c", "q", 8.004, .36), row("d", "r", 8.008, .60),
            row("e", "s", 11., .60000004)]
    for distinct in (False, True):
        r = order(rows, 1, distinct=distinct)
        assert set(r["proposals"]) == set("abc")
        assert r["coverage"]["registers_offered"] == 2
        assert r["coverage"]["next_register"]["extra_models"] == 2
        assert set(order(rows, 4, distinct=distinct)["proposals"]) == set("abcde")
        assert order(rows[::-1], 1, distinct=distinct)["proposals"] == r["proposals"]


def test_missing_inputs_never_silently_become_a_winner():
    rows = [row("x", "p", None, .99), row("y", "q", 1., None), *trials()]
    r = order(rows)
    assert r["proposals"] == list("cea") and r["ranked"] == 6
    assert r["status"] == "PARTIAL" and panel.followup(r)["work"] == ["x"]
    empty = order(rows[:2])
    assert empty["status"] == "UNASSESSED" and not empty["proposals"]
    assert empty["coverage"]["next_register"] is None
    assert json.dumps(empty, allow_nan=False)
    with pytest.raises(ValueError, match="chemical"):
        order([{**rows[-1], "chemical": ""}])


def test_singletons_and_shared_wins_are_not_robustness_evidence():
    rows = [row("a", "p", 9., .40), row("alias", "p", 9., .4, "a"),
            row("b", "q", 8., .4), row("c", "q", 8., .2), row("d", "r", None, None)]
    rows[2]["shell_cc"][0] = .5
    for version in [policy.CURRENT, "coverage-0.1.0"]:
        r = policy.schedule(rows, version=version)
        review = panel.followup(r)["comparison"]
        assert review["a"]["within"] is None and review["a"]["labels"] == 1
        assert review["b"]["within"] == {"alone": 6, "shared": 0}
        assert review["b"]["field"] == {"alone": 5, "shared": 1}
        assert review["a"]["field"] == {"alone": 0, "shared": 1}
        assert review["d"]["field"] is None
    assert panel.followup(order(rows[:2]))["comparison"]["a"]["field"] is None


def test_reach_screen_never_consults_cc_and_keeps_every_label_at_the_boundary():
    rows = trials() + [row("g", "far", 9.004, .8), row("h", "absent", None, 1.)]
    for i, r in enumerate(rows):
        r.update(minimum=1, turn=0, shift=i)
    cuts = [dict(minimum=1, rotation_degrees=0, step=i, status="REQUIRES_REPAIR")
            for i in range(len(rows))]
    plan = panel.reach_screen(rows, cuts, 2)
    assert plan["version"] == "reach-first-0.1.0"
    assert plan["registers"] == 3 and plan["eligible_registers"] == 4
    assert plan["measure"] == [[1, 0, i] for i in (0, 1, 2, 3, 4, 6)]
    assert plan["deferred"] == [[1, 0, i] for i in (5, 7)]
    for r in rows:
        r["shell_cc"] = None
    assert panel.reach_screen(rows, cuts, 2) == plan
    for bad in (0, True, 1.2):
        with pytest.raises(ValueError, match="positive"):
            panel.reach_screen(rows, cuts, bad)
    cuts[3]["status"] = "NO_SEED"
    assert [1, 0, 3] not in panel.reach_screen(rows, cuts, 2)["measure"]


def test_all_unavailable_reach_remains_unassessed():
    sample = dict(row("missing", "path", None, .50), minimum=1, turn=0, shift=0)
    cut = dict(minimum=1, rotation_degrees=0, step=0, status="REQUIRES_REPAIR")
    request = panel.reach_screen([sample], [cut], 3)
    assert not request["measure"] and request["deferred"] == [[1, 0, 0]]


def test_reach_first_cli_requires_a_scored_trace(tmp_path, capsys):
    from nasolve.cli import main
    base = ["premr", "trace", str(tmp_path), "--run", "1", "--rank", "1", "--reach-first"]
    assert main(base + ["3"]) == 2
    assert "--reach-first requires --score-work" in capsys.readouterr().err
    assert main(base + ["0", "--score-work"]) == 2
    assert "positive" in capsys.readouterr().err


def test_only_declared_deferrals_are_successful():
    rows = trials()
    for i, r in enumerate(rows):
        r.update(minimum=1, turn=0, shift=i)
    cuts = [dict(minimum=1, rotation_degrees=0, step=i, status="REQUIRES_REPAIR")
            for i in range(len(rows))]
    screen = panel.reach_screen(rows, cuts, 1)
    for r in rows[3:]:
        r["shell_cc"] = None
    assert panel.screen_complete(rows, screen)
    assert not panel.screen_complete(rows, None)
    rows[5]["spans"] = None
    assert not panel.screen_complete(rows, screen)
    rows[5]["spans"] = [10.] * 6
    rows[0]["shell_cc"] = None
    assert not panel.screen_complete(rows, screen)
    rows[4]["shell_cc"] = [.1] * 6
    assert not panel.screen_complete(rows, screen)


@pytest.mark.parametrize("version", policy.VERSIONS)
def test_cost_to_next_register_matches_extending_the_same_replay(version):
    deck = trials() + [row("g", "far", 12., .54), row("h", "tied", 9.002, .39)]
    for distinct in ([False] if version == policy.LEGACY else [False, True]):
        seen = {r["id"]: r["register"] for r in deck}
        runs = [policy.schedule(deck, version=version, limit=i, distinct=distinct)
                for i in range(1, len(deck) + 1)]
        for here in runs:
            review = panel.followup(here)
            used = {seen[x] for x in here["proposals"]}
            assert review["registers_offered"] == len(used)
            nxt = review["next_register"]
            if len(used) == here["registers"]:
                assert nxt is None
                continue
            expanded = next(r for r in runs if not all(seen[x] in used for x in r["proposals"]))
            assert nxt["extra_models"] == len(expanded["proposals"]) - len(here["proposals"])
            assert nxt["offers"] == [x for x in expanded["proposals"] if seen[x] not in used]


def test_replay_refuses_different_screen_or_undeclared_scores(tmp_path):
    from nasolve.cli import main
    from nasolve.model_assessment import file_sha256
    directory = tmp_path / "screen"
    directory.mkdir()
    common = dict(work=165, withheld=9, run=1, rank=1)
    rows, cuts, jobs = [], [], []
    for i in range(2):
        subdir = directory / f"minimum-1_turn-000_step+{i}"
        subdir.mkdir()
        model = subdir / "unrepaired.cif"
        model.write_text(str(i))
        digest = file_sha256(model)
        record = subdir / "construction.json"
        record.write_text(json.dumps(dict(schema="nasolve.premr-cut/1", rotation_degrees=0, step=i,
                                          model=dict(path=model.name, sha256=digest))))
        key = dict(minimum=1, rotation_degrees=0, step=i)
        cuts.append(dict(key, path=record.relative_to(directory).as_posix(), sha256=file_sha256(record),
                         status="REQUIRES_REPAIR"))
        rows.append(dict(row(str(i), str(i), i + 4., None if i else .42), minimum=1, turn=0, shift=i,
                         model_sha256=None if i else digest, links=[]))
        jobs.append(dict(key, deferred=True) if i else dict(key, shell_cc=rows[0]["shell_cc"], model_sha256=digest))
    screen = panel.reach_screen(rows, cuts, 1)
    data = dict(common, schema="nasolve.premr-cut-scores/1", rows=rows, reach_screen=screen,
                source_sha256="a"*64, working_sha256="b"*64)
    trace = dict(common, schema="nasolve.premr-junction-trace/1", cuts=cuts, reach_screen=screen,
                 source={"model": {"sha256": data["source_sha256"]}},
                 work_order=dict(common, work_sha256=data["working_sha256"], trials=jobs))

    def write():
        table = directory / "cut-scores.json"
        table.write_text(json.dumps(data))
        trace["cut_scores"] = dict(path=table.name, sha256=file_sha256(table))
        (directory / "trace.json").write_text(json.dumps(trace))

    write()
    assert panel.read_scores(directory) == data
    out = tmp_path / "new"
    assert main(["premr", "shortlist", str(directory), "--out", str(out)]) == 0
    saved = json.loads((out / "shortlist.json").read_text())
    assert saved["status"] == "PARTIAL" and saved["screen_complete"]
    assert saved["review"]["work"] == ["0"] and saved["review"]["comparison"]["0"]["field"] is None
    screen["register_limit"] = 2
    write()
    with pytest.raises(ValueError, match="reach screen"):
        panel.read_scores(directory)
    screen["register_limit"] = 1
    jobs[1]["deferred"] = False
    write()
    with pytest.raises(ValueError, match="deferred"):
        panel.read_scores(directory)
    jobs[1]["deferred"] = True
    rows[1]["shell_cc"] = jobs[1]["shell_cc"] = [.8] * 6
    write()
    with pytest.raises(ValueError, match="deferred"):
        panel.read_scores(directory)


def test_guide_explains_measurement_budget_and_replay(capsys):
    from nasolve.cli import main

    assert main(["guide", "--route", "trace"]) == 0
    guide = capsys.readouterr().out
    assert "--score-work --reach-first 3" in guide
    assert "shortlist SCORED --score-version coverage-0.1.0" in guide
    assert "measured" in guide
