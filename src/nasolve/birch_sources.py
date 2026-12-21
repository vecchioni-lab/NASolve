"""Opt-in Birch teaching-source audit, independent of the placement and its scores."""
from __future__ import annotations

from hashlib import sha256
import json
import math
from pathlib import Path
import re

from .birch_arms import _collection, _load, _member
from .campaign_records import path_in, read_record, write_record
from .campaigns import CampaignError, _canonical, _json_object

_SCHEMA = "nasolve.birch-source-audit/2"


def add_source_options(parser):
    parser.add_argument("--source-audit", type=Path, metavar="FILE",
                        help="require a checked Birch source audit for this collection")
    parser.add_argument("--exclude-family", action="append", default=[], metavar="NAME",
                        help="withhold a reviewed family or member and all derivatives (repeatable)")
    parser.add_argument("--original-only", action="store_true",
                        help="use reviewed originals only, with --source-audit")


def _names(values):
    if not isinstance(values, list) or not all(isinstance(v, str) and v and v == v.strip() for v in values):
        raise ValueError("Expected a list of unambiguous Birch source names.")
    return {v.casefold() for v in values}


def _check_graph(records):
    """Reject ambiguous names, unlinked copies of the same bytes and cycles."""
    names, digests = {}, set()
    for entry, row in records.items():
        keys = _names([entry]) | _names(row["aliases"])
        if keys & names.keys():
            raise ValueError(f"Ambiguous Birch alias for {entry}.")
        names.update(dict.fromkeys(keys, entry))
        digest = row["sha256"]
        if digest in digests or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError(f"Invalid or duplicate source digest for {entry}. Record aliases together.")
        digests.add(digest)
        kind = row["kind"]
        if (kind not in ("original", "derived", "correction", "unreviewed")
                or bool(_names(row["parents"])) != (kind in ("derived", "correction"))
                or not _names(row["families"]) or not row["basis"].strip()
                or row["review"] not in ("accept", "hold")
                or (kind in ("correction", "unreviewed") and row["review"] != "hold")
                or (kind == "correction" and not _names(row["changes"]))):
            raise ValueError(f"Invalid source, review or correction history for {entry}.")
    for entry in records:
        _lineage(records, entry)
    return names


def _lineage(records, entry):
    seen = {}

    def visit(key, stack):
        if key not in records or key in stack:
            raise ValueError(f"Missing or circular Birch parent {key} for {entry}. Use exact entry IDs.")
        if key not in seen:
            seen[key] = records[key]
            for parent in seen[key]["parents"]:
                visit(parent, stack | {key})

    visit(entry, set())
    return seen


def _quality(geometry, whole, measured, order):
    """Conservative whole-template screen. The normal local borrow checks still apply."""
    from .pre_mr_parts import within_body_link

    holds = []
    mismatch = geometry["source_role_assessment"]["mismatches_from_drawing"]
    if (set(mismatch) != {"axis", "centre_cyclic_repeat", "crossover"}
            or any(type(n) is not int or n != 0 for n in mismatch.values())):
        holds.append("drawing letters disagree or are unresolved")
    if measured.get("observed_matches_drawing") is not True:
        holds.append("observed intervals differ from drawing")
    pairs = geometry["paired_sites"]
    if geometry["ambiguous_pair_images"] != [] or not pairs or len({p["slot"] for p in pairs}) != len(pairs):
        holds.append("missing or ambiguous pair images")
    for key in ("complementary", "annotated"):
        missed = [p["slot"] for p in pairs if p.get(key) is not True]
        if missed:
            holds.append(f"pairs not {key} at slots {missed}")
    steps = whole.get("physical_links", []) or []
    wanted = {(c, n, n + 1) for c, seq in order.items() for n in range(1, len(seq))}
    actual = {(p["strand"], p["donor"], p["acceptor"]) for p in steps}
    if not measured.get("molecular_images") or actual != wanted or len(steps) != len(wanted) or not wanted:
        holds.append("missing images or incomplete directed links")
    bad = [p for p in steps if type(d := p.get("O3_P_A")) not in (float, int)
           or not math.isfinite(d) or not within_body_link(d)]
    if bad:
        holds.append(f"{len(bad)} missing or out-of-window O3′–P distances")
    return dict(holds=holds, mismatches=mismatch, expected_links=len(wanted),
                reported_links=len(steps), suspect_links=bad)


def _inspect(root, row, files):
    from .birch_phosphates import review_phosphates
    from .private_mr_donors import template_design

    card, physical = template_design(root, row)
    directory = Path(row["card"]["relative_path"]).parent
    dep = card["deposit"]
    raw = _member(root, dict(relative_path=dep["coordinates_from_collection_root"], sha256=dep["sha256"]), files)

    def read(field):
        name = card[field]
        return _load(root, dict(relative_path=(directory / name).as_posix(), sha256=card["files"][name]), files)

    geometry, whole = read("geometry"), read("whole_molecule")
    measured = physical["arm_profile"]["measurement"]
    quality = _quality(geometry, whole, measured, physical["order"])
    if len(geometry["paired_sites"]) != sum(row["partition_bp"]):
        quality["holds"].append("incomplete paired intervals")
    review = quality["phosphates"] = review_phosphates(raw, whole, measured)
    for item in review["issues"]:
        step = f'{item["strand"]}{item["donor"]}→{item["acceptor"]} · ' if "strand" in item else ""
        quality["holds"].append(step + item["reason"])
    return dep["sha256"], quality


def _bindings(root):
    return {file: sha256(path_in(root, file).read_bytes()).hexdigest()
            for file in ("index.json", "manifest.json")}


def _notes(path, bindings):
    if path is None:
        return {}, None
    raw = path.read_bytes()
    notes = json.loads(raw, object_pairs_hook=_json_object)
    if (set(notes) != {"schema", "index_sha256", "sources"}
            or notes["schema"] != "nasolve.birch-source-notes/1"
            or notes["index_sha256"] != bindings["index.json"] or not isinstance(notes["sources"], list)):
        raise ValueError("Supply version 1 Birch source notes for this exact index.")
    records = {}
    for row in notes["sources"]:
        keys = {"entry", "sha256", "aliases", "families", "kind", "parents", "basis", "review"}
        if row["kind"] == "correction":
            keys.add("changes")
        _names(row["aliases"])
        _names(row["families"])
        if set(row) != keys or row["entry"] in records:
            raise ValueError("Check duplicate entries and fields in the Birch source notes.")
        records[row["entry"]] = {k: v for k, v in row.items() if k != "entry"}
    return records, sha256(raw).hexdigest()


def make_audit(library, path, notes):
    """Offline curation pass, necessarily opening every template before a blinded experiment."""
    from .pre_mr_templates import find_templates

    root = Path(library).resolve(strict=True)
    try:
        bindings = _bindings(root)
        index, files = _collection(root)
        records, digest = _notes(notes, bindings)
        catalogue = _load(root, index["motif_catalogue"], files)
        families = {}
        for row in catalogue["records"]:
            for form in row["forms"]:
                families.setdefault(form["entry"], set()).add(row["parent"])
        for row in find_templates(root):
            entry = row["entry"]
            coord, quality = _inspect(root, row, files)
            record = records.setdefault(entry, dict(sha256=coord, aliases=[], families=[row["name"]], kind="unreviewed",
                                                     parents=[], basis="No curator declaration", review="hold"))
            if record["sha256"] != coord:
                raise ValueError(f"Source notes do not match the exact coordinates for {entry}.")
            record["aliases"] = sorted(set(record["aliases"]) | {row["name"], *row["equivalent_entries"]})
            record.update(card_sha256=row["card"]["sha256"], quality=quality)
        for entry, record in records.items():
            record["families"] = sorted(set(record["families"]) | families.get(entry, set()))
        _check_graph(records)
        if bindings != _bindings(root):
            raise ValueError("Birch collection changed during the source audit.")
        return write_record(path, dict(schema=_SCHEMA, collection=bindings, notes_sha256=digest, sources=records))
    except (CampaignError, KeyError, TypeError, AttributeError, IndexError, RecursionError) as exc:
        raise ValueError(f"Cannot create Birch source audit. {exc}") from exc


def _decision(lineage, blocked, families, original_only):
    reasons = []
    for key, row in lineage.items():
        if key in blocked:
            reasons.append(f"{key} withheld by name")
        for family in sorted(_names(row["families"]) & set(families)):
            reasons.append(f"{key} belongs to excluded family {family}")
        if original_only and row["kind"] != "original":
            reasons.append(f"{key} is not an original")
        if row["review"] != "accept":
            reasons.append(f"{key} held by source review")
        if "card_sha256" not in row:
            reasons.append(f"{key} has no measured template card")
        else:
            reasons.extend(f"{key} · {item}" for item in row["quality"]["holds"])
    return reasons


class SourcePolicy:
    """Names are aliases. Families are sets. Multiple parents contribute their union."""
    def __init__(self, library, audit, *, exclude_family=(), original_only=False, exclude=()):
        try:
            record = read_record(audit)
            if record["schema"] == "nasolve.birch-source-audit/1":
                raise ValueError("Regenerate the draft Birch audit with --make-source-audit to check phosphate geometry.")
            if record["schema"] != _SCHEMA or record["collection"] != _bindings(Path(library).resolve()):
                raise ValueError("The Birch source audit belongs to a different collection.")
            self.digest = record["record_sha256"]
            self.sources = record["sources"]
            self.names = _check_graph(self.sources)
            self.blocked = sorted({self.lookup(key) for key in exclude})
            self.original_only = original_only
            groups = set()
            known = {f for row in self.sources.values() for f in _names(row["families"])}
            for key in exclude_family:
                if key.casefold() in known:
                    groups.add(key.casefold())
                if key.casefold() in self.names:
                    for row in _lineage(self.sources, self.lookup(key)).values():
                        groups.update(_names(row["families"]))
                elif key.casefold() not in known:
                    raise ValueError(f"Unknown Birch family or member {key}.")
            self.families = sorted(groups)
        except (CampaignError, KeyError, AttributeError, IndexError, TypeError, RecursionError) as exc:
            raise ValueError(f"Cannot verify Birch source audit. {exc}") from exc

    def lookup(self, key):
        if key.casefold() not in self.names:
            raise ValueError(f"Unknown audited Birch source {key}.")
        return self.names[key.casefold()]

    def report(self, key):
        entry = self.lookup(key)
        rows = _lineage(self.sources, entry)
        reasons = _decision(rows, self.blocked, self.families, self.original_only)
        return dict(entry=entry, eligible=not reasons, reasons=reasons, lineage=rows, audit_sha256=self.digest,
                    excluded_entries=self.blocked, excluded_families=self.families, original_only=self.original_only)

    def allows(self, row):
        report = self.report(row["entry"])
        if self.sources[row["entry"]]["card_sha256"] != row["card"]["sha256"]:
            raise ValueError("Selected card is outside the recorded Birch source audit.")
        return report["eligible"]

    def check_files(self, root, row):
        """Reopen only admitted templates, never withheld ancestors or targets."""
        try:
            _, files = _collection(root)
            digest, quality = _inspect(root, row, files)
            bound = self.sources[row["entry"]]
            if digest != bound["sha256"] or quality != bound["quality"]:
                raise ValueError("The source differs from its Birch review.")
        except (CampaignError, KeyError, IndexError, TypeError, AttributeError) as exc:
            raise ValueError(f"Cannot verify the measured Birch source. {exc}") from exc

    def receipt(self, row):
        if not self.allows(row):
            raise ValueError("Birch source held. " + " / ".join(self.report(row["entry"])["reasons"]))
        receipt = self.report(row["entry"])
        return dict(receipt, sha256=sha256(_canonical(receipt)).hexdigest())


def verify_receipt(receipt, evidence):
    """Re-evaluate the selected ancestry only. No original collection is needed after transfer."""
    value = {k: v for k, v in receipt.items() if k != "sha256"}
    if sha256(_canonical(value)).hexdigest() != receipt["sha256"]:
        raise ValueError("The saved Birch eligibility decision changed.")
    records = value["lineage"]
    _check_graph(records)
    card = json.loads(evidence["card"])
    entry = card["deposit"]["entry"]
    if (value["entry"] != entry or value["eligible"] is not True
            or records[entry]["card_sha256"] != evidence["card_sha256"]
            or records[entry]["sha256"] != card["deposit"]["sha256"]
            or _lineage(records, entry) != records
            or _decision(records, value["excluded_entries"], value["excluded_families"], value["original_only"])):
        raise ValueError("The recorded source cannot supply this Birch arm.")


def source_policy(args, root, exclude=()):
    if args.source_audit is not None:
        return SourcePolicy(root, args.source_audit, exclude_family=args.exclude_family,
                            original_only=args.original_only, exclude=exclude)
    if args.exclude_family or args.original_only or getattr(args, "audit_source", None) is not None:
        raise ValueError("Supply --source-audit FILE before requesting a Birch source decision or exclusion.")
    return None
