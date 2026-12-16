"""Construct a conditional search body from the original drawing batch."""
import json
from pathlib import Path

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from .test_pre_mr_batch import requested, templates
from .test_pre_mr_placements import install_test_launcher


def test_manifest_entry_stages_exact_original_work_and_builds_only_after_native_trigger(tmp_path, monkeypatch):
    request, data = requested(tmp_path)
    request.write_text(json.dumps(data))
    coot = request.parent / "sequence.txt"
    templates(monkeypatch, coot)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    out = tmp_path / "lab"
    args = ["campaign", "premr", str(request), "--coot", str(coot), "--out", str(out),
            "--build-whole-on-fallback", "--dataset", "second"]
    assert main([*args, "--max-new-searches", "0"]) == 0
    record = json.loads((out / "prepared/batch.json").read_bytes())
    assert record["status"] == "PREPARED"
    root = out / "placements"
    before = json.loads((root / "plan.json").read_bytes())
    plan_sha = file_sha256(root / "plan.json")
    assert before["cases"]["second"]["roles"]["whole"]["build_on_fallback"]["starts"] == {}
    assert not (root / "cases/second/whole-builds").exists()
    assert main(["campaign","premr",str(out),"--max-new-searches","1"]) == 0
    assert not (root / "cases/second/whole-builds").exists()
    assert main(["campaign","premr",str(out),"--max-new-searches","1"]) == 0
    rows = json.loads((root / "progress.json").read_bytes())["datasets"]["second"]
    assert rows["duplexes"]["status"] == "NO_PLACEMENT"
    assert rows["whole"]["status"] == "CONSTRUCTION_REVIEW"
    assert "seven" in rows["whole"]["next"].lower()
    assert not (root / "cases/second/whole/searches").exists()
    assert file_sha256(root / "plan.json") == plan_sha


def test_completed_preparation_reopens_from_relocated_folder_without_original_sources(tmp_path, monkeypatch):
    from nasolve.premr_manifest_campaign import executed_campaign_root

    request, data = requested(tmp_path)
    request.write_text(json.dumps(data))
    templates(monkeypatch, request.parent / "sequence.txt")
    root = tmp_path / "original"
    assert main(["campaign","premr",str(request),"--out",str(root),"--coot",str(request.parent/"sequence.txt"),
                 "--max-new-searches","0"]) == 0
    assert not (root / "placements/cases/second/parts").exists()
    assert executed_campaign_root(request,root) == root/"placements"
    root.rename(tmp_path / "moved")
    request.parent.rename(tmp_path / "old-source")
    moved = tmp_path / "moved"
    assert executed_campaign_root(moved) == moved/"placements" and executed_campaign_root(moved/"placements") == moved/"placements"
    assert main(["campaign","premr",str(moved),"--max-new-searches","0"]) == 0
    assert main(["campaign","premr",str(moved),"--build-whole-on-fallback","--max-new-searches","0"]) == 2


def test_interrupted_raw_preparation_keeps_partial_rows_and_never_launches_a_second_worker(tmp_path, monkeypatch):
    from nasolve import premr_manifest_campaign

    request, data = requested(tmp_path)
    request.write_text(json.dumps(data))
    calls = []
    def interrupted(manifest, destination, coot):
        calls.append(destination)
        destination.mkdir()
        (destination / "request.json").write_bytes(manifest.read_bytes())
        (destination / "batch.json").write_text(json.dumps({"status":"IN_PROGRESS", "datasets":[
            {"id":"first crystal","status":"PREPARING","stage":"parts"}]}))
        raise KeyboardInterrupt
    monkeypatch.setattr(premr_manifest_campaign, "prepare_batch", interrupted)
    out = tmp_path / "paused"
    with pytest.raises(KeyboardInterrupt):
        main(["campaign","premr",str(request),"--out",str(out)])
    assert main(["campaign","premr",str(out),"--max-new-searches","1","--review-ranks"]) == 0
    assert premr_manifest_campaign.executed_campaign_root(out) is None
    assert not (out/".rank-reviews.lock").exists()
    assert calls == [out / "prepared"] and not (out / "placements").exists()


def test_moved_or_changed_manifest_cannot_replace_the_prepared_scientific_request(tmp_path, monkeypatch):
    request, data = requested(tmp_path)
    request.write_text(json.dumps(data))
    templates(monkeypatch, request.parent / "sequence.txt")
    out = tmp_path / "run"
    args = ["campaign","premr",str(request),"--out",str(out),"--coot",str(request.parent/"sequence.txt"),
            "--max-new-searches","0"]
    assert main(args) == 0
    initial = file_sha256(out/"placements/plan.json")
    data["datasets"][0]["test_value"] += 1
    request.write_text(json.dumps(data))
    assert main(args) == 2 and file_sha256(out/"placements/plan.json") == initial


@pytest.mark.parametrize("same_model", [True, False])
def test_borrowed_whole_rank_waits_for_matching_actual_constructor_writer(tmp_path, monkeypatch, capsys, same_model):
    from nasolve import pre_mr_whole, premr_campaign_build, premr_campaign_inputs
    from nasolve.pre_mr import prepare_search, verify_search
    from .test_premr_campaign import prepared

    batch = prepared(tmp_path, monkeypatch)
    primary = batch / "datasets/second/search"
    setup = verify_search(primary)
    original = (primary / setup["bodies"][0]["model"]["relative_path"]).read_bytes()
    shape = tmp_path / "search-model.pdb"
    shape.write_bytes(original)
    earlier = tmp_path / "reference"
    prepare_search(primary / "inputs/target.txt", 1, [shape], None, earlier, work_parent=primary)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    assert main(["premr","run",str(earlier)]) == 3
    assert main(["premr","run",str(primary)]) == 3

    def constructed(out, **kwargs):
        print("Using explicit restraints from the caller's atom mappings or pair writer.")
        out.mkdir(parents=True)
        writer = out / shape.name
        writer.write_bytes(original if same_model else b"REMARK DIFFERENT SEARCH MODEL\n"+original)
        pin = file_sha256(writer)
        receipt = {"status":"UNPLACED_SEARCH_PRIOR","search_model":{"relative_path":writer.name,"sha256":pin},
                   "parts_proof":setup["parts_source"],"files":{writer.name:pin}}
        (out/"whole.json").write_text(json.dumps(receipt))
        return receipt

    monkeypatch.setattr(premr_campaign_build,"build_whole",constructed)
    monkeypatch.setattr(pre_mr_whole,"verify_whole",lambda d: json.loads((d/"whole.json").read_bytes()))
    monkeypatch.setattr(premr_campaign_inputs,"_whole_model",lambda *_: None)
    out = tmp_path / "saved"
    args = ["campaign","premr",str(batch),"--out",str(out),"--dataset","second","--build-whole-on-fallback",
            "--existing-run","second","duplexes",str(primary),"1","--existing-run","second","whole",str(earlier),"1"]
    assert main([*args,"--max-new-searches","0"]) == 0
    assert not (out/"cases/second/whole-builds").exists()
    capsys.readouterr()
    assert main(["campaign","premr",str(out),"--max-new-searches","1","--json"]) == 0
    streams = capsys.readouterr()
    current = json.loads(streams.out)
    assert "Using explicit restraints" in streams.err
    role = json.loads((out/"progress.json").read_bytes())["datasets"]["second"]["whole"]
    assert current["datasets"]["second"]["whole"] == role
    assert role["trigger"] == "NO_PLACEMENT"
    assert role["status"] == ("NO_PLACEMENT" if same_model else "PRIOR_REVIEW")
    assert not (out/"cases/second/whole/searches").exists() and role["attempts"] == []
    assert role["build_attempts"][0]["stopped_verified"]
    if same_model:
        assert role["native_packet"] == "cases/second/recorded-whole" and role["run"] == 1
    else:
        assert "submitted models" in role["next"]


def test_unknown_construction_owner_blocks_new_searches_and_geometry_retry(tmp_path, monkeypatch):
    from nasolve import premr_campaign_build
    from .test_premr_campaign import prepared

    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    def interrupted(out, **kwargs):
        native = out/"native"
        native.mkdir(parents=True)
        (native/"plan.json").write_text("{}")
        (native/"process.json").write_text(json.dumps({"host":"other-cluster","pid":111,"pgid":111}))
        raise RuntimeError("Geometry owner unavailable")
    monkeypatch.setattr(premr_campaign_build,"build_whole",interrupted)
    out = tmp_path/"jobs"
    assert main(["campaign","premr",str(batch),"--out",str(out),"--build-whole-on-fallback"]) == 0
    assert main(["campaign","premr",str(out)]) == 0
    assert main(["campaign","premr",str(out),"--retry","first crystal","whole"]) == 2
    rows = json.loads((out/"progress.json").read_bytes())["datasets"]
    assert rows["first crystal"]["whole"]["status"] == "VERIFY_NATIVE_OWNER"
    assert rows["second"]["duplexes"]["status"] == "PENDING"
    assert not (out/"cases/first crystal/whole-builds/attempt_002").exists()


def test_stopped_geometry_failure_retains_both_attempts_after_explicit_retry(tmp_path, monkeypatch):
    from nasolve import premr_campaign_build, pre_mr_whole
    from .test_premr_campaign import prepared

    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    def failed_writer(out, **kwargs):
        out.mkdir(parents=True)
        result = {"status":"HELD_GEOMETRY", "search_model":None, "files":{},
                  "native":{"process_stopped":True, "reason":"geometry timer expired"}}
        (out/"whole.json").write_text(json.dumps(result))
    monkeypatch.setattr(premr_campaign_build,"build_whole",failed_writer)
    monkeypatch.setattr(pre_mr_whole,"verify_whole",lambda d: json.loads((d/"whole.json").read_bytes()))
    root = tmp_path/"retry"
    args = ["campaign","premr",str(batch),"--out",str(root),"--dataset","second","--build-whole-on-fallback"]
    assert main(args) == 0
    case = root/"cases/second/whole-builds"
    first = file_sha256(case/"attempt_001/whole.json")
    assert main(["campaign","premr",str(root)]) == 0
    assert not (case/"attempt_002").exists()
    assert main(["campaign","premr",str(root),"--retry","second","whole"]) == 0
    status = json.loads((root/"progress.json").read_bytes())["datasets"]["second"]["whole"]
    assert status["status"] == "BUILD_INTERRUPTED" and len(status["build_attempts"]) == 2
    assert file_sha256(case/"attempt_001/whole.json") == first
    assert (case/"attempt_002/whole.json").is_file()
    (case/"attempt_001/whole.json").write_bytes(b"changed")
    assert main(["campaign","premr",str(root)]) == 2


def test_per_run_space_group_policy_must_match_even_for_identical_prepared_packets(tmp_path, monkeypatch):
    from nasolve import premr_campaign_inputs
    from .test_premr_campaign import prepared

    batch = prepared(tmp_path, monkeypatch)
    prior = batch/"datasets/second/search"
    install_test_launcher(tmp_path, monkeypatch, "empty")
    assert main(["premr","run",str(prior)]) == 3
    verified = premr_campaign_inputs.read_numbered_search(prior, 1)
    native = verified[1]
    parameters = prior/native["parameters"]["relative_path"]
    # Stand in for a valid future native reader of an explicitly changed
    # space-group policy. The campaign itself still requests stock parameters.
    with parameters.open("a") as stream:
        stream.write("\nphaser.keywords.sgalternative.select = none\n")
    monkeypatch.setattr(premr_campaign_inputs,"read_numbered_search",lambda *_: verified)
    with pytest.raises(ValueError, match="different effective Phaser parameters"):
        premr_campaign_inputs.stage_prior(prior, prior, 1)
    assert not (prior/"prior").exists()


def test_changed_frozen_parts_refuse_before_any_placement_or_geometry(tmp_path, monkeypatch):
    from .test_premr_campaign import prepared

    batch = prepared(tmp_path, monkeypatch)
    root = tmp_path/"pending"
    assert main(["campaign","premr",str(batch),"--out",str(root),"--build-whole-on-fallback",
                 "--max-new-searches","0"]) == 0
    p = root/"cases/second/parts/body_001.pdb"
    with p.open("ab") as out:
        out.write(b"REMARK altered\n")
    assert main(["campaign","premr",str(root),"--max-new-searches","0"]) == 2
    assert not (root/"cases/first crystal/duplexes/searches").exists()


def test_recorded_geometry_owner_remains_authoritative_if_its_plan_file_disappears(tmp_path):
    from nasolve.premr_campaign_build import _incomplete

    native = tmp_path/"native"
    native.mkdir()
    (native/"process.json").write_text(json.dumps({"host":"unreachable","pid":991,"pgid":991}))
    attempt = {}
    assert _incomplete(tmp_path, attempt) == "VERIFY_NATIVE_OWNER"
    assert not attempt.get("stopped_verified")
