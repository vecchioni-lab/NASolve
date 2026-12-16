"""Choose one canonical search arm from the physical design before seeing a crystal lattice."""
from __future__ import annotations

import json
from hashlib import sha256

from .pre_mr_drawing import triangle_strand_rotation
from .pre_mr_parts import _layout, select_parts


class _NonRepeatingDesign(ValueError):
    """A valid sequence, pairing or slot arrangement lacks a three-arm symmetry."""


def describe_repeat(target, layout, parts, centre, chosen=None):
    card = json.loads(layout.read_bytes())
    strands, plans = _layout(target, layout, card)
    return _describe_repeat(card, strands, plans, parts, centre, chosen)


def _describe_repeat(card, strands, plans, parts, centre, chosen):
    axes = card["axes"]
    if not isinstance(centre, str) or centre not in strands or centre in axes:
        raise ValueError("Choose the continuous central strand in the reviewed triangle design.")
    if "drawing" in card:
        drawing = card["drawing"]
        if "triangle_register" not in drawing or set(drawing["starts"]) != {centre}:
            raise ValueError("Use a reviewed triangle drawing with this single central strand.")
    sequence = strands[centre]
    step, remainder = divmod(len(sequence), 3)
    if remainder or not step or sequence != sequence[:step] * 3:
        raise _NonRepeatingDesign("The central sequence must comprise three equal repeats.")
    rotation = triangle_strand_rotation(strands, centre, axes, card["pair_runs"], step)
    if rotation is None:
        raise _NonRepeatingDesign("The strands and drawn pairs do not establish three equivalent arms.")

    bodies = {p["axis"]: f"body_{i:03d}" for i, p in enumerate(plans, 1)}
    location = {}
    for plan in plans:
        for site in plan["sites"]:
            key = (site["strand"], site["position"])
            location[key] = (bodies[plan["axis"]], site["side"], site["slot"], site["base"])
    end_bodies = {name: {"site": [centre, pos], "body": location[centre, pos][0]}
                  for name, pos in (("5prime", 1), ("3prime", len(sequence)))}
    if chosen is None:
        # Prefer the first arm wholly inside the linear centre strand for this numbering.
        ends = {end["body"] for end in end_bodies.values()}
        chosen = min(bodies.values(), key=lambda body: (body in ends, body))
    if not isinstance(chosen, str) or chosen not in bodies.values():
        raise ValueError("Choose an existing triangle body from this parts library.")
    axis = next(a for a in axes if bodies[a] == chosen)
    body_cycle = [chosen, bodies[rotation[axis]], bodies[rotation[rotation[axis]]]]
    sites = []
    covered = set()
    for (chain, pos), (body, side, slot, base) in sorted(location.items()):
        if body != chosen:
            continue
        orbit = []
        site = (chain, pos)
        for other in body_cycle:
            if site in covered or location.get(site) != (other, side, slot, base):
                raise _NonRepeatingDesign("The selected arm does not reproduce all three duplex registers and ends.")
            orbit.append(list(site))
            covered.add(site)
            c, i = site
            site = (centre, (i-1+step) % len(sequence)+1) if c == centre else (rotation[c], i)
        sites.append({"side": side, "slot": slot, "base": base, "physical_sites": orbit})
    if len(covered) != sum(map(len, strands.values())):
        raise ValueError("A representative search arm must account for the entire physical design.")
    return {
        "schema": "nasolve.pre-mr-repeat/1", "scope": "canonical_sequence_and_drawn_pairing",
        "target_sha256": parts["target_sha256"], "layout_sha256": parts["layout_sha256"],
        "parts_sha256": parts["manifest_sha256"], "centre": centre, "centre_shift": step,
        "strand_rotation": rotation, "selected_body": chosen, "bodies": body_cycle,
        "design_nucleotides": len(covered), "repeat_nucleotides": len(sites),
        "centre_ends": end_bodies, "sites": sites,
    }


def design_repeat_guidance(root, *, centre=None):
    """Check the original duplex library before classifying its design symmetry."""
    target, _, parts = select_parts(root, None)
    return design_repeat_from_inputs(target, root / "layout.json", parts, centre=centre)


def design_repeat_from_inputs(target, layout, parts, *, centre=None):
    """Use the same physical sites for verified staged inputs and an original parts folder."""
    card = json.loads(layout.read_bytes())
    strands, plans = _layout(target, layout, card)
    result = {"whole_nucleotides": sum(map(len, strands.values()))}
    drawing = card.get("drawing")
    first = 1  # Version-1 layout addresses already use the physical reference order.
    if drawing is not None:
        starts = drawing["starts"]
        if "triangle_register" not in drawing or len(starts) != 1:
            return {**result, "status": "OUTSIDE_TRIANGLE_SCOPE",
                    "reason": "The drawing does not declare a triangle with one closed centre."}
        name, first = next(iter(starts.items()))
        if centre is not None and centre != name:
            raise ValueError("The named centre differs from the reviewed drawing.")
        centre = name
    if centre is None:
        raise ValueError("Supply the centre strand of the version-1 physical layout.")
    result["centre"] = centre
    try:
        repeat = _describe_repeat(card, strands, plans, parts, centre, None)
    except _NonRepeatingDesign as exc:
        return {**result, "status": "NO_THREEFOLD_DESIGN", "reason": str(exc)}
    # Follow the verified orbit containing the actual 5′ end. The other two
    # occurrences are internal in this physical molecule, even at identical bases.
    orbit = next(row["physical_sites"] for row in repeat["sites"] if [centre, 1] in row["physical_sites"])
    length = len(strands[centre])
    return {**result, "status": "THREEFOLD_DESIGN", "repeat_nucleotides": repeat["repeat_nucleotides"],
            "representative_body": repeat["selected_body"], "centre_occurrences": [
                {"physical_position": pos, "drawing_position": (first + pos - 2) % length + 1}
                for _, pos in sorted(orbit)]}


def library_repeat(root, centre, body):
    target, _, parts = select_parts(root, None)
    return describe_repeat(target, root / "layout.json", parts, centre, body)


def check_repeat_parent(setup):
    """A repeating design alone is insufficient for one third per ASU."""
    from .pre_mr_repeat_images import require_finite_triangle_setting

    if (setup["target_copies"] != 1 or len(setup["bodies"]) != 3
            or setup.get("parts_source", {}).get("schema") != "nasolve.duplex-parts/1"
            or any(key in setup for key in ("bent_bodies", "paired_core", "asu_repeat"))):
        raise ValueError("Supply one complete target with its three original Coot duplexes.")
    if not setup.get("work_selection"):
        raise ValueError("Use a packet with the original Free R selection.")
    require_finite_triangle_setting(setup["observations"]["space_group"])


def prepare_repeat(packet, centre, out, *, observed_mtz=None, keep_placements=None):
    """Carry a three-duplex experiment into a separate unplaced repeat, even after relocation."""
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from .model_assessment import file_sha256
    from .pre_mr import prepare_search
    from .pre_mr_pose import write_new_report
    from .pre_mr_reflections import OriginalFlags, select_work
    from .premr_campaign_inputs import _signed_rows, copy_packet, same_experiment

    packet = packet.resolve(strict=True)
    if out.resolve().is_relative_to(packet):
        raise ValueError("Choose a new directory outside the original three-arm packet.")
    if keep_placements is not None and keep_placements < 1:
        raise ValueError("Choose a positive --keep-placements count.")

    # Snapshot just the checked inputs. Do not copy or interpret any numbered searches.
    with TemporaryDirectory() as scratch:
        parent = Path(scratch) / "duplexes"
        setup = copy_packet(packet, parent)
        check_repeat_parent(setup)
        parts = setup["parts_source"]
        proof = setup["work_selection"]
        if observed_mtz is not None:
            flags = OriginalFlags(*(proof[k] for k in ("amplitude", "sigma", "flag_label", "test_value")))
            selected = Path(scratch) / "rechecked.mtz"
            if (select_work(observed_mtz, flags, destination=selected) != proof
                    or _signed_rows(selected) != _signed_rows(parent / "inputs/work.mtz")):
                raise ValueError("The original flags or signed working rows differ from the duplex search.")

        target = parent / "inputs/target.txt"
        repeat = describe_repeat(target, parent / "origin/layout.json", parts, centre)
        # Search body_001 can refer to any physical arm when the input order changes.
        by_id = {arm["id"]: (arm, body["model"]) for arm, body in
                 zip(parts["selected"], setup["bodies"], strict=True)}
        if set(by_id) != set(repeat["bodies"]):
            raise ValueError("The three submitted arms do not cover the complete design repeat.")
        arm, model = by_id[repeat["selected_body"]]
        sources = {key: (parent / ref["relative_path"], ref["sha256"])
                   for key, ref in setup["sources"].items()}
        record = Path(scratch) / "repeat.json"
        write_new_report(record, repeat)
        sources["repeat.json"] = record, file_sha256(record)
        count = setup.get("keep_placements") if keep_placements is None else keep_placements
        result = prepare_search(target, 1, [parent / model["relative_path"]], None, out,
                                parts_record={**parts, "selected": [arm]}, source_files=sources,
                                work_parent=parent, keep_placements=count, search_order=setup.get("search_order"))
        _, reopened = same_experiment(parent, out)
        if reopened != result or result["work_mtz"] != setup["work_mtz"]:
            raise ValueError("The new repeat did not reproduce the checked working data.")
        return result


def read_repeat(path, expected_sha256=None):
    raw = path.read_bytes()
    if expected_sha256 is not None and sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("The saved design repeat changed after the search was verified.")
    record = json.loads(raw)
    if (not isinstance(record, dict) or record.get("schema") != "nasolve.pre-mr-repeat/1"
            or not isinstance(record.get("selected_body"), str) or not isinstance(record.get("centre"), str)):
        raise ValueError("Supply the checked triangle design repeat from premr repeat.")
    return record


def checked_asu_repeat(record, target, layout, parts):
    if parts is None or [b["id"] for b in parts["selected"]] != [record["selected_body"]]:
        raise ValueError("One-repeat ASU content requires exactly the chosen design body.")
    expected = describe_repeat(target, layout, parts, record["centre"], record["selected_body"])
    # JSON comparison distinguishes integers from booleans and floats in a physical site map.
    if json.dumps(record, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError("The declared repeat does not reproduce the physical sites of the source design.")
    return {"centre": expected["centre"], "body": expected["selected_body"],
            "nucleotides": expected["repeat_nucleotides"]}
