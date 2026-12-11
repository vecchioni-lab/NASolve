"""Attach fixed-coordinate model phases to measured working amplitudes in their original setting."""
from hashlib import sha256
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .model_assessment import file_sha256
from .pre_mr_pose import report_bytes, write_new_outputs
from .pre_mr_reflections import select_work, verify_work_selection
from .topostitch_periodic import _crystal, crystal_from_pdb_bytes


def _mmcif_frame(block, gemmi):
    params = [gemmi.cif.as_number(block.find_value("_cell." + name) or "")
              for name in ("length_a", "length_b", "length_c", "angle_alpha", "angle_beta", "angle_gamma")]
    groups = []
    for tag in ("_symmetry.space_group_name_H-M", "_space_group.name_H-M_alt"):
        name = gemmi.cif.as_string(block.find_value(tag) or "")
        if name:
            group = gemmi.find_spacegroup_by_name(name, params[3], params[5])
            if group is None:
                raise ValueError("Unrecognized mmCIF space group.")
            groups.append(group.xhm())
    if len(set(groups)) != 1:
        raise ValueError("Supply one explicit conventional Hermann–Mauguin space-group setting in the mmCIF.")
    _, cell, group = _crystal(params, groups[0])
    for tag in ("_symmetry.Int_Tables_number", "_space_group.IT_number"):
        number = gemmi.cif.as_string(block.find_value(tag) or "")
        if number and gemmi.cif.as_number(number) != group.number:
            raise ValueError("The mmCIF space-group number conflicts with its setting.")
    for tag in ("_symmetry.space_group_name_Hall", "_space_group.name_Hall"):
        hall = gemmi.cif.as_string(block.find_value(tag) or "")
        if hall and gemmi.symops_from_hall(hall) != group.operations():
            raise ValueError("The mmCIF Hall symbol conflicts with its setting.")
    for tag in ("_space_group_symop.operation_xyz", "_symmetry_equiv.pos_as_xyz"):
        ops = block.find_values(tag)
        if ops and {gemmi.Op(gemmi.cif.as_string(x)).wrap().triplet() for x in ops} != {
                op.triplet() for op in group.operations()}:
            raise ValueError("The mmCIF symmetry operations differ from its conventional setting.")

    # A declared coordinate transform must agree with the frame of the measured indices.
    for prefix, transform in (("fract", cell.frac), ("Cartn", cell.orth)):
        fields = {f"_atom_sites.{prefix}_transf_matrix[{i}][{j}]": value
                  for i, row in enumerate(transform.mat.tolist(), 1) for j, value in enumerate(row, 1)}
        fields.update({f"_atom_sites.{prefix}_transf_vector[{i}]": 0. for i in (1, 2, 3)})
        if any(block.find_values(tag) for tag in fields):
            for tag, expected in fields.items():
                number = gemmi.cif.as_number(block.find_value(tag) or "")
                if not math.isfinite(number) or abs(number - expected) > 1.1e-6:
                    raise ValueError("The mmCIF coordinate transform must match the conventional cell with zero offset.")
    return cell, group.xhm()


def _mmcif_model(raw):
    import gemmi

    doc = gemmi.cif.read_string(raw)
    if len(doc) != 1:
        raise ValueError("Supply one coordinate mmCIF block for the placed asymmetric unit.")
    block = doc.sole_block()
    cell, name = _mmcif_frame(block, gemmi)
    sites = block.find("_atom_site.", ["id", "type_symbol", "Cartn_x", "Cartn_y", "Cartn_z",
                                      "occupancy", "B_iso_or_equiv"])
    ids = set()
    for row in sites:
        site = gemmi.cif.as_string(row[0])
        if not site or site in ids or not gemmi.cif.as_string(row[1]) or not all(
                math.isfinite(gemmi.cif.as_number(v)) for v in list(row)[2:]):
            raise ValueError("Each mmCIF scatterer needs its own ID, element, coordinates, occupancy and B.")
        ids.add(site)
    if not ids:
        raise ValueError("The mmCIF has no explicit Cartesian scattering sites.")
    anisotrop = block.find_mmcif_category("_atom_site_anisotrop.")
    if anisotrop:
        axes = ("U[1][1]", "U[2][2]", "U[3][3]", "U[1][2]", "U[1][3]", "U[2][3]")
        tensors = block.find("_atom_site_anisotrop.", ["id", *axes])
        assigned = set()
        if len(tensors) != len(anisotrop):
            raise ValueError("Supply complete six-component anisotropic U tensors.")
        for row in tensors:
            site = gemmi.cif.as_string(row[0])
            if site not in ids or site in assigned or not all(
                    math.isfinite(gemmi.cif.as_number(v)) for v in list(row)[1:]):
                raise ValueError("Each anisotropic U tensor must belong to one explicitly identified mmCIF atom.")
            assigned.add(site)
    ncs = block.find_mmcif_category("_struct_ncs_oper.")
    if ncs:
        codes = block.find_values("_struct_ncs_oper.code")
        if len(codes) != len(ncs) or any(gemmi.cif.as_string(c).lower() != "given" for c in codes):
            raise ValueError("All required NCS copies must already be written in the mmCIF asymmetric unit.")
    structure = gemmi.make_structure_from_block(block)
    structure.spacegroup_hm = name
    if sum(model.count_atom_sites() for model in structure) != len(ids):
        raise ValueError("The mmCIF coordinate hierarchy differs from the written atom sites.")
    # Split sites contribute by the occupancy of each written conformer.
    for model in structure:
        alternatives = {}
        for chain in model:
            for residue in chain:
                for atom in residue:
                    key = (chain.name, str(residue.seqid), atom.name)
                    group = alternatives.setdefault(key, {})
                    if atom.altloc in group:
                        raise ValueError("Repeated mmCIF atom identity and alternate location.")
                    group[atom.altloc] = atom.occ
        if any(len(group) > 1 and ("\0" in group or sum(group.values()) > 1.000001)
               for group in alternatives.values()):
            raise ValueError("Ambiguous or overoccupied mmCIF alternate locations.")
    return gemmi, cell, name, structure


def _asu_model(raw, work):
    first = next((line.strip() for line in raw.splitlines()
                  if line.strip() and not line.lstrip().startswith(b"#")), b"")
    if first.lower().startswith(b"data_"):
        gemmi, cell, name, structure = _mmcif_model(raw)
    else:
        gemmi, cell, name = crystal_from_pdb_bytes(raw)
        structure = gemmi.read_pdb_string(raw)
    if len(structure) != 1 or any(not op.given for op in structure.ncs):
        raise ValueError("Supply one already placed asymmetric unit with all required molecular copies written.")
    same_cell = all(abs(x-y) <= tolerance for x, y, tolerance in
                    zip(cell.parameters, work.cell.parameters, (.0011,) * 3 + (.006,) * 3))
    if not same_cell or gemmi.find_spacegroup_by_name(name).xhm() != work.spacegroup.xhm():
        raise ValueError("The placed model and observations must use the same crystal cell and setting.")
    # Use the measured cell after verifying conventional frame agreement, allowing for PDB precision.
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
