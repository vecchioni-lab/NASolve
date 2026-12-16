"""Match the actual Phenix covalent graph and edited force proxies to the recut."""
from collections import Counter
import math

import numpy as np

from .cif_na_policy import _signature
from .cif_parallelity_kernel import parallelity_parameters
from .cif_phosphate_restraints import _DONOR, _PATHS, _undirected
from .register_recovery_geometry import require


def _interresidue(keys):
    return len({k[:2] for k in keys}) > 1


def check_graph(geometry, cartesian, keys, job):
    from cctbx.geometry_restraints.linking_class import linking_class
    edit = linking_class().get_origin_id("edits")
    pairs = geometry.pair_proxies(sites_cart=cartesian)
    actual = {kind: Counter() for kind in _PATHS}
    edits, bonds = {}, []

    def inspect(kind, proxy, indices, field, image="x,y,z"):
        atoms = tuple(keys[i] for i in indices)
        if proxy.origin_id == 0:
            if kind == "bond_simple":
                require(image == "x,y,z", f"Unmodelled covalent image link {atoms}, {image}")
                bonds.append(tuple(indices))
            if _interresidue(atoms):
                require(proxy.weight > 0, f"Inactive native backbone force {atoms}")
                actual[kind][_undirected(atoms)] += 1
        elif proxy.origin_id == edit:
            name = "bond" if kind == "bond_simple" else kind
            require(image == "x,y,z" and name in {"bond", "angle"}, f"Unexpected edited {name} or crystal image")
            rec = {"atoms": atoms, field: getattr(proxy, field), "weight": proxy.weight}
            if name == "bond":
                require(proxy.slack == 0 and not proxy.top_out, f"Non-harmonic explicit bond {atoms}")
            key = _signature(name, rec, values=False)
            if key in edits:
                raise ValueError(f"Duplicate native edited {name} {atoms}")
            edits[key] = rec

    for p in pairs.bond_proxies.simple:
        image = getattr(p, "rt_mx_ji", None)
        inspect("bond_simple", p, p.i_seqs, "distance_ideal", str(image) if image else "x,y,z")
    for p in pairs.bond_proxies.asu:
        image = pairs.bond_proxies.asu_mappings().get_rt_mx_ji(pair=p)
        inspect("bond_simple", p, (p.i_seq, p.j_seq), "distance_ideal", str(image))
    for kind, proxies in [("angle", geometry.angle_proxies), ("dihedral", geometry.dihedral_proxies)]:
        for p in proxies:
            inspect(kind, p, p.i_seqs, "angle_ideal")
    for p in parallelity_parameters(geometry.parallelity_proxies, site_count=len(keys)):
        if p["origin_id"] == edit:
            require(not p["top_out"] and p["slack"] == 0, "Non-harmonic edited plane")
            row = {k: p[k] for k in ("weight", "target_angle_deg")}
            row["atoms"] = [keys[i] for i in p["i_seqs"]]
            row["j_atoms"] = [keys[i] for i in p["j_seqs"]]
            key = _signature("parallelity", row, values=False)
            if key in edits:
                raise ValueError("Repeated native edited plane")
            edits[key] = row
    for proxies in (geometry.planarity_proxies, geometry.chirality_proxies):
        require(not any(p.origin_id == edit for p in proxies), "Unexpected extra edited plane or stereocentre")
    expected = {kind: Counter() for kind in _PATHS}
    for a, b in job["joins"]:
        for kind, paths in _PATHS.items():
            for path in paths:
                ids = tuple((*a, n) if n in _DONOR else (*b, n) for n in path.split())
                expected[kind][_undirected(ids)] += 1
    for kind in expected:
        lost = list((expected[kind] - actual[kind]).items())
        extra = list((actual[kind] - expected[kind]).items())
        require(not lost and not extra, f"Native {kind} backbone differs: missing {lost[:3]}, extra {extra[:3]}")
    declared = {}
    for row in job["forces"]:
        row = {**row, "atoms": list(map(tuple, row["atoms"]))}
        if "j_atoms" in row:
            row["j_atoms"] = list(map(tuple, row["j_atoms"]))
        declared[_signature(row["kind"], row, values=False)] = row
    if declared.keys() != edits.keys():
        raise ValueError(f"Explicit native force membership differs: {len(declared.keys()-edits.keys())} missing, "
                         f"{len(edits.keys()-declared.keys())} extra")
    for key, row in declared.items():
        target = {"bond": "distance_ideal", "angle": "angle_ideal", "parallelity": "target_angle_deg"}[row["kind"]]
        if not all(math.isclose(row[field], edits[key][field], rel_tol=1e-9, abs_tol=1e-9)
                   for field in ("weight", target)):
            raise ValueError(f"Native target or weight differs for {key}")
    record = {"links": sum(actual["bond_simple"].values()), "link_angles": sum(actual["angle"].values()),
              "link_torsions": sum(actual["dihedral"].values()), "crossovers": job["crossovers"],
              "matched_edits": dict(Counter(k[0] for k in edits)), "native_covalent_bonds": len(bonds),
              "image_nonbonded_proxies": len(pairs.nonbonded_proxies.asu)}
    return record, bonds, pairs


def covalent(geometry, pairs, cartesian, keys, *, report_outliers=False):
    result = {}
    for name, proxies, field in [("bond", pairs.bond_proxies.simple, "distance_ideal"),
                                  ("angle", geometry.angle_proxies, "angle_ideal")]:
        rows = [p for p in proxies if p.origin_id == 0]
        ids = np.array([p.i_seqs for p in rows])
        xyz = cartesian[ids]
        targets = np.array([getattr(p, field) for p in rows])
        sigmas = 1 / np.sqrt([p.weight for p in rows])
        if name == "bond":
            values = np.linalg.norm(xyz[:, 0] - xyz[:, 1], axis=1)
        else:
            u, v = xyz[:, 0] - xyz[:, 1], xyz[:, 2] - xyz[:, 1]
            cosines = np.sum(u * v, axis=1) / (np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1))
            values = np.degrees(np.arccos(np.clip(cosines, -1, 1)))
        z = (values - targets) / sigmas
        require(np.isfinite(z).all(), f"Non-finite native covalent {name} residuals")
        worst = int(np.argmax(abs(z)))
        result[name] = {"rows": len(rows), "abs_z_gt4": int((abs(z) > 4.).sum()),
                        "abs_z_gt5": int((abs(z) > 5.).sum()), "worst": {
                            "atoms": [keys[i] for i in ids[worst]], "z": float(z[worst]),
                            "value": float(values[worst]), "target": float(targets[worst]), "sigma": float(sigmas[worst])}}
        if report_outliers:
            result[name]["outliers"] = [{"atoms": [keys[i] for i in ids[j]], "z": float(z[j]),
                                         "value": float(values[j]), "target": float(targets[j]),
                                         "sigma": float(sigmas[j])} for j in np.flatnonzero(abs(z) > 4.)]
    return result
