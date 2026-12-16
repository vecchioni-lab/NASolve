"""Inspect the ordered paths and crystal contacts of each written drawing-campaign rank."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from .campaign_process import exclusive_lock
from .campaign_records import artifact, path_in, read_record, verify_artifact, write_record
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


def doctor_inputs(primary, setup, *, whole):
    """Bind the literal layout or reviewed NAPrep drawing to this packet's physical order."""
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
    if whole:
        kwargs["source_starts"] = starts
    return drawing, target, kwargs


def _doctor(stage, primary, setup, model, role):
    drawing, target, kwargs = doctor_inputs(primary, setup, whole=role == "whole")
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


def _cyclic_inputs(root, folder, record, primary, setup, model):
    """Follow the v2 doctor's identity construction back to the placed atoms and order."""
    doctor_path = path_in(folder, record["doctor"])
    doctor = json.loads(doctor_path.read_bytes())
    construction_path = _file(doctor_path.parent, {"relative_path": doctor["construction"],
                                                    "sha256": doctor["construction_sha256"]})
    construction = json.loads(construction_path.read_bytes())
    start = construction["source_centre_start"]
    number = construction["source_model_number"]
    if (doctor.get("schema") != "nasolve.register-doctor/1"
            or construction.get("schema") != "nasolve.drawn-register-construction/1"
            or doctor["action"] != record["register_action"] or construction["rod_shift"] != 0
            or type(start) is not int or type(number) is not int
            or start != construction["target_centre_start"] or start != doctor["source_centre_start"]
            or start != doctor["target_centre_start"]):
        raise ValueError("The placed-rank construction no longer describes the unchanged register")
    refs = construction["artifacts"]
    paths = {"review": folder / "review.json", "model": model,
             "target": path_in(primary, setup["target"]["relative_path"]),
             "ledger": path_in(construction_path.parent, refs["ledger"]["path"])}
    source = {key: artifact(root, path.relative_to(root).as_posix()) for key, path in paths.items()}
    if (any(source[key]["sha256"] != refs[key]["sha256"] for key in ("model", "target", "ledger"))
            or any(source[key]["sha256"] != record["source"][key + "_sha256"] for key in ("model", "target"))):
        raise ValueError("The cyclic review inputs differ from the placed-rank identity construction")
    return paths, {**source, "centre_start": start, "model_number": number}


def _cyclic_candidates(comparison):
    rows = comparison.get("candidates") if isinstance(comparison, dict) else None
    if (not isinstance(rows, list) or len(rows) != 3 or comparison.get("schema") != "nasolve.register-cyclic/1"
            or comparison.get("selected", False) is not None or comparison.get("coordinate_changes") is not False
            or any(not isinstance(row, dict) or type(row.get("degrees")) is not int
                   or not isinstance(row.get("status"), str) or not row["status"] for row in rows)
            or {row["degrees"] for row in rows} != {0, 120, 240}):
        raise ValueError("Expected three fixed-site comparisons without a selected register or coordinate changes")
    return [{"degrees": row["degrees"], "status": row["status"]} for row in rows]


def _cyclic_review(root, path, folder, record, primary, setup, model):
    """Add a separate comparison without changing the v2 rank action or any coordinate file."""
    if record.get("register_action") != "MEASURE_DIFFERENCE_MAP":
        if path.parent.exists():
            raise ValueError("The saved cyclic review has no matching identity construction")
        return {"status": "UNASSESSED",
                "reason": f"No complete unchanged strand correspondence ({record['action']})."}
    paths, source = _cyclic_inputs(root, folder, record, primary, setup, model)
    schema = "nasolve.premr-rank-cyclic/1"
    if path.parent.exists():
        saved = read_record(path)
        if saved.get("schema") != schema or saved.get("source") != source:
            raise ValueError("The saved cyclic review belongs to different rank or design evidence")
        candidates = _cyclic_candidates(saved["comparison"])
    else:
        try:
            from .register_cyclic import compare_cyclic
            comparison = compare_cyclic(model, paths["ledger"], paths["target"],
                                        centre_start=source["centre_start"], model_number=source["model_number"])
        except (ImportError, OSError, RuntimeError, ValueError) as exc:
            return {"status": "UNASSESSED", "reason": str(exc) or type(exc).__name__}
        finally:
            # A changed input is an integrity failure, even if the comparison itself refused it.
            for key in paths:
                verify_artifact(root, source[key])
        candidates = _cyclic_candidates(comparison)
        write_record(path, {"schema": schema, "source": source, "comparison": comparison})
    return {"status": "COMPARED", "receipt": path.relative_to(root).as_posix(),
            "sha256": file_sha256(path), "candidates": candidates,
            "html_argv": ["nasolve-register-preview",
                          *(source[key]["relative_path"] for key in ("model", "ledger", "target")),
                          "--cyclic", "--centre-start", str(source["centre_start"]),
                          "--model-number", str(source["model_number"]), "--html"]}


def rank_note(rank, setup, record):
    """Summarize only checked evidence, without choosing a mate or a register."""
    notes = []
    frame = rank.get("map_frame") or {}
    if frame.get("same_input_setting") is False:
        notes.append(f"Written {frame.get('space_group')} · indexed {setup['observations']['space_group']}")
    notes.extend(rank.get("problems") or [])
    crossings = record.get("crossovers", {})
    if crossings.get("crossover_count"):
        notes.append(f"{crossings['retained_physical_crossovers']}/{crossings['crossover_count']} "
                     "crossover identities retained")
    sticky = record.get("sticky_ends", {})
    if sticky.get("action") in {"REVIEW_CRYSTAL_CONTACTS", "INSPECT_END_ASSIGNMENT_AND_DENSITY"}:
        candidates = sticky["candidates"]
        if candidates:
            passed = sum(row["passes_distance_screen"] for row in candidates)
            notes.append(f"Sticky ends · {passed}/{len(candidates)} candidate images pass the distance screen")
        else:
            notes.append(f"Sticky ends · no candidate within {sticky['radius_A']:g} Å")
        if sticky["ends_without_passing_candidate"]:
            notes.append("Unresolved ends " + ", ".join(sticky["ends_without_passing_candidate"]))
    return " · ".join(notes)


def review_ranks(root, progress, requested, *, notes=None):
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
                    suffix = f"{case}/{role}/run_{number:03d}/rank_{rank['rank']:03d}"
                    rel = f"rank-reviews/v2/{suffix}"
                    cyclic = path_in(root, f"rank-reviews/cyclic-v1/{suffix}/comparison.json")
                    folder = path_in(root, rel)
                    if cyclic.parent.exists() and not folder.exists():
                        raise ValueError("The saved cyclic comparison is missing its original rank review")
                    source = {"setup_sha256": file_sha256(primary / "setup.json"), "numbered_result_sha256":
                              file_sha256(path_in(native, f"searches/run_{number:03d}/result.json")),
                              "model_sha256": rank["model"]["sha256"], "target_sha256": setup["target"]["sha256"],
                              "map_sha256": rank["map"]["sha256"] if rank.get("map") else None,
                              "initial_action": rank["action"], "case": case, "role": role, "run": number, "rank": rank["rank"]}
                    record = _review_one(folder, primary, setup, model, source)
                    companion = _cyclic_review(root, cyclic, folder, record, primary, setup, model)
                    if notes is not None:
                        notes[rel + "/review.json"] = rank_note(rank, setup, record)
                    result.append({"case": case, "role": role, "run": number, "rank": rank["rank"],
                                   "action": record["action"], "receipt": rel + "/review.json",
                                   "sha256": file_sha256(folder / "review.json"), "cyclic_review": companion})
    return result
