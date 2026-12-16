"""Propose reversible tests from the signed map and the actual directed strand assignments."""
from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path

from .campaign_records import path_in
from .model_assessment import file_sha256
from .topostitch_inspect import _unique_object


def _json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=_unique_object)


def _recovery(path, trials, parent_digest):
    record = _json(path)
    if (record.get("schema") != "nasolve.register-recovery/1"
            or record.get("source_model_sha256") != parent_digest):
        raise ValueError("Recovery must identify this exact source model and the register-recovery schema")
    matches = [trial for trial in trials if record.get("seed_model_sha256") in trial["seed_sha256s"]]
    if len(matches) != 1:
        raise ValueError("Recovery must identify a seed belonging to one proposed physical trial")
    status = record.get("status")
    if status not in ("WRITTEN_GEOMETRY_PASS", "MEASURED_GEOMETRY_HOLD", "UNTESTED"):
        raise ValueError("Unrecognized recovery status")
    writer = record.get("written_model")
    if writer is not None:
        _verified_file(path.parent, writer)
    if status != "UNTESTED":
        native = _json(_verified_file(path.parent, record.get("native_return")))
        request = _json(_verified_file(path.parent, {"path": "request.json", "sha256": record["request_sha256"]}))
        if (any(native.get(k) != record.get(k) for k in ("status", "stage", "written_model", "request_sha256"))
                or any(request.get(k) != record.get(k)
                       for k in ("source_model_sha256", "seed_model_sha256", "geometry_phil_sha256"))):
            raise ValueError("Native return and request disagree with the recovery receipt")
        if status == "WRITTEN_GEOMETRY_PASS" and (not writer or native.get("stage") != "written_geometry"):
            raise ValueError("Written geometry pass requires its measured coordinate writer")
    return matches[0], {"status": status, "record_sha256": file_sha256(path), "stage": record.get("stage"),
                        "reason": record.get("reason"), "written_model_sha256": writer["sha256"] if writer else None}


def _verified_file(root, ref):
    if not isinstance(ref, dict) or not isinstance(ref.get("path"), str):
        raise ValueError("A file reference requires a relative path and a SHA-256 fingerprint")
    path = path_in(root, ref["path"])
    if file_sha256(path) != ref.get("sha256"):
        raise ValueError(f"File fingerprint differs from the declared reference: {ref['path']}")
    return path


def sticky_note(decision, radius):
    """Coverage concerns the tips. An empty search cannot support assembly."""
    rows = [row.get("sticky_end_inspection") or {} for row in decision["assignments"]]
    if not rows:
        return ""
    checked = [r for r in rows if r.get("status") == "measured" and r.get("complete_end_coverage")]
    with_images = sum(bool(r["interfaces"]) for r in checked)
    if not checked:
        return "Sticky ends · full coverage unassessed"
    scope = f"within {radius:g} Å"
    note = (f"{with_images}/{len(checked)} measured assignments have candidate images {scope}. "
            "Check both tips in one image." if with_images else
            f"0 interfaces {scope} across {len(checked)} measured assignments. Revisit placement.")
    if len(checked) != len(rows):
        note += f" Full coverage unassessed for {len(rows) - len(checked)}."
    return "Sticky ends · " + note


def show_sticky(root, packet):
    note = sticky_note(_json(path_in(root, packet["repair_decision"])), packet["settings"]["sticky_radius"])
    if note:
        print(note)


def _sticky_readback(junctions, source_digest, seed_digest):
    if (junctions["source_model"]["sha256"] != source_digest
            or junctions["seed"]["written_model"]["sha256"] != seed_digest):
        raise ValueError("Sticky-interface measurements belong to a different parent or seed")
    ends = junctions["sticky_ends"]
    result = {"status": ends["status"], "seed_sha256": seed_digest,
              "complete_end_coverage": ends.get("complete_end_coverage", False), "interfaces": []}
    contacts = ends.get("topostitch", {}).get("contact_assessment")
    if not contacts:
        return result
    carrier = ends["carrier"]
    if (carrier["source_sha256"] != seed_digest
            or contacts["source_model_sha256"] != carrier["carrier_sha256"]):
        raise ValueError("Sticky-interface carrier disagrees with its coordinate seed")
    for interface in contacts["candidates"]:
        distances = [bond["authoritative_observed"] for pair in interface["residue_pairs"]
                     for bond in pair["bonds"] if bond.get("authoritative_observed") is not None]
        result["interfaces"].append({"ends": interface["ends"], "image": interface["target_image"]["operator_xyz"],
                                     "measured_contacts": len(distances), "below_2_2_A": sum(d < 2.2 for d in distances),
                                     "minimum_A": min(distances, default=None), "maximum_A": max(distances, default=None)})
    return result


def _next_trial(trials, sites):
    if not trials:
        return {"action": "REVIEW_REGISTER_INPUTS", "trial_index": None}
    for index, trial in enumerate(trials):
        if trial["action"] in ("PARENT_CONTROL", "ALTERNATIVE_ARM_ASSIGNMENT"):
            continue
        outcomes = {rec["status"] for rec in trial["recoveries"]}
        if {"WRITTEN_GEOMETRY_PASS", "MEASURED_GEOMETRY_HOLD"}.issubset(outcomes):
            action = "REVIEW_CONFLICTING_RETURNS"
        elif "WRITTEN_GEOMETRY_PASS" in outcomes:
            action = "COMPARE_MATCHED_REFINEMENT"
        elif "MEASURED_GEOMETRY_HOLD" in outcomes:
            continue
        else:
            action = trial["action"]
        return {"action": action, "trial_index": index}
    return {"action": "INSPECT_LOCAL_TRACE" if sites else "KEEP_PARENT", "trial_index": None}


def decide(root, packet, recoveries=()):
    from .nick_register import _material_key, _phosphate_effects, _terminals

    members = {m["path"]: m for m in packet["files"]}

    def checked(rel):
        ref = members.get(rel)
        if ref is None:
            raise ValueError(f"Missing packet fingerprint for {rel}")
        p = path_in(root, rel)
        if p.stat().st_size != ref["bytes"] or file_sha256(p) != ref["sha256"]:
            raise ValueError(f"Packet member changed: {rel}")
        return p

    inputs = packet["inputs"]
    for ref in (*inputs.values(), *(h["input"] for h in packet["hypotheses"])):
        if ref != members.get(ref["path"]):
            raise ValueError("The declared input disagrees with the packet inventory")
        checked(ref["path"])
    scan = _json(checked(packet["scan"]))
    ledger = _json(checked(inputs["ledger"]["path"]))
    parent = inputs["model"]
    if (ledger["model_sha256"] != parent["sha256"] or scan["sources"]["model"]["sha256"] != parent["sha256"]
            or scan["sources"]["coefficients"]["sha256"] != inputs["map"]["sha256"]):
        raise ValueError("The ledger, model and signed-map scan do not identify the same inputs")
    orders = {h["hypothesis"]: h for h in packet["hypotheses"]}
    flags = [s for s in scan["sites"] if s["negative_at_p"]]
    assignments, groups = [], {}
    effects = defaultdict(set)
    source_states = {}
    cut_sites = set()
    for row in packet["candidates"]:
        action = row["status"]
        entry = {"label": row["label"], "status": action, "trial_key": None, "reason": row.get("reason")}
        assignments.append(entry)
        if action == "INAPPLICABLE_TRACKS":
            continue
        preview = _json(checked(row["links"]["Preview"]))
        h = orders[row["hypothesis"]]
        pins = {"model": parent, "ledger": inputs["ledger"], "target": h["input"]}
        if (any(preview["sources"][k]["sha256"] != pin["sha256"] for k,pin in pins.items())
                or preview["target_centre_start"] != h["centre_start"] or preview["rod_shift"] != row["rod_shift"]):
            raise ValueError("The preview does not belong to the declared inputs and rod assignment")
        if action != "SEED_FOR_GEOMETRY_REVIEW":
            continue
        source_ends, target_ends = _terminals(preview, ledger)
        key = _material_key(preview, target_ends)
        if key != row["fixed_site_chemistry_sha256"]:
            raise ValueError("Physical assignment fingerprint differs from the measured preview")
        entry["trial_key"] = key
        site_effects = _phosphate_effects(preview, flags, source_ends)
        nominated = set()
        for f in site_effects:
            if not f["conformer_selected"]:
                continue
            site = tuple(f["model"])
            effects[site, f["altloc"]].add(f["target_state"])
            source_states[site, f["altloc"]] = f["source_state"]
            if f["source_state"] == "internal_P" and f["target_state"] == "five_prime_OH":
                nominated.add(site)
        cut_sites.update(nominated)
        seed = _json(checked(row["links"]["Seed geometry"]))
        model_member = row["links"]["Seed coordinates"]
        checked(model_member)
        seed_sha = seed["written_model"]["sha256"]
        if (seed_sha != members[model_member]["sha256"] or seed["sources"] != preview["sources"]
                or seed["centre_start"] != preview["target_centre_start"] or seed["rod_shift"] != preview["rod_shift"]):
            raise ValueError("Written seed does not match the preview or coordinate fingerprint")
        if "Junctions" in row["links"]:
            junctions = _json(checked(row["links"]["Junctions"]))
            entry["sticky_end_inspection"] = _sticky_readback(junctions, parent["sha256"], seed_sha)
        if key in groups:
            group = groups[key]
            group["labels"].append(row["label"])
            if seed_sha not in group["seed_sha256s"]:
                group["seed_sha256s"].append(seed_sha)
            continue
        added = preview["new_edges"]
        removed = preview["removed_edges"]
        local = (len(added) == len(removed) == 1 and not preview["changed_bases"]
                 and all(e["source_drawing"][0][0] == e["source_drawing"][1][0] == ledger["centre"]
                         for e in (*added, *removed))
                 and not any(e["crossover"] for e in (*added, *removed)))
        if preview["same_material_on_fixed_sites"]:
            action = "PARENT_CONTROL"
        elif local:
            action = "TEST_LOCAL_CENTRE_CUT" if nominated else "COMPARE_ORDERED_CENTRE_CUT"
        elif nominated:
            action = "REBUILD_COUPLED_REGISTER"
        else:
            action = "ALTERNATIVE_ARM_ASSIGNMENT"
        groups[key] = {"key": key, "labels": [row["label"]], "action": action, "seed_sha256s": [seed_sha],
                       "target_centre_start": h["centre_start"], "rod_shift": preview["rod_shift"],
                       "changed_bases": preview["changed_bases"], "added_joins": len(added),
                       "removed_joins": len(removed), "new_crossovers": sum(e["crossover"] for e in added),
                       "new_joins": [{"model_sites": e["model_sites"], "crossover": e["crossover"],
                                      "O3_O5_A": e["raw_O3_O5_A"]} for e in added],
                       "nominated_sites": [list(s) for s in sorted(nominated)], "recoveries": []}
    priority = {"TEST_LOCAL_CENTRE_CUT": 0, "REBUILD_COUPLED_REGISTER": 1, "COMPARE_ORDERED_CENTRE_CUT": 2,
                "ALTERNATIVE_ARM_ASSIGNMENT": 3, "PARENT_CONTROL": 4}
    trials = sorted(groups.values(), key=lambda t: (priority[t["action"]], t["new_crossovers"], t["added_joins"],
                                                  t["changed_bases"], t["key"]))
    for path in recoveries:
        trial, result = _recovery(Path(path), trials, parent["sha256"])
        if result["record_sha256"] not in [r["record_sha256"] for r in trial["recoveries"]]:
            trial["recoveries"].append(result)
    sites = []
    for f in flags:
        site = (f["chain"], f["residue_number"], f["insertion_code"])
        states = effects[site, f["altloc"]]
        if not states:
            action = "CHECK_UNASSESSED_SITE"
        elif site in cut_sites and "five_prime_OH" in states:
            action = "COMPARE_CUT_AND_LOCAL_TRACE" if f["positive_lobe_in_shell"] else "COMPARE_PERMITTED_CUT"
        elif source_states.get((site, f["altloc"])) == "five_prime_P":
            action = "CHECK_TERMINAL_PHOSPHATE"
        else:
            action = "INSPECT_DISPLACED_BACKBONE" if f["positive_lobe_in_shell"] else "INSPECT_LOCAL_TRACE"
        sites.append({"model": list(site), "altloc": f["altloc"], "p_sigma": f["p_sigma"],
                      "shell_sigma": (f["nearby_positive_peak"] or {}).get("sigma"),
                      "positive_lobe": f["positive_lobe_in_shell"], "source_state": source_states.get((site, f["altloc"])),
                      "target_states": sorted(states), "action": action})
    next_step = _next_trial(trials, sites)
    return {"schema": "nasolve.register-triage/1", "parent": parent, "map": inputs["map"],
            "amplitude": scan["map"]["amplitude"], "phase": scan["map"]["phase"],
            "threshold_sigma": scan["threshold_sigma"], "assignments": assignments, "sites": sites,
            "trials": trials, "next": next_step, "adopted": False}


def followup(packet_path, recoveries=()):
    packet_path = Path(packet_path)
    packet = _json(packet_path)
    if packet.get("schema") != "nasolve.nick-register/1":
        raise ValueError("Supply the packet.json from a completed nick/register comparison")
    return decide(packet_path.parent, packet, recoveries)
