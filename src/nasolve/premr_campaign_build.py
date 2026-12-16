"""Construct the one predeclared connected alternative after a measured search outcome."""
from __future__ import annotations

import json
from pathlib import Path

from .campaign_process import process_alive
from .campaign_records import path_in
from .model_assessment import file_sha256
from .pre_mr import verify_search
from .pre_mr_drawing import parse_starts
from .pre_mr_parts import select_parts
from .pre_mr_whole import build_whole
from .pre_mr_whole_input import copy_parts
from .premr_campaign_inputs import match_prior, stage_sibling


def freeze_builder(source, case, request, timeout):
    """Preserve the original Coot parts, physical cut and axes before any placements."""
    setup = verify_search(case / "duplexes")
    if setup.get("bent_bodies"):
        raise ValueError("The whole fallback builds from original parts and cannot reproduce the submitted bends.")
    parts = case / "parts"
    copy_parts(source, parts)
    proof = select_parts(parts, None)[2]
    if proof != setup["parts_source"]:
        raise ValueError("The candidate Coot parts differ from the prepared search.")
    recipe = {"parts_manifest_sha256": proof["manifest_sha256"], "axes": request["axes"],
              "starts": parse_starts(request.get("strand_starts", [])), "regularize": True,
              "timeout_seconds": min(300.0, timeout)}
    if "layout" in request:
        # Physical ordinals already start at the declared 5′ end, even for identical repeats.
        recipe.update(centre=request["centre"], starts={request["centre"]: 1})
    return {"build_on_fallback": recipe}


def verify_builder_source(case, receipt):
    parts = path_in(case, "parts")
    if (file_sha256(parts / "parts.json") != receipt["build_on_fallback"]["parts_manifest_sha256"]
            or select_parts(parts, None)[2] != verify_search(case / "duplexes")["parts_source"]):
        raise ValueError("The frozen construction parts or their physical register changed.")
    return parts


def _finish(case, receipt, record, construction):
    built = stage_sibling(case, construction, keep_in_place=True)
    if "setup_sha256" in built and "deferred_prior" in receipt:
        prior = receipt["deferred_prior"]
        previous = path_in(case, prior["case_directory"])
        try:
            match_prior(case / "whole", previous)
        except (KeyError, OSError, RuntimeError, ValueError) as exc:
            built.update(status="PRIOR_REVIEW", reason=str(exc))
        else:
            built["prior"] = prior
    record["built"] = built
    record["status"] = built.get("status", "PENDING")


def _incomplete(construction, attempt):
    # The public whole builder publishes the requested directory before spawning
    # Phenix. Its native process record belongs to this specific attempt.
    identity = path_in(construction, "native/process.json")
    if attempt.get("stopped_verified"):
        return "BUILD_INTERRUPTED"
    if identity.is_file():
        process = json.loads(identity.read_bytes())
        attempt["process"] = process
        if process_alive(process) is False:
            attempt["stopped_verified"] = True
            return "BUILD_INTERRUPTED"
        return "VERIFY_NATIVE_OWNER"
    if not (construction / "native/plan.json").exists():
        # regularize_body writes its plan before it can launch a new process.
        attempt["stopped_verified"] = True
        return "BUILD_INTERRUPTED"
    return "VERIFY_NATIVE_OWNER"


def reconcile_builder(case, receipt, record):
    attempts = record.get("build_attempts", [])
    for earlier in attempts[:-1]:
        if earlier.get("construction_sha256"):
            original = path_in(case, earlier["directory"]) / "whole.json"
            if file_sha256(original) != earlier["construction_sha256"]:
                raise ValueError("A recorded earlier whole-construction receipt changed.")
    if not attempts:
        return
    attempt = attempts[-1]
    construction = path_in(case, attempt["directory"])
    if record.get("built"):
        if record["status"] == "VERIFY_NATIVE_OWNER" and _incomplete(construction, attempt) == "BUILD_INTERRUPTED":
            record["built"]["status"] = record["status"] = attempt["status"] = "BUILD_INTERRUPTED"
        return
    if (construction / "whole.json").is_file():
        _finish(case, receipt, record, construction)
        attempt.update(status=record["status"] if record["status"] != "PENDING" else record["built"]["construction_status"],
                       construction_sha256=record["built"]["construction_sha256"],
                       stopped_verified=record["status"] != "VERIFY_NATIVE_OWNER")
    elif record["status"] != "CONSTRUCTION_REVIEW":
        record["status"] = attempt["status"] = _incomplete(construction, attempt)


def run_builder(case, receipt, record, phenix_root, save, retry_timeout=None):
    recipe = receipt["build_on_fallback"]
    parts = verify_builder_source(case, receipt)
    attempts = record.setdefault("build_attempts", [])
    number = len(attempts) + 1
    relative = f"whole-builds/attempt_{number:03d}"
    timeout = recipe["timeout_seconds"] if retry_timeout is None else min(300.0, retry_timeout)
    output = path_in(case, relative)
    if output.exists():
        raise ValueError("The next whole-construction attempt directory is already occupied.")
    record.pop("built", None)
    attempts.append({"number": number, "directory": relative, "status": "BUILDING", "timeout_seconds": timeout})
    record["status"] = "BUILDING"
    save()
    try:
        build_whole(output, parts=parts, axes=recipe["axes"], starts=recipe["starts"], centre=recipe.get("centre"),
                    regularize=True, phenix_root=phenix_root, timeout=timeout)
    except (ImportError, KeyError, OSError, RuntimeError, ValueError) as exc:
        if not output.exists():
            record["status"] = "CONSTRUCTION_REVIEW"
            attempts[-1].update(status=record["status"], stopped_verified=True)
        else:
            attempts[-1]["stopped_verified"] = bool(getattr(exc, "stopped_verified", False))
            record["status"] = attempts[-1]["status"] = _incomplete(output, attempts[-1])
        record["next"] = str(exc)
    else:
        reconcile_builder(case, receipt, record)
    save()
