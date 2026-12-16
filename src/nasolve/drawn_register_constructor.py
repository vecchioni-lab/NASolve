"""Construct one cyclic register on an assembled DNA triangle from a NAPrep drawing or a NASolve duplex layout."""
from __future__ import annotations

import argparse
from itertools import islice, permutations
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .automr_input import read_sequence_file
from .fixed_track_ledger import (_assignments, _author_inventory, _bind_ledger, _drawing_tracks,
                                 _verify_identity, _write_json)
from .fixed_track_register import _drawing_paths, preview_register
from .fixed_track_seed import build_register_seed
from .model_assessment import file_sha256
from .nick_register import _snapshot
from .pre_mr_drawing import LAYOUT_SCHEMA, attached_drawing, parse_starts, write_layout
from .pre_mr_parts import _layout
from .topostitch_inspect import _unique_object


class AmbiguousRegister(ValueError):
    """Several drawing assignments fit the sequence evidence."""


class UnmatchedSequence(ValueError):
    """No one-to-one match exists between the source and the drawing."""


def _starts(reference, observed):
    if len(reference) != len(observed):
        return []
    cycle = (reference + reference)[:-1]
    return [i + 1 for i in range(len(reference)) if cycle.startswith(observed, i)]


def _start(centre, options, requested, flag):
    if not options:
        raise ValueError(f"The centre sequence on {centre} does not match a rotation of the design")
    if set(requested) - {centre} or (centre in requested and
                                     (type(requested[centre]) is not int or requested[centre] not in options)):
        raise ValueError(f"The {flag} selection disagrees with the centre sequence or strand name")
    if centre in requested:
        return requested[centre]
    if len(options) != 1:
        raise AmbiguousRegister(f"Possible 5′ positions on {centre}: {options}. Give {flag} {centre}=POSITION.")
    return options[0]


def _chain_binding(drawn, centre, inventory, pins, requested_start):
    residues, by_chain = inventory
    if len(by_chain) != 7:
        raise ValueError("Supply one assembled coordinate model with seven complete nucleotide strands")
    if set(pins) - drawn.keys() or set(pins.values()) - by_chain.keys() or len(set(pins.values())) != len(pins):
        raise ValueError("Use distinct drawing and author chain IDs present in the design and model")
    authors = {}
    for author, sites in by_chain.items():
        names = [residues[site][0].name for site in sites]
        if any(name not in ("DA", "DC", "DG", "DT") for name in names):
            raise ValueError(f"Author chain {author} requires complete canonical DNA")
        authors[author] = "".join(name[1] for name in names)
    centre_options = {author: _starts(drawn[centre], seq) for author, seq in authors.items()}
    eligible = {}
    for strand, sequence in drawn.items():
        if strand == centre:
            choices = {a for a, options in centre_options.items() if options and
                       (centre not in requested_start or requested_start[centre] in options)}
        else:
            choices = {a for a, observed in authors.items() if observed == sequence}
        eligible[strand] = choices & {pins[strand]} if strand in pins else choices
    strands = sorted(drawn)
    matches = (dict(zip(strands, order)) for order in permutations(sorted(authors))
               if all(a in eligible[s] for s, a in zip(strands, order)))
    found = list(islice(matches, 2))
    if not found:
        raise UnmatchedSequence("Source sequences or supplied chain assignments do not match all seven design strands")
    if len(found) > 1:
        choices = ", ".join(f"{s}={'/'.join(sorted(eligible[s]))}" for s in strands if len(eligible[s]) > 1)
        raise AmbiguousRegister(f"Ambiguous source chain assignment ({choices}). Give --chain DRAWING=AUTHOR for known copies.")
    mapping, = found
    return mapping, {s: authors[a] for s, a in mapping.items()}, centre_options[mapping[centre]]


def _design_tracks(stage, original_design, refs, axes, centre, layout_order, accepted, target_starts):
    design = stage / refs["design"]["path"]
    target = stage / refs["target"]["path"]
    card = json.loads(design.read_bytes(), object_pairs_hook=_unique_object)
    if not isinstance(card, dict):
        raise ValueError("Supply a NAPrep pair register or a NASolve duplex layout")
    schema = card.get("schema")
    if schema in ("nasolve.duplex-layout/1", LAYOUT_SCHEMA):
        if axes and list(axes) != card.get("axes"):
            raise ValueError("The given duplex axes disagree with the supplied NASolve layout")
        axes = card.get("axes")
        if layout_order is None and schema == LAYOUT_SCHEMA:
            layout_order = original_design.parent / "target.txt"
        if layout_order is not None:
            refs["layout_order"] = _snapshot(stage, "layout-order", layout_order)
        reference_order = stage / refs.get("layout_order", refs["target"])["path"]
        if schema == LAYOUT_SCHEMA:
            attached = attached_drawing(original_design, card)
            if design.name == "drawing.json":
                raise ValueError("The reviewed layout and its drawing must be separate files")
            design.with_name("drawing.json").write_bytes(attached)
        reference, plans = _layout(reference_order, design, card)
        if schema == "nasolve.duplex-layout/1":
            if not centre or centre in axes or centre not in reference:
                raise ValueError("Give --centre STRAND for the cyclic centre of a physical NASolve layout")
            if accepted:
                raise ValueError("A physical NASolve layout has no NAPrep issue codes to accept")
            tracks = _drawing_tracks(plans, _drawing_paths(reference, centre, 1))
            return reference, centre, axes, tracks
        design = design.with_name("drawing.json")
        reviewed_issues = card["drawing"]["accepted_issues"]
        if accepted and sorted(accepted) != sorted(reviewed_issues):
            raise ValueError("The accepted issues disagree with the reviewed layout")
        accepted = reviewed_issues
    elif layout_order is not None:
        raise ValueError("--layout-order belongs to a NASolve layout with a fingerprinted sequence file")
    if not axes:
        raise ValueError("Supply three directed --axes in cyclic order for the NAPrep drawing")
    folder = stage / "ordered-layout"
    layout = write_layout(target, design, folder, list(axes), "hydroxyl", target_starts, list(accepted))
    _, plans = _layout(folder / "target.txt", folder / "layout.json", layout)
    starts = layout["drawing"]["starts"]
    if len(starts) != 1 or (centre is not None and centre not in starts):
        raise ValueError("Expected one closed centre strand in the original drawing")
    centre, = starts
    source = json.loads(design.read_bytes(), object_pairs_hook=_unique_object)
    drawn = {row["chain"]: row["sequence"] for row in source["strands"]}
    tracks = _drawing_tracks(plans, _drawing_paths(drawn, centre, starts[centre]))
    return drawn, centre, list(axes), tracks


def construct_register(model, design, target, *, rod_shift, out, axes=None, centre=None,
                       layout_order=None, chain_map=None, source_starts=None, target_starts=None,
                       accepted=(), model_number=None):
    """Bind the observed source order, rethread one declared register and publish its measured seed."""
    out, design = Path(out), Path(design)
    if out.exists() or out.is_symlink():
        raise ValueError(f"Choose a new output directory: {out}")
    if type(rod_shift) is not int or rod_shift not in (0, 1, 2):
        raise ValueError("Choose one cyclic rod shift from 0, 1 and 2")
    pins, source_starts, target_starts = dict(chain_map or {}), dict(source_starts or {}), dict(target_starts or {})
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent, prefix=".register-construction-") as temp:
        stage = Path(temp) / "packet"
        sources = {"model": model, "design": design, "target": target}
        refs = {key: _snapshot(stage, key, file) for key, file in sources.items()}
        drawn, centre, axes, tracks = _design_tracks(stage, design, refs, axes, centre, layout_order,
                                                     accepted, target_starts)
        if len(drawn) != 7 or len(axes) != 3:
            raise ValueError("Expected seven strands and three directed duplex axes")
        observed = stage / refs["model"]["path"]
        ordered = stage / refs["target"]["path"]
        target_seqs = read_sequence_file(ordered)
        if target_seqs.keys() != drawn.keys() or any(seq != target_seqs[s] for s, seq in drawn.items() if s != centre):
            raise ValueError("The six open strands in the ordered target must match the design from their 5′ ends")
        target_options = _starts(drawn[centre], target_seqs[centre])
        target_start = _start(centre, target_options, target_starts, "--strand-start")
        inventory = _author_inventory(observed, model_number)
        mapping, sequences, source_options = _chain_binding(drawn, centre, inventory, pins, source_starts)
        source_start = _start(centre, source_options, source_starts, "--source-strand-start")
        ledger = _bind_ledger(observed, axes, centre, source_start, drawn, tracks, mapping, inventory)
        ledger_file = stage / "ledger.json"
        _write_json(ledger_file, ledger)
        source_order = stage / "model-order.fa"
        source_order.write_text("".join(f">{s}\n{seq}\n" for s, seq in sequences.items()), encoding="utf-8")
        identity = preview_register(observed, ledger_file, source_order, rod_shift=0, centre_start=source_start,
                                    model_number=model_number)
        ends = _verify_identity(ledger, identity)
        _write_json(stage / "identity-preview.json", identity)
        written = build_register_seed(observed, ledger_file, ordered, centre_start=target_start, rod_shift=rod_shift,
                                      out=stage / "seed", model_number=model_number)
        for key, path in {"ledger": ledger_file, "model_order": source_order,
                          "identity_preview": stage / "identity-preview.json", "seed_receipt": stage / "seed/seed.json",
                          "seed_model": stage / "seed" / written["written_model"]["file_name"]}.items():
            refs[key] = {"path": path.relative_to(stage).as_posix(), "sha256": file_sha256(path)}
        result = {"schema": "nasolve.drawn-register-construction/1", "status": written["status"],
                  "source_model_number": identity["model_number"], "drawing_to_author_chain": mapping,
                  "supplied_chain_assignments": dict(sorted(pins.items())), "axes": axes, "rod_shift": rod_shift,
                  "centre": centre, "source_centre_start": source_start, "target_centre_start": target_start,
                  "declared_source_starts": source_starts, "declared_target_starts": target_starts,
                  "accepted_issue_options": sorted(accepted),
                  "sequence_compatible_starts": {"source": source_options, "target": target_options},
                  "source_strand_ends": ends, "artifacts": refs,
                  "files": {p.relative_to(stage).as_posix(): file_sha256(p) for p in sorted(stage.rglob("*"))
                            if p.is_file()}}
        _write_json(stage / "construction.json", result)
        if out.exists() or out.is_symlink():
            raise ValueError(f"Destination appeared during construction: {out}")
        stage.rename(out)
    return result


def add_design_arguments(p, *, optional=False):
    mode = {"nargs": "?"} if optional else {}
    p.add_argument("model", type=Path, **mode, help="Assembled seven-strand canonical DNA PDB or mmCIF")
    p.add_argument("design", type=Path, **mode, help="NAPrep drawing pair register or NASolve duplex layout JSON")
    p.add_argument("target", type=Path, **mode, help="Physical ordered strands as chain-labelled FASTA or CHAIN=SEQUENCE")
    add_register_options(p)


def add_register_options(p):
    p.add_argument("--axes", nargs=3, metavar=("FIRST", "SECOND", "THIRD"), help="Cyclic rod order for a drawing")
    p.add_argument("--centre", help="Centre strand in a layout numbered from the reference physical order")
    p.add_argument("--layout-order", type=Path, help="Original sequence file fingerprinted by the NASolve layout")
    p.add_argument("--chain", action="append", default=[], metavar="DRAWING=AUTHOR", help="Resolve a chain assignment")
    p.add_argument("--source-strand-start", action="append", default=[], metavar="CHAIN=POSITION")
    p.add_argument("--strand-start", action="append", default=[], metavar="CHAIN=POSITION", help="Target 5′ end")
    p.add_argument("--accept-issue", action="append", default=[], metavar="CODE", help="Reviewed drawing issue code")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, epilog=(
        "Example in a construction or Doctor folder: nasolve-register-construct --current --rotate 120. "
        "Reassign the three rods on the original sugar track. Crystal coordinates do not spin."))
    add_design_arguments(p, optional=True)
    p.add_argument("--current", type=Path, nargs="?", const=Path("."), metavar="FOLDER",
                   help="Replay this saved case using its original model, drawing and target cut (default here)")
    shift = p.add_mutually_exclusive_group(required=True)
    shift.add_argument("--rod-shift", type=int, choices=(0, 1, 2))
    shift.add_argument("--rotate", type=int, choices=(0, 120, 240),
                       help="Absolute assignment in recorded rod order, equivalent to shifts 0, 1 and 2")
    p.add_argument("--model-number", type=int)
    p.add_argument("--out", type=Path, help="New folder. With --current the default is a sibling CASE-DEGREES")
    args = p.parse_args(argv)
    shift = args.rod_shift if args.rotate is None else args.rotate // 120
    try:
        if args.current is not None:
            from .register_current import rotate_current
            if (args.model or args.design or args.target or args.axes or args.centre is not None
                    or args.layout_order or args.chain or args.source_strand_start or args.strand_start
                    or args.accept_issue or args.model_number is not None):
                p.error("Use --current on its own with a rotation, or specify a complete new construction")
            result, args.out, numbering = rotate_current(args.current, shift * 120, args.out)
        else:
            if not (args.model and args.design and args.target and args.out):
                p.error("Supply MODEL DESIGN TARGET and --out, or use --current [FOLDER]")
            result = construct_register(args.model, args.design, args.target, rod_shift=shift,
                                        out=args.out, axes=args.axes, centre=args.centre, layout_order=args.layout_order,
                                        chain_map=_assignments(args.chain), source_starts=parse_starts(args.source_strand_start),
                                        target_starts=parse_starts(args.strand_start), accepted=args.accept_issue,
                                        model_number=args.model_number)
    except (ValueError, OSError, RuntimeError, ImportError) as exc:
        print(f"Register construction failed: {exc}", file=sys.stderr)
        return 2
    names = [Path(result["artifacts"][key]["path"]).name for key in ("model", "design", "target")]
    print(f"{' · '.join(names)} · model {result['source_model_number']} · {' '.join(result['axes'])} · "
          f"{shift * 120}° on fixed sugar sites. Geometry review required.")
    if args.current is not None:
        axes = result["axes"]
        assigned = " · ".join(f"{r} takes {axes[(i + shift) % 3]}" for i, r in enumerate(axes))
        print(f"Target to original rod · {assigned}. Centre numbering follows {numbering}.")
        print("For separately protected sites, use the comparison-bound seed command instead.")
    print(f"Centre {result['centre']} starts at {result['source_centre_start']} in the source and "
          f"{result['target_centre_start']} in the target. Inspect {args.out / result['artifacts']['seed_model']['path']}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
