"""Local ASU atoms and sampled wire contours in one fixed phosphorus frame."""
from __future__ import annotations

import base64
from collections import defaultdict
from pathlib import Path

from . import nick_catcher
from .component_normalization import BACKBONE_BONDS
from .fixed_track_register import _model_residues
from .model_assessment import file_sha256
from .phosphate import _MIN_PO, _MAX_PO


_RADIUS = 7.35
_HALF_GRID = 16
_RING = ("N1", "C2", "N3", "C4", "C5", "C6", "N1")
_PURINE = (("C1'", "N9"), ("C4", "N9"), ("N9", "C8"), ("C8", "N7"), ("N7", "C5"))
_PYRIMIDINE = (("C1'", "N1"), ("C2", "O2"))
_COMMON = BACKBONE_BONDS + tuple(zip(_RING, _RING[1:]))
_BONDS = {
    "DA": _COMMON + _PURINE + (("C6", "N6"),),
    "DG": _COMMON + _PURINE + (("C6", "O6"), ("C2", "N2")),
    "DC": _COMMON + _PYRIMIDINE + (("C4", "N4"),),
    "DT": _COMMON + _PYRIMIDINE + (("C4", "O4"), ("C5", "C7")),
}


def _check_source(path, scan, role):
    if file_sha256(path) != scan["sources"][role]["sha256"]:
        raise ValueError(f"Scene {role} differs from the phosphate scan")


def _coordinates(path, scan, model_number, gemmi, np):
    """Keep unique occupied DNA atoms and only explicit segment neighbours."""
    _check_source(path, scan, "model")
    selected = scan["model_number"] if model_number is None else model_number
    structure, model = nick_catcher._read_model(path, selected, gemmi)
    if model.num != scan["model_number"]:
        raise ValueError("The selected coordinate model differs from the phosphate scan")
    sites, previous, xyz, ordinals = {}, {}, {}, {}
    for address, (residue, ordinal) in _model_residues(model, gemmi).items():
        if residue.name not in _BONDS:
            continue
        segment = ordinal[:2]  # chain part and label subchain, independent of author numbering
        prior = ordinals.get((*segment, ordinal[2] - 1))
        if prior is not None:
            previous[address] = prior
        ordinals[ordinal] = address
        sites[address] = residue.name, segment
        names = {name for bond in _BONDS[residue.name] for name in bond}
        atoms = nick_catcher._atoms_by_name(residue, names)
        occupied = defaultdict(list)
        alternates = set()
        for (name, alt), atom in atoms.items():
            if atom.occ > 0:
                occupied[name].append(atom)
                if alt:
                    alternates.add(alt)
        for name, group in occupied.items():
            # With no conformer selector, show only shared atoms at a split site.
            if len(group) == 1 and (len(alternates) <= 1 or not nick_catcher._alt(group[0])):
                xyz[address, name] = np.asarray(group[0].pos.tolist())
    _check_source(path, scan, "model")
    return structure, sites, previous, xyz


def _from_oxygen(site, previous, xyz, np):
    """The preceding O3′ is a viewing landmark. A tip may have a nearby free O3′."""
    if site in previous:
        return previous[site], "O3'"
    p = xyz[site, "P"]
    tips = {addr for addr, name in xyz if addr[0] == site[0] and addr != site and name == "O3'"}
    tips.difference_update(previous.values())
    if tips:
        distance, addr = min((np.linalg.norm(xyz[a, "O3'"] - p), a) for a in tips)
        if distance <= _RADIUS:
            return addr, "O3'"
    return None


def _basis(site, previous, xyz, np):
    p = xyz[site, "P"]
    o3 = xyz.get(_from_oxygen(site, previous, xyz, np))
    o5 = xyz.get((site, "O5'"))
    # Prefer an O3′–O5′ horizontal chord. Missing or collinear anchors can
    # still show a measured P in a reproducible local or Cartesian frame.
    pairs = [(o3, o5), (xyz.get((site, "OP1")), o5), (xyz.get((site, "OP2")), o5)]
    for a, b in pairs:
        if a is None or b is None:
            continue
        x = b - a
        z = np.cross(x, p - a)
        if min(np.linalg.norm(x), np.linalg.norm(z)) > 1.e-8:
            x, z = x / np.linalg.norm(x), z / np.linalg.norm(z)
            return np.array([x, np.cross(z, x), z])
    return np.eye(3)


def source_landmarks(model_path, scan, addresses, *, model_number=None):
    """Freeze the deposited origins and axes before assigning sibling addresses."""
    import gemmi
    import numpy as np

    _, _, previous, xyz = _coordinates(Path(model_path), scan, model_number, gemmi, np)
    marks = {}
    for key, address in addresses.items():
        site = tuple(address)
        mark = marks[key] = {"address": list(site)}
        if (site, "P") not in xyz:
            mark["unavailable"] = "No unique occupied source DNA phosphorus at this address"
        else:
            mark.update(origin=xyz[site, "P"].tolist(), basis=_basis(site, previous, xyz, np).tolist())
    return marks


def _nearby(site, sites, previous, xyz, origin, basis, np):
    atoms, bonds, indices = [], [], {}
    o3 = _from_oxygen(site, previous, xyz, np)
    highlights = {(site, "P"): "P", (site, "O5'"): "O5′", o3: "O3′"}
    for key in sorted(xyz):
        offset = xyz[key] - origin
        if np.linalg.norm(offset) > _RADIUS:
            continue
        addr, name = key
        chain, num, ins = addr
        code, segment = sites[addr]
        tooltip = f"{chain}{num}{ins} {code[-1]} {name}"
        indices[key] = len(atoms)
        atoms.append([*np.round(basis @ offset, 4).tolist(), name[0],
                      highlights.get(key, ""), tooltip, segment == sites[site][1]])
    for addr in sorted({addr for addr, _ in indices}):
        for left, right in _BONDS[sites[addr][0]]:
            a, b = (addr, left), (addr, right)
            if a in indices and b in indices and .98 < np.linalg.norm(xyz[a] - xyz[b]) < 1.91:
                bonds.append([indices[a], indices[b]])
        # Proximity across a chain boundary, TER or subchain can never add a link.
        a, b = (previous.get(addr), "O3'"), (addr, "P")
        if (a in indices and b in indices and (addr, "OP3") not in xyz
                and _MIN_PO <= np.linalg.norm(xyz[a] - xyz[b]) <= _MAX_PO):
            bonds.append([indices[a], indices[b]])
    return {"atoms": atoms, "bonds": bonds}


def _mesh(values, level, np):
    """March squares on all three families of planes. Encode segment endpoints in mÅ."""
    corners = np.array([[0, 0, 0], [0, 1, 0], [0, 1, 1], [0, 0, 1]])
    packets = []
    for axis in range(3):
        v = values.transpose(axis, (axis + 1) % 3, (axis + 2) % 3)
        cells = np.stack([v[:, :-1, :-1], v[:, 1:, :-1], v[:, 1:, 1:], v[:, :-1, 1:]], axis=-1)
        indices = np.nonzero((cells.min(axis=-1) < level) & (cells.max(axis=-1) >= level))
        if not len(indices[0]):
            continue
        samples = cells[indices]
        below = samples < level
        crossing = below != np.roll(below, -1, axis=1)
        row, start = np.nonzero(crossing)
        # At a saddle the centre decides which pair of opposite corners
        # remains inside the contour. Keep the resulting segments separate.
        rotate = crossing.all(axis=1) & (below[:, 0] != (samples.mean(axis=1) < level))
        start = (start + rotate[row]) % 4
        stop = (start + 1) % 4
        a, b = samples[row, start], samples[row, stop]
        f = ((level - a) / (b - a))[:, None]
        points = np.column_stack(indices)[row] + corners[start] + (corners[stop] - corners[start]) * f
        lines = (np.roll(points, axis, axis=1) - _HALF_GRID).reshape(-1, 2, 3) * (_RADIUS / _HALF_GRID)
        keep = lines[(np.linalg.norm(lines, axis=2) <= _RADIUS).all(axis=1)]
        packets.append(np.rint(keep * 1000).astype("<i2").tobytes())
    return base64.b64encode(b"".join(packets)).decode("ascii")


def density_scenes(model_path, mtz_path, scan, landmarks, *, main=None, model_number=None):
    """Render each author address at its source frame using the sibling's own MTZ.

    Supply optional main coefficients as (amplitude, phase[, dataset_id]).
    Contours are trilinear even when the scan reports direct Fourier P values.
    """
    import gemmi
    import numpy as np

    structure, sites, previous, xyz = _coordinates(Path(model_path), scan, model_number, gemmi, np)
    _check_source(Path(mtz_path), scan, "coefficients")
    mtz = gemmi.read_mtz_file(str(mtz_path))
    ob = scan["map"]
    threshold = scan["threshold_sigma"]
    maps = [(ob["amplitude"], ob["phase"], ob["dataset_id"], [("red", -threshold), ("green", threshold)])]
    if main is not None:
        if not isinstance(main, (tuple, list)) or len(main) not in (2, 3):
            raise ValueError("Supply main map amplitude and phase, optionally with a dataset ID")
        amp, phi, *dataset = main
        maps.append((amp, phi, dataset[0] if dataset else None, [("blue", 1.)]))
    scenes, frames = {}, {}
    for key, mark in landmarks.items():
        if "unavailable" in mark:
            scenes[key] = {"unavailable": mark["unavailable"]}
            continue
        site = tuple(mark["address"])
        if (site, "P") not in xyz:
            scenes[key] = {"unavailable": "No unique occupied DNA phosphorus at this address"}
            continue
        origin, basis = np.asarray(mark["origin"]), np.asarray(mark["basis"])
        if (origin.shape != (3,) or not np.isfinite(origin).all() or basis.shape != (3, 3)
                or not np.allclose(basis @ basis.T, np.eye(3), atol=1.e-7, rtol=0)
                or np.linalg.det(basis) < 0):
            raise ValueError("Expected a finite source origin and right-handed orthonormal basis")
        if np.linalg.norm(xyz[site, "P"] - origin) > _RADIUS:
            scenes[key] = {"unavailable": f"Phosphorus outside the {_RADIUS:g} Å source view"}
            continue
        frames[key] = (origin, basis)
        scenes[key] = dict(_nearby(site, sites, previous, xyz, origin, basis, np), blue="")

    axis = np.arange(-_HALF_GRID, _HALF_GRID + 1) * (_RADIUS / _HALF_GRID)
    cube = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), axis=-1).reshape(-1, 3)
    for index, (amplitude, phase, dataset_id, levels) in enumerate(maps):
        grid, meta = nick_catcher._difference_grid(
            structure, mtz, amplitude, phase, dataset_id, gemmi, np)
        if index == 0 and meta != {k: ob.get(k) for k in meta}:
            raise ValueError("Map grid, coefficients or normalization differ from the phosphate scan")
        cell = structure.cell if structure.cell.explicit_matrices else grid.unit_cell
        for key, (origin, basis) in frames.items():
            points = np.ascontiguousarray(origin + cube @ basis)
            rho = grid.interpolate_position_array(points, to_frac=cell.frac, order=1)
            normalized = ((rho - meta["mean"]) / meta["sigma"]).reshape((len(axis),) * 3)
            for color, level in levels:
                scenes[key][color] = _mesh(normalized, level, np)
    _check_source(Path(mtz_path), scan, "coefficients")
    return scenes
