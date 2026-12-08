"""Attach fixed-coordinate model phases to measured working amplitudes in their original setting."""
from hashlib import sha256
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .model_assessment import file_sha256
from .pre_mr_pose import report_bytes, write_new_outputs
from .pre_mr_reflections import select_work, verify_work_selection
from .topostitch_periodic import crystal_from_pdb_bytes


def _asu_model(raw, work):
    gemmi, cell, name = crystal_from_pdb_bytes(raw)
    structure = gemmi.read_pdb_string(raw)
    if len(structure) != 1 or any(not op.given for op in structure.ncs):
        raise ValueError("Supply one already placed asymmetric unit with all required molecular copies written.")
    same_cell = all(abs(x-y) <= tolerance for x, y, tolerance in
                    zip(cell.parameters, work.cell.parameters, (.0011,) * 3 + (.006,) * 3))
    if not same_cell or gemmi.find_spacegroup_by_name(name).xhm() != work.spacegroup.xhm():
        raise ValueError("The placed model and observations must use the same crystal cell and setting.")
    # Use the measured cell after verifying the conventional PDB frame to its printed precision.
    structure.cell = work.cell
    structure.setup_cell_images()
    model = structure[0]
    atoms = [a for c in model for r in c for a in r]
    for atom in atoms:
        if (not all(map(math.isfinite, (*atom.pos, atom.b_iso, atom.occ, *atom.aniso.elements_voigt())))
                or not 0 <= atom.occ <= 1 or atom.element.atomic_number == 0):
            raise ValueError("A scatterer has missing or invalid coordinates, element, occupancy or displacement parameters.")
        atom.charge = 0  # Normal, neutral-atom IT92 factors throughout this calculation.
    occupied = [atom for atom in atoms if atom.occ]
    if not occupied:
        raise ValueError("The supplied model has no occupied scatterers.")
    near = gemmi.NeighborSearch(model, structure.cell, 4.0).populate(include_h=True)
    for atom in occupied:
        # At PDB precision a symmetry-coincident position can overcount scattering.
        # Its special-position multiplicity or a molecular copy must be resolved first.
        if structure.cell.is_special_position(atom.pos, max_dist=.002):
            raise ValueError("A site on a special position needs a separate occupancy/multiplicity interpretation.")
        for mark in near.find_atoms(atom.pos, atom.altloc, radius=.002):
            other = mark.to_cra(model).atom
            periodic_copy = mark.image_idx != 0 or atom.pos.dist(other.pos) > .002
            if periodic_copy and other.occ and other.element == atom.element:
                raise ValueError("Coincident crystal images occur in the supplied coordinates. Supply one asymmetric unit.")
    return structure, len(occupied)


def placed_work_phases(model_path: Path, observations: Path, flags, output: Path):
    try:
        import gemmi
        import numpy as np
    except ImportError as exc:
        raise ValueError("Install the NASolve topology extra and NumPy to compute model phases.") from exc

    if output.exists() or output.is_symlink():
        raise ValueError("Choose a new directory for the work-only map coefficients.")
    raw = model_path.read_bytes()
    with TemporaryDirectory() as temporary:
        work = Path(temporary) / "working.mtz"
        proof = select_work(observations, flags, destination=work)
        table = gemmi.read_mtz_file(str(work))
    verify_work_selection(proof, table)
    structure, count = _asu_model(raw, table)
    calculator = gemmi.StructureFactorCalculatorX(structure.cell)
    model = structure[0]
    f000 = abs(calculator.calculate_sf_from_model(model, [0, 0, 0]))
    if not math.isfinite(f000) or f000 == 0:
        raise ValueError("The occupied model has no finite forward X-ray scattering.")
    # Below the precision of a direct sum, the phase of a cancellation is undefined.
    threshold = np.finfo(float).eps * count * len(table.spacegroup.operations()) * f000
    ops = table.spacegroup.operations()
    factors = []
    phases = []
    absent = zero = 0
    for hkl in table.make_miller_array():
        index = hkl.tolist()
        if ops.is_systematically_absent(index):
            absent += 1
            factors.append(0.)
            phases.append(math.nan)
            continue
        factor = calculator.calculate_sf_from_model(model, index)
        amplitude = abs(factor)
        if not math.isfinite(amplitude):
            raise ValueError("Nonfinite calculated structure factor.")
        factors.append(amplitude)
        if amplitude <= threshold:
            zero += 1
            phases.append(math.nan)
        else:
            phases.append(math.degrees(math.atan2(factor.imag, factor.real)))
    if absent + zero == len(phases):
        raise ValueError("The placed coordinates give no measurable model phase on the working indices.")
    table.columns[3].label = "FWORK"
    table.columns[4].label = "SIGFWORK"
    dataset = table.columns[3].dataset_id
    table.add_column("FCMODEL", "F", dataset).array[:] = factors
    table.add_column("PHIMODEL", "P", dataset).array[:] = phases
    mtz = table.write_to_bytes()
    name = "working-phases.mtz"
    record = {"schema": "nasolve.pre-mr-placed-phases/1", "model_sha256": sha256(raw).hexdigest(),
              "work_selection": proof, "crystal_frame": proof["measurement_frame"],
              "scattering": "Direct neutral-atom IT92 X-ray factors with the supplied coordinates, occupancies and ADPs",
              "occupied_atom_records": count, "gemmi_version": gemmi.__version__,
              "coefficients": {"file": name, "sha256": sha256(mtz).hexdigest(), "map_amplitude": "FWORK",
                               "model_phase_degrees": "PHIMODEL", "work_indices": len(phases),
                               "phased": len(phases)-absent-zero, "systematic_absences": absent,
                               "numerically_zero_factors": zero, "zero_threshold_Fcalc": float(threshold)}}
    if model_path.read_bytes() != raw or file_sha256(observations) != proof["source_sha256"]:
        raise ValueError("The model or original observations changed during phasing.")
    output.mkdir()
    try:
        write_new_outputs([(output / name, mtz), (output / "phases.json", report_bytes(record))])
    except BaseException:
        if not any(output.iterdir()):
            output.rmdir()
        raise
    return record
