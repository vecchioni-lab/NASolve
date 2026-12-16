"""Phenix-Python process for the bounded fixed-track centre repair; no experimental data."""
from pathlib import Path
import sys
import traceback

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

import gemmi
import numpy as np
from scipy.optimize import minimize

from nasolve.cif_parallelity_kernel import ParallelityKernel
from nasolve.model_assessment import file_sha256
from nasolve.register_recovery import PASS, HOLD, UNTESTED, _read, _save, _check_phil
from nasolve.register_recovery_geometry import (
    ContactFloor, GeometryHold, geometry_groups, measure_bridges, molecule, packing, require,
    volume_penalty, volumes, write_model,
)
from nasolve.register_recovery_graph import check_graph, covalent


def _native_keys(atoms, sequences):
    keys = []
    for atom in atoms:
        label = atom.fetch_labels()
        chain, pos = label.chain_id, int(label.resseq)
        require(not label.altloc.strip() and not label.icode.strip()
                and label.resname.strip() == "D" + sequences[chain][pos - 1],
                f"Native model interpreted a different identity at {chain}:{pos}")
        keys.append((chain, pos, atom.name.strip()))
    return keys


def _crystal_frame(structure, model):
    symmetry = model.crystal_symmetry()
    require(symmetry is not None and symmetry.unit_cell() is not None and symmetry.space_group() is not None,
            "Native model interpretation has no crystal frame")
    require(np.allclose(structure.cell.parameters, symmetry.unit_cell().parameters(), atol=1e-5, rtol=1e-8),
            "Native cell differs from the serialized seed")
    expected = set(op.triplet() for op in structure.find_spacegroup().operations())
    observed = set(gemmi.Op(op.as_xyz()).triplet() for op in symmetry.space_group().all_ops())
    require(observed == expected, "Native space-group operators differ from the serialized seed")


def _derivatives(function, vector, gradient):
    checks = []
    rng = np.random.default_rng(191215)
    step = .0002
    for _ in range(3):
        direction = rng.normal(size=len(vector))
        direction /= np.linalg.norm(direction)
        numeric = (function(vector + step * direction)[0] - function(vector - step * direction)[0]) / (2 * step)
        analytic = float(gradient @ direction)
        if abs(numeric - analytic) >= max(.009, .003 * abs(analytic)):
            raise ValueError(f"Native objective and exposed gradient disagree: {numeric}, {analytic}")
        checks.append({"numeric": float(numeric), "analytic": analytic})
    return checks


def minimize_bridge(out, seed, job, native_model, flex):
    structure, keys, x0, original_sites = molecule(seed, job["sites"])
    _crystal_frame(structure, native_model)
    geometry = native_model.get_restraints_manager().geometry
    atoms = native_model.get_hierarchy().atoms()
    native_keys = _native_keys(atoms, job["sites"])
    require(len(keys) == len(native_keys) and set(native_keys) == set(keys), "Native atom inventory differs from seed")
    index = {key: i for i, key in enumerate(keys)}
    order = np.array([index[k] for k in native_keys])
    reverse = np.argsort(order)
    require(np.max(abs(np.array(atoms.extract_xyz()) - x0[order])) < 1e-8, "Native atoms differ from exact seed")
    cages, sugars, move = geometry_groups(job, keys)
    held = np.ones(len(keys), dtype=bool)
    held[move] = False
    c1 = [i for i, k in enumerate(keys) if k[2] == "C1'"]
    cart = lambda x: flex.vec3_double(x[order].tolist())
    graph, bonds, _ = check_graph(geometry, cart(x0), native_keys, job)
    floor = ContactFloor(order[np.array(bonds)], keys)
    cv, sv = volumes(x0, cages), volumes(x0, sugars)
    initial_geometry = measure_bridges(original_sites, job)
    require(not initial_geometry["sugar_issues"] and not initial_geometry["phosphate_issues"],
            "Seed sugar or enclosed/named phosphate differs from constructor readback")
    start = x0[move].copy()
    for stage, (spring, limit) in enumerate([(2., 400), (.4, 650)], 1):
        def evaluate(flat):
            xyz = x0.copy()
            xyz[move] = flat.reshape(-1, 3)
            native = geometry.energies_sites(sites_cart=cart(xyz), compute_gradients=True, normalization=False)
            floor_e, floor_g, contacts = floor.evaluate(xyz)
            cage_e, cage_g = volume_penalty(xyz, cages, cv, 15.)
            sugar_e, sugar_g = volume_penalty(xyz, sugars, sv, 8.)
            delta = xyz - x0
            anchors = float(np.sum(spring * delta ** 2))
            total = float(native.target) + floor_e + cage_e + sugar_e + anchors
            grad = np.array(native.gradients)[reverse] + floor_g + cage_g + sugar_g + 2. * delta * spring
            if not np.isfinite(total) or not np.isfinite(grad).all():
                raise ValueError("Non-finite energy or gradient")
            return total, grad[move].ravel(), contacts

        def function(flat):
            return evaluate(flat)[:2]

        z0 = start.ravel()
        e0, g0, contacts = evaluate(z0)
        if stage == 1:
            _save(out / "admission.json", {"source_model_sha256": job["source_model_sha256"],
                  "seed_model_sha256": file_sha256(seed), "graph": graph, "new_edge": job["new_edge"],
                  "omitted_pair_declarations": job["omitted_pairs"], "movers": [keys[i] for i in move],
                  "fixed_atom_count": int(held.sum()), "fixed_C1_count": len(c1), "contacts": contacts,
                  "gradient_checks": _derivatives(function, z0, g0)})
        fit = minimize(function, z0, jac=True, method="L-BFGS-B",
                       options={"maxiter": limit, "maxfun": 2 * limit + 60, "maxls": 26,
                                "maxcor": 15, "ftol": 1e-12, "gtol": 3e-4})
        # An iteration-limited step can pass all physical checks. A numerical
        # line-search failure leaves the role untested, without issuing a qualified writer.
        if fit.status not in (0, 1) or not np.isfinite(fit.x).all():
            raise ValueError(f"Native minimization did not yield an admissible step: {fit.message}")
        xyz = x0.copy()
        xyz[move] = fit.x.reshape(-1, 3)
        model = out / f"cycle-{stage}{seed.suffix}"
        write_model(model, structure, job["sites"], keys, xyz)
        written_structure, written_keys, written, sites = molecule(model, job["sites"])
        require(keys == written_keys and np.array_equal(written[held], x0[held]),
                "Written model changed an atom identity or a fixed coordinate")
        require(structure.cell.frac.approx(written_structure.cell.frac, 1e-8)
                and structure.find_spacegroup().operations() == written_structure.find_spacegroup().operations(),
                "Written model changed its crystal frame")
        written_graph, _, pairs = check_graph(geometry, cart(written), native_keys, job)
        cov = covalent(geometry, pairs, written[order], native_keys)
        measured = measure_bridges(sites, job)
        e1, _, contacts = evaluate(written[move].ravel())
        external = packing(written_structure, keys, written)
        motion = np.linalg.norm(written - x0, axis=1)
        fail = []
        if measured["phosphate_issues"] or measured["sugar_issues"]:
            fail.append("phosphate enclosure/named order or sugar stereochemistry")
        if contacts["below_2_2"] or external:
            fail.append("internal or symmetry interresidue contact below 2.2 Å")
        if any(v["abs_z_gt5"] for v in cov.values()):
            fail.append("native covalent bond or angle beyond 5σ")
        if e1 >= e0 + 1e-4:
            fail.append("written energy increased")
        file_ref = {"path": model.name, "sha256": file_sha256(model)}
        record = {"written_model": file_ref, "new_edge": job["new_edge"], "graph": written_graph,
                  "native_covalent": cov, "physical_geometry": measured, "contacts": contacts,
                  "directed_image_contacts_below_2_2_A": external, "fixed_atoms": int(held.sum()),
                  "C1_count": len(c1), "C1_max_A": float(motion[c1].max()),
                  "all_atom_RMS_A": float(np.sqrt(np.mean(motion ** 2))), "max_A": float(motion.max()),
                  "initial_cost": e0, "written_cost": e1, "iterations": int(fit.nit),
                  "evaluations": int(fit.nfev), "optimizer_message": str(fit.message), "failures": fail}
        receipt = out / f"cycle-{stage}.json"
        _save(receipt, record)
        if not fail or stage == 2:
            return {"status": HOLD if fail else PASS, "stage": "written_geometry",
                    "reason": ", ".join(fail) if fail else "Written graph, local stereochemistry and crystal packing passed",
                    "written_model": file_ref, "measurements": {"path": receipt.name, "sha256": file_sha256(receipt)}}
        start = written[move].copy()


def _runtime():
    import libtbx.version
    from phenix import phenix_info
    version, release = phenix_info.version_and_release_tag()
    metadata = []
    for file in (Path(sys.prefix) / "conda-meta").glob("phenix-*.json"):
        package = _read(file)
        if package.get("name") == "phenix":
            metadata.append({"version": package["version"], "build": package["build"], "sha256": file_sha256(file)})
    return {"phenix_version": version, "release_tag": release, "installed_phenix_packages": metadata,
            "cctbx_version": libtbx.version.get_version(), "python": sys.version.split()[0]}


def _read_written(file, job, model, flex):
    structure, keys, xyz, sites = molecule(file, job["sites"])
    _crystal_frame(structure, model)
    atoms = model.get_hierarchy().atoms()
    native_keys = _native_keys(atoms, job["sites"])
    require(len(native_keys) == len(keys) and set(native_keys) == set(keys), "Reimported atom identities changed")
    index = {key: i for i, key in enumerate(keys)}
    native_xyz = xyz[[index[k] for k in native_keys]]
    require(np.max(abs(np.array(atoms.extract_xyz()) - native_xyz)) < 1e-8, "Reimported coordinates changed")
    geometry = model.get_restraints_manager().geometry
    graph, _, pairs = check_graph(geometry, flex.vec3_double(native_xyz.tolist()), native_keys, job)
    stats = covalent(geometry, pairs, native_xyz, native_keys)
    return {"written_model": {"path": file.name, "sha256": file_sha256(file)}, "graph": graph, "covalent": stats}


def execute(out):
    import iotbx.phil
    from cctbx import geometry_restraints as gr
    from cctbx.array_family import flex
    from mmtbx.command_line import geometry_minimization as engine

    job = _read(out / "request.json")
    seed = out / job["seed"]
    phil = out / "geometry.phil"
    if file_sha256(seed) != job["seed_model_sha256"] or file_sha256(phil) != job["geometry_phil_sha256"]:
        raise ValueError("Native seed or geometry PHIL changed")
    controls = _check_phil(phil.read_text())
    extra = [line.partition(" = ")[0] + "=" + line.partition(" = ")[2] for line in controls.splitlines()]
    _, unused = engine.master_params().fetch(sources=[iotbx.phil.parse(phil.read_text() + "\n" + controls)],
                                              track_unused_definitions=True)
    if unused:
        raise ValueError("The installed geometry engine does not accept every declared PHIL parameter")
    result = {}

    class Completed(Exception):
        pass

    class Worker(engine.run):
        def minimization(self, prefix):
            stock = gr.parallelity_residual_sum
            gr.parallelity_residual_sum = ParallelityKernel(gr, flex)
            try:
                result.update(minimize_bridge(out, seed, job, self.model, flex))
            finally:
                gr.parallelity_residual_sum = stock
            raise Completed()

    with (out / "native.log").open("x") as log:
        try:
            Worker(args=[str(seed), str(phil), *extra], log=log)
        except Completed:
            pass
        except GeometryHold as exc:
            result.update(status=HOLD, stage="native_geometry", reason=str(exc), written_model=None)
    if not result:
        raise ValueError("Native geometry callback was never completed")
    result["runtime"] = _runtime()
    if result.get("written_model"):
        # Build an entirely new restraints manager from disk. A graph held in the
        # optimizer may still contain links that a subsequent Phenix job would drop.
        file = out / result["written_model"]["path"]
        receipt = out / "written-intake.json"

        class Reload(engine.run):
            def minimization(self, prefix):
                measured = _read_written(file, job, self.model, flex)
                _save(receipt, measured)
                require(not any(v["abs_z_gt5"] for v in measured["covalent"].values()),
                        "Fresh native interpretation has covalent bonds or angles beyond 5σ")
                raise Completed()

        with (out / "written-intake.log").open("x") as log:
            try:
                Reload(args=[str(file), str(phil), *extra], log=log)
            except Completed:
                result["written_intake"] = {"path": receipt.name, "sha256": file_sha256(receipt)}
            except GeometryHold as exc:
                result.update(status=HOLD, stage="written_intake", reason=str(exc))
        if result["status"] == PASS and "written_intake" not in result:
            raise ValueError("Native writer did not produce a fresh geometry readback")
    result["request_sha256"] = file_sha256(out / "request.json")
    _save(out / "native-return.json", result)


if __name__ == "__main__":
    destination = Path(sys.argv[1]).resolve()
    try:
        execute(destination)
    except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError) as exc:
        traceback.print_exc()
        # A missing dependency, invalid force policy or runtime failure is not
        # evidence about the chemical assignment. Preserve the diagnostic.
        _save(destination / "native-return.json", {
            "request_sha256": file_sha256(destination / "request.json"), "status": UNTESTED,
            "stage": "native_execution" if (destination / "admission.json").is_file() else "native_intake",
            "reason": str(exc), "written_model": None,
        })
