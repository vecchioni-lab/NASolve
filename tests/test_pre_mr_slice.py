"""A triangle search cut must preserve physical ends, chemical protection and a common coordinate frame."""
import json

import pytest

from nasolve.cli import main
from nasolve.pre_mr_parts import build_parts
from .test_pre_mr_repeat import library


@pytest.fixture
def shared(library, tmp_path):
    record = json.loads((library / "parts.json").read_bytes())
    lines = []
    for body in record["bodies"]:
        physical = {model: strand for strand, model in body["chain_ids"].items()}
        for row in (library / body["model"]["relative_path"]).read_text().splitlines():
            if row.startswith("ATOM  "):
                c, n = physical[row[21]], int(row[22:26])
                xyz = f"{1.6 * n:8.3f}{float(ord(c)-65):8.3f}{0.:8.3f}"
                lines.append(row[:21] + c + row[22:30] + xyz + row[54:])
    parent = tmp_path / "parent.pdb"
    parent.write_text("\n".join(sorted(lines, key=lambda row: (row[21],int(row[22:26])))) + "\nEND\n")
    dest = tmp_path / "common"
    build_parts(library / "target.txt", library / "layout.json", dest, parent=parent,
                strand_copies=[f"{c}={c}" for c in "ABCDEFG"])
    return dest


def command(src, out, *args):
    return main(["premr", "slice", "--parts", str(src), "--centre", "G", "--body", "body_001",
                 "--out", str(out), *args])


def read(out):
    return json.loads((out / "slice.json").read_bytes())


def test_default_keeps_a_duplex_and_independent_bodies_cannot_supply_a_junction(library, tmp_path):
    dest = tmp_path/"first"
    assert command(library, dest) == 0
    record = read(dest)
    assert record["mode"] == "intact_duplex"
    assert record["coverage"]["representative_sites"] == 12
    assert record["coverage"]["physical_sites"] == 36
    assert record["coverage"]["physical_links"] == 29
    assert record["ends"]["G"] == ["G:1", "G:6"]
    assert len(record["design_crossovers"]) == 5
    assert (dest / "nasolve.txt").is_file()
    fallback = tmp_path/"fallback"
    assert command(library, fallback, "--junction", "auto") == 0
    assert read(fallback)["mode"] == "intact_duplex"
    assert "common" in read(fallback)["decision"].lower()
    assert not (tmp_path/"explicit").exists()
    assert command(library, tmp_path/"explicit", "--junction", "A:2", "--after-slot", "3") == 2
    assert not (tmp_path/"explicit").exists()


def test_safe_slice_records_physical_routes_and_rejects_either_strand_and_whole_helix(shared,tmp_path):
    dest=tmp_path/"across"
    assert command(shared,dest,"--junction","A:2","--after-slot","3")==0
    row=read(dest)
    assert row["mode"]=="junction_slice" and row["cut_after_slot"]==3
    assert row["coverage"]["representative_sites"]==12
    assert len({tuple(s["model_site"].split(":")) for s in row["representatives"]})==12
    assert any(e["from"]=="A:2" and e["to"]=="A:3" and e["image_step"]==0 for e in row["design_crossovers"])
    assert all(e["to"]!="G:1" for e in row["seams"])
    # The protection test must examine every physical copy, including mates.
    sites={s for seam in row["seams"] for s in seam["flanks_and_mates"]}
    for i,site in enumerate(sorted(sites)):
        candidate=tmp_path/f"blocked-{i}"
        assert command(shared,candidate,"--junction","A:2","--after-slot","3","--protect-site",site)==2
        assert not candidate.exists()
    keep=tmp_path/"metal"
    assert command(shared,keep,"--junction","auto","--keep-duplex","D")==0
    assert read(keep)["mode"]=="intact_duplex"
    assert read(keep)["protected_duplexes"]==["D"]
    assert command(shared,tmp_path/"unknown","--keep-duplex","K")==2


def test_card_protection_checks_sequence_and_survives_relocation(shared,tmp_path):
    src=tmp_path/"physical.txt"
    target=(shared/"target.txt").read_text()
    src.write_text("[automr]\nmode = nonstandard\n[sequences]\n"+target+"\n[mutations]\nD:3 = ATL\n")
    first=tmp_path/"one"
    assert command(shared,first,"--junction","auto","--mutation-card",str(src))==0
    report=read(first)
    assert report["protected_sites"]["D:3"]==["mutation ATL"]
    assert all("D:3" not in s["flanks_and_mates"] for s in report["seams"]) or report["mode"]=="intact_duplex"
    moved = shared.rename(tmp_path/"renamed-library")
    src=src.rename(tmp_path/"renamed-card")
    second=tmp_path/"two"
    assert command(moved,second,"--junction","auto","--mutation-card",str(src))==0
    for name in ("slice.json","model.pdb","nasolve.txt"):
        assert (first/name).read_bytes()==(second/name).read_bytes()
    assert command(moved,first,"--junction","auto")==2
    assert read(first)==report
    src.write_text(src.read_text().replace("B = ACTCGA","B = TCTCGA"))
    assert command(moved,tmp_path/"mismatch","--mutation-card",str(src))==2
    assert command(moved,tmp_path/"outside","--protect-site","G:7")==2


def test_sulfur_card_protects_both_declared_neighbours_and_binds_files(shared, tmp_path):
    from .test_phosphorothioate_recipe import recipe_card

    dataset, recipe, _ = recipe_card(tmp_path)
    card = dataset / "nasolve.txt"
    out = tmp_path / "sulfur"
    assert command(shared, out, "--mutation-card", str(card)) == 0
    record = read(out)
    assert set(record["protected_sites"]) == {"D:3", "D:4", "D:5"}
    assert len(record["phosphorothioate_manifest_sha256"]) == 64
    recipe.write_bytes(recipe.read_bytes() + b"\n")
    newer = tmp_path / "rebound"
    assert command(shared, newer, "--mutation-card", str(card)) == 0
    assert read(newer)["phosphorothioate_manifest_sha256"] != record["phosphorothioate_manifest_sha256"]


def test_mirror_card_cannot_authorize_canonical_d_dna_search_geometry(shared, tmp_path):
    card = tmp_path / "left-handed.txt"
    card.write_text("[automr]\nmode = nonstandard\nmirror = true\n")
    assert command(shared, tmp_path / "slice", "--mutation-card", str(card)) == 2
    assert not (tmp_path / "slice").exists()
