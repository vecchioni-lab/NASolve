"""Read checked arm measurements separately from the physical drawing and donor identity."""

from __future__ import annotations

import json
from hashlib import sha256
import math
from pathlib import Path

from .campaign_records import path_in
from .donor_arms import compare_arms


def _member(root, ref, files=None):
    if not isinstance(ref, dict) or not isinstance(ref.get("relative_path"), str):
        raise ValueError("Missing Birch arm file reference.")
    name = ref["relative_path"]
    blob = path_in(root, name).read_bytes()
    digest = sha256(blob).hexdigest()
    if digest != ref.get("sha256") or (files is not None and digest != files.get(name)):
        raise ValueError(f"Changed Birch arm evidence digest for {name}.")
    return blob


def _load(root, ref, files):
    data = json.loads(_member(root, ref, files))
    if not isinstance(data, dict):
        raise ValueError("Expected a Birch evidence object.")
    return data


def _collection(root):
    manifest = json.loads(path_in(root, "manifest.json").read_bytes())
    if manifest.get("schema") != "nasolve.local-collection-manifest/1":
        raise ValueError("Unrecognized Birch evidence manifest.")
    files = manifest["files"]
    index = _load(root, {"relative_path": "index.json", "sha256": files.get("index.json")}, files)
    return index, files


def verify_chart_digest(root, row):
    """An ordinary --check-cards query may only touch the returned cards."""
    if "arm_comparison" in row:
        _member(root, row["arm_comparison"])


def _chart(root, ref, files):
    data = _load(root, ref, files)
    if (data.get("schema") != "nasolve.birch.arm-comparisons/1"
            or data.get("anchor") != "library"):
        raise ValueError("Expected a library-relative Birch arm comparison.")
    return data


def _check_counts(rows):
    """A missing observation stays unknown. A reported zero is an actual count."""
    if not isinstance(rows, list) or not all(isinstance(r, dict) and isinstance(r.get("axis"), str)
                                             and r["axis"].strip() for r in rows):
        raise ValueError("Supply named Birch arms.")
    if len({r["axis"] for r in rows}) != len(rows):
        raise ValueError("Two arm rows share the same physical name.")
    for r in rows:
        spans = r["partition_bp"]
        n, paired, tip = r["rail_nt"], r["paired_bp"], r["overhang_nt"]
        if any(v is not None and (type(v) is not int or v < 0) for v in (n, paired, tip)):
            raise ValueError("Arm lengths must be nonnegative integer counts or unknown.")
        if spans is not None:
            if (not isinstance(spans, list) or len(spans) != 3
                    or any(type(v) is not int or v < 0 for v in spans)
                    or (paired is not None and sum(spans) != paired)):
                raise ValueError("The three ordered arm intervals disagree with the paired bases.")
            paired = sum(spans)
        if n is not None and paired is not None and (paired > n or tip is not None and paired + tip != n):
            raise ValueError("The paired arm and its overhang disagree with the strand length.")


def _measurement(root, files, chart, entry):
    crystal = chart["crystals"][entry]
    ref = crystal["source"]
    structure = _load(root, ref, files)
    if (structure["entry"] != entry or any(crystal[k] != structure[k]
            for k in ("coordinate_sha256", "space_group", "cell"))):
        raise ValueError("The measured arm has a different structure or crystal frame.")
    return {"entry": entry, "space_group": crystal["space_group"],
            "cell": crystal["cell"], "asu_sugars": structure["sugar_sites"],
            "coordinate_sha256": crystal["coordinate_sha256"], "structure_sha256": ref["sha256"]}


def _catalogue_profile(root, ref, files, key, chart, row, *, entry=None):
    """Missing counts, single repeats and multiple crystal records remain explicit."""
    _check_counts(row["arms"])
    profile = {"key": key, "label": row["label"], "molecular_symmetry": row["molecular_symmetry"],
               "chart_sha256": ref["sha256"], "arms": row["arms"],
               "crystals": row["crystals"], "evidence": row["evidence"], "notes": row.get("notes", [])}
    if entry is None and len(row["crystals"]) == 1:
        entry = row["crystals"][0]
    if entry is not None:
        if entry not in row["crystals"]:
            raise ValueError("The physical drawing does not cite that measured entry.")
        profile["measurement"] = _measurement(root, files, chart, entry)
    elif "historical_model" in row:
        old = row["historical_model"]
        profile["measurement"] = {"historical": True, "space_group": old.get("space_group"),
                                  "cell": old.get("cell"), "asu_sugars": old.get("dna_sugars_in_asu")}
    return profile


def manual_profile(root, files, parent, row, entry, observed):
    """Manual models have a drawing summary only. Chain labels need a separate mapping."""
    ref = parent.get("arm_comparison")
    if not ref:
        return None
    chart = _chart(root, ref, files)
    record = chart["records"][row["key"]]
    if record["parent"] != parent["id"]:
        raise ValueError("The measured arm belongs to a different Birch parent.")
    p = _catalogue_profile(root, ref, files, row["key"], chart, record, entry=entry["entry"])
    check_crystal(p["measurement"], entry["coordinate_sha256"], observed)
    return p


def check_crystal(measurement, digest, observed):
    """Check the loaded donor, including its experimental ASU, before contribution."""
    import gemmi
    a, b = (gemmi.find_spacegroup_by_name(r["space_group"]) for r in (measurement, observed))
    if (digest != measurement["coordinate_sha256"] or measurement["asu_sugars"] != observed["asu_nucleotides"]
            or a is None or b is None or a.operations() != b.operations()
            or any(abs(x - y) > 0.01 for x, y in zip(measurement["cell"], observed["cell"], strict=True))):
        raise ValueError("Birch arm evidence differs from the actual donor crystal.")


def _end_inventory(raw, sites):
    """Record explicit atoms at source sites. A repeated site can have several physical roles."""
    try:
        import gemmi
    except ImportError as exc:
        raise ValueError("Reading deposited 5′ sites needs Gemmi. Install NASolve with the topology extra.") from exc
    block = gemmi.cif.read_string(raw).sole_block()
    atoms = block.find("_atom_site.", ["auth_asym_id", "label_asym_id", "auth_seq_id",
                                     "auth_comp_id", "label_atom_id", "occupancy"])
    inventory = {tuple(site): {} for site in sites}
    present = set()
    for row in atoms:
        atom = gemmi.cif.as_string(row[4])
        if atom not in {"P", "OP1", "OP2", "OP3", "O5'", "C1'"}:
            continue
        site = tuple(gemmi.cif.as_string(row[i]) for i in range(4))
        if site not in inventory:
            continue
        present.add(site)
        if atom != "C1'":
            occ = gemmi.cif.as_number(row[5])
            inventory[site].setdefault(atom, []).append(occ if math.isfinite(occ) else None)
    if present != inventory.keys():
        raise ValueError("A mapped 5′ site is absent from the deposited model.")
    return [inventory[tuple(site)] for site in sites]


def _whole_evidence(whole, physical):
    """Keep both the per-residue image and the unwrapped full-molecule operators."""
    result = {"assembly": whole["status"], "assembly_limits": whole.get("reasons", []),
              "molecular_images": whole.get("molecular_images")}
    if not result["molecular_images"]:
        return result
    representatives = whole["representative"]
    expected = {(s, n) for s, seq in physical["order"].items() for n in range(1, len(seq) + 1)}
    sites = [tuple(site) for rep in representatives.values() for site in rep["physical_sites"]]
    if (len(result["molecular_images"]) != 3 or any(len(rep["physical_sites"]) != 3
            for rep in representatives.values()) or set(sites) != expected or len(sites) != len(expected)):
        raise ValueError("The measured threefold copies do not cover the physical drawing once.")
    links = whole["physical_links"]
    edges = {(row["strand"], row["donor"], row["acceptor"]) for row in links}
    if edges != {(s, n-1, n) for s, n in expected if n > 1} or len(edges) != len(links):
        raise ValueError("The measured links do not reconstruct the physical drawing.")
    # Keep both operations. Wrapped operator products can lose cell translations.
    starts = {}
    for rep in representatives.values():
        for image, (chain, position) in enumerate(rep["physical_sites"]):
            if position == 1:
                starts[chain] = {"source_site": rep["source_site"], "source_image": rep["source_image"],
                                 "molecular_image": result["molecular_images"][image]}
    result["start_images"] = starts
    if centre := physical.get("centre"):
        result["centre_5prime_image"] = starts[centre]
    # Only report geometric distances. The recorded group action is not a bond check.
    result.update(representative=representatives, links=len(links),
                  unmeasured_links=sum(row["O3_P_A"] is None for row in links),
                  long_links=[row for row in links if row["O3_P_A"] is not None and row["O3_P_A"] > 2.2],
                  longest_O3_P_A=max((row["O3_P_A"] for row in links if row["O3_P_A"] is not None),
                                    default=None))
    return result


def template_measurement(root, row, card, physical):
    """Read the actual window definitions, crystal images and checksummed card records."""
    index, files = _collection(root)
    ref = row["arm_comparison"]
    if row not in index["templates"] or files.get(row["card"]["relative_path"]) != row["card"]["sha256"]:
        raise ValueError("The donor template is outside the checked Birch index.")
    chart = _chart(root, ref, files)
    name, entry = row["name"], row["entry"]
    record = chart["records"][ref["record_key"]]
    if chart["selected_entry"] != entry or record["label"] != name or entry not in record["crystals"]:
        raise ValueError("The Birch template and arm chart identify different designs.")
    arms = physical["arm_profile"]["arms"]
    _check_counts(record["arms"])
    if any(any(before[k] != actual[k] for k in ("axis", "rail_nt", "overhang_nt", "paired_bp", "partition_bp"))
           or actual["rail_nt"] != row["axis_nt"] or actual["partition_bp"] != row["partition_bp"]
           for before, actual in zip(record["arms"], arms, strict=True)):
        raise ValueError("Birch arm counts disagree with the checked physical layout.")

    measured = _measurement(root, files, chart, entry)
    meta = chart["crystals"][entry]
    directory = Path(row["card"]["relative_path"]).parent

    def evidence(field):
        file = card[field]
        pointer = {"relative_path": (directory / file).as_posix(), "sha256": card["files"][file]}
        return _load(root, pointer, files), pointer

    geometry, geometry_ref = evidence("geometry")
    whole, whole_ref = evidence("whole_molecule")
    digest = card["deposit"]["sha256"]
    if (meta["geometry"] != geometry_ref or whole["geometry_sha256"] != geometry_ref["sha256"]
            or geometry["entry"] != entry or whole["entry"] != entry
            or whole["layout_sha256"] != physical["layout_sha256"]
            or any(k != digest for k in (whole["coordinates_sha256"], geometry["mmcif_sha256"],
                                         measured["coordinate_sha256"]))
            or meta["space_group"] != geometry["space_group"] or meta["space_group"] != ref["space_group"]):
        raise ValueError("Birch measurement and image sources differ from the selected card.")
    pairs = geometry["paired_sites"]
    angles = {str(k): geometry["ring_midpoint_shape"][f"end_tangent_angle_{k}_pairs_deg"]
              for k in (3, 5, 7)}
    if (meta["angle_deg"] != angles or ref["end_angles_deg"] != angles
            or len(pairs) < 7 or meta["observed_pairs"] != len(pairs)
            or meta["observed_partition_bp"] != ref["observed_partition_bp"]):
        raise ValueError("The observed arm and the reported bending windows disagree.")
    measured.update(chart_sha256=ref["sha256"], geometry_sha256=geometry_ref["sha256"],
                    notes=record.get("notes", []), evidence=record.get("evidence"),
                    whole_sha256=whole_ref["sha256"], observed_partition_bp=meta["observed_partition_bp"],
                    observed_matches_drawing=meta["observed_partition_bp"] == row["partition_bp"],
                    observed_pairs=len(pairs), angle_deg=angles, angle_scope=meta["angle_scope"],
                    paired_sites=[{f: pair[f] for f in ("slot", "axis", "axis_image", "partner", "partner_image")}
                                  for pair in pairs],
                    **_whole_evidence(whole, physical))
    if starts := measured.get("start_images"):
        coordinates = {"relative_path": card["deposit"]["coordinates_from_collection_root"],
                       "sha256": digest}
        inventory = _end_inventory(_member(root, coordinates, files),
                                   [site["source_site"] for site in starts.values()])
        for site, group in zip(starts.values(), inventory, strict=True):
            site["deposited_occupancies"] = group
    return measured


def _lookup(root, templates, key):
    from .private_mr_donors import template_design
    for row in templates:
        if key.casefold() in {n.casefold() for n in (row["name"], row["entry"], *row["equivalent_entries"])}:
            _, physical = template_design(root, row)
            return physical["arm_profile"]

    index, files = _collection(root)
    ref = index.get("arm_comparison")
    if not ref:
        raise ValueError("Choose a template name or provide a collection with an arm catalogue.")
    chart = _chart(root, ref, files)
    records = {**chart["records"], **chart.get("controls", {})}
    if key in records:
        return _catalogue_profile(root, ref, files, key, chart, records[key])
    matches = [k for k, row in records.items() if key in row["crystals"]]
    if len(matches) == 1:
        return _catalogue_profile(root, ref, files, matches[0], chart, records[matches[0]], entry=key)
    if matches:
        raise ValueError("Choose a specific arm record for " + key + " from " + ", ".join(matches))
    raise ValueError(f"Unknown Birch arm comparison record {key!r}.")


def compare_library(root, names):
    """Retrospective two-card inspection. The template candidate index is unchanged."""
    from .pre_mr_templates import find_templates
    root = Path(root).resolve(strict=True)
    templates = find_templates(root)
    try:
        profiles = [_lookup(root, templates, name) for name in names]
        return compare_arms(*profiles)
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise ValueError("Incomplete or invalid arm evidence in this Birch collection.") from exc
