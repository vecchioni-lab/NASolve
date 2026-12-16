"""Compare both base poses and the fixed sugar in identical parent maps."""
from __future__ import annotations

from itertools import product
from math import dist

from .junction_population_reference import _BASE_ATOMS
from .nick_catcher import _difference_grid
from .topostitch_chi_geometry import _atoms, _frame

_RING = ("O4'", "C1'", "C2'", "C3'", "C4'")


class ParentMaps:
    """The command uses only the two declared coefficient pairs, never a new scale or phases."""

    def __init__(self, st, path, main, difference, dataset_id, gemmi):
        import numpy as np

        if len(set([*main, *difference])) != 4:
            raise ValueError("Supply separate main and difference coefficient pairs")
        mtz = gemmi.read_mtz_file(str(path))
        self.maps = {name: _difference_grid(st, mtz, f, phi, dataset_id, gemmi, np)
                     for name, (f, phi) in (("main", main), ("difference", difference))}
        self.metadata = {k: data for k, (_, data) in self.maps.items()}
        self.offsets = np.array([p for p in product(range(-4, 5), repeat=3)
                                 if sum(i*i for i in p) <= 16], dtype=float)/2

    def _samples(self, xyz):
        return {name: (grid.interpolate_position_array(xyz, order=3).astype(float) - info["mean"])/info["sigma"]
                for name, (grid, info) in self.maps.items()}

    def measure(self, residue):
        import numpy as np

        atoms = _atoms(residue)
        base = [n for n in _BASE_ATOMS[residue.name[1]].split() if n != _frame(residue)[2]]
        names = base + list(_RING)
        xyz = np.array([atoms[name].pos.tolist() for name in names])
        samples = self._samples(xyz)
        data = {"atoms": {name: {"asu_A": xyz[i].tolist(),
                                 **{k: float(v[i]) for k, v in samples.items()}}
                          for i, name in enumerate(names)}}
        for group, points in (("base", slice(0, len(base))), ("sugar", slice(len(base), None))):
            probes = (xyz[points, None, :] + self.offsets).reshape(-1, 3)
            signed = self._samples(probes)["difference"]
            data[group] = {
                "main_mean_sigma": float(samples["main"][points].mean()),
                "difference_mean_sigma": float(samples["difference"][points].mean()),
                "local_extrema": [{"asu_A": probes[i].tolist(), "difference_sigma": float(signed[i])}
                                  for i in (signed.argmin(), signed.argmax())],
            }
        return data


def sugar_alerts(density):
    if not density:
        return ["maps_absent"]
    if any(abs(p["difference_sigma"]) >= 3 for d in density.values() for p in d["sugar"]["local_extrema"]):
        return ["sugar_difference"]
    return []


def density_holds(before, after, moving):
    """Visible conservative review flags. No score can authorize a structural change."""
    if not before:
        return ["maps_absent"]
    holds = set(sugar_alerts(before))
    for side in moving:
        old, new = before[side], after[side]
        if new["base"]["main_mean_sigma"] < 1:
            holds.add("weak_new_main")
        # A half-turn nearly exchanges several ring sites. Loss at a named
        # atom need not remove density from that position (e.g. C8 and C4).
        ring = [n for n in old["atoms"] if n not in _RING]
        for name in ring:
            point, trial = old["atoms"][name], new["atoms"][name]
            closest = min(dist(point["asu_A"], new["atoms"][n]["asu_A"]) for n in ring)
            trial["prior_site_to_nearest_new_base_A"] = closest
            if closest >= 1 and point["main"] >= 1 and trial["main"] < point["main"] - .5:
                holds.add("loss_of_main_support")
            if (closest >= 1 and point["difference"] >= 3) or trial["difference"] <= -3:
                holds.add("opposed_by_signed_density")
    return sorted(holds)
