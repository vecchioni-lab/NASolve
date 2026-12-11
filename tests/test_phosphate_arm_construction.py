"""The locked-sugar donor and the receiving sugar retain their own coordinates and hands."""
import gzip
import json

import pytest

from nasolve.campaign_records import read_record
from nasolve.cli import main

gemmi = pytest.importorskip("gemmi")

# Rounded heavy-atom subset of the observed ATL2–DG3 step in 1GV6, model 1.
DONOR = {
    "C4'": (5.274, -7.834, -13.682), "O4'": (4.358, -7.216, -14.579),
    "C3'": (6.074, -6.647, -13.163), "O3'": (6.993, -6.935, -12.122),
    "C2'": (4.772, -6.031, -12.660), "C5'": (6.050, -8.948, -14.391),
}
RECEIVER = {
    "P": (8.181, -5.918, -11.720), "OP1": (9.051, -5.744, -12.905),
    "OP2": (8.766, -6.404, -10.451), "O5'": (7.434, -4.514, -11.409),
    "C5'": (7.332, -3.494, -12.389), "C4'": (6.569, -2.275, -11.863),
    "O4'": (5.207, -2.584, -11.642), "C3'": (7.136, -1.693, -10.560),
}


def write_motif(path, *, donor=DONOR, receiver=RECEIVER, swap=False, code="ATL", target=True):
    rows = ["CRYST1   40.000   40.000   40.000  90.00  90.00  90.00 P 1           1"]
    for index, (component, resid, atoms) in enumerate(((code, 2, donor), ("DG", 3, receiver))):
        for name, coord in atoms.items():
            if swap and name in {"OP1", "OP2"}:
                coord = atoms["OP2" if name == "OP1" else "OP1"]
            x, y, z = coord
            if not target:
                x, y, z = 17+y, 9-x, z-1.5
            rows.append(f"ATOM  {len(rows):5d} {name:>4} {component:>3} A{resid:4d}    "
                        f"{x:8.3f}{y:8.3f}{z:8.3f}{1:6.2f}{16+index:6.2f}          {name[0]:>2}")
    path.write_text("\n".join([*rows, "END", ""]))


def options(model, reference, output):
    return ["cif-doctor", "build-phosphate-arm", str(model), "--phosphate", "A:3", "--o3", "A:2",
            "--o3-image=x,y,z", "--reference", str(reference), "A:3", "A:2", "--reference-o3-image=x,y,z",
            "--output", str(output), "--json"]


def test_measured_arm_keeps_host_oxygen_names_through_rotation_and_translation(tmp_path, capsys):
    model, reference, out = (tmp_path / name for name in ("host.pdb", "reference.pdb", "alternative"))
    write_motif(model, swap=True)
    write_motif(reference, target=False)
    originals = model.read_bytes(), reference.read_bytes()
    assert main(options(model, reference, out)) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["status"] == "CONSTRUCTION_SEED_FOR_LOCAL_FIT"
    assert result["retained_oxygen_order"] == "SAME"
    assert result["changed_atom_count"] == 0
    assert result["model"]["donor_component"] == "ATL"
    assert result["mobile_atom_names"] == ["P", "O5'", "C5'", "OP1", "OP2"]
    assert result["receiving_frame_rms_A"] < 1e-5
    assert (out / "seed.pdb").read_bytes() == originals[0]
    assert read_record(out / "construction.json") == result
    assert (model.read_bytes(), reference.read_bytes()) == originals
    assert main(options(model, reference, out)) != 0
    assert (out / "seed.pdb").read_bytes() == originals[0]


def test_five_coordinate_fields_only_with_a_translated_donor_and_compressed_cif(tmp_path, capsys):
    model = tmp_path / "shifted host.pdb"
    ref = tmp_path / "measured.cif.gz"
    shifted = {name: (x-40, y, z) for name, (x, y, z) in DONOR.items()}
    mobile = {"P", "O5'", "C5'", "OP1", "OP2"}
    stretched = {name: (x, y, z+0.18) if name in mobile else (x, y, z)
                 for name, (x, y, z) in RECEIVER.items()}
    write_motif(model, donor=shifted, receiver=stretched)
    model.write_bytes(model.read_bytes().replace(b"END\n", b"TER\nEND\n").replace(b"\n", b"\r\n"))
    reference_pdb = tmp_path / "source.pdb"
    write_motif(reference_pdb, target=False)
    structure = gemmi.read_structure(str(reference_pdb))
    structure[0]["A"][0].seqid.num = 68
    structure[0]["A"][1].seqid.num = 69
    structure.setup_entities()
    ref.write_bytes(gzip.compress(structure.make_mmcif_document().as_string().encode()))
    output = tmp_path / "alternative"
    args = options(model, ref, output)
    args[args.index("--o3-image=x,y,z")] = "--o3-image=x+1,y,z"
    i = args.index("--reference")
    args[i+2:i+4] = ["A:69", "A:68"]
    original = model.read_bytes()
    assert main(args) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["model"]["o3_image"] == "x+1,y,z"
    assert result["reference"]["donor"] == "A:68"
    assert result["reference"]["path"] == ref.name
    assert result["after"]["C5_C4_A"] == pytest.approx(1.531, abs=.004)
    assert result["changed_atom_count"] == 5
    assert result["local_fit"] == result["diffraction"] == "NOT_RUN"
    assert result["checkpoint_selected"] is False
    seed = (output / "seed.pdb").read_bytes()
    changed = []
    for before, after in zip(original.splitlines(True), seed.splitlines(True), strict=True):
        assert before[:30] == after[:30] and before[54:] == after[54:]
        if before != after:
            assert before[21:27] == b"A   3 "
            changed.append(before[12:16].strip().decode())
    assert set(changed) == mobile
    assert model.read_bytes() == original


@pytest.mark.parametrize(("problem", "diagnostic"), [
    ("OP3", "additional phosphate"), ("sulfur", "additional phosphate"),
    ("hydrogen", "attached hydrogen"), ("partial", "fully occupied"),
    ("two tips coincide", "unresolved"), ("mirrored donor", "donating sugars disagree"),
    ("other donor", "same donating component"), ("different receiving hand", "disagree at C4"),
    ("wrong image", "space group"), ("same site", "distinct asymmetric-unit"),
    ("explicit metal", "CONECT"), ("linked metal", "requires separate chemistry"),
])
def test_unsuitable_or_protected_arm_leaves_no_seed(tmp_path, capsys, problem, diagnostic):
    model, reference, out = (tmp_path / name for name in ("host.pdb", "reference.pdb", "attempt"))
    receiver = RECEIVER.copy()
    px, py, pz = receiver["P"]
    if problem == "OP3":
        receiver["OP3"] = (px+2, py, pz)
    elif problem == "sulfur":
        receiver["S1"] = (px+2.17, py, pz)
    elif problem == "hydrogen":
        x, y, z = receiver["C5'"]
        receiver["H5'"] = (x+.98, y, z)
    elif problem == "two tips coincide":
        receiver["OP2"] = receiver["OP1"]
    write_motif(model, receiver=receiver)
    if problem == "partial":
        model.write_bytes(b"\n".join(line[:54]+b"  0.50"+line[60:] if line[12:16].strip() == b"OP1" else line
                                     for line in model.read_bytes().split(b"\n")))
    if problem in ("explicit metal", "linked metal"):
        if problem == "explicit metal":
            record = b"CONECT    8   88\n"
        else:
            record = b"LINK         OP1  DG A   3                  MG    MG D   1\n"
        model.write_bytes(model.read_bytes().replace(b"END\n", record+b"END\n"))
    ref_donor = DONOR.copy()
    ref_receiver = RECEIVER.copy()
    if problem == "mirrored donor":
        ref_donor["C2'"] = tuple(2*a-b for a, b in zip(DONOR["C3'"], DONOR["C2'"]))
    if problem == "different receiving hand":
        ref_receiver["O4'"] = tuple(2*a-b for a, b in zip(RECEIVER["C4'"], RECEIVER["O4'"]))
    write_motif(reference, donor=ref_donor, receiver=ref_receiver, code="TLN" if problem == "other donor" else "ATL")
    args = options(model, reference, out)
    if problem == "wrong image":
        args[args.index("--o3-image=x,y,z")] = "--o3-image=-x,-y,z"
    if problem == "same site":
        args[args.index("--o3")+1] = "A:3"
    before = model.read_bytes()
    assert main(args) == 2
    assert diagnostic in capsys.readouterr().err
    assert not out.exists()
    assert model.read_bytes() == before


def test_multi_model_reference_requires_an_explicit_model(tmp_path, capsys):
    model, reference, out = (tmp_path / name for name in ("host.pdb", "ensemble.pdb", "attempt"))
    write_motif(model)
    lines = model.read_text().splitlines()
    atoms = "\n".join(lines[1:-1])
    reference.write_text(f"{lines[0]}\nMODEL        1\n{atoms}\nENDMDL\nMODEL        2\n{atoms}\nENDMDL\nEND\n")
    args = options(model, reference, out)
    assert main(args) == 2
    assert "explicit reference model" in capsys.readouterr().err
    assert not out.exists()
    assert main([*args, "--reference-model", "2"]) == 0
    assert json.loads(capsys.readouterr().out)["reference"]["model_number"] == 2


def test_preserves_resolved_explicit_links_and_rejects_an_unmatched_image(tmp_path, capsys):
    model, reference = (tmp_path / name for name in ("host.pdb", "reference.pdb"))
    write_motif(model)
    write_motif(reference)
    rows = model.read_bytes().splitlines(True)
    donor = next(row for row in rows if row[12:16].strip() == b"O3'")
    phosphorus = next(row for row in rows if row[12:16].strip() == b"P")
    link = bytearray(b" " * 80)
    link[:6] = b"LINK  "
    link[12:27], link[42:57] = donor[12:27], phosphorus[12:27]
    link[59:65] = link[66:72] = b"  1555"
    model.write_bytes(b"".join(rows[:-1]) + link + b"\nCONECT    7    8    9   10\nEND\n")
    original = model.read_bytes()
    assert main(options(model, reference, tmp_path / "same")) == 0
    assert (tmp_path / "same" / "seed.pdb").read_bytes() == original
    model.write_bytes(original.replace(b"1555   1555", b"1555   1655"))
    assert main(options(model, reference, tmp_path / "other")) == 2
    assert "crystal-image verification" in capsys.readouterr().err
    assert not (tmp_path / "other").exists()


def test_arm_cannot_replace_a_disconnected_fixed_donor_or_reach_a_distant_sugar(tmp_path, capsys):
    model, reference = (tmp_path / name for name in ("host.pdb", "reference.pdb"))
    write_motif(reference)
    donor = DONOR.copy()
    x, y, z = donor["C3'"]
    donor["C3'"] = (x-.2, y+.4, z-.9)
    write_motif(model, donor=donor)
    assert main(options(model, reference, tmp_path / "broken")) == 2
    assert "intact C3′–O3′" in capsys.readouterr().err
    receiver = {name: (x+9, y, z) if name in {"C5'", "C4'", "C3'", "O4'"} else (x, y, z)
                for name, (x, y, z) in RECEIVER.items()}
    write_motif(model, receiver=receiver)
    assert main(options(model, reference, tmp_path / "distant")) == 2
    assert "receiving" in capsys.readouterr().err
    assert not (tmp_path / "distant").exists()
