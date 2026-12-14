"""Execution, recovery and native evidence for explicit drawing batches."""
import json

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from .test_pre_mr_batch import requested, run, templates
from .test_pre_mr_placements import install_test_launcher


def prepared(tmp_path, monkeypatch):
    request, data = requested(tmp_path)
    coot = request.parent / "sequence.txt"
    templates(monkeypatch, coot)
    batch = tmp_path / "batch"
    assert run(request, data, batch, coot) == 0
    return batch


def launch(batch, out, *args):
    return main(["campaign", "premr", str(batch), "--out", str(out), *args])


def test_spend_one_search_then_resume_without_repeating_a_finished_row(tmp_path, monkeypatch):
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    out = tmp_path / "ranks"
    assert launch(batch, out, "--max-new-searches", "1") == 0
    status = json.loads((out / "progress.json").read_text())["datasets"]
    assert status["first crystal"]["duplexes"]["status"] == "NO_PLACEMENT"
    assert status["second"]["duplexes"]["status"] == "PENDING"
    first = out / "cases/first crystal/duplexes/searches/run_001/result.json"
    digest = file_sha256(first)
    assert launch(batch, out, "--max-new-searches", "1") == 0
    assert first.is_file() and file_sha256(first) == digest
    assert not (first.parent.parent / "run_002").exists()
    assert (out / "cases/second/duplexes/searches/run_001/result.json").is_file()
    assert not (batch / "datasets/first crystal/search/searches").exists()


def test_native_timeout_needs_explicit_retry_and_retains_numbered_attempt(tmp_path, monkeypatch):
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "wait")
    out = tmp_path / "timeout"
    args = ("--dataset","second","--timeout","0.1")
    assert launch(batch, out, *args) == 0
    case = out / "cases/second/duplexes/searches"
    before = file_sha256(case / "run_001/result.json")
    assert json.loads((case / "run_001/result.json").read_bytes())["status"] == "TIMED_OUT"
    assert launch(batch, out, *args) == 0
    assert not (case / "run_002").exists()
    install_test_launcher(tmp_path, monkeypatch, "empty")
    assert launch(batch, out, "--retry", "second", "duplexes", "--timeout", "5") == 0
    assert file_sha256(case / "run_001/result.json") == before
    assert json.loads((case / "run_002/result.json").read_bytes())["status"] == "NO_PLACEMENT"
    with (case / "run_001/result.json").open("ab") as stream:
        stream.write(b" ")
    assert main(["campaign", "premr", str(out)]) == 2


@pytest.mark.parametrize("source_id", ["first crystal", "second"])
def test_prior_review_distinguishes_missing_original_flags_from_changed_work(tmp_path, monkeypatch, source_id):
    batch = prepared(tmp_path, monkeypatch)
    parts = batch / "datasets/first crystal/parts"
    work = batch / "datasets" / source_id / "search/inputs/work.mtz"
    prior = tmp_path / "work-only"
    assert main(["premr", "prepare", "--parts", str(parts), "--work-mtz", str(work), "--out", str(prior)]) == 0
    out = tmp_path / "existing"
    assert launch(batch, out, "--dataset", "first crystal", "--existing-run", "first crystal", "duplexes",
                  str(prior), "1", "--max-new-searches", "0") == 0
    role = json.loads((out / "progress.json").read_bytes())["datasets"]["first crystal"]["duplexes"]
    assert role["status"] == "PRIOR_REVIEW" and not role["attempts"]
    assert "original Free R selection" in role["next"]
    if source_id == "first crystal":
        assert "working rows match" in role["next"]
    else:
        assert "working rows differ" in role["next"]
    assert not (out / "cases/first crystal/duplexes/searches").exists()


def test_changed_original_flags_or_search_order_cannot_import_another_result(tmp_path, monkeypatch):
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    source = batch / "datasets/first crystal/search"
    assert main(["premr","run",str(source)]) == 3
    out = tmp_path / "wrong"
    assert launch(batch, out, "--existing-run", "second", "duplexes", str(source), "1") == 0
    cases = json.loads((out / "progress.json").read_bytes())["datasets"]
    assert cases["second"]["duplexes"]["status"] == "PRIOR_REVIEW"
    assert cases["first crystal"]["duplexes"]["status"] == "NO_PLACEMENT"
    assert not (out / "cases/second/duplexes/searches").exists()


def test_natively_recorded_search_can_be_reopened_after_leaving_its_source(tmp_path, monkeypatch):
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    source = batch / "datasets/first crystal/search"
    assert main(["premr", "run", str(source)]) == 3
    recorded = source / "searches/run_001/result.json"
    digest = file_sha256(recorded)
    out = tmp_path / "original"
    assert launch(batch, out, "--dataset", "first crystal", "--existing-run", "first crystal", "duplexes",
                  str(source), "1", "--max-new-searches", "0") == 0
    moved = tmp_path / "relocated"
    out.rename(moved)
    batch.rename(tmp_path / "old-source")
    assert main(["campaign", "premr", str(moved)]) == 0
    result = json.loads((moved / "progress.json").read_bytes())["datasets"]["first crystal"]["duplexes"]
    assert result["native_packet"] == "cases/first crystal/duplexes/prior"
    assert result["attempts"] == [] and result["status"] == "NO_PLACEMENT"
    installed = moved / result["native_packet"] / "searches/run_001/result.json"
    assert file_sha256(installed) == digest
    installed.write_bytes(installed.read_bytes() + b" ")
    assert main(["campaign", "premr", str(moved)]) == 2


def test_unknown_native_owner_blocks_retry_and_other_experiments(tmp_path, monkeypatch):
    from nasolve import premr_campaign
    batch = prepared(tmp_path, monkeypatch)
    started = []

    def interrupted(packet, root, timeout, *, on_request, on_process):
        started.append(packet)
        on_request(1)
        on_process({"host": "another-host", "pid": 4321})
        raise RuntimeError("owner lost")

    monkeypatch.setattr(premr_campaign, "run_search", interrupted)
    out = tmp_path / "interrupted"
    assert launch(batch, out) == 0
    assert main(["campaign", "premr", str(out)]) == 0
    assert main(["campaign", "premr", str(out), "--retry", "first crystal", "duplexes"]) == 2
    assert len(started) == 1
    reports = json.loads((out / "progress.json").read_bytes())["datasets"]
    assert reports["first crystal"]["duplexes"]["status"] == "VERIFY_NATIVE_OWNER"
    assert reports["second"]["duplexes"]["status"] == "PENDING"


@pytest.mark.parametrize("released", [False, True])
def test_predeclared_whole_keeps_same_work_and_runs_only_on_trigger(tmp_path, monkeypatch, released):
    from nasolve import pre_mr_whole, premr_campaign_inputs
    from nasolve.pre_mr import verify_search

    batch = prepared(tmp_path, monkeypatch)
    primary = batch / "datasets/second/search"
    baseline = verify_search(primary)
    construction = tmp_path / "construction"
    construction.mkdir()
    # Supply the whole-constructor verifier at its API boundary. The actual
    # constructor independently tests native chemistry and its source receipts.
    shape = construction / "search-model.pdb"
    shape.write_bytes((primary / baseline["bodies"][0]["model"]["relative_path"]).read_bytes())
    pin = file_sha256(shape)
    body = {"status": "UNPLACED_SEARCH_PRIOR" if released else "HELD_GEOMETRY",
            "search_model": {"relative_path": shape.name, "sha256": pin} if released else None,
            "parts_proof": baseline["parts_source"], "files": {shape.name: pin}}
    (construction / "whole.json").write_text(json.dumps(body))

    def from_writer(directory):
        receipt = json.loads((directory / "whole.json").read_bytes())
        assert file_sha256(directory / shape.name) == pin
        return receipt

    monkeypatch.setattr(pre_mr_whole, "verify_whole", from_writer)
    monkeypatch.setattr(premr_campaign_inputs, "_whole_model", lambda *_: None)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    out = tmp_path / "placed"
    args = ("--dataset", "second", "--whole-sibling", "second", str(construction))
    assert launch(batch, out, *args, "--max-new-searches", "0") == 0
    assert not (out / "cases/second/whole/searches").exists()
    assert launch(batch, out, *args) == 0
    roles = json.loads((out / "progress.json").read_bytes())["datasets"]["second"]
    assert roles["duplexes"]["status"] == "NO_PLACEMENT"
    alternate = out / "cases/second/whole"
    if released:
        assert roles["whole"]["status"] == "NO_PLACEMENT"
        assert roles["whole"]["trigger"] == "NO_PLACEMENT"
        assert roles["whole"]["selected_rank"] is None
        assert verify_search(alternate)["work_selection"] == baseline["work_selection"]
        assert (alternate / "inputs/work.mtz").read_bytes() == (primary / "inputs/work.mtz").read_bytes()
    else:
        assert roles["whole"]["status"] == "CONSTRUCTION_REVIEW"
        assert not alternate.exists()
        assert file_sha256(out / "cases/second/construction/whole.json") == file_sha256(construction / "whole.json")


@pytest.mark.parametrize(("second_distance", "second_action", "fallback"), [
    (1.61, "CONSTRUCT_PHYSICAL_STRANDS", None),
    (None, "REVIEW_UNMEASURED_CONNECTIONS", None),
    (12.0, "REVIEW_DISCONNECTED_STRANDS", "ALL_WRITTEN_RANKS_HAVE_INCOMPATIBLE_CROSSOVERS"),
])
def test_geometry_fallback_requires_incompatible_crossovers_in_every_written_rank(
        tmp_path, monkeypatch, second_distance, second_action, fallback):
    from nasolve import premr_campaign_ranks as ranks

    (tmp_path / "native.log").write_text("0 accepted of 50 solutions\n")
    actual = [{"rank": rank, "tfz": 8 + rank, "llg": 20 + rank, "score_kind": "native",
               "model": {"relative_path": f"PHASER.{rank}.pdb"}, "map": {"relative_path": f"PHASER.{rank}.mtz"},
               "nucleotides": 126, "map_frame": {"space_group": "P 1"}, "problems": []} for rank in (1, 2)]
    native = {"status": "PLACEMENTS_RECORDED", "log": {"relative_path": "native.log"},
              "phaser_version": "test", "phenix_version": "test", "placements": actual,
              "native_exit_status": "SUCCESS", "native_solution_count": 2, "native_written_count": 2,
              "summary_only": [], "problems": []}
    monkeypatch.setattr(ranks, "verify_search", lambda *_: {"target_nucleotides": 126, "target_copies": 1})
    monkeypatch.setattr(ranks, "read_numbered_search", lambda *_: ({}, native))
    def placed(packet, target, row):
        distance = 8.0 if row["rank"] == 1 else second_distance
        return {"unplaced_bodies": [], "strand_crossings": [{"as_written_distance_A": distance}]}
    monkeypatch.setattr(ranks, "measure_pose", placed)
    result = ranks.inspect_run(tmp_path, tmp_path, 1, "duplexes")
    assert result["fallback_reason"] == fallback and result["selected_rank"] is None
    assert result["packing_tables"] == []
    assert [(r["rank"],r["action"]) for r in result["ranks"]] == [
        (1, "REVIEW_DISCONNECTED_STRANDS"), (2, second_action)]
    monkeypatch.setattr(ranks, "verify_search", lambda *_: {"target_nucleotides": 126, "target_copies": 2})
    incomplete = ranks.inspect_run(tmp_path, tmp_path, 1, "duplexes")
    assert incomplete["fallback_reason"] is None
    assert all(rank["action"] == "REVIEW_ASU_COVERAGE" for rank in incomplete["ranks"])


def test_same_drawing_and_work_with_different_native_search_controls_cannot_supply_prior(tmp_path, monkeypatch):
    batch = prepared(tmp_path, monkeypatch)
    original = tmp_path / "data"
    before = batch / "datasets/first crystal"
    alternate = tmp_path / "alternative-controls"
    assert main(["premr", "prepare", "--parts", str(before / "parts"), "--observed-mtz", str(original / "one.mtz"),
                 "--amplitudes", "FP", "SIGFP", "--free-label", "FREE", "--test-flag-value", "0",
                 "--keep-placements", "3", "--out", str(alternate)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "empty")
    assert main(["premr", "run", str(alternate)]) == 3
    out = tmp_path / "incompatible"
    assert launch(batch, out, "--dataset", "first crystal", "--existing-run", "first crystal", "duplexes",
                  str(alternate), "1") == 0
    status = json.loads((out / "progress.json").read_bytes())["datasets"]["first crystal"]["duplexes"]
    assert status["status"] == "PRIOR_REVIEW" and "Phaser parameters" in status["next"]
    assert not (out / "cases/first crystal/duplexes/searches").exists()


def test_fixed_hand_search_cannot_substitute_for_the_default_campaign(tmp_path, monkeypatch):
    from nasolve.pre_mr import verify_search

    batch = prepared(tmp_path, monkeypatch)
    source = batch / "datasets/second/search"
    group = verify_search(source)["observations"]["space_group"]
    install_test_launcher(tmp_path, monkeypatch, "empty", tested_groups=((group,),))
    assert main(["premr", "run", str(source), "--fixed-space-group"]) == 3
    out = tmp_path / "default-campaign"
    assert launch(batch, out, "--dataset", "second", "--existing-run", "second", "duplexes",
                  str(source), "1", "--max-new-searches", "0") == 0
    action = json.loads((out / "progress.json").read_bytes())["datasets"]["second"]["duplexes"]
    assert action["status"] == "PRIOR_REVIEW"
    assert not (out / "cases/second/duplexes/prior").exists()
