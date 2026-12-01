"""Read a site-selected, explicitly defined link from the written Phenix geometry."""
from hashlib import sha256

import pytest

from nasolve.refinement_cif_links import read_refined_cif_links


def table(category, columns, *rows):
    return ("loop_\n" + "".join(f"_chem_link{category}.{field}\n" for field in columns.split())
            + "".join(" ".join(row) + "\n" for row in rows))


def case(root):
    atoms = [
        ("A", -2, "DG", "O3'", (1, 0, 0), "O"), ("A", -2, "DG", "C3'", (1, 1, 0), "C"),
        ("B", 7, "DT", "P", (0, 0, 0), "P"), ("B", 7, "DT", "OP1", (0, 1, 0), "O"),
        ("B", 7, "DT", "S2P", (0, 0, 1), "S"),
        ("B", 8, "DT", "P", (0, 0, 0), "P"), ("B", 8, "DT", "OP1", (0, 1, 0), "O"),
        ("B", 8, "DT", "S2P", (0, 0, 1), "S"),
    ]
    records = [f"ATOM  {i:5} {atom:>4} {code:>3} {chain}{site:4}    "
               f"{x:8.3f}{y:8.3f}{z:8.3f}{1:6.2f}{20:6.2f}          {element:>2}"
               for i, (chain, site, code, atom, (x, y, z), element) in enumerate(atoms, 1)]
    model, geo, cif, phil = [root / name for name in ("model.pdb", "written.geo", "definition", "selection")]
    model.write_text("\n".join(records) + "\nEND\n")
    labels = [f'pdb="{r[12:27]}"' for r in records]
    sides = "atom_1_comp_id atom_id_1 atom_2_comp_id atom_id_2"
    three = sides + " atom_3_comp_id atom_id_3"
    four = three + " atom_4_comp_id atom_id_4"
    cif.write_text("data_link_list\n" + table("", "id comp_id_1 comp_id_2", ["STEP", "DG", "DT"])
                   + "data_link_STEP\n"
                   + table("_bond", f"link_id {sides} type value_dist value_dist_esd",
                           ["STEP", "1", "O3'", "2", "P", "single", "1.01", "0.02"])
                   + table("_angle", f"link_id {three} value_angle value_angle_esd",
                           ["STEP", "1", "O3'", "2", "P", "2", "OP1", "90", "2"])
                   + table("_tor", f"link_id id {four} value_angle value_angle_esd period",
                           ["STEP", "d1", "1", "C3'", "1", "O3'", "2", "P", "2", "S2P", "270", "30", "3"])
                   + table("_chir", f"link_id atom_centre_comp_id atom_id_centre {three} volume_sign",
                           ["STEP", "2", "P", "1", "O3'", "2", "OP1", "2", "S2P", "positiv"]))
    phil.write_text("refinement {\n pdb_interpretation.apply_cif_link {\n data_link = STEP\n"
                    " residue_selection_1 = chain A and resseq -2 and resname DG\n"
                    " residue_selection_2 = chain B and resseq 7 and resname DT\n }\n}\n")
    blocks = {}
    for section, kind, order, header, values in [
        ("Bond", "bond", (2, 0), "ideal model delta sigma weight residual",
         "1.010 1.000 0.010 2.00e-02 2.50e+03 2.50e-01"),
        ("Bond angle", "angle", (0, 2, 3), "ideal model delta sigma weight residual",
         "90.00 90.00 0.00 2.00e+00 2.50e-01 0.00e+00"),
        ("Dihedral angle", "dihedral", (1, 0, 2, 4), "ideal model delta sinusoidal sigma weight residual",
         "30.00 -90.00 0.00 3 3.00e+01 1.11e-03 0.00e+00"),
        ("Chirality", "chirality", (2, 0, 3, 4), "both_signs ideal model delta sigma weight residual",
         "False 1.00 1.00 0.00 2.00e-01 2.50e+01 0.00e+00")]:
        body = kind + " " + "\n    ".join(labels[i] for i in order) + "\n  " + header + "\n  " + values + "\n"
        blocks[kind] = f"{section} | User cif_link | restraints: 1\nSorted by residual:\n" + body
    geo.write_text("".join(blocks.values()))
    return model, geo, cif, phil, blocks


def test_reads_all_terms_in_site_selected_coordinate_basis(tmp_path):
    model, geo, cif, phil, _ = case(tmp_path)
    result = read_refined_cif_links(model, geo, [(cif, phil)], preparation_model=model)
    counts = dict(bond=1, angle=1, dihedral=1, chirality=1)
    assert result["status"] == "MATCH", result["review_reasons"]
    assert result["expected_counts"] == result["printed_counts"] == result["matched_counts"] == counts
    assert result["preparation_model_sha256"] == result["model_sha256"] == sha256(model.read_bytes()).hexdigest()
    assert result["geometry_sha256"] == sha256(geo.read_bytes()).hexdigest()
    assert result["inputs"][0]["cif_sha256"] == sha256(cif.read_bytes()).hexdigest()
    assert result["inputs"][0]["phil_sha256"] == sha256(phil.read_bytes()).hexdigest()
    chir = next(row for row in result["terms"] if row["kind"] == "chirality")
    assert chir["source_parameters"] == {"volume_sign": 1}
    entry = result["observations"][chir["observation_indices"][0]]
    assert entry["remeasured_model"] == pytest.approx(1.0)
    assert entry["printed"]["sigma"] == "2.00e-01"


@pytest.mark.parametrize("file_index,old,new", [
    (1, "1.010 1.000", "1.020 1.000"), (1, "1.010 1.000", "1.010 1.100"),
    (1, "2.00e-02 2.50e+03", "1.00e-02 1.00e+04"), (1, "2.50e+03", "3.00e+03"),
    (1, "30.00 -90.00", "60.00 -90.00"), (1, "0.00 3 3.00e+01", "0.00 2 3.00e+01"),
    (1, "False 1.00", "True 1.00"), (1, "False 1.00", "False -1.00"),
    (1, "Chirality | User cif_link", "Chirality | covalent geometry"),
    (1, "Bond angle | User cif_link | restraints: 1", "Bond angle | User cif_link | restraints: 2"),
    (1, "Dihedral angle | User cif_link", "Unsupported angle | User cif_link"),
    (1, "1.010 1.000", "1.01 1.0"), (1, "2.50e+03", "nan"),
    (2, "DG DT", "DT DG"), (2, "270 30 3", "270 30 0"),
    (2, "positiv", "both"), (2, "STEP d1 1", "OTHER d1 1"),
    (2, "1.01 0.02", "1.01 ?"), (3, "resseq 7", "resseq 8"),
    (3, "resseq 7", "resseq 7 or resseq 8"),
])
def test_unverified_values_and_selections_require_review(tmp_path, file_index, old, new):
    model, geo, cif, phil, _ = case(tmp_path)
    path = (model, geo, cif, phil)[file_index]
    original = path.read_text()
    assert old in original
    path.write_text(original.replace(old, new))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and result["review_reasons"]


def test_overlapping_proxies_in_other_origins_and_extra_link_rows(tmp_path):
    model, geo, cif, phil, blocks = case(tmp_path)
    geo.write_text(geo.read_text() + blocks["bond"].replace("User cif_link", "User supplied"))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and result["matched_counts"]["bond"] == 0
    two = blocks["bond"].split("Sorted by residual:\n")[1]
    geo.write_text(blocks["bond"].replace("restraints: 1", "restraints: 2") + two
                   + "".join(blocks[k] for k in ("angle", "dihedral", "chirality")))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and result["printed_counts"]["bond"] == 2
    assert result["matched_counts"]["bond"] == 0


def test_extra_unknown_source_and_printed_category_cannot_disappear(tmp_path):
    model, geo, cif, phil, _ = case(tmp_path)
    cif.write_text(cif.read_text() + table("_plane", "link_id plane_id", ["STEP", "P1"]))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and any("plane" in m for m in result["review_reasons"])
    geo.write_text(geo.read_text() + "Planarity | User cif_link | restraints: 1\n")
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert any("Planarity" in m for m in result["review_reasons"])


def test_coordinate_and_preparation_endpoints_are_independent(tmp_path):
    model, geo, cif, phil, _ = case(tmp_path)
    preparation = tmp_path / "prepared"
    preparation.write_text(model.read_text().replace("DT B   7", "DT D   7"))
    result = read_refined_cif_links(model, geo, [(cif, phil)], preparation_model=preparation)
    assert result["status"] == "REVIEW"
    assert result["expected_counts"] == dict(bond=1, angle=1, dihedral=1, chirality=1)
    assert result["preparation_model_sha256"] != result["model_sha256"]


def test_generic_origin_reports_numerical_agreement_without_assigning_source(tmp_path):
    model, geo, cif, phil, _ = case(tmp_path)
    geo.write_text(geo.read_text().replace("User cif_link", "covalent geometry"))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and sum(result["matched_counts"].values()) == 0
    assert result["numerically_consistent_counts"] == result["expected_counts"]
    assert all(t["numerical_status"] == "MATCH" and t["status"] == "REVIEW" for t in result["terms"])
    assert all("origin" in r for r in result["review_reasons"])
    assert all(row["remeasured_model"] is not None for row in result["observations"])


def test_chiral_order_permutation_changes_the_required_sign(tmp_path):
    model, geo, cif, phil, blocks = case(tmp_path)
    lines = blocks["chirality"].splitlines()
    lines[4], lines[5] = lines[5], lines[4]
    swapped = "\n".join(lines) + "\n"
    geo.write_text(geo.read_text().replace(blocks["chirality"], swapped))
    assert read_refined_cif_links(model, geo, [(cif, phil)])["status"] == "REVIEW"
    geo.write_text(geo.read_text().replace("False 1.00 1.00", "False -1.00 -1.00"))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "MATCH", result["review_reasons"]
    chir = next(row for row in result["observations"] if row["kind"] == "chirality")
    assert chir["remeasured_model"] == pytest.approx(-1.)


def test_extra_native_link_row_at_coordinate_equivalent_site_and_missing_row(tmp_path):
    model, geo, cif, phil, blocks = case(tmp_path)
    bond = blocks["bond"].split("Sorted by residual:\n")[1]
    geo.write_text(geo.read_text().replace(blocks["bond"], blocks["bond"].replace("restraints: 1", "restraints: 2")
                                           + bond.replace("DT B   7", "DT B   8")).replace(blocks["angle"], ""))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and result["printed_counts"] == dict(bond=2, angle=0, dihedral=1, chirality=1)
    assert any("Unbound" in r and "B:8" in r for r in result["review_reasons"])
    assert any("Missing" in r and " angle " in r for r in result["review_reasons"])


def test_torsion_is_remeasured_over_a_full_turn_and_uses_a_resolved_path(tmp_path):
    model, geo, cif, phil, _ = case(tmp_path)
    original = geo.read_text()
    # The artificial +120° change leaves a period-three potential unchanged.
    geo.write_text(original.replace("30.00 -90.00 0.00", "30.00 30.00 0.00"))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and any("signed torsion" in r for r in result["review_reasons"])
    geo.write_text(original)
    model.write_text(model.read_text().replace("   1.000   1.000   0.000", "   2.000   0.000   0.000"))
    assert any("unstable torsion" in r for r in read_refined_cif_links(model, geo, [(cif, phil)])["review_reasons"])


def test_chiral_native_width_is_observed_and_opposite_coordinate_hand_is_reviewed(tmp_path):
    model, geo, cif, phil, _ = case(tmp_path)
    geo.write_text(geo.read_text().replace("2.00e-01 2.50e+01", "4.00e-01 6.25e+00"))
    assert read_refined_cif_links(model, geo, [(cif, phil)])["status"] == "MATCH"
    # Reflect the ligand. The printed model agrees with the reflection, and the ideal hand remains positive.
    model.write_text(model.read_text().replace("   0.000   0.000   1.000", "   0.000   0.000  -1.000"))
    geo.write_text(geo.read_text().replace("False 1.00 1.00 0.00", "False 1.00 -1.00 2.00")
                   .replace("30.00 -90.00 0.00", "30.00 90.00 -60.00"))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    chir = next(t for t in result["terms"] if t["kind"] == "chirality")
    assert chir["status"] == "REVIEW" and any("opposite" in r for r in chir["review_reasons"])


def test_repeated_and_conflicting_source_definitions_remain_visible(tmp_path):
    model, geo, cif, phil, _ = case(tmp_path)
    second = tmp_path / "second.phil"
    second.write_text(phil.read_text().replace("resseq 7", "resseq 8"))
    other = tmp_path / "other.cif"
    other.write_text(cif.read_text().replace("1.01 0.02", "1.02 0.02"))
    result = read_refined_cif_links(model, geo, [(cif, phil), (other, second)])
    assert result["status"] == "REVIEW" and result["expected_counts"] == dict(bond=2, angle=2, dihedral=2, chirality=2)
    assert all(any("share a link identifier" in r for r in item["review_reasons"]) for item in result["inputs"])
    repeated = read_refined_cif_links(model, geo, [(cif, phil), (cif, phil)])
    assert all(any("same pair of sites" in r for r in item["review_reasons"]) for item in repeated["inputs"])
    assert not any(repeated["matched_counts"].values())


@pytest.mark.parametrize("damage", [
    lambda s: s + "orphaned-token\n",
    lambda s: s.replace("_chem_link_tor.period\n", "_chem_link_tor.value_angle\n"),
    lambda s: s.replace("_chem_link_tor.period\n", "_chem_link_tor.alt_value_angle\n_chem_link_tor.period\n")
               .replace("270 30 3", "270 30 90 3"),
])
def test_incomplete_or_unverified_cif_fields_are_reviewed(tmp_path, damage):
    model, geo, cif, phil, _ = case(tmp_path)
    cif.write_text(damage(cif.read_text()))
    assert read_refined_cif_links(model, geo, [(cif, phil)])["status"] == "REVIEW"


def test_literal_identity_operator_and_unverified_image(tmp_path):
    model, geo, cif, phil, blocks = case(tmp_path)
    identity = blocks["bond"].replace("weight residual", "weight residual sym.op.").replace("2.50e-01\n", "2.50e-01 x,y,z\n")
    geo.write_text(geo.read_text().replace(blocks["bond"], identity))
    assert read_refined_cif_links(model, geo, [(cif, phil)])["status"] == "MATCH"
    geo.write_text(geo.read_text().replace("x,y,z", "x+1,y,z"))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and any("Crystal-image" in r for r in result["review_reasons"])


def test_unsupported_origin_spelling_or_contradictory_native_subtotals(tmp_path):
    model, geo, cif, phil, blocks = case(tmp_path)
    original = geo.read_text()
    geo.write_text(original + "Unrecognized | User CIF-Link | restraints: 1\n")
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and any("Unsupported CIF link origin" in r for r in result["review_reasons"])
    geo.write_text(original.replace(blocks["dihedral"], blocks["dihedral"].replace("Sorted by residual:",
                                                                                  "sinusoidal: 0\nharmonic: 1\nSorted by residual:")))
    result = read_refined_cif_links(model, geo, [(cif, phil)])
    assert result["status"] == "REVIEW" and any("subtotals" in r for r in result["review_reasons"])


def test_bind_preparation_only_records_literal_site_endpoints_parameters_and_coordinates(tmp_path):
    from nasolve.refinement_cif_links import read_cif_link_requests

    model, geo, cif, phil, _ = case(tmp_path)
    observed = read_refined_cif_links(model, geo, [(cif, phil)], preparation_model=model)
    geo.unlink()
    request = read_cif_link_requests(model, [(cif, phil)])
    assert request["status"] == "BOUND" and request["native_membership"] == "NOT_ASSESSED"
    assert request["inputs"] == observed["inputs"] and request["inputs"][0]["sites"] == [["A:-2", "DG"], ["B:7", "DT"]]
    assert request["expected_counts"] == observed["expected_counts"] and request["model_sha256"] == observed["model_sha256"]
    assert len(request["selected_atoms"]) == 5
    observed_keys = ("kind", "endpoints", "source_parameters", "source_row", "input_index", "link_id")
    for source, native in zip(request["terms"], observed["terms"], strict=True):
        assert source["status"] == "BOUND" and "observation_indices" not in source
        assert all(source[k] == native[k] for k in observed_keys)
    assert request["terms"][0]["source_bond_type"] == "single"
    assert {"endpoint": ["B:7", "DT", "S2P"], "element": "S", "xyz": [0., 0., 1.]} in request["selected_atoms"]


def test_bind_preparation_only_checks_source_overlap_unbound_and_unsupported_declarations(tmp_path):
    from nasolve.refinement_cif_links import read_cif_link_requests

    model, _, cif, phil, _ = case(tmp_path)
    repeated = read_cif_link_requests(model, [(cif, phil), (cif, phil)])
    assert repeated["status"] == "REVIEW" and all(t["status"] == "REVIEW" for t in repeated["terms"])
    assert any("overlapping source endpoints" in r for r in repeated["review_reasons"])
    cif.write_text(cif.read_text().replace("positiv", "both") + table("_plane", "link_id plane_id", ["STEP", "P1"]))
    phil.write_text(phil.read_text().replace("resseq -2", "resseq 9"))
    unbound = read_cif_link_requests(model, [(cif, phil)])
    assert unbound["status"] == "REVIEW" and unbound["expected_counts"] == dict(bond=1, angle=1, dihedral=1, chirality=1)
    assert any("plane" in r for r in unbound["review_reasons"])
    assert any("A:9" in r for r in unbound["review_reasons"])
    assert any("single signed" in r for r in unbound["review_reasons"])
