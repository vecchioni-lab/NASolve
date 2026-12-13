"""Bind an assembled seven-strand DNA model to the tracks of a reviewed NAPrep duplex layout."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from .fixed_track_register import _drawing_paths, _model_residues, preview_register
from .model_assessment import file_sha256
from .nick_catcher import _name, _read_model
from .pre_mr_drawing import LAYOUT_SCHEMA, attached_drawing
from .pre_mr_parts import _layout
from .topostitch_inspect import _unique_object


def _assignments(values):
    mapping = {}
    for value in values:
        parts = value.split("=")
        if len(parts) != 2 or not all(parts) or any(part.strip() != part for part in parts):
            raise ValueError("Use --chain DRAWING=AUTHOR once for each drawing strand")
        chain, author = parts
        if chain in mapping:
            raise ValueError(f"Drawing strand {chain} was assigned more than once")
        mapping[chain] = author
    return mapping


def _write_json(path, content):
    path.write_text(json.dumps(content, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def _author_inventory(model, model_number):
    try:
        import gemmi
    except ImportError as exc:
        raise RuntimeError("Install NASolve[topology] to import a fixed-track ledger") from exc

    _, selected = _read_model(model, model_number, gemmi)
    by_chain = defaultdict(list)
    # Preserve the observed 5′→3′ file order, including insertion codes and numbering gaps.
    residues = _model_residues(selected, gemmi)
    for author_site in residues:
        by_chain[author_site[0]].append(author_site)
    return residues, by_chain


def _drawing_tracks(plans, paths):
    return {paths[site["strand"]][site["position"] - 1]: [plan["axis"], site["side"], site["slot"]]
            for plan in plans for site in plan["sites"]}


def _bind_ledger(model, axes, centre, source_start, drawn, tracks, mapping, inventory):
    if set(mapping) != set(drawn):
        raise ValueError("Give one explicit author-chain assignment for each of the seven named drawing strands")
    if any(not isinstance(author, str) or not author.strip() for author in mapping.values()):
        raise ValueError("Give a nonempty author chain for each drawing strand")
    if len(set(mapping.values())) != 7:
        raise ValueError("Each drawing strand requires a distinct author chain")
    paths = _drawing_paths(drawn, centre, source_start)
    residues, by_chain = inventory
    if set(by_chain) != set(mapping.values()):
        raise ValueError("Author-chain assignments must cover every nucleotide chain in the selected model")
    for chain, author in mapping.items():
        if len(by_chain[author]) != len(paths[chain]):
            raise ValueError(f"Author chain {author} nucleotide count disagrees with drawing strand {chain}")
        first_residue, _ = residues[by_chain[author][0]]
        if any(_name(atom) in {"P", "OP1", "OP2", "OP3"} for atom in first_residue):
            raise ValueError(f"First author site on {author} carries phosphate atoms; this layout requires 5′ OH")

    sites = []
    for chain, path in sorted(paths.items()):
        for position, drawing_site in enumerate(path, 1):
            sites.append({"drawing": list(drawing_site), "track": tracks[drawing_site],
                          "model": list(by_chain[mapping[chain]][position - 1])})
    return {"schema": "nasolve.fixed-track-ledger/1", "model_sha256": file_sha256(model),
            "rods": axes, "centre": centre, "source_centre_start": source_start,
            "drawing_sequences": drawn, "five_prime": dict.fromkeys(drawn, "OH"), "sites": sites}


def _make_ledger(model, layout, target, mapping, model_number):
    card = json.loads(layout.read_bytes(), object_pairs_hook=_unique_object)
    if not isinstance(card, dict) or card.get("schema") != LAYOUT_SCHEMA:
        raise ValueError(f"A reviewed {LAYOUT_SCHEMA} with its original drawing and physical target is required")
    drawing = json.loads(attached_drawing(layout, card), object_pairs_hook=_unique_object)
    physical_sequences, plans = _layout(target, layout, card)
    starts = card["drawing"]["starts"]
    if len(physical_sequences) != 7 or len(plans) != 3 or len(starts) != 1:
        raise ValueError("Expected seven physical strands, three directed duplex axes and one closed drawing strand")
    centre, = starts
    drawn = {row["chain"]: row["sequence"] for row in drawing["strands"]}
    paths = _drawing_paths(drawn, centre, starts[centre])
    ledger = _bind_ledger(model, card["axes"], centre, starts[centre], drawn, _drawing_tracks(plans, paths),
                          mapping, _author_inventory(model, model_number))
    return ledger, card


def _verify_identity(ledger, preview):
    n = len(ledger["sites"])
    if not preview["same_material_on_fixed_sites"] or preview["conserved_edges"] != n - 7:
        raise ValueError("Source identity failed for the ordered residues, phosphates or directed backbone joins")
    for row in preview["sites"]:
        if row["old_phosphate"] and row["old_phosphate_atoms"] != ["P", "OP1", "OP2"]:
            raise ValueError(f"Internal site {row['model']} requires a complete incoming P, OP1 and OP2 group")
    paths = _drawing_paths(ledger["drawing_sequences"], ledger["centre"], ledger["source_centre_start"])
    author = {tuple(row["drawing"]): row["model"] for row in ledger["sites"]}
    ends = {}
    for chain, path in paths.items():
        first, last = path[0], path[-1]
        five = preview["five_prime_sites"][chain]
        if five["model"] != author[first] or five["group"] != "OH" or five["old_phosphate_atoms"]:
            raise ValueError(f"The observed 5′ end disagrees with the hydroxyl layout at {first}")
        ends[chain] = {"five_prime": {"drawing": list(first), "author": author[first], "group": "OH"},
                       "three_prime": {"drawing": list(last), "author": author[last]}}
    centre = ends[ledger["centre"]]
    expected_cut = [centre["three_prime"]["author"], centre["five_prime"]["author"]]
    if preview["centre_cut"]["model_sites"] != expected_cut or preview["centre_cut"]["raw_O3_to_existing_P_A"] is not None:
        raise ValueError("The observed centre 3′→5′ seam disagrees with the layout")
    return ends


def build_ledger(model_path, layout_path, chain_map, out, *, model_number=None):
    """Publish a checksummed source packet, ledger and verified identity preview to a new directory."""
    model_path, layout_path, out = map(Path, (model_path, layout_path, out))
    if out.exists() or out.is_symlink():
        raise ValueError(f"Output path already exists: {out}")
    inputs = {"model": model_path, "layout": layout_path, "drawing": layout_path.parent / "drawing.json",
              "target": layout_path.parent / "target.txt"}
    if any(inputs[key].is_symlink() or not inputs[key].is_file() for key in ("layout", "drawing", "target")):
        raise ValueError("The layout packet needs its regular local layout, drawing.json and target.txt")
    hashes = {key: file_sha256(path) for key, path in inputs.items()}
    with TemporaryDirectory(prefix=".register-ledger-", dir=out.parent) as temp:
        stage = Path(temp) / "packet"
        sources = stage / "sources"
        sources.mkdir(parents=True)
        (sources / "model").mkdir()
        files = {"model": sources / "model" / model_path.name, "drawing": sources / "drawing.json",
                 "layout": sources / "layout.json", "target": sources / "target.txt"}
        for key, path in files.items():
            shutil.copyfile(inputs[key], path)
            if file_sha256(path) != hashes[key]:
                raise ValueError(f"The source {key} changed during the copy")
        ledger, card = _make_ledger(files["model"], files["layout"], files["target"], chain_map, model_number)
        files["ledger"] = stage / "ledger.json"
        _write_json(files["ledger"], ledger)
        identity = preview_register(files["model"], files["ledger"], files["target"], rod_shift=0,
                                    centre_start=ledger["source_centre_start"], model_number=model_number)
        ends = _verify_identity(ledger, identity)
        files["identity_preview"] = stage / "identity-preview.json"
        _write_json(files["identity_preview"], identity)
        manifest = {"schema": "nasolve.fixed-track-ledger-import/1",
                    "artifacts": {k: {"path": p.relative_to(stage).as_posix(), "sha256": file_sha256(p)}
                                  for k, p in files.items()},
                    "model_number": identity["model_number"], "drawing_to_author_chain": dict(sorted(chain_map.items())),
                    "source_centre_start": ledger["source_centre_start"], "drawing_register": card["drawing"],
                    "sites": len(identity["sites"]), "conserved_edges": identity["conserved_edges"],
                    "strand_ends": ends}
        _write_json(stage / "manifest.json", manifest)
        if any(file_sha256(path) != hashes[key] for key, path in inputs.items()):
            raise ValueError("A source changed while verifying the physical ledger")
        if out.exists() or out.is_symlink():
            raise ValueError(f"Output path already exists: {out}")
        stage.rename(out)
    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="Assembled canonical DNA PDB or mmCIF")
    parser.add_argument("layout", type=Path, help="Reviewed layout JSON beside its drawing.json and target.txt")
    parser.add_argument("--chain", action="append", required=True, metavar="DRAWING=AUTHOR",
                        help="Explicit assignment; repeat once per drawing strand")
    parser.add_argument("--model-number", type=int, help="Select a coordinate model in a multi-model file")
    parser.add_argument("--output", type=Path, required=True, help="New directory for the portable packet")
    args = parser.parse_args(argv)
    try:
        manifest = build_ledger(args.model, args.layout, _assignments(args.chain),
                                args.output, model_number=args.model_number)
    except (ValueError, OSError, RuntimeError, ImportError) as exc:
        print(f"Register ledger failed: {exc}", file=sys.stderr)
        return 2
    print(f"{manifest['sites']} author residues, {manifest['conserved_edges']} conserved joins, "
          f"seven verified 5′ hydroxyl ends. Wrote {args.output / 'ledger.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
