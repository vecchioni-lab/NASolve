"""Display verified arm placements and optional drawing checks, without changing the pose."""
import json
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
        out = packet.parent / stem
        counter = 1
        while out.exists() or out.is_symlink():
            counter += 1
            out = packet.parent / f"{stem}-{counter}"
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
        print("  The written arm contains one repeat. Measure the strand crossings between its three "
              "crystal images with pose --repeat-orbits. If the original arm also has a matched "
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
