"""Run one fixed work-only teaching request inside the qualified Phenix interpreter."""
import json
from pathlib import Path
import sys


def invoke(dry):
    # The operator and Phenix can use incompatible Python/NumPy ABIs.
    # Bind just this sibling NASolve package, never its site-packages.
    from importlib.util import module_from_spec, spec_from_file_location
    package_dir = Path(__file__).resolve().parent
    sys.path[:] = [entry for entry in sys.path if Path(entry).resolve() != package_dir]
    spec = spec_from_file_location("nasolve", package_dir / "__init__.py")
    package = module_from_spec(spec)
    sys.modules["nasolve"] = package
    spec.loader.exec_module(package)
    from nasolve.cif_phosphate_phase import _observations
    from nasolve.cif_refinement_runtime import run_compatible_refinement

    command = [
        "work.mtz", "start.pdb", "inside.phil", "cycle.phil", "xray_data.file_name=work.mtz",
        "xray_data.labels=F,SIGF", "xray_data.force_anomalous_flag_to_be_equal_to=False",
        "xray_data.r_free_flags.required=False", "xray_data.r_free_flags.generate=False",
        "xray_data.r_free_flags.ignore_r_free_flags=True", "xray_data.outliers_rejection=False",
        "ordered_solvent=False", "simulated_annealing=False", "output.prefix=refined",
        "output.write_model_cif_file=True", "output.export_final_f_model=True",
        "pdb_interpretation.automatic_linking.link_residues=False",
        "pdb_interpretation.automatic_linking.link_ligands=False",
    ]
    if dry:
        command.append("refinement.dry_run=True")
    result = run_compatible_refinement(command, evidence_directory=Path.cwd() / "calls",
                                       capture_written_model=True)
    import numpy as np
    from nasolve.register_recovery_graph import check_graph, covalent
    from nasolve.register_recovery_native import _native_keys

    job = json.loads(Path("job.json").read_bytes())
    atoms = result.model.get_hierarchy().atoms()
    keys = _native_keys(atoms, job["sites"])
    if len(keys) != 2562 or len(set(keys)) != len(keys):
        raise ValueError("Native model did not return the 2,562 distinct DNA atoms.")
    sites = atoms.extract_xyz()
    geometry = result.model.get_restraints_manager().geometry
    graph, _, pairs = check_graph(geometry, sites, keys, job)
    graph["covalent"] = covalent(geometry, pairs, np.array(sites), keys, report_outliers=True)
    with Path("graph.json").open("x") as handle:
        json.dump(graph, handle, allow_nan=False)
    fmodel = result.fmodels.fmodel_xray()
    observations = _observations(fmodel)
    if not dry:
        with Path("scales.json").open("x") as handle:
            json.dump({"k1": float(fmodel.scale_k1()), "work": float(fmodel.r_work())},
                      handle, allow_nan=False)
    rows = [[*h, f, s, free] for h, (f, s, free) in sorted(observations.items())]
    with Path("observed.json").open("x") as handle:
        json.dump(rows, handle, allow_nan=False)


if __name__ == "__main__":
    if sys.argv[1:] not in (["check"], ["fit"]):
        raise SystemExit("Use nasolve solve 899.")
    invoke(sys.argv[1] == "check")
