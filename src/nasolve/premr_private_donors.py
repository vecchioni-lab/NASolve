"""End-of-pass, private donor advice for the drawing campaign."""
from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path

from .campaign_process import exclusive_lock
from .campaign_records import path_in, read_record, write_record
from .config import load_config
from .donor_arms import compare_arms
from .donor_arm_report import save_arm_page
from .model_assessment import file_sha256
from .pre_mr import verify_search
from .private_mr_donors import birch_review, checked_review, design, read_library, shape_sha, store_donor, manual_sources


def add_options(parser):
    import argparse
    from .birch_sources import add_source_options
    add_source_options(parser)
    parser.add_argument("--exclude", action="append", default=[], metavar="NAME",
                        help="with --source-audit FILE --original-only, withhold a named source (new campaign only)")
    parser.add_argument("--private-donors", action=argparse.BooleanOptionalAction, default=None,
                        help="use the local reviewed donor library after this pass (new campaign default: on)")
    parser.add_argument("--donor-library", type=Path,
                        help="private library root; defaults to NASOLVE_PRIVATE_DONOR_LIBRARY or this campaign")
    parser.add_argument("--birch-library", type=Path, help="read-only Birch collection to check for catalogued manual structures")
    parser.add_argument("--reviewed-donor", nargs=3, action="append", metavar=("CASE","MODEL","REVIEW"),
                        help="contribute an inspected final model with its source case and signed-off local review")
    parser.add_argument("--donor-anchor", nargs=2, action="append", metavar=("NAME","ROOT"),
                        help="bind an explicit local model-source anchor for this Birch collection")
    parser.add_argument("--previous-donor", nargs=3, action="append", metavar=("CASE","MODEL","EVIDENCE"),
                        help="record a separately reviewed earlier trial of this donor on the named recipient")
    parser.add_argument("--birch-donor", nargs=2, action="append", metavar=("COLLECTION","NAME"),
                        help="include this explicit measured source from a local checked Birch collection")


def _preference(root, parent_digest, default, requested, *, persist=True):
    path = path_in(root,"private-donor-policy.json")
    if path.exists():
        prior = read_record(path)
        if prior.get("schema") != "nasolve.private-mr-policy/1" or prior.get("plan_sha256") != parent_digest:
            raise ValueError("This private library setting belongs to a different campaign.")
        enabled = prior["enabled"]
    else:
        enabled = default
    if requested is not None:
        enabled = requested
    if type(enabled) is not bool:
        raise ValueError("private_donors must be true or false.")
    if persist and (not path.exists() or prior["enabled"] != enabled):
        write_record(path,{"schema":"nasolve.private-mr-policy/1", "plan_sha256":parent_digest,
                           "enabled":enabled},replace=path.exists())
    return enabled


def remember_policy(root, plan, requested, *, published=None):
    """Save only the campaign's choice and apply the current user's privacy preference."""
    from .premr_birch_sources import PLAN, WORKFLOW, binding
    selected = binding(plan, PLAN)
    default = json.loads(path_in(root,"request.json").read_bytes()).get("private_donors", True)
    # A workflow pause can have been saved while the placements lock was
    # busy. Check the bound wrapper even on a direct placements resume.
    owner = published or root
    if owner.name == "placements" and (owner.parent / "workflow.json").exists():
        outer = read_record(path_in(owner.parent, "workflow.json"))
        if (binding(outer, WORKFLOW) != selected or outer.get("execution") != owner.name
                or outer.get("request_sha256") != plan["request_sha256"]):
            raise ValueError("The drawing workflow does not match these placements.")
        if not _preference(owner.parent, outer["record_sha256"], outer.get("private_donors", True),
                           None, persist=False):
            if requested:
                raise ValueError("Private donors are paused. Re-enable them on the enclosing workflow.")
            requested = False
    elif selected and selected["owner"] == "workflow":
        raise ValueError("Keep these audited placements with their enclosing drawing workflow.")
    campaign_enabled = _preference(root, plan["record_sha256"], default, requested)
    return campaign_enabled and load_config().private_donors


def workflow_preference(root, workflow, requested):
    return _preference(root, workflow["record_sha256"], workflow.get("private_donors", True), requested)


def remember_locations(root, args):
    # Paths are operator-declared runtime roots. Save relative hints separate
    # from execution/target logs and allow rebinding after relocation.
    file = path_in(root, "private-donor-locations.json")
    if file.exists():
        saved = read_record(file)
        if saved.get("schema") != "nasolve.private-mr-locations/1":
            raise ValueError("Unrecognized private donor locations.")
    else:
        saved = {}
    supplied = getattr(args,"donor_library",None)
    anchors = dict(saved.get("anchors",{}))
    incoming = getattr(args, "donor_anchor", None) or []
    if len(dict(incoming)) != len(incoming):
        raise ValueError("Bind each private Birch source anchor once.")
    for name, location in incoming:
        anchors[name] = os.path.relpath(Path(location).expanduser().absolute(), root)
    birch = saved.get("birch")
    supplied_birch = getattr(args, "birch_library", None)
    if supplied_birch:
        birch = os.path.relpath(Path(supplied_birch).expanduser().absolute(), root)
    hint = saved.get("library")
    if supplied:
        hint = os.path.relpath(Path(supplied).expanduser().absolute(),root)
    if (supplied or incoming or supplied_birch) and (hint != saved.get("library") or birch != saved.get("birch") or anchors != saved.get("anchors",{})):
        write_record(file,{"schema":"nasolve.private-mr-locations/1","library":hint,"birch":birch,"anchors":anchors},
                     replace=file.exists())
    return hint, birch, anchors


def library_settings(root, args):
    hint, birch, anchors = remember_locations(root, None)
    library = root/hint if hint else Path(os.environ.get("NASOLVE_PRIVATE_DONOR_LIBRARY") or root/"private-library")
    source = root/birch if birch else None
    if source is None and os.environ.get("NASOLVE_BIRCH_LIBRARY"):
        source = Path(os.environ["NASOLVE_BIRCH_LIBRARY"])
    if (library/"motifs.json").exists() or (library/"index.json").exists():
        # An existing curated collection remains read-only.
        source = source or library
        library = root/"private-library"
    return library, source, [(name,root/location) for name,location in anchors.items()]


def review_inputs(root, cases, explicit):
    inputs = list(explicit)
    for case in cases:
        directory = path_in(root, f"cases/{case}/reviewed-donor")
        receipt = path_in(directory, "review.json")
        if receipt.is_file():
            inputs.append((case, None, receipt))
    return inputs


def _pass_finished(datasets):
    for roles in datasets.values():
        for role, state in roles.items():
            if role == "whole" and state["status"] == "PENDING" and not roles["duplexes"].get("result",{}).get("fallback_reason"):
                continue
            if state["status"] in {"PENDING","STARTING","RUNNING","VERIFY_NATIVE_OWNER","BUILDING"}:
                return False
    return True


def _target(root, key, roles):
    packet = path_in(root,f"cases/{key}/duplexes")
    if not (packet/"setup.json").is_file():
        return None
    setup = verify_search(packet)
    target = path_in(packet,setup["target"]["relative_path"])
    layout = path_in(packet,setup["sources"]["layout.json"]["relative_path"])
    used = set()
    raw = set()
    decisions = []
    for role, state in roles.items():
        if not state.get("attempts") and not state.get("run"):
            continue
        # Bind previous inputs and their measured scaffold/source bytes, even
        # when a previous recipient-specific rethread changed the final body.
        previous = path_in(root,state.get("native_packet",f"cases/{key}/{role}"))
        if (previous/"setup.json").is_file():
            settings = verify_search(previous)
            for body in settings["bodies"]:
                used.add(body["model"]["sha256"])
                used.add(shape_sha(path_in(previous,body["model"]["relative_path"])))
            used.update(src["sha256"] for src in settings.get("sources",{}).values())
            scaffold = settings.get("scaffold_source")
            if isinstance(scaffold, dict) and scaffold.get("template_sha256"):
                used.add(scaffold["template_sha256"])
            if isinstance(scaffold,dict) and "template.cif.gz" in settings.get("sources",{}):
                from .pre_mr_scaffold import _read_template
                member=path_in(previous,settings["sources"]["template.cif.gz"]["relative_path"])
                used.add(sha256(_read_template(member)).hexdigest())
        for rank in state.get("result",{}).get("ranks",[]):
            if rank.get("model"):
                raw.add(rank["model"]["sha256"])
                raw.add(shape_sha(path_in(previous,rank["model"]["relative_path"])))
            decisions.append(rank["action"])
        if state.get("result",{}).get("fallback_reason"):
            decisions.append(state["result"]["fallback_reason"])
    statuses = {r["status"] for r in roles.values()}
    failed = any(s in statuses for s in ("NATIVE_FAILED","NO_PLACEMENT","TIMED_OUT","INTERRUPTED"))
    held = failed or any(s.endswith("_REVIEW") for s in statuses) or any(
        d.startswith(("REVIEW_", "ALL_WRITTEN_", "NO_ACCEPTED_")) for d in decisions)
    return {"setup":setup, "design":design(target,layout), "used":used, "raw":raw,
            "state":"FAILED_OR_HELD" if held else "PLACED_AWAITING_REVIEW"}


def _ancestry(donor, by_model):
    seen = set()
    parents = set()
    cycle = False
    def visit(model, trail):
        nonlocal cycle
        if model in trail:
            cycle = True
            return
        if model in seen:
            return
        seen.add(model)
        for source in by_model.get(model, ()):
            if source["observations_sha256"]:
                parents.add(source["observations_sha256"])
            for previous in source["ancestors"]:
                parents.add(previous["observations_sha256"])
                visit(previous["model_sha256"], trail | {model})
    visit(donor["model_sha256"],set())
    return parents, cycle


def _relation(target, donor):
    current, previous = target, donor["design"]
    if donor["source"] == "catalogued_manual_model":
        from .private_mr_donors import order_relation
        if order_relation(previous["order"],current) and order_relation(donor["crystal"]["coordinate_order"],current):
            return "REVIEW_MEASURED_CHAIN_MAPPING_AND_CENTRE_CUT"
        return None
    if current["path_sha256"] != previous["path_sha256"] or current["five_prime"] != previous["five_prime"]:
        return None
    if donor.get("written_order") == "CENTRE_CUT_DIFFERS" and current["order"] == previous["order"]:
        return "REVIEW_MEASURED_CHAIN_MAPPING_AND_CENTRE_CUT"
    if current["order"] == previous["order"] and current["layout_sha256"] == previous["layout_sha256"]:
        return "SAME_REGISTERED_DESIGN"
    if current["order"] == previous["order"]:
        return "REVIEW_PAIR_AND_JUNCTION_REGISTER"
    return "RETHREAD_TARGET_OLIGOS_AND_REVIEW_JUNCTIONS"


def _mixed_donors(root, args, cases, raw):
    library, birch, anchors=library_settings(root,args)
    admissions=[]
    new=[]
    for case, model, review in review_inputs(root,cases,args.reviewed_donor or ()):
        if case not in cases or cases[case] is None:
            raise ValueError("Choose a source crystal with a verified original search packet.")
        try:
            if model is None:
                record = json.loads(review.read_bytes())
                model = path_in(review.parent, record["coordinates"])
            source = cases[case]
            info = checked_review(case, Path(model), Path(review), source["setup"], source["design"], raw)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            admissions.append({"case":case,"status":"DONOR_HELD","reason":str(exc)})
            continue
        new.append((Path(model),info))
    for collection, name in args.birch_donor or ():
        new.append(birch_review(collection,name))
    if new:
        library.mkdir(parents=True, exist_ok=True)
        with exclusive_lock(library/".reviewed-mr-contribution.lock"):
            for model,info in new:
                key=store_donor(library,model,info)
                admissions.append({"case":info["case"],"key":key,"status":"REVIEWED_COORDINATES_REGISTERED"})
    donors=read_library(library)
    manual, holds=manual_sources(birch, anchors) if birch else ([],[])
    donors.extend(manual)
    admissions.extend(holds)
    return donors, admissions


def advice(root, args):
    """Read the live policy first. An opt-out returns before even resolving the catalogue."""
    with exclusive_lock(root.parent / ("." + root.name + ".premr-campaign.lock")):
        plan=read_record(path_in(root,"plan.json"))
        if not remember_policy(root,plan,None):
            return {"enabled":False}
        progress=read_record(path_in(root,"progress.json"))
        if progress["plan_sha256"] != plan["record_sha256"]:
            raise ValueError("The private donor review requires this campaign's frozen progress.")
        if not _pass_finished(progress["datasets"]):
            return {"enabled":True, "status":"AWAITING_FIRST_PASS"}
        cases={key:_target(root,key,roles) for key,roles in progress["datasets"].items()}
        raw=set().union(*(item["raw"] for item in cases.values() if item))
        from .premr_birch_sources import PLAN, binding, verified
        selected = binding(plan, PLAN)
        if selected:
            donors = verified(root, selected, measure=True)
            admissions = [{"case": d["case"], "key": d["key"], "status": "AUDITED_ORIGINAL"} for d in donors]
        else:
            donors, admissions = _mixed_donors(root, args, cases, raw)
        history=previous_trials(root,args.previous_donor or [],cases)
        by_model={}
        for donor in donors:
            by_model.setdefault(donor["model_sha256"],[]).append(donor)
        targets={}
        for case in sorted(cases,key=lambda k: 2 if cases[k] is None else 0 if cases[k]["state"]=="FAILED_OR_HELD" else 1):
            recipient=cases[case]
            if recipient is None:
                targets[case]={"state":"PREPARATION_REVIEW","candidates":[]}
                continue
            setup=recipient["setup"]
            data=setup["work_selection"]
            item={"state":recipient["state"],"candidates":[], "exclusions":[],
                  "receiving_crystal":{"space_group":setup["observations"]["space_group"],
                  "cell":setup["observations"]["cell"],"design_nucleotides":setup["target_nucleotides"],
                  "target_copies":setup["target_copies"],"source_sha256":data["source_sha256"],
                  "flag_assignments_sha256":data["flag_assignments_sha256"], "work":data["work"],"withheld":data["withheld"]}}
            targets[case]=item
            if any(d["source"] == "reviewed_campaign_model" and d["observations_sha256"] == data["source_sha256"] for d in donors):
                item["state"]="REVIEWED_SOURCE"
                continue
            nominated=set()
            for donor in donors:
                relation=_relation(recipient["design"],donor)
                parents,cycle=_ancestry(donor,by_model)
                model=donor["model_sha256"]
                reason=None
                shape = donor["shape_sha256"]
                if cycle:
                    reason="CIRCULAR_LINEAGE"
                elif selected and case.casefold() in {n.casefold() for n in (donor["case"], *donor["aliases"])}:
                    reason="OWN_CRYSTAL_OR_DESCENDANT"
                elif case in (donor["case"],*donor.get("aliases",())) or data["source_sha256"] in parents:
                    reason="OWN_CRYSTAL_OR_DESCENDANT"
                elif donor["observations_sha256"] is None and same_frame(donor["crystal"], setup["observations"]):
                    reason="POSSIBLE_SOURCE_CRYSTAL"
                elif model in raw or shape in raw:
                    reason="UNRESOLVED_PLACEMENT"
                elif (model in recipient["used"] or shape in recipient["used"] or shape in nominated
                      or model in history.get(case,set()) or shape in history.get(case,set())):
                    reason="EQUIVALENT_DONOR_ALREADY_USED"
                elif relation is None:
                    reason="DIFFERENT_DIRECTED_TOPOLOGY"
                if reason:
                    item["exclusions"].append({"source":donor["case"],"reason":reason,"model_sha256":model})
                    continue
                nominated.add(shape)
                comparison = compare_arms(donor["design"].get("arm_profile"),
                                          recipient["design"].get("arm_profile"))
                comparison["source_context"] = {
                    "label": donor["case"], "model_sha256": model,
                    "space_group": donor["crystal"]["space_group"],
                    "asu_sugars": donor["crystal"]["asu_nucleotides"],
                    "design_nt": donor["design"]["nucleotides"],
                    "written_order": donor.get("written_order"),
                }
                comparison["recipient_context"] = {
                    "label": case, "space_group": setup["observations"]["space_group"],
                    "target_copies": setup["target_copies"], "design_nt": setup["target_nucleotides"],
                    "target_sha256": recipient["design"]["target_sha256"],
                    "layout_sha256": recipient["design"]["layout_sha256"],
                }
                item["candidates"].append({"source":donor["case"],"source_kind":donor["source"],"key":donor["key"],
                    "arm_comparison": comparison,
                    "relation":relation,"source_crystal":{k:v for k,v in donor["crystal"].items() if k!="coordinate_order"},
                    "source_design_nucleotides":donor["design"]["nucleotides"],"model_sha256":model,
                    "source_basis": donor["basis"], "review_sha256":donor["review_sha256"],"source_observations_sha256":donor["observations_sha256"],
                    "next":"Verify the physical site mapping and receiving ASU, then prepare a separate recipient work-only search."})
        result={"schema":"nasolve.private-mr-advice/1","enabled":True,"status":"CANDIDATES_FOR_REVIEW"
                if any(t["candidates"] for t in targets.values()) else "NO_COMPATIBLE_DONOR" if donors else "NO_REVIEWED_DONOR",
                "plan_sha256":plan["record_sha256"],"progress_sha256":progress["record_sha256"],
                "admissions":admissions,"target_order":sorted(targets,key=lambda name:{"FAILED_OR_HELD":0,"PLACED_AWAITING_REVIEW":1,"PREPARATION_REVIEW":2,"REVIEWED_SOURCE":3}[targets[name]["state"]]),
                "targets":targets,"searches_started":0}
        if selected:
            result["birch_selection"] = selected
        comparisons = [d["arm_comparison"] for case in result["target_order"]
                       for d in targets[case]["candidates"]]
        if comparisons:
            result["arm_report"] = save_arm_page(root, comparisons)
        key=sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()
        relative=f"donor-advice/{key}.json"
        file=path_in(root,relative)
        if file.exists():
            existing=read_record(file)
            if {k:v for k,v in existing.items() if k!="record_sha256"}!=result:
                raise ValueError("An earlier private advisory no longer matches its immutable content.")
        else:
            write_record(file,result)
        return {**result,"receipt":relative}


def same_frame(first, second):
    import gemmi
    a, b = (gemmi.find_spacegroup_by_name(s["space_group"]) for s in (first,second))
    # Only used for a possible self-match without a source observation hash.
    # A later screw-axis assignment can change the group but keep the same data.
    return (a.point_group_hm() == b.point_group_hm()
            and all(abs(x-y) < 0.02 for x, y in zip(first["cell"], second["cell"], strict=True)))


def previous_trials(root, supplied, cases):
    """Remember explicit outside attempts only as conservative exclusions. They never qualify a model."""
    folder = path_in(root,"private-donor-history")
    for name, model, evidence in supplied:
        if name not in cases or cases[name] is None:
            raise ValueError("Name the frozen recipient of the earlier donor trial.")
        if not Path(evidence).is_file() or not Path(evidence).stat().st_size:
            raise ValueError("The earlier donor trial needs a nonempty experiment receipt.")
        record={"schema":"nasolve.reviewed-previous-donor/1","case":name,
                "recipient_observations_sha256":cases[name]["setup"]["work_selection"]["source_sha256"],
                "model_sha256":file_sha256(Path(model)),"shape_sha256":shape_sha(Path(model)),
                "trial_evidence_sha256":file_sha256(Path(evidence))}
        key=sha256(json.dumps(record,sort_keys=True).encode()).hexdigest()
        path=path_in(folder,key+".json")
        if not path.exists():
            write_record(path,record)
    history={}
    if folder.exists():
        for name in sorted(folder.iterdir()):
            rec=read_record(path_in(folder,name.name))
            case=cases.get(rec["case"])
            if (rec.get("schema")!="nasolve.reviewed-previous-donor/1" or case is None
                    or rec["recipient_observations_sha256"]!=case["setup"]["work_selection"]["source_sha256"]):
                raise ValueError("A previous donor trial belongs to another receiving case.")
            history.setdefault(rec["case"],set()).update((rec["model_sha256"],rec["shape_sha256"]))
    return history
