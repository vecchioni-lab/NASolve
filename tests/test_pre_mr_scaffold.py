"""Registered, continuously measured strands used as unplaced molecular-replacement models."""
import gzip
import json
from hashlib import sha256
from types import SimpleNamespace

import pytest

from nasolve.cli import main
from .test_phosphate_duplex import FRAMES
from .test_pre_mr import work_mtz

gemmi = pytest.importorskip("gemmi")


def inputs(root, *, skip=None, alternate=False, mirror=False, broken=False, target="TCC"):
    """Give the source different label and author coordinates, using an existing D-DNA frame."""
    fields = ("group_PDB id type_symbol label_atom_id label_alt_id label_comp_id label_asym_id "
              "label_entity_id label_seq_id Cartn_x Cartn_y Cartn_z occupancy B_iso_or_equiv "
              "auth_asym_id auth_seq_id pdbx_PDB_model_num").split()
    rows = ["data_test", "loop_", "_struct_asym.id", "_struct_asym.entity_id", "SEG 1", "loop_",
            "_entity_poly_seq.entity_id", "_entity_poly_seq.num", "_entity_poly_seq.mon_id",
            "1 4 DT", "1 5 DC", "1 6 DC", "loop_", *["_atom_site." + key for key in fields]]
    serial = 0
    for line in (FRAMES / "C_G.pdb").read_text().splitlines():
        if line[:6] != "ATOM  " or line[21] != "A" or not 11 <= int(line[22:26]) <= 13:
            continue
        num = int(line[22:26]) - 7
        atom = line[12:16].strip()
        if skip in (num, (num, atom)) or line[76:78].strip() in ("H", "D"):
            continue
        x, y, z = (float(line[i:i+8]) for i in (30, 38, 46))
        if mirror:
            y = -y
        if broken and num == 6:
            x += 8
        serial += 1
        alt = "A" if alternate and (num, atom) == (5, "O3'") else "."
        rows.append(f'ATOM {serial} {atom[0]} "{atom}" {alt} {line[17:20].strip()} SEG 1 {num} '
                    f'{x:.3f} {y:.3f} {z:.3f} 1.0 20.0 Z {num+100} 1')
    template = root / "input.cif"
    template.write_text("\n".join(rows) + "\n")
    seq = root / "target.txt"
    seq.write_text(f"Q = {target}\n")
    return seq, template


def build(seq, template, out, span="Q=SEG:4-6"):
    return ["premr", "scaffold", "--target-sequences", str(seq), "--template", str(template),
            "--span", span, "--five-prime", "hydroxyl", "--out", str(out)]


def test_trim_preserves_measured_atoms_ends_and_relocates_into_phaser(tmp_path):
    base = tmp_path / "source"
    base.mkdir()
    seq, cif = inputs(base)
    root = base / "library"
    assert main(build(seq, cif, root)) == 0
    record = json.loads((root / "scaffold.json").read_bytes())
    assert record["checks"]["residues"] == 3
    assert record["checks"]["internal_links"] == 2
    assert record["checks"]["max_retained_shift_A"] == 0
    assert not record["substitutions"] and record["coot_version"] is None
    assert record["strands"]["Q"]["source_first"] == 4
    assert record["strands"]["Q"]["discarded_5prime_atoms"] == ["OP1", "OP2", "P"]
    assert gzip.decompress((root / "template.cif.gz").read_bytes()) == cif.read_bytes()
    rows = [r for r in (root / "model.pdb").read_text().splitlines() if r.startswith("ATOM")]
    assert all(r[21] == "Q" for r in rows)
    assert {r[12:16].strip() for r in rows if int(r[22:26]) == 1}.isdisjoint({"P", "OP1", "OP2", "OP3"})
    assert {r[12:16].strip() for r in rows if int(r[22:26]) == 2} >= {"P", "OP1", "OP2"}
    moved = tmp_path / "moved-library"
    root.rename(moved)
    obs = work_mtz(tmp_path / "work.mtz")
    packet = tmp_path / "search"
    assert main(["premr", "prepare", "--scaffold", str(moved), "--work-mtz", str(obs),
                 "--out", str(packet)]) == 0
    dest = tmp_path / "moved-search"
    packet.rename(dest)
    moved.rename(tmp_path / "old-library-gone")
    base.rename(tmp_path / "old-source-gone")
    assert main(["premr", "verify", str(dest)]) == 0
    # Changing a retained atom and its outer hashes must still fail the measured readback.
    model = dest / "inputs/body_001.pdb"
    lines = model.read_text().splitlines()
    idx = next(i for i, row in enumerate(lines) if row.startswith("ATOM") and row[12:16].strip() == "C5'")
    lines[idx] = lines[idx][:30] + f"{float(lines[idx][30:38])+0.10:8.3f}" + lines[idx][38:]
    model.write_text("\n".join(lines) + "\n")
    new_hash = sha256(model.read_bytes()).hexdigest()
    source = dest / "origin/scaffold.json"
    rec = json.loads(source.read_bytes())
    rec["model_sha256"] = new_hash
    source.write_text(json.dumps(rec))
    manifest = dest / "setup.json"
    outer = json.loads(manifest.read_bytes())
    outer["bodies"][0]["model"]["sha256"] = outer["scaffold_source"]["model_sha256"] = new_hash
    src_hash = sha256(source.read_bytes()).hexdigest()
    outer["sources"]["scaffold.json"]["sha256"] = outer["scaffold_source"]["manifest_sha256"] = src_hash
    manifest.write_text(json.dumps(outer))
    assert main(["premr", "verify", str(dest)]) == 2


@pytest.mark.parametrize(("options", "snippet"), [
    ({"skip": 5}, "unmeasured"),
    ({"skip": (5, "OP2")}, "atom inventory"),
    ({"alternate": True}, "conformer"),
    ({"mirror": True}, "sugar hand"),
    ({"broken": True}, "O3′"),
])
def test_missing_or_unsuitable_measured_material_is_held(tmp_path, capsys, options, snippet):
    seq, cif = inputs(tmp_path, **options)
    dest = tmp_path / "build"
    assert main(build(seq, cif, dest)) == 2
    assert snippet in capsys.readouterr().err
    assert not (dest / "scaffold.json").exists()


def test_span_covers_the_whole_physical_strand_and_uses_label_ids(tmp_path, capsys):
    seq, cif = inputs(tmp_path)
    dest = tmp_path / "wrong"
    assert main(build(seq, cif, dest, "Q=SEG:4-5")) == 2
    assert "length" in capsys.readouterr().err
    assert main(build(seq, cif, dest, "Q=Z:104-106")) == 2
    assert "unmeasured" in capsys.readouterr().err
    assert not (dest / "scaffold.json").exists()


def test_a_substituted_base_is_checked_at_its_sugar(tmp_path, monkeypatch):
    from nasolve import pre_mr_scaffold

    seq, cif = inputs(tmp_path, target="CCC")
    def changed_site(seed, actions, dictionaries, output, **kwargs):
        assert [(a.site, a.before, a.after) for a in actions] == [("Q:1", "DT", "DC")]
        lines = []
        for row in seed.read_text().splitlines():
            if row.startswith("ATOM  ") and int(row[22:26]) == 1:
                name = row[12:16].strip()
                if name == "C7":
                    continue
                if name == "O4":
                    row = row[:12] + " N4 " + row[16:76] + " N"
                if name == "N1":
                    row = row[:30] + f"{float(row[30:38])+0.4:8.3f}" + row[38:]
                row = row[:17] + " DC" + row[20:]
            lines.append(row)
        output.write_text("\n".join(lines) + "\n")
    monkeypatch.setattr(pre_mr_scaffold, "discover_coot",
                        lambda settings: SimpleNamespace(executable=tmp_path/"coot", version="test"))
    monkeypatch.setattr(pre_mr_scaffold, "construct_postmr_model", changed_site)
    root = tmp_path / "scaffold"
    assert main(build(seq, cif, root)) == 0
    record = json.loads((root / "scaffold.json").read_bytes())
    site, = record["checks"]["substituted_base_attachments"]
    assert site["site"] == "Q:1" and site["bond"] == "C1'-N1" and site["outside_reference"]
    assert len(site["reference_A"]) == 2
    assert pre_mr_scaffold.verify_scaffold(root/"scaffold.json", root/"target.txt",
                                            root/"template.cif.gz", root/"model.pdb")
    site["outside_reference"] = False
    (root/"scaffold.json").write_text(json.dumps(record))
    with pytest.raises(ValueError, match="atom checks"):
        pre_mr_scaffold.verify_scaffold(root/"scaffold.json", root/"target.txt",
                                        root/"template.cif.gz", root/"model.pdb")


def test_unreadable_template_is_an_input_error(tmp_path, capsys):
    seq, cif = inputs(tmp_path)
    cif.write_bytes(gzip.compress(cif.read_bytes())[:-8])
    assert main(build(seq, cif, tmp_path/"bad")) == 2
    assert "compressed" in capsys.readouterr().err.lower()
    _, cif = inputs(tmp_path)
    cif.write_text(cif.read_text().replace("_entity_poly_seq.num", "_entity_poly_seq.other"))
    assert main(build(seq, cif, tmp_path/"bad")) == 2
    assert "_entity_poly_seq" in capsys.readouterr().err


def test_one_coordinate_block_can_travel_with_component_dictionaries(tmp_path, capsys):
    seq, cif = inputs(tmp_path)
    original = cif.read_text()
    cif.write_text(original + "\ndata_component\n_chem_comp.id DC\n")
    assert main(build(seq, cif, tmp_path/"with-component")) == 0
    cif.write_text(original + "\n" + original.replace("data_test", "data_second"))
    assert main(build(seq, cif, tmp_path/"ambiguous")) == 2
    assert "coordinate block" in capsys.readouterr().err
