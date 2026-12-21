"""Rank unrefined cuts on one placement. Never select a refinement checkpoint."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
from itertools import product

CURRENT = "register-0.1.0"
COVERAGE = "coverage-0.1.0"
LABELS = "labels-0.1.0"
LEGACY = "cc-1.0.0"
VERSIONS = {CURRENT: "Six predicted sugar spans, then work CC within each register",
            COVERAGE: "Cover short spans and the work leader, then alternate chemical labels and new registers",
            LABELS: "Six predicted sugar spans, retaining every label at the proposed registers",
            LEGACY: "Six-shell working correlation only, retaining the original labelled rows"}
ANGSTROM_TIE = 0.005
CC_TIE = 1e-7


def opposite(reference, other, actual, *, with_error=False):
    """Carry the opposite sugars with one proper fit to supported through-rail P."""
    import numpy as np

    x, z, y = (np.asarray(t, dtype=float) for t in (reference, other, actual))
    if (x.ndim != 2 or x.shape[1] != 3 or x.shape != z.shape or x.shape != y.shape
            or not np.isfinite(x).all() or not np.isfinite(z).all() or np.isinf(y).any()):
        raise ValueError("Incomplete duplex guide.")
    seen = np.isfinite(y)
    good = seen.all(axis=1)
    n = int(good.sum())
    if (seen.any(axis=1) != good).any() or n < max(3, math.ceil(len(y) * 0.84)):
        raise ValueError(f"Only {n} of {len(y)} through-rail P sites supported.")
    a, b = x[good], y[good]
    u, s, vt = np.linalg.svd((a-a.mean(0)).T @ (b-b.mean(0)))
    if s[1] < 1e-8:
        raise ValueError("Cannot orient a degenerate phosphorus rail.")
    if np.linalg.det(u @ vt) < 0:
        u[:, 2] *= -1
    fitted = (z-a.mean(0)) @ (u @ vt) + b.mean(0)
    if with_error:
        residual = (a-a.mean(0)) @ (u @ vt) + b.mean(0) - b
        return fitted, n, float(np.linalg.norm(residual) / math.sqrt(n))
    return fitted, n


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def normalized(mapping):
    """A single common image for a set of occurrences, including lattice shifts."""
    import gemmi

    if not mapping or len({v[0] for v in mapping.values()}) != len(mapping):
        raise ValueError("A source nucleotide is missing or duplicated.")
    left = gemmi.Op(min(mapping.values())[1]).inverse()
    return {k: (site, left.combine(gemmi.Op(op)).triplet()) for k, (site, op) in mapping.items()}


def physical(mapping, crossings, tracks):
    """Ignore order among whole paths. Never rotate a single rail or reverse an edge."""
    labels = [s for pair in crossings for s in pair]
    inner = [s for track in tracks for pair in track for s in pair]
    if (len(crossings) != 6 or len(set(labels)) != 12 or len(tracks) != 3
            or not all(tracks) or len(set(inner)) != len(inner)
            or (set(labels) | set(inner)) - mapping.keys()):
        raise ValueError("Require six directed exchanges and three ordered paired tracks.")
    norm = normalized({k: mapping[k] for k in set(labels + inner)})
    links = sorted((norm[x], norm[y]) for x, y in crossings)
    rails = sorted(tuple((norm[x], norm[y]) for x, y in track) for track in tracks)
    return digest([links, rails]), links


def shared(left, right):
    """Count coincident directed steps under one common crystallographic operator."""
    import gemmi

    votes = Counter()
    for (a, b), (c, d) in product(left, right):
        if a[0] == c[0] and b[0] == d[0]:
            g = gemmi.Op(c[1]).combine(gemmi.Op(a[1]).inverse())
            if g.combine(gemmi.Op(b[1])) == gemmi.Op(d[1]):
                votes[g.triplet()] += 1
    return max(votes.values(), default=0)


def _ranks(rows, name, tolerance, sign):
    values = sorted([r for r in rows if r[name] is not None], key=lambda r: sign*r[name])
    first = None
    for i, row in enumerate(values, 1):
        v = sign*row[name]
        if first is None or v - first > tolerance:
            first, rank = v, i
        row[name + "_rank"] = rank
    return values


def _score(row):
    spans, cc = row["spans"], row["shell_cc"]
    for series, low, high in [(spans, 0., math.inf), (cc, -1., 1.)]:
        if series is not None and (len(series) != 6 or not all(
                type(x) in (float, int) and math.isfinite(x) and low <= x <= high for x in series)):
            raise ValueError("Each measured series needs six valid numbers.")
    return dict(row, rms=math.hypot(*spans) / math.sqrt(6) if spans else None,
                cc=sum(cc) / 6 if cc else None, rms_rank=None, cc_rank=None,
                omission_wins=None, representative=False)


def schedule(candidates, *, version=CURRENT, limit=3, distinct=False):
    """The requested count is a minimum at a tied boundary. All rows stay available."""
    if version not in VERSIONS:
        raise ValueError("Unknown scoring version.")
    if type(limit) is not int or limit < 1:
        raise ValueError("Use a positive integer budget.")
    if distinct and version == LEGACY:
        raise ValueError("The original CC order counts labels. Omit --distinct.")
    rows = [_score(x) for x in candidates]
    if (not rows or len({r["id"] for r in rows}) != len(rows)
            or any(not r["id"] or not r["register"] for r in rows)):
        raise ValueError("Need unique trial names with register assignments.")
    by_cc = _ranks(rows, "cc", CC_TIE, -1)
    by_span = _ranks(rows, "rms", ANGSTROM_TIE, 1)
    ranked = by_cc if version == LEGACY else [r for r in by_span if r["cc"] is not None]
    groups = {}
    for row in ranked:
        groups.setdefault(row["register"], []).append(row)
    for group in groups.values():
        # Record competing sequences even if one label leads in every shell deletion.
        best = max(r["cc"] for r in group)
        winners = [r for r in group if best-r["cc"] <= CC_TIE]
        winners[0]["representative"] = True
        for r in group:
            r["label_ties"] = [w["id"] for w in winners]
            r["omission_wins"] = sum(all(
                (sum(v["shell_cc"])-v["shell_cc"][i])/5 -
                (sum(r["shell_cc"])-r["shell_cc"][i])/5 <= CC_TIE
                for v in group) for i in range(6))
    extra = {}
    if version == COVERAGE:
        from .pre_mr_coverage import cover
        ranked, proposals, extra["coverage"] = cover(groups, limit, distinct, ANGSTROM_TIE, CC_TIE)
        first = proposals
    else:
        field = "cc_rank" if version == LEGACY else "rms_rank"
        pool = [g[0] for g in groups.values()] if distinct else ranked
        cutoff = pool[min(limit, len(pool))-1][field] if pool else 0
        first = [r for r in ranked if r[field] <= cutoff]
        if version == LEGACY:
            proposals = first
        else:
            wanted = {r["register"] for r in first}
            proposals = [x for k, g in groups.items() if k in wanted for x in g
                         if x["representative"] or version == LABELS]
    alternatives = {k: [x["id"] for x in g] for k, g in groups.items()
                    if len({x["chemical"] for x in g}) > 1 and any(x in first for x in g)}
    return {
        **extra,
        "schema": "nasolve.premr-shortlist/1", "version": version, "method": VERSIONS[version],
        "limit": limit, "distinct": distinct, "reach_tie_A": ANGSTROM_TIE, "cc_tie": CC_TIE,
        "status": "MEASURED" if len(ranked) == len(rows) else ("PARTIAL" if ranked else "UNASSESSED"),
        "ranked": len(ranked), "registers": len(groups), "scores": rows,
        "order": [r["id"] for r in ranked], "first": [r["id"] for r in first],
        "proposals": [r["id"] for r in proposals], "label_alternatives": alternatives, "selected": None,
    }
