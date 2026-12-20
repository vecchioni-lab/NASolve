"""Local review of writer evidence. No external validation service."""
from hashlib import sha256

import pytest

gemmi = pytest.importorskip("gemmi")

from nasolve.register_refinement import main

HEADER = """data_result
_cell.length_a 50
_cell.length_b 70
_cell.length_c 80
_cell.angle_alpha 90
_cell.angle_beta 90
_cell.angle_gamma 90
_symmetry.space_group_name_H-M 'P 1'
loop_
_refln.index_h
_refln.index_k
_refln.index_l
_refln.intensity_meas
_refln.intensity_sigma
_refln.pdbx_r_free_flag
_refln.status
"""
ROWS = """1 2 -3 -4 2 7 f
3 4 6 185199 3 4 o
2 1 1 4 2 7 <
1 2 9 ? ? ? ?
"""
META = {"cell": [50, 70, 80, 90, 90, 90], "space_group": "P 1", "test_value": 7}
SOURCE = {(1, 2, -3): (-4, 2, 7), (3, 4, 6): (185199.46875, 3, 4), (2, 1, 1): (4, 2, 7)}


def check(path, text):
    from nasolve.register_local_review import reflection_counts
    path.write_text(text)
    return reflection_counts(path, META, SOURCE, {(1, 2, -3), (3, 4, 6)})


def test_preserves_original_integer_flags_and_filters_by_signed_index(tmp_path):
    counts = check(tmp_path / "obs.cif", HEADER + ROWS)
    assert counts == dict(working=1, test=1, filtered_working=0, filtered_test=1, unmeasured=1)


@pytest.mark.parametrize("old,new", [
    ("1 2 -3", "-1 -2 3"), ("-4 2 7", "-4 2 1"), ("185199", "185198"),
    ("<", "f"), ("7 f", "7 o"), ("1 2 9", "1 2 -3"), ("? ? ? ?", "? 1 ? ?"),
    ("3 4 6 185199 3 4 o", "3 4 6 ? ? ? ?"), (" 2 7 <", " 2 7 ?"),
    ("50", "55"), ("'P 1'", "'P 2'"), ("2 1 1 4 2 7 <\n", ""),
    ("-4 2 7", "nan 2 7"), ("185199 3", "185199 0"), ("_refln.status", "_refln.other"),
])
def test_refuses_different_measurement_frame_flag_or_membership(tmp_path, old, new):
    with pytest.raises(ValueError):
        check(tmp_path / "obs.cif", (HEADER + ROWS).replace(old, new))


def test_refuses_a_second_cif_block(tmp_path):
    with pytest.raises(ValueError):
        check(tmp_path / "obs.cif", HEADER + ROWS + "data_other\n_some.tag 4\n")


def test_loose_sibling_is_unassessed_and_cannot_override_a_registered_hash(tmp_path):
    from nasolve.register_local_review import reflection_source

    path = tmp_path / "refined_001.reflections.cif"
    path.write_bytes(b"verified")
    digest = sha256(path.read_bytes()).hexdigest()
    assert reflection_source(tmp_path, {}, None) == (None, "UNBOUND")
    assert reflection_source(tmp_path, {}, digest) == (path, "OPERATOR_DIGEST")
    record = {"reflection_cif_sha256": digest}
    assert reflection_source(tmp_path, record, None) == (path, "NATIVE_RECEIPT")
    with pytest.raises(ValueError):
        reflection_source(tmp_path, record, "a" * 64)
    path.write_bytes(b"changed")
    with pytest.raises(ValueError):
        reflection_source(tmp_path, record, None)


def test_contact_lines_must_not_be_exported_as_covalent_backbone():
    from nasolve.register_local_review import cif_cautions
    block = gemmi.cif.read_string("""data_rank
loop_
_atom_site.id
_atom_site.label_entity_id
1 ?
2 1
loop_
_struct_conn.id
_struct_conn.conn_type_id
_struct_conn.ptnr1_label_atom_id
_struct_conn.ptnr2_label_atom_id
1 covale N1 N3
2 covale P "O3'"
3 hydrog N2 O2
""").sole_block()
    assert cif_cautions(block) == dict(atoms_without_entity=1, has_polymer_sequence=False,
                                       other_covalent_connections=1, o3_p_name_rows=1)


def test_local_review_requires_the_original_construction(tmp_path, capsys):
    out = tmp_path / "new"
    assert main(["inspect", str(tmp_path), "--local-review", "--out", str(out)]) == 2
    assert "--ends-from" in capsys.readouterr().err
    assert not out.exists()


@pytest.mark.parametrize("conflict", ["_space_group.IT_number 3", "_symmetry.space_group_name_Hall 'P 2y'",
                                      "_space_group_symop.operation_xyz '-x,y,-z'"])
def test_refuses_conflicting_setting_declarations(tmp_path, conflict):
    with pytest.raises(ValueError, match="frame"):
        check(tmp_path / "obs.cif", HEADER.replace("loop_", conflict + "\nloop_") + ROWS)


def test_requires_map_only_indices_as_well_as_measured_support(tmp_path):
    from nasolve.register_local_review import reflection_counts
    path = tmp_path / "obs.cif"
    check(path, HEADER + ROWS)
    with pytest.raises(ValueError, match="combined MTZ"):
        reflection_counts(path, META, SOURCE, {(1, 2, -3), (3, 4, 6)}, all_indices=set(SOURCE))


def test_one_unambiguous_complete_image_is_needed_for_each_tip():
    from nasolve.register_local_review import _unresolved
    from nasolve.topostitch_contacts import _canonical_catalog

    key = _canonical_catalog()["effective_catalog_sha256"]
    contacts = [[["A", 1, "DT", "N3"], ["F", 2, "DA", "N1"]],
                [["A", 2, "DT", "O4"], ["F", 1, "DA", "N6"]]]
    def missing(first, second, images):
        pair = {"named_contacts": contacts, "ends": ["A", "F"],
                "written": dict(distances_A=[first, second], equally_close_images=images)}
        return _unresolved(dict(contact_catalog_sha256=key, sequence_compatible_partners={"A": ["F"], "F": ["A"]},
                                pairs=[pair]))

    assert missing(2.8, 3.1, ["one"]) == []
    assert missing(2.2, 3.6, ["one"]) == []
    assert missing(2.199999, 3.6, ["one"]) == ["A", "F"]
    assert missing(2.2, 3.600001, ["one"]) == ["A", "F"]
    assert missing(2.8, 3.1, ["one", "two"]) == ["A", "F"]
    assert missing(2.8, 7.1, ["one"]) == ["A", "F"]
    assert missing(2.1, 2.8, ["one"]) == ["A", "F"]


@pytest.mark.parametrize("capped,nonpositive,zero", [(1924, 7, 9), (0, 0, 0), (0, 0, 1)])
def test_scale_warning_is_a_local_hold_without_changing_native_selection(
        tmp_path, capsys, monkeypatch, capped, nonpositive, zero):
    from nasolve import register_refinement as rr
    from nasolve.register_local_review import _fit_checks

    review = any([capped, nonpositive, zero])
    scale = {"exp40_cap": capped, "nonpositive_scale_rows": nonpositive, "zero_Fmodel": zero}
    fit = {"numerical_scale_screen": "REVIEW" if review else "PASS", "working": 1862,
           "test": 85, "scale": scale}
    counts = {"initial_directed": 10, "final_directed": 0}
    local = {"holds": []}
    _fit_checks(local, fit, counts)
    assert local["periodic_trial"] == counts
    assert local["numerical_scale_screen"] == fit["numerical_scale_screen"]
    assert local["scale"] == scale and bool(local["holds"]) == review
    monkeypatch.setattr(rr, "inspect_pair", lambda *a, **kw: {"roles": {"rank": {"diffraction": fit}}})
    assert rr.main(["inspect", "RUN", "--out", str(tmp_path / "out")]) == 0
    message = capsys.readouterr().err
    assert bool(message) == review
    if review:
        assert "rank" in message and f"{capped}/1947" in message and f"{zero} zero" in message
        assert "Free" in message
