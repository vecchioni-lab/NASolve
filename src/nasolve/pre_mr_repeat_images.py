"""Exact finite threefold crystal images for a repeat chosen from a molecular design."""
from __future__ import annotations

from contextlib import contextmanager
from itertools import product
import math


def finite_generator(op, near=(0, 0, 0)):
    """Apply an integer lattice shift near the proposed one so g cubed is exactly identity.

    For a proper threefold rotation R, I+R+R² has rank one. A shift n
    adds (I+R+R²)n to the translation of g³. Solve its one independent
    integer equation, including the cases with no finite orbit.
    """
    if op.rot_type() != 3:
        return None
    square = op.combine(op)
    cube = square.combine(op)
    for row_index in range(3):
        row = [(op.rot[row_index][j] + square.rot[row_index][j]) // op.DEN + int(row_index == j)
               for j in range(3)]
        if any(row):
            break
    pivot = min((i for i, coeff in enumerate(row) if coeff), key=lambda i: abs(row[i]))
    a, b = [i for i in range(3) if i != pivot]
    n = [round(x) for x in near]
    needed, remainder = divmod(-cube.tran[row_index], op.DEN)
    if remainder:
        return None
    needed -= sum(coeff * shift for coeff, shift in zip(row, n))
    # Only the residues modulo this pivot affect divisibility. This finite
    # test therefore covers every lattice translation, including remote cells.
    modulus = abs(row[pivot])
    for da, db in product(range(modulus), repeat=2):
        dp, remainder = divmod(needed - row[a]*da - row[b]*db, row[pivot])
        if not remainder:
            n[pivot] += dp
            n[a] += da
            n[b] += db
            result = op.translated([v*op.DEN for v in n])
            if any(result.combine(result).combine(result).tran):
                raise ValueError("The crystal operator did not close after three complete applications.")
            return result
    return None


def require_finite_triangle_setting(space_group):
    import gemmi

    group = gemmi.find_spacegroup_by_name(space_group)
    if group is None or not group.is_sohncke() or not any(finite_generator(op) is not None for op in group.operations()):
        raise ValueError("This setting cannot generate three arms of a finite triangle from one ASU repeat. "
                         "Use the representative --body with the complete target composition for a partial search.")


def closest_closed_images(cell_parameters, space_group, pairs, *, max_images=100_000):
    """Minimize the largest required gap for each threefold operation, using one shift for every edge."""
    from .topostitch_periodic import _crystal

    gemmi, cell, group = _crystal(cell_parameters, space_group)
    if not pairs or type(max_images) is not int or max_images < 1:
        raise ValueError("Supply the crossing endpoints and a positive crystal image budget.")
    fractions = []
    for left, right in pairs:
        if any(len(p) != 3 or not all(math.isfinite(v) for v in p) for p in (left, right)):
            raise ValueError("Each crossover endpoint needs three finite Cartesian coordinates.")
        fractions.append((list(cell.fractionalize(gemmi.Position(*left))),
                          list(cell.fractionalize(gemmi.Position(*right)))))
    reciprocal = [math.hypot(*row) for row in cell.frac.mat.tolist()]
    checked = 0
    results = []
    for base in group.operations():
        if base.rot_type() != 3:
            continue
        # Every distance has the form |p - g(q)| after moving both ends back
        # through the same powers of g. Fractional differences share one integer shift.
        deltas = [[x-y for x, y in zip(p, base.apply_to_xyz(q))] for p, q in fractions]
        seed = finite_generator(base, deltas[0])
        if seed is None:
            continue

        def distances(shift):
            return [cell.orthogonalize(gemmi.Fractional(*(x-n for x,n in zip(d, shift)))).length()
                    for d in deltas]

        initial = [(s-b)//base.DEN for s,b in zip(seed.tran, base.tran)]
        radius = max(distances(initial)) + 1e-7
        # The seed is a realizable common image. Any better image is inside
        # this ball for EVERY contact. Intersect reciprocal-row bounds for all.
        bounds = [radius * v + 1e-9 for v in reciprocal]
        ranges = [range(math.ceil(max(d[i] for d in deltas)-b), math.floor(min(d[i] for d in deltas)+b)+1)
                  for i,b in enumerate(bounds)]
        checked += math.prod(len(interval) for interval in ranges)
        if checked > max_images:
            raise ValueError("The finite three-arm crystal image search exceeds its image budget.")
        winners = []
        best = math.inf
        for shift in product(*ranges):
            image = base.translated([n*base.DEN for n in shift])
            square = image.combine(image)
            if any(square.combine(image).tran):
                continue
            gaps = distances(shift)
            longest = max(gaps)
            if longest < best:
                best = longest
                winners = [w for w in winners if w[0] <= best + 1e-7]
            if longest <= best + 1e-7:
                winners.append((longest, image.triplet(), square.triplet(), gaps))
        if not winners:
            raise ValueError("The finite image search did not recover its own feasible bound.")
        longest, generator, square, gaps = min(winners)
        results.append({"operation": base.triplet(), "generator": generator,
                        "images": ["x,y,z", generator, square], "maximum_A": longest, "distances_A": gaps,
                        "tied_generators": sorted(w[1] for w in winners if w[1] != generator)})
    if not results:
        raise ValueError("The crystal setting has no finite proper threefold orbit.")
    return {"criterion": "smallest maximum crossover distance per threefold operation",
            "lattice_shifts_tested": checked,
            "by_operation": sorted(results, key=lambda r: (r["maximum_A"], r["generator"]))}


def template_breaks(repeat, chains, atoms):
    """Find adjacent template residues whose O3′ and P do not form a drawn strand bond."""
    slots = {(site["side"], site["slot"]): site for site in repeat["sites"]}
    rows = []

    def atom_at(site, name):
        chain, pos = site["physical_sites"][0]
        return atoms.get((chains[chain], pos, "", "D"+site["base"], name, name[0]))

    for (side, slot), donor in sorted(slots.items()):
        acceptor = slots.get((side, slot + (1 if side == "A" else -1)))
        if acceptor is None:
            continue
        o3, p = atom_at(donor, "O3'"), atom_at(acceptor, "P")
        for body, left, right in zip(repeat["bodies"], donor["physical_sites"], acceptor["physical_sites"], strict=True):
            if left[0] == right[0] and right[1] == left[1] + 1:
                continue
            rows.append({"body": body, "donor": left, "acceptor": right,
                         "acceptor_is_physical_5prime": right[1] == 1,
                         "representative_has_P": p is not None,
                         "template_O3_P_A": math.dist(o3, p) if o3 is not None and p is not None else None})
    return rows


def _phosphate_geometry(model, expected_hash, orbit, endpoints):
    """Use Cedar's phosphate reader in the same crystal image as the physical crossover."""
    from .cif_phosphate_image import inspect_phosphate_image

    readings = []
    cache = {}
    for (donor, acceptor, donor_copy, acceptor_copy), gap in zip(endpoints, orbit["distances_A"], strict=True):
        # The Cedar reader holds P fixed, so the donor image is g^(-acceptor) g^(donor).
        relative = orbit["images"][(donor_copy - acceptor_copy) % 3]
        key = (donor, acceptor, relative)
        if key not in cache:
            report = inspect_phosphate_image(model, phosphate=acceptor, o3=donor,
                                             o3_image=relative, all_phosphate_angles=True)
            if report["model_sha256"] != expected_hash:
                raise ValueError("The placed model changed during crossover inspection.")
            central = report["all_phosphate_angles"]
            angles = {**central["angles"], **central["sugar_linkage_angles"]["angles"]}
            cache[key] = {
                "donor_site": donor, "phosphate_site": acceptor, "donor_image_relative_to_phosphate": relative,
                "distance_A": report["distance_A"], "phosphate_atoms": report["phosphate_atoms"],
                "angles_degrees": {name: row["coordinate_degrees"] for name, row in angles.items()},
                "unmeasured": {name: row["coordinate_reason"] for name, row in angles.items()
                               if row["coordinate_degrees"] is None},
            }
        reading = cache[key]
        if reading["distance_A"] is None or abs(reading["distance_A"] - gap) > 1e-6:
            raise ValueError("The named phosphate and crossover give different crystal-image distances.")
        readings.append(reading)
    return readings


def measure_repeat_orbits(packet, pose):
    """Read all declared inter-arm O3′–P contacts in the verified rank's written crystal frame."""
    with measured_repeat_arm(packet, pose) as (_, _, orbits):
        return orbits


@contextmanager
def measured_repeat_arm(packet, pose):
    """Expose the exact full-arm coordinates for as long as their orbit measurements are in use."""
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from .pre_mr_repeat import read_repeat
    from .run_context import resolve_artifact_path

    if "asu_repeat" not in pose:
        raise ValueError("Finite triangle images require a search prepared with --asu-repeat.")
    frame = pose["map_frame"]
    if not frame["same_input_cell"] or not frame["same_input_setting"]:
        raise ValueError("Resolve the changed reflection setting or cell before measuring a design orbit.")
    repeat = read_repeat(packet / "origin" / "repeat.json", pose["sources"]["repeat.json"]["sha256"])
    if len(pose["bodies"]) != 1 or pose["bodies"][0]["library_body"] != repeat["selected_body"]:
        raise ValueError("The written search must contain the declared representative arm.")
    if "paired_core" in pose:
        from .pre_mr_core import project_complete_arm

        raw, info = project_complete_arm(packet, pose)
        with TemporaryDirectory(prefix="nasolve-projected-arm-") as directory:
            model = Path(directory).resolve(strict=True) / "projection.pdb"
            model.write_bytes(raw)
            yield model, repeat, {**_measure_coordinates(model, info["model_sha256"], repeat, pose),
                                  "coordinate_basis": info["coordinate_basis"], "projection": info}
        return
    model = resolve_artifact_path(pose["model"], packet)
    if model is None:
        raise ValueError("The original placed coordinates are unavailable.")
    yield model, repeat, {**_measure_coordinates(model, pose["model"]["sha256"], repeat, pose),
                          "coordinate_basis": "written_phaser_model"}


def _measure_coordinates(model, expected_hash, repeat, pose):
    from hashlib import sha256
    from .pre_mr_pose import heavy_atoms_from_pdb

    frame = pose["map_frame"]
    chains = pose["bodies"][0]["chain_ids"]
    sites = {tuple(site): (i, row["physical_sites"][0], row["base"])
             for row in repeat["sites"] for i, site in enumerate(row["physical_sites"])}
    raw = model.read_bytes()
    if sha256(raw).hexdigest() != expected_hash:
        raise ValueError("The coordinates changed before measuring their crossover geometry.")
    atoms = heavy_atoms_from_pdb(raw)
    keys, pairs, endpoints = [], [], []
    for edge in pose["strand_crossings"]:
        strand, n = edge["strand"], edge["after"]
        ends = []
        for pos, atom in ((n, "O3'"), (n+1, "P")):
            i, (source, number), base = sites[strand, pos]
            key = chains[source], number, "", "D"+base, atom, atom[0]
            if key not in atoms:
                raise ValueError(f"The chosen arm lacks the {atom} equivalent for {strand} {pos}. "
                                 "Check whether the chosen representative contains the physical nick.")
            ends.append((i, atoms[key], f"{chains[source]}:{number}"))
        (i, donor, donor_site), (j, acceptor, acceptor_site) = ends
        if i == j:
            raise ValueError("A recorded inter-arm crossover maps to the same image.")
        pairs.append((donor, acceptor) if (j-i) % 3 == 1 else (acceptor, donor))
        keys.append({"strand": strand, "after": n, "donor_image": i, "acceptor_image": j})
        endpoints.append((donor_site, acceptor_site, i, j))
    orbits = closest_closed_images(frame["cell"], frame["space_group"], pairs)
    for orbit in orbits["by_operation"]:
        orbit["phosphates"] = _phosphate_geometry(model, expected_hash, orbit, endpoints)
    return {"schema": "nasolve.pre-mr-repeat-orbits/1", "source_model": pose["model"],
            "measured_model_sha256": expected_hash,
            "body_cycle": repeat["bodies"], "edges": keys,
            "template_breaks": template_breaks(repeat, chains, atoms),
            **orbits}
