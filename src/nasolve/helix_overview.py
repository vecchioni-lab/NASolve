"""Display-only periodic map samples for the offline helix report."""
from __future__ import annotations

import base64
import math


def _pack(array):
    return base64.b64encode(array.tobytes()).decode("ascii")


def image_matrices(cell, operations):
    """Cartesian operators. Retain the screw component and defer lattice shifts."""
    import numpy as np

    orth = np.array(cell.orth.mat)
    frac = np.array(cell.frac.mat)
    result = []
    for op in operations:
        affine = np.array(op.float_seitz())
        result.append(dict(operator=op.triplet(),
                           rotation=(orth @ affine[:3, :3] @ frac).tolist(),
                           offset=(orth @ affine[:3, 3]).tolist()))
    return result


def distance_field(atoms):
    """Nearest model-atom distance in an ASU box. Saturate at 255/16 Å."""
    import numpy as np

    pitch, pad = 1.25, 16
    low = np.floor((atoms.min(0) - pad) / pitch) * pitch
    size = np.ceil((atoms.max(0) + pad - low) / pitch) + 1
    if not np.isfinite(size).all() or math.prod(size) > 3_500_000:
        return None
    size = size.astype(int)
    axes = [start + np.arange(n) * pitch for start, n in zip(low, size)]
    dist = np.full(size, pad**2, dtype=np.float32)
    for pos in atoms:
        first = np.maximum(0, np.floor((pos - pad - low) / pitch).astype(int))
        last = np.minimum(size, np.ceil((pos + pad - low) / pitch).astype(int) + 1)
        region = tuple(slice(a, b) for a, b in zip(first, last))
        dx, dy, dz = [(vals[s] - x).astype(np.float32)**2 for vals, s, x in zip(axes, region, pos)]
        squared = dx[:, None, None] + dy[None, :, None] + dz
        np.minimum(dist[region], squared, out=dist[region])
    encoded = np.rint(np.minimum(np.sqrt(dist) * 16, 255)).astype('u1')
    return dict(lo=low.tolist(), shape=size.tolist(), pitch=pitch, dist=_pack(encoded))


def overview(structure, model, grids, columns, rows):
    """Keep display allocation bounded and independent of selection or fitting."""
    import gemmi
    import numpy as np
    from .nick_catcher import _nucleic_acid

    cell = grids[0].unit_cell
    ops = list(structure.find_spacegroup().operations())
    xyz = np.array([r["xyz"] for r in rows])
    centre = xyz.mean(0)
    axes = np.array(cell.orth.mat).T
    unit = min(cell.parameters[:3])
    resolution = min(c["resolution_high_A"] for c in columns)
    # Prefer the original sampling. A coarser display must still have at
    # least four samples per resolution element of the finer map.
    lengths = np.linalg.norm(axes, axis=1)
    for pitch in (min(1.45, resolution / 2), 1.6, 1.8, 2.0):
        if pitch > 1.45 and pitch > resolution / 4:
            return None
        dims = np.maximum(4, np.ceil(lengths / pitch))
        if 0 < math.prod(dims) <= 1_000_000:
            break
    else:
        return None
    reciprocal = np.linalg.norm(np.array(cell.frac.mat), axis=1)
    # Max lattice candidates about any position, including non-orthogonal cells.
    candidates = math.prod(2 * np.ceil(2 * unit * reciprocal) + 1)
    if (candidates > 800
            or candidates * len(rows) * len(ops) > 5_000_000
            or cell.volume < unit**3 / 3):
        return None
    atoms = np.asarray([a.pos.tolist() for chain in model for r in chain
                        if _nucleic_acid(r, gemmi) for a in r
                        if a.occ > 0 and not a.element.is_hydrogen
                        and not a.altloc.strip(' \0') and np.isfinite(a.pos.tolist()).all()])
    if not 0 < len(atoms) <= 16_000:
        return None
    distances = distance_field(atoms)
    if distances is None:
        return None
    dims = dims.astype(int)
    step = axes / dims[:, None]
    origin = centre - axes.sum(0) / 2
    nodes = np.ascontiguousarray(origin + np.indices(dims).reshape(3, -1).T @ step)
    maps = [g.interpolate_position_array(nodes, order=3) for g in grids]
    if not all(np.isfinite(m).all() for m in maps):
        return None
    quantum = max(.001, max(float(np.abs(m).max()) for m in maps) / 32766)
    return dict(unit=unit, cen=centre.tolist(), dims=dims.tolist(), basis=step.tolist(),
                origin=origin.tolist(), quantum=quantum,
                maps=[_pack(np.rint(m / quantum).astype('<i2')) for m in maps],
                inverse=np.array(cell.frac.mat).tolist(), operations=image_matrices(cell, ops),
                **distances)
