"""Read, assemble and audit the actual atoms of an unplaced, seven-strand DNA body."""
from collections import Counter
import math
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from .fixed_track_seed import _bridge_geometry
from .junction_population_reference import _standard_sugar
from .pre_mr_parts import _required_atoms, _verify_written_body, _xyz


def read_parts(paths, records, plans):
    """Rejoin search-chain labels to their physical 5′→3′ identities."""
    points, rods = {}, {}
    for path, body, plan in zip(paths, records, plans, strict=True):
        _verify_written_body(path, plan, body["chain_ids"])
        inverse = {author: strand for strand, author in body["chain_ids"].items()}
        for row in path.read_text("ascii").splitlines():
            if row.startswith("ATOM  "):
                key = inverse[row[21]], int(row[22:26]), row[12:16].strip()
                if key in points:
                    raise ValueError(f"Overlapping physical atom among the duplexes: {key}")
                points[key] = _xyz(row)
                rods[key[:2]] = body["axis"]
    return sorted(points), np.array([points[k] for k in sorted(points)]), rods


def read_written(model, sequences):
    """Enforce the physical atom set, order, end chemistry and B40/Q1 writer."""
    import gemmi

    st = gemmi.read_structure(str(model))
    if len(st) != 1 or len(st[0]) != len(sequences) or {chain.name for chain in st[0]} != sequences.keys():
        raise ValueError("The written body does not contain the complete, separately named physical strands")
    active, ends = None, []
    for row in model.read_text("ascii").splitlines():
        if row[:6].strip() not in ("ATOM", "TER", "END"):
            raise ValueError("An unplaced whole-body PDB may contain only atoms and physical strand ends")
        if row.startswith("ATOM  "):
            if active is not None and active != row[21]:
                raise ValueError(f"Missing TER after the physical strand {active}")
            active = row[21]
        elif row[:6].strip() == "TER":
            if active is None or active in ends:
                raise ValueError("Unexpected TER in the whole-body PDB")
            ends.append(active)
            active = None
    if active is not None or set(ends) != sequences.keys():
        raise ValueError("Require one TER at the written end of every physical strand")
    sites = {}
    for chain in st[0]:
        seq = sequences[chain.name]
        if [res.seqid.num for res in chain] != list(range(1, len(seq)+1)):
            raise ValueError(f"Written residue order changed on strand {chain.name}")
        for i, (base, res) in enumerate(zip(seq, chain, strict=True), 1):
            if res.name != "D"+base or res.seqid.icode.strip():
                raise ValueError(f"Written base or residue identifier differs at {chain.name}:{i}")
            points = {}
            for atom in res:
                name = atom.name.strip()
                point = atom.pos.tolist()
                if (name in points or atom.altloc not in ("\0", " ") or atom.element.name != name[:1]
                        or not all(math.isfinite(v) for v in point) or atom.occ != 1.
                        or atom.b_iso != 40. or atom.aniso.nonzero()):
                    raise ValueError(f"Written atomic identity, XYZ, occupancy or ADP differs at {chain.name}:{i} {name}")
                points[name] = point
            if points.keys() != _required_atoms(base, i):
                raise ValueError(f"Written atom inventory or 5′ chemistry differs at {chain.name}:{i}")
            sites[chain.name, i] = points
    return sites


def local_exclusions(keys):
    """Across adjacent residues the covalent 1–2/1–3 pairs all traverse O3′–P."""
    index = {key: i for i, key in enumerate(keys)}
    blocked = set()
    for (c, pos, name), i in index.items():
        if name not in ("O3'", "C3'"):
            continue
        next_atoms = ("P", "O5'", "OP1", "OP2") if name == "O3'" else ("P",)
        for atom in next_atoms:
            j = index.get((c, pos+1, atom))
            if j is not None:
                blocked.add(min(i, j)*len(keys) + max(i, j))
    return np.array(sorted(blocked), dtype=int)


def close_contacts(keys, xyz, rods, cutoff=2.2):
    pairs = cKDTree(xyz).query_pairs(cutoff, output_type="ndarray")
    a, b = pairs.T
    blocked = np.isin(a*len(keys)+b, local_exclusions(keys))
    result = []
    for i, j in pairs[~blocked]:
        k, m = keys[i], keys[j]
        distance = math.dist(xyz[i], xyz[j])
        if k[:2] != m[:2] and distance < cutoff:
            result.append({"atoms": [list(k), list(m)], "distance_A": distance, "interarm": rods[k[:2]] != rods[m[:2]]})
    return sorted(result, key=lambda row: (row["distance_A"], row["atoms"]))


def audit_model(model, sequences, rods, reference_sign):
    sites = read_written(model, sequences)
    if sites.keys() != rods.keys():
        raise ValueError("Written sites and design slots differ")
    keys = [(c, i, name) for (c, i), atoms in sorted(sites.items()) for name in sorted(atoms)]
    contacts = close_contacts(keys, np.array([sites[k[:2]][k[2]] for k in keys]), rods)
    hands, links = [], []
    for (c, i), atoms in sites.items():
        _, issue = _standard_sugar("D"+sequences[c][i-1], {k:(v,k[0]) for k,v in atoms.items()}, acceptor=i>1)
        if issue:
            hands.append({"site": [c, i], "reason": issue})
        if i == 1:
            continue
        prev = sites[c, i-1]
        row = {"strand": c, "after": i-1, "crossover": rods[c,i-1] != rods[c,i],
               "O3_P_A": math.dist(prev["O3'"], atoms["P"])}
        try:
            geom = _bridge_geometry(prev, atoms)
            row.update(named_order=geom["named_order"], named_P_O_A=geom["P_O_lengths_A"])
            if geom["named_order"] != reference_sign:
                row["issue"] = "oxygen order differs from the ideal intact phosphates"
        except ValueError as exc:
            row["issue"] = str(exc)
        links.append(row)
    return {"sites": len(sites), "atoms": len(keys), "ordered_sequences": sequences,
            "five_prime_OH": [[c, 1, "O5'"] for c in sorted(sequences)],
            "three_prime_ends": [[c,len(sequences[c]),"O3'"] for c in sorted(sequences)],
            "links": links, "crossovers": sum(r["crossover"] for r in links),
            "phosphate_issues": sum("issue" in r for r in links), "sugar_issues": hands,
            "short_contacts_below_2p2_A": contacts, "interarm_shorts": sum(r["interarm"] for r in contacts)}


def template_geometry(keys, points, rods, sequences):
    """Measure the five crossover targets and named P hand from intact canonical duplexes."""
    index = dict(zip(keys, points))
    targets, signs = [], set()
    terms = (("O3'","P"), ("C3'","P"), ("O3'","O5'"), ("O3'","OP1"), ("O3'","OP2"))
    links = [(c,i) for c, seq in sequences.items() for i in range(1,len(seq))]
    crossings = [(c,i) for c,i in links if rods[c,i] != rods[c,i+1]]
    edges = Counter(tuple(sorted((rods[c,i], rods[c,i+1]))) for c,i in crossings)
    if len(edges) != 3 or set(edges.values()) != {2}:
        raise ValueError("Require two directed crossover joins per pair of duplex rods")
    for c,i in links:
        if rods[c,i] == rods[c,i+1]:
            left = {name:index[c,i,name] for name in ("O3'","C3'")}
            right = {name:index[c,i+1,name] for name in ("P","O5'","C5'","OP1","OP2")}
            signs.add(_bridge_geometry(left, right)["named_order"])
            targets.append([math.dist(left[a], right[b]) for a,b in terms])
    if len(signs) != 1 or not targets:
        raise ValueError("Intact Coot link templates must share a resolved named phosphate order")
    return crossings, terms, np.median(targets, axis=0), signs.pop()


def write_unplaced(path, keys, xyz, sequences):
    import gemmi
    from .fixed_track_seed import _write_model

    template = gemmi.Structure()
    sites = {}
    for (c,i,name), point in zip(keys, xyz, strict=True):
        sites.setdefault((c,i), {})[name] = point
    _write_model(Path(path), template, sequences, sites, gemmi)
    # The unplaced search model has no experimental unit cell or space group.
    lines = path.read_text("ascii").splitlines()
    path.write_text("\n".join(line for line in lines if not line.startswith(("CRYST1", "SCALE"))) + "\n", "ascii")
