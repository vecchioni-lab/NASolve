"""Measure one closed three-copy orbit without treating the full molecule as its ASU."""
from __future__ import annotations

from collections import Counter
from hashlib import sha256
from importlib.resources import files
import json
import math

from .pre_mr_assembly import _source_residues, assemble_image
from .pre_mr_parts import _P, within_body_link
from .pre_mr_repeat_images import measured_repeat_arm


def dna_reach_limits():
    """A generous upper bound on reach, conditional on the packaged DNA intervals."""
    raw = files("nasolve").joinpath("data", "chemical_references", "na_val_2026_junctions.json").read_bytes()
    ref = json.loads(raw)
    features = ("O3pr2-P", "O5p-P", "O3pr2-P-O5p", "O3p-C3p", "O5p-C5p")
    maxima = {key: ref["features"]["DNA"][key][1] for key in features}
    a, b, angle, left, right = maxima.values()
    # The published bridge angle is obtuse. At its upper limit the O–O span
    # increases with either P–O length. Let both flanking C–O bonds point out.
    oxygen = math.sqrt(a*a + b*b - 2*a*b*math.cos(math.radians(angle)))
    return {"family": "DNA", "reference_sha256": sha256(raw).hexdigest(), "source": ref["source"],
            "article": ref["article"], "upper_limits_A_or_deg": maxima,
            "O3_O5_max_A": oxygen, "C3_C5_max_A": left + oxygen + right}


def _reach(start, end, limits):
    """At least one of two endpoints must cover half the excess, even if both move."""
    oxygen = math.dist(start["O3"], end["O5"])
    carbon = math.dist(start["C3"], end["C5"])
    return {"C3_C5_A": carbon, "O3_O5_A": oxygen,
            "carbon_floor_A": max(0., (carbon - limits["C3_C5_max_A"]) / 2),
            "oxygen_floor_A": max(0., (oxygen - limits["O3_O5_max_A"]) / 2)}


def _periodic(frame, sources):
    """Keep both directions until the physical 5′ inventory of each image is known."""
    import gemmi
    import numpy as np
    from .register_recovery_geometry import packing

    structure = gemmi.Structure()
    structure.cell = gemmi.UnitCell(*frame["cell"])
    structure.spacegroup_hm = frame["space_group"]
    rows = [((*site, a.name), list(a.pos)) for site, residue in sources.items() for a in residue]
    hits = packing(structure, [k for k, _ in rows], np.array([p for _, p in rows]))
    unique = {}
    for hit in hits:
        a, op, b = hit["source"], hit["image"], hit["target"]
        inverse = gemmi.Op(op).inverse().triplet()
        key = min((a, op, b), (b, inverse, a))
        unique.setdefault(key, hit["distance_A"])
    undirected = [{"source": a, "image": g, "target": b, "distance_A": d}
                  for (a, g, b), d in sorted(unique.items())]
    return hits, undirected


def _external(images, hits, copies):
    """h·g is outside the assembly iff g is outside its three-element subgroup."""
    import gemmi

    outside = []
    for contact in hits:
        if contact["image"] in images:
            continue
        chain, n, atom = contact["source"]
        source_sites = copies[chain, n]
        other = gemmi.Op(contact["image"])
        for image, (strand, pos) in zip(images, source_sites, strict=True):
            if pos == 1 and atom in _P:
                continue  # The individual molecule has no incoming phosphate here.
            outside.append({"source": [strand, pos, atom], "target_asu": contact["target"],
                            "image": gemmi.Op(image).combine(other).triplet(),
                            "distance_A": contact["distance_A"]})
    return outside


def _register(repeat, chains):
    """Reuse the physical strand address of each nucleotide and its exact orbit index."""
    multiplicity = Counter(s["slot"] for s in repeat["sites"])
    register, copies = {}, {}
    for row in repeat["sites"]:
        strand, pos = row["physical_sites"][0]
        copies[chains[strand], pos] = row["physical_sites"]
        for arm, site in enumerate(row["physical_sites"]):
            register[tuple(site)] = {"arm": arm, "side": row["side"], "slot": row["slot"],
                                     "paired": multiplicity[row["slot"]] == 2}
    return register, copies


def _molecule(raw, register):
    sites, contacts, _ = physical_geometry(raw, register)
    return sites, contacts


def physical_geometry(raw, register):
    """Measure a checked expansion or an edit with exactly the same atom inventory."""
    import gemmi
    import numpy as np
    from .pre_mr_whole_geometry import close_contacts

    written = gemmi.make_structure_from_block(gemmi.cif.read_string(raw).sole_block())
    atoms, sites = {}, []
    for chain in written[0]:
        for residue in chain:
            site = chain.name, residue.seqid.num
            points = {a.name: list(a.pos) for a in residue}
            atoms.update({(*site, k): v for k, v in points.items()})
            sites.append({"strand": site[0], "position": site[1], "base": residue.name[1:],
                          **register[site], "C1": points["C1'"], "O3": points["O3'"],
                          "O5": points["O5'"], "P": points.get("P"),
                          "C3": points["C3'"], "C5": points["C5'"]})
    arms = {site: row["arm"] for site, row in register.items()}
    keys = sorted(atoms)
    contacts = close_contacts(keys, np.array([atoms[k] for k in keys]), arms)
    for hit in contacts:
        hit["overhang"] = any(not register[c, n]["paired"] for c, n, _ in hit["atoms"])
        hit["xyz"] = [atoms[tuple(k)] for k in hit["atoms"]]
    return sites, contacts, atoms


def _summarize(contacts):
    return {"below_2_2": len(contacts), "below_1_2": sum(h["distance_A"] < 1.2 for h in contacts),
            "closest_A": min((h["distance_A"] for h in contacts), default=None)}


def _review(report, raw, operation, register, copies, hits, limits):
    sites, contacts = _molecule(raw, register)
    external = _external(report["images"], hits, copies)
    by_site = {(s["strand"], s["position"]): s for s in sites}
    crossings = []
    for link in report["crossovers"]:
        strand, pos = link["strand"], link["after"]
        reach = _reach(by_site[strand, pos], by_site[strand, pos + 1], limits)
        crossings.append({**link, "reach": reach})
    links = report["backbone_links"]
    opening = centre_opening(report, sites, crossings)
    if len(links) != len(sites) - len(report["strands"]) or any(not math.isfinite(x["distance_A"]) for x in links):
        raise ValueError("Cannot account for every directed backbone step of the physical assembly.")
    passing = sum(within_body_link(row["distance_A"]) for row in links)
    return {
        "operation": operation, "images": report["images"],
        "molecule_sha256": report["model"]["sha256"], "sites": sites,
        "terminal_phosphates_removed": report["terminal_phosphates_removed"], "opening": opening,
        "backbone_links": links, "crossovers": crossings,
        "in_range_links": passing,
        "in_range_crossings": sum(within_body_link(row["distance_A"]) for row in crossings),
        "maximum_A": max(row["distance_A"] for row in crossings),
        **contact_counts(contacts),
        "contacts": contacts, "external_directed": external,
        "status": "RECONSTRUCTION_REQUIRED" if passing != len(links) or contacts or external
                  else "REVIEW_CHEMISTRY_AND_DENSITY",
    }


def centre_opening(report, sites, crossings):
    """The centre can open at one junction. Its O3′–O5′ gap is never an O3′–P link."""
    centre = [s for s in sites if s["strand"] == report["centre"]]
    end, start = centre[-1], centre[0]
    opening = {"strand": report["centre"], "after": end["position"], "donor_image": end["arm"],
               "acceptor_image": start["arm"], "O3_O5_A": math.dist(end["O3"], start["O5"]),
               "at_junction": end["arm"] != start["arm"]}
    directions = [(x["donor_image"], x["acceptor_image"]) for x in crossings]
    if opening["at_junction"]:
        directions.append((end["arm"], start["arm"]))
    if len(directions) != 6 or set(directions) != {(i, j) for i in range(3) for j in range(3) if i != j}:
        raise ValueError("Cannot resolve three reciprocal junctions from the physical crossings and centre opening.")
    return opening


def contact_counts(contacts):
    between = [h for h in contacts if h["interarm"]]
    return {
        "in_molecule": _summarize(contacts), "interarm": _summarize(between),
        "interarm_overhang": _summarize([h for h in between if h["overhang"]]),
        "interarm_paired": _summarize([h for h in between if not h["overhang"]]),
    }


def measure_rank(packet, pose, strands, limits):
    """Retain every finite sense and every tied integer translation of a written rank."""
    with measured_repeat_arm(packet, pose) as (model, repeat, orbits):
        sources = _source_residues(model, orbits["measured_model_sha256"])
        register, copies = _register(repeat, pose["bodies"][0]["chain_ids"])
        hits, periodic = _periodic(pose["map_frame"], sources)
        assemblies = []
        for choice in orbits["by_operation"]:
            for generator in [choice["generator"], *choice["tied_generators"]]:
                report, raw = assemble_image(strands, pose, repeat, sources, orbits, generator)
                assemblies.append(_review(report, raw, choice["operation"], register, copies, hits, limits))
    closest = min(range(len(assemblies)), key=lambda idx: assemblies[idx]["maximum_A"])
    return {**{key: pose[key] for key in ("rank", "score_kind", "tfz", "llg", "model", "map", "map_frame",
                                         "same_signed_indices")},
            "body_cycle": orbits["body_cycle"], "template_breaks": orbits["template_breaks"],
            "asu_periodic_unique": periodic, "closest_index": closest, "assemblies": assemblies}
