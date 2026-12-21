"""Carry a local duplex shape onto matching drawn pairs without grafting donor atoms."""
from __future__ import annotations

from hashlib import sha256
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .birch_arms import _whole_evidence
from .campaign_records import path_in
from .pre_mr_bend import carry_pairs
from .pre_mr_parts import _layout, within_body_link
from .pre_mr_pose import fit_rigid_transform


def _files(card):
    return {"layout": card["drawing"]["layout"], "strands": card["drawing"]["strands"],
            "geometry": card["geometry"], "whole": card["whole_molecule"]}


def _checked_text(root, name, digest):
    raw = path_in(root, name).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError("A donor file changed while reading the selected Birch arm.")
    return raw.decode("utf-8")


def read_donor(collection, name, *, policy=None):
    """Read just the chosen template. Do not resolve a recipient deposit."""
    from .pre_mr_templates import find_templates
    from .private_mr_donors import template_design

    root = Path(collection).resolve(strict=True)
    matches = [r for r in find_templates(root) if name.casefold() in {
        n.casefold() for n in (r["name"], r["entry"], *r["equivalent_entries"])}]
    if len(matches) != 1 or "arm_comparison" not in matches[0]:
        raise ValueError("Choose one registered Birch template with a measured arm.")
    row, = matches
    # Decide before opening a held donor. Recheck the registered card at consumption.
    selection = policy.receipt(row) if policy is not None else None
    if selection:
        policy.check_files(root, row)
    card, design = template_design(root, row)
    measurement = design.get("arm_profile", {}).get("measurement", {})
    if not measurement.get("molecular_images") or not measurement.get("observed_matches_drawing"):
        raise ValueError("The donor requires registered crystal images and matching observed and drawn tracts.")
    ref = row["card"]
    directory = path_in(root, ref["relative_path"]).parent
    # The numerical source is the registered C1′ trace. Preserve the exact records
    # needed to reproduce that choice after relocation, without copying a library.
    evidence = {"card_sha256": ref["sha256"], "card": _checked_text(root, ref["relative_path"], ref["sha256"]),
                **{key: _checked_text(directory, path, card["files"][path]) for key, path in _files(card).items()}}
    if selection:
        evidence["source_check"] = selection
    return evidence


def _reopen(snapshot):
    card = json.loads(snapshot["card"])
    names = _files(card)
    if (set(snapshot) != {"card", "card_sha256", *names}
            or sha256(snapshot["card"].encode()).hexdigest() != snapshot["card_sha256"]
            or any(sha256(snapshot[k].encode()).hexdigest() != card["files"][f] for k, f in names.items())):
        raise ValueError("The recorded donor trace, sequence, layout or card changed.")
    whole, geometry = (json.loads(snapshot[key]) for key in ("whole", "geometry"))
    deposit = card["deposit"]
    if (whole["entry"] != deposit["entry"] or geometry["entry"] != deposit["entry"]
            or whole["coordinates_sha256"] != deposit["sha256"] or geometry["mmcif_sha256"] != deposit["sha256"]
            or whole["geometry_sha256"] != card["files"][names["geometry"]]
            or whole["layout_sha256"] != card["files"][names["layout"]]
            or not whole.get("molecular_images")):
        raise ValueError("The measured positions require one registered drawing and deposit.")
    if json.loads(snapshot["layout"])["schema"] != "nasolve.duplex-layout/1":
        raise ValueError("The measured source needs the original physical Birch layout.")
    # Use fixed local names and the ordinary sequence and physical layout readers.
    with TemporaryDirectory(prefix="nasolve-arm-") as directory:
        target, layout = (Path(directory) / name for name in ("target.txt", "layout.json"))
        target.write_bytes(snapshot["strands"].encode())
        layout.write_bytes(snapshot["layout"].encode())
        strands, plans = _layout(target, layout)
    _whole_evidence(whole, {"order": strands})
    return card, plans, whole, geometry["paired_sites"]


def _segment(sites, start, length):
    """Require two uninterrupted physical rails, independently of the duplex slots."""
    forward = {s["position"]: s for s in sites if s["side"] == "A"}
    reverse = {s["slot"]: s for s in sites if s["side"] == "B"}
    if type(start) is not int or start < 1 or length < 4 or length > len(forward):
        raise ValueError("A shape transfer needs at least four consecutive paired positions per arm.")
    rows = []
    for i in range(start, start + length):
        left = forward.get(i)
        right = reverse.get(left["slot"]) if left else None
        if not left or not right:
            raise ValueError("The transfer would leave the declared paired region.")
        if rows:
            a, b = rows[-1]
            if (left["strand"] != a["strand"] or left["slot"] != a["slot"] + 1
                    or right["strand"] != b["strand"] or right["position"] != b["position"] - 1):
                raise ValueError("A borrowed window cannot cross a junction or a strand end.")
        rows.append((left, right))
    return rows


def _site(s):
    return s["strand"], s["position"]


def _registered_pairs(recipe, sites):
    card, plans, whole, observed = _reopen(recipe["evidence"])
    matches = [p for p in plans if p["axis"] == recipe["source_arm"]]
    if len(matches) != 1:
        raise ValueError("Choose a unique donor axis from its registered drawing.")
    source = matches[0]
    lo, hi = recipe["target_span"]
    if type(lo) is not int or type(hi) is not int:
        raise ValueError("The recipient range needs two integer nucleotide positions.")
    donor = _segment(source["sites"], recipe["source_start"], hi-lo+1)
    target = _segment(sites, lo, hi-lo+1)
    copies = {tuple(site): (r, image) for r in whole["representative"].values()
              for site, image in zip(r["physical_sites"], whole["molecular_images"], strict=True)}
    annotated = {p["slot"]: p for p in observed}
    bonds = {(b["strand"], b["donor"]): b["O3_P_A"] for b in whole["physical_links"]}
    result = []
    for i, (original, receive) in enumerate(zip(donor, target, strict=True)):
        match = annotated.get(original[0]["slot"])
        if not match or not match["annotated"] or not match["complementary"]:
            raise ValueError("Each measured pair must be annotated and complementary.")
        atoms = []
        for j, (s, t) in enumerate(zip(original, receive, strict=True)):
            role = ("axis", "partner")[j]
            strand, n = _site(s)
            rep, image = copies[strand, n]
            if (s["base"] != t["base"] or rep["source_site"][3] != "D" + s["base"]
                    or rep["source_site"] != match[role] or rep["source_image"] != match[role + "_image"]):
                raise ValueError("Require the same ordered bases and the registered measured pair on both rails.")
            if i:
                length = bonds[strand, n if j else n-1]
                if type(length) not in (float, int) or not within_body_link(length):
                    raise ValueError("The donor span crosses an unmeasured or broken backbone step.")
            atoms.append({"donor": [strand, n], "target": list(_site(t)), "model_site": t["model_site"],
                          "source_site": rep["source_site"], "source_image": rep["source_image"],
                          "molecular_image": image, "C1_A": whole["C1_trace_xyz_A"][strand][n-1]})
        if (atoms[0]["molecular_image"] != atoms[1]["molecular_image"]
                or not math.isclose(math.dist(*(s["C1_A"] for s in atoms)), match["C1_distance_A"], abs_tol=1e-5)):
            raise ValueError("The registered sugar separation disagrees with the measured pair.")
        result.append({"slot": receive[0]["slot"], "sites": atoms})
    return card, result


def _halfway(a, b):
    """The polar factor of R1+R2 bisects the shorter rotation, except at a half-turn."""
    import numpy as np

    u, singular, vt = np.linalg.svd(a+b)
    if singular[-1] < 1.e-8 or np.linalg.det(u @ vt) < 0:
        raise ValueError("Adjacent window fits do not define a unique proper halfway rotation.")
    return u @ vt


def _fit(rows, slots, lookup):
    import numpy as np

    poses, windows = [], []
    for i in range(1, len(rows)-1):
        section = rows[i-1:i+2]
        keys = [s for row in section for s in row["sites"]]
        src = np.array([lookup[s["model_site"], "C1'"] for s in keys])
        ref = np.array([s["C1_A"] for s in keys], dtype=float)
        if ref.shape != (6, 3) or not np.isfinite(ref).all() or not np.isfinite(src).all():
            raise ValueError("Each fitted window needs six finite sugar positions.")
        rotation, _, residual = fit_rigid_transform(src, ref)
        poses.append(rotation)
        windows.append({"slots": [s["slot"] for s in section],
                        "fit_rms_A": round(float(np.sqrt(np.mean(residual**2))), 8)})
    # Carry both flanks rigidly. Never project a rotation through a nick.
    first = rows[1]["slot"]
    rotations = [poses[max(0, min(s-first, len(poses)-1))] for s in slots]
    mids = [_halfway(a, b) for a, b in zip(rotations, rotations[1:])]
    return rotations, mids, windows


def transfer(sites, pairs, source, recipe):
    """Reconstruct the matched motion from its archived measured trace and the checked recipient."""
    try:
        if "source_check" in recipe:
            from .birch_sources import verify_receipt
            verify_receipt(recipe["source_check"], recipe["evidence"])
        if set(recipe) - {"source_check"} != {"evidence", "source_arm", "source_start", "target_span", "max_shift_A"}:
            raise ValueError("Expected a complete measured-arm recipe.")
        limit = recipe["max_shift_A"]
        if type(limit) not in (int, float) or not math.isfinite(limit) or limit <= 0:
            raise ValueError("Choose a finite positive movement allowance.")
        card, rows = _registered_pairs(recipe, sites)

        def proposal(slots, model_pairs, lookup, origins):
            rotations, mids, windows = _fit(rows, slots, lookup)
            audit = ({"source_audit_sha256": recipe["source_check"]["audit_sha256"]}
                     if "source_check" in recipe else {})
            return {**audit, "method": "paired_C1_windows", "donor": card["name"], "entry": card["deposit"]["entry"],
                    "anchor_slot": rows[len(rows)//2]["slot"], "pairs": rows, "windows": windows,
                    "recipe": recipe}, rotations, mids

        return carry_pairs(sites, pairs, source, proposal, limit)
    except (KeyError, IndexError, TypeError, AttributeError, OverflowError) as exc:
        raise ValueError("Incomplete measured-arm source, interval or physical register.") from exc


def borrow_bend(parts, body, out, collection, name, arm, first, span, max_shift, *, policy=None):
    from .pre_mr_physical_arm import build_physical_bend

    try:
        evidence = (read_donor(collection, name) if policy is None else
                    read_donor(collection, name, policy=policy))
    except (KeyError, IndexError, TypeError, AttributeError, OverflowError) as exc:
        raise ValueError("Invalid registered Birch donor evidence.") from exc
    recipe = dict(evidence=evidence, source_arm=arm, source_start=first, target_span=list(span), max_shift_A=max_shift)
    if policy is not None:
        recipe["source_check"] = evidence.pop("source_check")
    return build_physical_bend(parts, body, out, borrow=recipe)
