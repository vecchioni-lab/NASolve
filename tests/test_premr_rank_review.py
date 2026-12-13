"""Packing decisions on placement results are bound to the original working search."""
import json
import shutil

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
