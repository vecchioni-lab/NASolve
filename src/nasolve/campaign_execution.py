"""Foreground sequential execution over an immutable schema-1 campaign plan."""

from __future__ import annotations

import os
import subprocess
import uuid
from pathlib import Path
from typing import Callable, Any

from .campaign_process import exclusive_lock, process_alive, run_job
from .phaser_time import PhaserClock, phaser_limit
from .campaign_records import (
    ACCEPTED, EXECUTION, STAGES, artifact, job_relative, now, path_in, read_job,
    read_receipt, read_record, run_path, write_record,
)
from .campaigns import CampaignError, campaign_status, _stage_plan
from .campaign_policy import workflow_policy, default_endpoint, continuation_warning, INSPECTION_WARNING


def _new_state(plan: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": 1, "plan_fingerprint": plan["fingerprint"],
        "state": "PLANNED", "created_utc": now(), "updated_utc": now(),
        "datasets": [{
            "id": entry["id"], "status": entry["status"], "diagnostic": entry["diagnostic"],
            "attempts": [], "run": None, "next_stage": "preflight",
            "checkpoint": None, "numerical_success": False, "inspection_required": False,
        } for entry in plan["datasets"]],
    }


def _load_state(root: Path, plan: dict[str, Any]) -> dict[str, Any] | None:
    path = path_in(root, EXECUTION + "/state.json")
    if not path.exists():
        if path_in(root, EXECUTION + "/datasets").exists():
            raise CampaignError("Execution history exists without its state record; inspect before recovery")
        return None
    state = read_record(path)
    if (type(state.get("schema_version")) is not int or state["schema_version"] != 1
            or state.get("plan_fingerprint") != plan["fingerprint"]
            or not isinstance(state.get("datasets"), list)
            or not all(isinstance(item, dict) for item in state["datasets"])
            or [item.get("id") for item in state["datasets"]]
            != [item["id"] for item in plan["datasets"]]):
        raise CampaignError("Execution state does not match the frozen campaign plan")
    if type(state.get("private_donors_enabled", True)) is not bool:
        raise CampaignError("Malformed campaign private-donor policy")
    for item in state["datasets"]:
        attempts = item.get("attempts")
        if not isinstance(attempts, list):
            raise CampaignError("Malformed execution attempt history")
        for number, attempt in enumerate(attempts, 1):
            if (not isinstance(attempt, dict) or type(attempt.get("number")) is not int
                    or attempt["number"] != number):
                raise CampaignError("Malformed execution attempt numbering")
    # Displayed status is derived from live receipts and may differ from this
    # saved summary; do not attach the saved record's digest to derived fields.
    state.pop("record_sha256", None)
    return state


def _save(root: Path, state: dict[str, Any]) -> None:
    state["updated_utc"] = now()
    write_record(path_in(root, EXECUTION + "/state.json"), state, replace=True)


def _job_activity(directory: Path, job: dict[str, Any]) -> bool | None:
    completed = directory / "process-finished.json"
    if completed.exists():
        record = read_record(completed)
        if record.get("job_sha256") != job["record_sha256"]:
            raise CampaignError("Process completion belongs to another job")
        return False
    for name in ("process.json", "worker-process.json"):
        if (directory / name).exists():
            return process_alive(read_record(directory / name))
    # The coordinator may have died between spawn and identity publication.
    # Lack of a PID is not evidence that the scientific process has stopped.
    return None


def _report_unchanged(root: Path, last: dict[str, Any]) -> None:
    snapshot = last.get("run_report_snapshot")
    if snapshot is None or last.get("run") is None:
        raise CampaignError("Completed stage has no checksummed run report")
    actual = artifact(root, last["run"] + "/report.json")
    if any(actual[key] != snapshot[key] for key in ("sha256", "size")):
        raise CampaignError("Run report changed outside the recorded campaign stages")


def _recover_completions(root: Path, plan: dict[str, Any], state: dict[str, Any]) -> None:
    """Persist verified recovery under the controller lock for future relocation."""
    for item in state["datasets"]:
        for attempt in item["attempts"]:
            for stage in STAGES:
                directory = path_in(root, job_relative(item["id"], attempt["number"], stage))
                finished = directory / "process-finished.json"
                if finished.exists() or not (directory / "result.json").exists():
                    continue
                try:
                    job = read_job(root, directory / "job.json", plan)
                    if _job_activity(directory, job) is not False:
                        continue
                    receipt = read_receipt(root, directory, job)
                    with exclusive_lock(path_in(root, item["id"] + "/.nasolve-campaign.lock")):
                        write_record(finished, {
                            "job_sha256": job["record_sha256"], "return_code": None,
                            "finished_utc": now(), "recovered_from_receipt": receipt["record_sha256"],
                        })
                except (CampaignError, OSError, ValueError, KeyError, TypeError):
                    # The normal read-only reconciliation reports the blocker.
                    continue


def _inspect_attempt(root: Path, plan: dict[str, Any], item: dict[str, Any]) -> list[dict[str, str]]:
    item.update(run=None, checkpoint=None, last_stage_receipt=None, next_stage="preflight", numerical_success=False,
                inspection_required=False, live_process=False, scientific_warnings=[], preparation_notes=[],
                provisional=workflow_policy(plan["preset"]["policy"])["mode"] == "full-auto",
                provisional_selection=None)
    if not item["attempts"]:
        item.update(status="DISCOVERED", diagnostic="Ready for scientific preflight")
        return []
    attempt = item["attempts"][-1]["number"]
    dependencies = []
    last = None
    for stage in STAGES:
        directory = path_in(root, job_relative(item["id"], attempt, stage))
        if not (directory / "job.json").exists():
            if directory.exists() and any(directory.iterdir()):
                raise CampaignError(f"Incomplete {stage} job publication; inspect the retained attempt")
            if stage == "refine-doctor" and last is not None:
                _report_unchanged(root, last)
                if last.get("status") == "AUTOREFINE_READY":
                    item.update(
                        status="SOLVED", next_stage=None, numerical_success=True,
                        inspection_required=True,
                        diagnostic="Numerical refinement criteria passed; inspect the model and maps before approval",
                    )
                    return dependencies
                if last.get("status") == "AUTOREFINE_REVIEW":
                    item.update(
                        status="AWAITING_INSPECTION", next_stage="refine-doctor",
                        numerical_success=False, inspection_required=True,
                        diagnostic=(
                            "Refinement review is eligible for explicit campaign Refine Doctor; "
                            "run with --through refine-doctor to continue"
                        ),
                    )
                    return dependencies
            if last is not None:
                _report_unchanged(root, last)
            item.update(status="PAUSED" if last else "DISCOVERED", next_stage=stage,
                        inspection_required=last is not None and item["provisional"],
                        diagnostic=f"Ready to continue at {stage}" if last else "Ready for scientific preflight")
            return dependencies
        job = read_job(root, directory / "job.json", plan)
        if job.get("dependencies") != dependencies or job.get("run") != item["run"]:
            raise CampaignError("Campaign job has an inconsistent run or dependency lineage")
        activity = _job_activity(directory, job)
        if activity is not False:
            item.update(status="RUNNING" if activity is True else "AWAITING_INSPECTION",
                        live_process=activity is True, next_stage=stage, inspection_required=True,
                        diagnostic=(f"{stage} worker or its descendants are still running" if activity is True
                                    else f"Cannot establish that the {stage} worker stopped; inspect its process record"))
            allocation = directory / "allocation.json"
            if allocation.exists():
                record = read_record(allocation)
                if record.get("job_sha256") != job["record_sha256"]:
                    raise CampaignError("Run allocation belongs to another job")
                run_path(root, item["id"], record["run"])
                item["run"] = record["run"]
            return dependencies
        # A worker can finish writing a result while its group is still
        # running. The coordinator's verified deadline takes precedence.
        finished = directory / "process-finished.json"
        completion = read_record(finished) if finished.exists() else {}
        if completion.get("timed_out") or not (directory / "result.json").exists():
            reason = completion.get("runner_error")
            item.update(status="AWAITING_INSPECTION", next_stage=stage, inspection_required=True,
                        diagnostic=f"{stage}: {reason or 'interrupted without a complete receipt'}; retry explicitly in a new run")
            allocation = directory / "allocation.json"
            if allocation.exists():
                record = read_record(allocation)
                if record.get("job_sha256") != job["record_sha256"]:
                    raise CampaignError("Run allocation belongs to another job")
                run_path(root, item["id"], record["run"])
                item["run"] = record["run"]
            return dependencies
        receipt = read_receipt(root, directory, job)
        item["last_stage_receipt"] = {"stage": stage, "record_sha256": receipt["record_sha256"]}
        trial_warning = continuation_warning(plan["preset"]["policy"], stage, receipt)
        continuable_review = (
            stage == "autorefine" and receipt["status"] == "AUTOREFINE_REVIEW"
        )
        if finished.exists() and (receipt["status"] in ACCEPTED[stage] or continuable_review or trial_warning is not None):
            return_code = completion.get("return_code")
            recovered = completion.get("recovered_from_receipt") == receipt["record_sha256"]
            if not recovered and (type(return_code) is not int or return_code != 0):
                raise CampaignError("Worker exited unsuccessfully despite an accepted stage receipt")
        item.update(run=receipt.get("run"), checkpoint=receipt.get("checkpoint"), diagnostic=receipt["message"])
        item["attempts"][-1]["run"] = item["run"]
        for note in receipt.get("preparation_notes", []):
            if note not in item["preparation_notes"]:
                item["preparation_notes"].append(note)
        for warning in receipt.get("scientific_warnings", []):
            if warning not in item["scientific_warnings"]:
                item["scientific_warnings"].append(warning)
        if trial_warning is not None:
            if trial_warning not in item["scientific_warnings"]:
                item["scientific_warnings"].append(trial_warning)
            dependencies.append({"job_sha256": job["record_sha256"],
                                 "receipt_sha256": receipt["record_sha256"]})
            last = receipt
            continue
        if continuable_review:
            if (receipt.get("run") is None or not isinstance(receipt.get("checkpoint"), str)
                    or receipt.get("selected_as_current") is not False):
                raise CampaignError("Refinement review cannot enter Doctor without a preserved review checkpoint")
            dependencies.append({
                "job_sha256": job["record_sha256"],
                "receipt_sha256": receipt["record_sha256"],
            })
            last = receipt
            continue
        if receipt["status"] not in ACCEPTED[stage]:
            status = "NO_SOLUTION" if receipt["status"] == "MR_FAILED" else (
                "AWAITING_INSPECTION" if receipt["status"] in {"MR_REVIEW", "AUTOSOL_REVIEW", "AUTOSOL_WARNING", "AUTOREFINE_REVIEW", "AUTOREFINE_ANOMALOUS_FALLBACK"}
                else "BLOCKED")
            item.update(status=status, next_stage=None, inspection_required=True)
            return dependencies
        if receipt.get("run") is None:
            raise CampaignError("Accepted stage has no allocated run")
        if stage == "autorefine" and (receipt.get("selected_as_current") is not True
                                      or not isinstance(receipt.get("checkpoint"), str)):
            raise CampaignError("Accepted refinement has no selected checkpoint")
        dependencies.append({"job_sha256": job["record_sha256"], "receipt_sha256": receipt["record_sha256"]})
        last = receipt
        if stage == "refine-doctor":
            selection = receipt.get("provisional_selection")
            if selection is not None:
                if (not workflow_policy(plan["preset"]["policy"])["select_recommendation"]
                        or not isinstance(selection, dict)
                        or receipt["status"] != "REFINE_DOCTOR_RECOMMEND"
                        or selection.get("user_approved") is not False
                        or selection.get("selected_checkpoint") != receipt.get("recommended_checkpoint")
                        or receipt.get("checkpoint") != receipt.get("recommended_checkpoint")):
                    raise CampaignError("Unapproved or inconsistent automatic checkpoint selection")
                item.update(status="SOLVED", next_stage=None, numerical_success=True,
                            inspection_required=True, provisional=True,
                            provisional_selection=selection, diagnostic=INSPECTION_WARNING)
            else:
                item.update(status="AWAITING_INSPECTION", next_stage=None,
                            numerical_success=False, inspection_required=True,
                            diagnostic=receipt["message"])
            return dependencies
    assert last is not None
    _report_unchanged(root, last)
    item.update(status="SOLVED", next_stage=None, numerical_success=True, inspection_required=True,
                diagnostic="Numerical refinement criteria passed; inspect the model and maps before approval")
    return dependencies


def _reconcile_entry(root: Path, plan: dict[str, Any], entry: dict[str, Any], item: dict[str, Any]) -> None:
    if entry["id"] != item["id"]:
        raise CampaignError("Campaign integrity scope differs from the execution dataset")
    try:
        _inspect_attempt(root, plan, item)
        if entry["status"] == "BLOCKED":
            item.update(status="BLOCKED", diagnostic=entry["diagnostic"], next_stage=None)
        elif plan["integrity_issues"] or entry["integrity"] != "OK":
            item.update(status="BLOCKED", diagnostic="Frozen input integrity failed: " + "; ".join(
                plan["integrity_issues"] + entry["integrity_issues"]), next_stage=None)
    except (CampaignError, OSError, ValueError, KeyError, TypeError) as exc:
        item.update(status="BLOCKED", next_stage=None, diagnostic=str(exc), inspection_required=True)


def _summarize_state(state: dict[str, Any]) -> None:
    statuses = {item["status"] for item in state["datasets"]}
    state["state"] = (
        "RUNNING" if "RUNNING" in statuses else
        "PAUSED" if statuses & {"DISCOVERED", "PAUSED"} else
        "COMPLETE_WITH_FLAGS" if (statuses - {"SOLVED"} or
            any(item.get("scientific_warnings") for item in state["datasets"])) else "COMPLETE"
    )


def _reconcile(root: Path, plan: dict[str, Any], state: dict[str, Any]) -> None:
    if [entry["id"] for entry in plan["datasets"]] != [item["id"] for item in state["datasets"]]:
        raise CampaignError("Full campaign reconciliation requires the complete dataset list")
    for entry, item in zip(plan["datasets"], state["datasets"]):
        _reconcile_entry(root, plan, entry, item)
    _summarize_state(state)


def _execution_result(root: Path, plan: dict, state: dict | None) -> dict:
    result = dict(plan, execution=state)
    if state is not None:
        from .campaign_private_donors import private_donor_shortlist
        result["private_donors"] = private_donor_shortlist(root, state)
    return result


def execution_status(root: Path) -> dict[str, Any]:
    """Read-only integrity and progress, including detached or interrupted jobs."""
    root = root.expanduser().resolve()
    plan = campaign_status(root)
    state = _load_state(root, plan)
    if state is not None:
        _reconcile(root, plan, state)
        request = path_in(root, EXECUTION + "/pause.json")
        if request.exists():
            pause = read_record(request)
            if pause.get("plan_fingerprint") != plan["fingerprint"]:
                raise CampaignError("Pause request belongs to another campaign plan")
            state["pause_requested"] = True
    return _execution_result(root, plan, state)


def request_pause(root: Path) -> dict[str, Any]:
    """Request a stop at the next stage boundary; never signal saved PIDs."""
    root = root.expanduser().resolve()
    plan = campaign_status(root)
    write_record(path_in(root, EXECUTION + "/pause.json"), {
        "schema_version": 1, "plan_fingerprint": plan["fingerprint"], "requested_utc": now(),
    }, replace=True)
    result = execution_status(root)
    if result["execution"] is None:
        result["execution"] = _new_state(plan)
    result["execution"].update(state="PAUSE_REQUESTED", pause_requested=True)
    return result


def _start_attempt(item: dict[str, Any], reason: str) -> None:
    item["attempts"].append({"number": len(item["attempts"]) + 1, "created_utc": now(),
                             "reason": reason, "run": None})
    item.update(status="DISCOVERED", next_stage="preflight", run=None, checkpoint=None,
                diagnostic="Ready for a new immutable run", inspection_required=False,
                numerical_success=False)


def retry_dataset(root: Path, dataset: str) -> dict[str, Any]:
    """Schedule a new run; preserve all earlier attempts and scientific outputs."""
    root = root.expanduser().resolve()
    plan = campaign_status(root)
    if dataset not in {entry["id"] for entry in plan["datasets"]}:
        raise CampaignError(f"Dataset {dataset!r} is not in the frozen plan")
    path_in(root, EXECUTION).mkdir(parents=True, exist_ok=True)
    with exclusive_lock(path_in(root, EXECUTION + "/campaign.lock")):
        state = _load_state(root, plan)
        if state is None:
            raise CampaignError("No campaign execution exists to retry")
        item = next(item for item in state["datasets"] if item["id"] == dataset)
        if not item["attempts"]:
            raise CampaignError("Dataset has no attempt to retry; use campaign run")
        entry = next(entry for entry in plan["datasets"] if entry["id"] == dataset)
        if plan["integrity_issues"] or entry["integrity"] != "OK" or entry["status"] == "BLOCKED":
            raise CampaignError("Restore frozen input integrity before retrying; a retry cannot change the plan")
        with exclusive_lock(path_in(root, dataset + "/.nasolve-campaign.lock")):
            # Check every previous attempt: none may still have a live writer.
            for attempt in item["attempts"]:
                for stage in STAGES:
                    directory = path_in(root, job_relative(dataset, attempt["number"], stage))
                    if (directory / "job.json").exists():
                        job = read_job(root, directory / "job.json", plan)
                        if _job_activity(directory, job) is not False:
                            raise CampaignError("Cannot retry while a previous worker may still be running")
            _start_attempt(item, "explicit retry")
            state["state"] = "PAUSED"
            _save(root, state)
    return execution_status(root)


def _runnable(item: dict[str, Any], through: str) -> bool:
    if item["status"] in {"DISCOVERED", "PAUSED"}:
        return True
    return (
        through == "refine-doctor"
        and item["status"] == "AWAITING_INSPECTION"
        and item.get("next_stage") == "refine-doctor"
    )


def execute_campaign(
    root: Path, *, datasets: tuple[str, ...] | None = None, through: str | None = None,
    phenix_root: str | None = None, progress: Callable[[str], None] | None = None,
    private_donors: bool | None = None, expected_fingerprint: str | None = None,
) -> dict[str, Any]:
    """Execute eligible datasets sequentially, continuing only from verified receipts."""
    if os.name != "posix":
        raise CampaignError("Campaign execution currently requires macOS or Linux (POSIX process groups)")
    if through is not None and through not in STAGES:
        raise CampaignError(f"Unknown campaign stop stage: {through}")
    root = root.expanduser().resolve()
    plan = campaign_status(root)
    if expected_fingerprint is not None and plan["fingerprint"] != expected_fingerprint:
        raise CampaignError("The campaign fingerprint changed after planning. No jobs started.")
    if through is None:
        through = default_endpoint(plan["preset"]["policy"])
    known = {entry["id"] for entry in plan["datasets"]}
    selected = known if datasets is None else set(datasets)
    if not selected or not selected <= known:
        raise CampaignError("Select at least one exact dataset name from the frozen plan")
    if plan["integrity_issues"]:
        raise CampaignError("Frozen preset integrity failed: " + "; ".join(plan["integrity_issues"]))
    tell = progress or (lambda message: None)
    path_in(root, EXECUTION).mkdir(parents=True, exist_ok=True)
    with exclusive_lock(path_in(root, EXECUTION + "/campaign.lock")):
        state = _load_state(root, plan) or _new_state(plan)
        if private_donors is not None:
            if type(private_donors) is not bool:
                raise CampaignError("private_donors must be true or false")
            state["private_donors_enabled"] = private_donors
            _save(root, state)
        _recover_completions(root, plan, state)
        _reconcile(root, plan, state)
        if any(item.get("live_process") for item in state["datasets"]):
            raise CampaignError("A previous campaign worker is still running; inspect campaign status")
        pause_path = path_in(root, EXECUTION + "/pause.json")
        # A new foreground invocation explicitly resumes a previously paused campaign.
        if pause_path.exists():
            pause_path.unlink()
        _save(root, state)
        stopped = False
        for item in state["datasets"]:
            if item["id"] not in selected or not _runnable(item, through):
                continue
            if not item["attempts"]:
                _start_attempt(item, "initial execution")
                _save(root, state)
            while item["next_stage"] is not None and STAGES.index(item["next_stage"]) <= STAGES.index(through):
                if pause_path.exists():
                    stopped = True
                    break
                # Recheck this dataset, its dependencies and all shared resources.
                # Full collection audits remain at entry/exit and explicit status.
                plan = _stage_plan(root, item["id"])
                _reconcile_entry(root, plan, plan["datasets"][0], item)
                _summarize_state(state)
                if not _runnable(item, through):
                    break
                stage = item["next_stage"]
                dependencies = _inspect_attempt(root, plan, item)
                attempt = item["attempts"][-1]["number"]
                relative = job_relative(item["id"], attempt, stage)
                directory = path_in(root, relative)
                timeout = phaser_limit() if stage == "phaser" else None
                job = write_record(directory / "job.json", {
                    **({"timeout_seconds": timeout} if timeout is not None else {}),
                    "schema_version": 1, "plan_fingerprint": plan["fingerprint"],
                    "launch_id": str(uuid.uuid4()), "dataset": item["id"], "attempt": attempt,
                    "stage": stage, "run": item["run"], "phenix_root": phenix_root,
                    "dependencies": dependencies, "created_utc": now(),
                })
                item.update(status="RUNNING", diagnostic=f"Running {stage}")
                state["state"] = "RUNNING"
                _save(root, state)
                tell(f"{item['id']}: {stage} started; log: {directory / 'worker.log'}")

                clock = PhaserClock(timeout, f"{item['id']} Phaser stage") if timeout is not None else None

                def record_process(identity: dict[str, Any]) -> None:
                    write_record(directory / "process.json", dict(identity, job_sha256=job["record_sha256"]), replace=True)
                    if clock is not None:
                        clock.warn()

                try:
                    return_code = run_job(directory / "job.json", on_process=record_process,
                                          on_heartbeat=record_process, timeout_seconds=timeout)
                    write_record(directory / "process-finished.json", {
                        "job_sha256": job["record_sha256"], "return_code": return_code, "finished_utc": now(),
                    })
                except subprocess.TimeoutExpired as exc:
                    if not getattr(exc, "stopped_verified", False):
                        raise CampaignError("Cannot verify that the timed-out worker stopped") from exc
                    reason = f"Phaser timed out after {timeout:g} seconds"
                    write_record(directory / "process-finished.json", {
                        "job_sha256": job["record_sha256"], "return_code": 124,
                        "finished_utc": now(), "runner_error": reason, "timed_out": True,
                    })
                    tell(f"{item['id']}: {reason}. Inspect the partial log before retrying.")
                    break
                except KeyboardInterrupt as exc:
                    if getattr(exc, "stopped_verified", False):
                        write_record(directory / "process-finished.json", {
                            "job_sha256": job["record_sha256"], "return_code": 130,
                            "finished_utc": now(), "interrupted": True,
                        })
                    stopped = True
                    tell(f"{item['id']}: interrupted {stage}; partial work retained for inspection")
                    break
                except CampaignError as exc:
                    if getattr(exc, "stopped_verified", False):
                        write_record(directory / "process-finished.json", {
                            "job_sha256": job["record_sha256"], "return_code": 127,
                            "finished_utc": now(), "runner_error": str(exc),
                        })
                    item.update(status="AWAITING_INSPECTION", next_stage=None,
                                diagnostic=str(exc), inspection_required=True)
                    tell(f"{item['id']}: {exc}")
                    break
                _reconcile_entry(root, plan, plan["datasets"][0], item)
                _summarize_state(state)
                _save(root, state)
                tell(f"{item['id']}: {item['status']}; {item['diagnostic']}")
                # Honor the same endpoint-aware eligibility as entry/resume:
                # a new refinement REVIEW can enter explicitly requested Doctor.
                if not _runnable(item, through):
                    break
            _save(root, state)
            if stopped:
                break
        plan = campaign_status(root)
        _reconcile(root, plan, state)
        if stopped:
            state["state"] = "PAUSED"
        _save(root, state)
        return _execution_result(root, plan, state)


__all__ = ["execute_campaign", "execution_status", "request_pause", "retry_dataset"]
