"""Check movements without alignment and, when justified, pack whole finite molecules."""
from __future__ import annotations

import math

import gemmi
import numpy as np
from scipy.spatial import cKDTree

from .pre_mr_repeat_geometry import _summarize
from .topostitch_transport import crystallographic_image

# Allow for serialization of a coordinate, not an independent least-squares fit.
_FRAME_TOLERANCE = 1.e-5


def _witnesses(keys, xyz, fixed):
    """Three noncollinear unchanged atom addresses witness the original Cartesian axes."""
    if len(fixed) < 3:
        return []
    a = fixed[0]
    offsets = xyz[fixed] - xyz[a]
    b = fixed[np.argmax(np.linalg.norm(offsets, axis=1))]
    areas = np.linalg.norm(np.cross(xyz[b] - xyz[a], offsets), axis=1)
    if max(areas) < .01:
        return []
    return [list(keys[i]) for i in (a, b, fixed[np.argmax(areas)])]


def movement(original, atoms, register, copies, assembly):
    """Retain the full displacement field. The three copies may lack a 5′ phosphate."""
    keys = sorted(original)
    xyz = np.array([original[k] for k in keys])
    delta = np.array([atoms[k] for k in keys]) - xyz
    d = np.linalg.norm(delta, axis=1)
    fixed = np.flatnonzero(d <= _FRAME_TOLERANCE)
    imax = int(d.argmax())
    frame = assembly["source_frame"]
    images = [crystallographic_image(frame["cell"], frame["space_group"], op)
              for op in assembly["images"]]
    # Express displacement of each available atom back in its own representative axes.
    representative = {tuple(site): group for group, sites in copies.items() for site in sites}
    prior = {}
    residual = 0.
    for k, v in zip(keys, delta):
        r = images[register[k[:2]]["arm"]].rotation
        common = v @ np.asarray(r)
        others = prior.setdefault((representative[k[:2]], k[2]), [])
        for first in others:
            residual = max(residual, math.dist(common, first))
        others.append(common)
    paired = np.array([register[k[:2]]["paired"] for k in keys])
    c1 = [k[2] == "C1'" for k in keys]
    return {
        "max_A": float(d[imax]), "atom": list(keys[imax]),
        "C1_rms_A": float(np.sqrt(np.mean(d[c1]**2))),
        "paired_max_A": float(d[paired].max()) if paired.any() else None,
        "overhang_max_A": float(d[~paired].max()) if (~paired).any() else None,
        "tolerance_A": _FRAME_TOLERANCE, "unchanged_atoms": len(fixed),
        "frame_witnesses": _witnesses(keys, xyz, fixed), "copy_residual_A": residual,
    }


def cell_contacts(assembly, atoms, moves):
    """Conditional P1 cell with one intact, identically nicked molecule per chosen coset.

    The physical nick breaks the exact threefold atom inventory. Name the lift used for
    each molecule explicitly. This is not the periodic contact count of the source ASU.
    """
    if not moves["frame_witnesses"]:
        return {"status": "UNMEASURED", "reason": "No three noncollinear fixed atoms witness the original frame."}
    if moves["copy_residual_A"] > moves["tolerance_A"]:
        return {"status": "UNMEASURED", "reason": "Displacements differ between the three crystal images."}
    frame = assembly["source_frame"]
    group = gemmi.find_spacegroup_by_name(frame["space_group"])
    if group.number not in (143, 173):
        return {"status": "UNMEASURED", "reason": "The physical cell check covers P 3 and P 63 only."}
    generators = ["x,y,z"]
    if group.number == 173:
        generators.append("x-y,x,z+1/2")
    # Check the full partition, retaining the unwrapped operators for the calculation.
    coverage = {gemmi.Op(g).combine(gemmi.Op(h)).wrap().triplet()
                for g in generators for h in assembly["images"]}
    if coverage != {op.triplet() for op in group.operations()}:
        return {"status": "UNMEASURED", "reason": "The molecule copies do not cover the recorded space group."}
    cell = gemmi.UnitCell(*frame["cell"])
    to_frac, to_cart = np.array(cell.frac.mat).T, np.array(cell.orth.mat).T
    width = 2.2 * np.linalg.norm(to_frac, axis=0) * (1 + 1.e-10)
    if max(width) >= .5:
        return {"status": "UNMEASURED", "reason": "More than one lattice offset could be within 2.2 Å."}
    keys = sorted(atoms)
    xyz = np.array([atoms[k] for k in keys])
    positions = [xyz]
    for name in generators[1:]:
        image = crystallographic_image(frame["cell"], frame["space_group"], name)
        positions.append(xyz @ np.array(image.rotation).T + np.array(image.translation))
    positions = np.concatenate(positions)
    frac = positions @ to_frac
    # In each fractional component, every possible short contact is inside this
    # reciprocal-length bound. Only use the box to obtain candidates in skew cells.
    box = 1 / width
    scaled = (frac % 1.) * box
    tree = cKDTree(np.where(scaled >= box, 0., scaled), boxsize=box)
    a, b = tree.query_pairs(1., p=np.inf, output_type="ndarray").T
    shift = np.rint(frac[a] - frac[b]).astype(int)
    outside = (a // len(keys) != b // len(keys)) | shift.any(axis=1)
    a, b, shift = a[outside], b[outside], shift[outside]
    distances = np.linalg.norm(positions[a] - positions[b] - shift @ to_cart, axis=1)
    ids = [(n, *k) for n in range(len(generators)) for k in keys]
    hits = [{"atoms": [ids[a[i]], ids[b[i]]], "target_translation": shift[i].tolist(),
             "distance_A": float(distances[i])} for i in np.flatnonzero(distances < 2.2)]
    hits.sort(key=lambda h: (h["distance_A"], h["atoms"]))
    return {"status": "CONDITIONAL", "molecule_images": generators,
            "scope": "External pairs once per P1 cell, same physical opening on each listed image",
            **_summarize(hits), "contacts": hits}
