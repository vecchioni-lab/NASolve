"""A physical search arm need not be an equivalent representative of two other arms."""
from hashlib import sha256
import json
from types import SimpleNamespace

import pytest

from nasolve.cli import main
from nasolve import pre_mr_parts as parts
from .test_pre_mr_parts import coot_templates, layout


@pytest.fixture
def unequal(tmp_path, monkeypatch):
    target = tmp_path / "target.txt"
    target.write_text("A = AAAA\nB = CCCCC\nC = TTGGG\n")
    card = tmp_path / "physical.json"
    runs = [[["A", 1, 2], ["C", 2, 1]], [["B", 1, 3], ["C", 5, 3]]]
    card.write_text(json.dumps(layout(target.read_bytes(), ["A", "B"], runs)))
    def coordinates(work, plans, owner):
        coot_templates(work, plans, owner)
        for index, plan in enumerate(plans, 1):
            path = work / f"template-{index}.pdb"
            lines = []
            for row in path.read_text().splitlines():
                if row.startswith("ATOM"):
                    n = int(row[22:26])
                    slot = n if row[21] == "A" else len(plan["template"]) + 1 - n
                    x = slot * 3.3
                    if row[12:16].strip() == "O3'":
                        x += 1.7 if row[21] == "A" else -1.7
                    row = row[:30] + f"{x:8.3f}{(4 if row[21]=='A' else -4):8.3f}" + row[46:]
                lines.append(row)
            path.write_text("\n".join(lines)+"\n")
    monkeypatch.setattr(parts, "_templates", coordinates)
    monkeypatch.setattr(parts, "installation_from_candidate", lambda _: SimpleNamespace(version="fixture", executable=card))
    lib = tmp_path / "parts"
    parts.build_parts(target, card, lib, coot=card)
    return lib


def test_unequal_body_preserves_atoms_and_replays_after_original_move(unequal, tmp_path):
    out = tmp_path / "proposal"
    args = ["premr", "bend-body", "--parts", str(unequal), "--body", "body_002",
            "--turn", "21", "--azimuth", "90", "--max-shift", "12", "--out", str(out)]
    assert main(args) == 0
    report = json.loads((out/"body-bend.json").read_text())
    before = (unequal/"body_002.pdb").read_bytes()
    after = (out/"model.pdb").read_bytes()
    assert before != after
    fields = lambda data: [row[:30] + row[54:] for row in data.splitlines()]
    assert fields(before) == fields(after)
    assert report["body"]["axis"] == "B" and len(report["sites"]) == 8
    assert len(report["model_pairs"]) == 3 and len(report["internal_links"]) == 6
    assert sum(row["five_prime_OH"] for row in report["physical_ends"]) == 1
    assert len(report["inter_body_crossovers"]) == 1
    assert report["source_model_sha256"] == sha256(before).hexdigest()
    moved = unequal.rename(tmp_path / "relocated library")
    assert main(["premr","inspect-bend-body","--parts",str(moved),"--bend",str(out)]) == 0
    report["motion"]["turn_degrees"] = -21
    (out/"body-bend.json").write_text(json.dumps(report,indent=2)+"\n")
    assert main(["premr","inspect-bend-body","--parts",str(moved),"--bend",str(out)]) == 2


def test_changed_source_and_tight_motion_limit_leave_no_body(unequal, tmp_path):
    from nasolve.pre_mr_physical_arm import build_physical_bend
    output = tmp_path / "unwritten"
    options = dict(turn_degrees=75, azimuth_degrees=10, anchor_slot=None, windows=[], max_shift_A=.001)
    with pytest.raises(ValueError):
        build_physical_bend(unequal, "body_002", output, **options)
    assert not output.exists()
    body = unequal / "body_002.pdb"
    body.write_bytes(body.read_bytes().replace(b" O5'", b" OP3", 1))
    with pytest.raises(ValueError, match="differ from the checked construction"):
        build_physical_bend(unequal, "body_002", output, **options)
    assert not output.exists()


def test_zero_is_the_exact_body_and_unknown_id_is_refused(unequal, tmp_path):
    args = ["premr","bend-body","--parts",str(unequal),"--turn","0","--azimuth","0","--max-shift","4"]
    out = tmp_path/"zero"
    assert main([*args,"--body","body_001","--out",str(out)]) == 0
    assert (out/"model.pdb").read_bytes() == (unequal/"body_001.pdb").read_bytes()
    with pytest.raises(ValueError, match="distinct existing body"):
        from nasolve.pre_mr_physical_arm import plan_physical_bend
        plan_physical_bend(unequal,"unknown",turn_degrees=0,azimuth_degrees=0,max_shift_A=2,windows=[],anchor_slot=None)


def test_prepare_and_verify_bent_arm_from_original_inputs(unequal, tmp_path):
    from nasolve.pre_mr import verify_search
    from nasolve.premr_campaign_inputs import match_prior
    from .test_pre_mr_workset import ROWS, source_mtz

    observed = source_mtz(tmp_path / "measured.mtz", ROWS)
    bend = tmp_path / "curve"
    assert main(["premr", "bend-body", "--parts", str(unequal), "--body", "body_002",
                 "--turn", "21", "--azimuth", "90", "--max-shift", "12", "--out", str(bend)]) == 0
    flat, curved = tmp_path / "flat", tmp_path / "curved"
    args = ["premr", "prepare", "--parts", str(unequal), "--observed-mtz", str(observed),
            "--amplitudes", "FP", "SIGFP", "--free-label", "FREE", "--test-flag-value", "0"]
    assert main([*args, "--out", str(flat)]) == 0
    assert main([*args, "--bent-body", "body_002", str(bend), "--out", str(curved)]) == 0
    reference, child = verify_search(flat), verify_search(curved, observed_mtz=observed)
    assert child["schema"] == "nasolve.pre-mr-search/5"
    assert child["bent_bodies"].keys() == {"body_002"}
    for field in ("target", "strand_lengths", "parts_source", "work_selection", "observations", "parameters"):
        assert child[field] == reference[field]
    assert child["bodies"][0] == reference["bodies"][0]
    assert (curved / "inputs/body_002.pdb").read_bytes() == (bend / "model.pdb").read_bytes()
    assert (curved / "inputs/body_002.pdb").read_bytes() != (flat / "inputs/body_002.pdb").read_bytes()
    with pytest.raises(ValueError, match="models"):
        match_prior(curved, flat)
    unequal.rename(tmp_path / "original parts retired")
    bend.rename(tmp_path / "original shape retired")
    moved = curved.rename(tmp_path / "moved search")
    assert verify_search(moved, observed_mtz=observed) == child


def _proposal(parts_dir, root, name, turn=35):
    from nasolve.pre_mr_physical_arm import build_physical_bend

    build_physical_bend(parts_dir, name, root, turn_degrees=turn, azimuth_degrees=90,
                        max_shift_A=20, windows=[], anchor_slot=None)
    return str(root)


def test_two_replacements_follow_library_ids_and_actual_written_endpoints(unequal, tmp_path):
    import math
    from nasolve.pre_mr import verify_search, _reference
    from nasolve.pre_mr_pose import measure_pose
    from .test_pre_mr import work_mtz

    first = _proposal(unequal, tmp_path / "first", "body_001", 8)
    second = _proposal(unequal, tmp_path / "second", "body_002", 21)
    args = ["premr", "prepare", "--parts", str(unequal), "--body", "body_002", "--body", "body_001",
            "--work-mtz", str(work_mtz(tmp_path / "work.mtz"))]
    flat, curved = tmp_path / "flat", tmp_path / "curved"
    assert main([*args, "--out", str(flat)]) == 0
    assert main([*args, "--bent-body", "body_001", first, "--bent-body", "body_002", second,
                 "--out", str(curved)]) == 0
    distances = []
    for packet in (flat, curved):
        search = verify_search(packet)
        model = packet / "placed.pdb"
        rows, poses, points = [], [], {}
        for i, (submitted, physical) in enumerate(zip(search["bodies"], search["parts_source"]["selected"]), 1):
            assert physical["id"] == ("body_002" if i == 1 else "body_001")
            lines = (packet / submitted["model"]["relative_path"]).read_text().splitlines()
            for line in lines:
                if not line.startswith("ATOM  "):
                    continue
                x, y, z = (float(line[start:start + 8]) for start in (30, 38, 46))
                # A known unit Cartesian rotation and one crystal translation per submitted arm.
                xyz = (x + i * 3, y, z)
                rows.append(line[:30] + "".join(f"{v:8.3f}" for v in xyz) + line[54:])
                points[physical["id"], line[21], int(line[22:26]), line[12:16].strip()] = xyz
            poses.append({"ensemble": submitted["id"], "euler_deg": [0, 0, 0],
                          "fractional_translation": [i * .1, 0, 0]})
        model.write_text("\n".join([*rows, "END", ""]))
        row = {"model": _reference(model, packet), "poses": poses, "rank": 1, "problems": [],
               "map_frame": {"cell": [30, 31, 32, 90, 90, 90], "space_group": "P 1"}}
        pose = measure_pose(packet, search, row)
        original, = search["parts_source"]["strand_crossings"]
        end, = pose["strand_crossings"]
        expected = math.dist(points[tuple(original["donor"])], points[tuple(original["acceptor"])])
        assert end["as_written_distance_A"] == pytest.approx(expected, abs=1e-7)
        assert end["strand"] == original["strand"] and end["after"] == original["after"]
        assert all(("bend" in body) == (packet == curved) for body in pose["bodies"])
        distances.append(expected)
    assert abs(distances[0] - distances[1]) > 0.02


def test_numbered_partial_bent_pose_survives_originals_retirement(unequal, tmp_path, monkeypatch):
    from .test_pre_mr import work_mtz
    from .test_pre_mr_placements import install_test_launcher

    curve = tmp_path / "bend"
    _proposal(unequal, curve, "body_002", 21)
    packet = tmp_path / "search"
    assert main(["premr", "prepare", "--parts", str(unequal), "--body", "body_002", "--body", "body_001",
                 "--bent-body", "body_002", str(curve), "--work-mtz", str(work_mtz(tmp_path / "work.mtz")),
                 "--out", str(packet)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "rigid")
    assert main(["premr", "run", str(packet)]) == 0
    unequal.rename(tmp_path / "retired-parts")
    curve.rename(tmp_path / "retired-motion")
    relocated = packet.rename(tmp_path / "relocated")
    assert main(["premr", "verify", str(relocated), "--run", "1"]) == 0
    out = tmp_path / "rank.json"
    assert main(["premr", "pose", str(relocated), "--run", "1", "--rank", "2", "--out", str(out)]) == 0
    pose = json.loads(out.read_bytes())
    assert pose["schema"] == "nasolve.pre-mr-pose/5" and pose["rank"] == 2
    assert pose["unplaced_bodies"] == ["body_002"]
    body, = pose["bodies"]
    assert body["id"] == "body_001" and body["library_body"] == "body_002"
    assert body["bend"]["model_sha256"] == body["model"]["sha256"]
    edge, = pose["strand_crossings"]
    assert edge["as_written_distance_A"] is None
    assert sum(edge[k]["xyz_A"] is None for k in ("donor", "acceptor")) == 1


def test_bend_source_cannot_be_swapped_or_used_twice(unequal, tmp_path):
    from .test_pre_mr import work_mtz

    second = _proposal(unequal, tmp_path / "second", "body_002")
    args = ["premr", "prepare", "--parts", str(unequal), "--work-mtz", str(work_mtz(tmp_path / "work.mtz"))]
    for options in (["--bent-body", "body_001", second],
                    ["--body", "body_001", "--bent-body", "body_002", second],
                    ["--bent-body", "body_002", second] * 2):
        assert main([*args, *options, "--out", str(tmp_path / "invalid")]) == 2
        assert not (tmp_path / "invalid").exists()
    (tmp_path / "second/model.pdb").write_bytes((unequal / "body_002.pdb").read_bytes())
    assert main([*args, "--bent-body", "body_002", second, "--out", str(tmp_path / "invalid")]) == 2
    assert not (tmp_path / "invalid").exists()


def test_zero_turn_has_distinct_provenance_and_a_relabelled_receipt_cannot_pass(unequal, tmp_path):
    from nasolve.model_assessment import file_sha256
    from nasolve.pre_mr import verify_search
    from nasolve.premr_campaign_build import freeze_builder
    from nasolve.premr_campaign_inputs import match_prior
    from .test_pre_mr_workset import ROWS, source_mtz

    zero = _proposal(unequal, tmp_path / "zero", "body_001", 0)
    case = tmp_path / "case"
    case.mkdir()
    flat, child = tmp_path / "flat", case / "duplexes"
    observed = source_mtz(tmp_path / "flags.mtz", ROWS)
    args = ["premr", "prepare", "--parts", str(unequal), "--observed-mtz", str(observed),
            "--amplitudes", "FP", "SIGFP", "--free-label", "FREE", "--test-flag-value", "0"]
    assert main([*args, "--out", str(flat)]) == 0
    assert main([*args, "--bent-body", "body_001", zero, "--out", str(child)]) == 0
    setup = verify_search(child)
    assert setup["bodies"] == verify_search(flat)["bodies"]
    with pytest.raises(ValueError, match="models"):
        match_prior(child, flat)
    with pytest.raises(ValueError, match="whole fallback"):
        freeze_builder(unequal, case, {}, 10)
    assert not (case / "parts").exists()
    receipt = child / "origin/bend-body_001.json"
    wrong = json.loads(receipt.read_bytes())
    wrong["sites"][0]["physical_site"] = "wrong:99"
    receipt.write_text(json.dumps(wrong, indent=2, sort_keys=True) + "\n")
    digest = file_sha256(receipt)
    setup["bent_bodies"]["body_001"]["receipt_sha256"] = digest
    setup["sources"][receipt.name]["sha256"] = digest
    (child / "setup.json").write_text(json.dumps(setup))
    with pytest.raises(ValueError, match="physical register"):
        verify_search(child)
