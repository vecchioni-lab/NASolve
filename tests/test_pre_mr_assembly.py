"""Build one inspectable molecule from an explicitly chosen finite repeat placement."""
import json
from hashlib import sha256

import pytest

from nasolve.cli import main
from .test_pre_mr import work_mtz
from .test_pre_mr_placements import install_test_launcher
from .test_pre_mr_repeat import library, make_repeat

gemmi = pytest.importorskip("gemmi")


@pytest.mark.parametrize("core", [False, True])
def test_expand_repeat_replays_written_or_projected_coordinates_after_relocation(library, tmp_path, monkeypatch, core):
    descriptor = tmp_path / "repeat.json"
    assert make_repeat(library, descriptor) == 0
    repeat = json.loads(descriptor.read_bytes())
    mtz = work_mtz(tmp_path / "p3.mtz")
    reflections = gemmi.read_mtz_file(str(mtz))
    reflections.spacegroup = gemmi.find_spacegroup_by_name("P 3")
    reflections.set_cell_for_all(gemmi.UnitCell(60, 60, 90, 90, 90, 120))
    reflections.write_to_file(str(mtz))
    packet = tmp_path / "packet"
    options = ["--paired-core", "3", "4"] if core else []
    assert main(["premr", "prepare", "--parts", str(library), "--asu-repeat", str(descriptor),
                 *options, "--work-mtz", str(mtz), "--out", str(packet)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "rigid-triangle")
    assert main(["premr", "run", str(packet)]) == 0
    packet = packet.rename(tmp_path / "moved")
    library.parent.rename(tmp_path / "former-library")
    report = tmp_path / "pose.json"
    options = ["--project-arm", str(tmp_path / "projected.pdb")] if core else []
    selection = [str(packet), "--run", "1", "--rank", "2"]
    assert main(["premr", "pose", *selection, "--repeat-orbits", *options, "--out", str(report)]) == 0
    pose = json.loads(report.read_bytes())
    orbit = pose["repeat_orbits"]["by_operation"][0]
    out = tmp_path / "whole"
    args = ["premr", "expand-repeat", *selection, "--generator=" + orbit["generator"], "--out", str(out)]
    assert main(args) == 0
    summary = json.loads((out / "assembly.json").read_bytes())
    cif = out / "molecule.cif"
    assert summary["model"]["sha256"] == sha256(cif.read_bytes()).hexdigest()
    assert summary["coordinate_basis"] == pose["repeat_orbits"]["coordinate_basis"]
    assert summary["schema"] == "nasolve.pre-mr-finite-assembly/1"
    assert summary["images"] == orbit["images"]
    assert len(summary["backbone_links"]) == 29
    assert [link["distance_A"] for link in summary["crossovers"]] == pytest.approx(orbit["distances_A"], abs=1e-6)
    assert summary["terminal_phosphates_removed"] == [{"strand": "G", "position": 1, "atoms": ["OP1", "OP2", "P"]}]
    native = packet / pose["model"]["relative_path"]
    assert sha256(native.read_bytes()).hexdigest() == pose["model"]["sha256"]
    parent = gemmi.read_structure(str(tmp_path / "projected.pdb" if core else native))
    lookup = {(ch.name, residue.seqid.num): residue for ch in parent[0] for residue in ch}
    cell = gemmi.UnitCell(*pose["map_frame"]["cell"])
    doc = gemmi.cif.read_file(str(cif)).sole_block()
    assert not doc.get_mmcif_category("_cell.") and not doc.get_mmcif_category("_symmetry.")
    assert len(doc.find_values("_struct_asym.id")) == 7
    output = gemmi.read_structure(str(cif))
    sites = {(ch.name, residue.seqid.num): residue for ch in output[0] for residue in ch}
    assert len(sites) == 36
    for link in summary["backbone_links"]:
        strand, pos = link["strand"], link["after"]
        donor = sites[strand, pos]["O3'"][0].pos
        acceptor = sites[strand, pos + 1]["P"][0].pos
        assert link["distance_A"] == donor.dist(acceptor)
    for row in repeat["sites"]:
        chain, number = row["physical_sites"][0]
        placed = lookup[pose["bodies"][0]["chain_ids"][chain], number]
        for operator, (physical, pos) in zip(orbit["images"], row["physical_sites"], strict=True):
            result = sites[physical, pos]
            assert result.name == "D" + row["base"] and result.label_seq == pos
            assert {a.name for a in result} == {a.name for a in placed if pos != 1 or a.name not in ("P", "OP1", "OP2")}
            for atom in result:
                source = placed[atom.name][0]
                point = gemmi.Op(operator).apply_to_xyz(list(cell.fractionalize(source.pos)))
                assert atom.pos.dist(cell.orthogonalize(gemmi.Fractional(*point))) < 1e-5
                assert (atom.b_iso, atom.occ) == (source.b_iso, source.occ)
    before = (out / "assembly.json").read_bytes()
    review = tmp_path / "review"
    check = ["premr", "review-repeat", str(packet), str(out)]
    assert main([*check, "--out", str(review)]) == 0
    reviewed = json.loads((review / "review.json").read_bytes())
    assert reviewed["coordinate_basis"] == summary["coordinate_basis"]
    assert reviewed["projection"] == summary.get("projection")
    assert reviewed["models"][0]["sha256"] == summary["model"]["sha256"]
    assert reviewed["shape"] is None and len(reviewed["models"]) == 1
    assert main([*check, "--check", str(review)]) == 0
    assert main(args) == 2 and (out / "assembly.json").read_bytes() == before
    for operator in ("x,y,z", "-y,x-y,z+1/3", "-y+12,x-y,z"):
        invalid = tmp_path / "invalid"
        assert main(["premr", "expand-repeat", *selection, "--generator=" + operator, "--out", str(invalid)]) == 2
        assert not invalid.exists()
    assert main([*args[:-1], str(packet / "origin" / "assembly")]) == 2


def test_image_residue_preserves_anisotropy_and_refuses_missing_internal_phosphate():
    from nasolve.pre_mr_assembly import _image_residue
    from nasolve.pre_mr_parts import _required_atoms
    from nasolve.topostitch_transport import crystallographic_image

    cell = (60, 60, 90, 90, 90, 120)
    image = crystallographic_image(cell, "P 3", "-y,x-y,z")
    original = gemmi.Residue()
    original.name = "DG"
    for name in sorted(_required_atoms("G", 2)):
        atom = gemmi.Atom()
        atom.name = name
        atom.element = gemmi.Element(name[0])
        atom.pos = gemmi.Position(1, 0, 3)
        atom.occ, atom.b_iso = 0.75, 16
        atom.aniso = gemmi.SMat33f(0.04, 0.01, 0.02, 0.0, 0.0, 0.0)
        original.add_atom(atom)
    terminal, omitted = _image_residue(original, "G", "G", 1, image)
    assert omitted == ["OP1", "OP2", "P"] and all(atom.name != "P" for atom in terminal)
    atom = terminal["C1'"][0]
    assert (atom.occ, atom.b_iso) == (0.75, 16)
    # Rotating the Cartesian x-axis into (-1/2, sqrt(3)/2, 0)
    # transports its excess variance onto two diagonal terms and one covariance.
    assert list(atom.aniso.elements_pdb()) == pytest.approx([0.0175, 0.0325, 0.02, -0.012990381, 0, 0])
    with pytest.raises(ValueError, match="missing from the representative"):
        _image_residue(terminal, "G", "G", 3, image)
    assert "P" in [atom.name for atom in original]
    original["C1'"][0].altloc = "A"
    with pytest.raises(ValueError, match="Ambiguous atom"):
        _image_residue(original, "G", "G", 1, image)


def test_tied_generator_keeps_its_whole_lattice_translation():
    from nasolve.pre_mr_assembly import _selected_images

    choice = {"generator": "-y,x-y,z", "tied_generators": ["-y+1,x-y,z"]}
    images, source = _selected_images({"by_operation": [choice]}, "-y+1,x-y,z")
    assert source == choice
    assert images == ["x,y,z", "-y+1,x-y,z", "-x+y+1,-x+1,z"]
    assert gemmi.Op(images[1]).combine(gemmi.Op(images[2])).triplet() == "x,y,z"
