"""Trace a reciprocal crossover one nucleotide earlier or later along its physical strands."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .pre_mr_drawing import _pair_runs, attached_drawing
from .pre_mr_parts import _COMPLEMENT, _layout, plan_duplexes
from .pre_mr_pose import report_bytes, write_new_outputs
from .pre_mr_slice import _label, _physical_site


def _paired_slots(plans):
    """Index each occupied pair by the physical nucleotide on its axis strand."""
    partners = {}
    for plan in plans:
        slots = defaultdict(dict)
        for row in plan["sites"]:
            slots[row["slot"]][row["side"]] = (row["strand"], row["position"])
        for sides in slots.values():
            if "A" in sides and "B" in sides:
                partners[sides["A"]] = sides["B"]
    return partners


def _next(site, distance=1):
    return site[0], site[1] + distance


def _crossing(site, partners, axes_by_partner):
    after = _next(site)
    left, right = axes_by_partner.get(site), axes_by_partner.get(after)
    if left is None or right is None or left[0] == right[0]:
        raise ValueError(f"{_label(site)} must precede a crossover between two paired helices.")
    # The other strand crosses from the next slot on the second helix to
    # the preceding slot on the first. An open strand end is never wrapped.
    opposite = partners.get(_next(right))
    if opposite is None or partners.get(_next(left, -1)) != _next(opposite):
        raise ValueError(f"{_label(site)} has no consecutive reciprocal crossover on the other strand.")
    return site, opposite


def _crossovers(axes_by_partner):
    return {donor for donor, axis in axes_by_partner.items()
            if _next(donor) in axes_by_partner and axis[0] != axes_by_partner[_next(donor)][0]}


def _candidate(strands, partners, crossings, offset):
    inverse = {p: a for a, p in partners.items()}
    changed = dict(partners)
    proposed = []
    for first, second in crossings:
        for donor in (first, second):
            new = _next(donor, offset)
            if new not in inverse or _next(new) not in inverse:
                return {"offset": offset, "status": "UNAVAILABLE",
                        "reason": f"The proposed crossover after {_label(new)} reaches a strand end or an unpaired site."}
            if offset:
                # Extending the first helix must consume a paired neighbour
                # on that same arm. Crossing an adjoining junction changes scope.
                outer = _next(donor, -1 if offset < 0 else 2)
                inner = donor if offset < 0 else _next(donor)
                if inverse[outer] != _next(inverse[inner], -offset):
                    return {"offset": offset, "status": "UNAVAILABLE",
                            "reason": f"The next paired slot at {_label(outer)} belongs to a different run."}
            proposed.append(new)
        if offset:
            a = inverse[first if offset < 0 else _next(first)]
            b = inverse[second if offset < 0 else _next(second)]
            changed[a], changed[b] = changed[b], changed[a]
    proposed.sort()
    changes = []
    mismatches = []
    for axis in sorted(changed):
        old = partners[axis]
        new = changed[axis]
        if old != new:
            bases = strands[axis[0]][axis[1] - 1] + strands[new[0]][new[1] - 1]
            row = {"axis_site": _label(axis), "previous_partner": _label(old),
                   "partner_site": _label(new), "bases": bases}
            changes.append(row)
            if _COMPLEMENT[bases[0]] != bases[1]:
                mismatches.append(row)
    moved_inverse = {p: a for a, p in changed.items()}
    if len(moved_inverse) != len(inverse) or set(inverse) != set(moved_inverse):
        raise ValueError("A physical position has been duplicated or lost during stitching.")
    old_edges = _crossovers(inverse)
    new_edges = _crossovers(moved_inverse)
    expected = (old_edges - {p for pair in crossings for p in pair}) | set(proposed)
    if new_edges != expected or len(new_edges) != len(old_edges):
        return {"offset": offset, "status": "UNAVAILABLE",
                "reason": "The proposed stitch changes an additional crossover."}
    return {
        "offset": offset, "status": "NONCANONICAL_PAIRS" if mismatches else "CANONICAL_LAYOUT",
        "crossovers_after": [_label(s) for s in proposed],
        "all_crossovers_after": [_label(s) for s in sorted(new_edges)],
        "changed_pairs": changes, "noncanonical_pairs": mismatches, "pair_runs": _pair_runs(changed.items()),
    }


def _trace(target, layout, sites):
    for path in (target, layout):
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or redirected strand register input: {path.name}")
    layout_raw = layout.read_bytes()
    card = json.loads(layout_raw)
    target_raw = target.read_bytes()
    drawing = attached_drawing(layout, card)
    files = {"target.txt": target_raw, "source-layout.json": layout_raw}
    if drawing is not None:
        files["drawing.json"] = drawing
    with TemporaryDirectory() as tmp:
        staged = Path(tmp)
        for name, raw in files.items():
            (staged / name).write_bytes(raw)
        strands, plans = _layout(staged / "target.txt", staged / "source-layout.json", card)
    axes = card["axes"]
    partners = _paired_slots(plans)
    inverse = {p: a for a, p in partners.items()}
    if not isinstance(sites, list) or not sites or not all(isinstance(site, str) for site in sites):
        raise ValueError("Specify at least one physical crossover with --after.")
    crossings = [_crossing(_physical_site(s, strands), partners, inverse) for s in sites]
    # A caller may give either directed strand of a junction. Its reciprocal
    # is propagated automatically; overlapping junction requests are ambiguous.
    involved = [p for pair in crossings for donor in pair for p in (donor, _next(donor))]
    if len(set(involved)) != len(involved):
        raise ValueError("Specify each reciprocal crossover once, without overlapping physical sites.")
    choices = [_candidate(strands, partners, crossings, step) for step in (-1, 0, 1)]
    for choice, name in zip(choices, ("minus-one", "original", "plus-one"), strict=True):
        if choice["status"] == "CANONICAL_LAYOUT":
            plan_duplexes(strands, axes, choice["pair_runs"])
            new = {"schema": "nasolve.duplex-layout/1", "target_sha256": card["target_sha256"], "axes": axes,
                   "physical_five_prime": card["physical_five_prime"], "pair_runs": choice["pair_runs"]}
            filename = name + "-layout.json"
            data = layout_raw if choice["offset"] == 0 else report_bytes(new)
            files[filename] = data
            choice.update(layout=filename, layout_sha256=sha256(data).hexdigest())
    result = {
        "schema": "nasolve.stitch-register/1", "source_layout_sha256": sha256(layout_raw).hexdigest(),
        "target_sha256": card["target_sha256"], "requested_after": list(sites),
        "physical_ends": {k: [_label((k, 1)), _label((k, len(seq)))] for k, seq in strands.items()},
        "physical_links": sum(len(s) - 1 for s in strands.values()), "paired_sites": 2 * len(partners),
        "unpaired_sites": [_label((k, i)) for k, seq in strands.items() for i in range(1, len(seq) + 1)
                           if (k, i) not in partners and (k, i) not in inverse],
        "physical_five_prime": card["physical_five_prime"], "alternatives": choices,
    }
    files["register.json"] = report_bytes(result)
    return result, strands, files


def register_choice(record, offset):
    """Return a traceable signed alternative from an authenticated register."""
    choices = {choice["offset"]: choice for choice in record["alternatives"]}
    if type(offset) is not int or offset not in choices:
        raise ValueError("Select a stitch offset of -1, 0 or +1.")
    choice = choices[offset]
    if choice["status"] == "UNAVAILABLE":
        raise ValueError(choice["reason"])
    return choice


def read_register(directory):
    manifest = directory / "register.json"
    if directory.is_symlink() or manifest.is_symlink() or not manifest.is_file():
        raise ValueError("Missing or redirected stitch register.")
    record = json.loads(manifest.read_bytes())
    if not isinstance(record, dict) or record.get("schema") != "nasolve.stitch-register/1":
        raise ValueError("Supply a stitch-register packet.")
    result, strands, files = _trace(directory / "target.txt", directory / "source-layout.json",
                                    record.get("requested_after"))
    for name, expected in files.items():
        path = directory / name
        if path.is_symlink() or not path.is_file() or path.read_bytes() != expected:
            raise ValueError(f"Stitch register differs from the source drawing and target at {name}.")
    return result, strands, files


def stitch_register(target, layout, sites, output):
    """Write three traceable register hypotheses and constructible canonical layout cards."""
    if output.exists() or output.is_symlink():
        raise ValueError(f"Choose a new stitch-register output directory. {output} already exists.")
    result, _, files = _trace(target, layout, sites)
    output.mkdir()
    try:
        write_new_outputs([(output / name, raw) for name, raw in files.items()])
    except BaseException:
        if not any(output.iterdir()):
            output.rmdir()
        raise
    return result
