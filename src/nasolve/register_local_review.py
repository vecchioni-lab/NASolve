"""Last local checks on an unchanged four-cycle rank. No submission or approval."""
from __future__ import annotations

import math
from pathlib import Path

from .cif_deposition_links import _CELL, _rows
from .model_assessment import file_sha256
from .register_recovery import _member, _read
from .register_refinement_policy import _artifact
from .register_written_bonds import verify_bonds
from .topostitch_contacts import _canonical_catalog

REFLECTION_CIF = "refined_001.reflections.cif"


def reflection_source(folder, record, supplied):
    recorded = record.get("reflection_cif_sha256")
    if supplied is not None and recorded is not None and supplied != recorded:
        raise ValueError("The supplied reflection CIF digest differs from the native receipt")
    digest = recorded if recorded is not None else supplied
    if digest is None:
        return None, "UNBOUND"
    path = _member(folder, REFLECTION_CIF, digest)
    if path != folder / REFLECTION_CIF:
        raise ValueError("Redirected reflection CIF")
    return path, "NATIVE_RECEIPT" if recorded is not None else "OPERATOR_DIGEST"


def _block(path, meta):
    import gemmi
    doc = gemmi.cif.read_file(str(path))
    if len(doc) != 1:
        raise ValueError("Expected one native CIF block")
    block = doc.sole_block()
    lengths = [gemmi.cif.as_number(block.find_value("_cell." + name) or "?") for name in _CELL]
    reference = gemmi.SpaceGroup(meta["space_group"])
    group = reference.operations()
    for tag in ("_space_group.IT_number", "_symmetry.Int_Tables_number"):
        for value in block.find_values(tag):
            if gemmi.cif.as_number(value) != reference.number:
                raise ValueError("Conflicting CIF crystal frame number")
    for tag in ("_space_group.name_Hall", "_symmetry.space_group_name_Hall"):
        for value in block.find_values(tag):
            if gemmi.symops_from_hall(gemmi.cif.as_string(value)) != group:
                raise ValueError("Conflicting CIF crystal frame Hall symbol")
    expected = sorted(op.wrap().triplet() for op in group)
    for tag in ("_space_group_symop.operation_xyz", "_symmetry_equiv.pos_as_xyz"):
        ops = [gemmi.Op(gemmi.cif.as_string(v)).wrap().triplet() for v in block.find_values(tag)]
        if ops and sorted(ops) != expected:
            raise ValueError("Conflicting CIF crystal frame operators")
    names = [block.find_value(tag) for tag in ("_symmetry.space_group_name_H-M", "_space_group.name_H-M_alt")]
    groups = [gemmi.find_spacegroup_by_name(gemmi.cif.as_string(s)) for s in names if s]
    if (not groups or any(g is None or g.operations() != group for g in groups)
            or not all(math.isfinite(n) for n in lengths)
            or not gemmi.UnitCell(*meta["cell"]).is_similar(gemmi.UnitCell(*lengths), 1e-4, .02)):
        raise ValueError("CIF crystal frame differs from the original observations")
    return block


def reflection_counts(path, meta, original, selected, *, all_indices=None):
    """Check the native merged-I export at its six-significant-figure precision."""
    block = _block(path, meta)
    seen, measured = set(), set()
    counts = dict(working=0, test=0, filtered_working=0, filtered_test=0, unmeasured=0)
    missing = (None, False)
    for row in _rows(block, "_refln."):
        try:
            h = tuple(int(row["index_" + axis] or "") for axis in "hkl")
            values = [row[k] for k in ("intensity_meas", "intensity_sigma", "pdbx_r_free_flag")]
            status = row["status"]
        except (KeyError, ValueError) as exc:
            raise ValueError("Require signed HKL, I, SIGI, flag and status in the native CIF") from exc
        if h in seen:
            raise ValueError(f"Duplicate signed reflection {h}")
        seen.add(h)
        if h not in original:
            if status not in missing or any(v not in missing for v in values):
                raise ValueError(f"Unexpected measurement or assignment at {h}")
            counts["unmeasured"] += 1
            continue
        measured.add(h)
        i, sig, flag = original[h]
        test = flag == meta["test_value"]
        expected = ("f" if test else "o") if h in selected else "<"
        if (any(v in missing for v in values) or status != expected or int(values[2]) != flag
                or any(float(got) not in (want, float(format(want, ".6g")))
                       for got, want in zip(values[:2], (i, sig), strict=True))):
            raise ValueError(f"Changed intensity, sigma, flag or selection at {h}")
        counts[("" if h in selected else "filtered_") + ("test" if test else "working")] += 1
    if measured != set(original):
        raise ValueError("Reflection CIF does not cover every submitted signed observation")
    if all_indices is not None and seen != all_indices:
        raise ValueError("CIF signed indices differ from the combined MTZ")
    return counts


def cif_cautions(block):
    atom = block.get_mmcif_category("_atom_site.")
    entities = atom.get("label_entity_id", [None] * len(atom.get("id", [])))
    result = dict(atoms_without_entity=sum(not e for e in entities),
                  has_polymer_sequence=bool(block.find_values("_entity_poly_seq.mon_id")),
                  other_covalent_connections=0, o3_p_name_rows=0)
    for row in _rows(block, "_struct_conn."):
        if str(row.get("conn_type_id")).lower().startswith("covale"):
            names = {str(row.get(f"ptnr{n}_label_atom_id")).replace("*", "'") for n in (1, 2)}
            result["o3_p_name_rows" if names == {"P", "O3'"} else "other_covalent_connections"] += 1
    return result


def _unresolved(interfaces):
    """Check the nearest external image, including ties and the contact floor."""
    source = _canonical_catalog()
    if source["effective_catalog_sha256"] != interfaces["contact_catalog_sha256"]:
        raise ValueError("The terminal contact catalogue changed")
    catalog = source["effective_catalog"]
    limits = {}
    for recipe in catalog["recipes"].values():
        for a, b, ideal, sigma in recipe["bonds"]:
            names = [role.split(".") for role in (a, b)]
            key = frozenset(("D" + base, catalog["atom_roles"]["D" + base][name]) for base, name in names)
            limits[key] = (ideal, 4 * sigma)
    unresolved = set(interfaces["sequence_compatible_partners"])
    for pair in interfaces["pairs"]:
        passed = bool(pair["named_contacts"]) and len(pair["written"]["equally_close_images"]) == 1
        for names, d in zip(pair["named_contacts"], pair["written"]["distances_A"], strict=True):
            ideal, margin = limits[frozenset(tuple(atom[2:]) for atom in names)]
            # Include 3.60 when 2.8 + 4 × 0.2 rounds down by one float.
            passed &= (d >= 2.2 and math.nextafter(ideal - margin, -math.inf) <= d
                       <= math.nextafter(ideal + margin, math.inf))
        if passed:
            unresolved.difference_update(pair["ends"])
    return sorted(unresolved)


def _same_atom(pdb, cif):
    # PDB xyz, B and ANISOU use different decimal grids.
    return (pdb[:2] == cif[:2] and abs(pdb[3] - cif[3]) <= .0051
            and all(abs(a - b) <= .00051 for a, b in zip(pdb[2], cif[2], strict=True))
            and all(abs(a - b) <= .000051 for a, b in zip(pdb[4], cif[4], strict=True)))


def _fit_checks(result, fit, periodic_trial):
    from .register_diffraction_data import scale_warning
    result.update(numerical_scale_screen=fit["numerical_scale_screen"], scale=fit["scale"],
                  working=fit["working"], test=fit["test"])
    if periodic_trial is not None:
        result["periodic_trial"] = periodic_trial
    if reason := scale_warning(fit):
        result["holds"].append(reason)


def review(folder, construction, interfaces, terminal, supplied, meta, original, selected, geometry,
           *, fit, periodic_trial=None):
    from .register_rank_refinement import _atoms

    coord = folder / "refined_001.cif"
    model = folder / "refined_001.pdb"
    order = _artifact(Path(construction).resolve().parent, _read(construction), "target")
    result = {"schema": "nasolve.register-local-review/1", "status": "INSPECTION_REQUIRED",
              "backbone": {}, "cif": cif_cautions(_block(coord, meta)),
              "unresolved_ends": _unresolved(interfaces), "holds": []}
    _fit_checks(result, fit, periodic_trial)
    holds = result["holds"]
    for path in (model, coord):
        proof = verify_bonds(path, order, folder / "refined_001_final.geo")
        result["backbone"][path.suffix[1:]] = {
            k: proof[k] for k in ("status", "inputs_sha256", "matched_count", "expected_count")}
        if proof["status"] != "CONFIRMED_WRITTEN_BACKBONE" or proof["outside_written_PO_range"]:
            holds.append(f"Review the {path.suffix} backbone against the final geometry table")
    atoms, sites = _atoms(model)[1], _atoms(coord)[1]
    if atoms.keys() != sites.keys() or any(not _same_atom(a, sites[k]) for k, a in atoms.items()):
        holds.append("Resolve different PDB and mmCIF identities, occupancies, coordinates or displacement parameters")
    if (any(geometry["written_covalent_outliers_over_4sigma"].values()) or geometry["sugar_issues"]
            or geometry["phosphate_issues"] or geometry["internal_contacts"]["below_2_2"]
            or geometry["directed_periodic_contacts_under_2_2_A"]):
        holds.append("Inspect geometry and short contacts in rank-geometry.json")
    distances = [d for p in interfaces["pairs"] for d in p["written"]["distances_A"]]
    result["nearest_contact_range_A"] = [min(distances), max(distances)] if distances else None
    if interfaces["unassessed_ends"] or not interfaces["pairs"] or result["unresolved_ends"]:
        holds.append("Review placement and the sticky contacts in a shared crystal image")
    tags = result["cif"]
    if tags["o3_p_name_rows"]:
        holds.append("Verify the partners and images of explicit O3′/P annotations with cif-doctor deposition-links")
    if tags["other_covalent_connections"]:
        holds.append("Check covalent annotations outside the O3′–P backbone")
    if tags["atoms_without_entity"] or not tags["has_polymer_sequence"]:
        holds.append("Reconcile polymer entity and sequence records")
    path, basis = reflection_source(folder, terminal, supplied)
    result["reflections"] = {"source": basis}
    if path is None:
        holds.append("No bound reflection CIF. For an older run supply a previously verified --reflection-sha256")
    else:
        import gemmi
        from .register_diffraction_data import _indices
        indices = _indices(gemmi.read_mtz_file(str(folder / "refined_001.mtz")))
        counts = reflection_counts(path, meta, original, selected, all_indices=set(indices))
        result["reflections"].update(sha256=file_sha256(path), counts=counts)
    if holds:
        result["status"] = "HOLD"
    return result


def show(result):
    print(f"{result['status']} · Local files only · scientific approval unassessed")
    for fmt, row in result["backbone"].items():
        print(f"  {fmt.upper()} · {row['matched_count']}/{row['expected_count']} joins · {row['status']}")
    if span := result["nearest_contact_range_A"]:
        print(f"  End contacts · nearest external images {span[0]:.2f}–{span[1]:.2f} Å")
    if result["unresolved_ends"]:
        print("  No passing nearest sticky image for " + ", ".join(result["unresolved_ends"]))
    tags = result["cif"]
    print(f"  Model CIF · {tags['o3_p_name_rows']} O3′/P name pairs · "
          f"{tags['other_covalent_connections']} other covalent annotations · "
          f"{tags['atoms_without_entity']} sites without an entity ID")
    reflection = result["reflections"]
    if counts := reflection.get("counts"):
        print(f"  I/σI CIF · {reflection['source']} · selected {counts['working']} work + {counts['test']} test · "
              f"filtered {counts['filtered_working']} work + {counts['filtered_test']} test · "
              f"{counts['unmeasured']} unmeasured")
    for reason in result["holds"]:
        print("  • " + reason)
