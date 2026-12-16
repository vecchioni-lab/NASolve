"""Compare the chemical registers on three fixed duplexes before molecular replacement."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from hashlib import sha256
from itertools import permutations, takewhile
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from .automr_input import read_sequence_file
from .drawn_register_constructor import _design_tracks, _starts
from .fixed_track_register import _check_polarity, _drawing_paths
from .nick_register import _snapshot
from .pre_mr_drawing import parse_starts


class _Tracks:
    def __init__(self, sequences, centre, axes, tracks):
        self.sequences, self.centre, self.axes, self.tracks = sequences, centre, axes, tracks
        self.by_track = {tuple(track): site for site, track in tracks.items()}
        if len(self.by_track) != len(tracks):
            raise ValueError("Two drawing addresses occupy one physical track slot")
        self.pairs = [(site, self.by_track[rod, "B", n]) for (rod, side, n), site in self.by_track.items()
                      if side == "A" and (rod, "B", n) in self.by_track]
        self.unpaired = tracks.keys() - {site for pair in self.pairs for site in pair}
        cyclic = [axes[i:] + axes[:i] for i in range(3)]
        self.orders = cyclic + [list(o) for o in permutations(axes) if list(o) not in cyclic]


@dataclass
class _Material:
    """All sites below are in the same reference drawing frame for every assignment."""
    bases: dict
    joins: set
    ends: dict
    pairs: set
    centre: str
    five_prime: dict

    @property
    def cut(self):
        first, last = self.ends[self.centre]
        return last, first

    def fingerprint(self, tracks, *, close_centre=False):
        # Closing only the named centre is a diagnostic for locating a difference.
        # Keep 5′ and 3′ ends distinct. Identical copies need no strand-label equality.
        kept = {s: tips for s, tips in self.ends.items() if not close_centre or s != self.centre}
        joins = self.joins | {self.cut} if close_centre else self.joins
        state = [sorted((site, tracks[site], base) for site, base in self.bases.items()),
                 sorted(joins), sorted((a, self.five_prime[s]) for s, (a, _) in kept.items()),
                 sorted(b for _, b in kept.values()), sorted(self.pairs)]
        return sha256(json.dumps(state, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def _material(layout, paths, lookup, five_prime):
    bases = {lookup[s, n]: base for s, seq in layout.sequences.items() for n, base in enumerate(seq, 1)}
    joins = {(lookup[a], lookup[b]) for path in paths.values() for a, b in zip(path, path[1:])}
    ends = {strand: (lookup[path[0]], lookup[path[-1]]) for strand, path in paths.items()}
    pairs = {tuple(sorted((lookup[a], lookup[b]))) for a, b in layout.pairs}
    return _Material(bases, joins, ends, pairs, layout.centre, five_prime)


def _terminal_groups(drawn, five_prime, schema):
    """Raw NAPrep drawings locate ends; the physical order supplies their incoming chemistry."""
    supplied = dict(five_prime or {})
    common = supplied.pop("all", None)
    if set(supplied) - drawn.keys() or any(g not in ("OH", "P") for g in supplied.values()):
        raise ValueError("5′ groups must name design strands and be OH or P")
    if common is not None and common not in ("OH", "P"):
        raise ValueError("The common 5′ group must be OH or P")
    if schema.startswith("nasolve.duplex-layout/"):
        if common == "P" or "P" in supplied.values():
            raise ValueError("The declared 5′ groups disagree with this verified all-hydroxyl layout")
        return dict.fromkeys(drawn, "OH"), "fingerprinted_duplex_layout"
    groups = {s: supplied.get(s, common) for s in drawn}
    if None in groups.values():
        raise ValueError("Supply 5′ groups for every strand of a NAPrep drawing, e.g. --five-prime all=OH")
    return groups, "supplied_physical_order_chemistry"


def _end(layout, path, lookup, *, five_prime):
    ordered = path if five_prime else list(reversed(path))
    overhang = list(takewhile(layout.unpaired.__contains__, ordered))
    if not five_prime:
        overhang.reverse()
    tip = ordered[0]
    return {"drawing": tip, "reference_site": lookup[tip], "track": layout.tracks[lookup[tip]],
            "unpaired_sequence_5to3": "".join(layout.sequences[s][n - 1] for s, n in overhang),
            "unpaired_reference_sites_5to3": [lookup[d] for d in overhang]}


def _candidate(layout, paths, order_index, permutation_index, parent, parent_keys, polarity_error):
    order = layout.orders[permutation_index]
    mapping = dict(zip(layout.axes, order))
    shift = permutation_index if permutation_index < 3 else None
    start = paths[layout.centre][0][1]
    assignment = "cyclic" if shift is not None else "reversed_fixed_tracks"
    name = f"shift-{shift}" if shift is not None else f"reverse-{permutation_index - 3}"
    row = {"id": f"order-{order_index}.{name}.start-{start}", "order_index": order_index, "assignment": assignment,
           "rod_order": order, "target_to_reference_rod": mapping, "rod_shift": shift, "centre_start": start}
    lookup, missing = {}, []
    tracks = layout.tracks
    for site, (rod, side, slot) in sorted(tracks.items()):
        host = (mapping[rod], side, slot)
        if host in layout.by_track:
            lookup[site] = layout.by_track[host]
        else:
            missing.append({"drawing": site, "required_reference_track": host})
    if missing:
        return {**row, "relationship": "unavailable_fixed_slots", "missing_slots": missing,
                "action": "requires_another_track_or_pose", "requires_coordinate_preview": False}
    if polarity_error:
        return {**row, "relationship": "incompatible_directed_polarity", "reason": polarity_error,
                "action": "requires_another_track_or_pose", "requires_coordinate_preview": False}
    candidate = _material(layout, paths, lookup, parent.five_prime)
    complete = candidate.fingerprint(tracks)
    closed = candidate.fingerprint(tracks, close_centre=True)
    if complete == parent_keys[0]:
        relationship, action = "unchanged_fixed_track_material", "reuse_identical_declared_material"
    elif closed == parent_keys[1]:
        relationship, action = "different_centre_cut", "preview_and_accommodate_centre_recut"
    else:
        relationship, action = "different_fixed_track_material", "preview_resequencing_and_changed_joins"
    added, removed = sorted(candidate.joins - parent.joins), sorted(parent.joins - candidate.joins)
    # Joins span different physical rods only at a crossover, irrespective of the new strand name.
    added_cross = [(a, b) for a, b in added if tracks[a][0] != tracks[b][0]]
    removed_cross = [(a, b) for a, b in removed if tracks[a][0] != tracks[b][0]]
    ends = [{"strand": strand, "five_prime": {**_end(layout, path, lookup, five_prime=True),
                                              "group": parent.five_prime[strand]},
             "three_prime": _end(layout, path, lookup, five_prime=False)}
            for strand, path in sorted(paths.items())]
    changed = [{"reference_site": site, "track": tracks[site], "from": parent.bases[site], "to": base}
               for site, base in sorted(candidate.bases.items()) if base != parent.bases[site]]
    physical_groups = {a: parent.five_prime[s] for s, (a, _) in candidate.ends.items()}
    baseline_groups = {a: parent.five_prime[s] for s, (a, _) in parent.ends.items()}
    changed_first = [{"reference_site": k, "from": baseline_groups.get(k), "to": physical_groups.get(k)}
                     for k in sorted(physical_groups.keys() | baseline_groups.keys())
                     if baseline_groups.get(k) != physical_groups.get(k)]
    return {**row, "relationship": relationship, "action": action,
            "requires_coordinate_preview": relationship != "unchanged_fixed_track_material", "material_sha256": complete,
            "centre_closed_sha256": closed, "centre_cut": candidate.cut, "ends": ends,
            "changed_bases": changed, "changed_five_prime_groups": changed_first, "added_joins": added, "removed_joins": removed,
            "added_crossover_joins": added_cross, "removed_crossover_joins": removed_cross,
            "added_pairs": sorted(candidate.pairs - parent.pairs), "removed_pairs": sorted(parent.pairs - candidate.pairs)}


def plan_registers(design, reference, *, orders=(), axes=None, centre=None, layout_order=None, accepted=(),
                   reference_starts=None, five_prime=None, lattice_mtz=None, normal_fractional=None, pivot_fractional=None):
    """Enumerate distinct declared materials and exact relabels on one fixed duplex layout."""
    from .register_symmetry import whole_body_decisions

    design = Path(design)
    starts = dict(reference_starts or {})
    with TemporaryDirectory(prefix="nasolve-register-plan-") as temp:
        stage = Path(temp)
        refs = {"design": _snapshot(stage, "design", design), "target": _snapshot(stage, "target", reference)}
        drawn, centre, axes, tracks = _design_tracks(stage, design, refs, axes, centre, layout_order, accepted, starts)
        if len(drawn) != 7 or len(axes) != 3 or set(starts) - {centre}:
            raise ValueError("Expected seven strands, three directed axes and a single centre strand")
        schema = json.loads((stage / refs["design"]["path"]).read_bytes())["schema"]
        groups, end_source = _terminal_groups(drawn, five_prime, schema)
        layout = _Tracks(drawn, centre, axes, tracks)
        ordered_files = [refs["target"]] + [_snapshot(stage, f"order-{i}", src) for i, src in enumerate(orders, 1)]
        choices, order_status = [], []
        for i, source in enumerate(ordered_files):
            seqs = read_sequence_file(stage / source["path"])
            options, reason = [], None
            if seqs.keys() != drawn.keys():
                reason = "The ordered strand IDs differ from the seven drawn strands"
            elif any(seqs[s] != drawn[s] for s in drawn if s != centre):
                changed = sorted(s for s in drawn if s != centre and seqs[s] != drawn[s])
                reason = f"Open strand orders differ from the 5′→3′ drawing on {', '.join(changed)}"
            else:
                options = _starts(drawn[centre], seqs[centre])
                if not options:
                    reason = f"The physical centre order on {centre} is not a rotation of the drawn sequence"
            if reason and i == 0:
                raise ValueError(reason)
            order_status.append({"status": "unmatched_physical_order", "reason": reason} if reason
                                else {"status": "sequence_compatible"})
            choices.append(options)
        if centre not in starts and len(choices[0]) != 1:
            raise ValueError(f"Choose --reference-start {centre}=POSITION from {choices[0]} to name the parent")
        reference_start = starts.get(centre, choices[0][0])
        if type(reference_start) is not int or reference_start not in choices[0]:
            raise ValueError(f"The declared reference start on {centre} must be one of {choices[0]}")
        parent = _material(layout, _drawing_paths(drawn, centre, reference_start), {s: s for s in tracks}, groups)
        parent_keys = parent.fingerprint(tracks), parent.fingerprint(tracks, close_centre=True)
        physical_sites = {d: {"track": t} for d, t in tracks.items()}
        paths_by_start = {start: _drawing_paths(drawn, centre, start) for options in choices for start in options}
        polarity_errors = {}
        for start, paths in paths_by_start.items():
            try:
                for path in paths.values():
                    _check_polarity(path, physical_sites)
            except ValueError as exc:
                if start == reference_start:
                    raise
                polarity_errors[start] = str(exc)
        candidates = []
        for i, options in enumerate(choices):
            for j in range(len(layout.orders)):
                for start in options:
                    row = _candidate(layout, paths_by_start[start], i, j, parent, parent_keys, polarity_errors.get(start))
                    candidates.append(row)
        classes = {}
        for row in candidates:
            if "material_sha256" in row:
                classes.setdefault(row["material_sha256"], []).append(row["id"])
        parent_id = f"order-0.shift-0.start-{reference_start}"
        for row in candidates:
            if row.get("material_sha256") in classes:
                members = classes[row["material_sha256"]]
                row["same_material_representative"] = parent_id if parent_id in members else members[0]
        cyclic = [row for row in candidates if row["assignment"] == "cyclic"]
        applicable = [row for row in cyclic if "same_material_representative" in row]
        def source_id(ref):
            return {"file": Path(ref["path"]).name, "bytes": ref["bytes"], "sha256": ref["sha256"]}
        sources = {k: source_id(r) for k, r in refs.items() if k != "target"}
        attached = (stage / refs["design"]["path"]).with_name("drawing.json")
        if attached.exists() and attached != stage / refs["design"]["path"]:
            sources["attached_drawing"] = {"file": "drawing.json", "sha256": sha256(attached.read_bytes()).hexdigest()}
        whole = whole_body_decisions(lattice_mtz, normal_fractional, pivot_fractional)
        result = {"schema": "nasolve.drawn-register-plan/1", "axes": axes, "centre": centre,
                  "sources": sources, "orders": [{**source_id(r), **status, "compatible_starts": s}
                                               for r, status, s in zip(ordered_files, order_status, choices)],
                  "chemistry": {"bases": "canonical_DNA", "five_prime": groups, "five_prime_source": end_source,
                                "three_prime": "standard_unmodified", "lattice_mates_assigned": False,
                                "all_hydroxyl_seed_policy_compatible": all(g == "OH" for g in groups.values())},
                  "sites": len(tracks), "directed_joins": len(parent.joins), "drawn_pairs": len(layout.pairs),
                  "parent_id": parent_id, "parent_available_for_backtrack": True,
                  "cyclic_registers": {"descriptions": len(cyclic), "on_existing_slots": len(applicable),
                                       "fixed_materials": len({r["material_sha256"] for r in applicable}),
                                       "materials_with_centre_closed": len({r["centre_closed_sha256"] for r in applicable})},
                  "candidates": candidates, "same_fixed_track_material": classes, "whole_body": whole}
        # Give library callers the same arrays and numeric types as the serialized command.
        return json.loads(json.dumps(result, allow_nan=False))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("design", type=Path, help="NAPrep pair register or NASolve duplex layout")
    p.add_argument("reference", type=Path, help="Seven physically ordered strands to use as the unchanged parent")
    p.add_argument("--order", type=Path, action="append", default=[], help="Additional ordered strand file")
    p.add_argument("--axes", nargs=3, metavar=("FIRST", "SECOND", "THIRD"), help="Directed rod order of a drawing")
    p.add_argument("--centre", help="Centre strand of a physical NASolve layout")
    p.add_argument("--layout-order", type=Path, help="Original order fingerprinted by a NASolve layout")
    p.add_argument("--reference-start", "--strand-start", action="append", default=[], metavar="CHAIN=POSITION")
    p.add_argument("--accept-issue", action="append", default=[], metavar="CODE")
    p.add_argument("--five-prime", action="append", default=[], metavar="CHAIN=OH|P",
                   help="Declare all raw drawing 5′ groups, e.g. --five-prime all=OH --five-prime G=P")
    p.add_argument("--lattice-mtz", type=Path, help="MTZ header in the supplied setting")
    p.add_argument("--normal-fractional", type=float, nargs=3, metavar=("U", "V", "W"),
                   help="Hypothesized direct fractional triangle normal")
    p.add_argument("--pivot-fractional", type=float, nargs=3, metavar=("X", "Y", "Z"),
                   help="Hypothesized pivot in the MTZ fractional frame")
    args = p.parse_args(argv)
    try:
        groups = {}
        for item in args.five_prime:
            strand, separator, group = item.partition("=")
            if not separator or not strand or strand in groups:
                raise ValueError("Use --five-prime CHAIN=OH|P once for each named chain or all")
            groups[strand] = group
        result = plan_registers(args.design, args.reference, orders=args.order, axes=args.axes, centre=args.centre,
                                layout_order=args.layout_order, reference_starts=parse_starts(args.reference_start),
                                accepted=args.accept_issue, five_prime=groups, lattice_mtz=args.lattice_mtz,
                                normal_fractional=args.normal_fractional, pivot_fractional=args.pivot_fractional)
    except (ValueError, OSError, ImportError, RuntimeError) as exc:
        print(f"Register plan failed: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
