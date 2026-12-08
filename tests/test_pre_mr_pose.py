"""Known rigid poses, the original crystal image, and a relocated native rank."""
import json
import math

import numpy as np
import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from nasolve.pre_mr import _reference
from nasolve.pre_mr_pose import measure_pose

from .test_pre_mr import work_mtz
from .test_pre_mr_placements import install_test_launcher


XYZ = [(0, 0, 0), (1.2, 0.3, -0.2), (0.2, 1.4, 0.5), (-0.4, 0.2, 1.5), (0.6, -1.0, 0.5)]
ATOMS = ("C1'", "C2'", "O4'", "N9", "O3'")


def coordinate_rows(chain="A", position=1, xyz=XYZ, atoms=ATOMS):
    return "".join(
        f"ATOM  {i:5d} {atom:>4s}  DA {chain}{position:4d}    {x:8.3f}{y:8.3f}{z:8.3f}"
        f"  1.00 20.00           {atom[0]}\n"
        for i, (atom, (x, y, z)) in enumerate(zip(atoms, xyz), 1)
    )


def write_model(path, text):
    path.write_text(text + "END\n")
    return path


def fixture_pose(tmp_path, chains=("A",), *, both=True, shift=0, curved=False):
    bodies, written, poses = [], [], []
    for i, chain in enumerate(chains, 1):
        name = f"body_{i:03d}"
        atoms = ATOMS if i == 1 else (*ATOMS[:-1], "P")
        source = write_model(tmp_path / f"{name}.pdb", coordinate_rows(chain, i, atoms=atoms))
        bodies.append({"id": name, "model": _reference(source, tmp_path), "nucleotides": 1})
        if i > 1 and not both:
            continue
        # Original-coordinate quarter turn about z, with a separate translation for each body.
        target = [(-y + 3 * i + shift, x, z) for x, y, z in XYZ]
        if curved:
            x, y, z = target[3]
            target[3] = (x + 0.1, y, z)
        written.append(coordinate_rows(chain, i, target, atoms))
        poses.append({"ensemble": name, "euler_deg": [90., 0., 0.], "fractional_translation": [.1 * i, 0., 0.]})

    placed = write_model(tmp_path / "placed.pdb", "".join(written))
    search = {"bodies": bodies, "strand_lengths": {"Q": len(chains)},
              "target_copies": 1, "target_nucleotides": len(chains)}
    row = {"model": _reference(placed, tmp_path), "poses": poses, "rank": 1, "problems": [],
           "map_frame": {"cell": [30, 31, 32, 90, 90, 90], "space_group": "P 1"}}
    return search, row


def test_transform_recreates_the_written_positions(tmp_path):
    search, row = fixture_pose(tmp_path, chains=("A", "B"))
    report = measure_pose(tmp_path, search, row)
    assert len(report["bodies"]) == 2
    assert report["unplaced_bodies"] == []
    for i, body in enumerate(report["bodies"], 1):
        assert body["matched_heavy_atoms"] == 5
        assert body["rms_error_A"] < 0.00001 and body["max_error_A"] < 0.00001
        rotation = np.array(body["rotation"])
        assert np.linalg.det(rotation) == pytest.approx(1)
        reconstructed = np.asarray(XYZ) @ rotation.T + body["translation_A"]
        expected = [[-y + 3 * i, x, z] for x, y, z in XYZ]
        np.testing.assert_allclose(reconstructed, expected, atol=0.00001)


@pytest.mark.parametrize("case", ["different-remark", "bent", "reflected", "missing", "labels", "degenerate", "overlap"])
def test_wrong_rigid_motion_or_atom_ownership_is_refused(tmp_path, case):
    search, row = fixture_pose(tmp_path, shift=1 if case == "different-remark" else 0, curved=case == "bent")
    if case == "overlap":
        search["bodies"].append({**search["bodies"][0], "id": "body_002"})
        row["poses"].append({**row["poses"][0], "ensemble": "body_002"})
    if case in {"reflected", "missing", "labels", "degenerate"}:
        xyz = [(-y + 3, x, -z if case == "reflected" else z) for x, y, z in XYZ]
        if case == "degenerate":
            original = [(j, 0, 0) for j in range(5)]
            source = write_model(tmp_path / "body_001.pdb", coordinate_rows(xyz=original))
            search["bodies"][0]["model"] = _reference(source, tmp_path)
            xyz = [(3, j, 0) for j in range(5)]
        if case == "missing":
            xyz.pop()
        placed = write_model(tmp_path / "placed.pdb", coordinate_rows("Z" if case == "labels" else "A", xyz=xyz))
        row["model"] = _reference(placed, tmp_path)
    with pytest.raises(ValueError):
        measure_pose(tmp_path, search, row)


@pytest.mark.parametrize("both", [False, True])
def test_library_order_and_the_partner_in_the_written_image(tmp_path, both):
    search, row = fixture_pose(tmp_path, chains=("A", "B"), both=both)
    search["parts_source"] = {
        "selected": [{"id": "library_007", "axis": "Q", "chain_ids": {"Q": "A"}},
                     {"id": "library_003", "axis": "T", "chain_ids": {"T": "B"}}],
        "strand_crossings": [{"strand": "Q", "after": 1,
                              "donor": ["library_007", "A", 1, "O3'"],
                              "acceptor": ["library_003", "B", 2, "P"]}],
    }
    report = measure_pose(tmp_path, search, row)
    assert report["unplaced_bodies"] == ([] if both else ["body_002"])
    first = report["bodies"][0]
    assert first["library_body"] == "library_007" and first["axis"] == "Q"
    edge, = report["strand_crossings"]
    assert edge["donor"]["xyz_A"] == pytest.approx([4, .6, .5])
    assert edge["acceptor"]["body"] == "body_002"
    if both:
        assert edge["acceptor"]["xyz_A"] == pytest.approx([7, .6, .5])
        assert edge["as_written_distance_A"] == pytest.approx(3.0)
        search["parts_source"]["strand_crossings"][0]["acceptor"][2] = 77
        with pytest.raises(ValueError, match="endpoint"):
            measure_pose(tmp_path, search, row)
    else:
        assert edge["acceptor"]["xyz_A"] is None and edge["as_written_distance_A"] is None


def test_multibody_native_chain_rename_keeps_source_crossings(tmp_path):
    from nasolve.pre_mr_pose import _pose_report

    search, row = fixture_pose(tmp_path, chains=("A", "A"))
    search["parts_source"] = {
        "selected": [{"id": "part1", "axis": "Q", "chain_ids": {"Q": "A"}},
                     {"id": "part2", "axis": "Q", "chain_ids": {"Q": "A"}}],
        "strand_crossings": [{"strand": "Q", "after": 1,
                              "donor": ["part1", "A", 1, "O3'"], "acceptor": ["part2", "A", 2, "P"]}],
    }
    path = tmp_path / "placed.pdb"
    renamed = [line[:21] + "C" + line[22:] if line.startswith("ATOM") and int(line[22:26]) == 2 else line
               for line in path.read_text().splitlines()]
    path.write_text("\n".join(renamed) + "\n")
    row["model"] = _reference(path, tmp_path)
    original = path.read_bytes()
    row["poses"].reverse()
    report = measure_pose(tmp_path, search, row)
    assert [(b["id"], b["written_chain_ids"]) for b in report["bodies"]] == [
        ("body_002", {"A": "C"}), ("body_001", {"A": "A"})]
    assert all(b["matched_heavy_atoms"] == 5 and b["max_error_A"] < 1e-6 for b in report["bodies"])
    edge, = report["strand_crossings"]
    assert edge["donor"]["chain"] == edge["acceptor"]["chain"] == "A"
    assert edge["donor"]["xyz_A"] == pytest.approx([4, .6, .5])
    assert edge["acceptor"]["xyz_A"] == pytest.approx([7, .6, .5])
    assert edge["as_written_distance_A"] == pytest.approx(3.0)
    assert path.read_bytes() == original
    pose = _pose_report(tmp_path, dict(search, schema="nasolve.pre-mr-search/1", target={}, work_mtz={},
                                      observations={}),
                        {"status": "PLACEMENTS_RECORDED", "schema": "nasolve.pre-mr-placements/2",
                         "phenix_version": "unit-test", "phaser_version": "2.9.0"},
                        1, dict(row, map={}, tfz=8.3, llg=97., score_kind="TFZ-equivalent"), {}, {})
    assert pose["schema"] == "nasolve.pre-mr-pose/4" and pose["bodies"] == report["bodies"]


@pytest.mark.parametrize("case", ["ambiguous", "split", "extra", "wrong-residue", "wrong-element", "wrong-pose", "deformed"])
def test_native_chain_rename_still_needs_unique_inventories_and_native_transforms(tmp_path, case):
    search, row = fixture_pose(tmp_path, chains=("A", "B"))
    path = tmp_path / "placed.pdb"
    block = [line for line in path.read_text().splitlines() if line.startswith("ATOM")]
    first, second = block[:5], [line[:21] + "C" + line[22:] for line in block[5:]]
    if case == "ambiguous":
        source = write_model(tmp_path / "body_002.pdb", coordinate_rows("B"))
        search["bodies"][1]["model"] = _reference(source, tmp_path)
        second = coordinate_rows("C", xyz=[(-y + 6, x, z) for x, y, z in XYZ]).splitlines()
    elif case == "split":
        second[0] = second[0][:21] + "D" + second[0][22:]
    elif case == "extra":
        second.append(second[0][:21] + "D" + second[0][22:])
    elif case == "wrong-residue":
        second[0] = second[0][:17] + " DG" + second[0][20:]
    elif case == "wrong-element":
        second[0] = second[0][:76] + " N"
    elif case == "wrong-pose":
        row["poses"][1]["fractional_translation"][0] += .1
    elif case == "deformed":
        second[0] = second[0][:30] + f"{6.1:8.3f}" + second[0][38:]
    write_model(path, "\n".join(first + second) + "\n")
    row["model"] = _reference(path, tmp_path)
    with pytest.raises(ValueError):
        measure_pose(tmp_path, search, row)



def test_public_pose_follows_the_requested_rank_and_packet_after_moving(tmp_path, monkeypatch):
    original = tmp_path / "inputs"
    original.mkdir()
    target = original / "seq.txt"
    target.write_text("A = A\n")
    reference = write_model(original / "source.pdb", coordinate_rows())
    packet = tmp_path / "packet"
    assert main(["premr", "prepare", "--model", str(reference), "--target-sequences", str(target),
                 "--work-mtz", str(work_mtz(original / "work.mtz")), "--out", str(packet)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "rigid")
    assert main(["premr", "run", str(packet)]) == 0
    result = packet / "searches/run_001/result.json"
    original_result = file_sha256(result)
    original.rename(tmp_path / "moved-inputs")
    moved = packet.rename(tmp_path / "moved-packet")
    output = tmp_path / "pose.json"
    command = ["premr", "pose", str(moved), "--run", "1"]
    assert main([*command, "--rank", "2", "--out", str(output)]) == 0
    pose = json.loads(output.read_bytes())
    assert pose["rank"] == 2 and pose["result"]["sha256"] == original_result
    assert pose["model"]["relative_path"] == "searches/run_001/PHASER.2.pdb"
    assert pose["map"]["relative_path"] == "searches/run_001/PHASER.2.mtz"
    assert math.isclose(pose["bodies"][0]["translation_A"][0], 19.98, abs_tol=.002)
    assert str(tmp_path) not in output.read_text()
    assert file_sha256(moved / "searches/run_001/result.json") == original_result
    assert main([*command, "--rank", "1", "--out", str(output)]) == 2
    assert json.loads(output.read_bytes()) == pose
    for path in [moved / "searches/run_001/PHASER.77.pdb", moved / "inputs/summary.json"]:
        assert main([*command, "--rank", "2", "--out", str(path)]) == 2
        assert not path.exists()
    assert main(["premr", "verify", str(moved), "--run", "1"]) == 0


def test_wrapped_multibody_history_and_immutable_earlier_readback(tmp_path, monkeypatch):
    from nasolve.pre_mr_placements import read_result
    from nasolve.pre_mr_pose import read_pose

    target = tmp_path / "seq.txt"
    target.write_text("A = A\n")
    source = write_model(tmp_path / "source.pdb", coordinate_rows())
    packet = tmp_path / "packet"
    assert main(["premr", "prepare", "--model", str(source), "--target-sequences", str(target),
                 "--work-mtz", str(work_mtz(tmp_path / "work.mtz")), "--out", str(packet)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "wrapped")
    assert main(["premr", "run", str(packet)]) == 0
    result = packet / "searches/run_001/result.json"
    saved = json.loads(result.read_bytes())
    assert saved["schema"] == "nasolve.pre-mr-placements/2"
    assert [(r["tfz"], r["llg"]) for r in saved["placements"]] == [(6.4, 39.0), (5.4, 38.0)]
    assert read_result(packet, 1) == saved

    # Recreate the exact historical v1 verdict using independently known first-line scores.
    saved.update(schema="nasolve.pre-mr-placements/1", status="OUTPUT_REVIEW")
    for row in saved["placements"]:
        row.update(tfz=4.1, llg=12.0, problems=["The model's final score does not match its rank in the native log."])
    result.write_text(json.dumps(saved))
    before = file_sha256(result)
    reopened = read_result(packet, 1)
    assert reopened["status"] == "PLACEMENTS_RECORDED" and reopened["recorded_status"] == "OUTPUT_REVIEW"
    pose = read_pose(packet, 1, 1)
    assert pose["tfz"] == 6.4 and pose["llg"] == 39.0 and pose["result"]["sha256"] == before
    assert pose["recorded_status"] == "OUTPUT_REVIEW" and file_sha256(result) == before

    saved["placements"][0]["tfz"] = 99.0
    result.write_text(json.dumps(saved))
    with pytest.raises(ValueError, match="changed"):
        read_pose(packet, 1, 1)
