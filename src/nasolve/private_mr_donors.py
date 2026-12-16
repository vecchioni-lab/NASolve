"""Private, reviewed DNA shapes for local MR advice. No diffraction arrays enter this library."""
from __future__ import annotations

from hashlib import sha256
from itertools import groupby
from collections import Counter
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .campaign_records import path_in, read_record, write_record
from .birch_arms import check_crystal, manual_profile, template_measurement
from .donor_arms import drawing_profile
from .model_assessment import file_sha256
from .pre_mr_parts import _layout
from .pre_mr_templates import find_templates


def design(target, layout):
    """Compare directed strand paths and tip inventories in the checked drawing."""
    card = json.loads(layout.read_bytes())
    strands, arms = _layout(target, layout, card)
    paths = {c: [None] * len(s) for c, s in strands.items()}
    tips = []
    for index, arm in enumerate(arms):
        slots = {}
        for site in arm["sites"]:
            paths[site["strand"]][site["position"] - 1] = (index, site["side"])
            slots.setdefault(site["slot"], []).append(site["side"])
        occupied = [tuple(sorted(slots[i])) for i in sorted(slots)]
        directions = [edge for edge, _ in groupby(occupied)]
        tips.append(directions)
    # Cyclic axis naming can differ. Preserve strand direction, rail and tip
    # polarity. Lengths and individual bases are compared separately.
    centre_paths = [chain for chain, route in paths.items() if len(arms) == 3 and len({i for i, _ in route}) == 3]
    centre = centre_paths[0] if len(centre_paths) == 1 else None
    patterns = []
    for shift in range(len(arms)):
        routes = []
        for chain, sites in paths.items():
            route = tuple(( (i - shift) % len(arms), side) for (i, side), _ in groupby(sites))
            if chain == centre:
                if route[0] == route[-1]:
                    route = route[:-1]
                route = min(route[n:] + route[:n] for n in range(len(route)))
            routes.append(route)
        patterns.append(json.dumps([sorted(routes), tips[shift:] + tips[:shift]], separators=(",", ":")))
    layout_sha = file_sha256(layout)
    result = {"target_sha256": file_sha256(target), "layout_sha256": layout_sha,
            "order": strands, "centre": centre, "nucleotides": sum(map(len, strands.values())), "arms": len(arms),
            "path_sha256": sha256(min(patterns).encode()).hexdigest(),
            "five_prime": card["physical_five_prime"]}
    profile = drawing_profile(card, strands, arms, centre, patterns, layout_sha)
    if profile:
        result["arm_profile"] = profile
    return result


def crystal(model):
    import gemmi
    st = gemmi.read_structure(str(model))
    if len(st) != 1 or not st.cell.is_crystal() or st.find_spacegroup() is None:
        raise ValueError("The reviewed coordinates need a single crystal model with a unit cell and space group.")
    chains = {}
    for chain in st[0]:
        seq = "".join(r.name[-1] for r in chain if r.name in {"DA","DC","DG","DT"} and
                      any(atom.name.strip() == "C1'" for atom in r))
        if seq:
            if chain.name in chains:
                raise ValueError("The model repeats a DNA chain identifier.")
            chains[chain.name] = seq
    if not chains:
        raise ValueError("The reviewed coordinates contain no measured canonical DNA sugars.")
    return {"space_group": st.find_spacegroup().xhm(), "cell": list(st.cell.parameters),
            "asu_nucleotides": sum(map(len, chains.values())), "coordinate_order": chains}


def order_relation(observed, physical):
    """Match the literal outer oligos. Only the independently identified centre admits a change of cut."""
    measured = Counter(observed.values())
    expected = Counter(physical["order"].values())
    if measured == expected:
        return "LITERAL_STRANDS"
    centre = physical.get("centre")
    if centre is None:
        return None
    source = physical["order"][centre]
    expected.subtract([source])
    for other in measured:
        if len(other) == len(source) and other in source + source:
            remaining = measured.copy()
            remaining.subtract([other])
            if remaining == expected:
                return "CENTRE_CUT_DIFFERS"
    return None


def shape_sha(model):
    """Pose-specific occupied DNA sites. Header edits and reset B values do not erase a previous pose."""
    import gemmi
    structure = gemmi.read_structure(str(model))
    if len(structure) != 1:
        raise ValueError("A donor comparison requires a single coordinate model.")
    atoms = sorted((c.name, str(r.seqid), r.name, a.name.strip(), a.altloc,
                    round(a.pos.x,3), round(a.pos.y,3), round(a.pos.z,3))
                   for c in structure[0] for r in c if r.name in {"DA","DC","DG","DT"}
                   for a in r if a.element.name != "H")
    if not atoms:
        raise ValueError("A donor comparison requires measured DNA atoms.")
    return sha256(json.dumps(atoms,separators=(",",":")).encode()).hexdigest()


def _digest(value):
    import re
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def checked_review(case, model, review_file, setup, physical, raw_ranks):
    """A scientist's exact disposition applies only to the stated final model/crystal."""
    review = json.loads(review_file.read_bytes())
    parents = review.get("ancestors")
    if (review.get("schema") != "nasolve.private-mr-donor-review/1"
            or review.get("disposition") != "REVIEWED_SOLUTION_FOR_LOCAL_MR"
            or not all(isinstance(review.get(k), str) and review[k].strip() for k in ("reviewer", "basis"))
            or review.get("lineage_complete") is not True or not isinstance(parents, list)
            or not all(isinstance(a, dict) and _digest(a.get("observations_sha256"))
                       and _digest(a.get("model_sha256")) for a in parents)):
        raise ValueError("Supply an inspected solution, its reviewer and complete source ancestry.")
    observations = setup["work_selection"]["source_sha256"]
    digest = file_sha256(model)
    if (review.get("case") != case or review.get("model_sha256") != digest
            or review.get("observations_sha256") != observations
            or review.get("target_sha256") != physical["target_sha256"]):
        raise ValueError("The review differs from this crystal, its ordered strands or these coordinates.")
    pose_sha = shape_sha(model)
    if digest in raw_ranks or pose_sha in raw_ranks:
        raise ValueError("A raw ranked placement requires an independently refined and inspected model.")
    if any(a["model_sha256"] == digest for a in parents):
        raise ValueError("The proposed donor lists itself in its ancestry.")
    observed = crystal(model)
    import gemmi
    frame = setup["observations"]
    if (gemmi.find_spacegroup_by_name(frame["space_group"]).operations() !=
            gemmi.find_spacegroup_by_name(observed["space_group"]).operations() or
            not all(math.isclose(a,b,abs_tol=0.05) for a,b in zip(frame["cell"], observed["cell"], strict=True))):
        raise ValueError("The reviewed model belongs to a different crystal setting or cell.")
    if review.get("asu_nucleotides") != observed["asu_nucleotides"]:
        raise ValueError("The reviewed ASU nucleotide count differs from the written coordinates.")
    if observed["asu_nucleotides"] == physical["nucleotides"]:
        written_order = order_relation(observed["coordinate_order"],physical)
        if written_order is None:
            raise ValueError("The source model's measured strands differ from the supplied source order.")
    else:
        raise ValueError("A private checkpoint currently requires one complete physical DNA molecule in its ASU.")
    return {"source": "reviewed_campaign_model", "case": case, "observations_sha256": observations,
            "model_sha256": digest, "shape_sha256":pose_sha, "written_order":written_order, "design": physical, "crystal": observed, "ancestors": parents,
            "review_sha256": file_sha256(review_file), "reviewer": review["reviewer"], "basis": review["basis"]}


def template_design(root, row):
    """Read the selected design, linked measurements and any mapped end inventory."""
    card_file = path_in(root,row["card"]["relative_path"])
    if file_sha256(card_file) != row["card"]["sha256"]:
        raise ValueError("The local Birch donor card has changed.")
    card = json.loads(card_file.read_bytes())
    dep = card["deposit"]
    if dep["entry"] != row["entry"] or card["name"] != row["name"]:
        raise ValueError("The Birch accession and reviewed drawing disagree.")
    drawing = card["drawing"]
    target, layout = (path_in(card_file.parent, drawing[key]) for key in ("strands", "layout"))
    if any(file_sha256(f) != card["files"][f.name] for f in (target, layout)):
        raise ValueError("The measured donor's local layout or ordered strands changed.")
    physical = design(target, layout)
    if profile := physical.get("arm_profile"):
        profile.update(label=row["name"], entry=row["entry"], card_sha256=row["card"]["sha256"])
        if "arm_comparison" in row:
            profile["measurement"] = template_measurement(root, row, card, physical)
    return card, physical


def birch_review(collection, name):
    root = Path(collection).resolve(strict=True)
    entries = find_templates(root)
    selected = [r for r in entries if name in (r["name"], r["entry"], *r["equivalent_entries"])]
    if len(selected) != 1:
        raise ValueError("Choose a single verified local Birch drawing or accession.")
    row = selected[0]
    card, physical = template_design(root, row)
    dep = card["deposit"]
    model = path_in(root,dep["coordinates_from_collection_root"])
    if file_sha256(model) != dep["sha256"]:
        raise ValueError("The deposited coordinate checksum differs from the selected donor.")
    observed = crystal(model)
    if measured := physical.get("arm_profile", {}).get("measurement"):
        check_crystal(measured, dep["sha256"], observed)
    info = {"source": "published_birch_deposit", "case": row["entry"], "aliases": [row["name"], *row["equivalent_entries"]],
            "observations_sha256": None, "model_sha256": dep["sha256"], "shape_sha256":shape_sha(model), "design": physical,
            "crystal": observed, "ancestors": [], "review_sha256": row["card"]["sha256"],
            "basis": "Deposited coordinates and independent physical design in the selected local Birch card."}
    return model, info


def _arm_reference(key, info):
    return {"schema": "nasolve.reviewed-mr-arms/1", "donor_key": key,
            "layout_sha256": info["design"]["layout_sha256"],
            "target_sha256": info["design"]["target_sha256"],
            "model_sha256": info["model_sha256"], "review_sha256": info["review_sha256"]}


def _save_profile(library, key, info, profile):
    # An existing v1 donor may gain drawing detail or measured evidence.
    # Neither operation changes its identity or overwrites an earlier comparison.
    design_fields = dict(profile)
    measured = design_fields.pop("measurement", None)
    for kind, data in (("design", design_fields), ("measurement", measured)):
        if data is None:
            continue
        path = path_in(library, f"reviewed-mr-arms-v1/{key}/{kind}.json")
        expected = {**_arm_reference(key, info), "kind": kind, "profile": data}
        if path.exists():
            existing = read_record(path)
            existing.pop("record_sha256")
            if existing != expected:
                raise ValueError("An existing donor arm record differs from this source.")
        else:
            write_record(path, expected)


def _load_profile(library, key, info):
    profile = None
    for kind in ("design", "measurement"):
        path = path_in(library, f"reviewed-mr-arms-v1/{key}/{kind}.json")
        if not path.exists():
            continue
        record = read_record(path)
        record.pop("record_sha256")
        data = record.pop("profile", None)
        if not isinstance(data, dict) or record != {**_arm_reference(key, info), "kind": kind}:
            raise ValueError("The arm comparison belongs to a different donor or drawing.")
        if kind == "design":
            if (data.get("target_sha256") != info["design"]["target_sha256"]
                    or data.get("layout_sha256") != info["design"]["layout_sha256"]):
                raise ValueError("The saved arm profile does not describe this ordered drawing.")
            profile = data
        elif profile is None:
            raise ValueError("A donor measurement requires its original drawing profile.")
        else:
            if data.get("coordinate_sha256") != info["model_sha256"]:
                raise ValueError("The saved arm measurement belongs to different coordinates.")
            profile["measurement"] = data
    return profile


def store_donor(library, model, info):
    """Publish only coordinates and reviewed descriptive facts, always under a separate private root."""
    directory = library / "reviewed-mr-donors-v1"
    directory.mkdir(parents=True, exist_ok=True)
    physical = dict(info["design"])
    profile = physical.pop("arm_profile", None)
    info = {**info, "design": physical}
    key = sha256(json.dumps(info, sort_keys=True).encode()).hexdigest()
    destination = path_in(directory,key)
    if not destination.exists():
        with TemporaryDirectory(dir=directory, prefix=".contribution-") as tmp:
            child = Path(tmp) / key
            child.mkdir()
            suffix = ".cif" if model.suffix.lower() in {".cif",".mmcif"} else ".pdb"
            path = child / ("coordinates" + suffix)
            import shutil
            shutil.copyfile(model,path)
            if file_sha256(path) != info["model_sha256"]:
                raise ValueError("Donor coordinates changed during private contribution.")
            write_record(child/"donor.json", {"schema":"nasolve.private-mr-donor/1",
                         "coordinates":path.name, **info})
            child.rename(destination)
    if profile:
        _save_profile(library, key, info, profile)
    return key


def read_library(library):
    directory = library / "reviewed-mr-donors-v1"
    if not directory.exists():
        return []
    results = []
    for child in sorted(directory.iterdir()):
        if child.name.startswith("."):
            continue
        if not _digest(child.name):
            raise ValueError("Unexpected private donor record directory.")
        root = path_in(directory, child.name)
        record = read_record(path_in(root,"donor.json"))
        if (record.get("schema") != "nasolve.private-mr-donor/1"
                or file_sha256(path_in(root,record["coordinates"])) != record["model_sha256"]):
            raise ValueError("A private donor record or its coordinate file failed verification.")
        info = {k:v for k,v in record.items() if k not in ("schema","coordinates","record_sha256")}
        if sha256(json.dumps(info, sort_keys=True).encode()).hexdigest() != child.name:
            raise ValueError("The registered private donor identity changed.")
        profile = _load_profile(library, child.name, info)
        if profile:
            info["design"]["arm_profile"] = profile
        results.append({"key":child.name, **info})
    return results


def manual_sources(collection, anchors):
    """Discover only the private manual-model declarations in a configured, checksummed Birch collection."""
    index = collection / "motifs.json"
    if not index.exists():
        return [], []
    manifest = json.loads(path_in(collection,"manifest.json").read_bytes())
    if (manifest.get("schema") != "nasolve.local-collection-manifest/1"
            or manifest.get("files",{}).get("motifs.json") != file_sha256(path_in(collection,"motifs.json"))):
        raise ValueError("The local Birch collection failed its published manifest checksum.")
    catalogue = json.loads(index.read_bytes())
    if catalogue.get("schema") != "nasolve.local-motif-library/1":
        raise ValueError("Unsupported private Birch motif index.")
    bound = {name:Path(root) for name,root in anchors}
    if len(bound) != len(anchors):
        raise ValueError("Bind each private Birch source anchor once.")
    result, held = [], []
    for parent in catalogue["parents"]:
        ref = parent["card"]
        path = path_in(collection,ref["relative_path"])
        if (manifest["files"].get(ref["relative_path"]) != ref["sha256"] or file_sha256(path) != ref["sha256"]):
            raise ValueError("A selected local Birch motif card changed.")
        card = json.loads(path.read_bytes())
        for row in card["records"]:
            source = row.get("manual_model")
            if not source:
                continue
            structures = [s for s in card["structures"].values() if s.get("local_source")==source
                          and s.get("coordinate_sha256")==source["sha256"]]
            if len(structures) != 1:
                raise ValueError("A catalogued manual model has no unique matching coordinate identity.")
            entry = structures[0]
            if source["anchor"] not in bound:
                held.append({"case":entry["entry"], "status":"SOURCE_ANCHOR_REQUIRED",
                             "reason":"Supply --donor-anchor for " + source["anchor"] + " to verify its coordinates."})
                continue
            model = path_in(bound[source["anchor"]],source["path"])
            if file_sha256(model) != source["sha256"]:
                raise ValueError("The local manual coordinate file differs from the declared source.")
            observed = crystal(model)
            if (observed["asu_nucleotides"] != entry["sugar_sites"]
                    or not all(math.isclose(a,b,abs_tol=0.05) for a,b in zip(entry["cell"],observed["cell"],strict=True))):
                raise ValueError("The local source crystal differs from its Birch structure record.")
            strands = {s["name"]:s["sequence_5to3"] for s in row["strands"] if s.get("copies")==1}
            if len(strands)!=len(row["strands"]):
                raise ValueError("The catalogued manual donor needs a complete single-copy strand order.")
            physical = {"order":strands, "nucleotides":sum(map(len,strands.values()))}
            profile = manual_profile(collection, manifest["files"], parent, row, entry, observed)
            if profile:
                physical["arm_profile"] = profile
            result.append({"key":source["sha256"], "source":"catalogued_manual_model","case":entry["entry"],
                           "aliases":[source["collection"]], "observations_sha256":None, "ancestors":[],
                           "design":physical,
                           "model_sha256":source["sha256"], "shape_sha256":shape_sha(model), "crystal":observed,
                           "review_sha256":ref["sha256"], "basis":source["source"] + " / " + source["collection"]})
    return result, held
