"""A fixed-site assignment is a hypothesis about strands, not a coordinate transformation."""
import hashlib
import json

import pytest

gemmi = pytest.importorskip("gemmi")
pytest.importorskip("numpy")

from nasolve.fixed_track_register import main, preview_register
from .test_fixed_track_register import triangle
from . import test_fixed_track_seed as seed
from .test_fixed_track_junctions import _with_sticky_tips


def _report(paths, start=1, **kwargs):
    from nasolve.register_cyclic import compare_cyclic

    result = compare_cyclic(*paths, centre_start=start, **kwargs)
    assert result["schema"] == "nasolve.register-cyclic/1"
    assert result["selected"] is None and result["coordinate_changes"] is False
    assert [row["degrees"] for row in result["candidates"]] == [0, 120, 240]
    return result


def _tips(tmp_path, monkeypatch, **options):
    monkeypatch.setattr(seed, "triangle", lambda p, **kw: _with_sticky_tips(p, **options, **kw))
    return seed.complete_triangle(tmp_path, as_cif=True)


def _digest(root):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in root.iterdir() if p.is_file()}


def test_cli_keeps_every_site_and_reproduces_individual_previews(tmp_path, capsys):
    paths = triangle(tmp_path)
    before = _digest(tmp_path)
    args = [*map(str, paths), "--centre-start", "1", "--cyclic"]
    assert main([*args, "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result == _report(paths)
    assert result["parent"]["sites"] == 24
    assert result["parent"]["paired_slots"] == 12
    for i, row in enumerate(result["candidates"]):
        old = preview_register(*paths, centre_start=1, rod_shift=i)
        assert row["preview"] == old
        assert row["retained_pairs"] == 12
        assert row["junctions"]["crossover_count"] == 5
        assert row["arm_mapping"][0]["physical_rod"] == "BDF"[i]
        assert len({tuple(s["model"]) for s in old["sites"]}) == 24
        assert len(old["directed_edges"]) == 17
        assert len(old["removed_edges"]) == len(old["new_edges"])
        assert row["sticky_ends"]["status"] == "INCOMPLETE_END_FRAMES"
    assert main(args) == 0
    report = capsys.readouterr().out
    assert all(str(i)+"°" in report for i in (0, 120, 240))
    assert _digest(tmp_path) == before


def test_rotation_distinguishes_true_centre_cut_from_a_repeated_label(tmp_path):
    paths = triangle(tmp_path, symmetric=True, centre_start=5)
    result = _report(paths, 5)
    exact = result["candidates"][1]
    assert exact["status"] == "SAME_MATERIAL"
    assert exact["preview"]["changed_bases"] == 0
    assert exact["preview"]["same_material_on_fixed_sites"]
    assert exact["material_sha256"] == result["parent"]["material_sha256"]
    assert [r["status"] for r in result["candidates"][::2]] == ["REVIEW_CENTRE_CUT"] * 2
    assert len({r["material_sha256"] for r in result["candidates"]}) == 3
    assert len({r["centre_closed_sha256"] for r in result["candidates"]}) == 1
    assert result["equivalence"]["physical_material"] == [[0], [120], [240]]
    assert result["equivalence"]["ignoring_centre_cut"] == [[0, 120, 240]]
    assert all(len(r["preview"]["new_edges"]) == 1 for r in result["candidates"][::2])
    assert len(exact["bridge_geometry"]) == len(exact["preview"]["directed_edges"])
    assert exact["cut_geometry"]["O3_P_O5_degrees"] is None
    for shifted in result["candidates"][::2]:
        added = [r for r in shifted["bridge_geometry"] if not r["conserved"]]
        assert len(added) == 1
        assert added[0]["O3_P_O5_degrees"] is None
        assert shifted["cut_geometry"]["raw_O3_to_existing_P_A"] is not None


def test_protection_uses_the_original_drawing_and_includes_incident_edges(tmp_path, capsys):
    paths = triangle(tmp_path, symmetric=True, centre_start=5)
    args = [*map(str, paths), "--centre-start", "5", "--cyclic"]
    assert main([*args, "--protect", "G:1", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)["candidates"]
    assert rows[0]["status"] == "PROTECTED_CONFLICT"
    assert "predecessor" in rows[0]["protected_conflicts"][0]["changes"]
    assert rows[1]["status"] == "PROTECTED_CONFLICT"
    assert "assignment" in rows[1]["protected_conflicts"][0]["changes"]
    assert main([*args, "--protect", "G:99"]) == 2
    assert main([*args, "--protect", "nonsense"]) == 2
    assert main([*args[:-1], "--rod-shift", "0", "--protect", "G:1"]) == 2


def test_unavailable_slots_identify_all_holes_and_spare_sites_on_both_rails(tmp_path, monkeypatch):
    paths = _tips(tmp_path, monkeypatch, unequal=True)
    report = _report(paths)
    assert report["equivalence"]["physical_material"] == [[0]]
    baseline, left, right = report["candidates"]
    assert baseline["status"] == "SAME_MATERIAL"
    for row in (left, right):
        assert row["status"] == "UNAVAILABLE_FIXED_SLOTS"
        assert len(row["missing_slots"]) == len(row["unused_sites"]) == 2
        assert {item["required_reference_track"][1] for item in row["missing_slots"]} == {"A", "B"}
        assert "preview" not in row and "material_sha256" not in row
        assert row["arm_mapping"][0]["required_counts"] == {"A": 9, "B": 9}
        assert row["arm_mapping"][0]["available_counts"] == {"A": 8, "B": 8}
        assert row["minimum_sites_to_reassign_between_rails"] == 2
        assert sum(a["paired_sites_needed"] for a in row["arm_mapping"]) == 19


def test_named_mates_keep_reciprocal_and_both_apertures_without_selecting(tmp_path, monkeypatch):
    paths = _tips(tmp_path, monkeypatch)
    original = _digest(tmp_path)
    rows = _report(paths)["candidates"]
    for row in rows:
        ends = row["sticky_ends"]
        assert ends["status"] == "AMBIGUOUS_PARTNERS"
        assert len(ends["pairs"]) == 21  # all six palindromic AT tips, including self candidates
        for edge in ends["pairs"]:
            assert len(edge["named_contacts"]) == len(edge["image"]["distances_A"]) == 4
            assert gemmi.Op(edge["image"]["operator"]).inverse().triplet() == edge["image"]["reciprocal"]
            assert len(edge["openings"]) == 2
            assert all(z["O3_O5_A"] > 0 for z in edge["openings"])
            assert edge["openings"][1]["operator"] == edge["image"]["reciprocal"]
        assert all("chosen" not in edge for edge in ends["pairs"])
    assert _digest(tmp_path) == original


def test_changed_tips_keep_reciprocal_parent_apertures_but_no_invented_bonds(tmp_path, monkeypatch):
    def varied_tips(folder, **options):
        model, ledger, order = _with_sticky_tips(folder, **options)
        original = gemmi.read_structure(str(model))
        details = json.loads(ledger.read_text())
        for i, tip in enumerate(("TT", "GT", "AC", "GG", "CC", "AA")):
            c = "ABCDEF"[i]
            for residue, letter in zip(original[0][i], tip):
                residue.name = "D" + letter
            details["drawing_sequences"][c] = tip + details["drawing_sequences"][c][2:]
        order.write_text("".join(f">{c}\n{seq}\n" for c, seq in details["drawing_sequences"].items()))
        original.make_mmcif_document().write_file(str(model))
        details["model_sha256"] = hashlib.sha256(model.read_bytes()).hexdigest()
        ledger.write_text(json.dumps(details))
        return model, ledger, order

    monkeypatch.setattr(seed, "triangle", varied_tips)
    paths = seed.complete_triangle(tmp_path, as_cif=True)
    original, plus, minus = _report(paths)["candidates"]
    e = original["sticky_ends"]
    assert e["status"] == "MEASURED_PARENT_ATOMS"
    faces = {tuple(row["ends"]): row for row in e["pairs"]}
    assert set(faces) == {("A", "F"), ("B", "C"), ("D", "E")}
    for rotation in (plus, minus):
        tips = rotation["sticky_ends"]
        assert tips["status"] == "RESEQUENCE_BEFORE_CONTACTS"
        assert rotation["minimum_sites_to_reassign_between_rails"] == 0
        for row in tips["pairs"]:
            assert row["status"] == "RESEQUENCE_BEFORE_CONTACTS"
            assert "image" not in row and "openings" not in row
            old = row["parent_apertures"]
            first, second = old["source_ends"]
            parent = faces[tuple(sorted((first, second)))]
            forward = parent["openings"] if first < second else parent["openings"][::-1]
            assert old["openings"] == forward
            assert old["openings"][0]["ends"] == [first, second]
            assert "distances_A" not in old
    assert plus["sticky_ends"]["pairs"][0]["parent_apertures"]["source_ends"] == ["C", "B"]


def test_symmetry_expansion_does_not_supply_an_independent_mate(tmp_path, monkeypatch):
    paths = _tips(tmp_path, monkeypatch)
    model, ledger, _ = paths
    structure = gemmi.read_structure(str(model))
    a, b = (structure[0][i][0].find_atom("C1'", "*") for i in range(2))
    offset = structure.cell.orthogonalize(gemmi.Fractional(0, -1, 0))
    b.pos = a.pos + offset
    structure.make_mmcif_document().write_file(str(model))
    changes = dict(json.loads(ledger.read_text()), model_sha256=hashlib.sha256(model.read_bytes()).hexdigest())
    ledger.write_text(json.dumps(changes))
    result = _report(paths)
    assert result["frame"]["status"] == "REVIEW_REPEATED_SITES"
    for row in result["candidates"]:
        assert all("image" not in pair and "parent_apertures" not in pair for pair in row["sticky_ends"]["pairs"])


def test_review_labels_distinguish_changed_crossovers_and_optional_locks(tmp_path, capsys):
    paths = triangle(tmp_path)
    args = [*map(str, paths), "--centre-start", "1", "--cyclic", "--protect", "A:1"]
    assert main(args) == 0
    text = capsys.readouterr().out
    for candidate in _report(paths, protect=["A:1"])["candidates"]:
        j = candidate["junctions"]
        assert f"{j['crossover_count']} strand crossings" in text
        assert f"{j['added']} at new sites" in text
    assert "three junctions" not in text.lower()
    assert "Explicit site locks" in text
    assert main([*args, "--html"]) == 0
    page = capsys.readouterr().out
    assert 'id="crossingList"' in page and "strand crossings" in page
    assert "Explicit site locks" in page and "Protected conflicts at" not in page


def test_group_only_two_reciprocal_strand_crossings_per_arm_pair():
    from nasolve.register_cyclic import _junction_display

    sites, edges = [], []
    for i, arms in enumerate(("FB", "BD", "DF", "BF", "FD", "DB")):
        pair = [[arm, i] for arm in arms]
        sites.extend({"model": site, "old_track": [site[0], "A", i]} for site in pair)
        edges.append({"model_sites": pair, "crossover": True, "conserved": "B" not in arms})
    data = {"sites": sites, "directed_edges": edges}
    display = _junction_display(data)
    assert display["groups"] == {"B–D": [1, 5], "B–F": [0, 3], "D–F": [2, 4]}
    assert "D–F stays" in display["text"] and "two move" in display["text"]
    edges[4]["conserved"] = False
    assert "one strand crossing moves" in _junction_display(data)["text"]
    edges[4]["model_sites"].reverse()
    assert not _junction_display(data)["groups"]  # Six links alone cannot prove three junctions.


def test_viewer_marks_both_endpoints_with_fills_and_directed_locators(tmp_path, capsys):
    paths = triangle(tmp_path)
    assert main([*map(str, paths), "--centre-start", "1", "--cyclic", "--html"]) == 0
    page = capsys.readouterr().out
    for selector, token in (".base.upstream", "--from-site"), (".base[aria-pressed=true]", "--to-site"):
        assert selector + "{background:var(" + token + ")" in page
    assert 'id="locators"' in page
    assert 'locate(upstream,"From"' in page and 'locate(s,upstream?"To":"Selected"' in page
    assert 'inline:"center"' in page


def test_offline_html_preserves_all_roles_and_escapes_source_names(tmp_path, capsys, monkeypatch):
    paths = list(_tips(tmp_path, monkeypatch, unequal=True))
    paths[1] = paths[1].rename(tmp_path / "ledger <remote> & test.json")
    before = _digest(tmp_path)
    args = [*map(str, paths), "--centre-start", "1"]
    assert main([*args, "--cyclic", "--protect", "A:1", "--html"]) == 0
    page = capsys.readouterr().out
    assert page.startswith("<!doctype html>") and page.endswith("</html>\n")
    assert "<remote>" not in page and str(tmp_path) not in page
    assert "default-src 'none'" in page and "innerHTML" not in page
    payload = page.split('<script id="comparison" type="application/json">')[1].split("</script>")[0]
    saved = json.loads(payload)
    assert saved["sources"]["ledger"]["file_name"] == paths[1].name
    assert saved["protected_drawing_sites"] == [["A", 1]]
    assert [r["degrees"] for r in saved["candidates"]] == [0, 120, 240]
    assert [len(r.get("missing_slots", [])) for r in saved["candidates"]] == [0, 2, 2]
    assert saved["candidates"][0]["preview"]["sites"][0]["model"]
    assert "C1_A" not in payload and "bridge_geometry" not in payload
    assert main([*args, "--rod-shift", "0", "--html"]) == 2
    with pytest.raises(SystemExit) as exc:
        main([*args, "--cyclic", "--html", "--json"])
    assert exc.value.code == 2
    assert _digest(tmp_path) == before


def test_relocated_inputs_and_parent_checksum(tmp_path):
    base = tmp_path/"one"
    base.mkdir()
    paths = triangle(base, as_cif=True, terminal_phosphate=True)
    result = _report(paths)
    assert any(r["preview"]["removed_phosphate_sites"] for r in result["candidates"][1:])
    moved = base.rename(tmp_path/"two")
    paths = [moved/p.name for p in paths]
    assert _report(paths) == result
    assert str(base) not in json.dumps(result)
    paths[0].write_bytes(paths[0].read_bytes() + b"\n")
    with pytest.raises(ValueError, match="SHA-256"):
        _report(paths)


@pytest.mark.parametrize("option,extension", [("--json", "json"), ("--html", "html")])
def test_cyclic_report_saves_exact_stdout_once_with_protected_sites(tmp_path, capsys, option, extension):
    paths = triangle(tmp_path)
    target = tmp_path / f"Mira's view.{extension}"
    args = [*map(str, paths), "--centre-start", "1", "--cyclic", "--protect", "A:1", option]
    assert main(args) == 0
    printed = capsys.readouterr().out
    assert main([*args, "--out", str(target)]) == 0
    assert str(target) in capsys.readouterr().out
    assert target.read_bytes() == printed.encode("utf-8")
    before = _digest(tmp_path)
    assert main([*args, "--out", str(target)]) == 2
    assert "already exists" in capsys.readouterr().err
    assert main([*args, "--out", str(paths[0])]) == 2
    assert _digest(tmp_path) == before


def test_register_report_does_not_publish_an_unrequested_format(tmp_path, capsys):
    args = [*map(str, triangle(tmp_path)), "--centre-start", "1"]
    out = tmp_path / "absent"
    assert main([*args, "--cyclic", "--out", str(out)]) == 2
    assert "--json" in capsys.readouterr().err
    assert main([*args, "--rod-shift", "1", "--html", "--out", str(out)]) == 2
    assert not out.exists()
