"""Run the ordinary numbered PreMR search for explicit, independent drawing experiments."""
from __future__ import annotations

import argparse
import json
import math
import shlex
import shutil
import sys
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from . import premr_birch_sources as audited
from .campaign_process import exclusive_lock, process_alive
from .campaign_records import path_in, read_record, write_record
from .campaigns import CampaignError
from .model_assessment import file_sha256
from .phaser_time import LIMIT_SECONDS, phaser_limit
from .pre_mr import verify_search
from .pre_mr_placements import _run_folder, read_numbered_search, run_search
from .premr_campaign_inputs import check_base, copy_packet, read_batch, stage_prior, stage_sibling
from .premr_campaign_ranks import inspect_run


ROLES = ("duplexes", "whole")
RETRYABLE = {"TIMED_OUT", "NATIVE_FAILED", "INTERRUPTED", "LAUNCH_REVIEW", "BUILD_INTERRUPTED"}


def add_arguments(sub):
    p = sub.add_parser("premr", help="search explicit drawing preparations and retain every native rank")
    p.add_argument("source", type=Path, help="drawing or physical layout manifest, prepared batch, or execution directory")
    p.add_argument("--out", type=Path, help="new execution directory for the manifest or prepared batch")
    p.add_argument("--coot", type=Path, help="Coot executable for a new drawing batch preparation")
    p.add_argument("--build-whole-on-fallback", action="store_true",
                   help="build one connected alternative from the same parts when the duplex search warrants it")
    p.add_argument("--dataset", action="append", help="exact prepared experiment ID, repeat for several")
    p.add_argument("--whole-sibling", action="append", nargs=2, metavar=("ID","WHOLE_CONSTRUCTION"),
                   help="predeclare a verified whole model built from this row's unchanged parts")
    p.add_argument("--existing-run", action="append", nargs=4, metavar=("ID","ROLE","PACKET","RUN"),
                   help="use an equivalent verified numbered run for duplexes or whole")
    p.add_argument("--retry", action="append", nargs=2, metavar=("ID","ROLE"),
                   help="retry only this failed or stopped attempt in a fresh numbered directory")
    p.add_argument("--timeout", type=float, default=LIMIT_SECONDS, metavar="SECONDS",
                   help="seconds per new Phaser search, default and maximum 1200. Warnings at 1 and 10 minutes")
    p.add_argument("--max-new-searches", type=int, help="limit new searches. At 0 a new manifest still prepares Coot parts")
    p.add_argument("--phenix-root", type=Path, default=argparse.SUPPRESS, help="explicit Phenix installation")
    from .premr_private_donors import add_options
    add_options(p)
    p.add_argument("--review-ranks", action="store_true",
                   help="Check written ranks against the drawing and crystal mates, and compare fixed-site "
                        "cyclic registers for complete strand assignments")
    p.add_argument("--json", action="store_true", help="print the complete recorded progress")
    return p


def _declarations(options, cases, *, roles):
    public = {}
    for spec in options or ():
        key = (spec[0], spec[1]) if roles else spec[0]
        if spec[0] not in cases or (roles and spec[1] not in ROLES) or key in public:
            raise ValueError(f"Duplicate or undeclared experiment/role: {key}.")
        public[key] = spec[2:] if roles else spec[1:]
    return public


def _choose(ids, available):
    if ids is None:
        return list(available)
    if len(set(ids)) != len(ids) or not set(ids) <= set(available):
        raise ValueError("Choose distinct exact IDs from the declared drawing experiments.")
    return ids


def _freeze(source, stage, args):
    inputs = dict((s["id"], (s, r)) for s, r in read_batch(source))
    ids = _choose(args.dataset, inputs)
    wholes = _declarations(args.whole_sibling, ids, roles=False)
    priors = _declarations(args.existing_run, ids, roles=True)
    cases = {}
    for case_id in ids:
        spec, row = inputs[case_id]
        case = {"id": case_id, "preparation": row["status"], "roles": {}}
        cases[case_id] = case
        if row["status"] != "READY_FOR_PHASER":
            case["reason"] = row.get("reason", "The preparation requires review.")
            continue
        dest = stage / "cases" / case_id
        duplexes = dest / "duplexes"
        setup = copy_packet(path_in(source, f"datasets/{case_id}/search"), duplexes)
        check_base(duplexes, spec, row, setup)
        case["roles"]["duplexes"] = {"setup_sha256": row["setup_sha256"]}
        case["original_selection"] = setup["work_selection"]
        case["input_sha256"] = row["input_sha256"]
        if case_id in wholes:
            directory = Path(wholes[case_id][0])
            try:
                case["roles"]["whole"] = stage_sibling(dest, directory)
            except (ImportError, KeyError, OSError, RuntimeError, ValueError) as exc:
                case["roles"]["whole"] = {"reason": str(exc), "status": "CONSTRUCTION_REVIEW",
                    "declared_sha256": _digest_if_present(directory / "whole.json")}
        elif args.build_whole_on_fallback:
            from .premr_campaign_build import freeze_builder
            if setup["target_copies"] == 1:
                parts = path_in(source, f"datasets/{case_id}/parts")
                case["roles"]["whole"] = freeze_builder(parts, dest, spec, args.timeout)
            else:
                case["roles"]["whole"] = {"status": "CONSTRUCTION_REVIEW",
                    "reason": "The connected alternative requires one complete target molecule per search."}
        for role in ROLES:
            if (case_id, role) in priors:
                packet, number = priors.pop((case_id, role))
                spec = case["roles"].get(role)
                deferred = role == "whole" and spec is not None and "build_on_fallback" in spec
                if spec is None or (not deferred and not spec.get("setup_sha256")):
                    raise ValueError("A prior run requires a verified role in the same preparation.")
                directory, number = Path(packet), int(number)
                if number <= 0:
                    raise ValueError("The prior run number must be positive.")
                try:
                    if deferred:
                        spec["deferred_prior"] = stage_prior(duplexes, directory, number, deferred=True)
                    else:
                        spec["prior"] = stage_prior(dest / role, directory, number)
                except (KeyError, OSError, RuntimeError, ValueError) as exc:
                    spec.update(status="PRIOR_REVIEW", reason=str(exc),
                        declined_prior={"run": number, "result_sha256":
                            _digest_if_present(_run_folder(directory, number) / "result.json"),
                            "setup_sha256": _digest_if_present(directory / "setup.json")})
    if priors:
        raise ValueError("A prior native run cannot be bound to a held preparation.")
    for name in ("request.json", "batch.json"):
        shutil.copyfile(path_in(source, name), stage / name)
    if hasattr(args, "workflow_binding"):
        selected = args.workflow_binding
    else:
        enabled = getattr(args, "private_donors", None)
        if enabled is None:
            enabled = json.loads((stage / "request.json").read_bytes()).get("private_donors", True)
        request = audited.freeze(Path(args.out).expanduser().absolute(), args, enabled)
        selected = audited.save(stage, request, "execution")
    return write_record(stage / "plan.json", {
        **audited.header(audited.PLAN, selected), "batch_sha256": file_sha256(stage / "batch.json"),
        "request_sha256": file_sha256(stage / "request.json"), "order": ids, "cases": cases,
        "build_whole_on_fallback": args.build_whole_on_fallback,
    })


def _digest_if_present(file):
    return file_sha256(file) if file.is_file() and not file.is_symlink() else None


def _start_or_reopen(source, out, args):
    if not out.exists():
        if args.out is None:
            raise ValueError("Supply --out NEW when starting a prepared batch.")
        if args.retry:
            raise ValueError("A new campaign has no recorded attempt to retry.")
        if (audited.requested(args) and not hasattr(args, "workflow_binding")
                and out.name == "placements" and (out.parent / "workflow.json").exists()):
            raise ValueError("Start the audited placement plan through the enclosing workflow.")
        with TemporaryDirectory(dir=out.parent, prefix=".premr-plan-") as temp:
            stage = Path(temp) / "execution"
            stage.mkdir()
            plan = _freeze(source, stage, args)
            # Publish an explicit opt-out atomically with a resumable execution.
            from .premr_private_donors import remember_policy
            remember_policy(stage, plan, getattr(args, "private_donors", None), published=out)
            datasets = {}
            for case_id, case in plan["cases"].items():
                datasets[case_id] = {role: {"status": spec.get("status","PENDING"), "attempts": []}
                                     for role, spec in case["roles"].items()}
                if not case["roles"]:
                    datasets[case_id]["preparation"] = {"status": "PREPARATION_REVIEW", "next": case["reason"]}
            write_record(stage / "progress.json", {"schema": "nasolve.premr-campaign-progress/1",
                         "plan_sha256": plan["record_sha256"], "datasets": datasets})
            stage.rename(out)
        return plan
    plan = read_record(path_in(out, "plan.json"))
    selected = audited.binding(plan, audited.PLAN)
    if any(file_sha256(path_in(out, name)) != plan[key] for name, key in
           (("request.json","request_sha256"), ("batch.json","batch_sha256"))):
        raise ValueError("The recorded preparation or request changed.")
    if args.out is not None and file_sha256(path_in(source, "batch.json")) != plan["batch_sha256"]:
        raise ValueError("This execution was frozen for a different prepared batch.")
    if audited.redeclared(selected, args):
        if getattr(args, "private_donors", None) is False:
            from .premr_private_donors import remember_policy
            remember_policy(out, plan, False)
        raise ValueError(audited.RESUME)
    if args.build_whole_on_fallback and not plan.get("build_whole_on_fallback"):
        raise ValueError("Requesting a new connected-model alternative requires a fresh campaign.")
    # Repeating the original command is safe. Any new supplied source must be exactly the
    # prior scientific declaration; extra inputs after seeing ranks need a fresh campaign.
    wholes = _declarations(args.whole_sibling, plan["cases"], roles=False)
    for case_id, (directory,) in wholes.items():
        spec = plan["cases"][case_id]["roles"].get("whole", {})
        if (not spec or spec.get("construction_sha256", spec.get("declared_sha256")) !=
                _digest_if_present(Path(directory) / "whole.json")):
            raise ValueError("A different whole construction requires a fresh campaign.")
    for (case_id,role), (directory, number) in _declarations(args.existing_run, plan["cases"], roles=True).items():
        spec = plan["cases"][case_id]["roles"].get(role, {})
        prior = spec.get("prior") or spec.get("deferred_prior") or spec.get("declined_prior", {})
        if (prior.get("run") != int(number)
                or prior.get("setup_sha256") != _digest_if_present(Path(directory) / "setup.json")
                or prior.get("result_sha256") != _digest_if_present(_run_folder(Path(directory), int(number)) / "result.json")):
            raise ValueError("A different prior run requires a fresh campaign.")
    return plan


def _verified_report(packet, sample, current, expected, report, role, prior=False):
    number = sample["run"]
    result_file = _run_folder(current, number) / "result.json"
    saved = sample.get("result_sha256") or (expected.get("result_sha256") if prior else None)
    if saved is not None and saved != file_sha256(result_file):
        raise ValueError("The frozen numbered native result changed.")
    details = inspect_run(packet, current, number, role)
    sample.update(result_sha256=file_sha256(result_file), status=details["status"], stopped_verified=True)
    relative = current.relative_to(packet.parents[2])
    report.update(status=details["status"], result=details, native_packet=str(relative), run=number, selected_rank=None)
    for rank in details["ranks"]:
        common = [str(relative), "--run", str(number), "--rank", str(rank["rank"])]
        rank["pose_command"] = ["nasolve", "premr", "pose", *common]
        if rank["action"] == "INSPECT_COMPLETE_RANK":
            flags = verify_search(packet)["work_selection"]
            rank["handoff_command"] = ["nasolve", "premr", "handoff", *common,
                "--dataset", "<matching NASolve dataset>", "--amplitudes", flags["amplitude"], flags["sigma"],
                "--free-label", flags["flag_label"], "--test-flag-value", str(flags["test_value"])]
    return details


def _resume_attempt(packet, role, report):
    """Reconcile only the exact run allocated for this invocation or its imported writer."""
    if not report["attempts"]:
        return
    for prior in report["attempts"][:-1]:
        if prior.get("result_sha256"):
            number = prior["run"]
            if file_sha256(_run_folder(packet, number) / "result.json") != prior["result_sha256"]:
                raise ValueError("An earlier numbered attempt changed after it was recorded.")
            read_numbered_search(packet, number)
    recent = report["attempts"][-1]
    number = recent.get("run")
    if number is not None and (_run_folder(packet, number) / "result.json").is_file():
        _verified_report(packet, recent, packet, {}, report, role)
    elif recent.get("result_sha256"):
        raise ValueError("The frozen native result is missing.")
    elif recent.get("stopped_verified") or process_alive(recent.get("process")) is False:
        recent["stopped_verified"] = True
        report["status"] = "LAUNCH_REVIEW" if number is None else "INTERRUPTED"
    else:
        report["status"] = "VERIFY_NATIVE_OWNER"


def _launch(packet, role, report, timeout, root, save):
    timeout = phaser_limit(timeout)
    attempt = {"status": "STARTING", "timeout_seconds": timeout, "run": None, "stopped_verified": False}
    report["attempts"].append(attempt)
    report["status"] = "STARTING"
    save()

    def allocated(number):
        attempt.update(run=number, status="ALLOCATED")
        save()

    def started(identity):
        attempt.update(process=identity, status="RUNNING")
        report["status"] = "RUNNING"
        save()

    try:
        run_search(packet, root, timeout, on_request=allocated, on_process=started)
    except BaseException as exc:
        # Nothing native can have launched before run_search's allocation callback returns.
        stopped = attempt["run"] is None or getattr(exc, "stopped_verified", False)
        attempt.update(status="INTERRUPTED", stopped_verified=bool(stopped), reason=str(exc) or type(exc).__name__)
        report["status"] = "INTERRUPTED" if stopped else "VERIFY_NATIVE_OWNER"
        save()
        if isinstance(exc, (KeyboardInterrupt, SystemExit)) or not isinstance(exc, (OSError, ValueError, RuntimeError)):
            raise
        return
    _verified_report(packet, attempt, packet, {}, report, role)


def _verify_role(case, role, spec, record):
    """Reopen the actual writer, including a connected model constructed after the duplex run."""
    if "build_on_fallback" in spec:
        from .premr_campaign_build import reconcile_builder, verify_builder_source
        verify_builder_source(case, spec)
        reconcile_builder(case, spec, record)
    effective = {**spec, **record.get("built", {})}
    if "construction_sha256" in effective:
        from .pre_mr_whole import verify_whole
        construction = path_in(case, effective.get("construction_directory", "construction"))
        if file_sha256(construction / "whole.json") != effective["construction_sha256"]:
            raise ValueError("The frozen whole-construction evidence changed.")
        checked_whole = verify_whole(construction)
    if effective.get("setup_sha256"):
        packet = path_in(case, role)
        if effective["setup_sha256"] != file_sha256(path_in(packet, "setup.json")):
            raise ValueError("The staged PreMR setup changed.")
        setup = verify_search(packet)
        if role == "whole" and checked_whole["search_model"]["sha256"] != setup["bodies"][0]["model"]["sha256"]:
            raise ValueError("The frozen whole construction and staged search model disagree.")
        if "prior" in effective and not record["attempts"]:
            prior = effective["prior"]
            native = path_in(case, prior.get("case_directory", f"{role}/prior"))
            if prior["setup_sha256"] != file_sha256(native / "setup.json"):
                raise ValueError("The prior native inputs changed.")
            _verified_report(packet, {"run": prior["run"]}, native, prior, record, role, prior=True)
        else:
            _resume_attempt(packet, role, record)
    return effective


def _execute_prepared(source, args):
    source = Path(source).expanduser().resolve(strict=True)
    out = (Path(args.out).expanduser() if args.out is not None else source).absolute()
    if out.is_symlink() or (args.out is not None and (out.resolve().is_relative_to(source) or source.is_relative_to(out.resolve()))):
        raise ValueError("Use a separate execution directory outside the prepared batch.")
    if not math.isfinite(args.timeout) or args.timeout <= 0 or (args.max_new_searches is not None and args.max_new_searches < 0):
        raise ValueError("Use a positive finite time limit and a nonnegative new search budget.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with exclusive_lock(out.parent / ("." + out.name + ".premr-campaign.lock")):
        plan = _start_or_reopen(source, out, args)
        from .premr_private_donors import remember_locations, remember_policy
        if remember_policy(out, plan, getattr(args, "private_donors", None)):
            if selected := audited.binding(plan, audited.PLAN):
                audited.verified(out, selected)
            else:
                remember_locations(out, args)
        progress = read_record(path_in(out, "progress.json"))
        if (progress.get("plan_sha256") != plan["record_sha256"] or set(progress["datasets"]) != set(plan["cases"])):
            raise ValueError("The campaign progress belongs to a different plan.")
        ids = _choose(args.dataset, plan["order"])
        retries = _declarations(args.retry, ids, roles=True)
        def save():
            saved = write_record(path_in(out, "progress.json"), progress, replace=True)
            progress["record_sha256"] = saved["record_sha256"]

        if any(role not in plan["cases"][case_id]["roles"] for case_id, role in retries):
            raise ValueError("An explicit retry must name an existing role in this campaign.")

        for case_id, case in plan["cases"].items():
            records = progress["datasets"][case_id]
            for role, spec in case["roles"].items():
                record = records[role]
                _verify_role(path_in(out, f"cases/{case_id}"), role, spec, record)
                if (case_id,role) in retries and record["status"] not in RETRYABLE:
                    raise ValueError(f"No verified stopped failure to retry for {case_id}/{role}.")
        save()
        budget = args.max_new_searches
        blocked = any(r["status"] == "VERIFY_NATIVE_OWNER" for rows in progress["datasets"].values() for r in rows.values())
        for case_id in ids:
            case = plan["cases"][case_id]
            directory = path_in(out, f"cases/{case_id}")
            for role in ROLES:
                spec = case["roles"].get(role)
                if spec is None:
                    continue
                record = progress["datasets"][case_id][role]
                effective = {**spec, **record.get("built", {})}
                if record["status"] in {"PRIOR_REVIEW", "CONSTRUCTION_REVIEW"}:
                    record["next"] = effective.get("reason") or record.get("next")
                    continue
                if role == "whole":
                    duplexes = progress["datasets"][case_id]["duplexes"]
                    trigger = duplexes.get("result", {}).get("fallback_reason")
                    record["trigger"] = trigger
                    if not trigger:
                        record["next"] = "Retain this predeclared sibling until the drawn-duplex outcome warrants it."
                        continue
                retry = (case_id, role) in retries
                if "build_on_fallback" in spec and (not record.get("built") or
                        (retry and record["status"] == "BUILD_INTERRUPTED")):
                    if not blocked and budget != 0 and (record["status"] == "PENDING" or retry):
                        from .premr_campaign_build import run_builder
                        run_builder(directory, spec, record, args.phenix_root, save, args.timeout if retry else None)
                        effective = _verify_role(directory, role, spec, record)
                        blocked = record["status"] == "VERIFY_NATIVE_OWNER"
                        retry = False
                    if not effective.get("setup_sha256") or record["status"] == "PRIOR_REVIEW":
                        if record["status"] in {"CONSTRUCTION_REVIEW", "PRIOR_REVIEW"}:
                            record["next"] = effective.get("reason") or record.get("next")
                        else:
                            record["next"] = _next(record, case_id, role, case)
                        save()
                        continue
                if not effective.get("setup_sha256"):
                    continue
                if not blocked and budget != 0 and (record["status"] == "PENDING" or retry):
                    _launch(path_in(out, f"cases/{case_id}/{role}"), role, record, args.timeout, args.phenix_root, save)
                    blocked = record["status"] == "VERIFY_NATIVE_OWNER"
                    if budget is not None:
                        budget -= 1
                record["next"] = _next(record, case_id, role, case)
                save()
        save()
        return progress


def _next(record, case, role, frozen):
    status = record["status"]
    if status == "PENDING":
        if "build_on_fallback" in frozen["roles"].get(role, {}) and not record.get("built"):
            return "Resume to build and check one connected molecule from this experiment's original Coot duplexes."
        return "Resume this campaign to search its verified original working amplitudes."
    if status == "VERIFY_NATIVE_OWNER":
        return "Inspect the recorded native process and numbered directory; its inactivity is unverified."
    result = record.get("result", {})
    if result.get("fallback_reason") and role == "duplexes":
        if "whole" in frozen["roles"]:
            return "Inspect the directed crossover and packing evidence and the predeclared whole-body sibling."
        return "Supply a verified whole construction from these same parts, or reconstruct the physical strands for a chosen placement."
    if status in RETRYABLE:
        return f"Inspect the numbered log, then use --retry {case!r} {role} with the desired time limit."
    if any(r["action"] == "INSPECT_COMPLETE_RANK" for r in result.get("ranks", [])):
        return "Inspect the listed complete ranks; premr handoff requires an explicit run, rank, matching original dataset and Free R convention."
    if status == "PLACEMENTS_RECORDED":
        return "Inspect each written model and map, the strand paths and crystal images before choosing a rank."
    return "Review the native search evidence and supply a compatible physical placement or another documented hypothesis."


def execute(source, args):
    if not math.isfinite(args.timeout) or args.timeout <= 0 or (args.max_new_searches is not None and args.max_new_searches < 0):
        raise ValueError("Use a positive finite time limit and a nonnegative new search budget.")
    source = Path(source).expanduser().resolve(strict=True)
    if source.is_file() or (source / "workflow.json").is_file():
        from .premr_manifest_campaign import run_manifest_campaign
        return run_manifest_campaign(source, args, _execute_prepared)
    if args.coot is not None:
        raise ValueError("--coot applies when starting from the original drawing manifest.")
    return _execute_prepared(source, args)


def _show_rank_guidance(args, report):
    actions = {
        rank["action"]
        for name, roles in report["datasets"].items() if not args.dataset or name in args.dataset
        for row in roles.values() for rank in row.get("result", {}).get("ranks", []) if rank.get("model")
    }
    if not actions:
        return
    if "INSPECT_COMPLETE_RANK" in actions:
        print("INSPECT_COMPLETE_RANK · Resolve contact and register holds before handoff.")
    else:
        print("Inspect the written ranks and their physical contacts before any handoff.")
    if not args.review_ranks:
        root = Path(args.out or args.source).expanduser().resolve()
        review = ["nasolve", "campaign", "premr", str(root), "--max-new-searches", "0", "--review-ranks"]
        for key in args.dataset or []:
            review.extend(["--dataset", key])
        print("  " + shlex.join(review))


def command(args):
    root = None
    notes = {}
    try:
        # The restraint writer can print progress while constructing a new whole molecule.
        with redirect_stdout(sys.stderr if args.json else sys.stdout):
            report = execute(args.source, args)
            if args.review_ranks and "datasets" in report:
                from .premr_manifest_campaign import executed_campaign_root
                from .premr_rank_review import review_ranks
                root = executed_campaign_root(args.source, args.out)
                reviews = [] if root is None else review_ranks(root, report, args.dataset, notes=None if args.json else notes)
                report = {**report, "rank_reviews": reviews}
            if report.get("schema") == "nasolve.premr-campaign-progress/1":
                from .premr_manifest_campaign import executed_campaign_root
                from .premr_private_donors import advice
                root = executed_campaign_root(args.source, args.out)
                report = {**report, "private_donors": advice(root, args)}
    except (CampaignError, OSError, RuntimeError, KeyError, ValueError) as exc:
        print(f"Drawing campaign: {exc}",file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for name, roles in report["datasets"].items():
            for role,row in roles.items():
                print(f"{name} / {role}: {row['status']} · {row.get('next', '')}")
        if root is not None and report.get("schema") == "nasolve.premr-campaign-progress/1":
            from .pre_mr_batch import show_repeat_option
            from .premr_campaign_inputs import repeat_options
            try:
                for row in repeat_options(root, report["datasets"], args.dataset):
                    show_repeat_option(row, root / "cases" / row["id"] / "duplexes")
            except (OSError, KeyError, ValueError, RuntimeError, ImportError) as exc:
                print(f"Additional repeat guidance unavailable. {exc}", file=sys.stderr)
        _show_rank_guidance(args, report)
        advisory = report.get("private_donors", {})
        if advisory.get("enabled") is False:
            print("Private donor lookup is off for this campaign.")
        if advisory.get("birch_selection"):
            print("Birch advice is limited to the named, audited originals. The shared donor library is off.")
        if advisory.get("receipt"):
            print(f"Private donor comparison: {advisory['status']} · {advisory['receipt']}")
            if "arm_report" in advisory:
                print("Compare the arms · from the placements directory · "
                      + advisory["arm_report"]["relative_path"])
            for case, item in advisory["targets"].items():
                for donor in item["candidates"]:
                    print(f"{case}: consider {donor['source']} · {donor['relation']}")
                    if "arm_comparison" in donor:
                        from .donor_arm_report import arm_text
                        print(arm_text(donor["arm_comparison"]))
        for item in report.get("rank_reviews", []):
            print(f"{item['case']} / {item['role']} rank {item['rank']}: {item['action']} · {item['receipt']}")
            if note := notes.get(item["receipt"]):
                print("  " + note)
            cyclic = item["cyclic_review"]
            if cyclic["status"] == "COMPARED":
                cases = ", ".join(f"{row['degrees']}° {row['status']}" for row in cyclic["candidates"])
                print(f"  Fixed-site registers · {cases} · {cyclic['receipt']}")
                # Keep the machine command relocatable. Only the live terminal uses
                # the current root, so copying it from a different folder also works.
                preview = cyclic["html_argv"]
                paths = [str(root.resolve() / relative) for relative in preview[1:4]]
                page = f"{item['case']}-{item['role']}-run-{item['run']}-rank-{item['rank']}.html"
                print("  Save the view in your current folder. Choose a fresh filename outside the campaign.")
                print("  " + shlex.join([preview[0], *paths, *preview[4:], "--out", page]))
            else:
                print(f"  Fixed-site registers · {cyclic['status']} · {cyclic['reason']}")
    return 0
