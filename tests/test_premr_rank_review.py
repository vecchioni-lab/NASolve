"""Packing decisions on placement results are bound to the original working search."""
import json
import shlex
import shutil
import sys
from types import SimpleNamespace

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from .test_premr_campaign import prepared, launch
from .test_pre_mr_placements import install_test_launcher


def test_campaign_inspection_retains_numbered_search_and_replays_after_move(tmp_path, monkeypatch, capsys):
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "single")
    out = tmp_path / "first"
    assert launch(batch, out, "--dataset", "second") == 0
    run = out / "cases/second/duplexes/searches/run_001"
    before = file_sha256(run / "result.json")
    capsys.readouterr()
    assert main(["campaign", "premr", str(out), "--max-new-searches", "0", "--review-ranks", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    item, = report["rank_reviews"]
    assert item["case"] == "second" and item["role"] == "duplexes" and item["rank"] == 1
    assert item["cyclic_review"]["status"] == "UNASSESSED" and item["cyclic_review"]["reason"]
    assert not (out / "rank-reviews/cyclic-v1").exists()
    receipt = out / item["receipt"]
    proof = json.loads(receipt.read_bytes())
    assert proof["source"]["numbered_result_sha256"] == before
    assert proof["selected_rank"] is None and not proof["diffraction_recomputed"]
    assert not (run.parent / "run_002").exists()
    assert (run / "result.json").is_file() and file_sha256(run / "result.json") == before
    moved = out.rename(tmp_path / "moved")
    shutil.rmtree(batch)
    assert main(["campaign","premr",str(moved),"--max-new-searches","0","--review-ranks","--json"]) == 0
    assert json.loads(capsys.readouterr().out)["rank_reviews"] == report["rank_reviews"]
    (moved / item["receipt"]).write_text("{}")
    assert main(["campaign","premr",str(moved),"--max-new-searches","0","--review-ranks"]) == 2


@pytest.fixture
def placed_triangle(tmp_path, monkeypatch):
    """A complete synthetic rank, with a real drawing, order and doctor construction."""
    from nasolve import premr_campaign, premr_rank_review
    from nasolve.campaign_records import artifact, write_record
    from .test_drawn_register_constructor import inputs

    root = tmp_path / "placements"
    primary = root / "cases/a/duplexes"
    primary.mkdir(parents=True)
    model, drawing, target, _, _ = inputs(primary, source=3, target=3)
    native = root / "cases/a/whole"
    run = native / "searches/run_001"
    run.mkdir(parents=True)
    model.rename(run / "placed.cif")
    setup = {"target": artifact(primary, target.name),
             "sources": {name: artifact(primary, (drawing.parent / name).relative_to(primary).as_posix())
                         for name in ("drawing.json", "layout.json")}}
    write_record(primary / "setup.json", setup)
    rank = {"rank": 1, "action": "INSPECT_COMPLETE_RANK", "model": artifact(native, "searches/run_001/placed.cif")}
    result = write_record(run / "result.json", {"ranks": [rank]})
    state = {"status": "PLACEMENTS_RECORDED", "result": result, "native_packet": "cases/a/whole", "run": 1}
    write_record(root / "plan.json", {"schema": "nasolve.premr-campaign/1"})
    monkeypatch.setattr(premr_campaign, "_execute_prepared", lambda *_: {"datasets": {"a": {"whole": state}}})
    monkeypatch.setattr(premr_rank_review, "verify_search", lambda path: json.loads((path / "setup.json").read_bytes()))
    return root


def _review(root, *options):
    return main(["campaign", "premr", str(root), "--review-ranks", "--max-new-searches", "0", *options])


def _compare(model, ledger, target, *, centre_start, model_number):
    assert model.name == "placed.cif" and target.name == "order.txt"
    assert json.loads(ledger.read_bytes())["model_sha256"] == file_sha256(model)
    assert (centre_start, model_number) == (3, 1)
    return {"schema": "nasolve.register-cyclic/1", "coordinate_changes": False, "selected": None,
            "candidates": [{"degrees": d, "status": "IDENTITY" if d == 0 else "REVIEW"} for d in (0, 120, 240)]}


def test_historical_identity_adds_only_a_portable_comparison(placed_triangle, monkeypatch, capsys):
    from nasolve import premr_rank_review

    def unsupported(*args, **kwargs):
        raise ValueError("Cannot trace the three rods")

    def no_recompute(*args, **kwargs):
        pytest.fail("An existing review must reopen unchanged")

    module = SimpleNamespace(compare_cyclic=unsupported)
    monkeypatch.setitem(sys.modules, "nasolve.register_cyclic", module)
    root = placed_triangle
    assert _review(root, "--json") == 0
    first, = json.loads(capsys.readouterr().out)["rank_reviews"]
    assert first["cyclic_review"] == {"status": "UNASSESSED", "reason": "Cannot trace the three rods"}
    assert not (root / "rank-reviews/cyclic-v1").exists()
    before = {p: file_sha256(p) for p in root.rglob("*") if p.is_file()}
    monkeypatch.setattr(premr_rank_review, "_doctor", no_recompute)
    module.compare_cyclic = _compare
    assert _review(root, "--json") == 0
    item, = json.loads(capsys.readouterr().out)["rank_reviews"]
    assert item == {**first, "cyclic_review": item["cyclic_review"]}
    summary = item["cyclic_review"]
    assert summary["status"] == "COMPARED"
    assert summary["receipt"] == "rank-reviews/cyclic-v1/a/whole/run_001/rank_001/comparison.json"
    path = root / summary["receipt"]
    assert {p: file_sha256(p) for p in root.rglob("*") if p.is_file()} == {**before, path: summary["sha256"]}
    receipt = json.loads(path.read_bytes())
    assert receipt["schema"] == "nasolve.premr-rank-cyclic/1"
    assert receipt["comparison"]["candidates"] == summary["candidates"]
    assert receipt["source"]["review"]["sha256"] == item["sha256"]
    for key in ("model", "target", "ledger", "review"):
        ref = receipt["source"][key]
        assert ref["anchor"] == "campaign" and file_sha256(root / ref["relative_path"]) == ref["sha256"]
    assert str(root) not in path.read_text()
    assert summary["html_argv"] == ["nasolve-register-preview",
        *(receipt["source"][k]["relative_path"] for k in ("model", "ledger", "target")),
        "--cyclic", "--centre-start", "3", "--model-number", "1", "--html"]
    moved = root.rename(root.with_name("moved"))
    module.compare_cyclic = no_recompute
    assert _review(moved, "--json") == 0
    assert json.loads(capsys.readouterr().out)["rank_reviews"] == [item]
    assert _review(moved) == 0
    text = capsys.readouterr().out
    assert "120°" in text and summary["receipt"] in text and item["action"] in text
    line, = (line for line in text.splitlines() if line.strip().startswith("nasolve-register-preview "))
    argv = shlex.split(line)
    assert argv[:4] == [summary["html_argv"][0], *(str(moved / p) for p in summary["html_argv"][1:4])]
    assert argv[4:-2] == summary["html_argv"][4:]
    assert argv[-2:] == ["--out", "a-whole-run-1-rank-1.html"]


@pytest.mark.parametrize("member", ["review", "model", "ledger", "target", "comparison", "missing"])
def test_cyclic_companion_refuses_changed_evidence(placed_triangle, monkeypatch, capsys, member):
    monkeypatch.setitem(sys.modules, "nasolve.register_cyclic", SimpleNamespace(compare_cyclic=_compare))
    root = placed_triangle
    assert _review(root, "--json") == 0
    item, = json.loads(capsys.readouterr().out)["rank_reviews"]
    path = root / item["cyclic_review"]["receipt"]
    saved = json.loads(path.read_bytes())
    if member == "missing":
        path.rename(path.with_suffix(".moved"))
    elif member == "comparison":
        saved["comparison"]["candidates"][1]["status"] = "CHANGED"
        path.write_text(json.dumps(saved))
    else:
        # A whitespace change still passes the internal JSON digest of a v2 review.
        source = root / saved["source"][member]["relative_path"]
        source.write_bytes(source.read_bytes() + b" ")
    original = path.read_bytes() if path.exists() else None
    assert _review(root, "--json") == 2
    assert (path.read_bytes() if path.exists() else None) == original


def test_changing_an_input_during_an_unsupported_comparison_is_fatal(placed_triangle, monkeypatch, capsys):
    def changed(model, *args, **kwargs):
        model.write_bytes(model.read_bytes() + b" ")
        raise ValueError("Changed model")

    monkeypatch.setitem(sys.modules, "nasolve.register_cyclic", SimpleNamespace(compare_cyclic=changed))
    assert _review(placed_triangle, "--json") == 2
    assert "Stage artifact changed" in capsys.readouterr().err
    assert not (placed_triangle / "rank-reviews/cyclic-v1").exists()


@pytest.mark.parametrize("invalid", [{"selected": 120}, {"coordinate_changes": True}, {"candidates": []}])
def test_invalid_cyclic_comparison_cannot_be_published(placed_triangle, monkeypatch, invalid):
    def broken(*args, **kwargs):
        return {**_compare(*args, **kwargs), **invalid}

    monkeypatch.setitem(sys.modules, "nasolve.register_cyclic", SimpleNamespace(compare_cyclic=broken))
    assert _review(placed_triangle, "--json") == 2
    assert not (placed_triangle / "rank-reviews/cyclic-v1").exists()


def test_named_sticky_contacts_keep_multiple_possible_images_separate():
    from nasolve.premr_rank_review import interface_summary

    def edge(left, right, length):
        return {"ends": [left, right], "target_image": {"operator_xyz": "x,y,z"}, "residue_pairs": [
            {"assessment": "MEASURED", "bonds": [{"authoritative_observed": length,
              "reference_ideal": 2.8,"reference_sigma": .2}]}] * 2}
    candidates = [edge("A","D",2.9),edge("A","D",18.2),edge("B","E",2.7),edge("C","F",3.0)]
    sticky={"status":"measured","complete_end_coverage": True,"end_count":6, "radius_A":40.,
            "candidate_images_match_authoritative_cell":True, "topostitch":{"periodic_screening":{
                "ends":[{"end_id": s} for s in "ABCDEF"]},"contact_assessment":{"candidates":candidates}}}
    result = interface_summary(sticky)
    assert result["action"] == "INSPECT_END_ASSIGNMENT_AND_DENSITY"
    assert len(result["candidates"]) == 4
    candidates.pop(0)
    assert interface_summary(sticky)["action"] == "REVIEW_CRYSTAL_CONTACTS"
    sticky["complete_end_coverage"] = False
    assert interface_summary(sticky)["action"] == "REVIEW_END_INVENTORY"


def test_raw_drawing_and_relocated_resume_review_actual_placements(tmp_path, monkeypatch, capsys):
    from .test_pre_mr_batch import requested, templates
    manifest, data = requested(tmp_path)
    manifest.write_text(json.dumps(data))
    coot = manifest.parent / "sequence.txt"
    templates(monkeypatch, coot)
    install_test_launcher(tmp_path, monkeypatch, "single")
    root = tmp_path/"raw-run"
    args = ["campaign","premr",str(manifest),"--out",str(root),"--coot",str(coot),"--dataset","second","--review-ranks","--json"]
    assert main(args) == 0
    report = json.loads(capsys.readouterr().out)
    item, = report["rank_reviews"]
    assert item["receipt"].startswith("rank-reviews/v2/")
    proof = root/"placements"/item["receipt"]
    assert json.loads(proof.read_bytes())["schema"] == "nasolve.premr-rank-review/2"
    moved = root.rename(tmp_path/"elsewhere")
    manifest.parent.rename(tmp_path/"old-inputs")
    assert main(["campaign","premr",str(moved),"--max-new-searches","0","--review-ranks","--json"]) == 0
    assert json.loads(capsys.readouterr().out)["rank_reviews"]==[item]


def test_actual_author_coordinates_recover_a_known_directed_periodic_short(tmp_path, monkeypatch):
    import gemmi
    from nasolve.fixed_track_register import preview_register
    from nasolve.premr_rank_contacts import rank_contacts
    from .test_fixed_track_seed import complete_triangle

    model, ledger_file, target = complete_triangle(tmp_path,centre_start=3,source_centre_start=3)
    original = gemmi.read_structure(str(model))
    # Chain Q initially lies exactly 7 Å to the right of chain P. Its new
    # physical copy now sits one +a image plus 0.5 Å from P.
    for residue in original[0][1]:
        for atom in residue:
            atom.pos.x += original.cell.a + 0.5 - 7.
    solvent = gemmi.Residue()
    solvent.name,solvent.seqid="HOH",gemmi.SeqId(55," ")
    oxygen = gemmi.Atom()
    oxygen.name,oxygen.element,oxygen.occ="O",gemmi.Element("O"),1.
    oxygen.pos = gemmi.Position(20,20,20)
    solvent.add_atom(oxygen)
    water = gemmi.Chain("W")
    water.add_residue(solvent)
    original[0].add_chain(water)
    original.write_pdb(str(model))
    ledger = json.loads(ledger_file.read_bytes())
    ledger["model_sha256"] = file_sha256(model)
    ledger_file.write_text(json.dumps(ledger))
    identity = preview_register(model,ledger_file,target,rod_shift=0,centre_start=3)
    measured = rank_contacts(model,identity,ledger_file)
    assert measured["action"]=="REVIEW_SHORT_CONTACTS"
    assert measured["frame"]["space_group"]=="P 1"
    assert measured["omitted"]["non_nucleotide_residues_omitted"]==[["W",55,"","HOH"]]
    assert measured["omitted"]["non_nucleotide_occupied_heavy_atoms"]==1
    assert measured["periodic_directed_count"]==len(measured["periodic_directed"])
    assert measured["asu_count"]==len(measured["asymmetric_unit"])
    matches = [r for r in measured["periodic_directed"] if r["source"]==["A",2,"C1'"] and r["target"]==["B",2,"C1'"]]
    assert any(r["image"]=="x-1,y,z" and r["distance_A"]==pytest.approx(.5)
               and r["source_author"]==["P",101,"B","C1'"] and r["target_author"]==["Q",101,"B","C1'"] for r in matches)
    assert any(r["source"]==["B",2,"C1'"] and r["target"]==["A",2,"C1'"] and r["image"]=="x+1,y,z"
               for r in measured["periodic_directed"])
    assert measured["site_mapping"][-6]["source_drawing"]==["G",3]

    # Exercise the independent coverage decision with the same real W55 input.
    # The two distance readers have already been tested above on actual sites.
    from nasolve import pre_mr_whole_geometry, register_recovery_geometry
    monkeypatch.setattr(pre_mr_whole_geometry, "close_contacts", lambda *args, **kwargs: [])
    monkeypatch.setattr(register_recovery_geometry, "packing", lambda *args: [])
    coverage = rank_contacts(model, identity, ledger_file)
    assert coverage["action"] == "REVIEW_RANK_ATOM_COVERAGE"
    assert coverage["periodic_directed_count"] == coverage["asu_count"] == 0
    assert coverage["omitted"]["non_nucleotide_residues_omitted"] == [["W", 55, "", "HOH"]]


@pytest.mark.parametrize("contact_action", ["REVIEW_SHORT_CONTACTS", "REVIEW_RANK_ATOM_COVERAGE"])
def test_passing_tip_distances_cannot_clear_a_collision_or_missing_coverage(tmp_path, monkeypatch, contact_action):
    from nasolve import premr_rank_contacts, premr_rank_review

    def file(name, value):
        path = tmp_path / name
        path.write_text(json.dumps(value))
        return {"relative_path": name, "sha256": file_sha256(path)}

    layout = file("layout.json", {"axes": ["B", "D", "F"], "drawing": {"starts": {}, "accepted_issues": []}})
    setup = {"sources": {"layout.json": layout, "drawing.json": file("drawing.json", {})},
             "target": file("ordered-target", {})}

    def assessment(model, drawing, ordered_target, *, out, **kwargs):
        out.mkdir()
        refs = {}
        documents = {"identity_preview": {"same_material_on_fixed_sites": True, "new_edges": [],
                                          "removed_edges": [], "changed_bases": 0},
                     "ledger": {}, "seed_receipt": {}}
        for key, data in documents.items():
            path = out / (key + ".json")
            path.write_text(json.dumps(data))
            refs[key] = {"path": path.name, "sha256": file_sha256(path)}
        construction = out / "construction.json"
        construction.write_text(json.dumps({"artifacts": refs}))
        return {"action": "MEASURE_DIFFERENCE_MAP", "construction": construction.name,
                "construction_sha256": file_sha256(construction)}

    measured = {"status": "NUCLEOTIDES_MEASURED", "action": contact_action, "cutoff_A": 2.2,
                "nucleotide_residues": 126, "occupied_nucleotide_heavy_atoms": 2562, "omitted": {},
                "asu_count": 0, "periodic_directed_count": 2 if contact_action == "REVIEW_SHORT_CONTACTS" else 0}
    monkeypatch.setattr(premr_rank_review, "assess", assessment)
    monkeypatch.setattr(premr_rank_contacts, "rank_contacts", lambda *args: measured)
    monkeypatch.setattr(premr_rank_review, "inspect_register_junctions",
                        lambda *args, **kwargs: {"sticky_ends": {}, "summary": {}})
    monkeypatch.setattr(premr_rank_review, "interface_summary",
                        lambda sticky: {"action": "INSPECT_END_ASSIGNMENT_AND_DENSITY"})
    stage = tmp_path / "review"
    stage.mkdir()
    result = premr_rank_review._doctor(stage, tmp_path, setup, tmp_path / "placed.pdb", "whole")
    assert result["action"] == contact_action
    assert result["sticky_ends"]["action"] == "INSPECT_END_ASSIGNMENT_AND_DENSITY"
    assert result["whole_model_contacts"]["action"] == contact_action


def test_readout_keeps_the_crystal_frame_and_contact_hold_visible():
    from nasolve.premr_rank_review import rank_note

    rank = {"map_frame": {"space_group": "P 61", "same_input_setting": False},
            "problems": ["Check indexed work observations."]}
    setup = {"observations": {"space_group": "P 65"}}
    text = rank_note(rank, setup, {})
    assert "P 61" in text and "P 65" in text and "indexed work" in text
    assert "candidate" not in text
    record = {"crossovers": {"crossover_count": 6, "retained_physical_crossovers": 6},
              "sticky_ends": {"ends_without_passing_candidate": ["A", "C"],
                              "action": "REVIEW_CRYSTAL_CONTACTS", "radius_A": 40,
                              "candidates": [{"passes_distance_screen": False}]}}
    text = rank_note({}, setup, record)
    assert "0/1" in text and "A, C" in text and "6/6" in text
    record["sticky_ends"] = {"action": "REVIEW_END_INVENTORY"}
    assert "0/0" not in rank_note({}, setup, record)
