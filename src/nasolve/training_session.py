"""A resumable, single-case walkthrough. No structure is adopted by this command."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
from pathlib import Path
from subprocess import TimeoutExpired
import time

from .campaign_process import exclusive_lock, process_alive, run_owned_command
from .config import load_config
from .model_assessment import file_sha256

STAGES = ("place", "build", "repair", "fit")
SCHEMA = "nasolve.899-training/1"


def add_parser(commands):
    parser = commands.add_parser("solve", help="run the calibrated 899-9N training exercise")
    parser.add_argument("example", choices=("899",))
    parser.add_argument("--inputs", type=Path, help="original examples/899/inputs (only at the first step)")
    parser.add_argument("--out", default=Path("899-solve"), type=Path, help="new or previous lab (899-solve)")
    parser.add_argument("--coot", type=Path, help="one-run Coot executable for building search models")
    parser.add_argument("--phenix-root", default=argparse.SUPPRESS, help="one-run Phenix root")
    stop = parser.add_mutually_exclusive_group(required=True)
    stop.add_argument("--through", choices=STAGES, help="run through the named step, resuming checked work")
    stop.add_argument("--auto", action="store_true", help="place once and try up to three different registers by sugar reach")
    stop.add_argument("--check", action="store_true", help="verify saved files without running native jobs")
    parser.epilog = ("Both routes use G1, a −35° bend and working F only. --through uses a taught register. "
                     "Use 'nasolve guide 899' for the assumptions. No manual model or donor is read.")


def _save(path, data):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")


def native(folder, installation, program, arguments, timeout):
    """One bounded native process group. Preserve its command, log and stop evidence."""
    if program not in installation.executables:
        raise ValueError(f"Missing {program} in the selected Phenix installation.")
    command = [str(installation.executables[program]), *arguments]
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("PYTHON", "PHENIX", "LIBTBX", "CONDA", "DYLD"))}
    env.update({name: "1" for name in (
        "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS",
        "PYTHONNOUSERSITE", "NUMEXPR_NUM_THREADS")})
    _save(folder / "request.json", {"command": command, "version": installation.version, "timeout_s": timeout})
    code = run_owned_command(command, cwd=folder, environment=env, log_path=folder / "run.log",
                             timeout_seconds=timeout, on_process=lambda d: _save(folder / "process.json", d))
    if process_alive(json.loads((folder / "process.json").read_bytes())) is not False:
        raise ValueError(f"Unable to verify the stop of {program}. Check {folder}.")
    if code:
        raise ValueError(f"{program} exited {code}. See {folder / 'run.log'}.")


def _step(stage, lab, folder, args, *, choice=None, place=None):
    from . import training_899 as lesson
    from .phenix_runtime import discover_phenix

    if stage == "place":
        from .coot_runtime import discover_coot
        from .phaser import parse_selected_solution_scores

        selection = lesson.prepare(args.inputs or Path("examples/899/inputs"), folder)
        config = load_config()
        coot = discover_coot(config, args.coot)
        phenix = discover_phenix(config, args.phenix_root)
        lesson.build_probes(folder, coot)
        (folder / "phaser.eff").write_text(lesson.search_recipe())
        native(folder, phenix, "phenix.phaser", ["phaser.eff"], 600)
        lesson._read_pose(folder, lesson.read_plan(folder)[1])
        scores = parse_selected_solution_scores((folder / "PHASER.1.pdb").read_text())
        if scores["status"] != "PARSED":
            raise ValueError("The first written Phaser model lacks unambiguous placement scores.")
        return {"selection": selection, "coot": coot.version, "phenix": phenix.version, **scores}
    place = place or lab / "place"
    if stage == "build":
        return lesson.connected_trial(place, folder, choice)
    pairs = lesson.read_plan(place)[2]
    if stage == "repair":
        from .training_geometry import repair

        result = repair(lab / "build/unrepaired.pdb", pairs, folder / "chemistry",
                        phenix_root=args.phenix_root, timeout=900)
        if not result.is_file() or not result.resolve().is_relative_to(folder):
            raise ValueError("The geometry writer did not return a local model.")
        record = json.loads((folder / "chemistry/receipt.json").read_bytes())
        if (not record["stopped"] or record["status"] != "GEOMETRY_WRITTEN"
                or record["output"]["sha256"] != file_sha256(result)):
            raise ValueError("Cannot verify the stopped geometry job and its result.")
        return {"model": str(result.relative_to(folder)), "review": record["review"],
                "converged": record["converged"]}
    from .training_fit import fit

    model = lab / "repair" / _receipt(lab / "repair")["result"]["model"]
    return fit(model, place, folder, pairs, discover_phenix(load_config(), args.phenix_root))


def _files(folder):
    pins = {}
    for p in folder.rglob("*"):
        if p.is_symlink():
            raise ValueError(f"Unexpected symbolic link in the lesson at {p}.")
        if p.is_file() and p.name != ".DS_Store" and p != folder / "complete.json":
            pins[str(p.relative_to(folder))] = file_sha256(p)
    return pins


def _receipt(folder):
    path = folder / "complete.json"
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"Incomplete {folder}. Preserve the logs and use a fresh --out for another attempt.")
    row = json.loads(path.read_bytes())
    saved = row.pop("receipt_sha256", None) if isinstance(row, dict) else None
    if not saved or saved != _digest(row):
        raise ValueError(f"Changed training receipt at {folder}.")
    return row


def _digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, allow_nan=False).encode()).hexdigest()


def _seal(folder, stage, parent, start, result):
    row = dict(schema=SCHEMA, stage=stage, previous=parent, files=_files(folder),
               seconds=time.monotonic()-start, result=result)
    _save(folder / "complete.json", dict(row, receipt_sha256=_digest(row)))
    return row


def _verify(folder, stage, previous):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"Unexpected training folder at {folder}.")
    record = _receipt(folder)
    if (record["schema"] != SCHEMA or record["stage"] != stage or previous != record["previous"]
            or record["files"] != _files(folder) or not record["files"]):
        raise ValueError(f"Changed training files or history at {folder}. Stop and check the original run.")
    if stage == "repair" and record["result"]["model"] not in record["files"]:
        raise ValueError("The returned model is not part of the verified chemistry step.")
    return record


def _history(lab):
    records = []
    previous = None
    for index, stage in enumerate(STAGES):
        folder = lab / stage
        if not folder.exists() and not folder.is_symlink():
            continue
        if len(records) != index:
            raise ValueError(f"Skipped training step at {folder}.")
        record = _verify(folder, stage, previous)
        previous = file_sha256(folder / "complete.json")
        records.append(record)
    return records


def _show(row):
    result = row["result"]
    stage = row["stage"]
    if stage == "place":
        text = (f"Phaser {result['score_kind']} {result['tfz']}, LLG {result['llg']}. "
                "2,228 work, 136 held out. Inspect place/PHASER.1.pdb.")
    elif stage == "build":
        text = (f"{result['assignments']} image assignments. Rebuilt {result['bridges']} phosphates. "
                "Broken attachments expected. Never refine build/unrepaired.pdb directly.")
    elif stage == "repair":
        text = "Geometry output at repair/" + result["model"]
        if "review" in result:
            count = len(result["review"]["beyond_four_widths"])
            text += f". {count} paired distances over four widths."
            if not all(result["converged"]):
                text += " Iteration limit reached. Check chemistry."
    else:
        text = result["summary"]
    print(f"{stage} ({row['seconds']:.1f} s)  {text}")


def _advance(lab, args, stage, previous, **kwargs):
    folder = lab / stage
    folder.mkdir()
    print(f"Starting {stage} in {folder}", flush=True)
    start = time.monotonic()
    result = _step(stage, lab, folder, args, **kwargs)
    record = _seal(folder, stage, previous, start, result)
    _show(record)
    return file_sha256(folder / "complete.json")


def _auto(lab, args):
    from .training_899 import offers, shortlist
    root = lab / "auto"
    place = lab / "place"
    parent = file_sha256(place / "complete.json")
    if root.exists() or root.is_symlink():
        return _verify(root, "auto", parent)
    root.mkdir()
    start = time.monotonic()
    rows = offers(place)
    _save(root / "assignments.json", rows)
    choices = shortlist(rows)
    from .pre_mr_cut_order import ANGSTROM_TIE
    _save(root / "plan.json", {"parent": parent, "order": choices, "tolerance_A": ANGSTROM_TIE})
    plan_digest = file_sha256(root / "plan.json")
    panel = []
    for rank, choice in enumerate(choices, 1):
        trial = root / f"rank-{rank}"
        trial.mkdir()
        print(f"Automatic register {rank} of {len(choices)} · assignment {choice}")
        previous = plan_digest
        for stage in STAGES[1:]:
            previous = _advance(trial, args, stage, previous, choice=choice, place=place)
        linked = plan_digest
        for stage in STAGES[1:]:
            record = _verify(trial / stage, stage, linked)
            linked = file_sha256(trial / stage / "complete.json")
        result = record["result"]
        panel.append(dict(rank=rank, assignment=choice, summary=result["summary"]))
    _verify(place, "place", None)
    if (file_sha256(root / "plan.json") != plan_digest
            or file_sha256(place / "complete.json") != parent
            or _digest(json.loads((root / "assignments.json").read_bytes())) != _digest(rows)):
        raise ValueError("The automatic plan, placement or register assignments changed.")
    return _seal(root, "auto", parent, start, panel)


def _show_panel(auto):
    print("Automatic trials in original reach order. No register or model adopted.")
    for item in auto["result"]:
        print(f"auto/rank-{item['rank']} · assignment {item['assignment']} · {item['summary']}")


def command(args):
    lab = args.out.expanduser().resolve()
    print("899-9N training · G1, 5′ OH, P 65, −35° bend, working amplitudes only.")
    try:
        if args.check:
            if args.inputs or args.coot:
                raise ValueError("Use --check on a saved output only. Omit --inputs and --coot.")
            records = _history(lab)
            if not records:
                raise ValueError(f"No saved training steps in {lab}.")
            for row in records:
                _show(row)
            if (lab / "auto").exists() or (lab / "auto").is_symlink():
                _show_panel(_verify(lab / "auto", "auto", file_sha256(lab / "place/complete.json")))
            return 0
        if lab.exists() and not (lab / "place").is_dir():
            raise ValueError("Choose a fresh --out directory or a previous 899 training run.")
        lab.mkdir(parents=True, exist_ok=True)
        with exclusive_lock(lab / ".training.lock"):
            records = _history(lab)
            if records and (args.inputs or args.coot):
                raise ValueError("Resume uses the verified search. Omit --inputs and --coot or use a new --out.")
            if args.auto:
                print("Automatic trial · up to three distinct registers by projected sugar reach.")
            else:
                print("Guided trial · taught F/B/D register. This choice is specific to 899-9N.")
            for row in records[:1] if args.auto else records:
                _show(row)
            stop = 1 if args.auto else STAGES.index(args.through)+1
            for index in range(len(records), stop):
                previous = file_sha256(lab / STAGES[index-1] / "complete.json") if index else None
                _advance(lab, args, STAGES[index], previous)
                _history(lab)
            if args.auto:
                _show_panel(_auto(lab, args))
            elif max(stop, len(records)) < len(STAGES):
                action = STAGES[max(stop, len(records))]
                print(f"Next, use nasolve solve 899 --through {action} --out {shlex.quote(str(args.out))}")
        return 0
    except ImportError as exc:
        print(f"HOLD · Install NASolve with the topology-fit extra for this exercise. {exc}")
        return 2
    except (ValueError, OSError, RuntimeError, TimeoutExpired, KeyError, TypeError, IndexError) as exc:
        print(f"HOLD · {exc}")
        return 2
