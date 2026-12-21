"""Display verified arm placements and optional drawing checks, without changing the pose."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import shlex

from .pre_mr_stitch import _trace
from .run_context import resolve_artifact_path


def _register_checks(packet, pose, distances):
    target = resolve_artifact_path(pose["target"], packet)
    layout = resolve_artifact_path(pose["sources"]["layout.json"], packet)
    if target is None or layout is None:
        return
    seen = set()
    for site in distances:
        if site in seen:
            continue
        try:
            trace, _, _ = _trace(target, layout, [site])
        except ValueError:
            # A physical crossover need not have the reciprocal required by stitch-register.
            continue
        minus, original, plus = trace["alternatives"]
        pair = original["crossovers_after"]
        if not all(s in distances for s in pair):
            continue
        if minus["status"] == plus["status"] == "UNAVAILABLE":
            continue
        if not seen:
            print("Check adjacent registers in the drawing only. These commands leave the placement unchanged.")
        seen.update(pair)
        label = " ↔ ".join(pair)
        print(f"  {label}    −1 {minus['status']}, +1 {plus['status']}.")
        stem = f"register-after-{site.replace(':', '-')}"
        out = _fresh_folder(packet.parent, stem)
        command = ["nasolve", "premr", "stitch-register", "--target-sequences", str(target),
                   "--layout", str(layout), "--after", site, "--out", str(out)]
        print("    " + shlex.join(command))


def show_bent_placement(packet, pose):
    """Keep a measured rank separate from any decision about physical strand continuity."""
    packet = packet.resolve()
    print("Arm placement for inspection. Physical connections still need checking.")
    for body in pose["bodies"]:
        if "bend" not in body:
            continue
        source = pose["sources"][f"bend-{body['library_body']}.json"]
        receipt = resolve_artifact_path(source, packet)
        if receipt is None:
            continue
        motion = json.loads(receipt.read_bytes())["motion"]
        name = body["id"]
        if name != body["library_body"]:
            name += f" (parts {body['library_body']})"
        if motion.get("method") == "paired_C1_windows":
            first, last = motion["recipe"]["target_span"]
            print(f"  {name}, arm {body['axis']} {first}–{last}, shape from "
                  f"{motion['donor']} ({motion['entry']}), held slot {motion['anchor_slot']}.")
            continue
        windows = ", ".join(f"{a}–{b}" for a, b in motion["windows"])
        extent = f"windows {windows}" if windows else "all paired steps"
        print(f"  {name}, arm {body['axis']}, turn {motion['turn_degrees']:+g}°, "
              f"azimuth {motion['azimuth_degrees']:g}°, anchor {motion['anchor_slot']}, {extent}.")
    if "asu_repeat" in pose:
        print("  The written arm contains one repeat. If the original arm also has a matched "
              "search, use premr compare-repeats to inspect both.")
        return
    distances = {f"{c['strand']}:{c['after']}": c["as_written_distance_A"] for c in pose["strand_crossings"]}
    for site, distance in distances.items():
        measurement = "unmeasured" if distance is None else f"{distance:.2f} Å"
        print(f"  O3′–P after {site} as written, {measurement}.")
    if (not distances or None in distances.values() or pose["unplaced_bodies"] or pose["target_copies"] != 1
            or "paired_core" in pose
            or sum(b["nucleotides"] for b in pose["bodies"]) != pose["target_nucleotides"]):
        return
    _register_checks(packet, pose, distances)


def _fresh_folder(parent, stem):
    path = parent / stem
    count = 1
    while path.exists() or path.is_symlink():
        count += 1
        path = parent / f"{stem}-{count}"
    return path


def _suggest(action, packet, *options, observed=None):
    tokens = ["nasolve", "premr", action, str(packet.resolve()), *map(str, options)]
    if observed is not None:
        tokens.extend(["--observed-mtz", str(observed.resolve())])
    print("  " + shlex.join(tokens))


def show_repeated_body(packet, result, search=None):
    """Explain a repeated one-body +TNCS writer without reinterpreting the rank."""
    if result["status"] != "OUTPUT_REVIEW":
        return
    rows = [row for row in result["placements"] if row.get("model") and len(row.get("poses", ())) > 1]
    if not rows:
        return
    from .pre_mr import composition_nucleotides
    from .pre_mr_placements import _pose, read_numbered_search
    from .pre_mr_pose import _chain_signatures, _heavy_atoms, heavy_atoms_from_pdb

    if search is None:
        search, checked = read_numbered_search(packet, result["run"])
        if checked != result:
            return
    if search["target_copies"] != 1 or len(search["bodies"]) != 1:
        return
    body = search["bodies"][0]
    if body["nucleotides"] != composition_nucleotides(search):
        return
    for row in rows:
        count = len(row["poses"])
        if (row.get("nucleotides") != count * body["nucleotides"]
                or any(pose["ensemble"] != body["id"] for pose in row["poses"])):
            continue
        try:
            path = resolve_artifact_path(row["model"], packet, verify_checksum=False)
            if path is None:
                continue
            raw = path.read_bytes()
            if sha256(raw).hexdigest() != row["model"]["sha256"]:
                continue
            remarks = [s for s in raw.decode("ascii").splitlines() if s.startswith("REMARK ")]
            if not any("+TNCS" in line.split() for line in remarks):
                continue
            transforms = [_pose(line.removeprefix("REMARK ENSEMBLE ")) for line in remarks
                          if line.startswith("REMARK ENSEMBLE ")]
            if transforms != row["poses"]:
                continue
            source = Counter(_chain_signatures(_heavy_atoms(packet, body["model"])).values())
            written = Counter(_chain_signatures(heavy_atoms_from_pdb(raw)).values())
        except (OSError, RuntimeError, ValueError):
            continue
        if not source or written != {k: count * n for k, n in source.items()}:
            continue
        print(f"  Rank {row['rank']} (+TNCS). One body requested. The PDB has {count} transforms "
              f"and {count} complete heavy-atom inventories for {body['id']}.")
        print("  Check ASU contents, inter-copy clashes and the Patterson peak. A helical repeat can "
              "mimic a translation. If one copy is supported, compare a separate matched Phaser "
              "control with tncs.use = False. Keep this rank under review.")


def show_verified_poses(packet, result, search, observed):
    """Only a written placement with a successful verified search has a pose to inspect."""
    if result["status"] != "PLACEMENTS_RECORDED":
        show_repeated_body(packet, result, search)
        return
    repeat = "--repeat-orbits" if "asu_repeat" in search else None
    print("Inspect a written rank. The score alone cannot establish strand continuity.")
    for row in result["placements"]:
        if not row["problems"]:
            _suggest("pose", packet, "--run", result["run"], "--rank", row["rank"],
                     *([repeat] if repeat else []), observed=observed)


def show_repeat_images(args, pose):
    """Keep all translations, including ties. Never infer an operator from the crystal name."""
    if "asu_repeat" not in pose:
        return
    selected = ["--run", args.run, "--rank", args.rank]
    if "repeat_orbits" not in pose:
        print("One repeat is present. Use pose --repeat-orbits to measure the three images.")
        if pose["asu_repeat"].get("body"):
            _suggest("pose", args.packet, *selected, "--repeat-orbits", observed=args.observed_mtz)
        return
    orbit = pose["repeat_orbits"]
    if orbit["coordinate_basis"] == "rigid_projection_from_scored_core":
        print("The crossover measurements use the complete parent arm projected from the scored core.")
    print("Choose an image for inspection. Each command preserves the full lattice shift.")
    serial = 0
    packet = args.packet.resolve()
    for option in orbit["by_operation"]:
        gaps = option["distances_A"]
        print(f"  Generator {option['generator']}: {len(gaps)} crossover O3′–P distances "
              f"span {min(gaps):.2f}–{max(gaps):.2f} Å.")
        for generator in [option["generator"], *option["tied_generators"]]:
            serial += 1
            if generator != option["generator"]:
                print(f"  Tied longest distance · {generator}")
            name = f"run-{args.run}-rank-{args.rank}-image-{serial}"
            path = _fresh_folder(packet.parent, name)
            _suggest("expand-repeat", packet, *selected, "--generator=" + generator,
                     "--out", path, observed=args.observed_mtz)


def show_expansion_review(args, assembly):
    expansion = args.out.resolve()
    out = _fresh_folder(expansion.parent, expansion.name + "-review")
    print("Check the physical joins, contacts and DNA geometry. The expansion is for inspection.")
    _suggest("review-repeat", args.packet, expansion, "--out", out, observed=args.observed_mtz)
    if len(assembly["strands"]) == 7:
        from .premr_rank_review import doctor_inputs

        design, target, settings = doctor_inputs(args.packet.resolve(), assembly["source_packet"], whole=True)
        options = ["--axes", *settings["axes"]]
        if "centre" in settings:
            options.extend(["--centre", settings["centre"]])
        for key, flag in (("source_starts", "--source-strand-start"), ("target_starts", "--strand-start")):
            for chain, start in settings[key].items():
                options.extend([flag, f"{chain}={start}"])
        for code in settings.get("accepted", []):
            options.extend(["--accept-issue", code])
        check = _fresh_folder(expansion.parent, expansion.name + "-strands")
        print("Optional map-free strand check. Keep assembly.json with the packet for the image and rank.")
        print("  " + shlex.join(["nasolve-register-doctor", "assess", str(expansion / "molecule.cif"),
                                 str(design), str(target), *options, "--out", str(check)]))


def show_review_replay(args):
    if args.check is not None:
        return
    options = []
    for name, path in args.trial:
        options.extend(["--trial", name, Path(path).resolve()])
    for field in ("design_label", "repair_radius", "stitch_max"):
        value = getattr(args, field)
        if value is not None:
            options.append("--" + field.replace("_", "-") + "=" + str(value))
    print("Recheck the same files and options. A reproduced inspection does not authorize AutoRefine.")
    _suggest("review-repeat", args.packet, args.expansion.resolve(), *options,
             "--check", args.out.resolve(), observed=args.observed_mtz)
