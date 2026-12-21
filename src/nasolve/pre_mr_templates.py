"""Read a local, drawing-indexed collection of measured MR templates."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re

from .stitch_window import add_stitch_option, gap_class, stitch_window


def add_template_arguments(parser):
    from .birch_sources import add_source_options
    add_source_options(parser)
    parser.add_argument("--make-source-audit", type=Path, metavar="NEW",
                        help="open all measured cards and write a separate, checksummed curation record")
    parser.add_argument("--source-notes", type=Path, metavar="FILE",
                        help="reviewed identities, parents and coordinate digests for --make-source-audit")
    parser.add_argument("--audit-source", metavar="NAME",
                        help="explain one source decision without opening its coordinates")
    parser.add_argument("library", type=Path, help="local collection directory containing index.json")
    parser.add_argument("--like", help="find neighbours of this drawing or PDB entry and exclude it")
    parser.add_argument("--exclude", action="append", default=[], help="withhold another design, entry or recorded alias")
    parser.add_argument("--check-cards", action="store_true", help="verify returned cards and their linked arm charts")
    parser.add_argument("--compare-arms", nargs=2, metavar=("DONOR", "RECIPIENT"),
                        help="compare two local designs, including any measured arms and crystal images")
    parser.add_argument("--html", action="store_true", help="print a standalone --compare-arms page")
    parser.add_argument("--out", type=Path, metavar="FILE",
                        help="save --html or --json to a new file instead of printing it")
    add_stitch_option(parser)
    parser.add_argument("--json", action="store_true", help="emit the matches as JSON")


def _checked_row(row, root):
    if not isinstance(row, dict):
        raise ValueError("Each template must be an object.")
    strings = ("name", "entry", "topology")
    if any(not isinstance(row.get(k), str) or not row[k].strip() for k in strings):
        raise ValueError("Each template needs a design name, coordinate entry and topology.")
    aliases = row.get("equivalent_entries")
    if not isinstance(aliases, list) or any(not isinstance(v, str) or not v.strip() for v in aliases):
        raise ValueError("Supply the equivalent coordinate entries as a list.")
    spans = row.get("partition_bp")
    if not isinstance(spans, list) or len(spans) != 3 or any(type(v) is not int or v < 1 for v in spans):
        raise ValueError("Supply three positive, ordered paired lengths along the 5′ to 3′ arm.")
    if type(row.get("axis_nt")) is not int or row["axis_nt"] < sum(spans):
        raise ValueError("The entire arm must contain all three paired intervals.")
    limit = row.get("resolution_A")
    if type(limit) not in (float, int) or not math.isfinite(limit) or limit <= 0:
        raise ValueError("Supply the positive diffraction resolution of the donor.")
    ref = row.get("card")
    if not isinstance(ref, dict) or not isinstance(ref.get("relative_path"), str):
        raise ValueError("Each template must identify its local design card.")
    path = Path(ref["relative_path"])
    if not path.parts or path.is_absolute() or ".." in path.parts or not (root / path).resolve().is_relative_to(root):
        raise ValueError("A template card must be inside its collection.")
    if not isinstance(ref.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", ref["sha256"]):
        raise ValueError("Each design card needs a SHA-256 digest.")
    return {key.casefold() for key in (row["name"], row["entry"], *aliases)}


def find_templates(library, *, like=None, exclude=(), check_cards=False, policy=None):
    """Compare directed arm lengths within a curated topology, using index metadata alone."""
    root = Path(library).resolve()
    index = json.loads((root / "index.json").read_text(encoding="utf-8"))
    if not isinstance(index, dict) or index.get("schema") != "nasolve.mr-template-library/1":
        raise ValueError("Supply a local NASolve MR template library, version 1.")
    rows = index.get("templates")
    if not isinstance(rows, list) or not rows:
        raise ValueError("The template library needs at least one design.")
    names = {}
    needs_arms = index.get("collection") == "Birch Design Library" and index.get("edition") == 4
    for row in rows:
        keys = _checked_row(row, root)
        if needs_arms and not isinstance(row.get("arm_comparison"), dict):
            raise ValueError(f"Missing Birch arm chart reference for {row['name']}.")
        if keys & names.keys():
            raise ValueError("A design, entry or alias identifies more than one card.")
        names.update((key, row) for key in keys)

    def lookup(key):
        if key.casefold() not in names:
            hint = (" For a catalogue motif outside the curated template index, use "
                    "--compare-arms MOTIF_KEY OTHER_KEY with the exact drawing keys.") if needs_arms else ""
            raise ValueError(f"Unknown template name, entry or alias: {key}" + hint)
        return names[key.casefold()]

    target = lookup(like) if like is not None else None
    withheld = {lookup(key)["name"] for key in exclude}
    if target is not None:
        withheld.add(target["name"])
    matches = []
    for row in rows:
        if row["name"] in withheld or (target is not None and row["topology"] != target["topology"]):
            continue
        if policy is not None and not policy.allows(row):
            continue
        record = dict(row)
        if target is not None:
            left, middle, right = row["partition_bp"]
            tl, tm, tr = target["partition_bp"]
            record["differences_bp"] = [abs(row["axis_nt"] - target["axis_nt"]),
                                        abs(middle - tm), abs(left - tl) + abs(right - tr)]
        if check_cards and policy:
            policy.check_files(root, row)
        elif check_cards:
            from .birch_arms import verify_chart_digest
            ref = row["card"]
            raw = (root / ref["relative_path"]).read_bytes()
            if hashlib.sha256(raw).hexdigest() != ref["sha256"]:
                raise ValueError(f"Changed design card digest for {row['name']}.")
            verify_chart_digest(root, row)
        matches.append(record)
    if target is not None:
        matches.sort(key=lambda r: (r["differences_bp"], r["resolution_A"], r["name"]))
        previous = None
        rank = 0
        for row in matches:
            if row["differences_bp"] != previous:
                rank += 1
                previous = row["differences_bp"]
            row["drawing_rank"] = rank
    return matches


def _arm_hint(row):
    """Use returned index fields only. An excluded target may have no files here."""
    ref = row.get("arm_comparison")
    if not isinstance(ref, dict):
        return None
    unpaired = row["axis_nt"] - sum(row["partition_bp"])
    parts = [f'{row["axis_nt"]} nt', f'{unpaired} unpaired nt']
    if ref.get("space_group"):
        parts.append(str(ref["space_group"]))
    observed = ref.get("observed_partition_bp")
    if isinstance(observed, list) and observed != row["partition_bp"]:
        parts.append("observed " + "/".join(map(str, observed)) + " bp")
    angles = ref.get("end_angles_deg")
    windows = ("3", "5", "7")
    if isinstance(angles, dict) and all(type(angles.get(k)) in (int, float)
                                        and math.isfinite(angles[k]) for k in windows):
        parts.append("3/5/7-pair angles " + " / ".join(f"{angles[k]:.1f}°" for k in windows))
    return " · ".join(parts)


def report_templates(args):
    from .pre_mr_pose import show_or_save

    from .birch_sources import make_audit, source_policy

    if args.make_source_audit:
        if (args.source_audit or args.exclude_family or args.original_only or args.audit_source or args.like
                or args.exclude or args.out or args.compare_arms or args.html or args.json or args.check_cards
                or args.stitch_max is not None):
            raise ValueError("Create the source audit separately. Curation opens every indexed template.")
        audit = make_audit(args.library, args.make_source_audit, args.source_notes)
        print(f"Checked {sum('quality' in r for r in audit['sources'].values())} measured templates. "
              f"Saved {len(audit['sources'])} source records to {args.make_source_audit}.")
        if args.source_notes is None:
            print("Inventory only. Supply --source-notes with a fresh output to enable reviewed donors.")
        return 0
    if args.source_notes:
        raise ValueError("Use --source-notes only with --make-source-audit.")
    policy = source_policy(args, args.library, [*args.exclude, *([args.like] if args.like is not None else [])])
    if args.out is not None and not (args.json or args.html):
        raise ValueError("Choose --json or --html with --out.")
    if args.audit_source is not None:
        if args.compare_arms or args.html or args.check_cards or args.stitch_max is not None:
            raise ValueError("Inspect one Birch source separately from reading its arm files.")
        report = policy.report(args.audit_source)
        if args.json:
            show_or_save(json.dumps(report, indent=2, ensure_ascii=False), args.out)
        else:
            print(report["entry"], "ELIGIBLE" if report["eligible"] else "HOLD")
            for key, row in report["lineage"].items():
                print(f"  {key} · {row['kind']} · {', '.join(row['families'])} · {row['basis']}")
            for reason in report["reasons"]:
                print(f"  {reason}")
        return 0
    if args.compare_arms:
        if policy:
            raise ValueError("A retrospective --compare-arms opens both models. Run separately from source exclusions.")
        from .birch_arms import compare_library
        if args.like or args.exclude or (args.json and args.html):
            raise ValueError("Compare two named arms separately from a shortlist. Choose one output format.")
        limits = stitch_window(args.stitch_max)
        result = compare_library(args.library, args.compare_arms)
        # The individual measurements stay bound to their original cards. Only
        # classify the listed long spans, never infer unmeasured recipient bonds.
        result["stitch"] = {"limits": limits}
        for role in ("source", "recipient"):
            measured = (result[role] or {}).get("measurement", {})
            rows = measured.get("long_links")
            result["stitch"][role] = (None if rows is None else
                                      [gap_class(r["O3_P_A"], limits) for r in rows])
        if args.json:
            show_or_save(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False), args.out)
        else:
            from .donor_arm_report import arm_page, arm_text
            show_or_save(arm_page([result]) if args.html else arm_text(result), args.out)
        return 0
    if args.stitch_max is not None:
        raise ValueError("Use --stitch-max with --compare-arms DONOR RECIPIENT.")
    if args.html:
        raise ValueError("Use --html with --compare-arms DONOR RECIPIENT.")
    rows = find_templates(args.library, like=args.like, exclude=() if policy else args.exclude,
                          check_cards=args.check_cards, policy=policy)
    if args.json:
        show_or_save(json.dumps(rows, indent=2, ensure_ascii=False), args.out)
    else:
        have_arms = False
        for row in rows:
            spans = "/".join(map(str, row["partition_bp"]))
            differences = (f"  rank {row['drawing_rank']}  Δ " + "/".join(map(str, row["differences_bp"]))
                           if args.like else "")
            print(f"{row['name']}  {row['entry']}  {spans} bp  {row['resolution_A']:g} Å"
                  f"{differences}  {row['card']['relative_path']}")
            if hint := _arm_hint(row):
                print("  " + hint)
                have_arms = True
        if args.like:
            print("Δ gives the differences in arm length, middle paired length and the two ordered flanks combined.")
        if policy and not rows:
            print("No eligible templates. Use --audit-source NAME to see the reasons.")
        if have_arms and not policy:
            print("For retrospective inspection of both designs, use --compare-arms DONOR RECIPIENT --html.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    add_template_arguments(parser)
    try:
        report_templates(parser.parse_args())
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")
