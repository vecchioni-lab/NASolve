"""Ordinary AutoMR keeps console evidence distinct from Phaser's own log."""
import json

import pytest

from nasolve.automr import prepare_automr
from nasolve.campaign_records import artifact, read_receipt, write_record
from nasolve.campaigns import CampaignError
from nasolve.cli import main
from nasolve.phaser import execute_phaser
from .helpers import make_dataset, make_phaser


def test_launcher_output_preserves_native_log_and_binds_fallback(tmp_path):
    preflight = prepare_automr(make_dataset(tmp_path / "dataset"), valid_ligand_codes={"DA", "DC"})
    launcher = make_phaser(tmp_path)
    launcher.write_text(launcher.read_text().replace(
        "exit 0", "echo 'Native log content' > PHASER.log\nexit 0"))
    result = execute_phaser(preflight.report_path, launcher)
    folder = result.phaser_directory
    assert (folder / "PHASER.log").read_text() == "Native log content\n"
    assert result.log_path == folder / "launcher.log"
    assert result.status == "MR_SUCCESS" and "TFZ=8.4" in result.log_path.read_text()
    execution = json.loads(result.report_path.read_text())["execution"]["phaser"]
    assert execution["log"] == str(result.log_path)
    assert execution["score_evidence"]["source"]["relative_path"] == "Phaser/launcher.log"


def _old_run(root, *, stage="phaser", lower="phaser.log", changed=False, duplicate=False, launcher=False):
    run = "one/AutoMR/run_001"
    native = run + "/Phaser/PHASER.log"
    path = root / native
    path.parent.mkdir(parents=True)
    path.write_bytes(b"recorded bytes")
    job = dict(launch_id="sample", dataset="one", attempt=1, stage=stage,
               plan_fingerprint="fixture", record_sha256="test", run=run)
    ref = artifact(root, native)
    console = {**ref, "relative_path": run + "/Phaser/" + lower}
    if changed:
        console["sha256"] = "a" * 64
    refs = [console, ref] + ([ref] if duplicate else [])
    if launcher:
        path.with_name("launcher.log").write_bytes(b"new")
        refs.append(artifact(root, run + "/Phaser/launcher.log"))
    write_record(root / "job/result.json", {**job, "schema_version": 1, "job_sha256": "test",
                                          "artifacts": refs, "status": "MR_FAILED", "message": "test"})
    return job


def _case_sensitive(monkeypatch, root):
    # Simulate exact path lookup even when the developer volume folds case.
    from nasolve import campaign_records
    real = campaign_records.path_in

    def exact(base, relative):
        path = real(base, relative)
        if path.parent.name == "Phaser" and path.name not in {f.name for f in path.parent.iterdir()}:
            return root / "absent" / path.name
        return path
    monkeypatch.setattr(campaign_records, "path_in", exact)


@pytest.mark.parametrize("surviving", ["PHASER.log", "phaser.log"])
def test_legacy_identical_pair_moves_to_case_sensitive_disk(tmp_path, monkeypatch, surviving):
    old = tmp_path / "old"
    job = _old_run(old)
    root = old.rename(tmp_path / "new location")
    assert not old.exists()
    native = root / job["run"] / "Phaser/PHASER.log"
    if surviving != native.name:
        native.rename(native.with_name("temporary")).rename(native.with_name(surviving))
    _case_sensitive(monkeypatch, root)
    before = (root / "job/result.json").read_bytes()
    assert read_receipt(root, root / "job", job)["status"] == "MR_FAILED"
    assert (root / "job/result.json").read_bytes() == before
    assert [x.name for x in native.parent.iterdir()] == [surviving]
    native.with_name(surviving).write_bytes(b"changed bytes")
    with pytest.raises(CampaignError):
        read_receipt(root, root / "job", job)


@pytest.mark.parametrize("options", [dict(stage="postmr"), dict(changed=True),
                                     dict(lower="PhAsEr.log"), dict(duplicate=True), dict(launcher=True)])
def test_unrelated_or_inconsistent_log_is_never_an_alias(tmp_path, monkeypatch, options):
    job = _old_run(tmp_path, **options)
    _case_sensitive(monkeypatch, tmp_path)
    with pytest.raises(CampaignError):
        read_receipt(tmp_path, tmp_path / "job", job)


def test_no_solution_points_to_phaser_before_models(tmp_path, monkeypatch, capsys):
    item = dict(id="one", status="NO_SOLUTION", provisional=True)
    result = dict(counts={"total": 1, "blocked": 0}, datasets=[dict(id="one")],
                  execution=dict(datasets=[item], state="IDLE"), plan_path="plan",
                  preset=dict(id="local", version=2))
    monkeypatch.setattr("nasolve.campaign_execution.execution_status", lambda root: result)
    assert main(["campaign", "status", str(tmp_path)]) == 3
    message = capsys.readouterr().out
    assert "PROVISIONAL FULL-AUTO" in message
    assert "Phaser" in message and "inspect maps" not in message


@pytest.mark.parametrize("status", ["BLOCKED", "DISCOVERED", "PAUSED"])
def test_full_auto_never_invents_maps_before_mr(tmp_path, monkeypatch, capsys, status):
    item = dict(id="one", status=status, provisional=True, next_stage="phaser")
    result = dict(counts={"total": 1, "blocked": 0}, datasets=[dict(id="one")],
                  execution=dict(datasets=[item], state="PAUSED"), plan_path="plan",
                  preset=dict(id="local", version=2))
    monkeypatch.setattr("nasolve.campaign_execution.execution_status", lambda root: result)
    main(["campaign", "status", str(tmp_path)])
    message = capsys.readouterr().out
    assert "PROVISIONAL FULL-AUTO" in message
    assert "inspect maps" not in message


def test_register_review_requires_a_separate_strand_file(tmp_path):
    from nasolve.register_campaign import _writer
    entry = {"effective_config": {"mode": "nonstandard",
                                  "sequence_source": {"kind": "inline-config"}},
             "inputs": {"sequence_source": {}}}
    with pytest.raises(ValueError, match="sequence_file"):
        _writer(tmp_path, entry, {})


def test_register_reads_a_single_paused_writer_by_relative_identity(tmp_path):
    from nasolve.campaign_records import job_relative
    from nasolve.register_campaign import _writer

    root = tmp_path / "original"
    run = "case/AutoMR/run_001"
    folder = job_relative("case", 1, "phaser")
    (root / run / "Phaser").mkdir(parents=True)
    (root / folder).mkdir(parents=True)
    sequences = {key: "AGTC" for key in "ABCDEFG"}
    order = root / "case/target.fa"
    order.write_text("".join(f">{k}\n{v}\n" for k, v in sequences.items()))
    entry = {"id": "case",
             "effective_config": {"mode": "nonstandard", "sequence_source": {"kind": "sequence-file"},
                                  "sequences": sequences},
             "inputs": {"sequence_source": artifact(root, "case/target.fa")}}
    outputs, hashes = [], {}
    for suffix in ("pdb", "mtz"):
        name = f"{run}/Phaser/mr_solution.{suffix}"
        (root / name).write_text(suffix)
        outputs.append(artifact(root, name))
        hashes[f"solution_{suffix}_sha256"] = outputs[-1]["sha256"]
    snapshot = folder + "/run-report.json"
    (root / snapshot).write_text(json.dumps({"stage": "phaser", "status": "MR_SUCCESS",
                                             "execution": {"phaser": hashes}}))
    receipt = write_record(root / folder / "result.json", {
        "status": "MR_SUCCESS", "run": run, "artifacts": outputs,
        "run_report_snapshot": artifact(root, snapshot)})
    state = {"run": run, "attempts": [{"number": 1}],
             "last_stage_receipt": {"stage": "phaser", "record_sha256": receipt["record_sha256"]}}
    moved = root.rename(tmp_path / "new campaign")
    pair, path, received, writers = _writer(moved, entry, state)
    assert path == moved / "case/target.fa" and received == sequences
    assert writers == {"model": hashes["solution_pdb_sha256"], "map": hashes["solution_mtz_sha256"]}
    assert pair["pdb"] == moved / run / "Phaser/mr_solution.pdb"
    pair["mtz"].write_text("different")
    with pytest.raises(CampaignError, match="changed"):
        _writer(moved, entry, state)
