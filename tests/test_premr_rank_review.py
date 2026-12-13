"""Packing decisions on placement results are bound to the original working search."""
import json
import shutil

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
