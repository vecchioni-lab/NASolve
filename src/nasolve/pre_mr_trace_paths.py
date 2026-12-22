"""Explore the unwrapped crystal paths of a verified three-duplex rank, without making a model."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations, islice, permutations, product
import math

from . import pre_mr_trace_images as images
from .pre_mr_slice import _label

# Edges carry the second guide into the first guide's frame.
_PAIRS = ((0, 1), (0, 2), (1, 2))
_KINDS = ("closed", "finite", "translation", "screw")
_TIE = 1e-7
_SHOW = 3
_MAX_DETAILS = 12  # never split the final tie
_MAX_ALL_PATHS = 256  # each row adds three full sets of guide and endpoint coordinates


def circuit(ab, ac, bc):
    """Cross A to B to C to a copy of A. Retain integer and centring translations."""
    step = ab.combine(bc).combine(ac.inverse())
    image = step
    identity = [[step.DEN, 0, 0], [0, step.DEN, 0], [0, 0, step.DEN]]
    for power in range(1, 7):
        if image.rot == identity:
            if any(image.tran):
                kind = "translation" if power == 1 else "screw"
            else:
                kind = "closed" if power == 1 else "finite"
            return {"kind": kind, "return": step.triplet(), "power": power,
                    "after": image.triplet(), "shift_fractional": [v / image.DEN for v in image.tran]}
        image = image.combine(step)
    raise ValueError("The path has no crystallographic rotation period.")


def partial_counts(edges):
    """Two compatible faces by middle axis, with the third face untested. Count images."""
    totals = []
    for k in range(3):
        left, right = (Counter(row[pair.index(k)] for row in table)
                       for pair, table in zip(_PAIRS, edges) if k in pair)
        totals.append(sum(count * right[state] for state, count in left.items()))
    return totals


def walks(edges):
    """Start at the sparsest face. Both remaining faces must use the same third state."""
    first = min(range(3), key=lambda i: len(edges[i]))
    a, b = _PAIRS[first]
    c = 3 - a - b

    def index(arm):
        i = _PAIRS.index(tuple(sorted((arm, c))))
        lookup = defaultdict(lambda: defaultdict(list))
        for row in edges[i]:
            lookup[row[int(arm > c)]][row[int(arm < c)]].append(row)
        return i, lookup

    i, left = index(a)
    j, right = index(b)
    for pivot in edges[first]:
        p, q = left[pivot[0]], right[pivot[1]]
        for state in p.keys() & q.keys():
            for u, v in product(p[state], q[state]):
                rows = [None] * 3
                rows[first], rows[i], rows[j] = pivot, u, v
                yield tuple(rows)


def _reach(design, guide, points, crystal, at, turns, frames):
    """Fit three through rails once. A returning first arm is an exact crystal copy."""
    from .pre_mr_cut_order import opposite

    predicted, support, markers, problems = {}, {}, {}, []
    slots = range(3, design.length + 1)
    for j, axis in enumerate(design.axes):
        if not all((axis, side, i) in guide for i in slots for side in ("A", "B")):
            raise ValueError(f"Missing template P or paired C1′ on axis {axis}.")
        actual, missing, jumps, gaps = [], [], [], []
        previous = None
        for i in slots:
            key, image = at[j, (axis, i)]
            atom = points[key].get("P")
            if atom is None:
                missing.append(i)
                actual.append([math.nan] * 3)
                continue
            pt = crystal.apply(atom, image)
            if previous is not None:
                k, prior = previous
                span = {"slots": [k, i], "distance_A": math.dist(prior, pt)}
                if i == k + 1:
                    jumps.append(span)
                else:
                    span["ideal_A"] = math.dist(guide[axis, "A", k], guide[axis, "A", i])
                    gaps.append(span)
            previous = i, pt
            actual.append(pt)
        support[axis] = len(slots) - len(missing)
        markers[axis] = {"rms_A": None, "missing_slots": missing,
                         "across_missing": gaps,
                         "widest": max(jumps, key=lambda x: x["distance_A"], default=None)}
        reference = [guide[axis, "A", i] for i in slots]
        partner = [guide[axis, "B", i] for i in slots]
        try:
            rail, _, markers[axis]["rms_A"] = opposite(reference, partner, actual, with_error=True)
        except ValueError as exc:
            problems.append(f"Axis {axis}. {exc}")
            continue
        for i, xyz in zip(slots, rail, strict=True):
            predicted[j, i] = xyz
            if j == 0 and len(frames) == 4:
                predicted[3, i] = crystal.apply(xyz, frames[3])

    if problems:
        return {"support": support, "markers": markers, "rms_A": None, "spans_A": None,
                "reason": " ".join(problems)}

    def sugar(j, site):
        _, side, slot = design.slots[site]
        if side != "B" or (j, slot) not in predicted:
            raise ValueError("Both sides of a turn must be on paired positions.")
        return predicted[j, slot]

    spans = [math.dist(sugar(i, a), sugar(j, b)) for a, b, i, j in turns]
    return {"support": support, "markers": markers, "spans_A": spans,
            "rms_A": math.sqrt(sum(d*d for d in spans) / len(spans))}


def _project(design, labels, points, crystal, repeats, arms, frames, step, guide=None):
    """Follow one ordered circuit. The final face sees the returning first guide."""
    source_site = {v: k for k, v in design.slots.items()}
    slots = defaultdict(list)
    for site, (axis, side, slot) in design.slots.items():
        slots[axis, side].append((slot, site))
    at = {}
    used = set()
    rails = []
    indices = {axis: i for i, axis in enumerate(design.axes)}
    for j, frame in enumerate(frames):
        axis, arm = design.axes[j % 3], arms[j % 3]
        for side in ("A", "B"):
            sugars, breaks, ends = [], [], {}
            previous = None
            for pos, site in sorted(slots[axis, side], reverse=side == "B"):
                # One-based rail positions in physical 5′→3′ order. Do not join
                # adjacent guides across either a crossover or a real opening.
                if previous and (previous[0], previous[1] + 1) != site:
                    breaks.append(len(sugars))
                previous = site
                if site[0] == design.centre:
                    if site[1] == 1:
                        ends["5"] = len(sugars) + 1
                    if site[1] == len(design.strands[site[0]]):
                        ends["3"] = len(sugars) + 1
                key, local = images.locate(arm, side, pos, design.length, repeats)
                image = frame.combine(local)
                if j < 3:
                    used.add(key)
                at[j, site] = key, image
                sugars.append(crystal.apply(points[key]["C1'"], image).round(4).tolist())
            rails.append({"axis": axis, "side": side, "returning": j == 3,
                          "break_after": breaks, "centre_ends": ends, "sugars": sugars})
    if used != source_site.keys():
        raise ValueError("The circuit did not carry every placed nucleotide exactly once.")

    def endpoint(j, site, atom):
        key, image = at[j, site]
        axis, _, slot = design.slots[site]
        info = {"axis": axis, "slot": slot, "host": key[0], "host_rail": key[1], "host_slot": key[2],
                "physical": _label(site), "drawing": _label(design.drawing(site)),
                "written": _label(labels[source_site[key]]), "image": image.triplet()}
        xyz = crystal.apply(points[key][atom], image)
        info["xyz_A"] = xyz.tolist()
        return info, xyz

    def measure(site, dest, i, j):
        donor, o3 = endpoint(i, site, "O3'")
        acceptor, o5 = endpoint(j, dest, "O5'")
        key, image = at[j, dest]
        p = points[key].get("P")
        return {"donor": donor, "acceptor": acceptor, "O3_O5_A": math.dist(o3, o5),
                "O3_P_A": None if p is None else math.dist(o3, crystal.apply(p, image))}

    turns = []
    for site in design.donors:
        dest = site[0], site[1] + 1
        i, j = (indices[design.slots[s][0]] for s in (site, dest))
        if len(frames) == 4 and {i, j} == {0, 2}:
            i, j = (i or 3), (j or 3)
        turns.append((site, dest, i, j))
    crossings = [measure(*turn) for turn in turns]

    # Count each physical step once and preserve the real strand ends,
    # even when the returning guide is also displayed.
    inside = {a: {"steps": 0, "image_changes": 0, "changed": [], "longest": None}
              for a in design.axes}
    for chain, sequence in design.strands.items():
        for n in range(1, len(sequence)):
            site, dest = (chain, n), (chain, n + 1)
            if site in design.donors:
                continue
            axis = design.slots[site][0]
            j = indices[axis]
            stats = inside[axis]
            link = measure(site, dest, j, j)
            stats["steps"] += 1
            if not stats["longest"] or link["O3_O5_A"] > stats["longest"]["O3_O5_A"]:
                stats["longest"] = link
            (k, op), (next_key, other) = at[j, site], at[j, dest]
            previous, following = labels[source_site[k]], labels[source_site[next_key]]
            if op != other:
                stats["image_changes"] += 1
            if op != other or following != (previous[0], previous[1] + 1):
                stats["changed"].append(link)
    return {"step": step, "offsets": [a.phase for a in arms], "rails": rails,
            "along_guides": inside, "crossings": crossings,
            **({"projected_reach": _reach(design, guide, points, crystal, at, turns, frames)}
               if guide is not None else {}),
            "worst_A": max(abs(r["O3_O5_A"] - images.OXYGEN_SPAN)
                                                  for r in crossings)}


def _views(row, design, labels, points, crystal, repeats, along, guide=None, step_axes=None):
    import gemmi

    ab, _, bc = (gemmi.Op(op) for op in row["operators"])
    frames = [crystal.identity, ab, ab.combine(bc)]
    if row["kind"] != "closed":
        frames.append(gemmi.Op(row["return"]))
    arms = [images.Arm(k, rev, offset, crystal.identity)
            for k, rev, offset in zip(row["hosts"], row["reversed"], row["offsets"])]
    # Choose by drawing axis, even when a different host supplies the guide.
    # _project reuses the first arm for its returned copy in the fourth frame.
    views = []
    for _, step, variant in islice(images.adjacent(arms, along), 3):
        if step_axes is not None:
            variant = [new if a in step_axes else old
                       for a, new, old in zip(design.axes, variant, arms, strict=True)]
        views.append(_project(design, labels, points, crystal, repeats, variant, frames, step, guide))
    for projected, measured in zip(views[1]["crossings"], row["spans_A"], strict=True):
        if not math.isclose(projected["O3_O5_A"], measured, abs_tol=1e-6, rel_tol=0):
            raise ValueError("The directed endpoint images do not reproduce the original span.")
    return views


def _order(design):
    # pair_tables groups crossings by axis pair and retains drawing donor order within a pair.
    def pair(site):
        ch, i = site
        return frozenset(design.slots[ch, pos][0] for pos in (i, i + 1))
    order = [site for axes in combinations(design.axes, 2) for site in design.donors
             if pair(site) == frozenset(axes)]
    return [order.index(site) for site in design.donors]


def explore(design, labels, points, crystal, repeats, along, *, all_paths=False, guide=None, step_axes=None):
    """Enumerate within the ordinary oxygen window. Preserve all rows and distinguish return types."""
    axes = design.axes
    if step_axes is not None:
        if (not isinstance(step_axes, (list, tuple)) or not step_axes or
                any(a not in axes for a in step_axes) or len(set(step_axes)) != len(step_axes)):
            raise ValueError("Use --step-axis once per chosen drawing axis from " + ", ".join(axes) + ".")
        step_axes = [a for a in axes if a in step_axes]
    tables = images.pair_tables(design, points, crystal, repeats)
    order = _order(design)
    paths, support = [], []
    for hosts in permutations(axes):
        edges = [tables[axes[i], axes[j], hosts[i], hosts[j]] for i, j in _PAIRS]
        support.append({"hosts": list(hosts), "faces": list(map(len, edges)),
                        "two_faces": partial_counts(edges)})
        for ab, ac, bc in walks(edges):
            if all_paths and len(paths) >= _MAX_ALL_PATHS:
                raise ValueError(f"More than {_MAX_ALL_PATHS} paths. Omit --all-paths for the compact "
                                 "viewer and complete assignment table. No partial report was written.")
            if len(paths) >= images._MAX_TRIANGLES:
                raise ValueError("Too many paths to enumerate. No partial ranking was published.")
            offsets = [divmod(s, design.length) for s in (ab[0], ab[1], ac[1])]
            spans = ab[3] + ac[3] + bc[3]
            ops = ab[2], ac[2], bc[2]
            paths.append({"hosts": list(hosts), "reversed": [bool(v) for v, _ in offsets],
                          "offsets": [v for _, v in offsets], "operators": [op.triplet() for op in ops],
                          **circuit(*ops), "spans_A": [spans[i] for i in order],
                          "worst_A": max(abs(s - images.OXYGEN_SPAN) for s in spans)})
    paths.sort(key=lambda r: (r["worst_A"], r["hosts"], r["reversed"], r["offsets"], r["operators"]))
    for i, row in enumerate(paths, 1):
        row["id"] = i
    counts = {}
    warnings = []
    for kind in _KINDS:
        group = [p for p in paths if p["kind"] == kind]
        counts[kind] = len(group)
        if not group:
            continue
        leaders = group
        if not all_paths:
            threshold = group[min(_SHOW, len(group)) - 1]["worst_A"] + _TIE
            leaders = [p for p in group if p["worst_A"] <= threshold]
        if not all_paths and len(leaders) > _MAX_DETAILS:
            warnings.append(f"{kind}: {len(leaders)} paths through third place including ties. "
                            "See the complete table. No individual view was chosen.")
            continue
        for row in leaders:
            row["views"] = _views(row, design, labels, points, crystal, repeats, along,
                                  guide=guide, step_axes=step_axes)
            if all_paths:
                steps = row["views"][1]["along_guides"].values()
                row["maximum_step_A"] = max(*row["spans_A"], *(s["longest"]["O3_O5_A"] for s in steps))
    if all_paths and paths:
        longest = [row["maximum_step_A"] for row in paths]
        low = min(longest)
        ids = [str(p["id"]) for p in paths if p["maximum_step_A"] <= low + _TIE]
        where = "path IDs " + ", ".join(ids) if len(ids) <= _MAX_DETAILS else f"{len(ids)} tied paths"
        warnings.append(f"Showing every path. Including steps between junctions, the longest unshifted "
                        f"O3′–O5′ span ranges from {low:.2f} to {max(longest):.2f} Å. "
                        f"Minimum at {where}. Order still uses the six crossings alone.")
    if guide is not None:
        projections = [v["projected_reach"] for p in paths for v in p.get("views", ())]
        available = sum(p["rms_A"] is not None for p in projections)
        warnings.append(f"Predicted C1′ spans available in {available} of {len(projections)} views. "
                        "Each fit uses placed P positions as markers. It cannot establish "
                        "strand continuity or closure and does not change the order.")
    return {"schema": "nasolve.premr-junction-paths/1",
            **({"project_reach": True} if guide is not None else {}),
            **({"all_paths": True} if all_paths else {}),
            **({"step_axes": step_axes} if step_axes is not None else {}),
            "status": "PATHS_FOR_REVIEW" if paths else "NO_PATH_IN_WINDOW",
            "selected": None, "assignments_in_window": len(paths), "step_along": along,
            "counts": counts, "support": support, "paths": paths, "warnings": warnings,
            "view_depth": max(counts.values()) if all_paths else _SHOW, "tie_A": _TIE,
            "pairs": [[axes[i], axes[j]] for i, j in _PAIRS],
            "crossing_order": [_label(site) for site in design.donors],
            "scope": "Whole duplex guides, one axial continuation per host. "
                     "No bonds, copy count, physical opening or model selected."}
