"""Bind an explicit seed choice to a reproducible three-way fixed-site review."""
import json
from pathlib import PurePosixPath
import re

from .campaign_records import read_record
from .campaigns import _canonical, _digest, _safe_relative
from .model_assessment import file_sha256
from .register_cyclic import compare_cyclic
from .topostitch_inspect import _unique_object


def _campaign_review(wrapper, paths, report):
    """Check the companion and the three supplied files. The old v2 review is provenance only."""
    source = wrapper.get("source")
    if (set(wrapper) != {"schema", "record_sha256", "source", "comparison"}
            or not isinstance(source, dict) or set(source) != {*paths, "review", "centre_start", "model_number"}
            or type(source["centre_start"]) is not int or source["centre_start"] != report["target_centre_start"]
            or type(source["model_number"]) is not int or source["model_number"] != report["model_number"]):
        raise ValueError("The campaign companion lacks a matching model and centre assignment")
    for role in (*paths, "review"):
        ref = source[role]
        if (not isinstance(ref, dict) or set(ref) != {"anchor", "relative_path", "sha256", "size"}
                or ref["anchor"] != "campaign" or type(ref["size"]) is not int or ref["size"] < 0
                or not isinstance(ref["sha256"], str) or not re.fullmatch("[0-9a-f]{64}", ref["sha256"])):
            raise ValueError(f"Unbound campaign comparison member: {role}")
        name = PurePosixPath(_safe_relative(ref["relative_path"], role)).name
        if role in paths:
            supplied = paths[role]
            if (name != supplied.name or ref["size"] != supplied.stat().st_size
                    or ref["sha256"] != report["sources"][role]["sha256"]):
                raise ValueError(f"The campaign comparison names a different {role}")
    return {"sha256": source["review"]["sha256"], "revalidated": False}


def _protections(sites):
    if (not isinstance(sites, list) or any(
            not isinstance(site, list) or len(site) != 2 or not isinstance(site[0], str)
            or type(site[1]) is not int or site[1] <= 0 for site in sites)):
        raise ValueError("Expected the protected drawing addresses from the cyclic comparison")
    return [f"{strand}:{position}" for strand, position in sites]


def replay_choice(model, ledger, target, file, *, centre_start, rod_shift, model_number):
    """Read and regenerate every candidate, including the unchosen alternatives and holds."""
    raw = file.read_bytes()
    packet = json.loads(raw, object_pairs_hook=_unique_object)
    if not isinstance(packet, dict):
        raise ValueError("Expected a cyclic register comparison")
    origin = {"file_name": file.name, "sha256": _digest(raw), "schema": packet.get("schema")}
    campaign = origin["schema"] == "nasolve.premr-rank-cyclic/1"
    if campaign:
        checked = read_record(file)
        if _canonical(checked) != _canonical(packet):
            raise ValueError("The campaign comparison changed during verification")
        origin["record_sha256"] = checked["record_sha256"]
        report = checked.get("comparison")
    else:
        report = packet
    if not isinstance(report, dict) or report.get("schema") != "nasolve.register-cyclic/1":
        raise ValueError("Supply a complete cyclic comparison from --cyclic --json or campaign --review-ranks")
    number = report.get("model_number")
    if (type(number) is not int or (model_number is not None and (type(model_number) is not int or model_number != number))
            or type(centre_start) is not int or report.get("target_centre_start") != centre_start
            or type(rod_shift) is not int or rod_shift not in (0, 1, 2)):
        raise ValueError("Choose a valid shift and the model number and centre start in the comparison")
    protected = _protections(report.get("protected_drawing_sites"))
    replay = compare_cyclic(model, ledger, target, centre_start=centre_start, model_number=number, protect=protected)
    if _canonical(report) != _canonical(replay):
        raise ValueError("The complete cyclic comparison does not reproduce from the supplied model, ledger and order")
    paths = {"model": model, "ledger": ledger, "target": target}
    review = _campaign_review(packet, paths, replay) if campaign else None
    row = replay["candidates"][rod_shift]
    if (row["rod_shift"] != rod_shift or row["status"] not in {"SAME_MATERIAL", "REVIEW_CENTRE_CUT", "REVIEW_REBUILD"}
            or row["protected_conflicts"]):
        raise ValueError(f"Cannot seed shift {rod_shift}: {row['status']}")
    return {"schema": "nasolve.fixed-track-seed-comparison/1", "comparison": origin, "campaign_review": review,
            "report_sha256": _digest(_canonical(replay)), "preview_sha256": _digest(_canonical(row["preview"])),
            "sources": replay["sources"], "model_number": number, "centre_start": centre_start,
            "protected_drawing_sites": replay["protected_drawing_sites"], "rod_shift": rod_shift,
            "degrees": row["degrees"], "candidate_status": row["status"], "material_sha256": row["material_sha256"]}


def verify_choice(file, link, preview):
    if file_sha256(file) != link["comparison"]["sha256"]:
        raise ValueError("The cyclic comparison changed during seed construction")
    if _digest(_canonical(preview)) != link["preview_sha256"]:
        raise ValueError("The seed preview differs from the selected cyclic assignment")


def inspect_choice(model, ledger, target, file, folder, *, centre_start, rod_shift, model_number=None):
    """Reopen an explicitly linked seed without generating or updating any member."""
    from .fixed_track_junctions import inspect_register_junctions
    from .fixed_track_register import preview_register
    from .fixed_track_seed import _coordinate_name
    from .premr_rank_review import interface_summary

    if file is None:
        raise ValueError("Seed inspection requires the original --comparison FILE")
    link = replay_choice(model, ledger, target, file, centre_start=centre_start, rod_shift=rod_shift,
                         model_number=model_number)
    preview = preview_register(model, ledger, target, centre_start=centre_start, rod_shift=rod_shift,
                               model_number=link["model_number"])
    verify_choice(file, link, preview)
    proof = folder / "comparison-link.json"
    receipt = folder / "seed.json"
    # Derive the only permitted coordinate member from the writer's fixed format.
    # Never follow a caller-controlled path from a receipt.
    coordinates = folder / _coordinate_name(model)
    members = (proof, receipt, coordinates)
    if any(p.is_symlink() or not p.is_file() for p in members):
        raise ValueError("Expected a complete checked seed with comparison-link.json and its original files")
    raw = proof.read_bytes()
    link["seed_receipt"] = {"file_name": receipt.name, "sha256": file_sha256(receipt)}
    link["written_model"] = {"file_name": coordinates.name, "sha256": file_sha256(coordinates)}
    if _canonical(json.loads(raw, object_pairs_hook=_unique_object)) != _canonical(link):
        raise ValueError("The saved comparison link does not match this choice, seed receipt and coordinate file")

    # The general junction reader can open older, less detailed receipts.
    # A linked choice must account for every changed edge, including same-arm ones.
    seed = json.loads(receipt.read_bytes(), object_pairs_hook=_unique_object)
    if not isinstance(seed, dict) or seed.get("written_model") != link["written_model"]:
        raise ValueError("The seed receipt names a different coordinate member")
    for key, edges in (("new_bridges", "new_edges"), ("written_joins", "directed_edges")):
        rows = seed.get(key)
        if (not isinstance(rows, list) or not all(isinstance(item, dict) for item in rows)
                or sorted(_canonical(item.get("target_edge")) for item in rows)
                != sorted(_canonical(item["target_linear"]) for item in preview[edges])):
            raise ValueError(f"The linked seed has incomplete or changed bridge records in {key}")

    junctions = inspect_register_junctions(model, preview, folder, sticky_radius=40.)
    written = junctions["seed"]
    if (written["receipt_sha256"] != link["seed_receipt"]["sha256"]
            or written["written_model"] != link["written_model"]):
        raise ValueError("The junction measurements refer to a different seed")
    for name, path in (("model", model), ("ledger", ledger), ("target", target)):
        if file_sha256(path) != link["sources"][name]["sha256"]:
            raise ValueError(f"The {name} changed during seed inspection")
    verify_choice(file, link, preview)
    if (proof.read_bytes() != raw or file_sha256(receipt) != link["seed_receipt"]["sha256"]
            or file_sha256(coordinates) != link["written_model"]["sha256"]):
        raise ValueError("The comparison link or written seed changed during inspection")
    return {"schema": "nasolve.fixed-track-seed-inspection/1", "status": "GEOMETRY_REVIEW_REQUIRED",
            "comparison_link_sha256": _digest(raw), "choice": link, "junctions": junctions,
            "interfaces": interface_summary(junctions["sticky_ends"])}
