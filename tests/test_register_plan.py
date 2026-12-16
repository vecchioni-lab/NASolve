import json
from hashlib import sha256

import pytest

gemmi = pytest.importorskip("gemmi")

from .test_drawn_register_constructor import inputs


def test_plan_recovers_independent_fixed_site_previews_and_keeps_backtrack(tmp_path):
    from nasolve.fixed_track_register import preview_register
    from nasolve.register_plan import plan_registers

    model, design, reference, ledger, _ = inputs(tmp_path, source=1, target=1)
    observed = json.loads(ledger.read_bytes())["drawing_sequences"]
    ordered = tmp_path / "new-order.fa"
    observed["G"] = observed["G"][2:] + observed["G"][:2]
    ordered.write_text("".join(f">{c}\n{s}\n" for c, s in sorted(observed.items())))
    plan = plan_registers(design, reference, axes=list("BDF"), orders=[ordered], five_prime={"all": "OH"})
    assert plan["schema"] == "nasolve.drawn-register-plan/1"
    assert len(plan["candidates"]) == 12
    assert len({c["id"] for c in plan["candidates"]}) == 12
    assert plan["parent_id"] == "order-0.shift-0.start-1"
    assert plan["parent_available_for_backtrack"] is True
    assert plan["whole_body"]["opposite_face"]["requires_pose_evaluation"] is True
    for candidate in plan["candidates"]:
        preview = preview_register(model, ledger, [reference, ordered][candidate["order_index"]],
                                   centre_start=candidate["centre_start"], rod_order=candidate["rod_order"])
        assert len(candidate["changed_bases"]) == preview["changed_bases"]
        for key in ("added_joins", "removed_joins"):
            source = "new_edges" if key == "added_joins" else "removed_edges"
            assert sorted(candidate[key]) == sorted(r["source_drawing"] for r in preview[source])
        assert candidate["centre_cut"] == preview["centre_cut"]["source_drawing"]
        assert (candidate["relationship"] == "unchanged_fixed_track_material") == preview["same_material_on_fixed_sites"]
        assert {r["strand"]: r["five_prime"]["reference_site"] for r in candidate["ends"]} == {
            c: r["source_drawing"] for c, r in preview["five_prime_sites"].items()}

    damaged = tmp_path / "other-order.fa"
    observed["A"] = "A" * (len(observed["A"]) + 1)
    damaged.write_text("".join(f">{c}\n{s}\n" for c, s in sorted(observed.items())))
    held = plan_registers(design, reference, axes=list("BDF"), orders=[damaged], five_prime={"all": "OH"})
    assert held["orders"][1]["status"] == "unmatched_physical_order"
    assert not held["orders"][1]["compatible_starts"]
    assert held["parent_id"] == plan["parent_id"] and len(held["candidates"]) == 6


def test_repeated_sequences_collapse_only_identical_chemistry(tmp_path):
    from nasolve.register_plan import plan_registers

    _, drawing, order, _, _ = inputs(tmp_path, source=1, target=1, symmetric=True)
    plan = plan_registers(drawing, order, axes=list("BDF"), reference_starts={"G": 1}, five_prime={"all": "OH"})
    cyclic = [c for c in plan["candidates"] if c["assignment"] == "cyclic"]
    assert len(cyclic) == 9 and len({c["material_sha256"] for c in cyclic}) == 3
    assert len({c["centre_closed_sha256"] for c in cyclic}) == 1
    assert sum(c["relationship"] == "unchanged_fixed_track_material" for c in cyclic) == 3
    assert sum(c["relationship"] == "different_centre_cut" for c in cyclic) == 6
    for c in plan["candidates"]:
        if c["assignment"] == "reversed_fixed_tracks":
            assert c["relationship"] == "different_fixed_track_material"
            assert c["added_crossover_joins"]
            assert c["requires_coordinate_preview"]
    with pytest.raises(ValueError, match="start"):
        plan_registers(drawing, order, axes=list("BDF"), five_prime={"all": "OH"})

    # One purchased phosphorylated copy among three otherwise identical open strands changes the orbit.
    mixed = plan_registers(drawing, order, axes=list("BDF"), reference_starts={"G": 1},
                           five_prime={"all": "OH", "A": "P"})
    cyclic_mixed = [r for r in mixed["candidates"] if r["assignment"] == "cyclic"]
    assert len({r["material_sha256"] for r in cyclic_mixed}) == 9
    assert len({r["centre_closed_sha256"] for r in cyclic_mixed}) == 3
    assert not mixed["chemistry"]["all_hydroxyl_seed_policy_compatible"]
    with pytest.raises(ValueError, match="every strand"):
        plan_registers(drawing, order, axes=list("BDF"), reference_starts={"G": 1}, five_prime={"A": "P"})


def test_missing_slots_hold_only_the_affected_alternatives(tmp_path):
    from nasolve.automr_input import read_sequence_file
    from nasolve.register_plan import plan_registers

    _, drawing, _, _, _ = inputs(tmp_path)
    layout, reference = drawing.with_name("layout.json"), drawing.with_name("target.txt")
    sequences = read_sequence_file(reference)
    sequences["B"] += "A"  # one real, unpaired, extra 3′ nucleotide on only one complete rail
    reference.write_text("".join(f">{c}\n{s}\n" for c, s in sorted(sequences.items())))
    card = json.loads(layout.read_bytes())
    card.pop("drawing")
    card.update(schema="nasolve.duplex-layout/1", target_sha256=sha256(reference.read_bytes()).hexdigest())
    layout.write_text(json.dumps(card))
    result = plan_registers(layout, reference, centre="G")
    assert result["cyclic_registers"]["on_existing_slots"] == 1
    assert sum(r["relationship"] == "unavailable_fixed_slots" for r in result["candidates"]) == 4
    parent = next(r for r in result["candidates"] if r["id"] == result["parent_id"])
    b, = (e for e in parent["ends"] if e["strand"] == "B")
    assert b["three_prime"]["unpaired_sequence_5to3"] == "A"
    assert parent["relationship"] == "unchanged_fixed_track_material"
    for r in result["candidates"]:
        if r["relationship"] == "unavailable_fixed_slots":
            assert r["missing_slots"] and "material_sha256" not in r
    with pytest.raises(ValueError, match="disagree"):
        plan_registers(layout, reference, centre="G", five_prime={"B": "P"})


@pytest.mark.parametrize("symbol,cell,normal,expected_c3,centred_c3,reverse", [
    ("R 3:H", (55, 55, 80, 90, 90, 120), (0, 0, 1), 6, 2, 0),
    ("P 63", (55, 55, 80, 90, 90, 120), (0, 0, 1), 2, 2, 0),
    ("P 65", (55, 55, 80, 90, 90, 120), (0, 0, 1), 2, 0, 0),
    ("P 2", (55, 60, 80, 90, 100, 90), (1, 0, 0), 0, 0, 1),
    ("P -1", (55, 60, 80, 90, 100, 90), (1, 0, 0), 0, 0, 0),
])
def test_header_separates_true_c3_screw_and_face_reversal(tmp_path, symbol, cell, normal,
                                                          expected_c3, centred_c3, reverse):
    import numpy as np
    from nasolve.register_symmetry import whole_body_decisions

    mtz = gemmi.Mtz(with_base=True)
    mtz.spacegroup = gemmi.SpaceGroup(symbol)
    mtz.set_cell_for_all(gemmi.UnitCell(*cell))
    mtz.add_dataset("header")
    mtz.set_data(np.asarray([[1, 0, 0]], dtype="float32"))
    path = tmp_path / "lattice.mtz"
    mtz.write_to_file(str(path))
    plan = whole_body_decisions(path, normal, (0, 0, 0))
    c3 = plan["in_plane_turn"]["operators_in_setting"]
    assert len(c3) == expected_c3
    assert sum(v["fixes_pivot_modulo_integer_cell"] for v in c3) == centred_c3
    assert len(plan["opposite_face"]["operators_in_setting"]) == reverse
    assert plan["opposite_face"]["requires_pose_evaluation"] is True
    if symbol == "P 63":
        assert not any(op["fixes_pivot_modulo_integer_cell"] for op in
                       whole_body_decisions(path, normal, (.13, .23, 0))["in_plane_turn"]["operators_in_setting"])
        assert all(op["fixes_pivot_modulo_integer_cell"] is None for op in
                   whole_body_decisions(path, normal)["in_plane_turn"]["operators_in_setting"])
        with pytest.raises(ValueError, match="nonzero"):
            whole_body_decisions(path, (0, 0, 0))
    if symbol == "P 65":
        raw = path.read_bytes()
        assert b"Z+2/3" in raw
        # Keep the recognized name and operation count; corrupt one actual screw translation.
        bad = tmp_path / "disagree.mtz"
        bad.write_bytes(raw.replace(b"Z+2/3", b"Z+1/4", 1))
        with pytest.raises(ValueError, match="SYMM"):
            whole_body_decisions(bad, normal, (0, 0, 0))
