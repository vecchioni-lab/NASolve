"""Offer distinct registers and chemical alternatives on a single placed triangle."""
from __future__ import annotations

from collections import defaultdict


def _jobs(groups):
    """One repair per register and complete chemical identity, even across images."""
    aliases = {}
    by_path = {}
    for path, rows in groups.items():
        seen = {}
        for row in sorted(rows, key=lambda x: (-x["cc"], x["rms"], x["id"])):
            label = row["chemical"]
            if not label:
                raise ValueError("Need a chemical assignment for each scored cut.")
            if label in seen:
                aliases.setdefault(seen[label]["id"], []).append(row["id"])
            else:
                seen[label] = row
        by_path[path] = list(seen.values())
    return by_path, aliases


def _rounds(groups, jobs, distinct, reach_tol, cc_tol):
    # A span nominates a register. The best work CC at that register nominates
    # its label. Keep *all* tied labels, including at the distinct-path limit.
    remaining = set(groups)
    other_labels = []
    rounds = []
    reach = {p: min(x["rms"] for x in g) for p, g in groups.items()}

    def invite(paths, basis):
        chosen = []
        for p in sorted(paths, key=lambda k: (reach[k], jobs[k][0]["id"])):
            remaining.remove(p)
            for r in jobs[p]:
                if jobs[p][0]["cc"] - r["cc"] <= cc_tol:
                    chosen.append(r)
                elif not distinct:
                    other_labels.append(r)
        rounds.append((basis, chosen))

    def next_reach():
        minimum = min(reach[p] for p in remaining)
        invite([p for p in remaining if reach[p] - minimum <= reach_tol], "reach")

    if remaining:
        next_reach()
        best = max(rows[0]["cc"] for rows in jobs.values())
        independent = [p for p in remaining if best - jobs[p][0]["cc"] <= cc_tol]
        if independent:
            invite(independent, "work")
        elif remaining and len(groups) - len(remaining) == 1:
            next_reach()

    while remaining or other_labels:
        if other_labels:
            best = max(r["cc"] for r in other_labels)
            chosen = [r for r in other_labels if best - r["cc"] <= cc_tol]
            rounds.append(("label", sorted(chosen, key=lambda x: (-x["cc"], x["id"]))))
            other_labels = [r for r in other_labels if best - r["cc"] > cc_tol]
        if remaining:
            next_reach()
    return rounds


def cover(groups, limit, distinct, reach_tol, cc_tol):
    """Return the full display order, the actual charged offers, and their reasons."""
    jobs, aliases = _jobs(groups)
    batches = _rounds(groups, jobs, distinct, reach_tol, cc_tol)
    queue, offers, rounds, paths = [], [], [], set()
    upcoming = None
    for basis, rows in batches:
        invited = (len(paths) if distinct else len(offers)) < limit
        queue.extend(rows)
        names = [x["id"] for x in rows]
        rounds.append({"basis": basis, "offers": names, "invited": invited})
        if invited:
            offers.extend(rows)
            paths.update(x["register"] for x in rows)
        elif upcoming is None and basis != "label":
            upcoming = {"offers": names, "extra_models": len(queue) - len(offers)}
    # Distinct mode still displays other labels. Duplicate addresses come last.
    seen = {r["id"] for r in queue}
    rest = [x for g in jobs.values() for x in g if x["id"] not in seen]
    queue.extend(sorted(rest, key=lambda x: (-x["cc"], x["id"])))
    duplicate = {name for ids in aliases.values() for name in ids}
    queue.extend(sorted((x for g in groups.values() for x in g if x["id"] in duplicate),
                        key=lambda x: x["id"]))
    return queue, offers, {"rounds": rounds, "aliases": aliases, "registers_offered": len(paths),
                           "next_register": upcoming}


def comparison(result, field_winners):
    """Count omitted-shell wins separately among labels and in the full CC panel."""
    rows = result["scores"]
    eligible = set(result["order"])
    labels = defaultdict(set)
    signatures = {}
    for row in rows:
        if row["cc"] is not None:
            signatures[row["id"]] = (row["register"], row["chemical"])
        if row["id"] in eligible:
            labels[row["register"]].add(row["chemical"])

    def counts(name, winners):
        alone = shared = 0
        for band in winners:
            if name in band:
                if len({signatures[k] for k in band}) > 1:
                    shared += 1
                else:
                    alone += 1
        return {"alone": alone, "shared": shared}

    within = defaultdict(lambda: [[] for _ in range(6)])
    field_contested = len(set(signatures.values())) > 1
    for row in rows:
        if row["id"] not in eligible:
            continue
        for i, band in enumerate(within[row["register"]]):
            v = row["shell_cc"]
            band.append((row["id"], (sum(v) - v[i]) / 5))
    for bands in within.values():
        for i, band in enumerate(bands):
            best = max(v for _, v in band)
            bands[i] = [name for name, v in band if best - v <= result["cc_tie"]]

    report = {}
    for row in rows:
        name, path = row["id"], row["register"]
        n = len(labels[path])
        report[name] = {
            "labels": n,
            "within": counts(name, within[path]) if n > 1 and name in eligible else None,
            "field": counts(name, field_winners) if field_contested and name in signatures else None,
        }
    return report


def expansion(result):
    """Count every extra proposed model needed to reach another measured path."""
    from .pre_mr_cut_order import LABELS, LEGACY

    offered = set(result["proposals"])
    rows = {x["id"]: x for x in result["scores"]}
    used = {rows[k]["register"] for k in offered}
    if "coverage" in result:
        upcoming = result["coverage"]["next_register"]
    else:
        upcoming = None
        legacy = result["version"] == LEGACY
        field = "cc_rank" if legacy else "rms_rank"
        ordered = [rows[k] for k in result["order"]]
        boundary = next((x[field] for x in ordered if x["register"] not in used), None)
        if boundary is not None:
            through = [x for x in ordered if x[field] <= boundary]
            fresh = dict.fromkeys(x["register"] for x in through if x["register"] not in used)
            if legacy:
                # Earlier intervening labels must also be paid for in correlation order.
                names = [x["id"] for x in through if x["register"] in fresh]
                cost = len(through) - len(offered)
            else:
                groups = defaultdict(list)
                for x in ordered:
                    if x["register"] in fresh and (result["version"] == LABELS or x["representative"]):
                        groups[x["register"]].append(x["id"])
                names = [name for path in fresh for name in groups[path]]
                cost = len(names)
            upcoming = {"offers": names, "extra_models": cost}
    return {"registers_offered": len(used), "next_register": upcoming}
