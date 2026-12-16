"""A physically complete, already bonded parent can place a tail on the wrong strand."""
import json
from hashlib import sha256

import pytest

gemmi = pytest.importorskip("gemmi")
pytest.importorskip("numpy")

from .test_drawn_register_constructor import inputs
from nasolve.register_doctor import assess
from nasolve.topostitch_images import closest_atom_images


def misplaced_tail(root):
    model, drawing, order, ledger, assignments = inputs(root, source=1, target=1)
    st = gemmi.read_structure(str(model))
    data = json.loads(ledger.read_bytes())
    mapping = {site["drawing"][0]: site["model"][0] for site in data["sites"]}
    rods = data["rods"]
    for site in data["sites"]:
        strand, number, insertion = site["model"]
        residue = st[0][strand][f"{number}{insertion}"][0]
        rod, side, slot = site["track"]
        residue.find_atom("C1'", "*").pos = gemmi.Position(35 * rods.index(rod), 7 * slot,
                                                          10.5 if side == "B" else 0.0)
    donor, recipient = st[0][mapping["A"]], st[0][mapping["B"]]
    moved = recipient[-1].clone()
    del recipient[-1]
    moved.seqid = gemmi.SeqId(321, "C")
    moved.subchain = donor[-1].subchain
    donor.add_residue(moved)
    donor[-1].find_atom("P", "*").pos = donor[-2].find_atom("O3'", "*").pos + gemmi.Position(1.6, 0, 0)
    st.make_mmcif_document().write_file(str(model))
    return model, drawing, order, mapping


def test_already_joined_model_proposes_transferring_the_misplaced_tail(tmp_path):
    model, drawing, order, mapping = misplaced_tail(tmp_path)
    parent = sha256(model.read_bytes()).hexdigest()
    out = tmp_path / "packet"
    result = assess(model, drawing, order, axes=["B", "D", "F"], chain_map=mapping, out=out)
    assert result["model"]["joined_steps"] == 17
    assert result["action"] == "REVIEW_TERMINAL_TRANSFERS"
    path_report = json.loads((out / result["path_review"]["path"]).read_text())
    assert path_report["schema"] == "nasolve.terminal-paths/1"
    assert path_report["parent_sha256"] == parent
    best = path_report["leading_route"]
    assert best["transfer"]["from"] == ["A", "3prime"]
    assert best["transfer"]["to"] == ["B", "3prime"]
    assert best["companion"] is None
    assert best["metrics"]["mean_pair_error_A"] == pytest.approx(0.0, abs=1e-6)
    assert best["metrics"]["base_substitutions"] == 0
    assert len(best["assignment"]) == 24
    assert len({tuple(x["author"]) for x in best["assignment"]}) == 24
    assert len(best["new_joins"]) == 1
    assert path_report["adopted"] is False
    assert len(path_report["candidates"]) == 4 * (1 + sum(n-1 for n in [2, 4, 2, 4, 6]))
    assert sha256(model.read_bytes()).hexdigest() == parent


def test_unbound_author_ids_hold_the_transfer(tmp_path):
    model, drawing, order, _ = misplaced_tail(tmp_path)
    out = tmp_path / "packet"
    result = assess(model, drawing, order, axes=["B", "D", "F"], out=out)
    assert result["action"] == "REVIEW_BACKBONE_PATHS"
    assert result["path_review"]["status"] == "NEED_CHAIN_ASSIGNMENTS"
    assert not (out / "terminal-paths.json").exists()


def test_ideal_chord_may_require_the_second_closest_copy():
    cell = gemmi.UnitCell(3, 31, 37, 85, 94, 77)
    group = gemmi.find_spacegroup_by_name("P 1")
    arguments = ([0, 0, 0], [.15, 0, 0], cell, group, gemmi)
    assert closest_atom_images(*arguments)[0]["distance_A"] == pytest.approx(.15)
    best, alternative = closest_atom_images(*arguments, target_distance_A=2.60)
    assert best["image"]["operator_xyz"] == "x-1,y,z"
    assert best["distance_A"] == pytest.approx(2.85)
    assert alternative["distance_A"] == pytest.approx(3.15)


def test_source_binding_and_budget_report(tmp_path):
    model, drawing, order, mapping = misplaced_tail(tmp_path)
    result = assess(model, drawing, order, axes=["B","D","F"], chain_map=mapping, out=tmp_path/"packet",
                    max_path_comparisons=2)
    assert result["action"] == "REVIEW_BACKBONE_PATHS"
    assert result["path_review"]["status"] == "PATH_COMPARISON_BUDGET"
    assert result["path_review"]["required_comparisons"] > 2


def test_literal_pair_order_conflict_is_visible_in_coordinate_only_search(tmp_path):
    from nasolve.register_paths import physical_pairs

    card = {"schema": "nasolve.duplex-layout/1", "target_sha256": "test-identity",
            "physical_five_prime": "hydroxyl", "axes": ["B", "D", "F"],
            "pair_runs": [[["B", 1, 2], ["A", 2, 1]]]}
    seq = {c: "AA" for c in "ABCDEFG"}
    assert physical_pairs(card, seq, "test-identity") == [(("B",1),("A",2)), (("B",2),("A",1))]
    with pytest.raises(ValueError, match="exact linear order"):
        physical_pairs(card, seq, "other")
    card["pair_runs"] *= 2
    with pytest.raises(ValueError, match="two unique"):
        physical_pairs(card, seq, "test-identity")


def test_named_alternative_rethreads_a_relocated_physical_parent(tmp_path):
    from nasolve.register_doctor import main

    root = tmp_path / "original"
    root.mkdir()
    model, drawing, order, ledger, _ = inputs(root, source=1, target=1)
    st = gemmi.read_structure(str(model))
    old_ids = {r["drawing"][0]: r["model"][0] for r in json.loads(ledger.read_text())["sites"]}
    a, b = st[0][old_ids["A"]], st[0][old_ids["B"]]
    moved = b[-1].clone()
    shift = a[-1].find_atom("O3'", "*").pos - b[-2].find_atom("O3'", "*").pos
    for atom in moved:
        atom.pos += shift
    del b[-1]
    moved.seqid, moved.subchain = gemmi.SeqId(321, "C"), a[-1].subchain
    a.add_residue(moved)
    st.make_mmcif_document().write_file(str(model))
    packet = tmp_path / "packet"
    result = assess(model, drawing, order, axes=["B","D","F"], chain_map=old_ids, out=packet)
    paths = json.loads((packet / result["path_review"]["path"]).read_text())
    candidate, = [c for c in paths["candidates"] if c["transfer"]["from"] == ["A","3prime"] and
                  c["transfer"]["to"] == ["B","3prime"] and c["companion"] is None]
    root.rename(tmp_path / "sources-moved")
    reviewing = tmp_path / "moved-assessment"
    packet.rename(reviewing)
    out = tmp_path / "trial"
    command = ["path-seed", str(reviewing / "doctor.json")]
    assert main(command + ["--candidate", str(candidate["id"]), "--out", str(out)]) == 0
    report = json.loads((out / "path-seed.json").read_text())
    assert report["status"] == "COORDINATE_SEED_FOR_LOCAL_REBUILD"
    assert len(report["sites"]) == 24 and len(report["written_joins"]) == 17
    assert sum(not j["conserved"] for j in report["written_joins"]) == 1
    assert len(report["restored_bridges"]) == 1
    assert report["fixed_C1_count"] == 24
    assert set(report["parent_attachment_ranges_A"]) == {"C3_O3_A", "C5_O5_A"}
    assert "outside_parent_range" in report["new_junction_attachments"][0]
    assert report["parent_sha256"] == result["parent"]["sha256"] and not report["adopted"]
    assert (out / report["written_model"]["path"]).is_file()
    # The new receiver replays this same moved packet before looking for Phenix.
    recover = ["path-recover", str(out), "--phenix-python", str(tmp_path / "missing-phenix")]
    diagnostic = tmp_path / "diagnostic"
    assert main(recover + ["--out", str(diagnostic)]) == 2
    assert "executable is unavailable" in json.loads((diagnostic / "recovery.json").read_bytes())["reason"]
    assert (diagnostic / "source/rethreaded.cif").read_bytes() == (out / "rethreaded.cif").read_bytes()
    report["written_joins"][0]["named_order"] *= -1
    (out / "path-seed.json").write_text(json.dumps(report))
    changed = tmp_path / "changed"
    assert main(recover + ["--out", str(changed)]) == 2
    rejection = json.loads((changed / "recovery.json").read_bytes())
    assert "differs on replay" in rejection["reason"] and not rejection["written_model"]
    assert not (changed / "process.json").exists()
    assert main(command + ["--candidate", "999999", "--out", str(tmp_path / "bad")]) == 2
    assert not (tmp_path / "bad").exists()
    (reviewing / result["path_review"]["path"]).write_text("{}")
    assert main(command + ["--out", str(tmp_path / "tampered")]) == 2
    assert not (tmp_path / "tampered").exists()
