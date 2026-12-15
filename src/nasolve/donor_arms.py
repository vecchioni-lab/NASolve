"""Directed drawing comparisons. No alignment, nomination, ranking or search."""

from __future__ import annotations

from hashlib import sha256
from itertools import groupby

from .pre_mr_drawing import triangle_strand_rotation


def _ordered_runs(pairs):
    """Read the return strand along the 5′ to 3′ axis, retaining its own breaks."""
    runs = []
    for site, other in pairs:
        if (not runs or runs[-1]["strand"] != other["strand"]
                or runs[-1]["last"] - 1 != other["position"]):
            runs.append({"strand": other["strand"], "first": other["position"],
                         "axis_first": site["position"]})
        runs[-1].update(last=other["position"], axis_last=site["position"])
    return runs


def _drawn_arm(arm, centre):
    slots = {}
    for site in arm["sites"]:
        slots.setdefault(site["slot"], {})[site["side"]] = site
    paired = [s for s in sorted(slots) if len(slots[s]) == 2]
    pairs = [(slots[s]["A"], slots[s]["B"]) for s in paired]
    # A centre opening can split a paired tract into two linear oligo spans.
    groups = [(chain, len(list(items))) for chain, items in
              groupby(pairs, key=lambda pair: pair[1]["strand"])]
    if len(groups) != 3 or groups[1][0] != centre or len({k for k, _ in groups}) != 3:
        return None
    ends = {"A": [0, 0], "B": [0, 0]}
    for slot, sides in slots.items():
        if len(sides) == 1:
            side, = sides
            at_five = (slot < paired[0]) == (side == "A")
            ends[side][0 if at_five else 1] += 1
    return {
        "axis": arm["axis"], "rail_nt": len(pairs) + sum(ends["A"]),
        "paired_bp": len(pairs), "partition_bp": [count for _, count in groups],
        "overhang_nt": sum(ends["A"]), "axis_5prime_nt": ends["A"][0],
        "axis_3prime_nt": ends["A"][1], "return_5prime_nt": ends["B"][0],
        "return_3prime_nt": ends["B"][1], "return_chains": [chain for chain, _ in groups],
        "return_runs": _ordered_runs(pairs),
    }


def drawing_profile(card, strands, arms, centre, patterns, layout_sha256):
    """Use the existing verified duplex plans and the same directed path rotations."""
    if not centre or len(strands) != 7 or len(arms) != 3:
        return None
    rows = [_drawn_arm(arm, centre) for arm in arms]
    if not all(rows):
        return None
    # The linear centre may start anywhere in a tract, including at a junction.
    def endpoint(pos):
        for arm in arms:
            for site in arm["sites"]:
                if (site["strand"], site["position"]) == (centre, pos):
                    opposite = next((s for s in arm["sites"]
                                     if s["slot"] == site["slot"] and s["side"] == "A"), None)
                    return {"axis": arm["axis"], "slot": site["slot"], "position": pos,
                            "axis_position": opposite["position"] if opposite else None}
        raise ValueError("A centre end is absent from the physical drawing.")

    step, remainder = divmod(len(strands[centre]), 3)
    repeat = (not remainder and strands[centre][:step] * 3 == strands[centre]
              and triangle_strand_rotation(strands, centre, card["axes"], card["pair_runs"], step)
              is not None)
    return {
        "layout_sha256": layout_sha256, "target_sha256": card["target_sha256"],
        "arms": rows, "centre": centre, "centre_5prime": endpoint(1),
        "centre_3prime": endpoint(len(strands[centre])), "five_prime": card["physical_five_prime"],
        "design_nt": sum(map(len, strands.values())), "repeat": repeat,
        "directed_paths": [sha256(pattern.encode()).hexdigest() for pattern in patterns],
    }


def _delta(donor, target, field):
    a, b = donor.get(field), target.get(field)
    return None if a is None or b is None else b - a


def _differences(donor, target):
    left, right = donor.get("partition_bp"), target.get("partition_bp")
    differences = None
    if left and right:
        differences = [b - a for a, b in zip(left, right, strict=True)]
    result = {
        "source_axis": donor["axis"], "recipient_axis": target["axis"],
        "delta_nt": _delta(donor, target, "rail_nt"),
        "delta_partition_bp": differences,
        "delta_overhang_nt": _delta(donor, target, "overhang_nt"),
    }
    for field in ("axis_5prime_nt", "axis_3prime_nt", "return_5prime_nt", "return_3prime_nt"):
        result["delta_" + field] = _delta(donor, target, field)
    return result


def _correspondence(source, recipient, shift, pairs):
    """Require a bijection of all seven directed paths for a physical comparison."""
    if source["directed_paths"][0] != recipient["directed_paths"][shift]:
        return None
    mapping = {}
    for a, b in pairs:
        for old, new in zip([a["axis"], *a["return_chains"]], [b["axis"], *b["return_chains"]], strict=True):
            if mapping.setdefault(old, new) != new:
                return None
    if len(mapping) != 7 or len(set(mapping.values())) != 7 or mapping[source["centre"]] != recipient["centre"]:
        return None
    return mapping


def _cut(source, recipient, mapping, pairs):
    for name in ("centre_5prime", "centre_3prime"):
        a, b = source[name], recipient[name]
        if mapping[a["axis"]] != b["axis"]:
            return "DIFFERENT_ARM"
        old, new = next((u, v) for u, v in pairs if u["axis"] == a["axis"])
        if any(old[k] != new[k] for k in ("axis_5prime_nt", "partition_bp")):
            return "REVIEW_REGISTER"
        if a["axis_position"] is None or b["axis_position"] is None:
            return "REVIEW_REGISTER"
        if a["axis_position"] != b["axis_position"]:
            return "DIFFERENT_POSITION"
    return "SAME_DESIGN_SITE"


def compare_arms(source, recipient):
    """Compare every allowed cyclic assignment without picking one or reversing a rail."""
    result = {"schema": "nasolve.donor-arm-comparison/1", "source": source, "recipient": recipient,
              "scope": "LAYOUT_UNAVAILABLE", "selected": None, "mappings": []}
    if not source or not recipient or any(len(p["arms"]) != 3 for p in (source, recipient)):
        return result
    directed = all(p.get("directed_paths") for p in (source, recipient))
    result["scope"] = "DIRECTED_DESIGNS" if directed else "COUNTS_ONLY"
    rows = recipient["arms"]
    for shift in range(3):
        pairs = list(zip(source["arms"], rows[shift:] + rows[:shift], strict=True))
        mapping = _correspondence(source, recipient, shift, pairs) if directed else None
        if directed and mapping is None:
            continue
        result["mappings"].append({
            "shift": shift, "strands": mapping,
            "centre_cut": _cut(source, recipient, mapping, pairs) if mapping else None,
            "arms": [_differences(a, b) for a, b in pairs],
        })
    if not result["mappings"]:
        result["scope"] = "NO_DIRECTED_CORRESPONDENCE"
    return result
