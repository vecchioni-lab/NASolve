"""Whole design-only bodies must preserve real ends and survive a written clash audit."""
import json

import pytest

pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")
pytest.importorskip("scipy")

from .test_drawn_register_constructor import inputs


def test_distinct_oxygen_overlap_survives_covalent_exclusions():
    from nasolve.pre_mr_whole_geometry import close_contacts

    keys = [("A", 1, "O3'"), ("A", 2, "P"), ("B", 1, "O3'"), ("A", 1, "C3'")]
    coords = np.array([[0., 0., 0.], [1.60, 0., 0.], [.01, 0., 0.], [-1.40, 0., 0.]])
    rows = close_contacts(keys, coords, {("A", 1): "X", ("A", 2): "Y", ("B", 1): "Z"})
    assert min(r["distance_A"] for r in rows) == pytest.approx(.01)
    assert not any(set(map(tuple, r["atoms"])) == {keys[0], keys[1]} for r in rows)
    assert all(r["interarm"] for r in rows)
    assert any(set(map(tuple, r["atoms"])) == {keys[0], keys[2]} for r in rows)


def test_ambiguous_material_is_held_before_coot(tmp_path, monkeypatch):
    from nasolve.pre_mr_whole import build_whole
    from nasolve import pre_mr_parts

    _, drawing, order, _, _ = inputs(tmp_path, source=1, target=1, symmetric=True)
    monkeypatch.setattr(pre_mr_parts, "build_parts", lambda *a, **kw: pytest.fail("Coot called"))
    out = tmp_path / "whole"
    report = build_whole(out, design=drawing, target=order, axes=list("BDF"), five_prime="hydroxyl")
    assert report["status"] == "HELD_REGISTER"
    assert len(report["compatible_centre_starts"]) == 3
    assert report["search_model"] is None
    assert json.loads((out/"whole.json").read_text()) == report



def test_physical_drawing_recompiles_the_exact_strand_cut_and_paired_sites(tmp_path):
    from nasolve.pre_mr_parts import _layout
    from nasolve.pre_mr_whole_input import physical_design

    _, drawing, order, _, _ = inputs(tmp_path, source=1, target=3)
    stage = tmp_path / "paper"
    stage.mkdir()
    register = physical_design(stage, drawing, order, list("BDF"), "G", {}, None, [], "hydroxyl")
    assert register["centre_start"] == 3 and register["compatible_centre_starts"] == [3]
    assert len(register["sites"]) == 24 and len(register["paired_sites"]) == 12
    letters = register["ordered_sequences"]
    assert sum(len(seq)-1 for seq in letters.values()) == 17
    assert all(row["base"] == letters[c][i-1] for row in register["sites"] for c,i in [row["physical"]])
    assert all(not end["five_prime_unpaired"] and not end["three_prime_unpaired"]
               for end in register["terminal_overhangs"].values())
    source = json.loads((stage/"physical/layout.json").read_bytes())
    assert source["drawing"]["starts"] == {"G": 3}
    assert (stage/"physical/drawing.json").read_bytes() == drawing.read_bytes()
    assert _layout(stage/"physical/target.txt", stage/"physical/layout.json")[0] == letters


def test_ambiguous_packet_replay_requires_authentic_source_and_survives_a_move(tmp_path):
    from nasolve.pre_mr_whole import build_whole, verify_whole

    _, drawing, order, _, _ = inputs(tmp_path, source=1, target=1, symmetric=True)
    packet = tmp_path/"old"
    build_whole(packet, design=drawing, target=order, axes=list("BDF"), five_prime="hydroxyl")
    assert not (packet/"search-model.pdb").exists()
    moved = tmp_path/"relocated"
    packet.rename(moved)
    drawing.unlink()
    order.unlink()
    assert verify_whole(moved)["compatible_centre_starts"] == [1, 3, 5]
    report = json.loads((moved/"whole.json").read_bytes())
    report["compatible_centre_starts"] = [1, 3]
    (moved/"whole.json").write_text(json.dumps(report))
    with pytest.raises(ValueError, match="ambiguous centre"):
        verify_whole(moved)


def test_native_projection_keeps_bare_ter_but_drops_pair_links_and_box(tmp_path):
    from nasolve.pre_mr_whole_regularize import unplaced_projection

    writer = tmp_path/"native.pdb"
    writer.write_bytes(b"LINK  custom base-pair bond\nCRYST1  fixture\n"
                       b"ATOM  strand A\nTER\nATOM  strand B\nTER   \nEND\n")
    assert unplaced_projection(writer) == b"ATOM  strand A\nTER\nATOM  strand B\nTER   \nEND\n"


def test_proper_canonical_duplex_transform_cannot_mirror_one_strand():
    from nasolve.pre_mr_whole_verify import checked_placements

    xyz = np.array([[0.,0.,0.], [2.,0.,0.], [0.,3.,0.], [0.,0.,4.]])
    keys = [("A",1,name) for name in ("P","OP1","OP2","O5'")]
    sites = lambda points: {("A",1):{k[2]:p for k,p in zip(keys, points, strict=True)}}
    given = checked_placements(keys, xyz, {("A",1):"A"}, sites(xyz+[2,4,7]))
    assert given["A"]["translation_A"] == pytest.approx([2,4,7])
    with pytest.raises(ValueError, match="rigid copy"):
        checked_placements(keys, xyz, {("A",1):"A"}, sites(xyz*[-1,1,1]))


def test_centre_nick_at_a_crossover_holds_without_inventing_the_sixth_join(tmp_path, monkeypatch):
    from nasolve import pre_mr_parts
    from nasolve.pre_mr_whole import build_whole, verify_whole

    _, drawing, order, _, _ = inputs(tmp_path, source=1, target=3)
    monkeypatch.setattr(pre_mr_parts, "build_parts", lambda *a, **kw: pytest.fail("Coot called"))
    out = tmp_path/"uncrossed"
    result = build_whole(out, design=drawing, target=order, axes=list("BDF"), five_prime="hydroxyl")
    assert result["status"] == "HELD_GEOMETRY" and result["geometry_stage"] == "topology"
    assert result["search_model"] is None and not (out/"rigid.pdb").exists()
    ports = result["topology"]
    assert ports["physical_joins"] == 17 and len(ports["crossovers"]) == 5
    assert sorted(p["crossovers"] for p in ports["rod_pairs"]) == [1, 2, 2]
    assert verify_whole(out) == result


def test_written_chemistry_rejects_a_missing_terminator_and_measures_local_hands(tmp_path):
    import gemmi
    from nasolve.fixed_track_seed import _bridge_geometry
    from nasolve.pre_mr_whole_geometry import audit_model, read_written, write_unplaced
    from .test_fixed_track_seed import complete_triangle

    model, _, _ = complete_triangle(tmp_path)
    chains = gemmi.read_structure(str(model))[0]
    sequences = {chain.name: "".join(r.name[1] for r in chain) for chain in chains}
    atoms = {(c.name,i,atom.name):atom.pos.tolist() for c in chains for i,r in enumerate(c,1)
             for atom in r if atom.element.name not in ("H", "D")}
    raw = tmp_path/"paper-body.pdb"
    write_unplaced(raw, list(atoms), list(atoms.values()), sequences)
    sites = read_written(raw, sequences)
    chain = chains[0].name
    expected_hand = _bridge_geometry(sites[chain,1], sites[chain,2])["named_order"]
    report = audit_model(raw, sequences, {site:chain for site in sites}, expected_hand)
    assert report["sites"] == 24 and len(report["links"]) == 17
    assert len(report["five_prime_OH"]) == 7 and not report["sugar_issues"]
    assert report["phosphate_issues"] == 0
    text = raw.read_text()
    raw.write_text("\n".join(row for row in text.splitlines() if not row.startswith("TER")) + "\n")
    with pytest.raises(ValueError, match="TER"):
        read_written(raw, sequences)
