"""Public comparison from the operator's library, including records outside the template index."""
from hashlib import sha256
import json
from pathlib import Path

import pytest

from nasolve.cli import main
from .test_pre_mr_template_library import library


def save(root, name, value):
    raw = json.dumps(value).encode()
    (root / name).write_bytes(raw)
    return {"relative_path": name, "sha256": sha256(raw).hexdigest()}


def collection(root):
    library(root)
    def arm(name, span, overhang=2):
        return {"axis": name, "rail_nt": sum(span) + 2, "overhang_nt": overhang,
                "partition_bp": span, "paired_bp": sum(span)}
    def row(label, arms, crystals=()):
        return {"parent": None, "label": label, "arms": arms, "crystals": list(crystals),
                "molecular_symmetry": "asymmetric", "evidence": "registered"}
    identity = {"space_group":"P 1", "coordinate_sha256":"1"*64, "cell":[30, 30, 30, 90, 90, 90]}
    sr = save(root, "structure.json", {"entry":"1ABC", "sugar_sites":126, **identity})
    whole = row("a < b", [arm(x, [6,7,6]) for x in "ABC"], ["1ABC"])
    other = row("unequal", [arm("B",[5,7,6]), arm("D",[6,7,6]), arm("F",[6,7,7])])
    other["notes"] = ["Outside the template index. Check <A> & B."]
    other["historical_model"] = {"space_group":"P 1", "dna_sugars_in_asu":126}
    summary = {"schema":"nasolve.birch.arm-comparisons/1", "edition":4, "anchor":"library",
               "crystals":{"1ABC":{**identity, "source":sr}},
               "records":{"first":whole, "second":whole, "unknown":row("missing", []),
                          "partial":row("only one", [arm("Repeat",[6,7,6],None)])},
               "controls":{"outside":other}}
    ref = save(root, "arms.json", summary)
    index = json.loads((root/"index.json").read_bytes())
    index["arm_comparison"] = ref
    index_ref = save(root, "index.json", index)
    save(root, "manifest.json", {"schema":"nasolve.local-collection-manifest/1",
         "files":{r["relative_path"]:r["sha256"] for r in (ref, index_ref, sr)}})
    return ["premr", "templates", str(root), "--compare-arms"]


def test_counts_only_preserves_physical_lengths_without_claiming_a_cyclic_mapping(tmp_path, capsys):
    args = collection(tmp_path) + ["first", "outside"]
    assert main([*args, "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["scope"] == "COUNTS_ONLY" and report["selected"] is None
    assert report["source"]["measurement"]["asu_sugars"] == 126
    assert report["recipient"]["measurement"]["space_group"] == "P 1"
    assert report["recipient"]["notes"] == ["Outside the template index. Check <A> & B."]
    assert [a["delta_nt"] for a in report["mappings"][0]["arms"]] == [-1, 0, 1]
    assert all(m["strands"] is None and m["centre_cut"] is None for m in report["mappings"])
    assert main([*args, "--html"]) == 0
    html = capsys.readouterr().out
    assert "a &lt; b" in html and "a < b" not in html
    assert "<script" not in html and "https://" not in html
    assert "5 / 7 / 6" in html and "6 / 7 / 7" in html
    assert "Check &lt;A&gt; &amp; B." in html


def test_record_keys_avoid_guessing_aliases_or_repeats(tmp_path, capsys):
    args = collection(tmp_path)
    assert main([*args, "1ABC","outside"]) == 2
    error = capsys.readouterr().err
    assert "first" in error and "second" in error
    assert main([*args, "partial","unknown", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["scope"] == "LAYOUT_UNAVAILABLE"
    assert report["source"]["arms"][0]["overhang_nt"] is None
    assert report["recipient"]["arms"] == []
    assert report["mappings"] == []


@pytest.mark.parametrize("field", ["arms.json", "structure.json", "index.json"])
def test_changed_reference_refuses_before_output(tmp_path, capsys, field):
    args = collection(tmp_path)
    with (tmp_path/field).open("ab") as stream:
        stream.write(b"\n")
    assert main([*args, "first", "outside", "--json"]) == 2
    out = capsys.readouterr()
    assert out.out == "" and "digest" in out.err.lower()


def test_check_cards_verifies_the_returned_chart_without_reading_held_out_card(tmp_path, capsys):
    library(tmp_path)
    index = json.loads((tmp_path/"index.json").read_bytes())
    for row in index["templates"]:
        row["arm_comparison"] = save(tmp_path, row["name"] + "-profile.json", {})
    save(tmp_path, "index.json", index)
    (tmp_path/"target-profile.json").unlink()
    args = ["premr","templates",str(tmp_path),"--like","target","--check-cards"]
    assert main(args) == 0
    capsys.readouterr()
    (tmp_path/"right-profile.json").write_text("changed")
    assert main(args) == 2
    assert "digest" in capsys.readouterr().err.lower()


def test_chart_counts_must_be_physical_even_with_current_file_digests(tmp_path, capsys):
    args = collection(tmp_path)
    chart = json.loads((tmp_path/"arms.json").read_bytes())
    chart["controls"]["outside"]["arms"][1]["partition_bp"] = [5, 7, 6]
    index = json.loads((tmp_path/"index.json").read_bytes())
    index["arm_comparison"] = ref = save(tmp_path, "arms.json", chart)
    index_ref = save(tmp_path, "index.json", index)
    manifest = json.loads((tmp_path/"manifest.json").read_bytes())
    manifest["files"].update({r["relative_path"]:r["sha256"] for r in (index_ref, ref)})
    save(tmp_path, "manifest.json", manifest)
    assert main([*args, "first", "outside", "--html"]) == 2
    assert not capsys.readouterr().out


def test_fourth_edition_cannot_silently_drop_a_link_to_its_local_chart(tmp_path, capsys):
    args = collection(tmp_path)
    index = json.loads((tmp_path/"index.json").read_bytes())
    index.update(collection="Birch Design Library", edition=4)
    save(tmp_path, "index.json", index)
    assert main([*args[:3], "--check-cards"]) == 2
    assert "arm" in capsys.readouterr().err.lower()


def test_v4_shortlist_surfaces_arm_evidence_with_the_target_files_absent(tmp_path, capsys):
    library(tmp_path)
    index = json.loads((tmp_path/"index.json").read_bytes())
    for row in index["templates"]:
        row["arm_comparison"] = {
            "space_group":"H 3", "observed_partition_bp":[6,11,4],
            "end_angles_deg":{"3":44.1, "5":32.4, "7":29.9},
            **save(tmp_path, row["name"] + ".json", {})}
    save(tmp_path, "index.json", index)
    (tmp_path/"target"/"card.json").unlink()
    (tmp_path/"target.json").unlink()
    assert main(["premr","templates",str(tmp_path),"--like","target","--check-cards"]) == 0
    text = capsys.readouterr().out
    assert "1AAA" not in text and "23 nt" in text and "2 unpaired nt" in text
    assert "H 3" in text and "44.1°" in text and "observed 6/11/4 bp" in text
    assert "--compare-arms" in text


def test_mapped_inventory_explains_the_optional_coordinate_reader(monkeypatch):
    import sys
    from nasolve.birch_arms import _end_inventory
    monkeypatch.setitem(sys.modules, "gemmi", None)
    with pytest.raises(ValueError, match="topology"):
        _end_inventory(b"", [])


def test_drawing_start_has_an_independent_author_inventory():
    pytest.importorskip("gemmi")
    from nasolve.birch_arms import _end_inventory
    data = b"""data_example
loop_
_atom_site.auth_asym_id
_atom_site.label_asym_id
_atom_site.auth_seq_id
_atom_site.auth_comp_id
_atom_site.label_atom_id
_atom_site.occupancy
B X 98 DC OP3 1
B X 99 DC "O5'" 1
B X 99 DC P 0.5
B X 99 DC OP1 0.5
B X 99 DC OP2 0.5
B Y 99 DC OP3 1
"""
    grouped = _end_inventory(data, [["B","X","99","DC"], ["B","Y","99","DC"]])
    assert grouped[0] == {"O5'": [1.0], "P": [0.5], "OP1": [0.5], "OP2": [0.5]}
    assert grouped[1] == {"OP3": [1.0]}
    with pytest.raises(ValueError, match="site"):
        _end_inventory(data, [["B","X","1","DC"]])
    from nasolve.donor_arm_report import _notes
    end = {"source_site":["B","X","99","DC"], "deposited_occupancies":grouped[0]}
    profile = {"centre":"G","five_prime":"hydroxyl","measurement":{
        "centre_5prime_image":end, "start_images":{"G":end,"A":end,"F":{"deposited_occupancies":grouped[1]}}}}
    notes = list(_notes(profile))
    assert "B99 contains P" in notes[0] and notes[1].endswith("A1")


def test_partial_crystal_never_implies_a_bonded_threefold_orbit():
    from nasolve.birch_arms import _whole_evidence
    partial = _whole_evidence({"status":"measured duplex", "reasons":["open assembly"]}, {})
    assert partial["molecular_images"] is None and "links" not in partial
    physical = {"order":{"G":"CCC"}}
    images = ["x,y,z", "-x+y-1,-x,z", "-y,x-y+1,z"]
    assembly = {"status":"registered", "molecular_images":images, "representative":{
        "G:1":{"physical_sites":[["G",1],["G",2],["G",3]], "source_site":["B","B","99","DC"],
               "source_image":["x,y,z",[0,0,0]]}},
        "physical_links":[{"strand":"G","donor":1,"acceptor":2,"O3_P_A":3.95,"crossover":False},
                          {"strand":"G","donor":2,"acceptor":3,"O3_P_A":None,"crossover":True}]}
    observed = _whole_evidence(assembly, physical)
    assert observed["molecular_images"] == images
    assert len(observed["long_links"]) == observed["unmeasured_links"] == 1
    assembly["representative"]["G:1"]["physical_sites"][2] = ["G",1]
    with pytest.raises(ValueError, match="cover"):
        _whole_evidence(assembly, physical)


def test_long_link_screen_keeps_routine_gaps_out_of_yellow(tmp_path, monkeypatch, capsys):
    import nasolve.birch_arms as birch
    from nasolve.donor_arms import compare_arms

    observed = [{"strand": "G", "donor": i, "acceptor": i+1, "O3_P_A": d, "crossover": False}
                for i, d in enumerate([2.931, 3.117, 4.], 1)]
    def fixture(*args):
        return compare_arms({"label": "8D93", "arms": [], "measurement": {
            "long_links": observed, "longest_O3_P_A": 4., "unmeasured_links": 1}}, None)
    monkeypatch.setattr(birch, "compare_library", fixture)
    args = collection(tmp_path) + ["first", "outside"]
    assert main([*args, "--html"]) == 0
    page = capsys.readouterr().out
    assert 'class="span-routine"' in page and 'class="warn">3 mapped' not in page
    assert "3.117 Å" in page and "distances unavailable" in page
    assert main([*args, "--stitch-max", "3", "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["stitch"]["source"] == ["ROUTINE", "OVER_LIMIT", "OVER_LIMIT"]
    assert result["stitch"]["recipient"] is None
    observed[0]["O3_P_A"] = 6.5
    assert main([*args, "--html"]) == 0
    page = capsys.readouterr().out
    assert "Caution" in page and "6.500 Å" in page
    assert main([*args, "--stitch-max", "nan"]) == 2
    assert main([*args[:-3], "--stitch-max", "6.5"]) == 2


@pytest.mark.parametrize("kind", ["html", "json"])
def test_birch_report_saves_same_bytes_and_preserves_earlier_output(tmp_path, capsys, kind):
    args = [*collection(tmp_path), "first", "outside", "--" + kind]
    assert main(args) == 0
    expected = capsys.readouterr().out.encode("utf-8")
    page = tmp_path / ("Arm comparison." + kind)
    assert main([*args, "--out", str(page)]) == 0
    assert str(page) in capsys.readouterr().out
    assert page.read_bytes() == expected
    assert main([*args, "--out", str(page)]) == 2
    assert "already exists" in capsys.readouterr().err
    alias = tmp_path / "alias"
    alias.symlink_to(page)
    assert main([*args, "--out", str(alias)]) == 2
    assert alias.is_symlink() and page.read_bytes() == expected
    bad = tmp_path / "bad"
    assert main([*args[:-1], "--out", str(bad)]) == 2
    assert main([*args[:-1], "--json", "--html", "--out", str(bad)]) == 2
    assert not bad.exists()


def test_unlisted_motif_offers_comparison_without_nomination(tmp_path, capsys):
    library(tmp_path)
    index = json.loads((tmp_path / "index.json").read_bytes())
    for row in index["templates"]:
        row["arm_comparison"] = save(tmp_path, row["name"] + "-profile.json", {})
    index.update(collection="Birch Design Library", edition=4)
    save(tmp_path, "index.json", index)
    assert main(["premr", "templates", str(tmp_path), "--like", "unlisted"]) == 2
    assert "--compare-arms" in capsys.readouterr().err
