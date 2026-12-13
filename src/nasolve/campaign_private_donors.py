"""Read-only, campaign-local nominations from the latest reconciled numerical endpoints."""

import json
from pathlib import Path

from .campaign_records import job_relative, path_in, read_record, run_path, artifact
from .campaigns import CampaignError
from .config import load_config
from .run_context import resolve_artifact_path
from .candidate_recipient_comparison import CandidateRecipientComparisonError, _compare_described_to_recipient
from .checkpoint_candidate import CheckpointCandidateError, describe_checkpoint_candidate


def _latest_writer(root, item):
    """Bind the live target report to this attempt's last verified stage receipt."""
    attempt = item["attempts"][-1]["number"]
    run = run_path(root, item["id"], item["run"])
    last = item["last_stage_receipt"]
    if last is None:
        raise CampaignError("No verified stage receipt in this attempt.")
    stage = last["stage"]
    relative = job_relative(item["id"], attempt, stage) + "/result.json"
    receipt = read_record(path_in(root, relative))
    current_report = artifact(root, item["run"] + "/report.json")
    if (receipt["record_sha256"] != last["record_sha256"] or receipt["run"] != item["run"]
            or not receipt.get("run_report_snapshot")
            or current_report["sha256"] != receipt["run_report_snapshot"]["sha256"]):
        raise CampaignError("Current run report differs from its verified terminal stage.")
    evidence = {"attempt": attempt, "run": item["run"], "stage": stage,
                "path": relative, "record_sha256": receipt["record_sha256"], "run_report": current_report}
    evidence["earlier_attempt_numbers"] = [a["number"] for a in item["attempts"][:-1]]
    return run, evidence, receipt


def _check_selected_registry(root, run, evidence, receipt):
    snapshots = {"autorefine": "checkpoints.json", "refine-doctor": "refine-doctor-checkpoints.json"}
    name = snapshots.get(evidence["stage"])
    if not name:
        raise CampaignError("No completed numerical refinement stage.")
    expected = (Path(evidence["path"]).parent / name).as_posix()
    snapshot = next((r for r in receipt["artifacts"] if r["relative_path"] == expected), None)
    live = artifact(root, (run.relative_to(root) / "AutoRefine/checkpoints.json").as_posix())
    if snapshot is None or snapshot["sha256"] != live["sha256"]:
        raise CampaignError("Current checkpoint registry differs from the numerical writer snapshot.")
    # Establish membership before the descriptor opens model or observation bytes.
    registry = json.loads(path_in(root, expected).read_bytes())
    selected = receipt.get("checkpoint")
    if not isinstance(registry, dict) or registry.get("current") != selected:
        raise CampaignError("The stage did not select this checkpoint in its registry.")
    items = registry.get("checkpoints")
    if not isinstance(items, list):
        raise CampaignError("Frozen checkpoint registry has no entries.")
    rows = [r for r in items if isinstance(r, dict) and r.get("id") == selected]
    if len(rows) != 1:
        raise CampaignError("Selected checkpoint is missing or ambiguous in the frozen registry.")
    for key in ("model", "observations"):
        path = resolve_artifact_path(rows[0].get(key), run, verify_checksum=False)
        if path is None or not path.is_relative_to(run.parent.parent):
            raise CampaignError(f"The selected checkpoint {key} is unavailable inside the dataset.")
    return snapshot


def _writer_model(root, run, descriptor, receipt):
    model = descriptor["model"]["artifact"]
    anchor = {"run": run, "dataset": run.parent.parent}.get(model["anchor"])
    if anchor is None:
        raise CampaignError("Verified checkpoint model is outside the member dataset.")
    relative = (anchor.relative_to(root) / model["relative_path"]).as_posix()
    ref = {**model, "anchor": "campaign", "relative_path": relative}
    if ref not in receipt["artifacts"]:
        raise CampaignError("Selected model is absent from the numerical writer's artifact inventory.")
    return ref


def private_donor_shortlist(root: Path, state: dict) -> dict:
    """Describe selected models without exporting, ranking or authorizing rescue."""
    report = {"schema": "nasolve.campaign-private-donors/1", "plan_fingerprint": state["plan_fingerprint"],
              "status": "PENDING_BATCH", "candidates": [], "recipients": [], "unavailable": [],
              "donor_eligibility": None, "rescue_authorized": False}
    if not state.get("private_donors_enabled", True) or not load_config().private_donors:
        report["status"] = "DISABLED"
        return report
    if state["state"] not in {"COMPLETE", "COMPLETE_WITH_FLAGS"} or state.get("pause_requested"):
        return report
    if any(row.get("next_stage") not in (None, "refine-doctor")
           and row["status"] != "BLOCKED" for row in state["datasets"]):
        return report
    report["status"] = "COMPLETE"
    donors = []
    recipients = []
    for item in state["datasets"]:
        dataset = item["id"]
        if item["status"] == "BLOCKED" or not item["run"] or not item["attempts"]:
            report["unavailable"].append({"dataset": dataset, "reason": item["diagnostic"]})
            continue
        try:
            run, evidence, receipt = _latest_writer(root, item)
            if item["status"] != "SOLVED":
                row = {"dataset": dataset, "status": item["status"], "evidence": evidence, "comparisons": []}
                report["recipients"].append(row)
                recipients.append((run, row))
                continue
            checkpoint = item["checkpoint"]
            if not item["numerical_success"] or not checkpoint:
                raise CampaignError("Numerical completion has no recorded selected checkpoint.")
            evidence["checkpoint_registry"] = _check_selected_registry(root, run, evidence, receipt)
            descriptor = describe_checkpoint_candidate(run, checkpoint)
            source = descriptor["source"]
            if (source["checkpoint_id"] != checkpoint or not source["selected_current"]
                    or not source["locally_reusable"]):
                raise CampaignError("The recorded numerical checkpoint is no longer selected and usable.")
            model = _writer_model(root, run, descriptor, receipt)
            report["candidates"].append({"dataset": dataset, "status": "PROVISIONAL_LOCAL_TEMPLATE",
                "inspection_required": item["inspection_required"], "scientific_warnings": item["scientific_warnings"],
                "source": source, "model": model, "evidence": evidence,
                "source_observations_sha256": descriptor["source_observations"]["artifact"]["sha256"]})
            donors.append((run, descriptor, dataset))
        except (CampaignError, CheckpointCandidateError, OSError, ValueError) as exc:
            report["unavailable"].append({"dataset": dataset, "reason": str(exc)})
    for recipient_run, recipient in recipients:
        for donor_run, descriptor, dataset in donors:
            row = {"donor": dataset, "checkpoint": descriptor["source"]["checkpoint_id"],
                   "prior_donor_use": "UNASSESSED"}
            try:
                comparison = _compare_described_to_recipient(descriptor, donor_run, recipient_run)
                row["dimensions"] = comparison["dimensions"]
            except (CandidateRecipientComparisonError, OSError, ValueError) as exc:
                row["reason"] = str(exc)
            recipient["comparisons"].append(row)
    return report
