"""Reopen a physical expansion and measure the edits in its own, unfolded frame."""
from hashlib import sha256
import json
import math

import pytest

from nasolve.cli import main
from .test_pre_mr_borrow import recipient
from .test_pre_mr_repeat_comparison import matched

gemmi = pytest.importorskip("gemmi")


@pytest.fixture
def expanded(matched, tmp_path):
    _, packet, _ = matched
    pose = tmp_path / "pose.json"
    options = [str(packet), "--run", "1", "--rank", "2"]
    assert main(["premr", "pose", *options, "--repeat-orbits", "--out", str(pose)]) == 0
    generator = json.loads(pose.read_bytes())["repeat_orbits"]["by_operation"][0]["generator"]
    full = tmp_path / "expansion"
    assert main(["premr", "expand-repeat", *options, "--generator=" + generator, "--out", str(full)]) == 0
    return packet, full


def changed(folder, path, edit):
    doc = gemmi.cif.read_file(str(folder / "molecule.cif"))
    doc.sole_block().name = "coordinate_trial"
    edit(doc.sole_block())
    doc.write_file(str(path))
    return path


def move(block, site, atom, shift):
    count = 0
    for row in block.find("_atom_site.", ["auth_asym_id", "auth_seq_id", "label_atom_id", "Cartn_x"]):
        if (row[0], int(row[1]), gemmi.cif.as_string(row[2])) == site + (atom,):
            row[3] = str(float(row[3]) + shift)
            count += 1
    assert count == 1


def review(expansion, output, *extra, check=False):
    return main(["premr", "review-repeat", *map(str, expansion), *map(str, extra),
                 "--check" if check else "--out", str(output)])


def test_trial_remeasures_links_and_keeps_nick_and_image_after_move(expanded, tmp_path, capsys):
    packet, full = expanded
    source = json.loads((full / "assembly.json").read_bytes())
    donor = source["crossovers"][0]
    site = donor["strand"], donor["after"]
    candidate = changed(full, tmp_path / "moved.cif", lambda b: move(b, site, "O3'", 4.0))
    dest = tmp_path / "report"
    args = ["--trial", "Flank", candidate]
    capsys.readouterr()
    assert review(expanded, dest, *args) == 0
    log = capsys.readouterr().out
    assert "Flank" in log and "53" in log and "index.html" in log
    raw = (dest / "review.json").read_bytes()
    report = json.loads(raw)
    assert report["schema"] == "nasolve.pre-mr-repeat-review/1"
    assert report["rank"] == 2 and report["images"] == source["images"]
    assert not report["original_flags_rechecked"]
    assert report["coordinate_basis"] == source["coordinate_basis"]
    assert report["shape"]["donor"] == "donor"
    assert report["design_label"] is None
    assert report["assembly_sha256"] == sha256((full / "assembly.json").read_bytes()).hexdigest()
    assert len(report["template_breaks"]) > 0
    before, trial = report["models"]
    assert before["sha256"] == source["model"]["sha256"]
    assert trial["sha256"] == sha256(candidate.read_bytes()).hexdigest()
    assert trial["movement"]["max_A"] == pytest.approx(4.)
    assert trial["movement"]["atom"] == [*site, "O3'"]
    assert trial["movement"]["C1_rms_A"] == 0
    assert trial["packing"]["status"] == "UNMEASURED"
    assert before["packing"]["status"] == "CONDITIONAL"
    for item in (before, trial):
        trace = {tuple(k): p for k, p in zip(report["contact_atom_order"], item["contact_xyz"], strict=True)}
        for hit in item["contacts"]:
            assert hit["distance_A"] == math.dist(*(trace[tuple(k)] for k in hit["atoms"]))
        assert len(report["contact_atom_order"]) == len(item["contact_xyz"])
        assert all(len(s["features"]) == 14 for s in item["steps"])
        assert len(item["sites"]) == 60
        assert len(item["steps"]) == 53
        assert sum(r["crossing"] for r in item["steps"]) == 5
        assert item["opening"]["after"] == 18 and item["opening"]["at_junction"]
        assert "O3_O5_A" in item["opening"] and "distance_A" not in item["opening"]
        assert item["review"]
    changes = [(a["strand"], a["after"]) for a, b in zip(before["steps"], trial["steps"])
               if a["distance_A"] != b["distance_A"]]
    assert changes == [site]
    html = (dest / "index.html").read_bytes()
    assert b"Flank" in html and b"<canvas" in html
    assert b"function drawScene(" in html and b"__REPEAT_" not in html
    assert str(tmp_path).encode() not in html + raw
    moved = tuple(p.rename(p.with_name(p.name + "-new")) for p in (packet, full))
    new_arg = args[:2] + [candidate.rename(tmp_path / "trial.cif")]
    page = dest.rename(tmp_path / "portable")
    assert review(moved, page, *new_arg, check=True) == 0
    assert review(moved, page, check=True) == 2
    (page / "index.html").write_bytes(html + b" ")
    assert review(moved, page, *new_arg, check=True) == 2
    assert (page / "review.json").read_bytes() == raw


@pytest.mark.parametrize("file", ["assembly.json", "molecule.cif"])
def test_replay_requires_both_original_expansion_files(expanded, tmp_path, file):
    _, folder = expanded
    path = folder / file
    path.write_bytes(path.read_bytes() + b" ")
    assert review(expanded, tmp_path / "bad") == 2
    assert not (tmp_path / "bad").exists()


def test_coordinate_edits_only_and_no_writes_into_inputs(expanded, tmp_path):
    packet, full = expanded
    dest = tmp_path / "output"
    def change(tag, value):
        return lambda b: b.find_values("_atom_site." + tag).__setitem__(0, value)
    for idx, operation in enumerate([
        change("label_seq_id", "999"), change("auth_asym_id", "Y"),
        change("B_iso_or_equiv", "48.7"), change("occupancy", "0"),
        change("label_alt_id", "z"), change("type_symbol", "Ne"), change("Cartn_z", "nan"),
        lambda b: b.set_pair("_cell.length_a", "40"),
    ]):
        path = changed(full, tmp_path / f"t-{idx}.cif", operation)
        assert review(expanded, dest, "--trial", "edit", path) == 2
        assert not dest.exists()
    parent = full / "molecule.cif"
    for label in ("../bad", "<img>", "As placed", ""):
        assert review(expanded, dest, "--trial", label, parent) == 2
    assert review(expanded, dest, "--trial", "Edit", parent, "--trial", "edit", parent) == 2
    for bad in (full / "bad", packet / "searches" / "bad"):
        assert review(expanded, bad) == 2
        assert not bad.exists()
    assert review(expanded, dest) == 0
    assert review(expanded, dest) == 2
    assert review(expanded, dest, check=True) == 0


@pytest.mark.parametrize("matched", ["observed"], indirect=True)
def test_flagged_expansion_retains_separate_original_flag_proof(expanded, tmp_path):
    label = "Bend +30°, tips free"
    inputs = ("--trial", label, expanded[1] / "molecule.cif", "--design-label", "Example strand")
    original = ("--observed-mtz", tmp_path / "work.mtz")
    dest = tmp_path / "checked"
    assert review(expanded, dest, *inputs, *original) == 0
    result = json.loads((dest / "review.json").read_bytes())
    assert result["original_flags_rechecked"]
    assert result["models"][1]["name"] == label
    assert result["design_label"] == "Example strand"
    assert review(expanded, dest, *inputs, check=True) == 2
    assert review(expanded, dest, *inputs, *original, check=True) == 0
    assert review(expanded, dest, "--trial", "Other", *inputs[2:], *original, check=True) == 2
    assert review(expanded, dest, *inputs[:-1], "Different", *original, check=True) == 2


def test_unwitnessed_global_translation_and_invalid_sites(expanded, tmp_path):
    def translate(block):
        for r in block.find("_atom_site.", ["Cartn_y"]):
            r[0] = str(float(r[0]) + 3)

    path = changed(expanded[1], tmp_path / "translated.cif", translate)
    dest = tmp_path / "translated"
    assert review(expanded, dest, "--trial", "Moved", path) == 0
    moved = json.loads((dest / "review.json").read_bytes())["models"][1]
    assert not moved["movement"]["frame_witnesses"]
    assert moved["movement"]["C1_rms_A"] == pytest.approx(3.)
    assert moved["packing"]["status"] == "UNMEASURED"
    assert "below_2_2" not in moved["packing"]
    assert moved["versus_placement"]["contacts"]["retained"] == moved["in_molecule"]["below_2_2"]
    path.write_bytes(path.read_bytes() + b"\ndata_unexpected\n_cell.length_a 99\n")
    assert review(expanded, tmp_path / "wrong", "--trial", "Two", path) == 2


@pytest.mark.parametrize("command", ["review-repeat", "compare-repeats"])
def test_contact_tools_explain_missing_spatial_library(command, monkeypatch, capsys):
    import sys
    monkeypatch.setitem(sys.modules, "scipy.spatial", None)
    args = [] if command == "review-repeat" else ["--straight-run", "1", "--bent-run", "1"]
    assert main(["premr", command, "example", "other", *args, "--out", "dest"]) == 2
    assert "topology-fit" in capsys.readouterr().err


def test_conditional_full_cell_counts_external_pairs_once():
    from nasolve.pre_mr_repeat_frame import cell_contacts

    frame = {"space_group": "P 63", "cell": [60, 60, 90, 90, 90, 120]}
    assembly = {"source_frame": frame, "images": ["x,y,z", "-y,x-y,z", "-x+y,-x,z"]}
    moves = {"frame_witnesses": [1, 2, 3], "copy_residual_A": 0., "tolerance_A": 1.e-5}
    # A lattice join across a and a neighbour half a cell above. The two copies
    # yield two basal contacts and two opposite ends of the c repeat.
    atoms = {("A", 1, "P"): [0., 0., 0.], ("B", 2, "P"): [59., 0., 0.],
             ("C", 3, "P"): [0., 0., 44.]}
    result = cell_contacts(assembly, atoms, moves)
    assert result["molecule_images"] == ["x,y,z", "x-y,x,z+1/2"]
    assert result["below_2_2"] == 6 and result["below_1_2"] == 4
    assert len({tuple(h["atoms"]) for h in result["contacts"]}) == 6
    assert any(h["target_translation"][2] for h in result["contacts"])
    frame["space_group"] = "P 3"
    assert cell_contacts(assembly, atoms, moves)["below_2_2"] == 1
    frame["cell"][2] = 4.
    assert cell_contacts(assembly, atoms, moves)["status"] == "UNMEASURED"
    frame["space_group"] = "R 3:H"
    assert cell_contacts(assembly, atoms, moves)["status"] == "UNMEASURED"


def test_unmeasured_is_neither_a_recovery_nor_a_new_defect():
    from nasolve.pre_mr_repeat_review import _change

    def record(unknown):
        return {"contacts": [], "steps": [dict(strand="A", after=1, OP_sign=None,
                outside=[] if unknown else ["angle"], unmeasured=["angle"] if unknown else [])]}

    lost = _change(record(False), record(True))["outside_terms"]
    assert lost["outside_to_unknown"] == 1 and lost["lost"] == 0
    seen = _change(record(True), record(False))["outside_terms"]
    assert seen["unknown_to_outside"] == 1 and seen["new"] == 0


def test_repair_radius_is_optional_and_bound_to_the_named_writer(expanded, tmp_path, capsys):
    _, full = expanded
    cut = json.loads((full / "assembly.json").read_bytes())["crossovers"][0]
    ch, n = cut["strand"], cut["after"]
    moved = changed(full, tmp_path / "moved.cif", lambda b: move(b, (ch, n+1), "O5'", 70.0))
    args = ["--trial", "Trial", moved]
    plain = tmp_path / "plain-review"
    assert review(expanded, plain, *args) == 0
    dest = tmp_path / "review"
    capsys.readouterr()
    assert review(expanded, dest, *args, "--repair-radius", "2") == 0
    assert "Fixed C1′" in capsys.readouterr().out
    r = json.loads((dest / "review.json").read_bytes())
    legacy = json.loads((plain / "review.json").read_bytes())
    assert "fixed_C1" not in legacy["limits"]
    limits = r["limits"].pop("fixed_C1")
    assert limits["radius_A"] == 2.
    assert limits["C1_O5_max_A"] == pytest.approx(6.6244243, abs=1.e-6)
    assert limits["C1_C1_max_A"] > limits["C1_O5_max_A"]
    assert len(limits["C1_O5_terms"]) == 8
    for model in r["models"]:
        steps = model["steps"]
        assert len(steps) == 53 and sum(s["crossing"] for s in steps) == 5
        sites = {(a["strand"], a["position"]): a for a in model["sites"]}
        for s in steps:
            a, i = s["strand"], s["after"]
            u, v = sites[a, i], sites[a, i+1]
            b = s.pop("fixed_C1")
            assert math.dist(u["C1"], v["O5"]) == pytest.approx(b["C1_O5_A"])
            assert b["C1_C1_A"] == pytest.approx(math.dist(u["C1"], v["C1"]))
            if (a, i) == (ch, n) and model["name"] == "Trial":
                assert b["O5_floor_A"] > 2 and b["new_P_excluded"]
    assert r == legacy
    assert review(expanded, dest, *args, "--repair-radius", 2, check=True) == 0
    assert review(expanded, dest, *args, "--repair-radius", 3, check=True) == 2
    assert review(expanded, dest, *args, check=True) == 2
    assert review(expanded, plain, *args, check=True) == 0
    assert "Fixed C1′" in (dest / "index.html").read_text()


def test_fixed_c1_allows_a_free_phosphorus_without_forgetting_o5():
    from nasolve.pre_mr_repeat_review import _fixed_c1

    limits = dict(C1_O5_max_A=6.625, C1_P_max_A=5.381, C1_C1_max_A=11.687, radius_A=2., guard_A=.0001)
    row = dict(oxygen_floor_A=1., carbon_floor_A=.5, PO_floor_A=2.01)
    def inspect(x, end=8.2):
        return _fixed_c1(row, [0, 0, 0], {"C1": [end, 0, 0], "P": [7., 0, 0], "O5": [x, 0, 0]}, limits)

    assert inspect(8.625)["retained_P_excluded"]
    assert not inspect(8.62505)["new_P_excluded"]
    assert inspect(8.657)["new_P_excluded"]
    assert inspect(8.657)["O5_floor_A"] == pytest.approx(2.032)
    assert inspect(6.0, 14.)["fixed_span_excluded"]
    assert inspect(6.0, 14.)["new_P_excluded"]
    row["PO_floor_A"] = 0.
    row["oxygen_floor_A"] = 3.
    assert inspect(6.0)["new_P_excluded"]


@pytest.mark.parametrize("value", ["nan", "inf", "-0.1"])
def test_bad_repair_radius_refused_before_publication(expanded, tmp_path, value):
    dest = tmp_path / "bad"
    assert review(expanded, dest, "--repair-radius", value) == 2
    assert not dest.exists()


def test_stitch_window_distinguishes_attempts_from_refinement():
    from nasolve.stitch_window import gap_class, stitch_window

    limits = stitch_window(None)
    assert limits == {"maximum_A": 6.5, "routine_through_A": 4., "ordinary_recognition_A": 3.}
    assert [gap_class(d, limits) for d in (None, 1.607, 3., 3.2, 4., math.nextafter(4., 5.),
                                          6.5, math.nextafter(6.5, 7.))] == [
        "UNMEASURED", "ROUTINE", "ROUTINE", "ROUTINE", "ROUTINE", "CAUTION", "CAUTION", "OVER_LIMIT"]
    assert gap_class(3.2, stitch_window(3.)) == "OVER_LIMIT"
    assert gap_class(7., stitch_window(7.)) == "CAUTION"


def test_stitch_rechecks_declared_steps_and_preserves_nick_contacts_and_holds(expanded, tmp_path, capsys):
    default, custom = tmp_path / "default", tmp_path / "custom"
    capsys.readouterr()
    assert review(expanded, default) == 0
    assert "Stitch starts" in capsys.readouterr().out
    before = json.loads((default / "review.json").read_bytes())
    assert before["limits"]["stitch"]["maximum_A"] == 6.5
    assert "stitchMax" in (default / "index.html").read_text()
    assert review(expanded, custom, "--stitch-max", 999) == 0
    after = json.loads((custom / "review.json").read_bytes())
    assert after["limits"]["stitch"]["maximum_A"] == 999
    a, b = before["models"][0], after["models"][0]
    assert a["review"] == b["review"] and "OPEN_BACKBONE" in b["review"]
    assert a["contacts"] == b["contacts"] and a["packing"] == b["packing"]
    assert a["stitch"]["counts"]["OVER_LIMIT"] and b["stitch"]["counts"]["OVER_LIMIT"] == 0
    assert sum(b["stitch"]["counts"].values()) == 53
    assert b["stitch"]["above_ordinary_recognition"] == sum(s["distance_A"] > 3 for s in b["steps"])
    assert b["stitch"]["autorefine"] == "HOLD"
    assert "stitch_start" not in b["opening"]
    assert all("stitch_start" not in s for s in b["template_distances"])
    for u, v in zip(a["steps"], b["steps"], strict=True):
        assert u.pop("stitch_start") in ("ROUTINE", "CAUTION", "OVER_LIMIT")
        assert v.pop("stitch_start") in ("ROUTINE", "CAUTION")
        assert u == v
    assert review(expanded, custom, "--stitch-max", 999, check=True) == 0
    assert review(expanded, custom, check=True) == 2
    assert review(expanded, default, "--stitch-max", 3, check=True) == 2
    for i, value in enumerate(["0", "-2", "nan", "inf"]):
        dest = tmp_path / f"bad-{i}"
        assert review(expanded, dest, "--stitch-max", value) == 2
        assert not dest.exists()


def test_stitch_window_reopens_pre_window_report(expanded, tmp_path):
    from nasolve.pre_mr_repeat_page import publish

    old = tmp_path / "old"
    assert review(expanded, tmp_path / "fresh", "--repair-radius", 2) == 0
    r = json.loads((tmp_path / "fresh/review.json").read_bytes())
    del r["limits"]["stitch"]
    for m in r["models"]:
        del m["stitch"]
        for s in m["steps"]:
            del s["stitch_start"]
    publish(old, r, "review", False)
    prior = {f.name: f.read_bytes() for f in old.iterdir()}
    assert review(expanded, old, "--repair-radius", 2, check=True) == 0
    assert review(expanded, old, "--repair-radius", 2, "--stitch-max", 6.5, check=True) == 2
    assert {f.name: f.read_bytes() for f in old.iterdir()} == prior
    (old / "review.json").write_bytes(b'{}')
    assert review(expanded, old, "--repair-radius", 2, check=True) == 2


@pytest.mark.parametrize("issue", ["INTERNAL_CONTACTS", "CELL_CONTACTS", "CELL_UNMEASURED",
                                    "CHECK_CHEMISTRY", "OPEN_BACKBONE", "REVIEW_CHEMISTRY_AND_DENSITY"])
def test_routine_start_cannot_clear_a_final_hold_or_certify_native_chemistry(issue):
    from nasolve.pre_mr_repeat_review import _stitch_starts
    from nasolve.stitch_window import stitch_window

    m = {"steps": [{"distance_A": 1.607}], "review": [issue]}
    _stitch_starts(m, stitch_window(None))
    assert m["stitch"]["all_within_maximum"]
    assert m["stitch"]["autorefine"] == ("UNVERIFIED" if issue == "REVIEW_CHEMISTRY_AND_DENSITY" else "HOLD")
    assert m["review"] == [issue]


def _printed_commands(text, verb):
    import shlex
    return [shlex.split(line.strip()) for line in text.splitlines()
            if line.strip().startswith("nasolve premr " + verb + " ")]


def test_cli_carries_real_images_from_verified_ranks_into_fresh_reviews(matched, tmp_path, capsys):
    _, packet, _ = matched
    packet = packet.rename(tmp_path / "Sam's curved packet")
    capsys.readouterr()
    assert main(["premr", "verify", str(packet), "--run", "1"]) == 0
    poses = _printed_commands(capsys.readouterr().out, "pose")
    assert poses and all("--repeat-orbits" in args for args in poses)
    pose = next(args for args in poses if args[args.index("--rank") + 1] == "2")
    assert str(packet) in pose and "--observed-mtz" not in pose
    assert main(pose[1:]) == 0
    output = capsys.readouterr().out
    assert "with pose --repeat-orbits" not in output
    commands = _printed_commands(output, "expand-repeat")
    assert len(commands) >= 2
    assert len(set(args[-1] for args in commands)) == len(commands)
    for args in commands:
        assert "--rank" in args and args[args.index("--rank") + 1] == "2"
        assert main(args[1:]) == 0
        folder = tmp_path / args[args.index("--out") + 1]
        generator = json.loads((folder / "assembly.json").read_bytes())["images"][1]
        assert "--generator=" + generator in args
        review_args, = _printed_commands(capsys.readouterr().out, "review-repeat")
        assert main(review_args[1:]) == 0
        check, = _printed_commands(capsys.readouterr().out, "review-repeat")
        assert "--check" in check and main(check[1:]) == 0
        assert not _printed_commands(capsys.readouterr().out, "review-repeat")
    assert main(pose[1:]) == 0
    again = _printed_commands(capsys.readouterr().out, "expand-repeat")
    assert set(args[-1] for args in commands).isdisjoint(args[-1] for args in again)


def test_cli_repeat_recheck_keeps_all_inputs(expanded, tmp_path, capsys):
    full = expanded[1]
    candidate = changed(full, tmp_path / "trial #1.cif", lambda block: None)
    page = tmp_path / "audit"
    capsys.readouterr()
    assert review(expanded, page, "--stitch-max", "5.55", "--repair-radius", "2",
                  "--trial", "Unchanged", candidate) == 0
    check, = _printed_commands(capsys.readouterr().out, "review-repeat")
    assert "--check" in check and "--out" not in check and str(candidate) in check
    assert main(check[1:]) == 0


@pytest.mark.parametrize("matched", ["observed"], indirect=True)
def test_flagged_route_keeps_original_proof_and_hands_the_physical_order_to_doctor(matched, tmp_path, capsys):
    import shlex
    from nasolve.register_doctor import main as doctor
    _, packet, _ = matched
    original = str(tmp_path / "work.mtz")
    capsys.readouterr()
    assert main(["premr", "verify", str(packet), "--run", "1", "--observed-mtz", original]) == 0
    for action in ("pose", "expand-repeat", "review-repeat"):
        text = capsys.readouterr().out
        if action == "review-repeat":
            advice, = [shlex.split(line.strip()) for line in text.splitlines()
                       if line.strip().startswith("nasolve-register-doctor assess ")]
        command = _printed_commands(text, action)[0]
        assert command[command.index("--observed-mtz") + 1] == original
        assert main(command[1:]) == 0
    reopen, = _printed_commands(capsys.readouterr().out, "review-repeat")
    assert "--check" in reopen and original in reopen and main(reopen[1:]) == 0
    assert "--centre" in advice and original not in advice and "--map" not in advice
    assert doctor(advice[1:]) == 0
    out = tmp_path / advice[advice.index("--out") + 1]
    checked = json.loads((out / "doctor.json").read_bytes())
    assert checked["design"]["target_site_count"] == 60
    assert checked["model"]["site_count"] == 60
    assert checked["action"] == "REVIEW_BACKBONE_PATHS" and not checked["adopted"]
