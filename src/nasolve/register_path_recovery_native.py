"""Stock Phenix geometry minimization with a frozen, target-numbered atom mask."""
from pathlib import Path
import sys

if __package__ in (None, ""):
    from importlib.util import module_from_spec, spec_from_file_location

    # Load only the sibling NASolve package. Its site-packages directory can
    # contain Gemmi, NumPy and SciPy built for a different Python. Also keep
    # nasolve/phaser.py out of the dispatcher's top-level module search.
    package_dir = Path(__file__).resolve().parent
    sys.path[:] = [entry for entry in sys.path if Path(entry).resolve() != package_dir]
    spec = spec_from_file_location("nasolve", package_dir / "__init__.py")
    package = module_from_spec(spec)
    sys.modules["nasolve"] = package
    spec.loader.exec_module(package)

import numpy as np
from scipy.spatial import cKDTree

from nasolve.model_assessment import file_sha256
from nasolve.register_path_recovery import geometry_holds
from nasolve.register_recovery import _read, _save
from nasolve.register_recovery_geometry import (
    ContactFloor, measure_bridges, molecule, packing, require, write_model,
)
from nasolve.register_recovery_graph import check_graph, covalent
from nasolve.register_recovery_native import _crystal_frame, _native_keys, _runtime
from nasolve.register_triage import _verified_file


def _params(limit):
    return f"""fix_rotamer_outliers=False
pdb_interpretation.ncs_search.enabled=False
pdb_interpretation.secondary_structure.enabled=False
pdb_interpretation.sort_atoms=False
pdb_interpretation.restraints_library.cdl=False
pdb_interpretation.restraints_library.cdl_nucleotides.enable=False
minimization.macro_cycles=1
minimization.max_iterations={limit}
minimization.riding_h=False
"""


def _open_native(path, params, job):
    import iotbx.pdb
    from mmtbx import model as mm
    structure, keys, xyz, sites = molecule(path, job["sites"])
    model = mm.manager(model_input=iotbx.pdb.input(file_name=str(path)), log=sys.stdout)
    model.process(pdb_interpretation_params=params, make_restraints=True)
    _crystal_frame(structure, model)
    atoms = model.get_hierarchy().atoms()
    native_keys = _native_keys(atoms, job["sites"])
    require(len(keys) == len(native_keys) and set(keys) == set(native_keys), "Native atom inventory changed")
    index = {k: i for i, k in enumerate(keys)}
    order = [index[k] for k in native_keys]
    cart = atoms.extract_xyz()
    require(np.max(abs(np.asarray(cart) - xyz[order])) < 1.e-7, "Native coordinates differ from written file")
    geometry = model.get_restraints_manager().geometry
    graph, bonds, pairs = check_graph(geometry, cart, native_keys, job)
    return model, structure, native_keys, xyz[order], sites, graph, bonds, pairs


def _attachments(changed):
    bonds = set()
    for a, b in changed:
        for left, right in [((*a, "C3'"), (*a, "O3'")), ((*a, "O3'"), (*b, "P")),
                            ((*b, "P"), (*b, "O5'")), ((*b, "O5'"), (*b, "C5'"))]:
            bonds.add(frozenset((left, right)))
    return bonds


def _contacts(xyz, keys, bonds, moving):
    floors = ContactFloor(bonds, keys)
    a, b = cKDTree(xyz).query_pairs(2.2, output_type="ndarray").T
    include = ~np.isin(a * len(keys) + b, floors.exclude)
    short = []
    for i, j in zip(a[include], b[include]):
        distance = float(np.linalg.norm(xyz[i] - xyz[j]))
        if distance < 2.2:
            short.append({"source": keys[i], "target": keys[j], "distance_A": distance,
                          "touches_mover": keys[i] in moving or keys[j] in moving})
    return sorted(short, key=lambda r: r["distance_A"])


def _stage(out, stage, job, digest):
    import iotbx.phil
    from cctbx.array_family import flex
    from mmtbx.command_line import geometry_minimization as engine

    directory = out / f"stage-{stage}"
    directory.mkdir()
    phil = directory / "geometry.phil"
    phil.write_text(_params(job["iteration_limits"][stage - 1]))
    params, unused = engine.master_params().fetch(
        sources=[iotbx.phil.parse(phil.read_text())], track_unused_definitions=True)
    require(not unused, "Native minimizer does not consume every declared PHIL field")
    params = params.extract()
    seed = _verified_file(out, job["seed"])
    model, structure, keys, start, sites, before_graph, _, _ = _open_native(seed, params, job)
    before = measure_bridges(sites, job)
    require(not before["phosphate_issues"] and not before["sugar_issues"], "Seed phosphate or sugar geometry changed")
    moving = set(map(tuple, job["selections"][stage - 1]))
    mask = np.array([k in moving for k in keys])
    require(mask.sum() == len(moving) and not mask.all(), "Mover selection changed or has no held atoms")
    force_ref = {"path": phil.relative_to(out).as_posix(), "sha256": file_sha256(phil)}
    admission = directory / "admission.json"
    _save(admission, {"request_sha256": digest, "seed": job["seed"], "geometry_phil": force_ref,
                      "seed_graph": before_graph, "movers": sorted(moving), "held_atoms": int((~mask).sum())})
    hierarchy = model.get_hierarchy()
    engine.run_minimization(selection=flex.bool(mask.tolist()), restraints_manager=model.get_restraints_manager(),
                            riding_h_manager=None, pdb_hierarchy=hierarchy, params=params.minimization,
                            cdl=False, rdl=False, correct_hydrogens=False, states_collector=None,
                            fix_rotamer_outliers=False, allow_allowed_rotamers=True, log=sys.stdout,
                            ncs_restraints_group_list=[], mon_lib_srv=model.get_mon_lib_srv())
    returned = np.asarray(hierarchy.atoms().extract_xyz())
    require(np.isfinite(returned).all() and np.max(abs(returned[~mask] - start[~mask])) < 1.e-7,
            "Minimization changed a held atom or produced nonfinite coordinates")
    # Carry the exact serialized coordinates through for all held atoms.
    written = start.copy()
    written[mask] = returned[mask]
    dest = directory / "returned.cif"
    write_model(dest, structure, job["sites"], keys, written)
    fresh, frame, labels, xyz, sites, graph, bonds, pairs = _open_native(dest, params, job)
    _crystal_frame(frame, model)
    require(labels == keys and np.array_equal(start[~mask], xyz[~mask]), "Written atom order or held positions changed")
    measured = measure_bridges(sites, job)
    stats = covalent(fresh.get_restraints_manager().geometry, pairs, xyz, keys, report_outliers=True)
    attachment = _attachments(job["changed"])
    simple = {frozenset(keys[i] for i in q.i_seqs) for q in pairs.bond_proxies.simple if q.origin_id == 0}
    require(attachment <= simple, "Native geometry lacks a named sugar-to-phosphate attachment")
    unresolved = [r for r in stats["bond"]["outliers"] if frozenset(r["atoms"]) in attachment]
    close = _contacts(xyz, keys, bonds, moving)
    periodic = packing(frame, keys, xyz)
    for r in periodic:
        r["touches_mover"] = r["source"] in moving or r["target"] in moving
    for summary in stats.values():
        for r in summary["outliers"]:
            r["touches_mover"] = bool(moving.intersection(r["atoms"]))
    motion = np.linalg.norm(xyz - start, axis=1)
    record = {"stage": stage, "request_sha256": digest, "seed": job["seed"],
            "written_model": {"path": dest.relative_to(out).as_posix(), "sha256": file_sha256(dest)},
            "geometry_phil": force_ref,
            "admission": {"path": admission.relative_to(out).as_posix(), "sha256": file_sha256(admission)},
            "seed_graph": before_graph, "written_graph": graph, "fresh_graph_verified": True,
            "movers": sorted(moving), "held_atoms": int((~mask).sum()), "held_max_A": float(motion[~mask].max()),
            "max_motion_A": float(motion.max()), "mobile_C1_motion_A": [
                {"atom": k, "distance": float(d)} for k, d in zip(keys, motion) if k[2] == "C1'" and k in moving],
            "covalent": stats, "attachment_outliers": unresolved, "physical_geometry": measured,
            "internal_nonbonded_below_2_2_A": close, "directed_image_contacts_below_2_2_A": periodic,
            "pair_conflicts": job["pair_conflicts"]}
    record["holds"] = geometry_holds(record)
    return record


def execute(out, digest):
    require(file_sha256(out / "request.json") == digest, "Native request changed")
    job = _read(out / "request.json")
    require(file_sha256(Path(__file__)) == job["worker_sha256"], "Worker differs from declared source")
    refs = []
    for stage in (1, 2):
        result = _stage(out, stage, job, digest)
        path = out / f"stage-{stage}" / "readback.json"
        _save(path, result)
        refs.append({"path": path.relative_to(out).as_posix(), "sha256": file_sha256(path)})
        if not result["attachment_outliers"] or not job["conditional_sugar_release"]:
            break
    _save(out / "native-return.json", {"request_sha256": digest, "stages": refs, "runtime": _runtime()})


if __name__ == "__main__":
    execute(Path(sys.argv[1]).resolve(), sys.argv[2])
