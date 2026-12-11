"""Select a paired interval from a drawn duplex without changing its physical ends."""
from __future__ import annotations

from hashlib import sha256
import math

from .pre_mr_parts import _layout


def paired_core(source, target, layout, parts, axis_range):
    """Return exact parent atom rows plus a receipt for the selected physical positions."""
    if len(parts["selected"]) != 1:
        raise ValueError("Choose a single physical duplex before selecting its paired core.")
    if (not isinstance(axis_range, (list, tuple)) or len(axis_range) != 2
            or any(type(n) is not int for n in axis_range) or not 1 <= axis_range[0] <= axis_range[1]):
        raise ValueError("Give the paired core's first and last positive positions on its axis strand.")
    first, last = axis_range
    body = parts["selected"][0]
    axis = body["axis"]
    _, plans = _layout(target, layout)
    plan = next(p for p in plans if p["axis"] == axis)
    chosen = {s["slot"] for s in plan["sites"] if s["strand"] == axis and first <= s["position"] <= last}
    sites = [s for s in plan["sites"] if s["slot"] in chosen]
    if len(chosen) != last-first+1 or len(sites) != 2*len(chosen):
        raise ValueError("Every physical axis position in a paired core must have its drawn partner.")
    selected = {(body["chain_ids"][s["strand"]], s["position"]) for s in sites}
    raw = source.read_bytes()
    source_hash = sha256(raw).hexdigest()
    if source_hash != body["model_sha256"]:
        raise ValueError("The complete parent arm no longer matches its construction record.")
    written, previous, lines = set(), None, []
    for row in raw.decode("ascii").splitlines():
        if row[:6] not in {"ATOM  ", "HETATM"}:
            continue
        chain, pos = row[21], int(row[22:26])
        site = chain, pos
        if site not in selected:
            continue
        if previous is not None and site != previous and (chain != previous[0] or pos != previous[1]+1):
            lines.append("TER")
        lines.append(row)
        previous = site
        written.add(site)
    if written != selected:
        raise ValueError("The complete parent body lacks a selected physical residue.")
    coordinates = ("\n".join([*lines, "TER", "END"]) + "\n").encode("ascii")
    return coordinates, {
        "axis": axis, "axis_range": [first, last], "parent_body": body["id"],
        "parent_sha256": source_hash, "model_sha256": sha256(coordinates).hexdigest(),
        "physical_sites": [[s["strand"], s["position"]] for s in sites],
    }


def project_complete_arm(packet, pose):
    """Apply the verified scored-core motion to its parent and check the common atoms after PDB rounding."""
    import numpy as np

    from .pre_mr_pose import heavy_atoms_from_pdb
    from .run_context import resolve_artifact_path

    if "paired_core" not in pose or len(pose["bodies"]) != 1:
        raise ValueError("A whole-arm projection requires a verified placement from --paired-core.")
    if not pose["map_frame"]["same_input_cell"] or not pose["map_frame"]["same_input_setting"]:
        raise ValueError("Resolve the changed crystal frame before projecting the parent arm.")
    core = pose["paired_core"]
    native = pose["model"]
    parent_ref = pose["sources"]["complete-body.pdb"]
    parent = resolve_artifact_path(parent_ref, packet)
    placed = resolve_artifact_path(native, packet)
    if parent is None or placed is None:
        raise ValueError("The complete parent and its scored core must match their saved files.")
    original, submitted = parent.read_bytes(), placed.read_bytes()
    if sha256(original).hexdigest() != core["parent_sha256"] or sha256(submitted).hexdigest() != native["sha256"]:
        raise ValueError("The parent arm or native rank changed during projection.")
    body = pose["bodies"][0]
    rotation, shift = np.asarray(body["rotation"]), np.asarray(body["translation_A"])
    frame = [r for r in submitted.decode("ascii").splitlines() if r.startswith(("CRYST1", "SCALE"))]
    if sum(line.startswith("CRYST1") for line in frame) != 1:
        raise ValueError("The scored core needs a unique written crystal frame.")
    output = ["REMARK Rigid projection of the complete unplaced arm from a Phaser-scored duplex core.", *frame]
    for row in original.decode("ascii").splitlines():
        if row.startswith("TER"):
            output.append(row)
        elif row[:6] in {"ATOM  ", "HETATM"}:
            xyz = np.array([float(row[i:i+8]) for i in (30, 38, 46)])
            fields = "".join(f"{value:8.3f}" for value in rotation @ xyz + shift)
            if len(fields) != 24:
                raise ValueError("A projected coordinate exceeds the PDB representation.")
            output.append(row[:30] + fields + row[54:])
    raw = ("\n".join([*output, "END"]) + "\n").encode("ascii")
    scored, projected = heavy_atoms_from_pdb(submitted), heavy_atoms_from_pdb(raw)
    if not scored.keys() <= projected.keys():
        raise ValueError("Some atoms in the scored core are missing from the projected arm.")
    error = max(math.dist(point, projected[key]) for key, point in scored.items())
    # The first term is observed in the native fit. The second is one new PDB rounding.
    if error > body["max_error_A"] + math.sqrt(3)*.0005 + 1e-7:
        raise ValueError("The projected arm does not reproduce the scored core in its written image.")
    return raw, {
        "coordinate_basis": "rigid_projection_from_scored_core", "model_sha256": sha256(raw).hexdigest(),
        "native_model_sha256": native["sha256"], "parent_sha256": core["parent_sha256"],
        "scored_core_nucleotides": body["nucleotides"],
        "parent_nucleotides": len({key[:4] for key in projected}),
        "common_heavy_atoms": len(scored), "common_max_error_A": error,
    }
