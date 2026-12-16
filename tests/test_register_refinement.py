"""Matched diffraction handoff for the same constructed, physically ordered duplexes."""
from hashlib import sha256
import json

import pytest

pytest.importorskip("gemmi")
pytest.importorskip("numpy")

from nasolve.register_refinement_policy import relationships
from .test_register_recovery import construction


def _layout_construction(root, *, version=1, target=4, explicit=True, shift=0):
    from nasolve.drawn_register_constructor import construct_register
    from .test_drawn_register_constructor import inputs

    original = root / "original"
    original.mkdir()
    model, drawing, ordered, _, _ = inputs(original, source=2, target=target)
    # The supplied layout starts at NAPrep G3. The model starts at G2.
    design = drawing.with_name("layout.json")
    reference = drawing.with_name("target.txt")
    if version == 1:
        card = json.loads(design.read_bytes())
        card.pop("drawing")
        card["schema"] = "nasolve.duplex-layout/1"
        design.write_text(json.dumps(card))
    out = root / "constructed"
    construct_register(model, design, ordered if explicit else reference, centre="G", rod_shift=shift,
                       layout_order=reference if explicit else None, out=out)
    original.rename(root / "original-unavailable")
    return out.rename(root / "moved") / "construction.json"


@pytest.mark.parametrize("target,explicit", [(4, True), (2, True), (3, False)])
def test_physical_layout_keeps_original_pairs_and_source_stacks_after_move(tmp_path, target, explicit):
    from nasolve.register_recovery import prepare

    path = _layout_construction(tmp_path, target=target, explicit=explicit)
    record = json.loads(path.read_bytes())
    assert "ordered-layout/layout.json" not in record["files"]
    assert record["source_centre_start"] == 6
    assert record["target_centre_start"] == {4: 2, 2: 6, 3: 1}[target]
    prepare(path, unchanged_rank=target == 2)
    pairs, stacks = relationships(path, record)
    assert len(pairs) == 12
    assert {edge for edge in pairs if edge[1][0] == "G"} == {
        ((rod, slot), ("G", i))
        for i, (rod, slot) in enumerate(zip("DDFFBB", (3, 2) * 3), 1)}
    # Keep the parent nick before G6, including when the new nick cuts G1→G2.
    assert {a for a, b in stacks if a[0] == "G"} == {("G", 1), ("G", 3)}


def test_reviewed_layout_still_uses_naprep_drawing_numbering(tmp_path):
    path = _layout_construction(tmp_path, version=2)
    pairs, stacks = relationships(path, json.loads(path.read_bytes()))
    assert (("B", 3), ("G", 1)) in pairs
    assert {a for a, b in stacks if a[0] == "G"} == {("G", 3), ("G", 5)}


def test_physical_layout_repeats_need_the_explicit_cut_even_when_the_sequences_match(tmp_path):
    from nasolve.drawn_register_constructor import construct_register
    from nasolve.pre_mr_drawing import write_layout
    from .test_drawn_register_constructor import inputs

    model, drawing, order, _, assignments = inputs(tmp_path, source=1, target=3, symmetric=True)
    layout = write_layout(order, drawing, tmp_path / "reviewed", list("BDF"), "hydroxyl", {"G": 3}, [])
    layout.pop("drawing")
    layout["schema"] = "nasolve.duplex-layout/1"
    design = tmp_path / "physical.json"
    design.write_text(json.dumps(layout))
    out = tmp_path / "constructed"
    record = construct_register(model, design, order, centre="G", rod_shift=0, out=out, chain_map=assignments,
                                source_starts={"G": 5}, target_starts={"G": 1})
    path = out / "construction.json"
    assert len(relationships(path, record)[0]) == 12
    record["declared_target_starts"] = {}
    with pytest.raises(ValueError, match="strand-start"):
        relationships(path, record)


@pytest.mark.parametrize("change,reason", [
    ("missing-order", "exact target sequence file"), ("wrong-order", "exact target sequence file"),
    ("changed-design", "member changed"), ("escaped-path", "uncontained"),
    ("wrong-track", "sugar tracks"), ("wrong-start", "centre starts"), ("wrong-base", "physical site"),
    ("source-order", "source order"), ("omitted-stack", "Source stacks"), ("missing-digest", "artifact"),
])
def test_physical_layout_rejects_inconsistent_construction(tmp_path, change, reason):
    path = _layout_construction(tmp_path)
    record = json.loads(path.read_bytes())
    refs = record["artifacts"]

    def revise(role, data):
        ref = refs[role]
        (path.parent / ref["path"]).write_bytes(data)
        ref["sha256"] = record["files"][ref["path"]] = sha256(data).hexdigest()
        if "bytes" in ref:
            ref["bytes"] = len(data)

    if change == "missing-order":
        refs.pop("layout_order")
    elif change == "wrong-order":
        # A valid new digest in the file table still disagrees with the layout.
        revise("layout_order", (path.parent / refs["target"]["path"]).read_bytes())
    elif change == "changed-design":
        with (path.parent / refs["design"]["path"]).open("ab") as stream:
            stream.write(b" ")
    elif change == "escaped-path":
        refs["layout_order"]["path"] = "../original-unavailable/prep/layout/target.txt"
        record["files"][refs["layout_order"]["path"]] = refs["layout_order"]["sha256"]
    elif change == "wrong-track":
        ledger = json.loads((path.parent / refs["ledger"]["path"]).read_bytes())
        # Shifting an entire duplex changes the ledger, even with identical pair identities.
        for row in ledger["sites"]:
            if row["track"][0] == "D":
                row["track"][2] += 1
        revise("ledger", json.dumps(ledger).encode())
    elif change == "wrong-start":
        record["target_centre_start"] = 1
    elif change == "source-order":
        revise("model_order", (path.parent / refs["target"]["path"]).read_bytes())
    elif change == "omitted-stack":
        origin = json.loads((path.parent / refs["identity_preview"]["path"]).read_bytes())
        edge = next(row for row in origin["directed_edges"] if not row["crossover"])
        edge["crossover"] = True
        revise("identity_preview", json.dumps(origin).encode())
    elif change == "missing-digest":
        del refs["layout_order"]["sha256"]
    else:
        seed = json.loads((path.parent / refs["seed_receipt"]["path"]).read_bytes())
        seed["sites"][0]["target_base"] = "C" if seed["sites"][0]["target_base"] != "C" else "G"
        revise("seed_receipt", json.dumps(seed).encode())
    with pytest.raises(ValueError, match=reason):
        relationships(path, record)


def test_physical_layout_rethreading_is_not_a_centre_recut(tmp_path):
    from nasolve.register_refinement_policy import build_policies

    path = _layout_construction(tmp_path, shift=1)
    out = tmp_path / "ineligible"
    with pytest.raises(ValueError, match="unchanged arm assignment and base identities"):
        build_policies(path, out=out)
    assert not out.exists()


def test_drawing_pairs_keep_physical_sites_when_centre_is_recut(tmp_path):
    path = construction(tmp_path)
    record = json.loads(path.read_text())
    pairs, stacks = relationships(path, record)
    assert len(pairs) == len({tuple(sorted(edge)) for edge in pairs}) == 12
    assert all(a[0] != b[0] for a, b in pairs)
    old = json.loads((path.parent / "identity-preview.json").read_text())
    assert {tuple(map(tuple, e["source_drawing"])) for e in old["directed_edges"] if not e["crossover"]} == set(stacks)
    assert all(a[0] == b[0] for a, b in stacks)
    stack_set = set(stacks)
    assert (("G", 1), ("G", 2)) in stack_set
    assert (("G", 6), ("G", 1)) not in stack_set


@pytest.mark.parametrize("physical_layout", [False, True])
def test_same_physical_target_names_two_different_linear_ends(tmp_path, physical_layout):
    from nasolve.register_refinement_policy import build_policies
    import shutil

    from .test_cif_explicit_na_policy import fixture
    raw = tmp_path / "dictionary-fixture"
    raw.mkdir()
    source = fixture(raw)[3]
    dictionary = tmp_path / "data/ligands"
    dictionary.mkdir(parents=True)
    for code in ("DA", "DC", "DG", "DT"):
        shutil.copyfile(source[code], dictionary / (code + ".cif"))
    path = _layout_construction(tmp_path) if physical_layout else construction(tmp_path)
    record = json.loads(path.read_text())
    pairs, stacks = relationships(path, record)
    omitted = next((a, b) for a, b in pairs if b[0] == "G")
    tokens = [[f"{c}:{n}" for c, n in omitted]]
    out = tmp_path / "forces"
    evidence = build_policies(path, out=out, data_root=dictionary.parent, omit_pairs=tokens)
    assert evidence["retained_pairs"] == len(pairs) - 1
    assert len(evidence["source_within_duplex_stacks"]) == len(stacks)
    assert evidence["verified_force_counts"]["source"] == evidence["verified_force_counts"]["recut"]
    assert evidence["omitted_pairs"][0]["removed_force_count"] in (5, 10)
    seq = json.loads((out / "parent/seed.json").read_text())
    assert not seq["new_bridges"] and not seq["changed_bases"]
    assert (out / "source.phil").read_text() != (out / "recut.phil").read_text()
    assert (out / "recut.phil").read_text() == "refinement {\n" + (out / "geometry.phil").read_text() + "}\n"
    with pytest.raises(ValueError, match="distinct declared pair"):
        build_policies(path, out=tmp_path/"bad", data_root=dictionary.parent, omit_pairs=[("G:2","G:3")])
    assert not (tmp_path / "bad").exists()


def _test_mtz(path, rows):
    import gemmi
    import numpy as np
    m = gemmi.Mtz(with_base=True)
    m.spacegroup = gemmi.SpaceGroup("P 1")
    m.set_cell_for_all(gemmi.UnitCell(50, 51, 52, 90, 90, 90))
    m.add_dataset("original")
    for label, kind in [("Iobs","J"),("SIGIobs","Q"),("original","I")]:
        m.add_column(label, kind)
    m.set_data(np.array(rows, dtype=np.float32))
    m.write_to_file(str(path))


def test_signed_intensities_and_explicit_test_value_are_preserved(tmp_path):
    from nasolve.register_diffraction_data import observations
    path = tmp_path / "named run.mtz"
    _test_mtz(path, [[1,2,-3,-4.5,.5,2],[1,-2,3,6,1,7],[-1,0,2,0,.25,4]])
    meta, measured = observations(path, ["Iobs", "SIGIobs"], "original", 7)
    assert (meta["working"], meta["test"], meta["negative_I"]) == (2,1,1)
    assert measured[1,2,-3] == (-4.5,.5,2)
    assert measured[-1,0,2] == (0.0,.25,4)
    with pytest.raises(ValueError, match="test value"):
        observations(path, ["Iobs", "SIGIobs"], "original", 0)
    with pytest.raises(ValueError, match="type J"):
        observations(path, ["SIGIobs", "Iobs"], "original", 7)


def test_duplicate_indices_and_invalid_sigmas_cannot_enter_fit(tmp_path):
    from nasolve.register_diffraction_data import observations
    for name, rows in [("repeated", [[1,2,3,1,1,1],[1,2,3,2,1,0]]),
                       ("sigma", [[1,2,3,1,0,1],[2,0,1,2,1,0]]),
                       ("flags", [[1,2,3,1,1,1.5],[2,0,1,2,1,0]])]:
        path = tmp_path / (name + ".mtz")
        _test_mtz(path, rows)
        with pytest.raises(ValueError):
            observations(path, ["Iobs","SIGIobs"], "original", 0)


def test_input_hold_cannot_start_refinement(tmp_path):
    from nasolve.register_refinement import prepare_pair
    path = construction(tmp_path)
    a = json.loads(path.read_text())
    held = tmp_path / "recovery.json"
    held.write_text(json.dumps({"schema":"nasolve.register-recovery/1", "status":"UNTESTED",
        "source_model_sha256":a["artifacts"]["model"]["sha256"],
        "seed_model_sha256":a["artifacts"]["seed_model"]["sha256"], "construction_sha256":"bad"}))
    with pytest.raises(ValueError, match="verified written"):
        prepare_pair(path, held, tmp_path/"unused.mtz", labels=["I","SIGI"], free_label="flag",
                     test_value=0, out=tmp_path/"must-not-launch")
    assert not (tmp_path/"must-not-launch").exists()


def test_same_count_wrong_directed_phosphate_graph_is_refused():
    from collections import Counter
    from nasolve.cif_phosphate_restraints import _DONOR, _PATHS, _undirected
    from nasolve.register_diffraction_geometry import _check_backbone
    a, b = ("G", 2), ("G", 3)
    native = {kind: Counter(_undirected(tuple((*a, n) if n in _DONOR else (*b, n)
                                            for n in path.split())) for path in paths)
              for kind, paths in _PATHS.items()}
    _check_backbone(native, [(a, b)])
    with pytest.raises(ValueError, match="backbone|graph"):
        _check_backbone(native, [(b, a)])


def _native_mtz(path, fields, rows):
    import gemmi
    import numpy as np
    m = gemmi.Mtz(with_base=True)
    m.spacegroup = gemmi.SpaceGroup("P 1")
    m.set_cell_for_all(gemmi.UnitCell(50, 51, 52, 90, 90, 90))
    m.add_dataset("native")
    for label, kind in fields:
        m.add_column(label, kind)
    m.set_data(np.array(rows, dtype=np.float32))
    m.write_to_file(str(path))


def test_replay_uses_native_filtered_rows_and_keeps_original_flags(tmp_path):
    from nasolve.register_diffraction_data import read_factors
    nan = float("nan")
    raw_columns = list(zip(["I-obs", "SIGI-obs", "R-free-flags", "F-obs-filtered",
                            "SIGF-obs-filtered", "F-model", "PHIF-model"], "JQIFQFP"))
    rows = [[1, 0, -1, -1, .5, 3, 5, 1, 4, -32],
            [-1, 2, 1, 2, 1, 2, 7, 2, 6, 40],
            [0, 1, -1, 3, 1, 7, 4, 1, 2, 27],
            [3, 2, 1, 4, 2, 1, nan, nan, nan, nan]]
    _native_mtz(tmp_path / "refined_001.mtz", raw_columns, rows)
    export = list(zip(["FOBS", "SIGFOBS", "R_FREE_FLAGS", "K_ANISOTROPIC", "K_ISOTROPIC", "FMODEL"],"FQIFFF"))
    _native_mtz(tmp_path / "refined_001_f_model.mtz", export,
                [r[:3] + [r[6], r[7], int(r[5] == 7), 1, 1, r[8]] for r in rows[:3]])
    (tmp_path / "refined_001.log").write_text("".join(
        f"  {i}_xyzrec: 0.2 0.4 0.03\n" for i in range(1,5)) + "Final R-work = 0.1667, R-free = 0.5000\n")
    original = {tuple(r[:3]): tuple(r[3:6]) for r in rows}
    actual, _ = read_factors(tmp_path, original, 7)
    assert actual["native_R"] == {"work": pytest.approx(1/6), "free": .5}
    assert actual["working"] == 2 and actual["test"] == 1
    assert actual["omitted_original_rows"] == [(3, 2, 1)]
    assert actual["numerical_scale_screen"] == "PASS"
    with pytest.raises(ValueError, match="measured crystal frame"):
        read_factors(tmp_path, original, 7, frame={"cell": [50, 51, 85, 90, 90, 90], "space_group": "P 1"})
    # Alter one original-bin integer while preserving apparent work/test division.
    original[1,0,-1] = (-1,.5,4)
    with pytest.raises(ValueError, match="original flag"):
        read_factors(tmp_path, original, 7)


def test_native_data_manager_selects_named_arrays_even_among_multiple_products():
    from nasolve.register_diffraction_data import selection_phil, verify_selection
    meta = {"labels": ["Imeas", "SIGImeas"], "free_label": "Historical", "test_value": 7}
    assert 'name = "Imeas,SIGImeas"' in selection_phil(meta)
    assert 'name = "Historical"' in selection_phil(meta)
    # These are the fully interpreted fields printed after data intake.
    eff = """data_manager {
  miller_array {
    file = "../../observations.mtz"
    labels {
      name = "Imeas,SIGImeas"
      array_type = *intensity
    }
    labels {
      name = "Historical"
      array_type = *integer
    }
    user_selected_labels = "Imeas,SIGImeas"
    user_selected_labels = "Historical"
  }
  fmodel {
    xray_data {
      r_free_flags {
        required = True
        test_flag_value = 7
        ignore_r_free_flags = False
        generate = False
      }
    }
  }
}
"""
    verify_selection(eff, meta)
    with pytest.raises(ValueError, match="selected"):
        verify_selection(eff.replace('user_selected_labels = "Historical"', 'user_selected_labels = "NewFlags"'), meta)
    with pytest.raises(ValueError, match="test value"):
        verify_selection(eff.replace("test_flag_value = 7", "test_flag_value = 0"), meta)
