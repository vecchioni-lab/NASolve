"""Associate copies of identical DNA strands with their drawn pairs before extracting MR bodies."""

from __future__ import annotations

from collections import defaultdict
from itertools import permutations, product
import json
import math
import re
import shutil

from .automr_input import read_sequence_file
from .model_assessment import file_sha256
from .pre_mr_parts import _body_text, _required_atoms, _xyz
from .pre_mr_prediction import prediction_inputs, prediction_source

SCHEMA = "nasolve.duplex-parts/2"
ROLE = "duplexes_from_registered_parent"
_MAX_ASSIGNMENTS = 4096
_CONTACT_WINDOW = (2.2, 4.0)


def source_files(evidence):
    """Names are fixed by the format, independent of paths in an incoming receipt."""
    if not isinstance(evidence, dict) or "provider" not in evidence or "model_sha256" not in evidence:
        raise ValueError("Missing coordinate-parent evidence.")
    files = {"parent.pdb": evidence["model_sha256"]}
    if evidence["provider"] is not None:
        provider = evidence["provider"]
        if not isinstance(provider, dict):
            raise ValueError("Invalid prediction source.")
        files["naprep-provenance.json"] = provider.get("receipt_sha256")
        files["parent-target.txt"] = provider.get("target_sha256")
    return checked_source_files(files)


def checked_source_files(files):
    names = {"parent.pdb"}
    if (not isinstance(files, dict) or set(files) not in
            (names, names | {"naprep-provenance.json", "parent-target.txt"})
            or any(not isinstance(v, str) or not re.fullmatch(r"[0-9a-f]{64}", v) for v in files.values())):
        raise ValueError("Expected the frozen coordinate parent and its declared source files.")
    return files


def freeze_parent(root, parent, handoff, strands):
    if handoff is not None:
        sequence, parent, provider = prediction_inputs(handoff)
        if read_sequence_file(sequence) != strands:
            raise ValueError("The prediction handoff has different physical strand sequences or names.")
        shutil.copyfile(sequence, root / "parent-target.txt")
        shutil.copyfile(handoff / "naprep/naprep-provenance.json", root / "naprep-provenance.json")
        expected = provider["model_sha256"]
    else:
        if parent.suffix.lower() != ".pdb" or not parent.is_file():
            raise ValueError("Supply the complete canonical DNA parent as a PDB.")
        expected, provider = file_sha256(parent), None
    shutil.copyfile(parent, root / "parent.pdb")
    return {"model_sha256": expected, "provider": provider}


def contact_catalog():
    from .topostitch_contacts import _canonical_catalog

    installed = _canonical_catalog()
    effective = installed["effective_catalog"]
    pairs = {}
    for label, recipe in effective["recipes"].items():
        bonds = []
        for first, second, distance, _ in recipe["bonds"]:
            atoms = {}
            for ref in (first, second):
                base, role = ref.split(".")
                atoms[base] = effective["atom_roles"]["D" + base][role]
            bonds.append([atoms[label[0]], atoms[label[1]], distance])
        pairs[label] = bonds
    return {"source": installed["name"], "version": installed["version"], "contacts": pairs}


def parse_pins(values):
    pins = {}
    for value in values:
        pair = value.split("=")
        if len(pair) != 2 or any(len(c) != 1 for c in pair) or pair[0] in pins:
            raise ValueError("Use one --strand-copy PHYSICAL=PREDICTED per physical strand.")
        pins[pair[0]] = pair[1]
    return pins


def _parent_atoms(root, strands, evidence):
    for name, expected in source_files(evidence).items():
        path = root / name
        if path.is_symlink() or not path.is_file() or file_sha256(path) != expected:
            raise ValueError(f"The frozen coordinate source {name} is missing or has changed.")
    if evidence["provider"] is not None:
        raw = (root / "naprep-provenance.json").read_bytes()
        if (prediction_source(json.loads(raw), raw) != evidence["provider"]
                or evidence["provider"]["model_sha256"] != evidence["model_sha256"]
                or read_sequence_file(root / "parent-target.txt") != strands):
            raise ValueError("The recorded NAPrep source disagrees with the parent or physical strands.")
    rows = defaultdict(dict)
    models = 0
    for row in (root / "parent.pdb").read_text(encoding="ascii").splitlines():
        if row.startswith("MODEL "):
            models += 1
        if row[:6] not in {"ATOM  ", "HETATM"}:
            continue
        element = row[76:78].strip()
        if element in {"H", "D"}:
            continue
        if len(row) < 78:
            raise ValueError("Incomplete coordinate record in the parent PDB.")
        c, i, atom = row[21], int(row[22:26]), row[12:16].strip()
        if (c not in strands or not 1 <= i <= len(strands[c])
                or row[17:20].strip() != "D" + strands[c][i-1] or row[16] != " " or row[26] != " "
                or not atom or element != atom[:1] or atom in rows[c, i]
                or not 0 < float(row[54:60]) <= 1 or not all(map(math.isfinite, _xyz(row)))):
            raise ValueError(f"Ambiguous or unexpected heavy atom in the coordinate parent at {c}:{i} {atom}.")
        rows[c, i][atom] = row
    if models > 1:
        raise ValueError("The coordinate parent must contain one model.")
    for c, seq in strands.items():
        for i, base in enumerate(seq, 1):
            if rows[c, i].keys() != _required_atoms(base, i):
                raise ValueError(f"The parent needs complete canonical atoms and the declared 5′ OH at {c}:{i}.")
    return rows


def _pair_scores(plans, copies, rows, catalog):
    """Count each contact once for every possible assignment of its two physical strands."""
    if (not isinstance(catalog, dict) or catalog.get("source") != "NARestraints"
            or not isinstance(catalog.get("version"), str) or not isinstance(catalog.get("contacts"), dict)
            or set(catalog["contacts"]) != {"AT", "GC"}):
        raise ValueError("Expected the recorded canonical NARestraints contact definitions.")
    tables = catalog["contacts"]
    for label, count in (("AT", 2), ("GC", 3)):
        terms = tables[label]
        if (not isinstance(terms, list) or len(terms) != count
                or any(not isinstance(t, list) or len(t) != 3 or type(t[2]) not in (float, int)
                       or not math.isfinite(t[2]) or t[2] <= 0
                       or not isinstance(t[0], str) or t[0] not in _required_atoms(label[0], 1)
                       or not isinstance(t[1], str) or t[1] not in _required_atoms(label[1], 1) for t in terms)
                or len({(a, b) for a, b, _ in terms}) != count):
            raise ValueError("Invalid frozen canonical contact definitions.")
    scores = defaultdict(lambda: defaultdict(int))
    count = 0
    for plan in plans:
        paired = defaultdict(list)
        for site in plan["sites"]:
            paired[site["slot"]].append(site)
        for sites in paired.values():
            if len(sites) == 1:
                continue
            purine, pyrimidine = sorted(sites, key=lambda s: s["base"] not in "AG")
            terms = tables[purine["base"] + pyrimidine["base"]]
            a, b = purine["strand"], pyrimidine["strand"]
            count += len(terms)
            for ca, cb in product(copies[a], copies[b]):
                first, second = rows[ca, purine["position"]], rows[cb, pyrimidine["position"]]
                scores[a, b][ca, cb] += sum(
                    _CONTACT_WINDOW[0] <= math.dist(_xyz(first[u]), _xyz(second[v])) <= _CONTACT_WINDOW[1]
                    for u, v, _ in terms
                )
    return scores, count


def _assignment(strands, plans, atoms, catalog, pins):
    if (not isinstance(pins, dict) or any(not isinstance(v, str) for v in pins.values())
            or len(set(pins.values())) != len(pins)
            or any(a not in strands or b not in strands or strands[a] != strands[b] for a, b in pins.items())):
        raise ValueError("Each declared copy must have the identical sequence and may be used only once.")
    groups = defaultdict(list)
    for c in sorted(strands):
        groups[strands[c]].append(c)
    free = [([a for a in group if a not in pins], [c for c in group if c not in pins.values()])
            for group in groups.values()]
    total = math.prod(math.factorial(len(keys)) for keys, _ in free)
    if total > _MAX_ASSIGNMENTS:
        raise ValueError(f"{total} assignments exceed the {_MAX_ASSIGNMENTS} copy limit. Supply --strand-copy.")
    # Retain the literal labels as a reported control even if the caller pins a different copy.
    copies = {a: {a, b} for a, b in pins.items()}
    for keys, sources in free:
        for c in keys:
            copies[c] = set(sources) | {c}
    scores, contact_count = _pair_scores(plans, copies, atoms, catalog)

    def score(mapping):
        return sum(values[mapping[a], mapping[b]] for (a, b), values in scores.items())

    ranked = []
    for choices in product(*(permutations(sources) for _, sources in free)):
        mapping = dict(pins)
        for (keys, _), values in zip(free, choices, strict=True):
            mapping.update(zip(keys, values, strict=True))
        ranked.append((score(mapping), mapping))
    ranked.sort(key=lambda entry: -entry[0])
    top, best = ranked[0]
    tied = sum(n_score == top for n_score, _ in ranked)
    return {
        "status": "assigned" if tied == 1 else "ambiguous", "mapping": best if tied == 1 else None,
        "pins": pins, "considered": total, "tied_best": tied, "contacts": contact_count,
        "descriptive_distance_window_A": list(_CONTACT_WINDOW), "supported_contacts": top,
        "runner_up_contacts": ranked[1][0] if total > 1 else None,
        "literal_supported_contacts": score({c: c for c in strands}),
        "leading_maps": [m for s, m in ranked[:2] if s == top],
    }


def projected_bodies(root, strands, plans, bodies, evidence, catalog, pins, *, report_path=None):
    atoms = _parent_atoms(root, strands, evidence)
    assignment = _assignment(strands, plans, atoms, catalog, pins)
    mapping = assignment["mapping"]
    if mapping is None:
        if report_path is not None:
            report_path.write_text(json.dumps(assignment, indent=2) + "\n", encoding="utf-8")
        raise ValueError("The drawn contacts leave identical copies tied. Inspect copy-assignment.json and supply --strand-copy.")

    def source_rows(site):
        rows = atoms[mapping[site["strand"]], site["position"]]
        # The parent B column may hold a prediction confidence. Preserve occupancy and use a uniform search B.
        normalized = {at: row[:60] + " 20.00" + row[66:] for at, row in rows.items()}
        return normalized, rows.keys()

    contents = {body["id"]: _body_text(plan, body["chain_ids"], source_rows).encode("ascii")
                for plan, body in zip(plans, bodies, strict=True)}
    return assignment, contents
