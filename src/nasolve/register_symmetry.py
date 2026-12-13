"""Compare possible rigid-body rotations with the reported MTZ space-group setting."""
from __future__ import annotations

import gzip
import math
from pathlib import Path
import sys

from .model_assessment import file_sha256


def _vector(values, name):
    if values is None or len(values) != 3 or not all(math.isfinite(v) for v in values):
        raise ValueError(f"Supply three finite values for the {name}")
    return list(values)


def _header_operations(path, header, gemmi):
    """The Gemmi Python group is resolved by name. Verify its actual MTZ SYMM records."""
    with path.open("rb") as raw:
        compressed = raw.read(2) == b"\x1f\x8b"
    opener = gzip.open if compressed else open
    with opener(path, "rb") as data:
        start = data.read(20)
        if len(start) != 20 or start[:4] != b"MTZ ":
            raise ValueError("Invalid MTZ header for lattice operations")
        endian = {1: "big", 4: "little"}.get(start[9] >> 4, sys.byteorder)
        word = int.from_bytes(start[4:8], endian, signed=True)
        if word == -1:  # large MTZ header pointer
            word = int.from_bytes(start[12:20], endian, signed=True)
        if word < 21:
            raise ValueError("Invalid MTZ header position")
        data.seek(4 * (word - 1))
        operations = []
        for record in iter(lambda: data.read(80), b""):
            fields = record.split(None, 1)
            if fields and fields[0].upper() == b"END":
                break
            if len(fields) == 2 and fields[0].upper() == b"SYMM":
                operations.append(gemmi.Op(fields[1].decode("ascii").strip()).wrap())
    expected = {op.triplet() for op in header.spacegroup.operations()}
    actual = {op.triplet() for op in operations}
    if len(operations) != header.nsymop or len(actual) != header.nsymop or actual != expected:
        raise ValueError("MTZ SYMM records do not match its named space-group setting")
    return operations


def whole_body_decisions(mtz_path=None, normal_fractional=None, pivot_fractional=None):
    """A space-group test is conditional on the given normal and pivot. It never ranks a pose."""
    result = {"in_plane_turn": {"description": "Rigid ±120° about the triangle normal with all labels attached",
                                "requires_pose_evaluation": True},
              "opposite_face": {"description": "Rigid 180° about an axis in the triangle plane with all labels attached",
                                "requires_pose_evaluation": True}}
    if mtz_path is None:
        if normal_fractional is not None or pivot_fractional is not None:
            raise ValueError("Supply the lattice MTZ for a fractional normal or pivot")
        return result

    import gemmi
    normal = _vector(normal_fractional, "direct fractional normal")
    pivot = _vector(pivot_fractional, "fractional pivot") if pivot_fractional is not None else None
    path = Path(mtz_path)
    digest = file_sha256(path)
    header = gemmi.read_mtz_file(str(path), with_data=False)
    cell, group = header.cell, header.spacegroup
    if group is None or not cell.is_crystal() or not cell.is_compatible_with_spacegroup(group):
        raise ValueError("The lattice MTZ needs a recognized setting and a compatible experimental unit cell")
    if group.ccp4 != header.spacegroup_number:
        raise ValueError("The MTZ space-group name and number disagree")
    ops = _header_operations(path, header, gemmi)
    v = cell.orthogonalize(gemmi.Fractional(*normal))
    if not v.length() or not math.isfinite(v.length()):
        raise ValueError("A nonzero finite direct fractional normal is required")
    for key in result:
        result[key]["operators_in_setting"] = []
    for op in ops:
        if op.det_rot() <= 0 or op.rot_type() not in (2, 3):
            continue
        origin = op.apply_to_xyz((0, 0, 0))
        rotated = [q - t for q, t in zip(op.apply_to_xyz(normal), origin)]
        w = cell.orthogonalize(gemmi.Fractional(*rotated))
        if op.rot_type() == 3 and (w - v).length() <= 1e-8 * v.length():
            key = "in_plane_turn"
        elif op.rot_type() == 2 and (w + v).length() <= 1e-8 * v.length():
            key = "opposite_face"
        else:
            continue
        row = {"operation": op.triplet(), "fixes_pivot_modulo_integer_cell": None}
        if pivot is not None:
            delta = [m - p for m, p in zip(op.apply_to_xyz(pivot), pivot)]
            row["image_shift_fractional"] = delta
            row["fixes_pivot_modulo_integer_cell"] = all(abs(d - round(d)) <= 1e-8 for d in delta)
        result[key]["operators_in_setting"].append(row)
    if file_sha256(path) != digest:
        raise ValueError("The lattice MTZ changed during header inspection")
    result["lattice"] = {"file": path.name, "sha256": digest, "header_space_group": header.spacegroup_name,
                         "setting": group.xhm(), "setting_basis": group.basisop.triplet(),
                         "operator_source": "MTZ_SYMM_verified_against_setting", "cell": list(cell.parameters),
                         "normal_fractional": normal, "pivot_fractional": pivot, "reflection_values_used": False}
    return result
