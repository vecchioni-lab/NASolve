"""Reopen one finite repeat and check named coordinate-only trials against its physical paths."""
from __future__ import annotations

from hashlib import sha256
from importlib.resources import files
import json
import math
from pathlib import Path

import gemmi

from .cif_phosphate_oxygen_order import assess_oxygen_tetrahedron
from .junction_population_reference import _standard_sugar, _terms
from .pre_mr_assembly import measured_expansion
from .pre_mr_parts import within_body_link
from .pre_mr_pose import check_pose_destination, report_bytes
from .pre_mr_repeat_comparison import _record
from .pre_mr_repeat_frame import cell_contacts, movement
from .pre_mr_repeat_geometry import (
    _reach, _register, centre_opening, contact_counts, dna_reach_limits, physical_geometry,
)
from .pre_mr_repeat_page import publish
from .stitch_window import gap_class, stitch_window

_PARENT = "As placed"
# In addition to all cross-residue terms, measure both C–O attachments and the
# acceptor's phosphate. These fourteen quantities refer to one directed step.
_LOCAL = {"O3p-C3p", "O5p-C5p", "O5p-P", "OP1-P", "OP2-P", "OP1-P-O5p",
          "OP2-P-O5p", "OP1-P-OP2", "P-O5p-C5p"}
_CAGE_GUARD = 1.e-6


def _reopen(packet, folder, observed_mtz):
    metadata, model = folder / "assembly.json", folder / "molecule.cif"
    if metadata.is_symlink() or model.is_symlink():
        raise ValueError("Supply both original expansion files together.")
    saved = metadata.read_bytes()
    clue = json.loads(saved)
    if (not isinstance(clue, dict) or not isinstance(clue.get("images"), list)
            or len(clue["images"]) != 3 or not isinstance(clue["images"][1], str)
            or any(type(clue.get(k)) is not int or clue[k] < 1 for k in ("run", "rank"))):
        raise ValueError("The saved expansion must identify one run, written rank and full generator.")
    assembly, raw, repeat, breaks = measured_expansion(
        packet, clue["run"], clue["rank"], clue["images"][1], observed_mtz=observed_mtz)
    if saved != report_bytes(assembly) or model.read_bytes() != raw:
        raise ValueError("The saved assembly.json or molecule.cif differs from this numbered placement.")
    return assembly, raw, repeat, breaks


def _inventory(raw):
    """Normalize only the block title, formatting and coordinates of the original atom table."""
    doc = gemmi.cif.read_string(raw)
    if len(doc) != 1:
        raise ValueError("Supply one physical model in a single mmCIF data block.")
    block = doc.sole_block()
    block.name = "inspection"
    for axis in "xyz":
        column = block.find_values("_atom_site.Cartn_" + axis)
        if not column:
            raise ValueError("The trial lacks a complete Cartesian atom table.")
        for i, token in enumerate(column):
            if not math.isfinite(gemmi.cif.as_number(token)):
                raise ValueError("Every trial atom must have finite Cartesian coordinates.")
            column[i] = "0"
    return doc.as_string()


def _shape(packet, assembly):
    sources = assembly["source_packet"]["sources"]
    bends = [v for k, v in sources.items() if k.startswith("bend-") and k.endswith(".json")]
    if not bends:
        return None
    if len(bends) != 1:
        raise ValueError("Expected the single mapped bend source of the representative arm.")
    bend = _record(packet, bends[0])
    return {"receipt_sha256": bends[0]["sha256"], "axis": bend["body"]["axis"],
            **{k: bend["motion"][k] for k in ("method", "donor", "entry", "anchor_slot") if k in bend["motion"]}}


def _label(value):
    if (not value.isprintable() or not value.strip() or value != value.strip() or value in {".", ".."}
            or any(c in value for c in "<>/\\")):
        raise ValueError("Use display labels without path separators, control characters or tags.")
    return value


def _sources(parent, trials):
    names = {_PARENT.casefold()}
    yield _PARENT, parent
    signature = _inventory(parent)
    for name, path in trials:
        if _label(name).casefold() in names:
            raise ValueError("Use distinct trial names. 'As placed' is reserved.")
        names.add(name.casefold())
        raw = Path(path).read_bytes()
        if _inventory(raw) != signature:
            raise ValueError(f"{name} must keep the expansion's order, atom identities and all non-XYZ fields.")
        yield name, raw


def _step(positions, left, right, reference, reach):
    ch, n = left["strand"], left["position"]
    u, v = positions[ch, n], positions[ch, n+1]
    d = math.dist(u["O3'"], v["P"])
    oxygen = [u["O3'"], v["O5'"], v["OP1"], v["OP2"]]
    cage = assess_oxygen_tetrahedron(oxygen, [_CAGE_GUARD]*4, v["P"], _CAGE_GUARD, {})
    codes = ("D" + left["base"], "D" + right["base"])
    terms = {r["feature"]: r for r in _terms(reference, "DNA", codes, u, v)
             if r["group"] == "link" or r["feature"] in _LOCAL}
    if len(terms) != 14:
        raise ValueError("The DNA reference must resolve all fourteen named terms per physical step.")
    return {
        "strand": ch, "after": n, "donor_image": left["arm"], "acceptor_image": right["arm"],
        "crossing": left["arm"] != right["arm"], "distance_A": d, "in_range": within_body_link(d),
        "PO_floor_A": max(0., (d - reference["DNA"]["O3pr2-P"][1]) / 2),
        **_reach(left, right, reach), "OP_sign": cage.get("sign"), "cage_issue": cage.get("reason"),
        "features": {k: t["observed"] for k, t in terms.items()},
        "outside": [k for k, t in terms.items() if t["outside"]],
        "unmeasured": [k for k, t in terms.items() if t["outside"] is None],
    }


def _review(name, raw, assembly, breaks, register, copies, reference, reach, original):
    sites, contacts, atoms = physical_geometry(raw, register)
    by_id = {(s["strand"], s["position"]): s for s in sites}
    positions = {k: {} for k in by_id}
    for (ch, n, atom), point in atoms.items():
        positions[ch, n][atom] = point
    sugars = []
    for k, group in positions.items():
        _, error = _standard_sugar("D" + by_id[k]["base"], {a: (xyz, a[0]) for a, xyz in group.items()},
                                   acceptor=k[1] > 1)
        if error:
            sugars.append({"site": list(k), "issue": error})
    # Use the original physical order, including resolved labels at both ends of a junction.
    steps = [_step(positions, by_id[c, n], by_id[c, n+1], reference, reach)
             for c, seq in assembly["strands"].items() for n in range(1, len(seq))]
    crossings = [s for s in steps if s["crossing"]]
    if {(s["strand"], s["after"]) for s in crossings} != {
        (s["strand"], s["after"]) for s in assembly["crossovers"]
    }:
        raise ValueError("The physical crossing sites differ from the numbered placement.")
    moves = movement(atoms if original is None else original, atoms, register, copies, assembly)
    external = cell_contacts(assembly, atoms, moves)
    for hit in contacts:
        del hit["xyz"]  # Shared coordinates for each named atom are stored below, even after relief.
        hit["both_base_or_C1"] = all(
            a == "C1'" or ("'" not in a and a not in ("P", "OP1", "OP2")) for _, _, a in hit["atoms"])
    shortcuts = []
    for br in breaks:
        a, b = tuple(br["donor"]), tuple(br["acceptor"])
        p = positions[b].get("P")
        shortcuts.append({"donor": a, "acceptor": b,
                          "O3_P_A": math.dist(positions[a]["O3'"], p) if p is not None else None})
    passing = sum(s["in_range"] for s in steps)
    issues = []
    if passing != len(steps):
        issues.append("OPEN_BACKBONE")
    if sugars or any(s["cage_issue"] or s["outside"] or s["unmeasured"] for s in steps):
        issues.append("CHECK_CHEMISTRY")
    if contacts:
        issues.append("INTERNAL_CONTACTS")
    if external["status"] == "UNMEASURED":
        issues.append("CELL_UNMEASURED")
    elif external["contacts"]:
        issues.append("CELL_CONTACTS")
    return {
        "name": name, "sha256": sha256(raw).hexdigest(), "movement": moves,
        "sites": sites, "steps": steps, "links_in_range": passing, "sugar_issues": sugars,
        "opening": centre_opening(assembly, sites, crossings), "template_distances": shortcuts,
        "outside_terms": sum(len(s["outside"]) for s in steps),
        "steps_outside": sum(bool(s["outside"]) for s in steps),
        "unmeasured_terms": sum(len(s["unmeasured"]) for s in steps),
        "unresolved_cages": sum(s["OP_sign"] is None for s in steps),
        **contact_counts(contacts), "contacts": contacts, "packing": external,
        "review": issues or ["REVIEW_CHEMISTRY_AND_DENSITY"],
    }, atoms


def _change(parent, trial):
    def pairs(row):
        return {tuple(map(tuple, h["atoms"])) for h in row["contacts"]}

    def terms(row, kind="outside"):
        return {(s["strand"], s["after"], k) for s in row["steps"] for k in s[kind]}

    def counts(a, b):
        return {"lost": len(a-b), "retained": len(a & b), "new": len(b-a)}

    flips = [[b["strand"], b["after"]] for a, b in zip(parent["steps"], trial["steps"], strict=True)
             if a["OP_sign"] and b["OP_sign"] and a["OP_sign"] != b["OP_sign"]]
    if flips and "CHECK_CHEMISTRY" not in trial["review"]:
        trial["review"].append("CHECK_CHEMISTRY")
    # A missing angle is not a successful return to the reference interval.
    was, now = terms(parent), terms(trial)
    unknown_before, unknown_after = terms(parent, "unmeasured"), terms(trial, "unmeasured")
    comparable = counts(was - unknown_after, now - unknown_before)
    comparable.update(outside_to_unknown=len(was & unknown_after), unknown_to_outside=len(unknown_before & now))
    return {"contacts": counts(pairs(parent), pairs(trial)),
            "outside_terms": comparable, "reversed_named_order": flips}


def _fixed_limits(dna, radius):
    """Conditional DNA path bounds. Each chord ends where the next starts."""
    used = {}

    def chord(left, right, angle, a=1., b=1.):
        # At the upper (obtuse) angle, increasing either length increases the chord.
        used.update((k, dna[k]) for k in (left, right, angle))
        x, y, t = a*dna[left][1], b*dna[right][1], dna[angle][1]
        if not 90 < t < 180:
            raise ValueError("The DNA reach bound requires obtuse reference upper angles.")
        return math.sqrt(x*x + y*y - 2*x*y*math.cos(math.radians(t)))

    # Split one shared bond. Adding full adjacent two-bond chords double counts it.
    pieces = [chord("C1p-C2p", "C2p-C3p", "C1p-C2p-C3p", b=2/3),
              chord("C2p-C3p", "O3p-C3p", "C2p-C3p-O3p", a=1/3),
              chord("O3pr2-P", "O5p-P", "O3pr2-P-O5p")]
    oxygen_terms = list(used)
    phosphate = (chord("C1p-C2p", "C2p-C3p", "C1p-C2p-C3p")
                 + chord("O3p-C3p", "O3pr2-P", "P-O3pr2-C3pr2"))
    tail = (chord("O5p-C5p", "C4p-C5p", "C4p-C5p-O5p")
            + chord("C4p-O4p", "C1p-O4p", "C1p-O4p-C4p"))
    return {"radius_A": radius, "guard_A": .0001, "intervals": used,
            "C1_O5_terms": oxygen_terms, "C1_O5_chords_A": pieces,
            "C1_O5_max_A": sum(pieces), "C1_P_max_A": phosphate, "C1_C1_max_A": sum(pieces)+tail}


def _fixed_c1(step, donor, acceptor, limits):
    """Apply a proposed per-atom budget from this writer with both C1′ sites fixed."""
    spans = {f"C1_{a}_A": math.dist(donor, acceptor[a]) for a in ("C1", "O5", "P")}
    excess = {a: max(0., spans[f"C1_{a}_A"] - limits[f"C1_{a}_max_A"]) for a in ("C1", "O5", "P")}
    fixed = excess["C1"] > limits["guard_A"]
    # Removing positional constraints on P never removes those on the flanking atoms.
    free = max(excess["O5"], step["oxygen_floor_A"], step["carbon_floor_A"])
    kept = max(free, excess["P"], step["PO_floor_A"])
    allowance = limits["radius_A"] + limits["guard_A"]
    return {**spans, "O5_floor_A": excess["O5"], "P_floor_A": excess["P"],
            "fixed_span_excluded": fixed, "new_P_floor_A": free, "retained_P_floor_A": kept,
            "new_P_excluded": fixed or free > allowance, "retained_P_excluded": fixed or kept > allowance}


def _stitch_starts(model, limits):
    # Use only physical directed steps. A template shortcut or a missing terminal P
    # must never become a link just because two atoms are close.
    counts = dict(ROUTINE=0, CAUTION=0, OVER_LIMIT=0)
    above = 0
    for step in model["steps"]:
        state = gap_class(step["distance_A"], limits)
        step["stitch_start"] = state
        counts[state] += 1
        above += step["distance_A"] > limits["ordinary_recognition_A"]
    # Trial eligibility is independent of every final-model hold. Even a clean
    # static inspection cannot establish the native graph for AutoRefine.
    clean = model["review"] == ["REVIEW_CHEMISTRY_AND_DENSITY"]
    model["stitch"] = {"counts": counts, "all_within_maximum": counts["OVER_LIMIT"] == 0,
                       "above_ordinary_recognition": above,
                       "autorefine": "UNVERIFIED" if clean and not above else "HOLD"}


def review_repeat(packet, expansion, trials, directory, *, check=False, observed_mtz=None, design_label=None,
                  repair_radius=None, stitch_max=None):
    window = stitch_window(stitch_max)
    if repair_radius is not None and (not math.isfinite(repair_radius) or repair_radius < 0):
        raise ValueError("The repair radius must be a finite, nonnegative distance in Å.")
    packet, expansion = (Path(p).resolve(strict=True) for p in (packet, expansion))
    directory = Path(directory)
    if not check:
        check_pose_destination(directory, packet)
        if directory.resolve().is_relative_to(expansion):
            raise ValueError("Save the review outside the original expansion.")
    if design_label is not None:
        _label(design_label)
    assembly, parent, repeat, breaks = _reopen(packet, expansion, observed_mtz)
    register, copies = _register(repeat, assembly["representative_chain_ids"])
    reference = json.loads(files("nasolve").joinpath("data/chemical_references/na_val_2026_junctions.json")
                           .read_bytes())["features"]
    reach, original, models, inventories = dna_reach_limits(), None, [], []
    for name, raw in _sources(parent, trials):
        row, atoms = _review(name, raw, assembly, breaks, register, copies, reference, reach, original)
        if original is None:
            original = atoms
        models.append(row)
        inventories.append(atoms)
        row["versus_placement"] = _change(models[0], row)
    # Select once across all roles. A missing short contact is still a measurable atom pair.
    traced = sorted({tuple(k) for m in models for h in m["contacts"] for k in h["atoms"]})
    for row, atoms in zip(models, inventories, strict=True):
        row["contact_xyz"] = [atoms[k] for k in traced]
    keys = ("run", "rank", "images", "body_cycle", "source_frame", "coordinate_basis", "source_packet",
            "arm_sha256", "centre", "strands", "terminal_phosphates_removed")
    report = {
        "schema": "nasolve.pre-mr-repeat-review/1", "role": "inspection",
        "design_label": design_label, "shape": _shape(packet, assembly), "centre_ends": assembly["centre_ends"],
        "anchors": {"source_packet": "supplied PreMR packet", "expansion": "supplied expand-repeat folder",
                    "trials": "supplied in order by name and SHA-256"},
        "original_flags_rechecked": observed_mtz is not None,
        **{k: assembly[k] for k in keys}, "projection": assembly.get("projection"),
        "assembly_sha256": sha256(report_bytes(assembly)).hexdigest(), "template_breaks": breaks,
        "limits": {"backbone_reach": reach, "O3_P_range_A": [1.25, 2.10], "short_below_A": 2.2,
                   "severe_below_A": 1.2, "cage_guard_A": _CAGE_GUARD,
                   "DNA_intervals": {k: reference["DNA"][k] for k in models[0]["steps"][0]["features"]}},
        "contact_atom_order": traced, "models": models,
    }
    if repair_radius is not None:
        limits = report["limits"]["fixed_C1"] = _fixed_limits(reference["DNA"], repair_radius)
        for row in models:
            sites = {(s["strand"], s["position"]): s for s in row["sites"]}
            for step in row["steps"]:
                c, i = step["strand"], step["after"]
                step["fixed_C1"] = _fixed_c1(step, sites[c, i]["C1"], sites[c, i+1], limits)
    # Older version-1 reviews predate the window. Only select the old format
    # on an implicit check. publish still compares both files byte for byte.
    saved = directory / "review.json"
    legacy = (check and stitch_max is None and not saved.is_symlink()
              and saved.read_bytes() == report_bytes(report))
    if not legacy:
        report["limits"]["stitch"] = window
        for row in models:
            _stitch_starts(row, window)
    return publish(directory, report, "review", check)
