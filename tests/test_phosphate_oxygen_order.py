"""Compare four literal oxygen positions in independently specified crystal images."""
import json
from itertools import combinations
from math import dist

import pytest

from nasolve.cli import main

pytest.importorskip("gemmi")


def write_model(path, *, site=4, donor_site=3, donor_image=False, swap=False, change=None, precision=3):
    atoms = {"P": (5, 5, 5), "O5'": (5.9, 4.1, 4.1), "OP1": (4.1, 5.9, 4.1),
             "OP2": (4.1, 4.1, 5.9), "O3'": (5.9, 5.9, 5.9)}
    if swap:
        atoms["OP1"], atoms["OP2"] = atoms["OP2"], atoms["OP1"]
    if change in {"flat", "rounding"}:
        offset = .001 if change == "rounding" else 0
        atoms.update({"O3'": (6.5, 5, 5 + offset), "O5'": (5, 6.5, 5 - offset),
                      "OP1": (3.5, 5, 5 + offset), "OP2": (5, 3.5, 5 - offset)})
    if change == "terminal":
        atoms["OP3"] = (5.8, 5.9, 5.3)
    if change == "extra":
        atoms["S1"] = (5.8, 5.9, 5.3)
    if change == "alias":
        atoms["O1P"] = atoms.pop("OP1")
    if change == "long":
        atoms["O3'"] = (10, 10, 10)
    if change == "face":
        atoms.update({"O3'": (6.5, 5, 5), "O5'": (4.25, 6.3, 5),
                      "OP1": (4.25, 3.7, 5), "OP2": (5, 5, 6.5)})
    if change == "outside":
        # All four oxygens are within bonding distance but lie above the P.
        atoms.update({"O3'": (6.25, 5, 5.75), "O5'": (5, 6.25, 5.75),
                      "OP1": (3.75, 5, 5.75), "OP2": (5, 3.75, 5.8)})
    if donor_image:
        x, y, z = atoms["O3'"]
        atoms["O3'"] = (-x, y - 10, -z)  # inverse of -x,y+1/2,-z in this 20-Å cell
    names = ["O3'", *(n for n in atoms if n != "O3'")]
    lines = ["CRYST1   20.000   20.000   20.000  90.00  90.00  90.00 P 1 21 1      2"]
    for index, name in enumerate(names, 1):
        code, number = ("DG", donor_site) if name == "O3'" else ("LCC", site)
        element = "S" if change == "sulfur" and name == "OP1" else name[0]
        occ = 0 if change == "unoccupied" and name == "OP2" else 1
        xyz = "".join(f"{c:8.{precision}f}" for c in atoms[name])
        lines.append(f"ATOM  {index:5} {name:>4} {code:>3} A{number:4}    "
                     f"{xyz}{occ:6.2f}{20:6.2f}          {element:>2}")
    path.write_text("\n".join([*lines, "END", ""]))
    return atoms


def comparison_options(host):
    return ["--compare-oxygen-order", str(host), "A:7", "A:6", "--reference-o3-image=-x,y+1/2,-z"]


def candidate_command(path, image="--o3-image=x,y,z"):
    return ["cif-doctor", "phosphate-image", str(path), "--phosphate", "A:4", "--o3", "A:3", image]


def compare(capsys, args, status=0):
    assert main([*args, "--json"]) == status
    return json.loads(capsys.readouterr().out)["oxygen_order_comparison"]


def test_measures_named_oxygen_motion_across_independent_bridge_frames(tmp_path, capsys):
    host, candidate = tmp_path / "host.pdb", tmp_path / "candidate.pdb"
    write_model(host, site=7, donor_site=6, donor_image=True)
    original = write_model(candidate)
    lines, expected = [], {}
    for line in candidate.read_text().splitlines(keepends=True):
        if line.startswith("ATOM"):
            name = line[12:16].strip()
            x, y, z = original[name]
            # A proper rotation and translation are invisible to the local comparison.
            point = [12 - y, x - 2, z + 1.5]
            if name in {"OP1", "OP2"}:
                expected[name] = point.copy()
            if name == "OP2":
                point[0] += .15
            line = line[:30] + "".join(f"{v:8.3f}" for v in point) + line[54:]
        lines.append(line)
    candidate.write_text("".join(lines))
    before = candidate.read_bytes(), host.read_bytes()
    args = [*candidate_command(candidate), *comparison_options(host)]
    result = compare(capsys, args)
    assert result["relation"] == "SAME"
    carried = result["reference_in_candidate_frame"]
    assert carried["status"] == "MEASURED"
    for name, point in expected.items():
        assert carried["positions_A"][name] == pytest.approx(point)
    assert carried["named_displacements_A"] == pytest.approx({"OP1": 0, "OP2": .15}, abs=1e-9)
    assert carried["named_rms_A"] == pytest.approx(.15 / 2**.5)
    assert (candidate.read_bytes(), host.read_bytes()) == before


def test_explicit_different_sites_and_screw_images_detect_a_label_reversal(tmp_path, capsys):
    host, candidate = tmp_path / "declared-host.pdb", tmp_path / "candidate.pdb"
    write_model(host, site=7, donor_site=6, donor_image=True)
    initial = write_model(candidate)
    base = candidate_command(candidate)
    args = [*base, *comparison_options(host)]
    assert main([*base, "--json"]) == 0
    legacy = capsys.readouterr().out
    assert main([*args, "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    comparison = result.pop("oxygen_order_comparison")
    assert json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n" == legacy
    assert comparison["status"] == "MEASURED" and comparison["relation"] == "SAME"
    reference, measured = comparison["reference"], comparison["candidate"]
    assert reference["o3_image"] == "-x,y+1/2,-z" and reference["phosphate"] == ["A:7", "LCC", "P"]
    assert measured["o3_image"] == "x,y,z" and measured["o3"] == ["A:3", "DG", "O3'"]
    assert reference["model_sha256"] != measured["model_sha256"]
    assert measured["ordered_volume_A3"] == pytest.approx(reference["ordered_volume_A3"])
    assert abs(measured["ordered_volume_A3"]) == pytest.approx(11.664)
    assert 0 < measured["rounding_bound_A3"] < abs(measured["ordered_volume_A3"])

    swapped = write_model(candidate, swap=True)
    oxygen_pairs = list(combinations(("O3'", "O5'", "OP1", "OP2"), 2))
    original_edges = sorted(dist(initial[a], initial[b]) for a, b in oxygen_pairs)
    assert sorted(dist(swapped[a], swapped[b]) for a, b in oxygen_pairs) == original_edges
    opposite = compare(capsys, args)
    assert opposite["relation"] == "OPPOSITE"
    assert opposite["reference_in_candidate_frame"]["named_rms_A"] == pytest.approx(dist(initial["OP1"], initial["OP2"]))
    assert opposite["candidate"]["ordered_volume_A3"] == pytest.approx(-measured["ordered_volume_A3"])
    assert opposite["candidate"]["P_O_lengths_A"] == pytest.approx(measured["P_O_lengths_A"])
    assert opposite["reference"] == reference
    assert main(args) == 0
    assert "opposite" in capsys.readouterr().out.lower()


@pytest.mark.parametrize(("change", "reason"), [
    ("flat", "precision"), ("rounding", "precision"), ("alias", "OP1"), ("terminal", "OP3"),
    ("extra", "S1"), ("sulfur", "OP1"), ("unoccupied", "OP2"), ("long", "distance"),
    ("face", "face"), ("outside", "outside"),
])
def test_an_unresolved_model_retains_its_independent_reference(tmp_path, capsys, change, reason):
    host, candidate = tmp_path / "host.pdb", tmp_path / "candidate.pdb"
    write_model(host, site=7, donor_site=6, donor_image=True)
    write_model(candidate, change=change)
    args = [*candidate_command(candidate), *comparison_options(host)]
    result = compare(capsys, args, 2)
    assert result["status"] == "UNASSESSED" and result["relation"] is None
    assert result["reference_in_candidate_frame"]["status"] == "UNASSESSED"
    assert result["reference"]["status"] == "MEASURED"
    assert reason.lower() in result["candidate"]["reason"].lower()
    if change == "rounding":
        observed = result["candidate"]
        assert 0 < abs(observed["ordered_volume_A3"]) <= observed["rounding_bound_A3"]
        # Same geometry reported to an additional decimal place resolves the sign.
        write_model(candidate, change=change, precision=4)
        more_precise = compare(capsys, args)["candidate"]
        assert more_precise["ordered_volume_A3"] == pytest.approx(observed["ordered_volume_A3"])
        assert more_precise["rounding_bound_A3"] < abs(more_precise["ordered_volume_A3"])


def test_reference_image_is_explicit_and_nearest_searches_confer_no_link(tmp_path, capsys):
    host, candidate = tmp_path / "ref.pdb", tmp_path / "candidate.pdb"
    write_model(host, site=7, donor_site=6, donor_image=True)
    write_model(candidate)
    ref = comparison_options(host)
    assert main([*candidate_command(candidate), *ref[:-1], "--json"]) == 1
    assert "reference" in capsys.readouterr().err.lower()
    undeclared = compare(capsys, [*candidate_command(candidate, "--nearest-image"), *ref], 2)
    assert undeclared["relation"] is None and undeclared["reference"]["status"] == "MEASURED"
    wrong_copy = compare(capsys, [*candidate_command(candidate), *ref[:-1], "--reference-o3-image=x,y,z"], 2)
    assert wrong_copy["candidate"]["status"] == "MEASURED"
    assert "distance" in wrong_copy["reference"]["reason"]
    absent = compare(capsys, [*candidate_command(candidate), *ref[:2], "A:99", *ref[3:]], 2)
    assert absent["reference"]["phosphate_site"] == "A:99"
    assert absent["candidate"]["status"] == "MEASURED" and absent["relation"] is None


def test_relocated_checkpoint_supplies_its_exact_candidate(tmp_path, capsys):
    from nasolve.model_assessment import file_sha256
    from .test_checkpoints import make_checkpoint_run
    from .test_cif_doctor_run import _child, _snapshot

    original = tmp_path / "original"
    directory = make_checkpoint_run(original)
    host = tmp_path / "reference.pdb"
    write_model(host, site=7, donor_site=6, donor_image=True)
    parent = directory / "PostMR/Model/readyset_model.pdb"
    write_model(parent, swap=True)
    report = directory / "report.json"
    record = json.loads(report.read_bytes())
    record["postmr"]["prepared_sha256"] = file_sha256(parent)
    report.write_text(json.dumps(record))
    child = _child(directory)
    relocated = tmp_path / "relocated"
    original.rename(relocated)
    run = relocated / directory.relative_to(original)
    before = _snapshot(run)
    args = [*candidate_command(run), "--checkpoint", "first-refinement", *comparison_options(host), "--json"]
    assert main(args) == 0
    read = json.loads(capsys.readouterr().out)
    assert read["checkpoint"]["id"] == "refine-001"
    assert read["oxygen_order_comparison"]["relation"] == "OPPOSITE"
    assert read["oxygen_order_comparison"]["candidate"]["model_sha256"] == child["model"]["sha256"]
    assert read["oxygen_order_comparison"]["reference"]["model_sha256"] == file_sha256(host)
    assert _snapshot(run) == before


def test_registered_donor_uses_the_inverse_of_the_declared_phosphorus_image(tmp_path, capsys):
    from .test_phosphate_continuation import invoke, register

    host, candidate = tmp_path / "reference.pdb", tmp_path / "candidate.pdb"
    write_model(host, site=7, donor_site=6, donor_image=True)
    write_model(candidate, site=1, donor_site=7)
    # The registered test strand uses L:2 = A:7 DA and L:1 = B:1 DC.
    lines = []
    for line in candidate.read_text().splitlines():
        if line.startswith("ATOM"):
            if line[12:16].strip() == "O3'":
                x = float(line[30:38]) + 20
                line = line.replace(" DG A", " DA A")[:30] + f"{x:8.3f}" + line[38:]
            else:
                line = line.replace("LCC A", " DC B")
        lines.append(line)
    candidate.write_text("\n".join(lines) + "\n")
    reg, discovery, edges = register(tmp_path, candidate)
    assert invoke(candidate, reg, discovery, edges, *comparison_options(host), "--json") == 0
    result = json.loads(capsys.readouterr().out)
    assert result["registered_continuation"]["target_operator_xyz"] == "x+1,y,z"
    comparison = result["oxygen_order_comparison"]
    assert comparison["candidate"]["o3_image"] == "x-1,y,z"
    assert comparison["candidate"]["phosphate"] == ["B:1", "DC", "P"]
    assert comparison["relation"] == "SAME"
