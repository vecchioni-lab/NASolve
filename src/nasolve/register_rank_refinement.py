"""One connected, physically unchanged PostMR writer through drawing-aware refinement."""
from __future__ import annotations

import math
from pathlib import Path
import shutil

from .cif_explicit_na_policy import compile_explicit_na_policy
from .curated_ligands import ligand_source
from .model_assessment import file_sha256
from .register_diffraction_data import _columns, _indices, observations
from .register_recovery import _member, _read, _save, prepare
from .register_refinement import METHOD, _job
from .register_refinement_policy import _artifact, _pdb_for_atom_roles, relationships
from .run_context import dataset_directory, resolve_artifact_path


def _file(value, run, expected, within):
    path = resolve_artifact_path(value, run)
    if not path or not path.is_relative_to(within) or file_sha256(path) != expected:
        raise ValueError("A checksum-bound PostMR input or writer is missing or changed")
    return path


def _atoms(path, number=None):
    import gemmi
    from .nick_catcher import _alt, _name, _read_model
    structure, model = _read_model(path, number, gemmi)
    rows = {}
    for chain in model:
        for res in chain:
            for atom in res:
                key = (chain.name, res.seqid.num, res.seqid.icode.strip(), res.name, _name(atom), _alt(atom))
                if key in rows:
                    raise ValueError("Ambiguous atom identity on the PostMR rank")
                rows[key] = (atom.element.name, atom.occ, tuple(atom.pos.tolist()), atom.b_iso,
                             tuple(atom.aniso.elements_voigt()))
    return structure, rows


def _verify_coordinates(parent, post, seed_path, number, mapping):
    placed_structure, raw = _atoms(parent, number)
    postmr_structure, prepared = _atoms(post)
    seed_structure, seed = _atoms(seed_path)
    group = placed_structure.find_spacegroup()
    for structure in (postmr_structure, seed_structure):
        crystal_group = structure.find_spacegroup()
        if (not group or not crystal_group or crystal_group.operations() != group.operations()
                or not structure.cell.is_similar(placed_structure.cell, 1e-4, .02)):
            raise ValueError("PostMR and the unchanged constructor must preserve the placed crystal frame")
    if raw != prepared:
        raise ValueError("PostMR must preserve the complete placed coordinates, scattering and crystal frame")
    physical = {tuple(s["source_model"]): tuple(s["target_linear"]) for s in mapping}
    if len(raw) != len(seed) or len(physical) != len(mapping):
        raise ValueError("A complete bijective unchanged atom register is required")
    for (chain, n, code, base, name, alt), data in raw.items():
        target = physical.get((chain, n, code))
        mapped = seed.get((*target, "", base, name, "")) if target else None
        if (not mapped or alt or data[:2] != mapped[:2] or mapped[1] != 1.0 or mapped[3] != 40.0
                or any(mapped[4]) or max(abs(x - y) for x, y in zip(mapped[2], data[2])) > .00051):
            raise ValueError("The constructor must preserve each placed atom apart from the B40 reset and numbering")
    return len(raw)


def _postmr(path, source_sha):
    if path.name != "report.json" or path.parent.name != "PostMR":
        raise ValueError("Supply the ordinary PostMR/report.json for the selected rank")
    run = path.parent.parent
    full = _read(run / "report.json")
    post = _read(path)
    if post.get("status") != "POSTMR_READY" or full.get("postmr") != post:
        raise ValueError("Require the run's accepted PostMR writer and matching parent report")
    phaser = full["execution"]["phaser"]
    if post["input_sha256"] != source_sha or phaser["solution_pdb_sha256"] != source_sha:
        raise ValueError("The constructor and PostMR refer to different placed parents")
    _file(phaser["solution_pdb"], run, source_sha, run)
    prepared = _file(post["prepared_model"], run, post["prepared_sha256"], run)
    narestraints = post.get("narestraints") or {}
    ref = narestraints.get("compiler_receipt")
    guessed = None
    if ref:
        guessed = _read(_file(ref, run, ref["sha256"], run))
    return run, full, post, prepared, guessed


def _measured_rows(mtz, names, types):
    columns = _columns(mtz, names, types)
    return dict(zip(_indices(mtz), zip(*columns, strict=True), strict=True))


def _measurement_proof(run, report, original, meta, processing):
    from .pre_mr_handoff import _received_record, received_selection
    if not report["execution"]["phaser"].get("imported_placement"):
        received = report["inputs"]
        measured = _file(received["reflections"], run, received["reflections_sha256"], dataset_directory(run))
        return _direct_intensities(measured, original, meta)
    transfer = _received_record(report, run)
    promised = transfer["original_observations"]
    measured = _file(promised, run, promised["sha256"], dataset_directory(run))
    original_flags = received_selection(report, run, measured)
    if (original_flags.flag_label, original_flags.test_value) != (meta["free_label"], meta["test_value"]):
        raise ValueError("Declared Free column or test value differs from the work-only search")
    full = Path(processing).resolve() if processing else measured
    f_names = (original_flags.amplitude, original_flags.sigma, original_flags.flag_label)
    return _verify_products(measured, full, f_names, original, meta)


def _direct_intensities(measured, original, meta):
    """An ordinary AutoMR dataset can already contain the original mean I and flags."""
    import gemmi
    table = gemmi.read_mtz_file(str(measured))
    group = gemmi.SpaceGroup(meta["space_group"])
    if (not table.spacegroup or table.spacegroup.point_group_hm() != group.point_group_hm()
            or not gemmi.UnitCell(*meta["cell"]).is_similar(table.cell, 1e-4, .02)):
        raise ValueError("Accepted AutoMR observation frame differs from the proposed intensities")
    measured_rows = _measured_rows(table, [*meta["labels"], meta["free_label"]], "JQI")
    active = {h: row for h, row in measured_rows.items() if all(math.isfinite(x) for x in row)
              and row[1] > 0 and not group.operations().is_systematically_absent(h)}
    if active != original:
        raise ValueError("Signed original intensities or flags differ from the accepted AutoMR dataset")
    return {"received_intensities": file_sha256(measured), "processing_group": table.spacegroup.xhm(),
            "signed_original_rows": len(original), "original_I_and_flags_verified": True,
            "search_work_subset": "An independent working-only search receipt is unavailable for this ordinary rank."}


def _verify_products(measured, full, f_names, original, meta):
    import gemmi
    ref, source = [gemmi.read_mtz_file(str(p)) for p in (measured, full)]
    group = gemmi.SpaceGroup(meta["space_group"])
    cell = gemmi.UnitCell(*meta["cell"])
    if (not ref.spacegroup or ref.spacegroup.operations() != group.operations()
            or not source.spacegroup or source.spacegroup.point_group_hm() != group.point_group_hm()
            or any(not cell.is_similar(m.cell, 1e-4, .02) for m in (ref, source))):
        raise ValueError("Original F, I and processing file must share the indexed crystal frame")
    amplitudes = _measured_rows(ref, f_names, "FQI")
    active = {h: row for h, row in amplitudes.items() if all(math.isfinite(x) for x in row)
              and row[0] >= 0 and row[1] > 0 and not group.operations().is_systematically_absent(h)}
    if active.keys() != original.keys():
        raise ValueError("Original intensities and the received measured F have different signed support")
    source_amplitudes = _measured_rows(source, f_names, "FQI")
    try:
        source_intensities = _measured_rows(source, [*meta["labels"], meta["free_label"]], "JQI")
    except ValueError as exc:
        raise ValueError("Supply --processing-mtz containing the original signed F/SIGF, I/SIGI and flags") from exc
    if any(source_amplitudes.get(h) != active[h] or source_intensities.get(h) != row or active[h][2] != row[2]
           for h, row in original.items()):
        raise ValueError("Signed I, F, sigmas or original flag bins differ from the common processing file")
    return {"received_amplitudes": file_sha256(measured), "common_processing": file_sha256(full),
            "processing_group": source.spacegroup.xhm(), "signed_original_rows": len(original),
            "received_F_labels": list(f_names), "original_I_and_flags_verified": True}


def prepare_rank(construction, postmr, data, *, labels, free_label, test_value, out,
                 ready_set=None, data_root=None, processing=None):
    construction, postmr, data, out = [Path(x).resolve() for x in (construction, postmr, data, out)]
    if out.exists():
        raise ValueError("Choose a new rank preparation directory")
    job = prepare(construction, unchanged_rank=True)
    rec = _read(construction)
    source = _artifact(construction.parent, rec, "model")
    seed = _read(_artifact(construction.parent, rec, "seed_receipt"))
    seed_path = job["input_model"]
    run, parent, post, prepared, guessed = _postmr(postmr, job["source_model_sha256"])
    n_atoms = _verify_coordinates(source, prepared, seed_path, rec["source_model_number"], seed["sites"])
    meta, original = observations(data, labels, free_label, test_value, model=seed_path)
    proof = _measurement_proof(run, parent, original, meta, processing)
    pairs, stacks = relationships(construction, rec)
    linear = {tuple(s["target_drawing"]): tuple(s["target_linear"]) for s in seed["sites"]}
    drawing = {v: k for k, v in linear.items()}

    def site(address):
        c, n = linear[address]
        return f"{c}:{n}"

    declarations = []
    for a, b in pairs:
        components = ["D" + job["sites"][c][n - 1] for c, n in (linear[a], linear[b])]
        declarations.append({"sites": [site(a), site(b)], "components": components, "scope": "requested"})
    ordered_stacks = [(site(a), site(b)) for a, b in stacks]
    sources = {code: ligand_source(code, data_root, ready_set_executable=ready_set).path.resolve()
               for code in {"D" + base for seq in job["sites"].values() for base in seq}}
    role = out / "rank"
    role.mkdir(parents=True)
    model = role / ("model" + seed_path.suffix.lower())
    shutil.copyfile(seed_path, model)
    policy = compile_explicit_na_policy(_pdb_for_atom_roles(model, out / "atom-role-view"), declarations,
                                        ordered_stacks, sources, out / "compiled")
    shutil.copyfile(out / "compiled/explicit_na_policy.phil", role / "forces.phil")
    # The checked-force reader consumes drawing addresses. Keep native compiler
    # labels intact while placing the underlying identity on its physical site.
    atoms = []
    for atom in policy["atom_identities"]:
        ident = atom["identity"]
        c, n = drawing[ident["chain_id"], int(ident["resseq"])]
        atoms.append(dict(atom, identity=dict(ident, chain_id=c, resseq=str(n))))
    full = {"atom_identities": atoms, "compiled_requests": policy["compiled_requests"]}
    _save(role / "job.json", _job(seed, full, [], model.name))
    shutil.copyfile(METHOD, out / "method.phil")
    shutil.copyfile(data, out / "observations.mtz")
    before = None
    if guessed:
        before = {"pairs": [row["sites"] for row in guessed["pairs"]], "stacks": guessed["stacks"]}
    (out / "restraints").mkdir()
    _save(out / "restraints/restraints.json", {
        "schema": "nasolve.register-rank-policy/1", "postmr_sha256": file_sha256(postmr),
        "postmr_model_sha256": post["prepared_sha256"], "original_postmr_policy": before,
        "drawing_pairs": declarations, "drawing_stacks": ordered_stacks, "counted_forces": policy["request_counts"],
        "compiler_sha256": file_sha256(out / "compiled/explicit_na_policy.json"), "unchanged_placed_atoms": n_atoms,
        "source_centre_start": rec["source_centre_start"], "measurements": proof})
    paths = ["method.phil", "observations.mtz", "restraints/restraints.json",
             "rank/" + model.name, "rank/forces.phil", "rank/job.json"]
    files = {name: file_sha256(out / name) for name in paths}
    if files["observations.mtz"] != meta["sha256"] or files["rank/" + model.name] != job["seed_model_sha256"]:
        raise ValueError("Input changed during rank preparation")
    packet = {"schema": "nasolve.register-rank-diffraction/1", "status": "PREPARED_FOR_RANK_FOUR_CYCLE",
              "construction_sha256": file_sha256(construction), "source_model_sha256": job["source_model_sha256"],
              "postmr_sha256": file_sha256(postmr), "seed_model_sha256": job["seed_model_sha256"],
              "roles": {"rank": model.name}, "drawn_pair_count": len(pairs), "retained_pair_count": len(pairs),
              "stacks": len(stacks), "observations": meta, "files": files}
    _save(out / "packet.json", packet)
    return packet
