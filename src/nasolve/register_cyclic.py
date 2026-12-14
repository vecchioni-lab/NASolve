"""Compare three directed assignments of a complete seven-strand triangle on the same atoms."""
from __future__ import annotations

from collections import Counter
import json
import math
from pathlib import Path

from .automr_input import read_sequence_file
from .fixed_track_register import _read_sites, _site_ledger, preview_register
from .model_assessment import file_sha256
from .nick_catcher import _read_model
from .register_cyclic_ends import crystal_frame, inspect_ends
from .register_plan import _Tracks, _candidate, _material
from .topostitch_contacts import _canonical_catalog
from .topostitch_inspect import _unique_object


def _protect(options, sites):
    protected = set()
    for item in options:
        chain, sep, number = item.rpartition(":")
        if not sep or not number.isdecimal() or (chain, int(number)) not in sites:
            raise ValueError(f"Unknown protected drawing address {item!r}. Use CHAIN:POSITION on the original drawing.")
        protected.add((chain, int(number)))
    return sorted(protected)


def _changes(protected, preview):
    """Pin physical drawing identity as well as chemistry and both incident edges."""
    by_host = {tuple(row["source_drawing"]): row for row in preview["sites"]}
    changed = preview["new_edges"] + preview["removed_edges"]
    upstream = {tuple(row["source_drawing"][0]) for row in changed}
    downstream = {tuple(row["source_drawing"][1]) for row in changed}
    conflicts = []
    for d in protected:
        row = by_host[d]
        fields = {"assignment": tuple(row["target_drawing"]) != d, "base": row["changed_base"],
                  "phosphate": row["target_phosphate"] != row["old_phosphate"],
                  "predecessor": d in downstream, "successor": d in upstream}
        if any(fields.values()):
            conflicts.append({"drawing": d, "model": row["model"], "target": row["target_drawing"],
                              "changes": [field for field, value in fields.items() if value]})
    return conflicts


def _arms(layout, mapping):
    """List both strands in 5′ to 3′ order, including the junctions along the return rail."""
    counts = Counter((rod, rail) for rod, rail, _ in layout.tracks.values())

    def sizes(rod):
        return {key: counts[rod, key] for key in ("A", "B")}

    paired = Counter(layout.tracks[site][0] for site, _ in layout.pairs)

    def tracts(rod):
        result = []
        for (axis, rail, slot), (chain, pos) in sorted(layout.by_track.items(), reverse=True):
            if (axis, rail) != (rod, "B"):
                continue
            if (not result or result[-1]["chain"] != chain or result[-1]["last"] + 1 != pos
                    or result[-1]["last_slot"] - 1 != slot):
                result.append({"chain": chain, "first": pos, "first_slot": slot})
            result[-1].update(last=pos, last_slot=slot)
        return result

    return [{"target_rod": rod, "physical_rod": host, "required_counts": sizes(rod),
             "available_counts": sizes(host), "paired_sites_needed": paired[rod], "paired_sites_present": paired[host],
             "required_return_tracts": tracts(rod),
             "physical_return_tracts": tracts(host)} for rod, host in mapping.items()]


def _slot_gaps(layout, mapping, sites):
    requested = {(mapping[rod], side, slot) for rod, side, slot in layout.tracks.values()}
    return [{"track": track, "drawing": layout.by_track[track],
             "model": sites[layout.by_track[track]]["model"]}
            for track in sorted(layout.by_track.keys() - requested)]


def _bridge(edge, sites):
    """Measure the incoming group exactly as written, even across a proposed cut."""
    up, down = (sites[tuple(k)]["xyz"] for k in edge["source_drawing"])
    o3, o5, p = up["O3'"], down["O5'"], down.get("P")
    a, b = edge["raw_O3_to_existing_P_A"], math.dist(p, o5) if p is not None else None
    angle = None
    if a and b:
        dot = sum((x - z) * (y - z) for x, y, z in zip(o3, o5, p))
        angle = math.degrees(math.acos(max(-1., min(1., dot / (a * b)))))
    return {**edge, "existing_P_O5_A": b, "O3_P_O5_degrees": angle}


def _on_sites(plan, preview, sites, layout, protected):
    edges = preview["directed_edges"]
    if len(edges) != len(sites) - len(layout.sequences) or len(preview["sites"]) != len(sites):
        raise ValueError("The candidate does not contain the complete physical path inventory")
    if len(plan["changed_bases"]) != preview["changed_bases"]:
        raise ValueError("Sequence and coordinate comparisons disagree on the intended base changes")
    for operation, key in [("added_joins", "new_edges"), ("removed_joins", "removed_edges")]:
        physical = {tuple(map(tuple, edge["source_drawing"])) for edge in preview[key]}
        if physical != set(plan[operation]):
            raise ValueError("The drawn and measured changes in directed connectivity disagree")
    crossed = [edge for edge in edges if edge["crossover"]]
    new = sum(not edge["conserved"] for edge in crossed)
    conflicts = _changes(protected, preview)
    status = {"unchanged_fixed_track_material": "SAME_MATERIAL",
              "different_centre_cut": "REVIEW_CENTRE_CUT",
              "different_fixed_track_material": "REVIEW_REBUILD"}[plan["relationship"]]
    return {"status": "PROTECTED_CONFLICT" if conflicts else status, "protected_conflicts": conflicts,
            "material_sha256": plan["material_sha256"], "centre_closed_sha256": plan["centre_closed_sha256"],
            "retained_pairs": len(layout.pairs) - len(plan["removed_pairs"]),
            "removed_pairs": plan["removed_pairs"], "added_pairs": plan["added_pairs"],
            "ends": plan["ends"], "changed_five_prime_groups": plan["changed_five_prime_groups"],
            "junctions": {"crossover_count": len(crossed), "retained": len(crossed) - new, "added": new,
                          "removed": len(plan["removed_crossover_joins"])},
            "longest_O3_O5_A": max((e["raw_O3_O5_A"] for e in edges), default=None),
            "bridge_geometry": [_bridge(edge, sites) for edge in edges],
            "cut_geometry": _bridge(preview["centre_cut"], sites), "preview": preview}


def _groups(cases, fingerprint):
    """Use the declared atoms, both sets of ends and directed paths before grouping."""
    grouped = {}
    for row in cases:
        if fingerprint in row and not row["protected_conflicts"]:
            grouped.setdefault(row[fingerprint], []).append(row["degrees"])
    return list(grouped.values())


def compare_cyclic(model_path, ledger_path, target_path, *, centre_start, model_number=None, protect=()):
    """Read all three assignments without phasing, editing the input or selecting a model.

    Parent connectivity is the supplied physical ledger. The 0° target can already
    differ from that parent when the ordered central opening has changed.
    """
    import gemmi

    paths = dict(model=Path(model_path), ledger=Path(ledger_path), target=Path(target_path))
    digests = {key: file_sha256(path) for key, path in paths.items()}
    ledger = json.loads(paths["ledger"].read_bytes(), object_pairs_hook=_unique_object)
    target = read_sequence_file(paths["target"])
    sites, _, parent_paths, target_paths = _site_ledger(ledger, target, centre_start)
    if ledger["model_sha256"] != digests["model"]:
        raise ValueError("Ledger model SHA-256 differs from the supplied coordinate file")
    structure, model = _read_model(paths["model"], model_number, gemmi)
    _read_sites(model, gemmi, ledger, sites, parent_paths)
    protected = _protect(protect, sites)
    layout = _Tracks(ledger["drawing_sequences"], ledger["centre"], ledger["rods"],
                     {d: site["track"] for d, site in sites.items()})
    parent = _material(layout, parent_paths, {d: d for d in sites}, ledger["five_prime"])
    keys = (parent.fingerprint(layout.tracks), parent.fingerprint(layout.tracks, close_centre=True))
    frame = crystal_frame(structure, sites)
    catalog = _canonical_catalog()
    cases = []
    for shift in range(3):
        plan = _candidate(layout, target_paths, 0, shift, parent, keys, None)
        mapping = plan["target_to_reference_rod"]
        row = {"degrees": shift * 120, "rod_shift": shift, "arm_mapping": _arms(layout, mapping),
               "relationship": plan["relationship"]}
        # A deficit on a rail remains even after any axial translation.
        # Raw slot mismatches can be greater than this count-only bound.
        row["minimum_sites_to_reassign_between_rails"] = sum(
            max(0, arm["required_counts"][rail] - arm["available_counts"][rail])
            for arm in row["arm_mapping"] for rail in ("A", "B"))
        if plan["relationship"] == "unavailable_fixed_slots":
            row.update(status="UNAVAILABLE_FIXED_SLOTS", missing_slots=plan["missing_slots"],
                       unused_sites=_slot_gaps(layout, mapping, sites))
        else:
            preview = preview_register(model_path, ledger_path, target_path, centre_start=centre_start,
                                       model_number=model_number, rod_shift=shift)
            if {k: v["sha256"] for k, v in preview["sources"].items()} != digests:
                raise ValueError("Inputs changed between cyclic assignments")
            row.update(_on_sites(plan, preview, sites, layout, protected))
            reference = cases[0]["sticky_ends"] if shift else None
            row["sticky_ends"] = inspect_ends(structure, model, frame, sites, preview, catalog, reference)
        cases.append(row)
    if digests != {key: file_sha256(path) for key, path in paths.items()}:
        raise ValueError("Inputs changed during the cyclic comparison")
    result = {"schema": "nasolve.register-cyclic/1", "sources": cases[0]["preview"]["sources"],
              "coordinate_changes": False, "selected": None, "model_number": model.num, "frame": frame,
              "protected_drawing_sites": protected, "centre": layout.centre, "rods": layout.axes,
              "target_centre_start": centre_start,
              "equivalence": {"physical_material": _groups(cases, "material_sha256"),
                              "ignoring_centre_cut": _groups(cases, "centre_closed_sha256")},
              "parent": {"centre_start": ledger["source_centre_start"], "sites": len(sites),
                         "joins": len(parent.joins), "paired_slots": len(parent.pairs), "pairs": sorted(parent.pairs),
                         "five_prime": parent.five_prime, "centre_cut": parent.cut,
                         "material_sha256": keys[0], "centre_closed_sha256": keys[1]},
              "basis": "Directed ledger and ordered strands. No lattice wrapping or opposite-face placement. "
                       "A planned edge is not a measured native bond. Distances use the original atoms.",
              "candidates": cases}
    # Material comparisons use tuple keys internally. Keep the in-memory
    # report identical to a saved CLI result and reject nonfinite coordinates.
    return json.loads(json.dumps(result, allow_nan=False))


def _junction_display(preview):
    """Describe strand crossings on the original physical arms, for display only."""
    arms = {tuple(site["model"]): site["old_track"][0] for site in preview["sites"]}
    crossings = [edge for edge in preview["directed_edges"] if edge["crossover"]]
    routes = [tuple(arms[tuple(site)] for site in edge["model_sites"]) for edge in crossings]
    grouped = {}
    for i, route in enumerate(routes):
        grouped.setdefault(tuple(sorted(route)), []).append(i)
    moved = sum(not edge["conserved"] for edge in crossings)
    # A nick can remove a crossing. Never divide a raw link count by two.
    if len(grouped) != 3 or any(
        a == b or len(ids) != 2 or routes[ids[0]] != routes[ids[1]][::-1]
        for (a, b), ids in grouped.items()
    ):
        return {"groups": {}, "text": f"{len(crossings)} strand crossings, {moved} at new sites."}

    groups = {"–".join(pair): ids for pair, ids in sorted(grouped.items())}
    shifts = {name: sum(not crossings[i]["conserved"] for i in ids) for name, ids in groups.items()}
    if not moved:
        text = "All three junctions stay at their original sites."
    elif sorted(shifts.values()) == [0, 2, 2]:
        same = next(name for name, count in shifts.items() if count == 0)
        text = f"Three junctions. {same} stays at its original site and the other two move."
    elif moved == 6:
        text = "All three junctions move to new sites."
    else:
        labels = ["same site", "one strand crossing moves", "both strand crossings move"]
        text = "Three junctions. " + " · ".join(f"{name} {labels[n]}" for name, n in shifts.items()) + "."
    return {"groups": groups, "text": text + " Two strands cross at each junction."}


def render_html(report):
    """Return a self-contained inspection copy. Keep coordinates out of the page."""
    from importlib.resources import files

    def subset(data):
        if isinstance(data, dict):
            return {k: subset(v) for k, v in data.items() if k not in
                    ("C1_A", "bridge_geometry", "material_sha256", "centre_closed_sha256")}
        if isinstance(data, list):
            return [subset(v) for v in data]
        return data

    view = subset(report)
    for candidate, source in zip(view["candidates"], report["candidates"]):
        if "preview" in candidate:
            candidate["junction_display"] = _junction_display(source["preview"])
            candidate["preview"]["directed_edges"] = source["bridge_geometry"]
    payload = json.dumps(view, allow_nan=False, separators=(",", ":"))
    escaped = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    template = files("nasolve").joinpath("data", "register-cyclic.html").read_text(encoding="utf-8")
    return template.replace("__CYCLIC_RECORD__", escaped).rstrip()


def print_summary(report):
    p = report["parent"]
    print(f"Parent: {p['sites']} sites, {p['paired_slots']} pairs, {p['joins']} directed joins. "
          f"Centre starts at {p['centre_start']}, target at {report['target_centre_start']}.")
    if report["protected_drawing_sites"]:
        names = ", ".join(f"{s}:{i}" for s, i in report["protected_drawing_sites"])
        print(f"Explicit site locks on the original drawing: {names}. These constrain assignments only.")
    for candidate in report["candidates"]:
        rods = " ".join(a["physical_rod"] for a in candidate["arm_mapping"])
        label = f"{candidate['degrees']:3}°  {rods}  {candidate['status']}"
        if "missing_slots" in candidate:
            print(f"{label}  {len(candidate['missing_slots'])} missing and {len(candidate['unused_sites'])} unused slots")
            continue
        view = candidate["preview"]
        summary = _junction_display(view)["text"]
        print(f"{label}  {view['changed_bases']} base changes, {len(view['new_edges'])} new joins, "
              f"ends {candidate['sticky_ends']['status']}. {summary}")
        print(f"      Centre 5′ on {view['centre_cut']['model_sites'][1]}, "
              f"P sites +{len(view['restored_phosphate_sites'])} / −{len(view['removed_phosphate_sites'])}")
    groups = report["equivalence"]
    if groups["physical_material"] != groups["ignoring_centre_cut"]:
        print("      Some assignments differ only at the centre opening. Preserve their individual cuts.")
    print("Original coordinates retained. No assignment selected. Use --json for paths, contacts and openings.")
