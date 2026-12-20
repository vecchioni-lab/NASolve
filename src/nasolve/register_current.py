"""Replay a saved drawing construction before requesting another absolute assignment."""
from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .register_recovery import _member
from .topostitch_inspect import _unique_object


def _record(path, schema):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or linked {path.name}")
    record = json.loads(path.read_bytes(), object_pairs_hook=_unique_object)
    if not isinstance(record, dict) or record.get("schema") != schema:
        raise ValueError(f"Expected {schema} at {path}")
    return record


def _case(root):
    doctor = root / "doctor.json"
    construction = root / "construction.json"
    report = None
    if doctor.exists() or doctor.is_symlink():
        if construction.exists() or construction.is_symlink():
            raise ValueError("Ambiguous folder with both Doctor and construction records")
        report = _record(doctor, "nasolve.register-doctor/1")
        if report.get("construction") != "construction/construction.json":
            raise ValueError("Doctor did not produce a drawing construction. Resolve its finding first.")
        construction = _member(root, report["construction"], report["construction_sha256"])
        if construction != root / report["construction"]:
            raise ValueError("Linked Doctor construction")
    elif not construction.is_file():
        raise ValueError("Use --current in a construction or Doctor folder, or give MODEL DESIGN TARGET")
    record = _record(construction, "nasolve.drawn-register-construction/1")
    base = construction.parent
    for path, digest in record["files"].items():
        if _member(base, path, digest) != base / path:
            raise ValueError(f"Linked construction member {path}")
    for role, ref in record["artifacts"].items():
        if not isinstance(ref.get("sha256"), str) or ref["path"] not in record["files"]:
            raise ValueError(f"Unlisted construction reference for {role}")
        if record["files"].get(ref["path"]) != ref["sha256"]:
            raise ValueError(f"Construction reference changed for {role}")
    if report:
        inputs = report["inputs"]
        saved = record["artifacts"]
        if (record["rod_shift"] != 0 or report["parent"] != inputs["model"]
                or any(report["design"][key] != record[key] for key in ("axes", "centre"))
                or any(report[key] != record[key] for key in ("source_centre_start", "target_centre_start"))):
            raise ValueError("Doctor and construction disagree on the parent or register")
        for role in ("model", "design", "target", "layout_order"):
            if role == "layout_order" and role not in inputs and role not in saved:
                continue
            ref = inputs[role]
            path = _member(root, ref["path"], ref["sha256"])
            if path != root / ref["path"] or ref != saved[role]:
                raise ValueError(f"Doctor and construction disagree on {role}")
    return base, record


def _inputs(base, record):
    files = record["artifacts"]
    paths = {key: base / files[key]["path"] for key in ("model", "design", "target")}
    if "layout_order" in files:
        paths["layout_order"] = base / files["layout_order"]["path"]
    return paths


def rotate_current(directory, angle, out):
    """Hold the original observed track, chain binding, target order and cut fixed."""
    from .drawn_register_constructor import construct_register

    root = directory.resolve(strict=True)
    if root.name == "construction" and (root.parent / "doctor.json").is_file():
        root = root.parent
    out = out if out is not None else root.with_name(f"{root.name}-{angle}")
    if out.exists() or out.is_symlink() or out.resolve().is_relative_to(root):
        raise ValueError("Choose a new output folder outside the source case")
    try:
        base, record = _case(root)
        options = dict(axes=record["axes"], centre=record["centre"],
                       chain_map=record["supplied_chain_assignments"],
                       source_starts=record["declared_source_starts"],
                       target_starts=record["declared_target_starts"],
                       accepted=record["accepted_issue_options"], model_number=record["source_model_number"])
        with TemporaryDirectory(prefix="nasolve-register-") as temp:
            replay = Path(temp) / "replay"
            old = construct_register(**_inputs(base, record), **options, rod_shift=record["rod_shift"], out=replay)
            if old != record:
                raise ValueError("Saved register did not reproduce from its original model, drawing and order")
            # Take the verified source snapshot again, never the rotated coordinate seed.
            verified = _inputs(replay, old)
            design = json.loads(verified["design"].read_bytes(), object_pairs_hook=_unique_object)
            physical = design.get("schema") == "nasolve.duplex-layout/1"
            result = construct_register(**verified, **options, rod_shift=angle // 120, out=out)
    except (KeyError, TypeError, AttributeError, IndexError) as exc:
        raise ValueError("Incomplete saved register construction") from exc
    return result, out, "the physical layout order" if physical else "the drawing"
