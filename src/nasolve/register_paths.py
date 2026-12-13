"""Propose terminal block transfers from the target order and paired sugar positions."""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
import math

from .nick_catcher import _alt, _name, _read_model
from .topostitch_images import closest_atom_images
from .topostitch_periodic import _crystal

_PAIR_SPAN = 10.5
_JOIN_CHORD = 2.6


def bind_path_chains(target, by_chain, pins):
    """Identical labels are a reported hypothesis. Explicit bindings take precedence."""
    if set(pins) - set(target) or set(pins.values()) - set(by_chain) or len(set(pins.values())) != len(pins):
        raise ValueError("Supply distinct author assignments that occur in the drawing and model")
    binding = {strand: pins.get(strand, strand) for strand in target}
    if set(binding.values()) != set(by_chain) or len(binding) != len(by_chain):
        return None
    return binding


def physical_pairs(card, target, target_digest):
    """Read literal physical ordinals for diagnosis, including noncomplementary drawn pairs."""
    from .pre_mr_parts import _span

    if set(card) != {"schema", "target_sha256", "physical_five_prime", "axes", "pair_runs"}:
        raise ValueError("Unexpected fields in the physical duplex layout")
    if (card["schema"] != "nasolve.duplex-layout/1" or card["target_sha256"] != target_digest or
            card["physical_five_prime"] != "hydroxyl"):
        raise ValueError("The physical layout must bind this exact linear order and the seven 5′ hydroxyl ends")
    axes = card["axes"]
    if not isinstance(axes, list) or len(axes) != 3 or len(set(axes)) != 3 or set(axes) - set(target):
        raise ValueError("The physical layout requires three different target axes")
    pairs, claimed = [], set()
    if not isinstance(card["pair_runs"], list) or not card["pair_runs"]:
        raise ValueError("Expected at least one drawn pair run")
    for run in card["pair_runs"]:
        if not isinstance(run, list) or len(run) != 2:
            raise ValueError("Each physical pair run requires two antiparallel ranges")
        for a, b in zip(_span(run[0], target, 1), _span(run[1], target, -1), strict=True):
            if a in claimed or b in claimed or (a[0] in axes) == (b[0] in axes):
                raise ValueError("Each drawn pair needs two unique residues and exactly one axis")
            pairs.append((a, b))
            claimed.update((a, b))
    return pairs


def ordered_pairs(tracks, centre, centre_start, centre_length):
    slots = defaultdict(list)
    for (chain, pos), (axis, _, slot) in tracks.items():
        ordinal = (pos - centre_start) % centre_length + 1 if chain == centre else pos
        slots[axis, slot].append((chain, ordinal))
    return [tuple(sites) for sites in slots.values() if len(sites) == 2]


def _atom_sites(residues):
    sites = {}
    for key, (residue, _) in residues.items():
        xyz, conformers = {}, set()
        for atom in residue:
            name = _name(atom)
            if name not in {"C1'", "O3'", "O5'", "P", "OP1", "OP2", "OP3"} or atom.occ <= 0:
                continue
            if _alt(atom):
                conformers.add(_alt(atom))
            if name in xyz or not math.isfinite(atom.occ) or atom.occ > 1.00001 or not all(math.isfinite(v) for v in atom.pos):
                raise ValueError(f"Ambiguous or nonfinite {name} at {key}")
            xyz[name] = tuple(atom.pos)
        if len(conformers) > 1:
            raise ValueError(f'Choose a single occupied sugar/backbone conformer at {key}')
        if not {"C1'", "O3'", "O5'"} <= xyz.keys():
            raise ValueError(f"Missing sugar or backbone oxygen at {key}")
        sites[key] = (residue.name[1], xyz)
    return sites


class _CrystalDistances:
    def __init__(self, model, model_number, sites):
        import gemmi
        structure, _ = _read_model(model, model_number, gemmi)
        if not structure.cell.is_crystal() or not structure.spacegroup_hm:
            raise ValueError("A measured crystal cell and space group are required for a terminal transfer")
        self.gemmi, _, self.group = _crystal(list(structure.cell.parameters), structure.spacegroup_hm)
        self.cell = structure.cell
        self.sites = sites
        # Keep all caches local to this model and this assessment.
        self.pair_error = lru_cache(None)(self._pair_error)
        self.seam = lru_cache(None)(self._seam)

    def _pair_error(self, a, b):
        images = closest_atom_images(self.sites[a][1]["C1'"], self.sites[b][1]["C1'"],
                                     self.cell, self.group, self.gemmi)
        return abs(images[0]["distance_A"] - _PAIR_SPAN)

    def image_xyz(self, xyz, operator):
        frac = self.cell.fractionalize(self.gemmi.Position(*xyz))
        image = self.gemmi.Op(operator).apply_to_xyz(list(frac))
        return tuple(self.cell.orthogonalize(self.gemmi.Fractional(*image)))

    def _seam(self, up, down, moving_up):
        left, right = self.sites[up][1], self.sites[down][1]
        oxygens = (left["O3'"], right["O5'"])
        fixed, moving = reversed(oxygens) if moving_up else oxygens
        images = closest_atom_images(fixed, moving, self.cell, self.group, self.gemmi, target_distance_A=_JOIN_CHORD)
        operator = images[0]["image"]["operator_xyz"]
        distance = None
        if "P" in right:
            o3, p = left["O3'"], right["P"]
            if moving_up:
                o3 = self.image_xyz(o3, operator)
            else:
                p = self.image_xyz(p, operator)
            distance = math.dist(o3, p)
        return {"upstream": list(up), "downstream": list(down), "moved_upstream": moving_up,
                "image": operator, "O3_O5_A": images[0]["distance_A"], "O3_existing_P_A": distance,
                "alternative": {"image": images[1]["image"]["operator_xyz"], "O3_O5_A": images[1]["distance_A"]}}


def _hypotheses(paths, donor, recipient, excess):
    """Four transfers × one unchanged/rotated companion. All blocks retain biochemical direction."""
    for source_end in ("5prime", "3prime"):
        source = paths[donor]
        if source_end == "5prime":
            block, remainder = source[:excess], source[excess:]
        else:
            block, remainder = source[-excess:], source[:-excess]
        for target_end in ("5prime", "3prime"):
            trial = dict(paths)
            trial[donor] = remainder
            core = paths[recipient]
            moving_up = target_end == "5prime"
            trial[recipient] = block + core if moving_up else core + block
            seam = (block[-1], core[0], True) if moving_up else (core[-1], block[0], False)
            transfer = {"from": [donor, source_end], "to": [recipient, target_end], "count": excess}
            yield transfer, None, trial, [(block, seam)]
            for chain, original in paths.items():
                if chain in (donor, recipient):
                    continue
                for split in range(1, len(original)):
                    prefix, suffix = original[:split], original[split:]
                    moves_prefix = len(prefix) < len(suffix)
                    moving = prefix if moves_prefix else suffix
                    companion = {"strand": chain, "new_first_ordinal": split+1,
                                 "moved_end": "5prime" if moves_prefix else "3prime", "count": len(moving)}
                    # The new join is old last → old first. Their local 5′ direction is preserved.
                    joins = [(block, seam), (moving, (original[-1], original[0], not moves_prefix))]
                    yield transfer, companion, {**trial, chain: suffix + prefix}, joins


def _metrics_key(row):
    m = row["metrics"]
    return m["mean_pair_error_A"], m["worst_new_chord_error_A"], m["base_substitutions"]


def _frontier(rows):
    best = []
    for row in rows:
        x = _metrics_key(row)
        if any(all(a <= b for a, b in zip(y, x)) and y != x for y in best):
            continue
        best = [y for y in best if not (all(a <= b for a, b in zip(x, y)) and x != y)]
        if x not in best:
            best.append(x)
    frontier = set(best)
    return [row["id"] for row in rows if _metrics_key(row) in frontier]


def propose_paths(model, model_number, inventory, measured, target, pairs, binding, pins, parent_digest, max_comparisons):
    """Evaluate one terminal imbalance plus up to one independent same-length recut."""
    if binding is None:
        return {"status": "NEED_CHAIN_ASSIGNMENTS", "reason": "Give --chain DRAWING=AUTHOR for the unmatched chains."}
    if measured["broken_steps"] or measured["physical_segment_count"] != len(target):
        return {"status": "REVIEW_INTERRUPTED_PATHS", "reason": "Each source strand needs one continuous measured segment."}
    residues, by_chain = inventory
    paths = {s: by_chain[binding[s]] for s in sorted(target)}
    balance = {s: len(sites) - len(target[s]) for s, sites in paths.items()}
    donors, recipients = [s for s in paths if balance[s] > 0], [s for s in paths if balance[s] < 0]
    if len(donors) != 1 or len(recipients) != 1 or sum(balance.values()):
        return {"status": "OUTSIDE_SINGLE_TRANSFER", "length_excess": balance}
    if not pairs:
        return {"status": "NEED_DRAWN_PAIRS"}
    donor, recipient = donors[0], recipients[0]
    count = 4 * (1 + sum(len(path)-1 for chain, path in paths.items() if chain not in (donor, recipient)))
    comparisons = count * (len(pairs) + len(residues))
    if comparisons > max_comparisons:
        return {"status": "PATH_COMPARISON_BUDGET", "candidate_count": count,
                "required_comparisons": comparisons, "max_path_comparisons": max_comparisons}
    sites = _atom_sites(residues)
    distances = _CrystalDistances(model, model_number, sites)
    complementary = {"A": "T", "T": "A", "C": "G", "G": "C"}
    conflicts = [[a, b] for a, b in pairs if complementary[target[a[0]][a[1]-1]] != target[b[0]][b[1]-1]]
    summaries, leading, best_key = [], None, None
    for number, (transfer, companion, trial, joins) in enumerate(_hypotheses(paths, donor, recipient, balance[donor]), 1):
        errors = [distances.pair_error(trial[a][i-1], trial[b][j-1]) for (a, i), (b, j) in pairs]
        mismatch = sum(sites[site][0] != letter for s, route in trial.items()
                       for site, letter in zip(route, target[s], strict=True))
        seams = [distances.seam(*edge) for _, edge in joins]
        metrics = {"mean_pair_error_A": math.fsum(errors) / len(errors), "base_substitutions": mismatch,
                   "worst_new_chord_error_A": max(abs(s["O3_O5_A"] - _JOIN_CHORD) for s in seams)}
        summary = {"id": number, "transfer": transfer, "companion": companion, "new_joins": seams, "metrics": metrics}
        summaries.append(summary)
        key = (*_metrics_key(summary), len(joins), number)
        if best_key is None or key < best_key:
            best_key = key
            images = {site: seam["image"] for (moving, _), seam in zip(joins, seams) for site in moving}
            assignment = []
            for s, route in trial.items():
                for i, site in enumerate(route, 1):
                    base, atoms = sites[site]
                    five_prime = i == 1
                    phosphate = sorted(atoms.keys() & {"P", "OP1", "OP2", "OP3"})
                    assignment.append({"strand": s, "ordinal": i, "author": list(site),
                                       "image": images.get(site, "x,y,z"), "source_base": base,
                                       "target_base": target[s][i-1], "five_prime": five_prime,
                                       "observed_P_atoms": phosphate,
                                       "expected_P_atoms": [] if five_prime else ["OP1", "OP2", "P"]})
            leading = {**summary, "assignment": assignment}
    summaries.sort(key=lambda row: (*_metrics_key(row), len(row["new_joins"]), row["id"]))
    frontier = _frontier(summaries)
    assigned = {(r["strand"], r["ordinal"]): r for r in leading["assignment"]}
    for row in assigned.values():
        key = tuple(row["author"])
        original = sites[key][1]["C1'"]
        row["source_C1_A"] = list(original)
        row["proposed_C1_A"] = list(distances.image_xyz(original, row["image"])) if row["image"] != "x,y,z" else list(original)
    leading["paired_sugars"] = [
        {"target": [a, b], "written_frame_A": math.dist(assigned[a]["proposed_C1_A"], assigned[b]["proposed_C1_A"]),
         "periodic_error_A": distances.pair_error(tuple(assigned[a]["author"]), tuple(assigned[b]["author"]))}
        for a, b in pairs]
    return {"schema": "nasolve.terminal-paths/1", "status": "PROPOSED_PATHS", "parent_sha256": parent_digest,
            "model_number": model_number, "cell": list(distances.cell.parameters), "space_group": distances.group.xhm(),
            "strand_to_author": binding, "explicit_bindings": sorted(pins), "length_excess": balance,
            "source_paths": paths,
            "target_pairs": pairs, "target_pair_count": len(pairs), "noncomplementary_target_pairs": conflicts,
            "pair_reference_A": _PAIR_SPAN, "new_join_chord_reference_A": _JOIN_CHORD, "candidates": summaries,
            "pareto_candidate_ids": frontier, "leading_route": leading,
            "leading_metrics_tied": sum(_metrics_key(r) == _metrics_key(leading) for r in summaries),
            "adopted": False}
