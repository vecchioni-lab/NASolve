"""Check the actual 899 backbone, working rows and native factors after five cycles."""
from __future__ import annotations

from collections import Counter
import json
import math
from pathlib import Path

from .model_assessment import file_sha256
from .training_899 import read_plan

CYCLES = """refinement {
  main {
    number_of_macro_cycles = 5
    max_number_of_iterations = 200
    nproc = 1
    target = "auto"
    scattering_table = n_gaussian
    random_seed = 1
    place_ions = False
    update_ss = off
    bulk_solvent_and_scale = True
    real_space_refinement = local
  }
  refine {
    strategy = *individual_sites *individual_sites_real_space *group_adp
    sites.individual = all
    adp {
      group_adp_refinement_mode = one_adp_group_per_residue
      group = all
    }
  }
  target_weights {
    optimize_xyz_weight = False
    optimize_adp_weight = False
    wxc_scale = 0.1
    wxu_scale = 1.0
  }
  pdb_interpretation {
    ncs_search.enabled = False
    sort_atoms = False
  }
  output.write_final_geo_file = True
}
"""


def restraint_text(design, pairs):
    from restraints.phenix import PairResidue

    from .pre_mr_parts import _required_atoms
    from .pre_mr_whole_regularize import _stacks
    from .register_refinement_policy import _text

    def name(site):
        return f"{site[0]}:{site[1]}"

    roles = {}
    for (c, i), (_, _, _) in design.slots.items():
        base = design.strands[c][i-1]
        roles[name((c, i))] = PairResidue(c, str(i), {a: a for a in _required_atoms(base, i)}, base)
    by_slot = {slot: site for site, slot in design.slots.items()}
    required = {(by_slot[a, "A", i], by_slot[a, "B", i]) for a in design.axes for i in range(3, 22)}
    if len(pairs) != 57 or set(pairs) != required:
        raise ValueError("Require exactly the 57 physical interior pairs in their original register.")
    interior = [(name(a), name(b)) for a, b in pairs]
    rods = {key: slot[0] for key, slot in design.slots.items()}
    stacks = [(name(a), name(b)) for a, b in _stacks(design.strands, rods)]
    return _text(interior, stacks, roles, set()), interior, stacks


def _policy_job(path, design, text):
    from .cif_explicit_na_policy import _model
    from .cif_na_policy import _requests
    from .register_recovery import _policy

    joins = [((c, i), (c, i+1)) for c, seq in design.strands.items() for i in range(1, len(seq))]
    job = dict(sites=design.strands, joins=joins, crossovers=design.donors,
               mapping=[dict(target_drawing=s, target_linear=s) for s in design.slots])
    atoms = _model(path)[1]
    policy = dict(atom_identities=atoms, compiled_requests=_requests(text, atoms))
    job["forces"], _ = _policy(policy, job, [])
    counts = Counter(row["kind"] for row in job["forces"])
    if counts != {"bond": 148, "angle": 250, "parallelity": 170}:
        raise ValueError(f"Unexpected 899 interior restraints {counts}. Check the installed NARestraints.")
    return job


def _written(pdb, job, work):
    """Check actual labels, end chemistry and P order independently of the printed link count."""
    import gemmi
    import numpy as np

    from .pre_mr_parts import _required_atoms
    from .register_recovery_geometry import measure_bridges, packing

    structure = gemmi.read_structure(str(pdb))
    if (len(structure) != 1 or len(structure[0]) != 7 or structure.find_spacegroup() != work.spacegroup
            or not work.cell.approx(structure.cell, 0.001)):
        raise ValueError("Unexpected written cell, hand or model inventory.")
    sites, keys, coords = {}, [], []
    for chain in structure[0]:
        c = chain.name
        seq = job["sites"][c]
        for i, (base, residue) in enumerate(zip(seq, chain, strict=True), 1):
            atoms = {a.name: a.pos.tolist() for a in residue}
            if (residue.name != "D" + base or residue.seqid.num != i or residue.seqid.icode.strip()
                    or len(atoms) != len(residue) or (c, i) in sites or atoms.keys() != _required_atoms(base, i)
                    or any(a.altloc.strip("\x00 ") or a.element.name != a.name[0] or a.occ != 1.
                           or not math.isfinite(a.b_iso) for a in residue)):
                raise ValueError(f"Changed identity, occupancies or atomic inventory at {c}:{i}.")
            for name, xyz in atoms.items():
                keys.append((c, i, name))
                coords.append(xyz)
            sites[c, i] = atoms
    if not np.isfinite(coords).all():
        raise ValueError("Nonfinite written coordinates.")
    # Named OP1/OP2 in the canonical right-handed Coot DNA template.
    audit = measure_bridges(sites, dict(job, named_order=[dict(edge=edge, sign=-1) for edge in job["joins"]]))
    if audit["phosphate_issues"] or audit["sugar_issues"] or len(audit["joins"]) != 119:
        raise ValueError(f"Review the written phosphates and sugars in {pdb}. "
                         f"{len(audit['phosphate_issues'])} phosphate and {len(audit['sugar_issues'])} sugar issues.")
    from .training_geometry import _contact_review

    mates = packing(structure, keys, np.array(coords))
    review = _contact_review(keys, np.array(coords), job["forces"])
    b = [cra.atom.b_iso for cra in structure[0].all()]
    return dict(links=119, min_O3_P=min(r["O3_P_A"] for r in audit["joins"]),
                max_O3_P=max(r["O3_P_A"] for r in audit["joins"]),
                image_contacts_under_2_2_A=len(mates), nearest=mates[:5], review=review,
                B_range_A2=[min(b), float(np.median(b)), max(b)])


def _cycle(stage, folder, inputs, installation, measured):
    import time

    from .training_session import native

    dry = stage == "preflight"
    run = folder / stage
    run.mkdir()
    for filename, raw in inputs.items():
        (run / filename).write_bytes(raw)
    script = Path(__file__).with_name("_training_native.py").resolve()
    digest = file_sha256(script)
    start = time.monotonic()
    native(run, installation, "phenix.python", [str(script), "check" if dry else "fit"], 300 if dry else 1200)
    evidence = json.loads((run / "calls/result.json").read_bytes())
    if (file_sha256(script) != digest or evidence["status"] != "COMPLETE"
            or not evidence["binding_restored"] or not evidence["output_binding_restored"]
            or evidence["dry_run"] != dry or evidence["macro_cycles"] != (0 if dry else 5)
            or any((run / name).read_bytes() != raw for name, raw in inputs.items())):
        raise ValueError(f"Incomplete or changed native {stage} job. Inspect {run}.")
    rows = json.loads((run / "observed.json").read_bytes())
    obs_scale = _observation_scale(rows, measured, dry)
    return dict(worker=digest, observation_scale=obs_scale, seconds=time.monotonic() - start, cycles=evidence["macro_cycles"],
                graph=json.loads((run / "graph.json").read_bytes()))


def _observation_scale(rows, measured, dry):
    """Require signed membership, original work and one scale for both F and sigma."""
    import numpy as np

    expected = {tuple(map(int, row[:3])): (float(row[3]), float(row[4])) for row in measured.array}
    if len(expected) != 2228 or len(rows) != len(expected) or any(r[-1] is not False for r in rows):
        raise ValueError("Expected all 2,228 work rows and no test rows.")
    actual = {tuple(hkl): (f, s) for *hkl, f, s, _ in rows}
    if actual.keys() != expected.keys():
        raise ValueError("Signed working indices changed.")
    ratios = np.array([actual[key] for key in expected]) / np.array(list(expected.values()))
    scale = 1. if dry else float(np.median(ratios))
    if not (math.isfinite(scale) and scale > 0 and np.allclose(ratios, scale, rtol=1e-12, atol=0)):
        raise ValueError("Native observations and uncertainties must share a single positive scale.")
    return scale


def _result(run, job, measured, pairs, stacks, scales, observation_scale):
    import gemmi
    import numpy as np

    from .refinement_helix_read import _printed_planes
    from .refinement_link_geometry import _model_labels, _printed_rows
    from .topostitch_helix import _aligned_work

    pdb = run / "refined_001.pdb"
    geometry = (run / "refined_001_final.geo").read_text()
    _, labels = _model_labels(pdb)
    printed = _printed_planes(geometry, set(map(frozenset, pairs)), stacks, labels)
    _, bonds = _printed_rows(geometry, labels)
    actual = Counter()
    for ((a, _, u), (b, _, v)), origin, _, image in bonds:
        if image or origin not in ("covalent geometry", "User supplied"):
            raise ValueError("Unexpected crystal bond or bond origin in the final geometry.")
        if origin == "covalent geometry":
            actual[frozenset(((a, u), (b, v)))] += 1
    intended = Counter(frozenset(((f"{a}:{i}", "O3'"), (f"{b}:{j}", "P")))
                       for (a, i), (b, j) in job["joins"])
    if actual != intended:
        raise ValueError("The printed geometry does not contain exactly the 119 intended links.")
    factors = gemmi.read_mtz_file(str(run / "refined_001_f_model.mtz"))
    maps = gemmi.read_mtz_file(str(run / "refined_001.mtz"))
    if any(t.spacegroup != measured.spacegroup or not measured.cell.approx(t.cell, .001)
           for t in (factors, maps)):
        raise ValueError("The native maps or factors changed the experimental frame.")
    rounding = {}
    h, fo, model, mult, _, _ = _aligned_work(
        measured, factors, maps, release_audit=rounding, native_k1=scales["k1"])
    # Use the reported amplitude pair for R. The replay above checks the
    # independent complex sum plus mask, without fitting another scale.
    residual = rounding["printed_Rwork"]
    replay = float(np.abs(mult * np.abs(model) - fo).sum() / fo.sum())
    if (not math.isclose(residual, scales["work"], abs_tol=1e-6)
            or abs(residual-replay) > 1e-6
            or not math.isclose(sum(factors.column_with_label("FOBS").array.astype(float)) / fo.sum(),
                                observation_scale, rel_tol=1e-6)):
        raise ValueError("Native work residual or observed scale disagrees with the written factors.")
    return dict(written=_written(pdb, job, measured), printed=printed, work=len(h),
                Rwork=residual, rounding=rounding, native_scales=scales)


def _short_warning(review):
    closest = review["closest"]
    if closest is None:
        return ""
    a, b = (f"{chain}{residue} {atom}" for chain, residue, atom in closest["atoms"])
    return f"Review the clash between {a} and {b} ({closest['distance_A']:.3f} Å). "


def fit(model, place, folder, pairs, installation):
    import gemmi
    from importlib.metadata import version

    _, design, _ = read_plan(place)
    text, interior, stacks = restraint_text(design, pairs)
    job = _policy_job(model, design, text)
    measured = gemmi.read_mtz_file(str(place / "work.mtz"))
    if measured.spacegroup.number != 170 or measured.nreflections != 2228:
        raise ValueError("Require the original P 65 training work set.")
    before = _written(model, job, measured)
    # Reset the displacement scale alone. The benchmark value was determined
    # on these working data. Never initialize it from a solved model.
    structure = gemmi.read_structure(str(model))
    for cra in structure[0].all():
        if cra.atom.aniso.nonzero():
            raise ValueError("Expect a repaired isotropic model before the training fit.")
        cra.atom.b_iso = 36.93
    inputs = {"work.mtz": (place / "work.mtz").read_bytes(),
              "start.pdb": structure.make_pdb_string().encode("ascii"),
              "inside.phil": text.encode("ascii"), "cycle.phil": CYCLES.encode("ascii"),
              "job.json": json.dumps(job, allow_nan=False, sort_keys=True).encode()}
    dry = _cycle("preflight", folder, inputs, installation, measured)
    live = _cycle("cycles", folder, inputs, installation, measured)
    if live["worker"] != dry["worker"]:
        raise ValueError("The native launch code changed after preflight.")
    scales = json.loads((folder / "cycles/scales.json").read_bytes())
    final = _result(folder / "cycles", job, measured, interior, stacks, scales, live["observation_scale"])
    outliers = live["graph"]["covalent"]
    written = final["written"]
    review = written["review"]
    summary = (f"Rwork {final['Rwork']:.4f} on {final['work']} work reflections. 119 links. "
               f"Over four widths: {outliers['bond']['abs_z_gt4']} bonds, "
               f"{outliers['angle']['abs_z_gt4']} angles. "
               f"{len(review['beyond_four_widths'])} pair distances over four widths. "
               f"Under 2.2 Å: {review['nonadjacent_lt_2_2_A']} nonadjacent, "
               f"{written['image_contacts_under_2_2_A']} directed crystal-image contacts. "
               f"{_short_warning(review)}"
               f"Median B {written['B_range_A2'][1]:.1f} Å². "
               "Review phosphates, register and ends in fit/cycles/refined_001.pdb. No adoption.")
    return dict(summary=summary, start=before, preflight=dry, refinement=live,
                phenix=installation.version, narestraints=version("NARestraints"), **final)
