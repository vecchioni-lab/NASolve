"""Recover the actual rigid placements of named Phaser search bodies in the written crystal image."""
from __future__ import annotations

import json
import math
import os
from collections import defaultdict
from contextlib import ExitStack
from hashlib import sha256
from itertools import product
from pathlib import Path
import tempfile

from .pre_mr import _reference
from .pre_mr_placements import _run_folder, _search_order_evidence, read_numbered_search
from .run_context import RUN_ANCHOR, resolve_artifact_path


def _heavy_atoms(packet, reference):
    if reference.get("anchor") != RUN_ANCHOR or not reference.get("sha256"):
        raise ValueError("A placed search body needs a packet-relative, checked PDB reference.")
    path = resolve_artifact_path(reference, packet, verify_checksum=False)
    if path is None:
        raise ValueError("The recorded coordinate file is missing.")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != reference["sha256"]:
        raise ValueError("The recorded coordinate file has changed.")
    return heavy_atoms_from_pdb(raw)


def heavy_atoms_from_pdb(raw):
    import gemmi

    structure = gemmi.read_pdb_string(raw)
    if len(structure) != 1:
        raise ValueError("A rigid placement must have exactly one coordinate model.")
    points = {}
    for chain in structure[0]:
        for residue in chain:
            for atom in residue:
                if atom.element.is_hydrogen:
                    continue
                key = (chain.name, residue.seqid.num, residue.seqid.icode.strip(),
                       residue.name, atom.name, atom.element.name)
                xyz = list(atom.pos)
                if key in points or not all(map(math.isfinite, xyz)):
                    raise ValueError("Ambiguous or nonfinite atom coordinates in a placed body.")
                points[key] = xyz
    return points


def _printed_rotation(angles):
    """Phaser's intrinsic z-y-z Euler angles, acting on Cartesian column vectors."""
    import numpy as np

    a, b, c = map(math.radians, angles)

    def rz(angle):
        co, si = math.cos(angle), math.sin(angle)
        return np.array([[co, -si, 0], [si, co, 0], [0, 0, 1]])

    cb, sb = math.cos(b), math.sin(b)
    ry = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])
    return rz(a) @ ry @ rz(c)


def fit_rigid_transform(source, placed):
    """Least-squares proper fit with individual residuals, including for non-identical shapes."""
    import numpy as np

    centre, new_centre = source.mean(axis=0), placed.mean(axis=0)
    covariance = (source - centre).T @ (placed - new_centre)
    left, singular, right_t = np.linalg.svd(covariance)
    if len(source) < 3 or singular[1] <= 1e-10 * max(1., singular[0]):
        raise ValueError("The body needs at least three non-collinear corresponding heavy atoms.")
    correction = np.eye(3)
    correction[-1, -1] = 1 if np.linalg.det(right_t.T @ left.T) > 0 else -1
    rotation = right_t.T @ correction @ left.T
    translation = new_centre - rotation @ centre
    delta = np.linalg.norm(source @ rotation.T + translation - placed, axis=1)
    return rotation, translation, delta


def checked_rigid_transform(source, placed):
    """Require the returned placement to agree at written PDB precision."""
    rotation, translation, delta = fit_rigid_transform(source, placed)
    if delta.max() > 0.002:
        raise ValueError(f"The returned body is not a rigid copy of the input (maximum difference {delta.max():.4f} Å).")

    return rotation, translation, delta


def _rigid_placement(source, placed, pose, cell):
    import numpy as np

    rotation, translation, delta = checked_rigid_transform(source, placed)
    orth = np.asarray(cell.orth.mat)
    print_t = orth @ pose["fractional_translation"]
    predicted = source @ _printed_rotation(pose["euler_deg"]).T + print_t
    residual = float(np.linalg.norm(predicted - placed, axis=1).max())
    # Phaser 2.9 PDB remarks round each Euler angle to 0.01 degree and each
    # fractional coordinate to 0.001. Bound their Cartesian effect in this
    # particular cell, about the original origin used by the native program.
    length_error = max(np.linalg.norm(orth @ corner) for corner in product((-.0005, .0005), repeat=3))
    radial_extent = np.linalg.norm(source, axis=1).max()
    rounding_bound = float(length_error + math.radians(3 * .005) * radial_extent + .002)
    if residual > rounding_bound:
        raise ValueError("The native Euler angles and fractional translation do not reproduce the written crystal image.")
    return {"rotation": rotation.tolist(), "translation_A": translation.tolist(),
            "matched_heavy_atoms": len(source), "rms_error_A": float(np.sqrt(np.mean(delta**2))),
            "max_error_A": float(delta.max()), "printed_pose": pose,
            "printed_max_error_A": residual, "printed_rounding_bound_A": rounding_bound}


def _strand_crossings(parts, library, endpoints, core_sites=None):
    """Report declared covalent partners in their written images, including unplaced ends."""
    def site(description):
        library_id, chain, number, atom = description
        search_id = library.get(library_id)
        xyz = None
        coverage = {}
        if core_sites is not None and search_id in endpoints and (chain, number) not in core_sites:
            coverage["coverage"] = "outside_scored_core"
        elif search_id in endpoints:
            xyz = endpoints[search_id].get((chain, number, atom))
            if xyz is None:
                raise ValueError("A placed body lacks the endpoint named in its original strand register.")
        return {"library_body": library_id, "body": search_id, "chain": chain, "residue": number,
                "atom": atom, "xyz_A": xyz, **coverage}

    rows = []
    for edge in parts["strand_crossings"]:
        donor, acceptor = site(edge["donor"]), site(edge["acceptor"])
        distance = None
        if donor["xyz_A"] is not None and acceptor["xyz_A"] is not None:
            distance = math.dist(donor["xyz_A"], acceptor["xyz_A"])
        rows.append({"strand": edge["strand"], "after": edge["after"], "donor": donor,
                     "acceptor": acceptor, "as_written_distance_A": distance})
    return rows


def _chain_signatures(atoms):
    chains = defaultdict(set)
    for key in atoms:
        chains[key[0]].add(key[1:])
    return {chain: frozenset(sites) for chain, sites in chains.items()}


def _written_chain_maps(sources, written):
    """Account for native whole-chain renames using complete heavy-atom inventories."""
    claimed = set().union(*sources.values())
    if claimed == written.keys() and len(claimed) == sum(map(len, sources.values())):
        return None
    if len(sources) < 2:
        raise ValueError("Heavy-atom identities are missing, relabelled or shared in this placement.")

    written_chains = _chain_signatures(written)
    by_signature = defaultdict(list)
    for chain, signature in written_chains.items():
        by_signature[signature].append(chain)
    mappings, used = {}, set()
    for name, atoms in sources.items():
        mapping = {}
        for chain, signature in _chain_signatures(atoms).items():
            candidates = by_signature.get(signature, ())
            if len(candidates) != 1 or candidates[0] in used:
                raise ValueError("A source chain has no unique, complete corresponding chain in the written rank.")
            mapping[chain] = candidates[0]
            used.add(candidates[0])
        mappings[name] = mapping
    if used != written_chains.keys():
        raise ValueError("The written rank contains a chain unaccounted for by its placed bodies.")
    return mappings


def measure_pose(packet, search, row):
    """Match heavy-atom identities and recover source-to-crystal transformations from a written rank."""
    import gemmi
    import numpy as np

    if row.get("problems") or not row.get("model") or not row.get("map_frame") or not row.get("poses"):
        raise ValueError("This rank has no verified written placement in a crystal frame.")
    written = _heavy_atoms(packet, row["model"])
    cell = gemmi.UnitCell(*row["map_frame"]["cell"])
    parts = search.get("parts_source")
    by_id = {item["id"]: item for item in search["bodies"]}
    by_search = dict(zip(by_id, parts["selected"], strict=True)) if parts else {}
    by_library = {record["id"]: search_id for search_id, record in by_search.items()}
    names = [pose["ensemble"] for pose in row["poses"]]
    if len(set(names)) != len(names) or not set(names) <= by_id.keys():
        raise ValueError("The rank must place distinct submitted search bodies.")
    sources = {name: _heavy_atoms(packet, by_id[name]["model"]) for name in names}
    if not all(sources.values()):
        raise ValueError("Each placed body needs heavy atoms.")
    mappings = _written_chain_maps(sources, written)
    endpoints, reports = {}, []
    for pose in row["poses"]:
        name = pose["ensemble"]
        body = by_id[name]
        source = sources[name]
        matched = written if mappings is None else {
            key: written[(mappings[name][key[0]], *key[1:])] for key in source}
        actual = [matched[key] for key in source]
        result = _rigid_placement(np.asarray(list(source.values())), np.asarray(actual), pose, cell)
        result.update(id=name, model=body["model"], nucleotides=body["nucleotides"])
        if mappings is not None:
            result["written_chain_ids"] = mappings[name]
        endpoints[name] = {}
        if parts:
            original = by_search[name]
            result.update(library_body=original["id"], axis=original["axis"], chain_ids=original["chain_ids"])
            if original["id"] in search.get("bent_bodies", {}):
                result["bend"] = {**search["bent_bodies"][original["id"]],
                                  "source_model_sha256": original["model_sha256"]}
            for key in source:
                chain, position, insertion, _, atom, _ = key
                if not insertion and atom in ("P", "O3'"):
                    endpoints[name][chain, position, atom] = matched[key]
        reports.append(result)
    result = {"bodies": reports, "unplaced_bodies": [name for name in by_id if name not in endpoints]}
    if parts:
        core_sites = None
        if "paired_core" in search:
            labels = parts["selected"][0]["chain_ids"]
            core_sites = {(labels[c], n) for c, n in search["paired_core"]["physical_sites"]}
        result["strand_crossings"] = _strand_crossings(parts, by_library, endpoints, core_sites)
    return result


def read_pose(packet, number, rank, *, observed_mtz=None):
    if type(rank) is not int or rank < 1:
        raise ValueError("Supply a positive native placement rank.")
    _, poses = read_written_poses(packet, number, rank=rank, observed_mtz=observed_mtz)
    return poses[0]


def read_written_poses(packet, number, *, rank=None, observed_mtz=None):
    """Verify the numbered search once before measuring its complete set or one requested rank."""
    packet = Path(packet).resolve(strict=True)
    result_path = _run_folder(packet, number) / "result.json"
    result_ref = _reference(result_path, packet)
    setup_ref = _reference(packet / "setup.json", packet)
    search, run = read_numbered_search(packet, number, observed_mtz=observed_mtz)
    if run["status"] != "PLACEMENTS_RECORDED":
        raise ValueError("The numbered native search has no verified set of placements.")
    rows = [row for row in run["placements"] if rank is None or row["rank"] == rank]
    if not rows:
        if any(item["rank"] == rank for item in run["summary_only"]):
            raise ValueError("Phaser scored this rank but did not write its coordinates or map.")
        unprinted = run.get("unprinted_ranks")
        if unprinted and unprinted["first"] <= rank <= unprinted["last"]:
            raise ValueError("Phaser counted this rank but printed no individual history, coordinates or map.")
        raise ValueError("The numbered search does not contain that rank.")
    poses = [_pose_report(packet, search, run, number, row, result_ref, setup_ref) for row in rows]
    renamed = [p for p in poses if any("written_chain_ids" in body for body in p["bodies"])]
    if renamed and "search_order" not in run:
        # Older packets used Phaser's automatic order. The retained launcher log
        # is the evidence for an attempted permutation, independent of PDB chain order.
        history = (_run_folder(packet, number) / "launcher.log").read_bytes()
        if sha256(history).hexdigest() != run["log"]["sha256"]:
            raise ValueError("The native log changed while reading the actual search order.")
        order = _search_order_evidence(history.decode("utf-8", errors="replace").splitlines(),
                                       [body["id"] for body in search["bodies"]], "auto")
        for pose in renamed:
            pose["search_order"] = order
    if result_ref != _reference(result_path, packet) or setup_ref != _reference(packet / "setup.json", packet):
        raise ValueError("The numbered search changed while measuring this pose.")
    return run, poses


def _pose_report(packet, search, run, number, row, result_ref, setup_ref):
    placement = measure_pose(packet, search, row)
    schema = search["schema"].replace("pre-mr-search/", "pre-mr-pose/")
    if "bent_bodies" not in search and any("written_chain_ids" in body for body in placement["bodies"]):
        schema = "nasolve.pre-mr-pose/4"
    return {
        "schema": schema,
        "run": number, "rank": row["rank"],
        "recorded_status": run.get("recorded_status", run["status"]),
        "recorded_schema": run.get("recorded_schema", run["schema"]),
        "result": result_ref, "setup": setup_ref, "target": search["target"],
        "sources": search.get("sources", {}),
        "strand_lengths": search["strand_lengths"], "target_copies": search["target_copies"],
        **({"asu_repeat": search["asu_repeat"]} if "asu_repeat" in search else {}),
        **({"paired_core": search["paired_core"]} if "paired_core" in search else {}),
        **({"bent_bodies": search["bent_bodies"]} if "bent_bodies" in search else {}),
        "target_nucleotides": search["target_nucleotides"], "work_mtz": search["work_mtz"],
        "observations": search["observations"], "work_selection": search.get("work_selection"),
        "phenix_version": run["phenix_version"], "phaser_version": run["phaser_version"],
        "model": row["model"], "map": row["map"], "map_frame": row["map_frame"],
        "tfz": row["tfz"], "llg": row["llg"], "score_kind": row["score_kind"],
        "coordinate_convention": "written Cartesian xyz = rotation @ input Cartesian xyz + translation_A",
        **({"search_order": run["search_order"]} if "search_order" in run else {}),
        **({"fixed_space_group": run["fixed_space_group"]} if "fixed_space_group" in run else {}),
        **placement,
    }


def write_pose(path, report, packet):
    """Publish a complete small report without replacing an existing file."""
    check_pose_destination(path, packet)
    write_new_report(path, report)


def check_pose_destination(path, packet):
    packet, destination = packet.resolve(strict=True), path.resolve()
    if any(destination.is_relative_to(packet / folder) for folder in ("inputs", "origin", "searches")):
        raise ValueError("Save placement outputs outside the frozen inputs, sources and numbered runs.")
    if path.exists() or path.is_symlink():
        raise ValueError(f"Choose a new output filename. {path} already exists.")
    if not path.parent.is_dir():
        raise ValueError(f"Choose an existing output directory for {path}.")


def show_or_save(text, out):
    """Save the exact terminal representation only when a fresh path is requested."""
    if out is None:
        print(text)
        return
    if not out.parent.is_dir():
        raise ValueError(f"Choose an existing output directory for {out}.")
    write_new_outputs([(out, (text + "\n").encode("utf-8"))])
    print(f"Saved {out}")


def write_new_report(path, report):
    """Publish a complete JSON report at a new filename, preserving earlier reports."""
    write_new_outputs([(path, report_bytes(report))])


def report_bytes(report):
    return (json.dumps(report, indent=2, allow_nan=False) + "\n").encode("utf-8")


def write_new_outputs(outputs):
    """Stage optional coordinate and report files before publishing either, preserving competing writers."""
    with ExitStack() as temporary:
        staged = []
        for path, raw in outputs:
            directory = temporary.enter_context(tempfile.TemporaryDirectory(dir=path.parent, prefix=".premr-"))
            pending = Path(directory) / "output"
            pending.write_bytes(raw)
            staged.append((pending, path))
        published = []
        try:
            for pending, path in staged:
                try:
                    os.link(pending, path)
                except FileExistsError as exc:
                    raise ValueError(f"Choose a new output filename. {path} already exists.") from exc
                published.append((pending, path))
        except BaseException:
            for pending, path in reversed(published):
                try:
                    if os.path.samestat(path.lstat(), pending.stat()):
                        path.unlink()
                except FileNotFoundError:
                    pass
            raise

