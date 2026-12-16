"""Physical measurements and local geometric objective for an ordered, canonical DNA seed."""
import itertools
import math

import gemmi
import numpy as np

from .fixed_track_seed import _bridge_geometry, _write_model
from .junction_population_reference import _standard_sugar
from .nick_catcher import _alt, _name, _read_model
from .pre_mr_parts import _required_atoms


class GeometryHold(Exception):
    """A measured native graph or molecular geometry failed an admission check."""


def require(measured, explanation):
    if not measured:
        raise GeometryHold(explanation)


def molecule(path, sequences):
    structure, model = _read_model(path, None, gemmi)
    if not structure.cell.is_crystal() or not structure.find_spacegroup():
        raise ValueError("A real fitted crystal cell and space group are required for packing")
    if len(model) != len(sequences) or {c.name for c in model} != sequences.keys():
        raise ValueError("Target chain inventory changed")
    keys, coordinates, sites = [], [], {}
    for chain in model:
        seq = sequences[chain.name]
        if [r.seqid.num for r in chain] != list(range(1, len(seq) + 1)):
            raise ValueError(f"Expected consecutive ordered residues in {chain.name}")
        for res in chain:
            c, i = chain.name, res.seqid.num
            base = seq[i - 1]
            if res.name != "D" + base or res.seqid.icode.strip():
                raise ValueError(f"Residue label differs at {c}:{i}")
            points = {}
            for atom in res:
                name = _name(atom)
                if (_alt(atom) or name in points or atom.element.name != name[0] or atom.aniso.nonzero()
                        or atom.b_iso != 40.0 or atom.occ != 1.0):
                    raise ValueError(f"Unexpected atom, occupancy or displacement factor at {c}:{i} {name}")
                keys.append((c, i, name))
                points[name] = atom.pos.tolist()
                coordinates.append(points[name])
            if set(points) != _required_atoms(base, i):
                raise ValueError(f"Unexpected canonical atom inventory at {c}:{i}")
            sites[c, i] = points
    xyz = np.array(coordinates, dtype=float)
    if not np.isfinite(xyz).all():
        raise ValueError("Non-finite coordinate")
    return structure, keys, xyz, sites


def measure_bridges(sites, job):
    """Measure every actual oxygen tetrahedron and all three stereocentres per sugar."""
    named, joins, sugars = [], [], []
    for edge in job["named_order"]:
        a, b = map(tuple, edge["edge"])
        try:
            values = _bridge_geometry(sites[a], sites[b])
        except ValueError as exc:
            named.append({"edge": [a, b], "issue": str(exc)})
            continue
        if values["named_order"] != edge["sign"]:
            named.append({"edge": [a, b], "issue": "Phosphate oxygen order changed"})
        joins.append({"edge": [a, b], **values})
    for (c, i), points in sites.items():
        base = job["sites"][c][i - 1]
        _, issue = _standard_sugar("D" + base, {k: (v, k[0]) for k, v in points.items()}, acceptor=i > 1)
        if issue:
            sugars.append({"site": [c, i], "issue": issue})
    return {"joins": joins, "phosphate_issues": named, "sugar_issues": sugars}


def geometry_groups(job, keys):
    ix = {key: i for i, key in enumerate(keys)}
    cages, sugars = [], []
    for c, seq in job["sites"].items():
        for i, base in enumerate(seq, 1):
            gly = "N9" if base in "AG" else "N1"
            for group in [(gly, "O4'", "C2'", "C1'"), ("C2'", "C4'", "O3'", "C3'"),
                          ("C5'", "C3'", "O4'", "C4'")]:
                sugars.append([ix[c, i, k] for k in group])
            if i > 1:
                oxy = [ix[c, i - 1, "O3'"], ix[c, i, "O5'"], ix[c, i, "OP1"], ix[c, i, "OP2"]]
                cages.append(oxy)
                for j in range(4):
                    sub = oxy.copy()
                    sub[j] = ix[c, i, "P"]
                    cages.append(sub)
    zone = {(c, j) for c, n in job["new_edge"] for j in (n - 1, n, n + 1) if 1 <= j <= len(job["sites"][c])}
    movers = [i for i, (c, n, atom) in enumerate(keys) if (c, n) in zone and atom != "C1'"
              and ("'" in atom or atom in ("P", "OP1", "OP2"))]
    return np.array(cages), np.array(sugars), np.array(movers)


def volumes(xyz, ids):
    a, b, c, d = xyz[ids].transpose((1, 0, 2))
    return np.einsum("ij,ij->i", a - d, np.cross(b - d, c - d))


def volume_penalty(xyz, ids, reference, weight):
    sign = np.sign(reference)
    deficit = np.minimum(volumes(xyz, ids) * sign - .22 * np.abs(reference), 0.)
    gradient = np.zeros_like(xyz)
    active = deficit < 0
    if np.any(active):
        indices = ids[active]
        a, b, c, d = xyz[indices].transpose((1, 0, 2))
        scale = (2 * weight * sign[active] * deficit[active])[:, None]
        ga = scale * np.cross(b - d, c - d)
        gb = scale * np.cross(c - d, a - d)
        gc = scale * np.cross(a - d, b - d)
        for j, term in enumerate((ga, gb, gc, -ga - gb - gc)):
            np.add.at(gradient, indices[:, j], term)
    return float(weight * (deficit @ deficit)), gradient


class ContactFloor:
    """Interresidue heavy-atom floor excluding native covalent 1–2 and 1–3 neighbours."""

    def __init__(self, bonds, keys):
        adjacent = [set() for _ in keys]
        for a, b in bonds:
            adjacent[a].add(b)
            adjacent[b].add(a)
        self.count = len(keys)
        self.exclude = set()
        for i, neighbors in enumerate(adjacent):
            blocked = set(neighbors)
            for j in neighbors:
                blocked.update(adjacent[j])
            self.exclude.update(i * self.count + j for j in blocked if i < j)
        self.exclude = np.array(sorted(self.exclude), dtype=int)
        site_ids = {s: i for i, s in enumerate(sorted({key[:2] for key in keys}))}
        self.sites = np.array([site_ids[key[:2]] for key in keys])

    def evaluate(self, xyz):
        from scipy.spatial import cKDTree
        a, b = cKDTree(xyz).query_pairs(2.45, output_type="ndarray").T
        keep = ((self.sites[a] != self.sites[b])
                & ~np.isin(a * self.count + b, self.exclude, assume_unique=True))
        a, b = a[keep], b[keep]
        delta = xyz[a] - xyz[b]
        distances = np.linalg.norm(delta, axis=1)
        error = distances - 2.45
        gradient = np.zeros_like(xyz)
        force = 1200. * delta * (error / np.maximum(distances, 1e-8))[:, None]
        np.add.at(gradient, a, force)
        np.add.at(gradient, b, -force)
        note = {"below_2_45": len(distances), "below_2_2": int((distances < 2.2).sum()),
                "minimum_A": float(distances.min()) if len(distances) else None}
        return 600. * float(error @ error), gradient, note


def packing(structure, keys, xyz):
    """Search every actual lattice image whose bounding box can enter the 2.2 Å sphere."""
    from scipy.spatial import cKDTree
    cell = structure.cell
    frac = np.array([cell.fractionalize(gemmi.Position(*v)).tolist() for v in xyz])
    pad = 2.2 * np.linalg.norm(np.array(cell.frac.mat), axis=1)
    tree = cKDTree(xyz)
    pairs = []
    for op in structure.find_spacegroup().operations():
        transformed = np.array([op.apply_to_xyz(p) for p in frac.tolist()])
        low = np.ceil(frac.min(0) - transformed.max(0) - pad).astype(int)
        high = np.floor(frac.max(0) - transformed.min(0) + pad).astype(int)
        for shift in itertools.product(*(range(a, b + 1) for a, b in zip(low, high))):
            image = op.translated([v * op.DEN for v in shift]).triplet()
            if image == "x,y,z":
                continue
            positions = (transformed + shift) @ np.array(cell.orth.mat).T + np.array(cell.orth.vec.tolist())
            for j, neighbors in enumerate(tree.query_ball_point(positions, 2.2)):
                for i in neighbors:
                    distance = math.dist(xyz[i], positions[j])
                    if distance < 2.2:
                        pairs.append({"source": keys[i], "target": keys[j], "image": image, "distance_A": distance})
    return sorted(pairs, key=lambda row: row["distance_A"])


def write_model(path, structure, sequences, keys, xyz):
    sites = {}
    for (c, i, atom), position in zip(keys, xyz):
        sites.setdefault((c, i), {})[atom] = position
    _write_model(path, structure, sequences, sites, gemmi)
