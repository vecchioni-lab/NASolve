"""A near-tie between cuts and a cyclic label change are different experiments."""
import json
from xml.etree import ElementTree

import pytest

np = pytest.importorskip("numpy")
gemmi = pytest.importorskip("gemmi")

from nasolve.cli import main
from nasolve import pre_mr_cut_order as policy


def rows():
    # Three different sequences at one register and a fourth near the boundary.
    def row(name, register, distance, cc):
        return {"id": name, "register": register, "chemical": name, "spans": [distance] * 6,
                "shell_cc": [cc] * 6, "links": [[[f"A:{i}", "x,y,z"], [f"B:{i}", "x,y,z"]]
                                                for i in range(1, 7)]}
    return [row("A", "one", 9., .39), row("B", "one", 9., .40), row("C", "one", 9., .37),
            row("D", "two", 9.009, .43), row("E", "three", 9.013, .42), row("F", "four", 9.017, .41)]


def test_versions_have_different_priorities_and_no_adoption():
    candidates = rows()
    saved = json.dumps(candidates)
    a = policy.schedule(candidates)
    b = policy.schedule(candidates, version="cc-1.0.0")
    assert a["proposals"] == ["B"] and a["first"] == ["A", "B", "C"]
    assert b["proposals"] == ["D", "E", "F"]
    assert a["selected"] is b["selected"] is None
    assert a["scores"][1]["omission_wins"] == 6
    assert json.dumps(candidates) == saved
    assert policy.schedule(candidates, limit=4)["proposals"] == ["B", "D", "E"]
    assert policy.schedule(candidates, distinct=True)["proposals"] == ["B", "D", "E"]
    with pytest.raises(ValueError, match="version"):
        policy.schedule(candidates, version="future")
    with pytest.raises(ValueError, match="budget"):
        policy.schedule(candidates, limit=True)


def test_bad_or_unsupported_assignments_remain_visible():
    data = rows()
    data[1].update(shell_cc=None, reason="failed scoring")
    data[0].update(spans=None, reason="absent P")
    report = policy.schedule(data, limit=1)
    assert report["proposals"] == ["C"] and len(report["scores"]) == 6
    assert report["status"] == "PARTIAL"
    assert policy.schedule([data[0], data[1]])["status"] == "UNASSESSED"
    with pytest.raises(ValueError):
        policy.schedule([data[2], data[2]])
    for bad in [float("inf"), float("nan"), -10]:
        with pytest.raises(ValueError):
            policy.schedule([{**data[2], "spans": [bad] * 6}])
        with pytest.raises(ValueError):
            policy.schedule([{**data[2], "shell_cc": [bad] * 6}])


def test_sugar_prediction_rejects_sparse_and_degenerate_rail():
    u = np.arange(19, dtype=float)
    p = np.column_stack((np.sin(u), np.cos(u), u))
    other = p + (0., 2., 1.)
    r = np.array([[0., 1., 0.], [-1., 0., 0.], [0., 0., 1.]])
    xyz = p @ r + (3., 1., 7.)
    xyz[:3] = np.nan
    q, n = policy.opposite(p, other, xyz)
    assert n == 16
    np.testing.assert_allclose(q, other @ r + (3., 1., 7.), atol=1e-12)
    xyz[3] = np.nan
    with pytest.raises(ValueError, match="supported"):
        policy.opposite(p, other, xyz)
    with pytest.raises(ValueError, match="degenerate"):
        policy.opposite(p, other, np.ones_like(other))


def test_single_image_for_all_six_and_both_ordered_rails():
    mapping = {str(i): ("site" + str(i), "x,y,z") for i in range(30)}
    links = [(str(i), str(i + 1)) for i in range(0, 12, 2)]
    tracks = [[(str(i), str(i + 1)) for i in range(j, j + 10, 2)] for j in [0, 10, 20]]
    h, e = policy.physical(mapping, links, tracks)
    moved = {k: (v[0], "x-y+1,x,z-1/6") for k, v in mapping.items()}
    same, f = policy.physical(moved, links[2:] + links[:2], tracks[::-1])
    assert h == same and policy.shared(e, f) == 6
    assert policy.physical(moved, links, [tracks[0][::-1], *tracks[1:]])[0] != h
    moved["0"] = ("site0", "x-y+2,x,z-1/6")
    other, g = policy.physical(moved, links, tracks)
    assert other != h and policy.shared(e, g) == 5
    with pytest.raises(ValueError):
        policy.physical(moved, links[:-1] + [links[0]], tracks)
    with pytest.raises(ValueError):
        policy.physical({**moved, "1": moved["0"]}, links, tracks)


def test_bins_and_editable_figure_cover_every_measured_point():
    from nasolve.pre_mr_cut_figure import figure, heatmap

    grid = heatmap([.0, 7.25, 64.5, 70.1], [-1., -.001, .238, 1.])
    assert sum(v for _, _, v in grid["counts"]) == 4
    assert grid["widths"] == [.5, .0005]
    r = policy.schedule(rows())
    for result in [r, policy.schedule(rows()[:1]), policy.schedule([{**rows()[1], "shell_cc": None}])]:
        doc = ElementTree.fromstring(figure(result))
        assert doc.tag.endswith("svg") and doc.find(".//*[@id='distribution']") is not None
        assert all("nan" not in e.text.lower() for e in doc.iter() if e.text)


def test_version_discovery_and_unknown_evidence(tmp_path, capsys):
    assert main(["premr", "shortlist", "--versions"]) == 0
    out = capsys.readouterr().out
    assert "register-0.1.0" in out and "cc-1.0.0" in out
    assert main(["premr", "shortlist", str(tmp_path), "--out", str(tmp_path / "result")]) == 2
    assert not (tmp_path / "result").exists()


def test_keep_chemical_alternatives_even_with_an_unanimous_cc_leader():
    best = policy.schedule(rows())
    assert best["label_alternatives"] == {"one": ["A", "B", "C"]}
    assert best["scores"][1]["omission_wins"] == 6
    assert policy.schedule(rows(), version=policy.LABELS)["proposals"] == ["A", "B", "C"]
    with pytest.raises(ValueError, match="distinct"):
        policy.schedule(rows(), version=policy.LEGACY, distinct=True)


def test_saved_cut_moved_and_replayed_with_no_search_input(tmp_path):
    from nasolve.model_assessment import file_sha256
    from nasolve.pre_mr_shortlist import read_scores

    original = tmp_path / "original"
    folder = original / "minimum-1_turn-000_step+0"
    folder.mkdir(parents=True)
    cif = folder / "unrepaired.cif"
    cif.write_text("model bytes\n")
    record = folder / "construction.json"
    model = {"path": cif.name, "sha256": file_sha256(cif)}
    record.write_text(json.dumps({"schema": "nasolve.premr-cut/1", "rotation_degrees": 0, "step": 0,
                                  "model": model}))
    trial = {"minimum": 1, "rotation_degrees": 0, "step": 0}
    row = dict(rows()[0], minimum=1, turn=0, shift=0, model_sha256=model["sha256"])
    common = {"work": 120, "withheld": 12, "run": 1, "rank": 1}
    data = dict(common, schema="nasolve.premr-cut-scores/1", rows=[row],
                source_sha256="a"*64, working_sha256="b"*64)
    scores = original / "cut-scores.json"
    scores.write_text(json.dumps(data))
    measured = dict(trial, shell_cc=row["shell_cc"], model_sha256=model["sha256"])
    trace = dict(common, schema="nasolve.premr-junction-trace/1",
                 source={"model": {"sha256": data["source_sha256"]}},
                 cut_scores={"path": scores.name, "sha256": file_sha256(scores)},
                 work_order=dict(common, work_sha256=data["working_sha256"], trials=[measured]),
                 cuts=[dict(trial, status="REQUIRES_REPAIR", path=record.relative_to(original).as_posix(),
                            sha256=file_sha256(record))])
    (original / "trace.json").write_text(json.dumps(trace))
    moved = original.rename(tmp_path / "moved with spaces")
    assert read_scores(moved) == data and not original.exists()
    out = tmp_path / "replay"
    command = ["premr", "shortlist", str(moved), "--out", str(out)]
    assert main(command) == 0
    assert main(command) == 2
    decision = json.loads((out / "shortlist.json").read_bytes())
    assert decision["figure"]["sha256"] == file_sha256(out / "figure.svg")
    (moved / folder.name / cif.name).write_text("different")
    with pytest.raises(ValueError, match="Changed file"):
        read_scores(moved)
    (moved / scores.name).write_text("{}")
    assert main(command[:-1]+[str(tmp_path / "broken")]) == 2
    assert not (tmp_path / "broken").exists()


def test_scene_serialization_keeps_open_ends_and_index_order(tmp_path):
    from types import SimpleNamespace

    from nasolve.pre_mr_shortlist import _view, write_decision
    from nasolve.model_assessment import file_sha256
    axes = ["A", "C", "E"]
    letters = ["A", "B", "C", "D", "E", "F"]
    t = SimpleNamespace(axes=axes, strands={c: "ACG" for c in letters}, length=3,
                        donors=[(c, 1) for c in letters], drawing=lambda k: k,
                        slots={(c, i): (axes[n//2], "AB"[n%2], i if n%2 == 0 else 6-i)
                               for n, c in enumerate(letters) for i in range(1, 4)})
    v = _view(t)
    assert v["chains"][1] == [3, 4, 5] and v["turns"][-1] == [15, 16]
    assert v["pairs"] == [[2, 5], [8, 11], [14, 17]]
    table = rows()
    table[0]["reason"] = "</script><script>throw 1</script>"
    for item in table:
        v["models"][item["id"]] = {"xyz": [[0, 1, 2]]*18, "distances": [[2, None]]*6, "changes": 0}
    result = write_decision(tmp_path, {"rows": table, "view": v, "work": 100, "withheld": 10})
    page = tmp_path / "index.html"
    assert result["view"]["sha256"] == file_sha256(page)
    text = page.read_text()
    assert "__CUTS__" not in text and "__NASOLVE_MARK__" not in text and "<script>throw" not in text
    assert 'class="nasolve-mark"' in text and "fetch(" not in text
