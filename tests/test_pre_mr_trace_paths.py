"""Measured two-way junctions can lead to another copy of the first duplex."""
from itertools import product
import json
import random

import pytest

g = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")

from nasolve import pre_mr_trace as trace
from nasolve import pre_mr_trace_images as im
from nasolve.cli import main
from nasolve.pre_mr_parts import _body_layout
from .test_pre_mr_trace import drawings


def test_advancing_circuit_survives_exploration_but_cannot_close():
    from nasolve import pre_mr_trace_paths as paths

    ab = (0, 1, g.Op("x,y,z"), (2.5, 2.5))
    ac = (0, 3, g.Op("x,y,z"), (2.4, 2.6))
    bc = (1, 3, g.Op("-x+y,-x,z+1/3"), (2.7, 2.3))
    assert not list(im.closed([ab], [ac], [bc]))
    assert list(paths.walks(([ab], [ac], [bc]))) == [(ab, ac, bc)]
    row = paths.circuit(ab[2], ac[2], bc[2])
    assert row["kind"] == "screw" and row["power"] == 3 and row["after"] == "x,y,z+1"


@pytest.mark.parametrize("op,kind,n,after", [
    ("x,y,z", "closed", 1, "x,y,z"),
    ("x,y,z+2", "translation", 1, "x,y,z+2"),
    ("x+1/2,y+1/2,z", "translation", 1, "x+1/2,y+1/2,z"),
    ("z+1/2,-x+1/2,-y", "finite", 3, "x,y,z"),
    ("-y+1,x-2,z", "finite", 4, "x,y,z"),
    ("y+1,-x+y+1,z+1/6", "screw", 6, "x,y,z+1"),
    ("-y,x-y,z-1/3", "screw", 3, "x,y,z-1"),
])
def test_return_keeps_full_translation_and_reverses_with_the_walk(op, kind, n, after):
    from nasolve.pre_mr_trace_paths import circuit

    ident = g.Op("x,y,z")
    a = g.Op("x-2,y,z+1")
    b = g.Op("x+1,y-2,z+2")
    c = a.inverse().combine(g.Op(op)).combine(b)
    out = circuit(a, b, c)
    assert out["kind"] == kind and out["power"] == n
    assert g.Op(out["return"]) == g.Op(op) and g.Op(out["after"]) == g.Op(after)
    assert g.Op(circuit(b, a, c.inverse())["return"]) == g.Op(op).inverse()
    assert circuit(a, b, a.inverse().combine(b))["kind"] == "closed"
    assert g.Op(circuit(ident, ident, c)["return"]) == c


def test_sparse_intersection_preserves_full_states_and_alternative_images():
    from nasolve.pre_mr_trace_paths import walks, partial_counts

    rng = random.Random(9872)
    for sizes in [(4, 11, 8), (9, 3, 11), (11, 7, 4), (0, 8, 9)]:
        edges = [[(rng.randrange(4), rng.randrange(4), g.Op(f"x+{i+1},y,z"), (2., 3.))
                  for i in range(n)] for n in sizes]
        ref = [(a, b, c) for a, b, c in product(*edges)
               if a[0] == b[0] and a[1] == c[0] and b[1] == c[1]]
        def keys(items):
            return sorted(tuple((x[0], x[1], x[2].triplet()) for x in row) for row in items)
        assert keys(walks(edges)) == keys(ref)
        ab, ac, bc = edges
        assert partial_counts(edges) == [
            sum(a[0] == b[0] for a, b in product(ab, ac)),
            sum(a[1] == c[0] for a, c in product(ab, bc)),
            sum(b[1] == c[1] for b, c in product(ac, bc))]


def synthetic(packet, monkeypatch, *, partial=False, mismatch=False):
    """Only the packet read and face enumeration are substituted. Test all six directed images."""
    strands, plans = drawings(packet.parent / 'drawing')
    design = trace.triangle(strands, plans, {"G": 2})
    labels = trace.chain_labels(design, _body_layout(strands, plans)[0])
    points = {}
    axes = design.axes
    for (strand, i), slot in design.slots.items():
        xyz = np.array([float(axes.index(slot[0])), float(slot[1] == 'A'), slot[2] / 20])
        points[slot] = {"C1'": xyz, "O3'": xyz + [0, 0.5, 0], "O5'": xyz + [0.5, 0, 0]}
    pose = {k: {} for k in ("setup", "result", "model", "map", "target", "sources", "work_selection",
                              "tfz", "llg", "score_kind", "work_mtz")}
    pose.update(map_frame={"cell": [6., 6., 6., 90., 90., 90.], "space_group": "P 1"},
                target_copies=1, bodies=[{}, {}, {}],
                strand_crossings=[dict(after=i, strand=c, as_written_distance_A=3.) for c, i in design.donors])
    monkeypatch.setattr(trace, "read_pose", lambda *a, **kw: pose)
    monkeypatch.setattr(trace, "read_triangle", lambda *a: (design, labels, points))
    monkeypatch.setattr(im.Crystal, "continuation", lambda *a: [(1., g.Op("x,y,z+1"), [2.]*4)])

    def joins(t, x, cr, repeats):
        from itertools import combinations, permutations
        out = {}
        for a, b in combinations(t.axes, 2):
            for i, j in permutations(t.axes, 2):
                rows = out[a, b, i, j] = []
                if (a, b) != (i, j) or (partial and a == axes[1]):
                    continue
                op = g.Op("x,y,z+1" if a == axes[1] else "x,y,z")
                lengths = []
                for ch, n in t.donors:
                    u, v = t.slots[ch, n], t.slots[ch, n+1]
                    if {u[0], v[0]} == {a, b}:
                        yz = [cr.apply(x[s][atom], op if s[0]==b else cr.identity)
                              for s, atom in [(u, "O3'"), (v, "O5'")]]
                        lengths.append(float(np.linalg.norm(yz[0] - yz[1])) + float(mismatch))
                rows.append((0, 0, op, tuple(lengths)))
        return out

    monkeypatch.setattr(im, "pair_tables", joins)
    packet.mkdir()
    return ["premr", "trace", str(packet), "--run", "1", "--rank", "1", "--topology", "explore"]


def test_reader_shows_another_image_without_making_a_model(tmp_path, monkeypatch, capsys):
    args = synthetic(tmp_path / "packet", monkeypatch)
    html = tmp_path / "new paths.html"
    assert main([*args, "--out", str(html)]) == 0
    assert "translation" in capsys.readouterr().out
    report = json.loads(html.with_suffix(".json").read_bytes())
    assert report["schema"] == "nasolve.premr-junction-paths/1"
    assert report["selected"] is None and "cuts" not in report
    assert report["counts"] == dict(closed=0, finite=0, translation=1, screw=0)
    assert report["centre_opening_drawing"] == ["G:1", "G:2"]
    path, = report["paths"]
    assert path["after"] == "x,y,z+1"
    assert [s["step"] for s in path["views"]] == [-1, 0, 1]
    view = path["views"][1]
    assert len(view["crossings"]) == 6 and len(view["rails"]) == 8
    assert all(s["O3_P_A"] is None for s in view["crossings"])
    assert sorted(s["O3_O5_A"] for s in view["crossings"]) == pytest.approx(sorted(path["spans_A"]))
    assert "nasolve-mark" in html.read_text() and "__PATHS__" not in html.read_text()
    assert main([*args, "--check", str(html)]) == 0
    assert main([*args, "--out", str(html)]) == 2
    html.write_text("edited")
    assert main([*args, "--check", str(html)]) == 2
    assert html.read_text() == "edited" and not list((tmp_path / "packet").iterdir())


def test_two_junctions_cannot_imply_a_third(tmp_path, monkeypatch):
    args = synthetic(tmp_path / "packet", monkeypatch, partial=True)
    out = tmp_path / "empty.json"
    assert main([*args, "--out", str(out)]) == 2
    r = json.loads(out.read_bytes())
    assert r["status"] == "NO_PATH_IN_WINDOW" and r["paths"] == []
    assert sum(sum(s["two_faces"]) for s in r["support"]) == 1


def test_span_mismatch_is_not_silently_published(tmp_path, monkeypatch):
    args = synthetic(tmp_path / "packet", monkeypatch, mismatch=True)
    assert main([*args, "--out", str(tmp_path / "never.html")]) == 2
    assert not list(tmp_path.glob("never.*"))


def test_path_control_cannot_write_a_cut_or_overwrite_a_sibling(tmp_path, monkeypatch):
    p = tmp_path / "packet"
    args = synthetic(p, monkeypatch)
    taken = tmp_path / "taken.json"
    taken.write_text("mine")
    for invalid in (["--cuts", str(tmp_path / "cuts")], ["--score-work"], ["--minimum", "1"],
                    ["--reach-first", "1"], ["--out", str(p/"inner.json")], ["--out", str(taken.with_suffix(".html"))]):
        assert main([*args, *invalid]) == 2
    assert not (tmp_path / "cuts").exists() and not list(p.iterdir())
    assert taken.read_text() == "mine" and not taken.with_suffix(".html").exists()


def test_guide_breaks_follow_real_strands_even_when_all_sugars_are_near(tmp_path, monkeypatch):
    args = synthetic(tmp_path / "packet", monkeypatch)
    dest = tmp_path / "geometry.json"
    assert main([*args, "--out", str(dest)]) == 0
    r = json.loads(dest.read_bytes())
    for view in r["paths"][0]["views"]:
        rails = [a for a in view["rails"] if not a["returning"]]
        assert sum(len(a["break_after"]) for a in rails) == 7
        rail = next(a for a in rails if a["axis"] == "D" and a["side"] == "B")
        assert rail["break_after"] == [7, 12, 16]
        assert rail["centre_ends"] == {"3": 12, "5": 13}
        assert np.linalg.norm(np.subtract(*rail["sugars"][11:13])) < 9
        assert sum(len(a["centre_ends"]) for a in rails) == 2


def test_noncrystallographic_shear_is_not_a_rotation():
    from nasolve.pre_mr_trace_paths import circuit

    ident = g.Op("x,y,z")
    with pytest.raises(ValueError, match="rotation period"):
        circuit(ident, ident, g.Op("x+y,y,z"))


def test_position_limits_hold_without_splitting_ties(tmp_path, monkeypatch):
    from nasolve import pre_mr_trace_paths as paths

    args = synthetic(tmp_path / "packet", monkeypatch)
    base = im.pair_tables

    def many(*a):
        tables = base(*a)
        key = next(k for k in tables if tables[k])
        i, j, _, ds = tables[key][0]
        tables[key] = [(i, j, g.Op(f"x+{p},y,z"), ds) for p in range(1, paths._MAX_DETAILS + 2)]
        return tables

    monkeypatch.setattr(im, "pair_tables", many)
    dest = tmp_path / "ties.json"
    assert main([*args, "--out", str(dest)]) == 0
    report = json.loads(dest.read_bytes())
    assert report["warnings"] and len(report["paths"]) == paths._MAX_DETAILS + 1
    assert not any("views" in row for row in report["paths"])
    monkeypatch.setattr(im, "_MAX_TRIANGLES", 2)
    assert main([*args, "--out", str(tmp_path / "budget.json")]) == 2
    assert not (tmp_path / "budget.json").exists()


def test_check_must_use_the_same_policy_original_and_both_files(tmp_path, monkeypatch):
    args = synthetic(tmp_path / "packet", monkeypatch)
    html, table = tmp_path / "paths.html", tmp_path / "paths.json"
    assert main([*args, "--out", str(html)]) == 0
    assert main([*args, "--step-along", "drawing", "--check", str(html)]) == 2
    assert main([*args, "--observed-mtz", "another.mtz", "--check", str(table)]) == 2
    table.write_text("{}")
    assert main([*args, "--check", str(html)]) == 2
    assert table.read_text() == "{}"


def test_wrong_copy_count_or_partial_cannot_be_promoted_to_full_trace(tmp_path):
    pose = {"target_copies": 1, "bodies": [{}, {}, {}], "unplaced_bodies": [],
            "map_frame": {"same_input_cell": True}}
    for edit in ({"target_copies": 2}, {"bodies": [{}]}, {"unplaced_bodies": ["body_003"]},
                 {"asu_repeat": {"copies": 3}}, {"paired_core": {"number": 2}}):
        with pytest.raises(ValueError, match="complete three-duplex"):
            trace.read_triangle(tmp_path, {**pose, **edit})


def test_shift_measures_used_axial_links_and_keeps_reciprocal_faces(tmp_path, monkeypatch):
    args = synthetic(tmp_path / "packet", monkeypatch)
    out = tmp_path / "links.json"
    assert main([*args, "--out", str(out)]) == 0
    r = json.loads(out.read_bytes())
    for view in r["paths"][0]["views"]:
        ordered = [(j["donor"]["axis"], j["acceptor"]["axis"]) for j in view["crossings"]]
        assert sorted(ordered) == sorted((a, b) for a in "BDF" for b in "BDF" if a != b)
        inside = view["along_guides"]
        assert set(inside) == {"B", "D", "F"}
        assert sum(s["steps"] for s in inside.values()) == 119 - 6
        assert sum(s["image_changes"] for s in inside.values()) == (6 if view["step"] else 0)
        for host, summary in inside.items():
            link = summary["longest"]
            assert link["donor"]["axis"] == host == link["acceptor"]["axis"]
            assert all(q["acceptor"]["physical"] != "G:1" for q in summary["changed"])
            assert len(summary["changed"]) == (4 if view["step"] else 0) + int(
                host == "D" and view["step"] != 0)
            assert all(q["O3_O5_A"] <= link["O3_O5_A"] for q in summary["changed"])
            assert link["O3_P_A"] is None
            if view["step"]:
                assert link["O3_O5_A"] > 4


def test_real_face_search_measures_returning_arm_across_a_screw(tmp_path):
    """Plant six exact spans in P65 with one reversed guide and no precomputed faces."""
    from nasolve.pre_mr_trace_paths import _views, explore

    strands, plans = drawings(tmp_path / "drawing", index=0)
    design = trace.triangle(strands, plans, {"G": 10})
    labels = trace.chain_labels(design, _body_layout(strands, plans)[0])
    crystal = im.Crystal([137., 137., 198., 90., 90., 120.], "P 65")
    repeats = {axis: g.Op("x,y,z+1") for axis in design.axes}
    rng = np.random.default_rng(613)
    points = {s: {atom: rng.uniform(0, 110, 3) for atom in ("C1'", "O3'", "O5'", "P")}
              for s in design.slots.values()}
    turn = g.Op("x-y+1,x,z-1/6")
    # D was placed on its opposite rail. Build a single path whose closing
    # face sees B in the next image. The B/D and D/F images remain identity.
    def slot(site):
        a, side, j = design.slots[site]
        if a == "D":
            return a, ("A" if side == "B" else "B"), design.length + 3 - j
        return a, side, j

    for ch, i in design.donors:
        d, e = slot((ch, i)), slot((ch, i + 1))
        position = points[d]["O3'"]
        if d[0] == "B" and e[0] == "F":
            position = crystal.apply(position, turn)
        position = position + [0, 0, 2.5]
        if d[0] == "F" and e[0] == "B":
            position = crystal.apply(position, turn.inverse())
        points[e]["O5'"] = position
    for along, delta in (("host", 1), ("drawing", -1)):
        data = explore(design, labels, points, crystal, repeats, along)
        row, = (p for p in data["paths"] if p["hosts"] == list(design.axes)
                and p["reversed"] == [False, True, False] and p["offsets"] == [0, 0, 0]
                and p["operators"] == ["x,y,z", turn.inverse().triplet(), "x,y,z"])
        assert row["spans_A"] == pytest.approx([2.5] * 6)
        assert row["kind"] == "screw" and row["after"] == "x,y,z-1"
        assert row["views"][2]["offsets"] == [1, delta, 1]
        assert row["views"][0]["offsets"] == [-1, -delta, -1]
        first_two = _views(row, design, labels, points, crystal, repeats, along, step_axes=["B", "D"])
        assert first_two[1] == row["views"][1]
        assert first_two[2]["offsets"] == [1, delta, 0]
        assert first_two[0]["offsets"] == [-1, -delta, 0]
        for j in (0, 2):
            for k, rail in enumerate(first_two[j]["rails"]):
                expected = row["views"][1 if rail["axis"] == "F" else j]
                assert rail == expected["rails"][k]
        for link in row["views"][1]["crossings"]:
            d, e = link["donor"], link["acceptor"]
            for end in (d, e):
                returning = end["host"] == "B" and {d["host"], e["host"]} == {"B", "F"}
                assert end["image"] == (turn.triplet() if returning else "x,y,z")
                assert end["host_rail"] == ("A" if end["host"] == "D" else "B")

        _check_projected_steps_across_screw(row, design, labels, points, crystal, along)


def _check_projected_steps_across_screw(row, design, labels, points, crystal, along):
    """The axial repeat along a does not commute with the P65 return."""
    from nasolve.pre_mr_trace_paths import _views

    # One turn per cell, so stepping a marker along a is a known rigid motion.
    n = design.length
    repeats = {axis: g.Op("x-1,y,z" if axis == "D" else "x+1,y,z") for axis in design.axes}

    def helix(a, side, i):
        theta = 2 * np.pi * i / n
        r = 4 if side == "A" else -8
        return np.array([137 * i / n, r * np.cos(theta) + 17 * design.axes.index(a),
                         r * np.sin(theta)])

    template = {key: helix(*key) for key in points}
    atoms = {}
    for key, record in points.items():
        a, _, i = key
        atoms[key] = {**record, "P": helix(a, "A", n + 3 - i if a == "D" else i)}
    views = _views(row, design, labels, atoms, crystal, repeats, along,
                   guide=template, step_axes=["B", "D"])
    for v in views:
        step = v["step"]
        move = {"B": step, "D": step if along == "drawing" else -step, "F": 0}
        expected = []
        for s, i in design.donors:
            slots = [design.slots[s, j] for j in (i, i + 1)]
            ends = [helix(a, b, t + move[a]) for a, b, t in slots]
            if {a for a, _, _ in slots} == {"F", "B"}:
                k = int(slots[1][0] == "B")
                x, y, z = ends[k]
                h = np.sqrt(3) / 2
                ends[k] = [x / 2 - h * y + 137, h * x + y / 2, z - 33]
            expected.append(np.linalg.norm(ends[0] - ends[1]))
        projection = v["projected_reach"]
        assert projection["spans_A"] == pytest.approx(expected, abs=1e-7)
        assert max(m["rms_A"] for m in projection["markers"].values()) < 1e-8


def test_expand_every_path_is_opt_in_and_cannot_change_a_decision(tmp_path, monkeypatch):
    args = synthetic(tmp_path / "packet", monkeypatch)
    compact, full = (tmp_path / s for s in ("compact.json", "complete.html"))
    assert main([*args, "--out", str(compact)]) == 0
    original = json.loads(compact.read_bytes())
    assert "all_paths" not in original
    assert main([*args, "--all-paths", "--out", str(full)]) == 0
    expanded = json.loads(full.with_suffix(".json").read_bytes())
    assert expanded["all_paths"] is True and expanded["selected"] is None
    assert expanded["counts"] == original["counts"]
    row, = expanded["paths"]
    view = row["views"][1]
    along = [s["longest"]["O3_O5_A"] for s in view["along_guides"].values()]
    assert row.pop("maximum_step_A") == max(*row["spans_A"], *along)
    assert row == original["paths"][0]
    assert main([*args, "--all-paths", "--check", str(full)]) == 0
    assert main([*args, "--check", str(full)]) == 2
    assert main([*args, "--all-paths", "--check", str(compact)]) == 2
    assert main([*args, "--check", str(compact)]) == 0
    assert main([*args[:-2], "--all-paths", "--out", str(tmp_path / "closed.json")]) == 2
    assert not (tmp_path / "closed.json").exists()


def test_expansion_includes_ties_and_never_truncates(tmp_path, monkeypatch):
    from nasolve import pre_mr_trace_paths as paths

    args = synthetic(tmp_path / "packet", monkeypatch)
    base = im.pair_tables

    def faces(*a):
        tables = base(*a)
        # Repeat an identical synthetic join only to control the view budget.
        group = next(v for v in tables.values() if v)
        group *= 4
        return tables

    monkeypatch.setattr(im, "pair_tables", faces)
    monkeypatch.setattr(paths, "_MAX_DETAILS", 3)
    monkeypatch.setattr(paths, "_MAX_ALL_PATHS", 4)
    small = tmp_path / "small.json"
    assert main([*args, "--out", str(small)]) == 0
    assert not any("views" in p for p in json.loads(small.read_bytes())["paths"])
    big = tmp_path / "big.json"
    assert main([*args, "--all-paths", "--out", str(big)]) == 0
    data = json.loads(big.read_bytes())
    assert len(data["paths"]) == 4 and data["selected"] is None
    assert all(len(p["views"]) == 3 for p in data["paths"])
    assert data["view_depth"] == 4
    assert "4 tied paths" in data["warnings"][0]
    monkeypatch.setattr(paths, "_MAX_ALL_PATHS", 3)
    monkeypatch.setattr(paths, "_views", lambda *a: pytest.fail("partial view"))
    assert main([*args, "--all-paths", "--out", str(tmp_path / "excess.html")]) == 2
    assert not list(tmp_path.glob("excess.*"))


def test_empty_exploration_with_all_paths_preserves_two_face_diagnostics(tmp_path, monkeypatch):
    args = synthetic(tmp_path / "packet", monkeypatch, partial=True)
    dest = tmp_path / "empty.json"
    assert main([*args, "--all-paths", "--out", str(dest)]) == 2
    data = json.loads(dest.read_bytes())
    assert data["all_paths"] is True and not data["paths"]
    assert any(sum(r["two_faces"]) for r in data["support"])


def _with_phosphorus(tmp_path, monkeypatch):
    from nasolve import pre_mr_shortlist

    args = synthetic(tmp_path / "packet", monkeypatch)
    design, _, points = trace.read_triangle()
    guide = {}
    for (axis, side, i), atoms in points.items():
        xyz = np.array([np.sin(i), np.cos(i), i / 4])
        if side == "A":
            guide[axis, side, i] = xyz
            atoms["P"] = xyz + [design.axes.index(axis), 0., 0.]
        else:
            guide[axis, side, i] = xyz + [0., 4., 0.]
    monkeypatch.setattr(pre_mr_shortlist, "_template", lambda *args: guide)
    return args, design, points


def test_projected_sugars_follow_the_return_and_cannot_reorder_paths(tmp_path, monkeypatch, capsys):
    args, design, points = _with_phosphorus(tmp_path, monkeypatch)
    plain, html = tmp_path / "plain.html", tmp_path / "reach.html"
    assert main([*args, "--out", str(plain)]) == 0
    assert "Predicted C1′" not in plain.read_text()
    assert main([*args, "--project-reach", "--out", str(html)]) == 0
    assert "Predicted C1′" in html.read_text() and "Predicted C1′" in capsys.readouterr().out
    report = json.loads(html.with_suffix(".json").read_bytes())
    assert report.pop("project_reach") is True
    report["warnings"].pop()
    views = report["paths"][0]["views"]
    shifted, current, following = [v.pop("projected_reach") for v in views]
    assert report == json.loads(plain.with_suffix(".json").read_bytes())
    assert current["support"] == dict.fromkeys(design.axes, 19)
    assert len(shifted["spans_A"]) == len(following["spans_A"]) == 6
    expected = []
    for s, n in design.donors:
        slots = [design.slots[s, k] for k in (n, n+1)]
        # The second and third faces both see the translated final arm.
        ends = [points[a, "A", i]["P"] + [0., 4., 6. * (a == design.axes[2])] for a, _, i in slots]
        if {a for a, _, _ in slots} == {design.axes[0], design.axes[2]}:
            ends[next(j for j, slot in enumerate(slots) if slot[0] == design.axes[0])][2] += 6.
        expected.append(np.linalg.norm(ends[0] - ends[1]))
    assert current["spans_A"] == pytest.approx(expected)
    assert current["rms_A"] == pytest.approx(np.mean(np.square(expected)) ** .5)
    assert main([*args, "--project-reach", "--check", str(html)]) == 0
    assert main([*args, "--check", str(html)]) == 2
    assert main([*args, "--project-reach", "--check", str(plain)]) == 2


def test_project_reach_requires_an_independent_guide_and_exposes_missing_p(tmp_path, monkeypatch):
    args = synthetic(tmp_path / "packet", monkeypatch)
    assert main([*args[:-2], "--project-reach"]) == 2
    assert main([*args, "--project-reach"]) == 2
    case = tmp_path / "supported"
    case.mkdir()
    args, design, points = _with_phosphorus(case, monkeypatch)
    for i in range(4, 7):
        del points[design.axes[0], "A", i]["P"]
    opts = dict(topology="explore", project_reach=True, all_paths=True)

    def read():
        rep = trace.trace_junctions(case / "packet", 1, 1, **opts)
        return rep["paths"][0]["views"][1]["projected_reach"]

    assert read()["support"][design.axes[0]] == 16
    del points[design.axes[0], "A", 7]["P"]
    missing = read()
    assert missing["rms_A"] is None and missing["spans_A"] is None
    assert "15 of 19" in missing["reason"]


def test_projection_marker_error_and_gaps_are_not_the_sugar_distance(tmp_path, monkeypatch):
    args, design, points = _with_phosphorus(tmp_path, monkeypatch)
    out = tmp_path / "reach.html"
    axis = design.axes[0]
    del points[axis, "A", 9]["P"]
    points[axis, "A", 10]["P"] += np.array([0, 0, 8.])
    assert main([*args, "--project-reach", "--out", str(out)]) == 0
    path, = json.loads(out.with_suffix(".json").read_bytes())["paths"]
    q = path["views"][1]["projected_reach"]
    assert q["support"][axis] == 18
    check = q["markers"][axis]
    assert check["missing_slots"] == [9]
    assert check["rms_A"] > 1.
    assert check["widest"]["slots"] == [10, 11]
    gap = np.linalg.norm(points[axis, "A", 10]["P"] - points[axis, "A", 11]["P"])
    assert check["widest"]["distance_A"] == pytest.approx(gap)
    assert q["markers"][design.axes[1]]["rms_A"] < 1e-10
    assert "Fit RMS" in out.read_text()
    assert main([*args, "--project-reach", "--check", str(out)]) == 0
    points[axis, "A", 10]["P"] += np.array([1., 0, 0])
    assert main([*args, "--project-reach", "--check", str(out)]) == 2


def test_missing_markers_are_bracketed_only_with_two_supported_flanks(tmp_path, monkeypatch):
    _, design, points = _with_phosphorus(tmp_path, monkeypatch)
    axis = design.axes[0]
    for j in (3, 11, 12):
        del points[axis, "A", j]["P"]
    points[axis, "A", 13]["P"] += np.array([2., 0., 0.])
    report = trace.trace_junctions(tmp_path / "packet", 1, 1, topology="explore", project_reach=True)
    d = report["paths"][0]["views"][1]["projected_reach"]["markers"][axis]
    assert d["missing_slots"] == [3, 11, 12]
    bracket, = d["across_missing"]
    assert bracket["slots"] == [10, 13]
    v = points[axis, "A", 13]["P"] - points[axis, "A", 10]["P"]
    assert bracket["distance_A"] == pytest.approx(np.linalg.norm(v))
    assert bracket["ideal_A"] == pytest.approx(np.linalg.norm(v - [2, 0, 0]))


def test_predicted_spans_follow_a_rotated_return_and_wrapped_reverse_rail(tmp_path):
    """Analytic helices have known sugars after a step, even across a lifted cell boundary."""
    from nasolve.pre_mr_trace_paths import _project

    strands, plans = drawings(tmp_path / "drawing")
    design = trace.triangle(strands, plans, {"G": 2})
    labels = trace.chain_labels(design, _body_layout(strands, plans)[0])
    crystal = im.Crystal([42., 42., 63., 90., 90., 120.], "P 65")
    frames = [crystal.identity] * 3 + [g.Op("x-y+1,x,z-1/6")]
    shift = {"B": 7, "D": 6, "F": 9}
    centre = {"B": [4, 3, 1], "D": [13, 2, -3], "F": [5, 19, 7]}
    repeats = {a: g.Op("x,y,z-1" if a == "D" else "x,y,z+1") for a in design.axes}

    def helix(i, radius):
        t = 2 * np.pi * i / design.length
        return np.array([radius*np.cos(t), radius*np.sin(t), 3.*i])

    points, guide = {}, {}
    for key in design.slots.values():
        a, side, i = key
        guide[key] = helix(i, 4 if side == "A" else -3)
        local = design.length + 3 - i if a == "D" else i
        xyz = helix(local, 4) + centre[a]
        points[key] = {atom: xyz for atom in ("C1'", "O3'", "O5'", "P")}
    for convention in ("host", "drawing"):
        for delta in (-1, 0, 1):
            phase = {a: shift[a] + (-delta if convention == "drawing" and a == "D" else delta)
                     for a in design.axes}
            arms = [im.Arm(a, a == "D", phase[a], crystal.identity) for a in design.axes]
            v = _project(design, labels, points, crystal, repeats, arms, frames, delta, guide)
            q = v["projected_reach"]
            assert all(m["rms_A"] < 1e-10 for m in q["markers"].values())
            assert all(d["image_changes"] for d in v["along_guides"].values())
            for j, (chain, i) in enumerate(design.donors):
                pos = [design.slots[chain, n] for n in (i, i+1)]
                ends = []
                for a, _, slot in pos:
                    sugar = helix(slot + (-phase[a] if a == "D" else phase[a]), -3) + centre[a]
                    if a == "B" and any(x[0] == "F" for x in pos):
                        # +60° about c, +a, then -c/6 in Cartesian space.
                        x, y, z = sugar
                        h = np.sqrt(3.) / 2
                        sugar = [.5*x - h*y + 42., h*x + .5*y, z - 10.5]
                    ends.append(np.array(sugar))
                assert q["spans_A"][j] == pytest.approx(np.linalg.norm(ends[0] - ends[1]))


def test_step_axis_carries_both_rails_and_the_return_without_moving_other_axes(tmp_path, monkeypatch, capsys):
    args, design, _ = _with_phosphorus(tmp_path, monkeypatch)
    args += ["--project-reach", "--all-paths", "--step-along", "drawing"]
    paths = []
    for name, axes in (("all", []), ("first", ["B"]), ("two", ["F", "D"])):
        out = tmp_path / (name + ".html")
        flags = [item for a in axes for item in ("--step-axis", a)]
        assert main([*args, *flags, "--out", str(out)]) == 0
        printed = capsys.readouterr().out
        data = json.loads(out.with_suffix(".json").read_bytes())
        if axes:
            assert data.pop("step_axes") == [a for a in design.axes if a in axes]
            assert "Drawing axes to step" in printed and "step_axes" in out.read_text()
            assert main([*args, *flags, "--check", str(out)]) == 0
            assert main([*args, "--check", str(out)]) == 2
        else:
            assert "step_axes" not in data and "step_axes" not in out.read_text()
        row, = data["paths"]
        paths.append(row.pop("views"))
        if not axes:
            baseline = data
        assert data == baseline
    assert main([*args, "--step-axis", "D", "--step-axis", "F",
                 "--check", str(tmp_path / "two.html")]) == 0
    assert main([*args, "--step-axis", "B", "--check", str(tmp_path / "two.html")]) == 2

    # First guide occurs twice in the translating walk. Its two copies must agree.
    full, one, two = paths
    assert one[1] == full[1] == two[1]
    for probe, selected in ((one, {"B"}), (two, {"D", "F"})):
        for j in (0, 2):
            assert probe[j]["offsets"] == [j-1 if a in selected else 0 for a in design.axes]
            assert len(probe[j]["rails"]) == 8
            for k, rail in enumerate(probe[j]["rails"]):
                source = full[j] if rail["axis"] in selected else full[1]
                assert rail == source["rails"][k]
            for k, turn in enumerate(probe[j]["crossings"]):
                for end in ("donor", "acceptor"):
                    source = full[j] if turn[end]["axis"] in selected else full[1]
                    assert turn[end] == source["crossings"][k][end]
            assert len(probe[j]["projected_reach"]["spans_A"]) == 6


def test_step_axis_checks_the_drawing_even_without_a_complete_path(tmp_path, monkeypatch, capsys):
    args = synthetic(tmp_path / "packet", monkeypatch, partial=True)
    out = tmp_path / "never.html"
    for flags in (["--step-axis", "G"], ["--step-axis", "D", "--step-axis", "D"]):
        assert main([*args, *flags, "--out", str(out)]) == 2
        assert "--step-axis" in capsys.readouterr().err
        assert not list(tmp_path.glob("never.*"))
    assert main([*args[:-2], "--step-axis", "D", "--cuts", str(tmp_path / "never")]) == 2
    assert not (tmp_path / "never").exists()
    with pytest.raises(ValueError, match="--topology explore"):
        trace.trace_junctions(tmp_path / "packet", 1, 1, step_axes=["D"])
