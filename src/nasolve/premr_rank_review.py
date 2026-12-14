"""Inspect the ordered paths and crystal contacts of each written drawing-campaign rank."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from .campaign_process import exclusive_lock
from .campaign_records import path_in, read_record, write_record
from .fixed_track_junctions import inspect_register_junctions
from .model_assessment import file_sha256
from .pre_mr import verify_search
from .pre_mr_batch import physical_centre
from .register_doctor import assess


def _unassessed(reason):
    return {"status": "UNASSESSED", "action": "REVIEW_RANK_ATOM_COVERAGE", "reason": reason}


def interface_summary(sticky):
    """Compare both paired residues under the same candidate mate."""
    result = {"action": "REVIEW_END_INVENTORY", "radius_A": sticky.get("radius_A"),
              "candidates": [], "contact_sigma_limit": 4, "selected_mate": None}
    topo = sticky.get("topostitch")
    if not topo or sticky.get("status") != "measured" or not sticky.get("candidate_images_match_authoritative_cell"):
        return result
    ends = {row["end_id"] for row in topo["periodic_screening"]["ends"]}
    covered = set()
    for edge in topo["contact_assessment"]["candidates"]:
        groups = edge["residue_pairs"]
        bonds = [b for g in groups for b in g.get("bonds", [])]
        measured = [b for b in bonds if b.get("authoritative_observed") is not None and
                    b.get("reference_ideal") is not None and (b.get("reference_sigma") or 0) > 0]
        values = [b["authoritative_observed"] for b in measured]
        inside = sum(abs(b["authoritative_observed"] - b["reference_ideal"]) <=
                     4 * b["reference_sigma"] for b in measured)
        complete = (len(groups) == 2 and all(g.get("bonds") for g in groups)
                    and len(measured) == len(bonds) and inside == len(bonds))
        if complete:
            covered.update(edge["ends"])
        result["candidates"].append({"ends": edge["ends"], "operator": edge["target_image"]["operator_xyz"],
                                     "distance_range_A": [min(values), max(values)] if values else None,
                                     "measured_bonds": len(values), "within_reference_widths": inside,
                                     "passes_distance_screen": complete})
    if sticky.get("complete_end_coverage") and ends:
        result["action"] = ("INSPECT_END_ASSIGNMENT_AND_DENSITY" if ends == covered else "REVIEW_CRYSTAL_CONTACTS")
    result["ends_without_passing_candidate"] = sorted(ends - covered)
    return result


def _file(root, ref):
    path = path_in(root, ref["relative_path"])
    if not path.is_file() or file_sha256(path) != ref["sha256"]:
        raise ValueError(f"The placed-rank source file changed: {ref['relative_path']}")
    return path


def _doctor(stage, primary, setup, model, role):
    sources = setup["sources"]
    layout_path = _file(primary, sources["layout.json"])
    layout = json.loads(layout_path.read_bytes())
    target = _file(primary, setup["target"])
    if layout.get("schema") == "nasolve.duplex-layout/1":
        drawing = layout_path
        centre = physical_centre(target, layout_path, axes=layout["axes"])
        starts = {centre: 1}
        kwargs = {"axes": layout["axes"], "centre": centre, "target_starts": starts}
    else:
        drawing = _file(primary, sources["drawing.json"])
        starts = layout["drawing"]["starts"]
        kwargs = {"axes": layout["axes"], "target_starts": starts, "accepted": layout["drawing"]["accepted_issues"]}
    if role == "whole":
        kwargs["source_starts"] = starts
    folder = stage / "strand-review"
    review = assess(model, drawing, target, out=folder, **kwargs)
    summary = {"action": review["action"], "doctor": "strand-review/doctor.json"}
    if review["action"] != "MEASURE_DIFFERENCE_MAP":
        return {**summary, "whole_model_contacts": _unassessed("A complete physical strand correspondence is required.")}
    if not review.get("construction"):
        return {**summary, "action": "REVIEW_RANK_ATOM_COVERAGE",
                "whole_model_contacts": _unassessed("The strand assessment did not supply its identity construction.")}
    construction = path_in(folder, review["construction"])
    if file_sha256(construction) != review["construction_sha256"]:
        raise ValueError("The newly written identity construction differs from the assessment")
    refs = json.loads(construction.read_bytes())["artifacts"]
    def checked(key):
        ref = refs[key]
        return _file(construction.parent, {"relative_path":ref["path"], "sha256":ref["sha256"]})
    preview = json.loads(checked("identity_preview").read_bytes())
    if not preview["same_material_on_fixed_sites"] or preview["new_edges"] or preview["removed_edges"] or preview["changed_bases"]:
        return {**summary, "action": "REVIEW_CHANGED_IDENTITY",
                "whole_model_contacts": _unassessed("The proposed mapping changes the physical strand inventory.")}
    try:
        from .premr_rank_contacts import rank_contacts
        atoms = rank_contacts(model, preview, checked("ledger"))
        write_record(stage / "nucleotide-contacts.json", atoms)
        contacts = {k: atoms[k] for k in ("status", "action", "cutoff_A", "nucleotide_residues",
                    "occupied_nucleotide_heavy_atoms", "omitted", "asu_count", "periodic_directed_count")}
        contacts["receipt"] = "nucleotide-contacts.json"
        if "reason" in atoms:
            contacts["reason"] = atoms["reason"]
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        contacts = _unassessed(str(exc))
    try:
        junctions = inspect_register_junctions(model, preview, checked("seed_receipt").parent, sticky_radius=40.)
        write_record(stage / "junctions.json", junctions)
        sticky = interface_summary(junctions["sticky_ends"])
        summary.update(junctions="junctions.json", crossovers=junctions["summary"])
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        sticky = {"action": "REVIEW_END_INVENTORY", "reason": str(exc)}
    action = sticky["action"] if contacts["action"] == "CONTACT_SCREEN_CLEAR" else contacts["action"]
    return {**summary, "action": action, "register_action": review["action"],
            "whole_model_contacts": contacts, "sticky_ends": sticky}


def _review_one(folder, case_root, setup, model, source):
    if folder.exists():
        record = read_record(path_in(folder, "review.json"))
        if record.get("schema") != "nasolve.premr-rank-review/2" or record["source"] != source:
            raise ValueError("The saved rank review belongs to different placement or design evidence")
        for ref in record["files"]:
            _file(folder, ref)
        return record
    folder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        stage = Path(tmp) / "review"
        stage.mkdir()
        details = {"action": source["initial_action"], "reason": "Native placement or pose needs review",
                   "whole_model_contacts": _unassessed("A complete checked placement is required.")}
        if source["initial_action"] in {"INSPECT_COMPLETE_RANK", "REVIEW_DISCONNECTED_STRANDS",
                                       "CONSTRUCT_PHYSICAL_STRANDS", "REVIEW_UNMEASURED_CONNECTIONS"}:
            try:
                details = _doctor(stage, case_root, setup, model, source["role"])
            except (ImportError, OSError, RuntimeError, ValueError) as exc:
                details = {"action": "REVIEW_RANK_GEOMETRY", "reason": str(exc), "whole_model_contacts": _unassessed(str(exc))}
        files = [{"relative_path": p.relative_to(stage).as_posix(), "sha256": file_sha256(p)}
                 for p in sorted(stage.rglob("*")) if p.is_file() and not p.name.startswith(".")]
        record = write_record(stage / "review.json", {"schema": "nasolve.premr-rank-review/2", "source": source,
                              "files": files, "selected_rank": None, "diffraction_recomputed": False,
                              "map_use": "Placement maps retained. No difference-map coefficients used.", **details})
        stage.rename(folder)
    return record


def review_ranks(root, progress, requested):
    """Reopen an immutable review or write a fresh one for each numbered placement."""
    root = Path(root)
    result = []
    with exclusive_lock(root / ".rank-reviews.lock"):
        for case, roles in progress["datasets"].items():
            if requested and case not in requested:
                continue
            for role, state in roles.items():
                ranks = state.get("result", {}).get("ranks", [])
                if not ranks:
                    continue
                native = path_in(root, state["native_packet"])
                number = state["run"]
                primary = path_in(root, f"cases/{case}/duplexes")
                setup = verify_search(primary)
                for rank in ranks:
                    if not rank.get("model"):
                        continue
                    model = _file(native, rank["model"])
                    rel = f"rank-reviews/v2/{case}/{role}/run_{number:03d}/rank_{rank['rank']:03d}"
                    folder = path_in(root, rel)
                    source = {"setup_sha256": file_sha256(primary / "setup.json"), "numbered_result_sha256":
                              file_sha256(path_in(native, f"searches/run_{number:03d}/result.json")),
                              "model_sha256": rank["model"]["sha256"], "target_sha256": setup["target"]["sha256"],
                              "map_sha256": rank["map"]["sha256"] if rank.get("map") else None,
                              "initial_action": rank["action"], "case": case, "role": role, "run": number, "rank": rank["rank"]}
                    record = _review_one(folder, primary, setup, model, source)
                    result.append({"case": case, "role": role, "run": number, "rank": rank["rank"],
                                   "action": record["action"], "receipt": rel + "/review.json",
                                   "sha256": file_sha256(folder / "review.json")})
    return result
