"""All six written O–P–O angles and the native rows for each declared image."""
from hashlib import sha256
import json

import pytest

from nasolve.cif_phosphate_image import inspect_phosphate_image
from nasolve.cli import main
from .test_phosphate_oxygen_order import candidate_command, write_model


PAIRS = (("O3'", "OP1"), ("O3'", "OP2"), ("O3'", "O5'"),
         ("OP1", "OP2"), ("OP1", "O5'"), ("OP2", "O5'"))
SCREW = "-x,y+1/2,-z"


def printed(model, geo, pairs=PAIRS, *, donor_image=None, local_image=None, model_angle=109.47, zero_weight_pair=None):
    labels = {line[12:16].strip(): f'pdb="{line[12:27]}"'
              for line in model.read_text().splitlines() if line.startswith("ATOM")}
    rows = [f"Bond angle | covalent geometry | restraints: {len(pairs)}", "Sorted by residual:"]
    for left, right in pairs:
        first, last = labels[left], labels[right]
        if left == "O3'" and donor_image:
            first += "  " + donor_image
        if (left, right) == ("OP1", "OP2") and local_image:
            first += "  " + local_image
        # Reverse native endpoint order. Only this phosphate's OP1–P–OP2 has a 120° target.
        ideal = 120 if (left, right) == ("OP1", "OP2") else 108
        weight = "0.00e+00" if (left, right) == zero_weight_pair else "1.11e-01"
        rows.extend(["angle " + last, "      " + labels["P"], "      " + first,
                     "  ideal model delta sigma weight residual",
                     f"  {ideal:.2f} {model_angle:.2f} {ideal-model_angle:.2f} 3.00e+00 {weight} 0.00e+00"])
    geo.write_text("\n".join(rows) + "\n")


def read(args, capsys, expected=0):
    code = main([*map(str, args), "--json"])
    logged = capsys.readouterr()
    assert code == expected, logged.err
    return json.loads(logged.out)


@pytest.mark.parametrize("image", ["x,y,z", SCREW])
def test_sugar_linkage_angles_use_their_own_vertex_and_crystal_images(tmp_path, capsys, image):
    model, geo = tmp_path / "model.pdb", tmp_path / "model.geo"
    write_model(model, donor_image=image == SCREW)
    donor = (-6.9, -4.1, -5.9) if image == SCREW else (6.9, 5.9, 5.9)
    carbons = [("C3'", "DG", 3, donor), ("C5'", "LCC", 4, (6.9, 3.1, 4.1))]
    lines = model.read_text().splitlines()[:-1]
    for i, (name, code, site, xyz) in enumerate(carbons, 6):
        coords = "".join(f"{c:8.3f}" for c in xyz)
        index = next(j for j, line in enumerate(lines) if line.startswith("ATOM") and int(line[22:26]) == site)
        lines.insert(index, f"ATOM  {i:5} {name:>4} {code:>3} A{site:4}    {coords}  1.00 20.00           C")
    model.write_text("\n".join([*lines, "END", ""]))
    printed(model, geo, donor_image=image if image == SCREW else None)
    labels = {line[12:16].strip(): f'pdb="{line[12:27]}"' for line in lines if line.startswith("ATOM")}
    donor_op = "  " + image if image == SCREW else ""
    rows = ["angle " + labels["P"], "      " + labels["O3'"] + donor_op, "      " + labels["C3'"] + donor_op,
            "  ideal model delta sigma weight residual", "  119.70 125.26 -5.56 1.20e+00 6.94e-01 2.15e+01",
            "angle " + labels["C5'"], "      " + labels["O5'"], "      " + labels["P"],
            "  ideal model delta sigma weight residual", "  120.90 144.74 -23.84 1.60e+00 3.91e-01 2.22e+02"]
    geo.write_text(geo.read_text().replace("restraints: 6", "restraints: 8") + "\n".join(rows) + "\n")
    args = [*candidate_command(model, "--o3-image=" + image), "--geometry", str(geo), "--all-phosphate-angles"]
    six = read(args, capsys)["all_phosphate_angles"]
    assert six["native_count"] == 6
    sugars = six["sugar_linkage_angles"]
    assert sugars["coordinate_count"] == sugars["native_count"] == 2
    donor_row = sugars["angles"]["C3'-O3'-P"]
    acceptor_row = sugars["angles"]["P-O5'-C5'"]
    assert donor_row["coordinate_degrees"] == pytest.approx(125.26439)
    assert donor_row["printed_rows"][0]["image_relation"] == ("REQUESTED_IMAGE" if image == SCREW else "NOT_PRINTED")
    assert acceptor_row["signed_widths"] == pytest.approx((144.73561 - 120.9)/1.6)
    assert main(args) == 0
    assert "Sugar linkage angles" in capsys.readouterr().out

    # A bad operator on the receiving sugar angle cannot erase the six independently valid P angles.
    invalid = rows.copy()
    invalid[5] += "  -x,-y,z"
    geo.write_text(geo.read_text().replace("\n".join(rows), "\n".join(invalid)))
    mixed = read(args, capsys)["all_phosphate_angles"]
    assert mixed["native_count"] == 6
    sugars = mixed["sugar_linkage_angles"]
    assert sugars["native_status"] == "PARTIAL"
    assert sugars["angles"]["C3'-O3'-P"]["native_status"] == "MATCHED"
    assert sugars["angles"]["P-O5'-C5'"]["native_status"] == "UNASSESSED"
    assert "space group" in sugars["angles"]["P-O5'-C5'"]["native_reason"].lower()

    geo.write_text(geo.read_text().replace("\n".join(invalid), "\n".join(rows)))
    lines = [line[:54] + "  0.00" + line[60:] if line[12:16].strip() == "O3'" else line for line in lines]
    model.write_text("\n".join([*lines, "END", ""]))
    partial = read(args, capsys, 2)["all_phosphate_angles"]
    assert partial["native_count"] == 3
    arms = partial["sugar_linkage_angles"]
    assert arms["coordinate_count"] == arms["native_count"] == 1
    assert arms["angles"]["P-O5'-C5'"]["native_status"] == "MATCHED"
    assert "O3'" in arms["angles"]["C3'-O3'-P"]["coordinate_reason"]


@pytest.mark.parametrize("image", ["x,y,z", SCREW])
def test_six_positions_and_native_targets_preserve_the_default(tmp_path, capsys, image):
    model, geo = tmp_path / "model.pdb", tmp_path / "model.geo"
    write_model(model, donor_image=image == SCREW)
    printed(model, geo, donor_image=SCREW if image == SCREW else None)
    args = [*candidate_command(model, "--o3-image=" + image), "--geometry", geo]
    before = read(args, capsys)
    if image == "x,y,z":
        # Pin the original command's JSON before the optional read was added.
        digest = sha256(json.dumps(before, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        assert digest == "1c44382b37369bc4675536bed9a16f4202a79485934443d89e0fc574a78baddc"
    result = read([*args, "--all-phosphate-angles"], capsys)
    six = result.pop("all_phosphate_angles")
    flanks = six["sugar_linkage_angles"]
    assert flanks["coordinate_count"] == flanks["native_count"] == 0
    assert "C5'" in flanks["angles"]["P-O5'-C5'"]["coordinate_reason"]
    assert result == before and len(before["coordinate_angles_degrees"]) == 4
    assert len(before["printed_geometry"]["angles"]["matches"]) == 3
    assert six["coordinate_count"] == six["native_count"] == 6
    assert six["coordinate_status"] == six["native_status"] == "COMPLETE"
    assert six["angles"].keys() == {f"{a}-P-{b}" for a, b in PAIRS}
    for name, row in six["angles"].items():
        assert row["coordinate_degrees"] == pytest.approx(109.47122, abs=.0001)
        native, = row["printed_rows"]
        assert row["native_status"] == "MATCHED"
        assert native["endpoints"][1] == ["A:4", "LCC", "P"]
        assert native["image_relation"] == ("REQUESTED_IMAGE" if image == SCREW and name.startswith("O3'") else "NOT_PRINTED")
        ideal = 120 if name == "OP1-P-OP2" else 108
        assert native["ideal_degrees"] == ideal and native["sigma_degrees"] == 3
        assert row["signed_widths"] == pytest.approx((109.47122 - ideal)/3, abs=.0001)
    assert main([*map(str, args), "--all-phosphate-angles"]) == 0
    assert "120.00 ± 3.00°" in capsys.readouterr().out
    geometrical = read([*candidate_command(model, "--o3-image=" + image), "--all-phosphate-angles"], capsys)
    assert geometrical["all_phosphate_angles"]["native_status"] == "NOT_SUPPLIED"
    assert all(row["signed_widths"] is None for row in geometrical["all_phosphate_angles"]["angles"].values())


def test_incomplete_occupied_and_native_evidence_is_local(tmp_path, capsys):
    model, geo = tmp_path / "model.pdb", tmp_path / "model.geo"
    write_model(model, change="unoccupied")
    printed(model, geo, pairs=PAIRS[:-1])
    args = [*candidate_command(model), "--all-phosphate-angles"]
    six = read([*args, "--geometry", geo], capsys, 2)["all_phosphate_angles"]
    assert six["coordinate_count"] == six["native_count"] == 3
    assert six["coordinate_status"] == six["native_status"] == "PARTIAL"
    for name, row in six["angles"].items():
        if "OP2" in name:
            assert row["coordinate_degrees"] is None and "OP2" in row["coordinate_reason"]
            assert row["signed_widths"] is None
    assert six["angles"]["OP2-P-O5'"]["native_status"] == "NOT_PRINTED"
    assert six["angles"]["OP1-P-OP2"]["native_status"] == "UNASSESSED"
    assert read(args, capsys, 2)["all_phosphate_angles"]["native_status"] == "NOT_SUPPLIED"


def test_zero_weight_target_is_visible_without_claiming_an_active_restraint(tmp_path, capsys):
    model, geo = tmp_path / "model.pdb", tmp_path / "model.geo"
    write_model(model)
    printed(model, geo, zero_weight_pair=("OP1", "OP2"))
    args = [*candidate_command(model), "--geometry", str(geo)]
    before = read(args, capsys)
    result = read([*args, "--all-phosphate-angles"], capsys)
    six = result.pop("all_phosphate_angles")
    assert result == before and all("weight" not in row for row in before["printed_geometry"]["angles"]["matches"])
    assert six["native_count"] == 6 and six["matched_zero_weight_count"] == 1
    row = six["angles"]["OP1-P-OP2"]
    assert row["printed_rows"][row["matched_row"]]["weight"] == 0
    assert row["signed_widths"] == pytest.approx((109.47122-120)/3, abs=.0001)
    assert main([*args, "--all-phosphate-angles"]) == 0
    assert "printed weight 0" in capsys.readouterr().out


def test_native_image_coverage_and_duplicates_are_explicit(tmp_path, capsys):
    model, geo = tmp_path / "model.pdb", tmp_path / "model.geo"
    write_model(model, donor_image=True)
    printed(model, geo, pairs=(*PAIRS, PAIRS[4]), local_image="x+1,y,z")
    args = [*candidate_command(model, "--o3-image=" + SCREW), "--all-phosphate-angles", "--geometry", geo]
    six = read(args, capsys, 2)["all_phosphate_angles"]
    assert six["native_count"] == 1
    assert six["angles"]["OP1-P-OP2"]["native_status"] == "OTHER_IMAGE"
    assert six["angles"]["OP1-P-O5'"]["native_status"] == "AMBIGUOUS"
    assert six["angles"]["O3'-P-O5'"]["native_status"] == "IMAGE_UNSPECIFIED"
    assert six["angles"]["O3'-P-OP1"]["printed_rows"][0]["coordinate_agreement"] == "CRYSTAL_MATE"
    assert all(row["signed_widths"] is None for row in six["angles"].values() if row["native_status"] != "MATCHED")
    geo.write_text(geo.read_text().replace("restraints: 7", "restraints: 8"))
    incomplete = read(args, capsys, 2)["all_phosphate_angles"]
    assert incomplete["native_status"] == "UNASSESSED" and incomplete["coordinate_count"] == 6
    assert "incomplete" in incomplete["native_reason"].lower()

    # A space-group violation on a local row cannot invalidate the three legacy donor rows.
    printed(model, geo, donor_image=SCREW, local_image="-x,-y,z")
    result = read(args, capsys, 2)
    assert result.pop("all_phosphate_angles")["native_status"] == "UNASSESSED"
    assert result == read([word for word in args if word != "--all-phosphate-angles"], capsys)


def test_unresolved_coordinate_precision_is_distinct_from_a_native_mismatch(tmp_path, capsys):
    model, geo = tmp_path / "model.pdb", tmp_path / "model.geo"
    write_model(model)
    # OP1 is barely displaced from P at the written precision; other oxygen rays stay resolved.
    model.write_text(model.read_text().replace("   4.100   5.900   4.100", "   5.001   5.000   5.000"))
    printed(model, geo, model_angle=90)
    six = read([*candidate_command(model), "--geometry", geo, "--all-phosphate-angles"], capsys, 2)["all_phosphate_angles"]
    assert six["coordinate_count"] == 6 and six["native_count"] == 0
    assert six["angles"]["OP1-P-OP2"]["native_status"] == "UNASSESSED"
    assert six["angles"]["OP2-P-O5'"]["native_status"] == "COORDINATE_MISMATCH"


@pytest.mark.parametrize("change, offending", [("sulfur", "OP1"), ("extra", "S1"), ("terminal", "OP3")])
def test_four_oxygen_scope_excludes_occupied_substituents(tmp_path, capsys, change, offending):
    model = tmp_path / "model.pdb"
    write_model(model, change=change)
    six = read([*candidate_command(model), "--all-phosphate-angles"], capsys, 2)["all_phosphate_angles"]
    assert six["coordinate_status"] == "UNASSESSED" and six["coordinate_count"] == 0
    assert offending in six["coordinate_reason"]


def test_p_s_contact_beyond_the_oxygen_sphere_requires_review(tmp_path, capsys):
    model = tmp_path / "model.pdb"
    write_model(model, change="extra")
    # 2.18 Å lies within the CCTBX P/S screen although outside the 2.1 Å P/O screen.
    model.write_text(model.read_text().replace("   5.800   5.900   5.300", "   7.180   5.000   5.000"))
    six = read([*candidate_command(model), "--all-phosphate-angles"], capsys, 2)["all_phosphate_angles"]
    assert six["coordinate_count"] == 0 and "S1" in six["coordinate_reason"]


def test_unresolved_image_retains_only_three_phosphate_residue_angles(tmp_path, capsys):
    from .test_phosphate_image import inputs
    model, _ = inputs(tmp_path)
    text = model.read_text().replace("  19.000   2.000   2.000", "  12.000   2.000   2.000")
    op1 = next(line for line in text.splitlines() if line[12:16].strip() == "OP1")
    op2 = op1.replace("OP1", "OP2").replace("   2.000   3.000   2.000", "   1.000   2.000   2.000")
    model.write_text(text.replace(op1, op1 + "\n" + op2))
    args = ["cif-doctor", "phosphate-image", model, "--phosphate", "B:1", "--o3", "A:7", "--nearest-image", "--all-phosphate-angles"]
    result = read(args, capsys, 2)
    assert result["o3_image"] is None and result["image_ranking"]["status"] == "AMBIGUOUS_AT_PDB_PRECISION"
    six = result["all_phosphate_angles"]
    assert six["coordinate_count"] == 3 and six["native_status"] == "NOT_SUPPLIED"
    assert "image" in six["angles"]["O3'-P-OP1"]["coordinate_reason"].lower()
    geo = tmp_path / "local.geo"
    printed(model, geo, pairs=PAIRS[3:], model_angle=90)
    tied = read([*args, "--geometry", geo], capsys, 2)
    assert tied["printed_geometry"]["status"] == "UNASSESSED"
    assert tied["all_phosphate_angles"]["native_count"] == 3
    assert tied["all_phosphate_angles"]["angles"]["O3'-P-OP1"]["native_status"] == "UNASSESSED"
    model.write_text("\n".join(line for line in model.read_text().splitlines() if line[12:16].strip() != "O3'") + "\n")
    absent = inspect_phosphate_image(model, phosphate="B:1", o3="A:7", o3_image="x,y,z", all_phosphate_angles=True, geometry=geo)
    assert absent["all_phosphate_angles"]["coordinate_count"] == 3
    assert absent["all_phosphate_angles"]["native_count"] == 3
    assert "O3'" in absent["all_phosphate_angles"]["angles"]["O3'-P-OP1"]["coordinate_reason"]


@pytest.mark.parametrize("defect", ["missing P", "coincident OP1", "no OP2"])
def test_missing_or_degenerate_vertices_never_produce_a_numeric_angle(tmp_path, capsys, defect):
    model = tmp_path / "model.pdb"
    write_model(model)
    text = model.read_text()
    if defect == "coincident OP1":
        text = text.replace("   4.100   5.900   4.100", "   5.000   5.000   5.000")
    else:
        atom = "P" if defect == "missing P" else "OP2"
        text = "\n".join(line for line in text.splitlines() if line[12:16].strip() != atom) + "\n"
    model.write_text(text)
    args = [*candidate_command(model), "--all-phosphate-angles"]
    six = read(args, capsys, 2)["all_phosphate_angles"]
    assert six["coordinate_count"] == (0 if defect == "missing P" else 3)
    problem = "undefined" if defect == "coincident OP1" else "occupied"
    assert problem in six["angles"]["OP1-P-OP2"]["coordinate_reason"]
    assert main(args) == 2 and problem in capsys.readouterr().out


@pytest.mark.parametrize(("atom", "absent"), [("O3'", True), ("P", True), ("O3'", False), ("P", False)])
def test_optional_reference_reads_handle_an_unavailable_endpoint(tmp_path, capsys, atom, absent):
    host, model = tmp_path / "host.pdb", tmp_path / "model.pdb"
    write_model(host, site=7, donor_site=6, donor_image=True)
    write_model(model)
    lines = []
    for line in model.read_text().splitlines():
        if line[12:16].strip() == atom:
            if absent:
                continue
            line = line[:54] + "  0.00" + line[60:]
        lines.append(line)
    model.write_text("\n".join(lines) + "\n")
    args = [*candidate_command(model), "--all-phosphate-angles", "--na-val-2026",
            "--duplex-partners", "B:5", "B:4", "--compare-oxygen-order", host,
            "A:7", "A:6", "--reference-o3-image=" + SCREW]
    result = read(args, capsys, 2)
    assert result["all_phosphate_angles"]["coordinate_count"] == (3 if atom == "O3'" else 0)
    assert result["na_val_2026"]["status"] == result["duplex_direction"]["status"] == "UNASSESSED"
    assert result["oxygen_order_comparison"]["candidate"]["status"] == "UNASSESSED"
    assert result["oxygen_order_comparison"]["reference"]["status"] == "MEASURED"
