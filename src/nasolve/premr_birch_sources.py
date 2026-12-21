"""Pin a closed list of original Birch donors for one new drawing campaign."""
from __future__ import annotations

import os
from pathlib import Path
import re

from .birch_sources import SourcePolicy
from .campaign_records import path_in, read_record, write_record
from .config import load_config
from .private_mr_donors import birch_review
from .pre_mr_templates import find_templates

PLAN = "nasolve.premr-campaign/1"
WORKFLOW = "nasolve.drawing-campaign-workflow/1"
_SELECTION = "nasolve.private-birch-selection/1"
_FILE = "private-birch-selection.json"


def header(schema, binding):
    # A legacy reader must not fall back to mixed donors on these campaigns.
    if binding is None:
        return {"schema": schema}
    return {"schema": schema[:-1] + "2", "birch_selection": binding}


def binding(record, schema):
    selected = record.get("birch_selection")
    if record.get("schema") == schema and "birch_selection" not in record:
        return None
    if (record.get("schema") != schema[:-1] + "2" or not isinstance(selected, dict)
            or selected.get("owner") not in ("workflow", "execution")
            or not re.fullmatch("[0-9a-f]{64}", str(selected.get("sha256", "")))):
        raise ValueError("Unrecognized drawing campaign or missing Birch selection.")
    return selected


def requested(args):
    return any(getattr(args, key, None) for key in ("source_audit", "original_only", "exclude_family", "exclude"))


def _mixed(args):
    return any(getattr(args, key, None) for key in
               ("donor_library", "birch_library", "donor_anchor", "reviewed_donor", "previous_donor"))


RESUME = "Resume without donor inputs. Choose a fresh campaign to change the Birch selection."


def redeclared(selected, args):
    return requested(args) or (selected and (_mixed(args) or args.birch_donor))


def _decisions(library, request, root, *, measure=False):
    policy = SourcePolicy(library, (root / request["audit"]).resolve(), exclude_family=request["families"],
                          exclude=request["withhold"], original_only=True)
    rows = {row["entry"]: row for row in find_templates(library)}
    result = {}
    for name in request["names"]:
        entry = policy.lookup(name)
        if entry not in rows or entry in result:
            raise ValueError(f"Choose each registered original Birch donor exactly once. Check {name}.")
        result[entry] = policy.receipt(rows[entry])
        if measure:
            policy.check_files(library, rows[entry])
    return result


def freeze(root, args, enabled):
    """Pin identities against metadata. Coordinate reads wait for the completed first pass."""
    if not requested(args):
        return None
    if not args.source_audit or not args.original_only or not args.birch_donor or _mixed(args):
        raise ValueError("For a new audited campaign, name --source-audit FILE --original-only and "
                         "--birch-donor COLLECTION NAME. Omit other private library inputs.")
    if enabled is not True or not load_config().private_donors:
        raise ValueError("Private donors are paused. No Birch sources were opened.")
    libraries = {Path(path).expanduser().resolve(strict=True) for path, _ in args.birch_donor}
    if len(libraries) != 1:
        raise ValueError("Use a single checked Birch collection per audited campaign.")
    library, = libraries
    audit = args.source_audit.expanduser().resolve(strict=True)
    request = {"schema": _SELECTION, "library": os.path.relpath(library, root),
               "audit": os.path.relpath(audit, root), "names": [name for _, name in args.birch_donor],
               "families": args.exclude_family, "withhold": args.exclude}
    request["decisions"] = _decisions(library, request, root)
    return request


def save(directory, request, owner):
    if request is None:
        return None
    record = write_record(directory / _FILE, request)
    return {"owner": owner, "sha256": record["record_sha256"]}


def verified(root, selected, *, measure=False):
    """Never consult registry locations, environment fallbacks or implicit local contributions."""
    folder = root.parent if selected["owner"] == "workflow" else root
    request = read_record(path_in(folder, _FILE))
    if request.get("schema") != _SELECTION or request["record_sha256"] != selected["sha256"]:
        raise ValueError("The private Birch selection does not belong to this campaign.")
    if any(Path(request[key]).is_absolute() for key in ("library", "audit")):
        raise ValueError("Expected relative source locations for this drawing campaign.")
    library = (folder / request["library"]).resolve(strict=True)
    decisions = _decisions(library, request, folder, measure=measure)
    if not decisions or decisions != request["decisions"]:
        raise ValueError("The audited Birch identities or exclusions changed.")
    donors = []
    if measure:
        for key, receipt in decisions.items():
            _, info = birch_review(library, key)
            source = receipt["lineage"][key]
            if (info["case"] != key or source["kind"] != "original" or source["parents"]
                    or info["model_sha256"] != source["sha256"] or info["review_sha256"] != source["card_sha256"]):
                raise ValueError("The measured coordinates or drawing differ from the eligible original.")
            info["key"] = receipt["sha256"]
            info["aliases"] = source["aliases"]
            donors.append(info)
    return donors
