"""Junction positions, arm order and physical nicks in a three-duplex placement."""
from itertools import product
import json
from pathlib import Path

import pytest

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")

from nasolve.cli import main
from nasolve.pre_mr_batch import _request
from nasolve.pre_mr_drawing import parse_starts, write_layout
from nasolve.pre_mr_parts import _body_layout, _layout

from nasolve import pre_mr_trace as trace
from nasolve import pre_mr_trace_images as images


def drawings(out, index=1):
    inputs = Path(__file__).resolve().parents[1] / "examples" / "899" / "inputs"
    row = _request((inputs / "two.json").read_bytes())[index]
    write_layout(inputs / row["target"], inputs / row["drawing"], out, row["axes"],
                 row["five_prime"], parse_starts(row["strand_starts"]), row["accepted_issues"])
    return _layout(out / "target.txt", out / "layout.json")


@pytest.mark.parametrize("index,start,sites,predecessor", [
    (0, 10, [4, 13, 22], ("H", 22, "D", 23)),
    (1, 2, [4, 12, 21], ("L", 21, "H", 22)),
])
def test_drawing_preserves_both_rails_and_the_real_nick(tmp_path, index, start, sites, predecessor):
    strands, plans = drawings(tmp_path / "case", index)
    layout = trace.triangle(strands, plans, {"G": start})
    assert layout.axes == ("B", "D", "F") and layout.length == 21
    assert len(layout.slots) == len(set(layout.slots.values())) == 126
    assert [x[1] for x in layout.donors if x[0] == "G"] == sites
    assert sorted(layout.drawing(x)[1] for x in layout.donors if x[0] == "G") == [5, 13, 22]
    assert layout.drawing(("G", 1)) == ("G", start)
    assert ("G", 26) not in layout.donors
    assert layout.intervals == {"B": [8, 16], "D": [7, 16], "F": [7, 16]}
    bodies, _ = _body_layout(strands, plans)
    names = trace.chain_labels(layout, list(reversed(bodies)))
    source, first, target, last = predecessor
    assert names[("G", first)] == (source, first)
    assert names[("G", last)] == (target, last)
    # Renaming in a written rank must not change the order of the arms.
    b = next(b for b in bodies if source in b["chain_ids"].values())
    b["written_chain_ids"] = {x: ("X" if x == source else x) for x in b["chain_ids"].values()}
    assert trace.chain_labels(layout, bodies)[("G", first)] == ("X", first)
    b["written_chain_ids"][source] = target
    with pytest.raises(ValueError, match="chain"):
        trace.chain_labels(layout, bodies)


def test_a_drawing_with_an_incomplete_arm_is_not_an_axial_repeat(tmp_path):
    strands, plans = drawings(tmp_path / "case")
    plans[0]["sites"].pop()
    with pytest.raises(ValueError):
        trace.triangle(strands, plans, {"G": 2})


@pytest.mark.parametrize("reverse", [True, False])
def test_each_host_position_is_used_once_including_a_wrap(reverse):
    for offset in (-1, 0, 1, 9, 20, 21):
        target = [(s, t + add) for s, add in (("A", 1), ("B", 3)) for t in range(21)]
        result = [images.shift(s, t, 21, reverse, offset) for s, t in target]
        assert sorted(x[:2] for x in result) == sorted(target)
        assert {z for _, _, z in result} <= {-1, 0, 1}
        for slot in range(3, 22):
            a, b = (images.shift(s, slot, 21, reverse, offset) for s in ("A", "B"))
            assert (a[1] + 21 * a[2]) == (b[1] + 21 * b[2])
    assert images.shift("B", 3, 21, reverse, -1) == (("A", 20, 0) if reverse else ("B", 23, -1))


def test_cyclic_assignment_keeps_the_measured_host_image_and_species():
    group = [images.Arm(axis, False, phase, gemmi.Op(op)) for axis, phase, op in
             zip("DBF", (9, 9, 9), ("x,y,z", "x+1,y,z", "x,y+1,z"))]
    trials = list(images.adjacent(group))
    assert [(r, d) for r, d, _ in trials] == list(product((0, 120, 240), (-1, 0, 1)))
    turn = trials[5][2]
    assert [a.host for a in turn] == list("BFD")
    assert [a.phase for a in turn] == [10] * 3
    assert [a.image.triplet() for a in turn] == ["x+1,y,z", "x,y+1,z", "x,y,z"]


def test_joint_image_uses_both_distances_and_unwrapped_translation():
    # Orthogonal P1 cell. The displacement of two cells must not be reduced modulo one.
    crystal = images.Crystal([30., 31., 32., 90., 90., 90.], "P 1")
    a = np.array([[[0., 0., 0.], [4., 1., 0.]]])
    b = a + np.array([62.5, 0., 0.])
    edges = list(crystal.join(a, b, .1))
    assert len(edges) == 1
    i, j, op, distances = edges[0]
    assert (i, j) == (0, 0) and op.triplet() == "x-2,y,z"
    assert list(distances) == pytest.approx([2.5, 2.5])
    b[0, 1, 0] -= 30.
    assert list(crystal.join(a, b, .1)) == []


def test_inconsistent_images_do_not_close_a_triangle():
    i = gemmi.Op("x,y,z")
    j = gemmi.Op("x+1,y,z")
    e = (0, 0, i, (2.5, 2.5))
    other = (0, 0, j, (2.5, 2.5))
    assert not list(images.closed([e], [e], [other]))
    assert len(list(images.closed([other], [other], [e]))) == 1
    assert len(list(images.closed([e], [other], [other]))) == 1


def test_read_only_command_requires_written_rank_and_fresh_destination(tmp_path, capsys):
    packet = tmp_path / "elsewhere"
    packet.mkdir()
    held = tmp_path / "held.json"
    held.write_text("{}")
    args = ["premr", "trace", str(packet), "--run", "1", "--rank", "1", "--out"]
    assert main([*args, str(held)]) == 2
    assert "already exists" in capsys.readouterr().err
    assert json.loads(held.read_text()) == {}
    new = tmp_path / "new.json"
    assert main([*args, str(new)]) == 2
    assert not new.exists()


def test_nine_cuts_include_all_external_and_wrap_attachments(tmp_path):
    from nasolve.pre_mr_trace_cuts import assignments, paths_on_hosts

    strands, plans = drawings(tmp_path / "case")
    design = trace.triangle(strands, plans, {"G": 2})
    base = [images.Arm(axis, True, 9, gemmi.Op("x,y,z")) for axis in "DBF"]
    repeats = {axis: gemmi.Op("x,y,z+1") for axis in design.axes}
    paths = paths_on_hosts(design)
    assert len(paths) == 13
    assert sum(len(path) - 1 for path in paths.values()) == 113
    labels = trace.chain_labels(design, _body_layout(strands, plans)[0])
    order = {slot: site for site, slot in design.slots.items()}
    counts = []
    for turn, step, arms in images.adjacent(base):
        by_axis = dict(zip(design.axes, arms))
        rows = []
        for site, (axis, side, t) in sorted(design.slots.items()):
            k, op = images.locate(by_axis[axis], side, t, 21, repeats)
            address = order[k]
            rows.append({"physical": trace._label(site), "written": trace._label(labels[address]),
                         "operator": op.triplet()})
        hosts, joins = assignments(design, labels, rows)
        assert len(joins) == 119 and len(hosts) == 126
        assert len({site for site, op in hosts.values()}) == 126
        assert set(hosts) == set(design.slots)
        assert sum(e["crossover"] for e in joins) == 6
        assert not any(("G", 26) == e["target_linear"][0] for e in joins)
        assert all(not e["conserved"] for e in joins if e["crossover"])
        # Also rebuild the incoming group where the new route runs
        # straight across what used to be two distinct physical strands.
        by_kind = {k: sum(e["kind"] == k for e in joins)
                   for k in ("crossover", "axial_wrap", "new_predecessor")}
        counts.append(tuple(by_kind.values()))
    assert counts == [(6, 6, 7), (6, 5, 6), (6, 6, 7)] * 3
    rows[-1]["written"] = rows[-2]["written"]
    with pytest.raises(ValueError, match="once"):
        assignments(design, labels, rows)


def test_no_silent_choice_of_minimum_or_coordinate_output(tmp_path, capsys):
    packet = tmp_path / "packet"
    packet.mkdir()
    args = ["premr", "trace", str(packet), "--run", "1", "--rank", "1"]
    assert main([*args, "--minimum", "1"]) == 2
    assert "--cuts" in capsys.readouterr().err
    assert main([*args, "--cuts", str(packet / "other")]) == 2
    assert "outside" in capsys.readouterr().err
    assert not list(packet.iterdir())


def test_rethreaded_coordinate_file_contains_the_target_and_all_bridges(tmp_path):
    from nasolve.pre_mr_parts import _BASE_ATOMS, _required_atoms
    from nasolve.pre_mr_trace_cuts import _construct, paths_on_hosts
    from nasolve.model_assessment import file_sha256
    from .test_phosphate_duplex import FRAMES

    strands, plans = drawings(tmp_path / "target")
    design = trace.triangle(strands, plans, {"G": 2})
    labels = trace.chain_labels(design, _body_layout(strands, plans)[0])
    # Place a synthetic ordered sugar trace on each fragment. The checked
    # catalogue model supplies the atom identities of the four DNA monomers.
    parent = gemmi.read_structure(str(FRAMES / "C_G.pdb"))
    parent.spacegroup_hm = "P 1"
    parent.cell = gemmi.UnitCell(100, 100, 100, 90, 90, 90)
    crystal = images.Crystal(list(parent.cell.parameters), parent.spacegroup_hm)
    chain = parent[0][0]
    bases = {r.name[-1]: {a.name: np.array(a.pos.tolist()) for a in r} for r in chain}
    original = {}
    for piece, path in enumerate(paths_on_hosts(design).values()):
        template_start = 0 if path[0][1] == 1 else 1
        for (s, n), residue in zip(path, list(chain)[template_start:]):
            template = {a.name: np.array(a.pos.tolist()) for a in residue}
            before = strands[s][n - 1]
            points = {}
            for name in _required_atoms(before, n):
                if name in _BASE_ATOMS[before].split():
                    xyz = bases[before][name] - bases[before]["C1'"] + template["C1'"]
                else:
                    xyz = template[name]
                points[name] = xyz + [7.25 * piece, 0., 0.]
            original[s, n] = points
    points = {design.slots[k]: v for k, v in original.items()}
    arms = [images.Arm(axis, True, 9, crystal.identity) for axis in "DBF"]
    neighbors = {axis: gemmi.Op("x,y,z-1") for axis in design.axes}
    trial = trace._evaluate(design, labels, points, crystal, neighbors, arms)
    trial.update(rotation_degrees=0, step=0)
    assert trial["changed_letters"] == 82
    out = tmp_path / "trial"
    out.mkdir()
    item = _construct(out, parent, design, labels, original, trial, crystal)
    written = out / "construction.json"
    assert item["sha256"] == file_sha256(written)
    evidence = json.loads(written.read_bytes())
    assert not evidence["refined"] and not evidence["adopted"]
    assert len(evidence["written_joins"]) == 119
    assert len(evidence["restored_bridges"]) == 17
    assert item["phosphates"] == evidence["phosphates"] == {
        "removed": 5, "inserted": 5, "replaced": 12, "retained": 102,
    }
    assert sum(r["crossover"] for r in evidence["written_joins"]) == 6
    assert sum(r["base_transfer"] is not None for r in evidence["sites"]) == 82
    model = out / evidence["model"]["path"]
    assert evidence["model"]["sha256"] == file_sha256(model)
    residues = gemmi.read_structure(str(model))[0]
    assert len(residues) == 7 and residues.count_atom_sites() == 2562
    for strand in residues:
        assert "".join(r.name[-1] for r in strand) == strands[strand.name]
        assert all(("P" in residue) == (i > 0) for i, residue in enumerate(strand))
    # Reporting a long attachment is essential even with an enclosed PO4.
    assert item["maximum_C_O_A"] > 3
    assert evidence["ends"][-1] == {"strand": "G", "first": "G:2", "last": "G:1"}


def test_steps_follow_the_requested_direction_on_a_mixed_face_placement():
    group = [images.Arm(axis, rev, phase, gemmi.Op("x,y,z")) for axis, rev, phase in
             zip("BFD", (True, False, False), (5, 0, 0))]
    drawn = list(images.adjacent(group, "drawing"))
    assert [a.phase for a in drawn[2][2]] == [4, 1, 1]
    assert [a.phase for a in drawn[5][2]] == [1, 1, 4]
    assert [a.phase for a in list(images.adjacent(group))[2][2]] == [6, 1, 1]


def test_original_phosphorus_density_cannot_follow_a_transplanted_phosphate():
    test = {"A:2": 2.2, "D:4": -3.1}
    trial = {"sites": [
        {"written": "A:2", "physical": "G:1", "target_phosphate": False},
        {"written": "B:1", "physical": "G:2", "target_phosphate": True},
        {"written": "D:4", "physical": "G:3", "target_phosphate": True}]}
    trace.mark_phosphates(trial, test)
    assert [s["placed_P_difference_sigma"] for s in trial["sites"]] == [2.2, None, -3.1]
    assert trial["phosphate_changes"] == {"removed": 1, "needed": 1}
    # Count and signed values are observations on the placed model only.
    assert all("target_P_difference_sigma" not in s for s in trial["sites"])
    assert "score" not in trial


def test_absent_difference_map_is_not_a_phosphate_measurement(tmp_path):
    frame = {"columns": ["H", "K", "L", "F", "SIGF", "FWT", "PHWT"]}
    result, readings = trace.phosphate_readings(tmp_path, {"map_frame": frame}, {}, {}, {})
    assert result["status"] == "NO_DIFFERENCE_COEFFICIENTS" and readings is None

def test_search_keeps_the_original_indices_across_small_blocks(monkeypatch):
    crystal = images.Crystal([30., 31., 32., 90., 90., 90.], "P 1")
    # Block boundaries can separate two compatible host assignments.
    left = np.array([[[0., y, 0.], [4., y + 1., 0.]] for y in (0., 4., 9.)])
    right = left[::-1] + [62.5, 0., 0.]
    monkeypatch.setattr(images, "_BLOCK_PAIRS", 4)
    matches = [(i, j, op.triplet()) for i, j, op, _ in crystal.join(left, right, .1)]
    assert sorted(matches) == [(i, 2 - i, "x-2,y,z") for i in range(3)]
