"""Express a checkpoint's molecular shape in the coordinate frame of its original MR search body."""
from hashlib import sha256
import json
import math
from pathlib import Path

from .checkpoints import inherited_paths, read_registry, resolve_checkpoint
from .pre_mr_handoff import _received_record, received_selection
from .pre_mr_pose import heavy_atoms_from_pdb, report_bytes, write_new_outputs
from .run_context import resolve_artifact_path
from .topostitch_periodic import crystal_from_pdb_bytes


def _same_frame(native, current):
    gemmi, first, group = crystal_from_pdb_bytes(native)
    _, second, other = crystal_from_pdb_bytes(current)
    if first.parameters != second.parameters or gemmi.find_spacegroup_by_name(group).xhm() != gemmi.find_spacegroup_by_name(other).xhm():
        raise ValueError("The checkpoint must use the original placed model's crystal cell and setting.")


def _atom_key(row):
    return (row[21].strip(), int(row[22:26]), row[26].strip(), row[17:20].strip(),
            row[12:16].strip(), row[16].strip())


def _unplace(template, native, current, body):
    import numpy as np

    _same_frame(native, current)
    source, rank, shape = (heavy_atoms_from_pdb(data) for data in (template, native, current))
    if source.keys() != rank.keys() or source.keys() != shape.keys():
        raise ValueError("The checkpoint, native rank and search body must retain the same labelled heavy atoms.")
    rotation = np.asarray(body["rotation"], dtype=float)
    shift = np.asarray(body["translation_A"], dtype=float)
    if (rotation.shape != (3, 3) or shift.shape != (3,) or not np.isfinite(shift).all()
            or not np.allclose(rotation.T @ rotation, np.eye(3), atol=1e-9, rtol=0)
            or not math.isclose(np.linalg.det(rotation), 1.0, abs_tol=1e-9)):
        raise ValueError("The recorded single-body placement needs a finite proper rotation and translation.")
    old_sites = np.array(list(source.values())) @ rotation.T + shift
    error = float(np.linalg.norm(old_sites - [rank[key] for key in source], axis=1).max())
    if (body["matched_heavy_atoms"] != len(source) or error > 0.002
            or not math.isclose(error, body["max_error_A"], abs_tol=1e-7)):
        raise ValueError("The archived transformation no longer reproduces the written native rank.")

    # Match by identity. Native refinement can reorder atoms and add hydrogens.
    positions = {}
    for row in current.decode("ascii").splitlines():
        if row[:6] in ("ATOM  ", "HETATM"):
            key = _atom_key(row)
            if key in positions:
                raise ValueError("The checkpoint contains duplicate atom labels.")
            positions[key] = np.array([float(row[i:i+8]) for i in (30, 38, 46)])

    output = []
    max_roundtrip = 0.0
    for row in template.decode("ascii").splitlines():
        if row.startswith(("TER", "ANISOU")):
            output.append(row)
        elif row[:6] in ("ATOM  ", "HETATM"):
            key = _atom_key(row)
            if key not in positions:
                raise ValueError(f"The checkpoint is missing a named original search atom: {key}.")
            point = positions[key]
            xyz = (point - shift) @ rotation
            fields = "".join(f"{component:8.3f}" for component in xyz)
            if len(fields) != 24 or not np.isfinite(xyz).all():
                raise ValueError("A recovered coordinate exceeds the PDB representation.")
            printed = [float(fields[i:i+8]) for i in (0, 8, 16)]
            max_roundtrip = max(max_roundtrip, math.dist(rotation @ printed + shift, point))
            output.append(row[:30] + fields + row[54:])
    if max_roundtrip > math.sqrt(3) * .0005 + 1e-7:
        raise ValueError("The written search body fails its round trip to the checkpoint.")
    return ("\n".join([*output, "END"]) + "\n").encode("ascii"), max_roundtrip


def export_search_shape(run_directory: Path, checkpoint: str, output: Path):
    """Prepare an unplaced search body while preserving the original native rank and checkpoint."""
    run, registry = read_registry(run_directory)
    if output.resolve().is_relative_to(run) or output.exists() or output.is_symlink():
        raise ValueError("Choose a new shape directory outside the numbered run.")
    item = resolve_checkpoint(registry, checkpoint)
    paths = inherited_paths(item, run)
    run_report = json.loads((run / "report.json").read_bytes())
    receipt = _received_record(run_report, run)
    received_selection(run_report, run, paths["observations"])
    pose = receipt["pose"]
    if len(pose["bodies"]) != 1 or pose["unplaced_bodies"]:
        raise ValueError("A search-shape export needs a single completely placed body.")
    body = pose["bodies"][0]
    phaser = run_report["execution"]["phaser"]
    placed_file = resolve_artifact_path(phaser["solution_pdb"], run)
    if placed_file is None:
        raise ValueError("The original numbered placement is missing or changed.")
    template = (run / "Model/input_model.pdb").read_bytes()
    native = placed_file.read_bytes()
    current = paths["model"].read_bytes()
    if (sha256(template).hexdigest() != body["model"]["sha256"]
            or sha256(native).hexdigest() != pose["model"]["sha256"]
            or sha256(current).hexdigest() != item["model"]["sha256"]):
        raise ValueError("The search body, placed model or checkpoint differs from its recorded contents.")
    raw, rounding = _unplace(template, native, current, body)
    record = {"schema": "nasolve.pre-mr-search-shape/1", "model": "model.pdb", "model_sha256": sha256(raw).hexdigest(),
              "checkpoint": {"id": item["id"], "parent": item["parent"], "model_sha256": item["model"]["sha256"]},
              "handoff_sha256": phaser["imported_placement"]["sha256"], "rank": pose["rank"], "search_run": pose["run"],
              "ranked_result_sha256": pose["result"]["sha256"], "original_body_sha256": body["model"]["sha256"],
              "placed_model_sha256": pose["model"]["sha256"], "target_sequences_sha256": pose["target"]["sha256"],
              "work_selection": receipt["work_selection"], "heavy_atoms": body["matched_heavy_atoms"],
              "source_to_placed_rotation": body["rotation"], "source_to_placed_translation_A": body["translation_A"],
              "roundtrip_max_A": rounding, "scattering_fields": "original search body", "new_placement": None}
    output.mkdir()
    try:
        write_new_outputs([(output / "model.pdb", raw), (output / "shape.json", report_bytes(record))])
    except BaseException:
        if not any(output.iterdir()):
            output.rmdir()
        raise
    return record

