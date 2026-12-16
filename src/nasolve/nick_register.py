"""Compare phosphate difference density and possible strand orders on fixed duplex tracks."""
from __future__ import annotations

import argparse
from contextlib import nullcontext
from hashlib import sha256
from itertools import permutations
import json
import math
import os
from pathlib import Path
import sys
import tempfile

from . import __version__
from .campaign_process import exclusive_lock
from .fixed_track_register import UnmatchedTrackSlot, preview_register
from .fixed_track_seed import build_register_seed
from .model_assessment import file_sha256
from .nick_catcher import scan_nicks
from .topostitch_inspect import _unique_object


def _json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def _snapshot(root, role, source):
    # Bound the I/O buffer and digest the same byte stream as the local copy.
    # The source path never supplies a later computation: all readers use the copy.
    source = Path(source)
    if not source.is_file():
        raise ValueError(f"Expected a regular {role} file: {source}")
    rel = Path("inputs", role, source.name)
    dest = root / rel
    dest.parent.mkdir(parents=True)
    digest = sha256()
    with source.open("rb") as original, dest.open("xb") as copy:
        before = os.fstat(original.fileno())
        for data in iter(lambda: original.read(1024 * 1024), b""):
            copy.write(data)
            digest.update(data)
        after = source.stat()
    if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns):
        raise ValueError(f"The {role} file changed while copying")
    return {"path": rel.as_posix(), "sha256": digest.hexdigest(), "bytes": before.st_size}


def _orders(rods, reversed_orders):
    cyclic = [rods[i:] + rods[:i] for i in range(3)]
    for i, order in enumerate(cyclic):
        yield f"shift-{i}", order, i
    if reversed_orders:
        for i, order in enumerate(order for order in permutations(rods) if list(order) not in cyclic):
            yield f"reversed-{i + 1}", list(order), None


def _terminals(preview, ledger):
    original = {tuple(s["source_drawing"]): s for s in preview["sites"]}
    source, target = {}, {}
    for strand, group in ledger["five_prime"].items():
        pos = ledger["source_centre_start"] if strand == ledger["centre"] else 1
        site = original[strand, pos]
        source[strand] = {"drawing": [strand, pos], "model": site["model"], "group": group,
                          "observed_phosphate_atoms": site["old_phosphate_atoms"]}
        end = preview["five_prime_sites"][strand]
        target[strand] = {"target_drawing": end["target_drawing"], "model": end["model"], "group": group,
                          "observed_phosphate_atoms_at_host": end["old_phosphate_atoms"],
                          "proposed_phosphate_atoms": site["old_phosphate_atoms"]}
    return source, target


def _phosphate_effects(preview, flagged, source_ends):
    by_host = {tuple(site["model"]): site for site in preview["sites"]}
    old_terminals = {tuple(end["model"]): "five_prime_" + end["group"] for end in source_ends.values()}
    result = []
    for p in flagged:
        host = (p["chain"], p["residue_number"], p["insertion_code"])
        site = by_host[host]
        strand, index = site["target_linear"]
        state = "internal_P" if index > 1 else "five_prime_" + preview["five_prime_sites"][strand]["group"]
        result.append({**{k: p[k] for k in ("rank", "p_sigma", "altloc", "residue")},
                       "model": list(host), "source_drawing": site["source_drawing"], "old_base": site["old_base"],
                       "target_drawing": site["target_drawing"], "target_linear": site["target_linear"],
                       "target_base": site["target_base"], "source_state": old_terminals.get(host, "internal_P"),
                       "target_state": state,
                       "conformer_selected": not p["altloc"] or p["altloc"] == site["altloc"]})
    return result


def _material_key(preview, ends):
    # Strand labels can differ on a perfectly symmetric particle. Compare the
    # chemistry assigned to each physical site, including partial terminal P.
    sites = []
    for s in preview["sites"]:
        strand, i = s["target_linear"]
        p = ends[strand]["proposed_phosphate_atoms"] if i == 1 else ["P", "OP1", "OP2"]
        sites.append((s["model"], s["target_base"], p))
    edges = sorted(e["model_sites"] for e in preview["directed_edges"])
    return sha256(json.dumps([sorted(sites), edges], separators=(",", ":")).encode()).hexdigest()


def _evaluate_candidate(root, folder, model, ledger_path, order_path, ledger, *, hypothesis, order, shift,
                        options, identity_preview, flagged, gap_map):
    from .fixed_track_junctions import inspect_register_junctions

    index, start = hypothesis["hypothesis"], hypothesis["centre_start"]
    model_number = options["model_number"]
    rods = ledger["rods"]
    register = dict(rod_order=order) if shift is None else dict(rod_shift=shift)
    rel = folder.relative_to(root)
    label = f"H{index} · centre {start} · " + " ".join(f"{r}→{p}" for r, p in zip(rods, order))
    record = {"label": label, "hypothesis": index, "centre_start": start, "rod_shift": shift, "rod_order": order,
              "status": None, "reason": None, "links": {}, "flagged_phosphates": []}
    try:
        preview = identity_preview if shift == 0 else preview_register(
            model, ledger_path, order_path, centre_start=start, model_number=model_number, **register)
    except UnmatchedTrackSlot as exc:
        record.update(status="INAPPLICABLE_TRACKS", reason=str(exc))
        return record, None, None, None

    folder.mkdir(parents=True)
    _json(folder/"preview.json", preview)
    record["links"]["Preview"] = (rel/"preview.json").as_posix()
    source_ends, target_ends = _terminals(preview, ledger)
    record.update(source_5prime=source_ends, target_5prime=target_ends,
                  source_5prime_P_count=sum(e["group"] == "P" for e in source_ends.values()),
                  target_5prime_P_count=sum(e["group"] == "P" for e in target_ends.values()),
                  changed_bases=preview["changed_bases"], conserved_joins=preview["conserved_edges"],
                  added_joins=len(preview["new_edges"]), removed_joins=len(preview["removed_edges"]),
                  fixed_site_chemistry_sha256=_material_key(preview, target_ends),
                  flagged_phosphates=_phosphate_effects(preview, flagged, source_ends))
    seed_dir = None
    if shift is None:
        record.update(status="PREVIEW_ONLY_REVERSED", reason="Reversed rod order measured on the supplied fixed tracks")
    else:
        try:
            seed = build_register_seed(model, ledger_path, order_path, centre_start=start, rod_shift=shift,
                                       model_number=model_number, out=folder/"seed")
        except ValueError as exc:
            record.update(status="SEED_UNAVAILABLE", reason=str(exc))
        else:
            seed_dir = folder/"seed"
            record.update(status="SEED_FOR_GEOMETRY_REVIEW", max_attachment_change_A=seed["max_new_attachment_change_A"],
                          sugar_hand_issues=len(seed["written_sugar_hand_issues"]))
            record["links"].update({"Seed coordinates": (rel/"seed"/seed["written_model"]["file_name"]).as_posix(),
                                    "Seed geometry": (rel/"seed"/"seed.json").as_posix()})

    junctions = inspect_register_junctions(model, preview, seed_dir, sticky_radius=options["sticky_radius"])
    _json(folder/"junctions.json", junctions)
    record["links"]["Junctions"] = (rel/"junctions.json").as_posix()
    record["junction_summary"] = junctions["summary"]
    record["sticky_status"] = junctions["sticky_ends"]["status"]
    density = gap_map.measure(preview, junctions)
    _json(folder/"opening-density.json", density)
    record["links"]["Opening density"] = (rel/"opening-density.json").as_posix()
    return record, preview, junctions, density


def _build_packet(root, model, mtz, ledger_path, hypotheses, options, review):
    from .fixed_track_gap_density import FixedTrackGapMap
    from .nick_register_report import render_nick_register_report
    from .register_triage import decide

    inputs = {r: _snapshot(root, r, p) for r, p in (("model", model), ("map", mtz), ("ledger", ledger_path))}
    orders = [{"hypothesis": i, "centre_start": start, "input": _snapshot(root, f"order-{i}", path)}
              for i, (start, path) in enumerate(hypotheses, 1)]
    source_model, source_map, source_ledger = (root/inputs[r]["path"] for r in ("model", "map", "ledger"))
    ledger = json.loads(source_ledger.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    if not isinstance(ledger, dict) or ledger.get("model_sha256") != inputs["model"]["sha256"]:
        raise ValueError("The supplied fixed-track ledger must bind the exact model SHA-256")
    # Validate source chemistry and target sequences before committing a map FFT
    # or any seed build. Shift zero is defined on every valid registered ledger.
    identity = [preview_register(source_model, source_ledger, root/h["input"]["path"], centre_start=h["centre_start"],
                                 rod_shift=0, model_number=options["model_number"]) for h in orders]
    scan = scan_nicks(source_model, source_map, amplitude=options["amplitude"], phase=options["phase"],
                      dataset_id=options["dataset_id"], model_number=options["model_number"], threshold=options["threshold"],
                      p_sampling=options.get("p_sampling", "grid"))
    if scan["sources"]["model"]["sha256"] != inputs["model"]["sha256"] or scan["sources"]["coefficients"]["sha256"] != inputs["map"]["sha256"]:
        raise ValueError("Copied source/map digest differs from the signed phosphate scan")
    _json(root/"phosphate-screen.json", scan)
    flagged = [site for site in scan["sites"] if site["negative_at_p"]]
    gap_map = FixedTrackGapMap(source_model, source_map, scan)
    candidates, views = [], []
    for h, initial in zip(orders, identity):
        for name, order, shift in _orders(ledger["rods"], options["include_reversed"]):
            folder = root/"candidates"/f"order-{h['hypothesis']}"/name
            row, preview, junctions, density = _evaluate_candidate(
                root, folder, source_model, source_ledger, root/h["input"]["path"], ledger, hypothesis=h,
                order=order, shift=shift, options=options, identity_preview=initial, flagged=flagged, gap_map=gap_map)
            candidates.append(row)
            views.append({**row, "preview": preview, "junctions": junctions, "opening_density": density})
    viewer = "index.html"
    from .nick_density_review import write_density_review
    density_file = write_density_review(root, inputs, scan, views, options, review, _snapshot, _json)
    source_refs = {r["path"]: r for r in (*inputs.values(), *(h["input"] for h in orders))}
    members = []
    for file in sorted(p for p in root.rglob("*") if p.is_file()):
        key = file.relative_to(root).as_posix()
        members.append(source_refs[key] if key in source_refs else
                       {"path": key, "bytes": file.stat().st_size, "sha256": file_sha256(file)})
    result = {"schema": "nasolve.nick-register/1", "software": {"nasolve": __version__, "gemmi": scan["gemmi_version"]},
              "inputs": inputs, "hypotheses": orders, "settings": options,
              "scan": "phosphate-screen.json", "phosphorus_distribution": scan["phosphorus_distribution"],
              "candidates": candidates, "viewer": viewer, "files": members}
    decision_file = root / "repair-decision.json"
    decision = decide(root, result)
    _json(decision_file, decision)
    result["density_review"] = density_file
    page = render_nick_register_report(scan, views, decision)
    page = page.replace("</header>", '</header><p><a href="density.html">Inspect local density and compare physical sites ↗</a></p>', 1)
    (root / viewer).write_text(page, encoding="utf-8")
    result["repair_decision"] = decision_file.name
    for file in (decision_file, root / viewer):
        members.append({"path": file.name, "bytes": file.stat().st_size, "sha256": file_sha256(file)})
    members.sort(key=lambda item: item["path"])
    _json(root/"packet.json", result)
    return result


def compare_nick_registers(model_path, mtz_path, ledger_path, hypotheses, *, amplitude, phase, out,
                           threshold=3., sticky_radius=20., include_reversed=False, dataset_id=None, model_number=None,
                           p_sampling="grid", main=None, refined=(), refined_main=None,
                           refined_difference=("FOFCWT", "PHFOFCWT")):
    """Compare independently supplied strand orders using one physical-coordinate difference-map scan."""
    hypotheses = list(hypotheses)
    if (not hypotheses or any(not isinstance(h, (list, tuple)) or len(h) != 2
                              or type(h[0]) is not int or h[0] < 1 for h in hypotheses)):
        raise ValueError("Supply one or more (positive centre start, ordered FASTA) hypotheses")
    for label, v in (("contour threshold", threshold), ("sticky radius", sticky_radius)):
        if not math.isfinite(v) or v <= 0:
            raise ValueError(f"Supply a positive finite {label}")
    if p_sampling not in ("grid", "fourier"):
        raise ValueError("P sampling must be grid or fourier")
    out = Path(out)
    if out.exists() or out.is_symlink():
        raise ValueError(f"Choose a new output directory; destination exists: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    options = dict(amplitude=amplitude, phase=phase, threshold=threshold, sticky_radius=sticky_radius,
                   include_reversed=include_reversed, dataset_id=dataset_id, model_number=model_number)
    if p_sampling != "grid":
        options["p_sampling"] = p_sampling
    # POSIX renames may replace empty directories. Cooperating builders take a
    # kernel-released destination lock before processing large inputs. On Windows
    # renaming a complete directory intrinsically rejects an existing target.
    lock = exclusive_lock(out.parent/("." + out.name + ".nick-register.lock")) if os.name == "posix" else nullcontext()
    with lock:
        if out.exists() or out.is_symlink():
            raise ValueError(f"Choose a new output directory; destination exists: {out}")
        with tempfile.TemporaryDirectory(dir=out.parent, prefix=".nick-register-") as temporary:
            stage = Path(temporary)/"packet"
            stage.mkdir()
            review = dict(main=main, refined=list(refined), refined_main=refined_main,
                          refined_difference=refined_difference)
            result = _build_packet(stage, model_path, mtz_path, ledger_path, hypotheses, options, review)
            if out.exists() or out.is_symlink():
                raise ValueError(f"Destination appeared while preparing the packet: {out}")
            stage.rename(out)
    return result


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", type=Path, help="Coordinate model in the map frame (PDB or mmCIF)")
    p.add_argument("mtz", type=Path, help="MTZ carrying signed difference coefficients")
    p.add_argument("ledger", type=Path, help="Model-bound nasolve.fixed-track-ledger/1")
    p.add_argument("--amplitude", required=True, help="Exact map-amplitude column")
    p.add_argument("--phase", required=True, help="Exact map-phase column in degrees")
    p.add_argument("--main", nargs=2, metavar=("AMP", "PHI"), help="Optional source main-map columns")
    p.add_argument("--refined", action="append", default=[], nargs=4,
                   metavar=("HYPOTHESIS", "SHIFT", "MODEL", "MTZ"),
                   help="Compare a same-frame, target-numbered return with its own map. "
                        "Number hypotheses from 1, shifts from 0 to 2. Repeat for each return.")
    p.add_argument("--refined-main", nargs=2, metavar=("AMP", "PHI"), help="Optional main columns for all returns")
    p.add_argument("--refined-difference", nargs=2, metavar=("AMP", "PHI"), default=("FOFCWT", "PHFOFCWT"),
                   help="Signed return columns (default FOFCWT PHFOFCWT)")
    p.add_argument("--hypothesis", action="append", nargs=2, metavar=("CENTRE_START", "FASTA"), required=True,
                   help="One-based centre drawing start plus independently ordered seven-strand FASTA; repeat as needed")
    p.add_argument("--out", type=Path, required=True, help="New directory for the complete local packet")
    p.add_argument("--dataset-id", type=int)
    p.add_argument("--model-number", type=int)
    p.add_argument("--p-sampling", choices=("grid", "fourier"), default="grid",
                   help="Use the fourfold grid (default) or a direct Fourier sum at occupied P")
    p.add_argument("--threshold", type=float, default=3., help="Positive contour magnitude in whole-cell σ")
    p.add_argument("--sticky-radius", type=float, default=20., help="Symmetry-neighbour search radius in Å")
    p.add_argument("--include-reversed", action="store_true", help="Also inspect the three reversed rod orders")
    p.add_argument("--json", action="store_true", help="Print the packet index to stdout")
    args = p.parse_args(argv)
    try:
        try:
            hs = [(int(n), Path(path)) for n, path in args.hypothesis]
        except ValueError as exc:
            raise ValueError("Each --hypothesis needs a positive integer centre start and an ordered FASTA") from exc
        report = compare_nick_registers(args.model, args.mtz, args.ledger, hs, amplitude=args.amplitude, phase=args.phase,
                                       threshold=args.threshold, sticky_radius=args.sticky_radius, out=args.out,
                                       include_reversed=args.include_reversed, dataset_id=args.dataset_id,
                                       model_number=args.model_number, p_sampling=args.p_sampling, main=args.main,
                                       refined=args.refined, refined_main=args.refined_main,
                                       refined_difference=args.refined_difference)
    except (OSError, RuntimeError, ValueError, ImportError) as exc:
        print(f"Nick/register comparison failed: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    else:
        q = report["phosphorus_distribution"]
        print(f"{q['at_or_below_contour']} of {q['occupied_P_conformers']} occupied phosphate conformers "
              f"at or below −{args.threshold:g}σ")
        if args.p_sampling == "fourier":
            print("Occupied P samples use direct Fourier summation. Shell and opening probes use periodic trilinear interpolation.")
        quantiles = q["quantiles_sigma"]
        if quantiles:
            print(f"Occupied P median {quantiles['median']:+.2f}σ, quartiles "
                  f"{quantiles['q25']:+.2f} to {quantiles['q75']:+.2f}σ")
        for c in report["candidates"]:
            print(f"{c['label']}   {c['status']}   {c['reason'] or ''}")
            if "added_joins" in c:
                print(f"  {c['changed_bases']} bases change, {c['added_joins']} joins added, {c['removed_joins']} removed")
            flags = c["flagged_phosphates"]
            displayed = [site for i, site in enumerate(flags) if i < 3 or site["target_state"] != "internal_P"]
            for site in displayed:
                chain, n, ins = site["model"]
                before = "".join(map(str, site["source_drawing"]))
                after = "".join(map(str, site["target_drawing"]))
                alt = "/" + site["altloc"] if site["altloc"] else ""
                note = "" if site["conformer_selected"] else " (another conformer is assigned in the ledger)"
                print(f"  {chain}:{n}{ins} {site['residue']} P{alt} ({site['p_sigma']:+.2f}σ)  "
                      f"drawing {before} → {after} {site['target_state']}{note}")
            if len(flags) > len(displayed):
                print(f"  {len(flags) - len(displayed)} additional internal P flags in the viewer and packet index")
        from .register_triage import show_sticky
        show_sticky(args.out, report)
        print(f"Open {args.out/report['viewer']}   Complete records in {args.out/'packet.json'}")
        print(f"Compare local density at {args.out/'density.html'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
