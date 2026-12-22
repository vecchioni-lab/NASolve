"""Short names for the existing lab operations. Never choose a partner by distance."""
from __future__ import annotations

import json
from pathlib import Path
import shlex
import sys


def add_commands(commands, autorefine, checkpoint_list):
    refine = commands.add_parser("refine", help="inspect or continue an ordinary refinement")
    modes = refine.add_subparsers(dest="refine_action", required=True)
    modes.add_parser("status", parents=[checkpoint_list], add_help=False,
                     help="list the active run's checkpoints (checkpoints list)")
    modes.add_parser("continue", parents=[autorefine], add_help=False,
                     help="one AutoRefine round, current checkpoint, five cycles by default",
                     description="Same as nasolve autorefine. Use nasolve refine status to check the parent first.")

    sticky = commands.add_parser("sticky", help="review explicit sticky ends")
    ends = sticky.add_subparsers(required=True).add_parser("end", help="check or propose one end contact")
    actions = ends.add_subparsers(dest="end_action", required=True)
    check = actions.add_parser("check", help="read the stated sites in one crystal image",
                               description="Geometry only. The model defaults to your current checkpoint.",
                               epilog="For maps and multiple edges see nasolve-topostitch-chi --help.")
    check.add_argument("left", metavar="LEFT", help="ordered sites, e.g. A:1,2")
    check.add_argument("right", metavar="RIGHT", help="paired order, e.g. B:2,1")
    check.add_argument("image", metavar="OP", help="operation on RIGHT, e.g. x+1,y,z or op=-x,-y,z")
    check.add_argument("--out", default=Path("sticky-end"), type=Path, help="fresh review directory")
    fit = actions.add_parser("force", help="propose bounded end motion from a reviewed fit request",
                             description="Use the pairing, operator and limits in the request. Print a proposal "
                                         "only. No changes to coordinates, restraints or checkpoints.",
                             epilog="For separate files see nasolve-topostitch-fit --help.")
    fit.add_argument("folder", type=Path, default=Path("."), nargs="?",
                     help="folder containing model.pdb, discovery.json, registration.json and fit.json")
    for action in (check, fit):
        group = action.add_mutually_exclusive_group()
        group.add_argument("--model", type=Path, help="explicit coordinate file")
        group.add_argument("--run", type=Path, help="read an explicit ordinary run")
        if action is fit:
            group.add_argument("--current", action="store_true", help="use the active checkpoint as the model")
        action.add_argument("--from", dest="checkpoint", help="checkpoint ID or bookmark on the run")


def _model(args):
    from .checkpoints import checkpoint_record, read_registry, resolve_checkpoint
    from .cli import _workspace_run, load_config

    if args.model:
        if args.checkpoint:
            raise ValueError("Choose either --model or a checkpoint with --from.")
        return args.model
    if args.end_action == "force" and not (args.current or args.run or args.checkpoint):
        return args.folder / "model.pdb"
    run = _workspace_run(args.run, load_config())
    _, registry = read_registry(run)
    entry = resolve_checkpoint(registry, args.checkpoint)
    record = checkpoint_record(entry, run)
    if not record.model or not (entry.get("model") or {}).get("sha256"):
        raise ValueError("The selected checkpoint needs a checksum-bound model. Use --model for an explicit file.")
    print(f"Reading {record.checkpoint_id} in {run}", file=sys.stderr)
    return record.model


def sticky_end(args):
    try:
        model = _model(args)
        if args.end_action == "check":
            from .topostitch_chi import main

            argv = [str(model), "--edge", args.left, args.right, args.image, "--out", str(args.out)]
            print("Equivalent command  " + shlex.join(["nasolve-topostitch-chi", *argv]), file=sys.stderr)
            return main(argv)
        from .topostitch_fit import fit_end_placement

        discovery = args.folder / "discovery.json"
        registration = args.folder / "registration.json"
        request = args.folder / "fit.json"
        argv = ["nasolve-topostitch-fit", str(model), str(discovery),
                "--registration", str(registration), "--request", str(request)]
        print("Proposal only  " + shlex.join(argv), file=sys.stderr)
        proposal = fit_end_placement(model, discovery, registration_path=registration, request_path=request)
        print(json.dumps(proposal, indent=2, sort_keys=True, allow_nan=False))
        return 0
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        print(f"Sticky end review stopped. {exc}", file=sys.stderr)
        return 2
