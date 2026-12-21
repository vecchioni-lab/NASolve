"""Trace two strands together through full crystallographic images of three duplexes."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, replace
from itertools import combinations, permutations, product
import math

import numpy as np

from .topostitch_periodic import _crystal, _op_key

# Coarse distances from the duplex continuation test, never bond restraints.
OXYGEN_SPAN = 2.5
PAIRED_SUGARS = 10.6
SEARCH_ERROR = 12.0
_MAX_PAIRS = 100_000
_BLOCK_PAIRS = 65_536
_MAX_TRIANGLES = 100_000


@dataclass(frozen=True)
class Arm:
    host: str
    reverse: bool
    phase: int
    image: object


def shift(side, slot, length, reverse, phase):
    """The 5′ ends overhang by two. Preserve the signed number of axial repeats."""
    if reverse:
        side = "B" if side == "A" else "A"
        slot = length + 3 - slot
    first = 1 if side == "A" else 3
    repeat, index = divmod(slot + phase - first, length)
    return side, index + first, repeat


def adjacent(arms, along="host"):
    """Place the intact target on cyclically reassigned hosts, including both rails."""
    for turn in range(3):
        for step in (-1, 0, 1):
            yield turn * 120, step, [
                replace(a, phase=a.phase + (-step if along == "drawing" and a.reverse else step))
                for a in arms[turn:] + arms[:turn]
            ]


class Crystal:
    def __init__(self, cell, name):
        gemmi, unit, group = _crystal(cell, name)
        self.identity = gemmi.Op("x,y,z")
        self.ops = tuple(group.operations())
        self.orth = np.array(unit.orth.mat)
        self.frac = np.array(unit.frac.mat)
        self.reciprocal = np.linalg.norm(self.frac, axis=1)

    def apply(self, xyz, op):
        return ((np.asarray(xyz) @ self.frac.T @ np.asarray(op.rot).T + op.tran)
                @ self.orth.T / op.DEN)

    @staticmethod
    def translated(op, n):
        return op.translated([int(v) * op.DEN for v in n])

    def continuation(self, host, length, points):
        """Follow both 5′ overhangs to a single adjacent axial copy, retaining close alternatives."""
        def point(side, slot, name):
            return points[host, side, slot][name]
        left = np.array([point("A", length, "O3'"), point("B", length + 2, "O5'"),
                         point("B", length + 1, "C1'"), point("B", length + 2, "C1'")])
        right = np.array([point("A", 1, "O5'"), point("B", 3, "O3'"),
                          point("A", 1, "C1'"), point("A", 2, "C1'")])
        ideal = np.array([OXYGEN_SPAN] * 2 + [PAIRED_SUGARS] * 2)
        best = []

        def consider(op, shift, delta):
            image = self.translated(op, shift)
            if image == self.identity:
                return
            ds = np.linalg.norm(delta - self.orth @ shift, axis=1)
            rms = float(np.sqrt(np.mean((ds - ideal) ** 2)))
            best.append((rms, image, ds.tolist()))

        # A local trial shell bounds the three nearest neighbours even in a skewed cell.
        deltas = [(op, left - self.apply(right, op)) for op in self.ops]
        for op, delta in deltas:
            centre = np.rint(self.frac @ delta.mean(axis=0)).astype(int)
            for move in product((-1, 0, 1), repeat=3):
                consider(op, centre + move, delta)
        upper = sorted(v[0] for v in best)[2]
        best.clear()
        # With four terms, no single error may exceed twice the RMS bound.
        radius = (ideal[:, None] + 2 * upper + 1e-7) * self.reciprocal
        for op, delta in deltas:
            centres = delta @ self.frac.T
            lo = np.ceil((centres - radius).max(axis=0))
            hi = np.floor((centres + radius).min(axis=0))
            if math.prod(np.maximum(0, hi - lo + 1)) > _MAX_PAIRS:
                raise ValueError("Too many possible axial repeats in this cell.")
            for n in product(*(range(int(x), int(y) + 1) for x, y in zip(lo, hi))):
                consider(op, n, delta)
        best.sort(key=lambda x: (x[0], _op_key(x[1])))
        if len(best) < 2 or math.isclose(best[0][0], best[1][0], abs_tol=1e-7):
            raise ValueError(f"Duplex {host} has no unique nearest two-rail continuation.")
        return best[:3]

    def join(self, left, right, error):
        """Return every common image meeting the bound at both directed crossings."""
        # If both gaps are short, their mean vector is at most the same length.
        reach = (OXYGEN_SPAN + error + 1e-7) * self.reciprocal
        extent = np.floor(0.5 + reach).astype(int)
        if math.prod(int(2 * v + 1) for v in extent) > 1000:
            raise ValueError("Too many lattice translations for this unit cell.")
        # Limit the temporary (host × host × crossing × XYZ) arrays, even
        # when a long arm has very few compatible crossing positions.
        count = 0
        stride = max(1, _BLOCK_PAIRS // len(right))
        for start in range(0, len(left), stride):
            for i, j, op, ds in self._block(left[start:start + stride], right, error, extent):
                count += 1
                if count > _MAX_PAIRS:
                    raise ValueError("The two-arm image search is too ambiguous to enumerate.")
                yield start + i, j, op, ds

    def _block(self, left, right, error, extent):
        for op in self.ops:
            delta = left[:, None] - self.apply(right, op)[None, :]
            centres = np.rint(delta.mean(axis=2) @ self.frac.T).astype(int)
            for move in product(*(range(-v, v + 1) for v in extent)):
                n = centres + move
                ds = np.linalg.norm(delta - (n @ self.orth.T)[:, :, None], axis=-1)
                for i, j in zip(*np.where(np.max(abs(ds - OXYGEN_SPAN), axis=2) <= error + 1e-7)):
                    yield int(i), int(j), self.translated(op, n[i, j]), tuple(ds[i, j].tolist())


def closed(ab, ac, bc):
    """Require one image per host and exact closure, including whole-cell translations."""
    from_a = defaultdict(list)
    for i, k, op, ds in ac:
        from_a[i].append((k, op, ds))
    across = {(j, k, _op_key(op)): ds for j, k, op, ds in bc}
    for i, j, op_b, d_ab in ab:
        inv = op_b.inverse()
        for k, op_c, d_ac in from_a[i]:
            d_bc = across.get((j, k, _op_key(inv.combine(op_c))))
            if d_bc is not None:
                yield (i, j, k), (op_b, op_c), d_ab + d_ac + d_bc


def locate(arm, side, slot, length, repeats):
    rail, t, wrap = shift(side, slot, length, arm.reverse, arm.phase)
    image = arm.image
    if wrap:
        op = repeats[arm.host]
        for _ in range(abs(wrap)):
            image = image.combine(op if wrap > 0 else op.inverse())
    return (arm.host, rail, t), image


def pair_tables(design, points, crystal, repeats):
    """Index both directed spans under one common image per face, before testing closure."""
    n, axes = design.length, design.axes
    states = list(product((False, True), range(n)))
    arrays = {}
    joins = {}
    for a, b in combinations(axes, 2):
        ends = {a: [], b: []}
        for ch, i in design.donors:
            first = design.slots[ch, i]
            second = design.slots[ch, i + 1]
            if {first[0], second[0]} == {a, b}:
                ends[first[0]].append((*first[1:], "O3'"))
                ends[second[0]].append((*second[1:], "O5'"))
        for target in (a, b):
            for host in axes:
                rows = []
                for reverse, phase in states:
                    arm = Arm(host, reverse, phase, crystal.identity)
                    pair = []
                    for side, t, atom in ends[target]:
                        source, op = locate(arm, side, t, n, repeats)
                        pair.append(crystal.apply(points[source][atom], op))
                    rows.append(pair)
                arrays[a, b, target, host] = np.array(rows)
        for h1, h2 in permutations(axes, 2):
            joins[a, b, h1, h2] = list(crystal.join(arrays[a, b, a, h1], arrays[a, b, b, h2], SEARCH_ERROR))
    return joins


def solve(design, points, crystal, repeats):
    """Find possible traces. Each alternative maps an entire ordered target to three distinct hosts."""
    axes = design.axes
    states = list(product((False, True), range(design.length)))
    joins = pair_tables(design, points, crystal, repeats)
    choices = []
    for hosts in permutations(axes):
        pairs = [joins[axes[i], axes[j], hosts[i], hosts[j]] for i, j in combinations(range(3), 2)]
        for indices, images, ds in closed(*pairs):
            if len(choices) >= _MAX_TRIANGLES:
                raise ValueError("Too many complete traces. No assignment was selected.")
            arms = [Arm(host, *states[i], op)
                    for host, i, op in zip(hosts, indices, (crystal.identity, *images))]
            error = max(abs(d - OXYGEN_SPAN) for d in ds)
            choices.append((error, arms))
    # Preserve all equal minima. The order within a tie has no scientific meaning.
    return sorted(choices, key=lambda row: row[0])
