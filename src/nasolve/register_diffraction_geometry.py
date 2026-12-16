"""Check both native dry-run and final GEO against the physically ordered DNA model."""
from __future__ import annotations

from collections import Counter
import math
from pathlib import Path
import re

from .cif_explicit_na_policy import _model
from .cif_na_policy import _parse, _requests, _signature
from .cif_phosphate_angles import visit_printed_angles
from .cif_phosphate_restraints import _DONOR, _PATHS, _undirected
from .cif_printed_parallelity import _LABEL, _SECTION, parse_printed_parallelity
from .refinement_link_geometry import _model_labels, _printed_rows, _within


def _key(row):
    site, component, name = row
    c, n = site.split(":")
    return c, int(n), name


def _force_signature(row):
    row = {**row, "atoms": tuple(map(tuple, row["atoms"]))}
    if "j_atoms" in row:
        row["j_atoms"] = tuple(map(tuple, row["j_atoms"]))
    key = _signature(row["kind"], row)
    # Plane A/B orientation matters to the native parallelity gradient.
    return (key, tuple(sorted(row["atoms"]))) if row["kind"] == "parallelity" else (key, ())


def _eff_edits(eff, model, expected):
    section = re.findall(r"^  geometry_restraints\.edits \{\s*\n(.*?)^  \}\s*$", eff, re.M | re.S)
    if len(section) != 1:
        raise ValueError("Missing unique native effective geometry edits")
    raw = re.sub(r"\\\n\s*", " ", section[0])
    nodes, _ = _parse("edits {\n" + raw + "\n}\n")
    blocks = []
    for node in nodes[0]["children"]:
        fields = node["fields"]
        if all(v == "None" for k, v in fields.items() if k.startswith("atom_selection")):
            continue
        name = node["path"].split(".")[-1]
        if (name not in {"bond", "angle", "parallelity"} or fields["action"].split()[0] != "*add"
                or fields.get("symmetry_operation", "None") != "None" or fields.get("top_out", "False") != "False"
                or fields.get("slack", "None") not in ("None", "0", "0.0")):
            raise ValueError("Unexpected active native edit or non-harmonic bond")
        items = [f"{k} = {v}" for k, v in fields.items() if k.startswith("atom_selection") or
                 k in {"sigma", "angle_ideal", "distance_ideal", "target_angle_deg"}]
        blocks.append(f"{name} {{\naction = add\n" + "\n".join(items) + "\n}")
    atoms = _model(model)[1]
    identities = {a["label"]: (a["identity"]["chain_id"], int(a["identity"]["resseq"]), a["atom_id"])
                  for a in atoms}
    received = _requests("geometry_restraints.edits {\n" + "\n".join(blocks) + "\n}", atoms)
    for row in received:
        for field in ("atoms", "j_atoms") if row["kind"] == "parallelity" else ("atoms",):
            row[field] = [identities[x] for x in row[field]]
    if Counter(map(_force_signature, received)) != Counter(map(_force_signature, expected)):
        raise ValueError("Effective native restraint selections, targets, widths or ordered planes differ")


def _torsions(text, labels):
    section = None
    count = 0
    rows = []
    for line in text.splitlines():
        header = _SECTION.fullmatch(line) if "|" in line else None
        if header:
            if section is not None and count != section:
                raise ValueError("Incomplete native dihedral section")
            section = int(header[4]) if header.groups()[:2] == ("Dihedral angle", "covalent geometry") else None
            count = 0
        elif section is not None:
            if line.startswith("dihedral "):
                rows.append([])
                count += 1
            if "pdb=\"" in line:
                match = _LABEL.search(line)
                if not rows or not match or line[match.end():].strip():
                    raise ValueError("Unknown or image-transformed covalent dihedral")
                rows[-1].append(_key(labels[match[0][5:-1]][0]))
    if section is not None and count != section:
        raise ValueError("Incomplete final dihedral section")
    if not rows or any(len(row) != 4 for row in rows):
        raise ValueError("Missing or incomplete native torsion rows")
    return rows


def _check_backbone(native, joins):
    for kind, paths in _PATHS.items():
        wanted = Counter()
        for a, b in joins:
            for path in paths:
                wanted[_undirected(tuple((*a, n) if n in _DONOR else (*b, n) for n in path.split()))] += 1
        if wanted != native[kind]:
            raise ValueError(f"Native {kind} graph differs from the actual strand ends and directed links")


def _physical_graph(geo, model, job):
    _, labels = _model_labels(model)
    text = geo.read_text()
    expected = {}
    for r in job["forces"]:
        endpoints = tuple(map(tuple, r["atoms"]))
        key = (r["kind"], _undirected(endpoints))
        if r["kind"] == "parallelity":
            key = ("parallelity", tuple(sorted(endpoints)), tuple(sorted(map(tuple, r["j_atoms"]))))
        if key in expected:
            raise ValueError("Repeated expected force")
        expected[key] = r
    found, native, edges = set(), {k: Counter() for k in _PATHS}, []
    worst = {k: [] for k in ("bond", "angle")}

    def visit(kind, atoms, origin, ideal, sigma, measured=None):
        atoms = tuple(map(_key, atoms))
        if origin == "covalent geometry":
            if kind == "bond":
                edges.append(atoms)
            if len({k[:2] for k in atoms}) > 1:
                native["bond_simple" if kind == "bond" else kind][_undirected(atoms)] += 1
            deviation = abs((float(ideal) - float(measured)) / float(sigma))
            if deviation > 4:
                worst[kind].append({"atoms": atoms, "z_printed": deviation})
        elif origin == "User supplied":
            key = (kind, _undirected(atoms))
            r = expected.get(key)
            target = "distance_ideal" if kind == "bond" else "angle_ideal"
            if (not r or key in found or not _within(r[target], ideal) or
                    not _within(1 / math.sqrt(r["weight"]), sigma)):
                raise ValueError(f"Native {kind} differs in identity, target or sigma at {atoms}")
            found.add(key)
        else:
            raise ValueError(f"Unexpected {kind} origin {origin}")

    _, bonds = _printed_rows(text, labels, intra_components={"DA", "DC", "DG", "DT"})
    for atoms, origin, v, image in bonds:
        if image:
            raise ValueError("Unexpected covalent or edited bond to a symmetry mate")
        visit("bond", atoms, origin, v["ideal"], v["sigma"], v["model"])

    def angle(atoms, ops, origin, v):
        if any(ops):
            raise ValueError("Unexpected covalent or edited angle to a symmetry mate")
        visit("angle", atoms, origin, v[0], v[3], v[1])
    visit_printed_angles(text, labels, angle)
    for atoms in _torsions(text, labels):
        if len({k[:2] for k in atoms}) > 1:
            native["dihedral"][_undirected(tuple(atoms))] += 1
    for sec in parse_printed_parallelity(text)["sections"]:
        if sec["origin"] != "User supplied":
            raise ValueError("Unexpected parallelity origin")
        for row in sec["restraints"]:
            planes = [tuple(sorted(_key(labels[s[5:-1]][0]) for s in row[v])) for v in ("plane_1", "plane_2")]
            key = ("parallelity", *planes)
            r = expected.get(key)
            if not r or key in found or not _within(1 / math.sqrt(r["weight"]), row["printed_values"]["sigma"]):
                raise ValueError("Native ordered plane atoms or sigma differ")
            found.add(key)
    for line in text.splitlines():
        head = _SECTION.fullmatch(line) if "|" in line else None
        if head and head[2] == "User supplied" and head[1] not in ("Bond", "Bond angle", "Parallelity"):
            raise ValueError(f"Unexpected user-supplied {head[1]}")
    if found != expected.keys():
        raise ValueError("The native GEO is missing requested drawn forces")
    _check_backbone(native, job["joins"])
    return edges, {"physical_backbone_counts": {k: sum(v.values()) for k, v in native.items()},
                   "matched_explicit_forces": len(found), "written_covalent_outliers_over_4sigma": worst}


def _check_start(readback, *, try_periodic_clashes):
    if (readback["sugar_issues"] or readback["phosphate_issues"]
            or readback["internal_contacts"]["below_2_2"]):
        raise ValueError("Starting chemistry or internal contacts require review before diffraction")
    count = len(readback["directed_periodic_contacts_under_2_2_A"])
    if count and not try_periodic_clashes:
        raise ValueError(f"Starting model has {count} directed periodic contacts below 2.2 Å. "
                         "Inspect the crystal neighbours under Nonbonded in the affected role’s "
                         "preflight/refined_001.geo before diffraction.")


def audit_role(folder, job, *, preflight, try_periodic_clashes=False):
    import gemmi
    import numpy as np
    from .nick_catcher import _name, _alt, _read_model
    from .register_recovery_geometry import ContactFloor, measure_bridges, molecule, packing
    input_path = folder.parent / job["model"]
    parent, keys, old, _ = molecule(input_path, job["sites"])
    model = folder / ("after-start-tidy.pdb" if preflight else "refined_001.pdb")
    structure, target = _read_model(model, None, gemmi)
    if (not structure.find_spacegroup() or parent.find_spacegroup().operations() != structure.find_spacegroup().operations()
            or not structure.cell.is_similar(parent.cell, 1e-4, .02)):
        raise ValueError("Native writer changed the starting crystal frame")
    index = {k: i for i, k in enumerate(keys)}
    xyz = np.zeros((len(keys), 3))
    present, sites, u = set(), {}, []
    for chain in target:
        for res in chain:
            i = res.seqid.num
            for atom in res:
                k = chain.name, i, _name(atom)
                if (k not in index or k in present or _alt(atom) or res.seqid.icode.strip() or
                        res.name != "D" + job["sites"][chain.name][i-1] or
                        atom.element.name != k[-1][0] or atom.occ != 1.0):
                    raise ValueError(f"Native output changed residue/atom identity or Q at {k}")
                if preflight and (atom.b_iso != 40.0 or atom.aniso.nonzero()):
                    raise ValueError("Native zero-cycle input changed B40")
                if not preflight:
                    u.append(float(np.linalg.eigvalsh(np.asarray(atom.aniso.as_mat33()))[0])
                             if atom.aniso.nonzero() else float(atom.b_iso / (8 * math.pi**2)))
                present.add(k)
                sites.setdefault(k[:2], {})[k[-1]] = atom.pos.tolist()
                xyz[index[k]] = atom.pos.tolist()
    if present != set(keys) or not np.isfinite(xyz).all():
        raise ValueError("Incomplete or invalid native writer coordinates")
    if preflight and np.max(np.abs(xyz - old)) > .00051:
        raise ValueError("Native B40 intake moved an atom beyond PDB quantization")
    scores = folder / "refined_001.log"
    text = scores.read_text()
    for setting, count in [("group_adp", sum(map(len, job["sites"].values()))), ("tls", 1)]:
        if not re.search(rf"^\s*{setting}\s*=\s*True\s*\({len(keys)} atoms in {count} groups\)", text, re.M):
            raise ValueError(f"Expected native {setting} selection did not resolve")
    eff = (folder / "refined_001.eff").read_text()
    _eff_edits(eff, model, job["forces"])
    edges, readback = _physical_graph(folder / ("refined_001.geo" if preflight else "refined_001_final.geo"),
                                      model, job)
    measure = measure_bridges(sites, job)
    _, _, contacts = ContactFloor([(index[a], index[b]) for a, b in edges], keys).evaluate(xyz)
    periodic = packing(structure, keys, xyz)
    distance = [v["O3_P_A"] for v in measure["joins"]]
    c1 = np.array([k[-1] == "C1'" for k in keys])
    readback.update(atom_count=len(keys), residue_count=len(sites), five_prime_OH=len(job["sites"]),
        crossovers=job["crossovers"], bond_range_A=[min(distance), max(distance)] if distance else None,
        sugar_issues=measure["sugar_issues"], phosphate_issues=measure["phosphate_issues"],
        internal_contacts=contacts, directed_periodic_contacts_under_2_2_A=periodic,
        C1_RMS_motion_A=float(np.sqrt(np.mean(np.sum((xyz[c1]-old[c1])**2, axis=1)))),
        fully_resolved_effective_forces=True)
    if preflight:
        _check_start(readback, try_periodic_clashes=try_periodic_clashes)
    else:
        weights = re.findall(r"\|\s*wxc = ([\d.]+)\s+wxc_scale = ([\d.]+)\s+wc = ([\d.]+)", text)
        if len(weights) != 4 or any(tuple(map(float, values)) != (1., 1., 1.) for values in weights):
            raise ValueError("Expected fixed relative XYZ coefficient in each of four macrocycles")
        readback.update(effective_XYZ_weights=[1] * 4, nonpositive_total_U=int(sum(v <= 0 for v in u)))
    return readback
