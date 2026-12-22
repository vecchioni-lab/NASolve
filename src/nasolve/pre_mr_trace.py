"""Follow an ordered triangle across three placed duplexes without changing its pairs or physical nicks."""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path

from .pre_mr_parts import _layout
from .pre_mr_pose import _heavy_atoms, check_pose_destination, read_pose, write_pose
from .pre_mr_slice import _label
from .pre_mr_stitch import _crossing, _paired_slots
from .run_context import resolve_artifact_path


@dataclass(frozen=True)
class Triangle:
    strands: dict
    starts: dict
    axes: tuple
    length: int
    slots: dict
    donors: list
    intervals: dict
    centre: str

    def drawing(self, physical):
        chain, number = physical
        first = self.starts.get(chain, 1)
        return chain, 1 + (number + first - 2) % len(self.strands[chain])


def triangle(strands, plans, starts):
    """Require exactly two reciprocal crossings on each arm and a full ordered pair register."""
    axes = tuple(p["axis"] for p in plans)
    if len(axes) != 3 or len(set(axes)) != 3 or len(strands) != 7:
        raise ValueError("Trace needs three complete duplexes and seven ordered strands.")
    length = len(strands[axes[0]])
    slots = {}
    for plan in plans:
        axis = plan["axis"]
        if len(plan["sites"]) != 2 * length or len(strands[axis]) != length:
            raise ValueError("All three arms need two full tracks of the same length.")
        for row in plan["sites"]:
            site = row["strand"], row["position"]
            slots[site] = axis, row["side"], row["slot"]
        for i in range(1, length + 1):
            if slots.get((axis, i)) != (axis, "A", i):
                raise ValueError("Each ordered axis must occupy its full forward track.")
    required = {(axis, side, i + offset) for axis in axes for side, offset in (("A", 1), ("B", 3))
                for i in range(length)}
    if len(slots) != sum(map(len, strands.values())) or set(slots.values()) != required:
        raise ValueError("Trace needs two-base 5′ overhangs on uninterrupted, antiparallel tracks.")
    shared = set.intersection(*({x["strand"] for x in p["sites"]} for p in plans))
    if len(shared) != 1:
        raise ValueError("The drawing must identify one central strand traversing all three duplexes.")
    partners = _paired_slots(plans)
    inverse = {v: k for k, v in partners.items()}
    donors = [(s, i) for s, seq in strands.items() for i in range(1, len(seq))
              if slots[s, i][0] != slots[s, i + 1][0]]
    intervals = {axis: [] for axis in axes}
    conns = set()
    for s, i in donors:
        _, other = _crossing((s, i), partners, inverse)
        a, side, slot = slots[s, i]
        b = slots[s, i + 1][0]
        if side != "B" or other not in donors or slots[other][0] != b or (a, b) in conns:
            raise ValueError("Trace needs a single reciprocal junction between each pair of arms.")
        conns.add((a, b))
        intervals[a].append(slot - 1)
    if len(conns) != 6 or not all(len(set(t)) == 2 for t in intervals.values()):
        raise ValueError("Trace needs six crossings at three distinct reciprocal junctions.")
    return Triangle(strands, starts, axes, length, slots, donors,
                    {a: sorted(t) for a, t in intervals.items()}, next(iter(shared)))


def chain_labels(design, bodies):
    """Compose drawing chain → submitted chain → actual chain in the written PDB."""
    names = {}
    for body in bodies:
        for strand, original in body.get("chain_ids", {}).items():
            key = body["axis"], strand
            written = body.get("written_chain_ids", {}).get(original, original)
            if key in names or written in names.values():
                raise ValueError("Duplicate strand or chain in the written duplex assignment.")
            names[key] = written
    if set(names) != {(axis, strand) for (strand, _), (axis, _, _) in design.slots.items()}:
        raise ValueError("Could not account for every chain in the three duplexes.")
    return {site: (names[axis, site[0]], site[1]) for site, (axis, _, _) in design.slots.items()}


def _input(packet, ref):
    if not ref or ref.get("anchor") != "run" or not ref.get("sha256"):
        raise ValueError("Trace needs a checked drawing, layout and ordered target from the search.")
    path = resolve_artifact_path(ref, packet)
    if not path or not path.resolve().is_relative_to(packet):
        raise ValueError("Missing or changed search input.")
    return path


def read_triangle(packet, pose):
    if (pose["target_copies"] != 1 or len(pose["bodies"]) != 3 or pose["unplaced_bodies"]
            or pose.get("asu_repeat") or pose.get("paired_core") or not pose["map_frame"]["same_input_cell"]):
        raise ValueError("Trace needs the written placement of one complete three-duplex target in its cell.")
    layout = _input(packet, pose["sources"].get("layout.json"))
    target = _input(packet, pose["target"])
    card = json.loads(layout.read_bytes())
    if not card.get("drawing"):
        raise ValueError("Trace needs the original NAPrep drawing and the physical strand order.")
    _input(packet, pose["sources"].get("drawing.json"))
    strands, plans = _layout(target, layout, card)
    design = triangle(strands, plans, card["drawing"]["starts"])
    crossings = {(x["strand"], x["after"]) for x in pose["strand_crossings"]}
    if len(pose["strand_crossings"]) != 6 or crossings != set(design.donors):
        raise ValueError("The placed duplex crossings disagree with the drawing.")
    labels = chain_labels(design, pose["bodies"])
    where = {label: site for site, label in labels.items()}
    points = {slot: {} for slot in design.slots.values()}
    for (ch, i, ins, base, name, _), xyz in _heavy_atoms(packet, pose["model"]).items():
        site = where.get((ch, i))
        if ins or not site or base != "D" + strands[site[0]][site[1] - 1]:
            raise ValueError("The written base identities disagree with the physical sequences.")
        atoms = points[design.slots[site]]
        if name in atoms:
            raise ValueError("Ambiguous atom in a placed duplex.")
        atoms[name] = xyz
    if any(not {"C1'", "O3'", "O5'"} <= p.keys() for p in points.values()):
        raise ValueError("A placed nucleotide lacks a required sugar or oxygen position.")
    return design, labels, points


def _evaluate(design, labels, points, crystal, repeats, arms):
    """Keep the actual donor and acceptor image, even when a search phosphate is absent."""
    from .pre_mr_trace_images import OXYGEN_SPAN, locate

    hosts = dict(zip(design.axes, arms, strict=True))
    original = {v: k for k, v in design.slots.items()}
    assigned = {}
    sites = []
    changed = 0
    for site, (axis, side, slot) in sorted(design.slots.items()):
        source, op = locate(hosts[axis], side, slot, design.length, repeats)
        src = original[source]
        ch, i = site
        assigned[site] = source, op
        target = design.strands[ch][i - 1]
        prior = design.strands[src[0]][src[1] - 1]
        changed += prior != target
        sites.append({"physical": _label(site), "drawing": _label(design.drawing(site)),
                      "written": _label(labels[src]), "operator": op.triplet(),
                      "target_base": target, "placed_base": prior,
                      "target_phosphate": i > 1, "placed_phosphate": "P" in points[source]})
    if len({v[0] for v in assigned.values()}) != len(sites):
        raise ValueError("The trace reused a host nucleotide.")

    def location(site, atom):
        source, op = assigned[site]
        point = points[source].get(atom)
        return None if point is None else crystal.apply(point, op)

    crossings = []
    for site in design.donors:
        dest = site[0], site[1] + 1
        donor = location(site, "O3'")
        phosphate = location(dest, "P")
        crossings.append({"after": _label(site), "next": _label(dest),
                          "O3_O5_A": math.dist(donor, location(dest, "O5'")),
                          "O3_P_A": None if phosphate is None else math.dist(donor, phosphate)})
    return {
        "hosts": [{"target": axis, "source": arm.host, "reversed": arm.reverse,
                   "offset": arm.phase, "image": arm.image.triplet()} for axis, arm in hosts.items()],
        "crossings": crossings, "sites": sites, "changed_letters": changed,
        "largest_span_discrepancy_A": max(abs(e["O3_O5_A"] - OXYGEN_SPAN) for e in crossings),
    }


def phosphate_readings(packet, pose, labels, slots, points):
    """Read the original occupied atoms once. No value belongs to a newly constructed site."""
    from .nick_catcher import scan_nicks

    amplitude, phase = "DELFWT", "PHDELWT"
    if not {amplitude, phase} <= set(pose["map_frame"]["columns"]):
        return {"status": "NO_DIFFERENCE_COEFFICIENTS"}, None
    result = scan_nicks(_input(packet, pose["model"]), _input(packet, pose["map"]),
                        amplitude=amplitude, phase=phase, p_sampling="fourier")
    if any(result["sources"][src]["sha256"] != pose[key]["sha256"]
           for src, key in (("coefficients", "map"), ("model", "model"))):
        raise ValueError("The placement or its coefficient file changed during phosphate measurement.")
    sampled = {}
    for row in result["sites"]:
        label = _label((row["chain"], row["residue_number"]))
        if label in sampled or row["altloc"] or row["insertion_code"]:
            raise ValueError("Phosphorus sites in the written model are ambiguous.")
        sampled[label] = row["p_sigma_fourier"]
    expected = {_label(labels[site]) for site, slot in slots.items() if "P" in points[slot]}
    if sampled.keys() != expected:
        raise ValueError("The signed difference map did not account for all placed phosphorus sites.")
    return {"status": "MEASURED", "map": result["map"], "sampling": result["sampling"],
            "gemmi_version": result["gemmi_version"], "threshold_sigma": result["threshold_sigma"],
            "negative_at_P_count": result["negative_at_P_count"], "placed_P_difference_sigma": sampled}, sampled


def mark_phosphates(trial, sampled):
    removed = needed = 0
    for site in trial["sites"]:
        present = site["written"] in sampled
        site["placed_P_difference_sigma"] = sampled.get(site["written"])
        removed += int(present and not site["target_phosphate"])
        needed += int(not present and site["target_phosphate"])
    trial["phosphate_changes"] = {"removed": removed, "needed": needed}


def trace_junctions(packet, number, rank, *, observed_mtz=None, cuts=None, minimum=None, along="host",
                    score_work=False, reach_first=None, topology="closed", all_paths=False, project_reach=False,
                    step_axes=None):
    """Read the verified placement. Optional cut trials remain separate from the search."""
    try:
        from . import pre_mr_trace_images as images
    except ImportError as exc:
        raise RuntimeError("Install NASolve[topology] for junction tracing.") from exc

    if step_axes is not None and topology != "explore":
        raise ValueError("Use --step-axis with --topology explore.")
    if project_reach and topology != "explore":
        raise ValueError("Use --project-reach with --topology explore.")
    if all_paths and topology != "explore":
        raise ValueError("Use --all-paths with --topology explore.")
    if topology not in ("closed", "explore"):
        raise ValueError("Choose closed or explore for --topology.")
    if topology == "explore" and (cuts is not None or minimum is not None or score_work or reach_first is not None):
        raise ValueError("--topology explore measures paths only. Omit --cuts, --minimum, --score-work and --reach-first.")
    if reach_first is not None:
        if type(reach_first) is not int or reach_first < 1:
            raise ValueError("--reach-first needs a positive number of registers.")
        if not score_work:
            raise ValueError("--reach-first requires --score-work.")
    if score_work and (cuts is None or observed_mtz is None):
        raise ValueError("--score-work requires --cuts and --observed-mtz.")
    if along not in ("host", "drawing"):
        raise ValueError("Count steps along the host or drawing axis.")
    if minimum is not None and cuts is None:
        raise ValueError("Use --minimum only with --cuts.")
    if cuts is not None:
        from .pre_mr_trace_cuts import destination, write_cuts

        cuts = Path(cuts)
        destination(cuts, Path(packet))

    packet = Path(packet).resolve(strict=True)
    pose = read_pose(packet, number, rank, observed_mtz=observed_mtz)
    design, labels, points = read_triangle(packet, pose)
    cell = pose["map_frame"]
    crystal = images.Crystal(cell["cell"], cell["space_group"])
    steps = {a: crystal.continuation(a, design.length, points) for a in design.axes}
    repeats = {a: rows[0][1] for a, rows in steps.items()}
    centre = design.centre
    common = {
        "run": number, "rank": rank, "selected": None,
        "source": {k: pose[k] for k in ("setup", "result", "model", "map", "map_frame", "target",
                                       "sources", "work_selection", "tfz", "llg", "score_kind")},
        "original_rechecked": observed_mtz is not None,
        "axes": list(design.axes), "arm_length": design.length,
        "centre_opening_drawing": [_label(design.drawing((centre, i)))
                                   for i in (len(design.strands[centre]), 1)],
        "intervals": design.intervals,
        "as_written": [{"after": _label((s, i)), "drawing_after": _label(design.drawing((s, i))),
                        "donor": _label(labels[s, i]), "acceptor": _label(labels[s, i + 1]),
                        "O3_P_A": e["as_written_distance_A"]}
                       for e in pose["strand_crossings"] for s, i in [(e["strand"], e["after"])]],
        "axial_images": {a: [{"operator": op.triplet(), "rms_A": rms, "distances_A": ds}
                              for rms, op, ds in rows] for a, rows in steps.items()},
    }
    if topology == "explore":
        from .pre_mr_trace_paths import explore

        guide = None
        if project_reach:
            from .pre_mr_shortlist import _template

            guide = _template(packet, pose, design)
            if guide is None:
                raise ValueError("--project-reach needs the original straight duplex parts. "
                                 "Omit it to inspect this placement without a sugar prediction.")
        measurements = explore(design, labels, points, crystal, repeats, along,
                               all_paths=all_paths, guide=guide, step_axes=step_axes)
        return {**common, "target_copies": pose["target_copies"], "placed_bodies": len(pose["bodies"]),
                "span_reference_A": images.OXYGEN_SPAN, "maximum_span_error_A": images.SEARCH_ERROR,
                **measurements}
    choices = images.solve(design, points, crystal, repeats)
    best = choices[0][0] if choices else None
    tied = [arms for score, arms in choices if abs(score - best) <= 1e-7]
    tied.sort(key=lambda arms: [(arm.host, arm.reverse, arm.phase, arm.image.triplet()) for arm in arms])
    if len(tied) > 12:
        raise ValueError(f"{len(tied)} equally close assignments. Resolve the arm equivalence before tracing.")
    samples, sampled = phosphate_readings(packet, pose, labels, design.slots, points)
    scans = []
    for arms in tied:
        trials = []
        for turn, step, variant in images.adjacent(arms, along):
            row = _evaluate(design, labels, points, crystal, repeats, variant)
            if turn == step == 0 and abs(row["largest_span_discrepancy_A"] - best) > 1e-6:
                raise ValueError("The complete site assignment does not reproduce the six spans.")
            if sampled is not None:
                mark_phosphates(row, sampled)
            trials.append(dict(rotation_degrees=turn, step=step, **row))
        scans.append(trials)

    def summary(arms):
        return [{"host": a.host, "reverse": a.reverse, "offset": a.phase, "image": a.image.triplet()}
                for a in arms]

    report = {
        "schema": "nasolve.premr-junction-trace/1",
        "status": "TRACES_FOR_REVIEW" if choices else "NO_TRACE_IN_WINDOW",
        **common,
        "step_along": along, "phosphate_screen": samples,
        "span_reference_A": images.OXYGEN_SPAN, "sugar_reference_A": images.PAIRED_SUGARS,
        "maximum_span_error_A": images.SEARCH_ERROR, "assignments_in_window": len(choices),
        "alternatives": [{"largest_span_discrepancy_A": d, "arms": summary(arms)} for d, arms in choices],
        "tied_minima": len(tied), "trials": scans,
    }
    if cuts is not None:
        report["cuts"] = write_cuts(cuts, minimum, packet, observed_mtz, pose, design, labels, points,
                                    crystal, report, score_work=score_work, reach_first=reach_first)
    return report


def _show_trials(r, minimum):
    for i, trials in enumerate(r["trials"], 1):
        if minimum is not None and i != minimum:
            continue
        print(f"Minimum {i} of {r['tied_minima']}. Target → host, direction and offset. "
              "Largest O3′–O5′ discrepancy before rebuilding.")
        for row in trials:
            mapping = "  ".join(f"{h['target']}→{h['source']} "
                                f"{'reverse' if h['reversed'] else 'forward'} {h['offset']:+}"
                                for h in row["hosts"])
            print(f"  {row['rotation_degrees']:>3}°  {row['step']:+} bp  {mapping}    "
                  f"{row['largest_span_discrepancy_A']:.3f} Å  {row['changed_letters']} base changes")


def _show_order(r, order):
    print(f"Correlation alone on {order['work']:,} working amplitudes. "
          f"{order['withheld']:,} test reflections excluded. Higher mean within-shell CC first.")
    for trial in order["trials"]:
        index, turn, step = (trial[k] for k in ("minimum", "rotation_degrees", "step"))
        place = next(t for t in r["trials"][index - 1]
                     if t["rotation_degrees"] == turn and t["step"] == step)
        if trial["rank"] is None:
            value = "unmeasured · " + trial["reason"]
        else:
            value = f"CC rank {trial['rank']:>2} · CC {trial['mean_shell_cc']:.4f}"
        print(f"  Minimum {index}  {turn:>3}°  {step:+} bp  {value}  "
              f"· largest span discrepancy {place['largest_span_discrepancy_A']:.3f} Å")
    print("The score uses unrepaired coordinates. Keep close alternatives for matched refinement.")


def command(args):
    if args.topology == "explore":
        from .pre_mr_path_report import command as explore_paths

        return explore_paths(args)
    if args.step_axis:
        raise ValueError("Use --step-axis with --topology explore.")
    if args.project_reach:
        raise ValueError("Use --project-reach with --topology explore.")
    if args.all_paths:
        raise ValueError("Use --all-paths with --topology explore.")
    if args.check is not None:
        raise ValueError("Use --check with --topology explore.")
    if args.out:
        check_pose_destination(args.out, args.packet)
    r = trace_junctions(args.packet, args.run, args.rank, observed_mtz=args.observed_mtz,
                        cuts=args.cuts, minimum=args.minimum, along=args.step_along,
                        score_work=args.score_work, reach_first=args.reach_first)
    if args.out:
        write_pose(args.out, r, args.packet)
    print(f"Run {args.run}, rank {args.rank}, {r['source']['map_frame']['space_group']}. "
          "Six directed crossings at three junctions.")
    print("Centre opening in the drawing: " + " → ".join(r["centre_opening_drawing"]) + " stays open.")
    print("Count along each axis: " + ", ".join(
        f"{a} {j-i} bp between {i}|{i+1} and {j}|{j+1}" for a, (i, j) in r["intervals"].items()))
    for row in r["as_written"]:
        print(f"  After {row['after']} (drawing {row['drawing_after']})  "
              f"{row['donor']} O3′ → {row['acceptor']} P  {row['O3_P_A']:.2f} Å as written")
    print(f"{r['assignments_in_window']} complete assignments within {r['maximum_span_error_A']:g} Å "
          f"of the {r['span_reference_A']:.2f} Å O3′–O5′ span reference at all six crossings.")
    p = r["phosphate_screen"]
    if p["status"] == "MEASURED":
        values = p["placed_P_difference_sigma"]
        print(f"Placed phosphorus. {p['negative_at_P_count']} of {len(values)} at or below "
              f"−{p['threshold_sigma']:g}σ in the original Phaser difference map.")
    else:
        print("No DELFWT/PHDELWT pair. Phosphate density was not measured.")
    if r["trials"]:
        axis = "each placed host axis after reversal" if args.step_along == "host" else "each drawing axis"
        print(f"±1 bp follows {axis}. 120° and 240° reassign whole duplexes.")
    decision = {}
    order = r.get("work_order")
    if order:
        from .pre_mr_shortlist import display

        decision = json.loads((args.cuts / "shortlist.json").read_bytes())
        display(decision, args.cuts)
        _show_order(r, order)
    else:
        _show_trials(r, args.minimum)
    if args.cuts:
        held = [case for case in r["cuts"] if case["status"] == "NO_SEED"]
        print(f"Wrote {len(r['cuts']) - len(held)}/{len(r['cuts'])} unrepaired coordinate trials in {args.cuts}.")
        for case in held if not order else ():
            print(f"  Minimum {case['minimum']}, {case['rotation_degrees']}°, {case['step']:+} bp. "
                  f"No coordinates. {case['reason']}")
        completed = [c for c in r["cuts"] if c["status"] == "REQUIRES_REPAIR"]
        if completed:
            counts = [x["phosphates"] for x in completed]
            def span(key):
                values = sorted({p[key] for p in counts})
                return str(values[0]) if len(values) == 1 else f"{values[0]}–{values[-1]}"
            print(f"Incoming phosphates per trial. {span('retained')} retained, {span('removed')} removed, "
                  f"{span('inserted')} inserted and {span('replaced')} replaced at changed connections.")
            print(f"Longest backbone C–O attachment across the trials "
                  f"{max(c['maximum_C_O_A'] for c in completed):.2f} Å.")
        print("No model selected. Repair the backbone attachments and refine before comparing Rwork.")
        if order and "screen_complete" in decision:
            return 0 if decision["screen_complete"] else 2
        return 2 if held or (order and order["status"] != "MEASURED") else 0
    print("No model selected. Add --cuts NEW to write nine unrepaired trials per minimum.")
    if args.out:
        print(args.out)
    return 0 if r["trials"] else 2
