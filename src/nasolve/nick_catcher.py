"""Inspect phosphate sites in an explicitly supplied signed difference map."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

from .model_assessment import file_sha256


_SUGAR = ("O5'", "C5'", "C4'", "O4'", "C3'", "O3'", "C1'")
_PHOSPHATE = ("P", "OP1", "OP2")
_ALIASES = {"O1P": "OP1", "O2P": "OP2", "O3P": "OP3"}


def _name(atom):
    name = atom.name.strip().replace("*", "'")
    return _ALIASES.get(name, name)


def _alt(atom):
    return atom.altloc.strip(" \0")


def _read_model(path, model_number, gemmi):
    if path.name.lower().removesuffix(".gz").endswith((".pdb", ".ent")):
        structure = gemmi.read_pdb(str(path), split_chain_on_ter=True)
    else:
        structure = gemmi.read_structure(str(path), merge_chain_parts=False)
    if model_number is None:
        if len(structure) != 1:
            raise ValueError("Supply --model-number for a coordinate file with multiple models")
        return structure, structure[0]
    models = [model for model in structure if model.num == model_number]
    if len(models) != 1:
        raise ValueError(f"Expected exactly one model numbered {model_number}")
    return structure, models[0]


def _difference_coefficients(structure, mtz, amplitude, phase, dataset_id, gemmi, np):
    if not structure.cell.is_crystal() or not structure.find_spacegroup() or not mtz.spacegroup:
        raise ValueError("Both inputs need an explicit crystal cell and space group")
    if structure.find_spacegroup().operations() != mtz.spacegroup.operations():
        raise ValueError("Coordinate and MTZ space-group operators differ")
    columns = []
    for label, kind in ((amplitude, "F"), (phase, "P")):
        matches = [c for c in mtz.columns if c.label == label
                   and (dataset_id is None or c.dataset_id == dataset_id)]
        if len(matches) != 1 or matches[0].type != kind:
            raise ValueError(f"Expected one MTZ column named {label!r} of type {kind}; "
                             "use --dataset-id to disambiguate repeated labels")
        columns.append(matches[0])
    amp, phi = columns
    if amp.dataset_id != phi.dataset_id:
        raise ValueError("Amplitude and phase columns belong to different MTZ datasets")
    cell = mtz.get_cell(amp.dataset_id)
    if not cell.is_crystal() or not structure.cell.is_similar(cell, 0.0001, 0.02):
        raise ValueError("Coordinate and coefficient-dataset cells differ")

    values = mtz.array[:, [amp.idx, phi.idx]]
    if np.isinf(values).any():
        raise ValueError("A difference coefficient contains an infinite amplitude or phase")
    present = np.isfinite(values).all(axis=1)
    if not present.any():
        raise ValueError("No complete finite amplitude/phase pairs")
    hkl = mtz.array[present, :3]
    if not np.isfinite(hkl).all() or not np.equal(hkl, np.rint(hkl)).all():
        raise ValueError("Miller indices must be finite integers")
    asu = gemmi.ReciprocalAsu(mtz.spacegroup)
    operations = mtz.spacegroup.operations()
    keys = {tuple(asu.to_asu(row, operations)[0]) for row in hkl.astype(int).tolist()}
    if len(keys) != len(hkl):
        raise ValueError("Multiple coefficient pairs describe the same reciprocal-ASU reflection")

    # A fresh in-memory table makes the selected dataset and the treatment of
    # missing pairs explicit, even when another dataset reuses its labels.
    table = gemmi.Mtz(with_base=True)
    table.spacegroup = mtz.spacegroup
    table.add_dataset("difference")
    table.set_cell_for_all(cell)
    table.add_column("AMP", "F")
    table.add_column("PHI", "P")
    table.set_data(np.column_stack((hkl, values[present])))
    table.update_reso()
    metadata = {
        "amplitude": amplitude, "phase": phase, "dataset_id": amp.dataset_id,
        "dataset_name": amp.dataset.dataset_name, "cell": list(cell.parameters),
        "space_group": mtz.spacegroup.xhm(), "resolution_high_A": table.resolution_high(),
        "coefficient_pairs": len(hkl), "rows_without_pair": int((~present).sum()),
    }
    return table, metadata


def _fourfold_map(table, metadata, np):
    grid = table.transform_f_phi_to_map("AMP", "PHI", sample_rate=4.0)
    array = np.asarray(grid)
    mean, sigma = float(array.mean(dtype=np.float64)), float(array.std(dtype=np.float64))
    if not math.isfinite(mean) or not math.isfinite(sigma) or sigma <= 0:
        raise ValueError("The full-cell difference map must have finite, nonzero variance")
    metadata.update(crystal_grid=list(grid.shape), sample_rate=4.0, mean=mean, sigma=sigma)
    return grid


def _difference_grid(structure, mtz, amplitude, phase, dataset_id, gemmi, np):
    table, metadata = _difference_coefficients(structure, mtz, amplitude, phase, dataset_id, gemmi, np)
    grid = _fourfold_map(table, metadata, np)
    return grid, metadata


def _fourier_p_samples(table, grid_shape, sites, cell, mean, sigma, np):
    """Evaluate Gemmi's finite crystallographic series at the written P coordinates."""
    if not sites:
        return []
    # The scanned cell may have explicit SCALE matrices and a shifted origin.
    # Match cell.fractionalize() used by the grid probe, reducing periodic images
    # before multiplying large HKLs. The Fourier normalization uses the MTZ cell.
    xyz = np.asarray([r["p_xyz_A"] for r in sites], dtype=np.float64)
    frac = np.remainder(xyz @ np.asarray(cell.frac.mat.tolist()).T + cell.frac.vec.tolist(), 1.)
    reciprocal = table.get_f_phi_on_grid("AMP", "PHI", grid_shape, half_l=True)
    # Gemmi's real-map FFT takes the same symmetry-expanded half-l grid. Each
    # reciprocal index occurs once, including centric and special-axis HKLs.
    # The l=0 and Nyquist planes already contain both in-plane Friedel mates.
    coeff = np.asarray(reciprocal)
    flat = coeff.ravel(order="F")
    dimensions = np.asarray(grid_shape)
    result = np.zeros(len(sites), dtype=np.float64)
    for first in range(0, flat.size, 32768):
        occupied = first + np.flatnonzero(flat[first:first + 32768])
        for j in range(0, len(occupied), 2048):
            ids = occupied[j:j + 2048]
            indices = np.column_stack(np.unravel_index(ids, coeff.shape, order="F"))
            l_index = indices[:, 2]
            multiplicity = np.where((l_index > 0) & (2*l_index < dimensions[2]), 2., 1.)
            hkl = np.where(indices > dimensions//2, indices-dimensions, indices)
            values = flat[ids] * multiplicity
            # The pairwise phases occupy at most 64 × 2048 doubles, independent
            # of molecule size or resolution. Positive stored phases contribute
            # Re[F(h) exp(−2πi h·x)] in the crystallographic convention.
            for k in range(0, len(sites), 64):
                angles = (2*np.pi) * (frac[k:k + 64] @ hkl.T)
                result[k:k + 64] += np.cos(angles) @ values.real + np.sin(angles) @ values.imag
    return (result / table.cell.volume - mean) / sigma


def _nucleic_acid(residue, gemmi):
    if gemmi.find_tabulated_residue(residue.name).is_nucleic_acid():
        return True
    if residue.entity_type in (gemmi.EntityType.Water, gemmi.EntityType.NonPolymer):
        return False
    names = {_name(a) for a in residue}
    return {"C1'", "C3'", "C4'", "O4'", "O5'"}.issubset(names) and bool({"N1", "N9"} & names)


def _atoms_by_name(residue, extra_names=()):
    atoms = {}
    for atom in residue:
        name = _name(atom)
        if name not in _PHOSPHATE and name not in _SUGAR and name not in extra_names:
            continue
        if (name, _alt(atom)) in atoms:
            raise ValueError(f"Duplicate {name} conformer in {residue.name} {residue.seqid}")
        if atom.element.name != name[0]:
            raise ValueError(f"Inconsistent element at {residue.name} {residue.seqid} {atom.name}")
        if not math.isfinite(atom.occ) or atom.occ < 0 or not all(map(math.isfinite, atom.pos.tolist())):
            raise ValueError(f"Invalid occupancy or coordinates at {residue.name} {residue.seqid} {atom.name}")
        atoms[name, _alt(atom)] = atom
    return atoms


def _residue_sites(model, gemmi):
    for chain_part, chain in enumerate(model, 1):
        prior_subchain = None
        previous = {}
        for residue in chain:
            if not _nucleic_acid(residue, gemmi):
                previous = {}
                continue
            if residue.subchain != prior_subchain:
                previous = {}
            atoms = _atoms_by_name(residue)
            phosphorus_alts = {alt for name, alt in atoms if name == "P"}
            # A single shared P gives just one ranked site, including when its
            # nonbridging oxygens or sugar have A/B conformers.
            alternates = (phosphorus_alts if "" in phosphorus_alts else
                          {alt for _, alt in atoms if alt} or {""})
            for alt in sorted(alternates):
                row = {"chain": chain.name, "chain_part": chain_part, "subchain": residue.subchain,
                       "residue_number": residue.seqid.num, "insertion_code": residue.seqid.icode.strip(),
                       "residue": residue.name, "altloc": alt,
                       "first_nucleotide_in_segment": not previous}
                yield row, atoms, previous, alt
            previous = atoms
            prior_subchain = residue.subchain


def _shells(np):
    # Cartesian offsets are in Å, including for non-orthogonal unit cells.
    axis = np.arange(-5, 5.01, .5)
    offsets = np.stack(np.meshgrid(axis, axis, axis, indexing="ij"), axis=-1).reshape(-1, 3)
    d2 = (offsets ** 2).sum(axis=1)
    return offsets[d2 <= 1.5 ** 2], offsets[(d2 >= 2 ** 2) & (d2 <= 5 ** 2)]


def _peak(grid, center, offsets, which, mean, sigma, cell):
    values = grid.interpolate_position_array(center + offsets, to_frac=cell.frac)
    idx = which(values)
    offset = offsets[idx]
    return {"sigma": (float(values[idx]) - mean) / sigma, "offset_A": offset.tolist(),
            "xyz_A": (center + offset).tolist(), "distance_from_P_A": math.sqrt(float(offset @ offset))}


def _compatible_atoms(atoms, name, conformer):
    if conformer and (name, conformer) in atoms:
        return [atoms[name, conformer]]
    if (name, "") in atoms:
        return [atoms[name, ""]]
    if not conformer:
        return [a for (label, alt), a in atoms.items() if label == name]
    return []


def scan_nicks(model_path, mtz_path, *, amplitude, phase, threshold=3.0,
               model_number=None, dataset_id=None, p_sampling="grid"):
    """Rank occupied nucleic-acid phosphorus conformers by the sampled signed map."""
    try:
        import gemmi
        import numpy as np
    except ImportError as exc:
        raise RuntimeError("Install NASolve[topology] to use the nick catcher") from exc
    if not math.isfinite(threshold) or threshold <= 0:
        raise ValueError("The contour threshold must be a positive finite number of map sigmas")
    if p_sampling not in ("grid", "fourier"):
        raise ValueError("P sampling must be grid or fourier")
    paths = {"model": Path(model_path), "coefficients": Path(mtz_path)}
    sources = {role: {"file_name": p.name, "sha256": file_sha256(p)} for role, p in paths.items()}
    structure, model = _read_model(paths["model"], model_number, gemmi)
    mtz = gemmi.read_mtz_file(str(paths["coefficients"]))
    table, metadata = _difference_coefficients(structure, mtz, amplitude, phase, dataset_id, gemmi, np)
    grid = _fourfold_map(table, metadata, np)
    mean, sigma = metadata["mean"], metadata["sigma"]
    inner, outer = _shells(np)
    cell = structure.cell if structure.cell.explicit_matrices else grid.unit_cell
    metadata["cartesian_to_fractional"] = {
        "source": "explicit coordinate-file transform" if structure.cell.explicit_matrices else "map cell",
        "matrix": cell.frac.mat.tolist(), "translation": cell.frac.vec.tolist()}

    def at(atom):
        return (grid.interpolate_value(cell.fractionalize(atom.pos)) - mean) / sigma

    sites, unscored = [], []
    for row, atoms, previous, alt in _residue_sites(model, gemmi):
        phosphorus = atoms.get(("P", alt))
        if phosphorus is None or not phosphorus.occ:
            row.update(reason="P_not_modeled" if phosphorus is None else "P_zero_occupancy",
                       O5_modeled=any(a.occ > 0 for a in _compatible_atoms(atoms, "O5'", alt)))
            unscored.append(row)
            continue
        center = np.asarray(phosphorus.pos.tolist())
        readings = {"P": at(phosphorus)}
        for name in (*_PHOSPHATE[1:], *_SUGAR):
            group = [a for a in _compatible_atoms(atoms, name, alt) if a.occ > 0]
            if group:
                readings[name] = sum(a.occ * at(a) for a in group) / sum(a.occ for a in group)
            if len(group) > 1:
                row.setdefault("alternate_context", {})[name] = [
                    {"altloc": _alt(a), "occupancy": a.occ, "sigma": at(a)} for a in group]
        po = {name: readings[name] for name in _PHOSPHATE if name in readings}
        sugar = {name: readings[name] for name in _SUGAR if name in readings}
        trough = _peak(grid, center, inner, np.argmin, mean, sigma, cell)
        positive = _peak(grid, center, outer, np.argmax, mean, sigma, cell)
        b_iso = phosphorus.b_iso if math.isfinite(phosphorus.b_iso) else None
        row.update(p_xyz_A=center.tolist(), p_occupancy=phosphorus.occ, p_b_iso_A2=b_iso,
                   p_sigma=po["P"],
                   phosphate_sigma=po, phosphate_mean_sigma=sum(po.values()) / len(po),
                   sugar_sigma=sugar, negative_at_p=po["P"] <= -threshold,
                   local_negative_peak=trough, nearby_positive_peak=positive,
                   positive_lobe_in_shell=positive["sigma"] >= threshold)
        row["preceding_O3"] = [
            {"altloc": _alt(a), "sigma": at(a), "as_written_P_distance_A": a.pos.dist(phosphorus.pos)}
            for a in _compatible_atoms(previous, "O3'", alt) if a.occ > 0]
        sites.append(row)
    if not sites and not unscored:
        raise ValueError("No identifiable nucleic-acid residues in the selected coordinate model")
    sampling = {"inner_radius_A": 1.5, "positive_shell_A": [2.0, 5.0],
                "cartesian_step_A": .5, "interpolation": "periodic trilinear",
                "ranking": "ascending signed whole-cell sigma at the occupied P atom"}
    if p_sampling == "fourier":
        direct = _fourier_p_samples(table, grid.shape, sites, cell, mean, sigma, np)
        for row, value in zip(sites, direct):
            fourier_sigma = float(value)
            row["p_sigma_grid"] = row["p_sigma"]
            row["negative_at_p_grid"] = row["negative_at_p"]
            row["p_sigma"] = row["p_sigma_fourier"] = row["phosphate_sigma"]["P"] = fourier_sigma
            row["negative_at_p"] = fourier_sigma <= -threshold
            row["contour_disagreement"] = row["negative_at_p"] != row["negative_at_p_grid"]
            row["phosphate_mean_sigma"] = sum(row["phosphate_sigma"].values()) / len(row["phosphate_sigma"])
        absent = table.spacegroup.operations().systematic_absences(table.make_miller_array())
        nonzero = table.column_with_label("AMP").array != 0
        sampling.update(p_sampling="fourier", p_method="direct finite Fourier sum at occupied P",
                        other_probes="periodic trilinear, including the local trough and positive shell",
                        nonzero_systematic_absence_pairs=int(np.count_nonzero(absent & nonzero)),
                        grid_at_or_below_contour=sum(r["negative_at_p_grid"] for r in sites),
                        fourier_at_or_below_contour=sum(r["negative_at_p"] for r in sites),
                        threshold_disagreements=sum(r["contour_disagreement"] for r in sites))
    sites.sort(key=lambda row: row["p_sigma"])
    for rank, row in enumerate(sites, 1):
        row["rank"] = rank
    for role, path in paths.items():
        if file_sha256(path) != sources[role]["sha256"]:
            raise ValueError(f"The supplied {role} changed during inspection")
    negative = sum(r["negative_at_p"] for r in sites)
    quantiles = None
    if sites:
        values = np.quantile([r["p_sigma"] for r in sites], [0, .25, .5, .75, 1], method="linear")
        quantiles = dict(zip(("min", "q25", "median", "q75", "max"), values.tolist()))
    distribution = {"occupied_P_conformers": len(sites), "at_or_below_contour": negative,
                    "fraction_at_or_below_contour": negative / len(sites) if sites else None,
                    "quantiles_sigma": quantiles, "method": "equal-weight occupied P conformers, linear quantiles"}
    return {"kind": "phosphate-nick-screen", "schema_version": 1, "sources": sources,
            "gemmi_version": gemmi.__version__, "model_number": model.num, "map": metadata,
            "threshold_sigma": threshold, "negative_at_P_count": negative,
            "phosphorus_distribution": distribution,
            "sampling": sampling,
            "sites": sites, "unscored_sites": unscored}


def _table(report):
    m = report["map"]
    lines = [f"{m['amplitude']}/{m['phase']}  {m['space_group']}  {m['resolution_high_A']:.2f} Å",
             f"{report['negative_at_P_count']} of {len(report['sites'])} modeled P conformers "
             f"at or below −{report['threshold_sigma']:g}σ. {len(report['unscored_sites'])} "
             "nucleotide conformers without occupied P."]
    if report["sampling"].get("p_sampling") == "fourier":
        lines.append(f"Direct Fourier samples at P. Grid sampling flags "
                     f"{report['sampling']['grid_at_or_below_contour']} at this contour. "
                     "Other probes use periodic trilinear interpolation.")
    q = report["phosphorus_distribution"]["quantiles_sigma"]
    if q:
        lines.append(f"Occupied P density (σ)   min {q['min']:.2f}   25% {q['q25']:.2f}   "
                     f"median {q['median']:.2f}   75% {q['q75']:.2f}   max {q['max']:.2f}")
    lines.append("Rank  Residue              P σ   PO mean σ   Near max σ   At contour")
    for row in report["sites"]:
        site = f"{row['chain']} {row['residue_number']}{row['insertion_code']} {row['residue']}"
        if row["altloc"]:
            site += f"/{row['altloc']}"
        flag = "negative P + nearby positive" if row["positive_lobe_in_shell"] else "negative P"
        lines.append(f"{row['rank']:4}  {site:17} {row['p_sigma']:6.2f} {row['phosphate_mean_sigma']:11.2f}"
                     f" {row['nearby_positive_peak']['sigma']:12.2f}   {flag if row['negative_at_p'] else ''}")
    if report["unscored_sites"]:
        lines.append("Nucleotides without an occupied phosphorus")
        for row in report["unscored_sites"]:
            ident = f"{row['chain']} {row['residue_number']}{row['insertion_code']} {row['residue']}"
            lines.append(f"  {ident} {row['altloc']}  {row['reason']}")
    lines.append("Inspect the phosphate, sugar and neighbouring density together when assigning a strand end.")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="coordinate model in the map frame (PDB or mmCIF)")
    parser.add_argument("mtz", type=Path, help="indexed MTZ carrying signed difference coefficients")
    parser.add_argument("--amplitude", required=True, help="exact MTZ map-amplitude label")
    parser.add_argument("--phase", required=True, help="exact MTZ map-phase label in degrees")
    parser.add_argument("--dataset-id", type=int, help="MTZ dataset ID for repeated column labels")
    parser.add_argument("--model-number", type=int, help="model number in an ensemble coordinate file")
    parser.add_argument("--p-sampling", choices=("grid", "fourier"), default="grid",
                        help="Sample occupied P on the fourfold grid (default) or by direct Fourier summation")
    parser.add_argument("--threshold", type=float, default=3.0, help="absolute signed contour in σ (default 3)")
    parser.add_argument("--json", action="store_true", help="write the complete machine-readable scan to stdout")
    args = parser.parse_args(argv)
    try:
        report = scan_nicks(args.model, args.mtz, amplitude=args.amplitude, phase=args.phase,
                            threshold=args.threshold, model_number=args.model_number, dataset_id=args.dataset_id,
                            p_sampling=args.p_sampling)
        print(json.dumps(report, indent=2, allow_nan=False) if args.json else _table(report))
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Nick catcher: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
