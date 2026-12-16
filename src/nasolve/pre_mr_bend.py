"""Apply a specified bend to an unplaced paired search arm in its own drawing frame."""
from hashlib import sha256
import math

from .pre_mr_pose import report_bytes, write_new_outputs
from .topostitch_transport import CoordinateMask, _rotation


def _angles(slots, windows, turn):
    import numpy as np

    if not isinstance(windows, (list, tuple)):
        raise ValueError("Supply paired-slot intervals as first and last drawing slots.")
    intervals = []
    for window in windows:
        if (not isinstance(window, (list, tuple)) or len(window) != 2
                or any(type(v) is not int for v in window)):
            raise ValueError("Each bend window needs two integer drawing slots.")
        first, last = window
        if not slots[0] <= first < last <= slots[-1]:
            raise ValueError("A bend window must span at least one step inside the paired region.")
        intervals.append((first, last))
    intervals.sort()
    if any(left[1] > right[0] for left, right in zip(intervals, intervals[1:])):
        raise ValueError("Bend windows must not share any pair steps.")
    if not intervals:
        angles = np.linspace(0., turn, len(slots))
    else:
        steps = np.zeros(len(slots) - 1)
        for first, last in intervals:
            steps[first - slots[0]:last - slots[0]] = turn / len(intervals) / (last - first)
        angles = np.r_[0., np.cumsum(steps)]
    if np.any(np.abs(np.diff(angles)) >= 180.):
        raise ValueError("An adjacent step must stay below a half-turn to define its mid-step rotation.")
    return angles, [list(window) for window in intervals]


def _unit(vector, name):
    import numpy as np

    norm = np.linalg.norm(vector)
    if norm < 1e-10 or not np.isfinite(norm):
        raise ValueError(f"The source coordinates do not define the {name}.")
    return vector / norm


def bend_pairs(representatives, model_pairs, source, *, turn_degrees, azimuth_degrees, max_shift_A, windows, anchor_slot):
    """Move one checked duplex, with a rigid transform shared by each complete pair."""
    if not all(type(v) in (float, int) and math.isfinite(v) for v in (turn_degrees, azimuth_degrees, max_shift_A)):
        raise ValueError("Bend, azimuth and movement allowance must be finite numbers.")

    def proposal(slots, pairs, lookup, origins):
        import numpy as np

        anchor = slots[len(slots) // 2] if anchor_slot is None else anchor_slot
        if type(anchor) is not int or anchor not in pairs:
            raise ValueError("The held anchor must be a paired drawing slot.")
        angles, intervals = _angles(slots, windows, turn_degrees)
        a, b = pairs[anchor]
        axis = _unit(origins[-1] - origins[0], "paired end-to-end direction")
        across = lookup[b, "C1'"] - lookup[a, "C1'"]
        transverse = _unit(across - (across @ axis) * axis, "transverse direction at the held pair")
        phi = math.radians(azimuth_degrees % 360.)
        bend_axis = math.cos(phi) * transverse + math.sin(phi) * np.cross(axis, transverse)
        rotations = np.array([_rotation(tuple(bend_axis * angle), 1.) for angle in angles])
        mids = [_rotation(tuple(bend_axis * (0.5 * (a+b))), 1.) for a, b in zip(angles, angles[1:])]
        params = {"turn_degrees": float(turn_degrees), "azimuth_degrees": float(azimuth_degrees),
                  "windows": intervals, "anchor_slot": anchor, "max_shift_A": float(max_shift_A)}
        return params, rotations, mids

    return carry_pairs(representatives, model_pairs, source, proposal, max_shift_A, move=bool(turn_degrees))


def carry_pairs(representatives, model_pairs, source, proposal, max_shift_A, *, move=True):
    """Integrate the original midpoint steps and retain the full frame of the held pair."""
    try:
        import numpy as np
    except ImportError as exc:
        raise ValueError("Install NumPy to construct a bent search model.") from exc

    reps = {r["model_site"]: r for r in representatives}
    pairs = {reps[a]["slot"]: (a, b) for a, b in model_pairs}
    slots = sorted(pairs)
    if (len(slots) < 2 or slots != list(range(slots[0], slots[-1] + 1))
            or any(reps[b]["slot"] != k for k, (_, b) in pairs.items())):
        raise ValueError("Require one continuous region of ordered, drawing-defined base pairs.")
    lines = source.splitlines(keepends=True)
    rows = [r for r in lines if r.startswith((b"ATOM  ", b"HETATM"))]
    keys = [(f"{chr(r[21])}:{int(r[22:26])}", r[12:16].strip().decode("ascii")) for r in rows]
    xyz = np.array([[float(r[i:i+8]) for i in (30, 38, 46)] for r in rows])
    lookup = dict(zip(keys, xyz, strict=True))
    if len(lookup) != len(keys) or set(s for s, _ in keys) != reps.keys():
        raise ValueError("The drawing and the search-body atoms disagree.")
    if any((site, "C1'") not in lookup for pair in pairs.values() for site in pair):
        raise ValueError("Each paired residue must supply its sugar C1' position.")
    origins = np.array([(lookup[a, "C1'"] + lookup[b, "C1'"]) * 0.5 for a, b in (pairs[k] for k in slots)])
    params, rotations, mids = proposal(slots, pairs, lookup, origins)
    anchor_slot = params["anchor_slot"]
    moved_origins = origins.copy()
    for j, (step, mid) in enumerate(zip(np.diff(origins, axis=0), mids, strict=True)):
        if np.linalg.norm(step) < 1e-10:
            raise ValueError("Two adjacent pair origins coincide.")
        moved_origins[j+1] = moved_origins[j] + mid @ step
    # A terminal overhang shares its nearest paired slot's complete rigid transform.
    groups = np.clip([reps[s]["slot"] for s, _ in keys], slots[0], slots[-1]) - slots[0]
    anchor = anchor_slot - slots[0]
    moved = xyz.copy()
    if move:
        for j in range(len(slots)):
            if j != anchor:
                mask = groups == j
                carried = (xyz[mask] - origins[j]) @ rotations[j].T + moved_origins[j]
                moved[mask] = (carried - moved_origins[anchor]) @ rotations[anchor] + origins[anchor]
    allowed = CoordinateMask(xyz.tolist(), tuple(map(int, np.flatnonzero(groups != anchor))), max_shift_A)
    allowed.displacements(moved.tolist())
    output = source
    if move:
        coordinates = iter(moved)
        rendered = []
        for row in lines:
            if row.startswith((b"ATOM  ", b"HETATM")):
                fields = "".join(f"{v:8.3f}" for v in next(coordinates)).encode("ascii")
                if len(fields) != 24:
                    raise ValueError("The bent coordinate exceeds the PDB field width.")
                row = row[:30] + fields + row[54:]
            rendered.append(row)
        output = b"".join(rendered)
    written = np.array([[float(r[i:i+8]) for i in (30, 38, 46)]
                        for r in output.splitlines() if r.startswith((b"ATOM  ", b"HETATM"))])
    allowed.displacements(written.tolist())
    return params, output


def apply_bend(design, source, **motion):
    """Preserve the existing symmetric slice register and its replay."""
    if design["schema"] != "nasolve.pre-mr-slice/1" or design["mode"] != "intact_duplex":
        raise ValueError("Start each bend from the complete, original duplex slice.")
    bend, output = bend_pairs(design["representatives"], design["model_pairs"], source, **motion)
    bend.update(source_slice_sha256=sha256(report_bytes(design)).hexdigest(), source_model_sha256=design["model_sha256"])
    return dict(design, schema="nasolve.pre-mr-slice/2", bend=bend, model_sha256=sha256(output).hexdigest()), output


def bend_slice(folder, parts, output, *, mutation_card=None, **motion):
    from .pre_mr_junctions import _fresh_output, _replay_slice

    _fresh_output(output, folder, parts)
    design, source = _replay_slice(folder, parts, mutation_card)
    card = (folder / "nasolve.txt").read_bytes()
    if sha256(card).hexdigest() != design["automr_card_sha256"]:
        raise ValueError("The source slice card changed while preparing the bend.")
    report, model = apply_bend(design, source, **motion)
    output.mkdir()
    try:
        write_new_outputs([(output / "model.pdb", model), (output / "nasolve.txt", card),
                           (output / "slice.json", report_bytes(report))])
    except BaseException:
        if not any(output.iterdir()):
            output.rmdir()
        raise
    return report
