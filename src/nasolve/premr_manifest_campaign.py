"""Start the ordinary drawing preparation and ranked search from one lab manifest."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import premr_birch_sources as audited
from .campaign_process import exclusive_lock
from .campaign_records import path_in, read_record, write_record
from .model_assessment import file_sha256
from .pre_mr_batch import _request, prepare_batch
from .pre_mr_placements import _run_folder


SCHEMA = audited.WORKFLOW


def executed_campaign_root(source, out=None):
    """Locate the verified placements directory after either normal campaign entry."""
    root = Path(out if out is not None else source).expanduser().resolve(strict=True)
    workflow = path_in(root, "workflow.json")
    if workflow.is_file():
        record = read_record(workflow)
        audited.binding(record, SCHEMA)
        root = path_in(root, record["execution"])
        if not root.exists():
            return None
    plan = read_record(path_in(root, "plan.json"))
    audited.binding(plan, audited.PLAN)
    return root


def _extras(args, ids):
    from .premr_campaign import _declarations, _digest_if_present
    wholes = _declarations(args.whole_sibling, ids, roles=False)
    priors = _declarations(args.existing_run, ids, roles=True)
    choices = {}
    for name, (directory,) in wholes.items():
        choices.setdefault(name, {})["whole_construction"] = _digest_if_present(Path(directory) / "whole.json")
    for (name, role), (directory, number) in priors.items():
        number = int(number)
        if number <= 0:
            raise ValueError("The prior run number must be positive.")
        directory = Path(directory)
        choices.setdefault(name, {})[role] = {"run": number, "setup": _digest_if_present(directory / "setup.json"),
                     "result": _digest_if_present(_run_folder(directory, number) / "result.json")}
    return choices


def _partial(root, workflow):
    file = path_in(root, "prepared/batch.json")
    rows = json.loads(file.read_bytes())["datasets"] if file.is_file() else []
    detail = {row["id"]: f"{row['status']} at {row['stage']}" for row in rows}
    return {"schema": SCHEMA, "status": "PREPARATION_INTERRUPTED", "datasets": {
        name: {"preparation": {"status": "PREPARATION_INTERRUPTED", "next":
            f"Saved preparation: {detail.get(name, 'no row written')}. Verify that the earlier Coot process "
            "has stopped, preserve this directory and prepare in a fresh --out directory."}}
        for name in workflow["order"]}}


def run_manifest_campaign(source, args, execute_prepared):
    from .premr_campaign import _choose
    from .premr_private_donors import workflow_preference
    original = source.is_file()
    if original and args.out is None:
        raise ValueError("Supply --out NEW to prepare and search the drawing manifest.")
    if not original and args.out is not None:
        raise ValueError("Resume the existing drawing workflow directory without a new --out.")
    root = Path(args.out).expanduser().absolute() if original else source
    if root.is_symlink() or (root == source and original):
        raise ValueError("Use a new workflow directory for the drawing manifest.")
    root.parent.mkdir(parents=True, exist_ok=True)
    with exclusive_lock(root.parent / ("." + root.name + ".drawing-workflow.lock")):
        ledger = path_in(root, "workflow.json")
        if not root.exists():
            if args.retry:
                raise ValueError("A new campaign has no recorded attempt to retry.")
            request_bytes = source.read_bytes()
            requested = _request(request_bytes)
            private_donors = getattr(args, "private_donors", None)
            if private_donors is None:
                private_donors = json.loads(request_bytes).get("private_donors", True)
            ids = _choose(args.dataset, [row["id"] for row in requested])
            extras = _extras(args, ids)
            selection = audited.freeze(root, args, private_donors)
            root.mkdir()
            identity = audited.header(SCHEMA, audited.save(root, selection, "workflow"))
            workflow = write_record(ledger, {**identity, "request_sha256": file_sha256(source),
                "order": ids, "supplemental_inputs": extras, "build_whole_on_fallback": args.build_whole_on_fallback,
                "private_donors": private_donors,
                "initial_timeout": args.timeout, "preparation": "prepared", "execution": "placements"})
        else:
            workflow = read_record(ledger)
            selected = audited.binding(workflow, SCHEMA)
            if original and workflow["request_sha256"] != file_sha256(source):
                raise ValueError("The workflow belongs to a different drawing manifest.")
            if audited.redeclared(selected, args):
                if getattr(args, "private_donors", None) is False:
                    workflow_preference(root, workflow, False)
                raise ValueError(audited.RESUME)
        intake_privacy = workflow_preference(root, workflow, getattr(args, "private_donors", None))
        prepared = path_in(root, workflow["preparation"])
        placements = path_in(root, workflow["execution"])
        if not prepared.exists():
            if not original:
                raise ValueError("Repeat the original manifest command to start its unwritten preparation.")
            prepare_batch(source, prepared, args.coot)
        request = path_in(prepared, "request.json")
        if request.is_file() and file_sha256(request) != workflow["request_sha256"]:
            raise ValueError("The prepared experiments differ from the original drawing manifest.")
        report = path_in(prepared, "batch.json")
        if not report.is_file() or json.loads(report.read_bytes()).get("status") == "IN_PROGRESS":
            return _partial(root, workflow)
        if not request.is_file():
            raise ValueError("The original drawing manifest is missing from the completed preparation.")
        nested = argparse.Namespace(**vars(args))
        nested.workflow_binding = audited.binding(workflow, SCHEMA)
        if placements.exists():
            plan = read_record(path_in(placements, "plan.json"))
            if (audited.binding(plan, audited.PLAN) != nested.workflow_binding
                    or plan["batch_sha256"] != file_sha256(report) or plan["request_sha256"] != workflow["request_sha256"]
                    or plan["order"] != workflow["order"]
                    or bool(plan.get("build_whole_on_fallback")) != workflow["build_whole_on_fallback"]):
                raise ValueError("The placement plan no longer matches this drawing preparation and its declared choices.")
            # An interrupted pause can commit the workflow preference before
            # acquiring the placements lock. Carry a stop into the locked child
            # on resume. A plain enabled parent must never unpause a child.
            if not intake_privacy:
                nested.private_donors = False
            nested.out = None
            return execute_prepared(placements, nested)
        if args.dataset is not None and args.dataset != workflow["order"]:
            raise ValueError("The first placement plan must include the initially declared experiments.")
        if args.build_whole_on_fallback and not workflow["build_whole_on_fallback"]:
            raise ValueError("A new alternative requires a fresh workflow.")
        if _extras(args, workflow["order"]) != workflow["supplemental_inputs"]:
            raise ValueError("Repeat the initially declared --whole-sibling and --existing-run sources before the first search.")
        nested.private_donors = intake_privacy
        nested.dataset = workflow["order"]
        nested.timeout = workflow["initial_timeout"]
        nested.build_whole_on_fallback = workflow["build_whole_on_fallback"]
        nested.out = placements
        return execute_prepared(prepared, nested)
