"""Place one source-defined internal deoxy phosphorothioate at explicitly named PDB sites."""
from collections import defaultdict
from hashlib import sha256
from math import dist, isfinite
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from .cif_attachment_sites import _model
from .cif_captured_geometry import _observed
from .cif_internal_phosphorothioate import prepare_internal_phosphorothioate
from .cif_linked_preparation import component_values
from .cif_phosphorothioate_audit import _PS_CONTACT_LIMIT, check_declared_contacts
from .cif_phosphorothioate_sites import _contexts, prepare_internal_phosphorothioate_sites
from .cif_stereochemistry_audit import _graph, VOLUME_EPSILON
from .junction_population_reference import _BASE_ATOMS
from .phosphate import _atoms, _MAX_PO, _MIN_PO
from .postmr_restoration import _SUGAR


POLICY_ID = "cif-canonical-deoxy-phosphorothioate-seed-v1"
_SUBSTITUENTS = {"DA": [("C6", "N6")], "DG": [("C6", "O6"), ("C2", "N2")],
                 "DC": [("C2", "O2"), ("C4", "N4")],
                 "DT": [("C2", "O2"), ("C4", "O4"), ("C5", "C7")]}
_BASE_H = {"DA": {"C8": 1, "N6": 2, "C2": 1}, "DG": {"C8": 1, "N1": 1, "N2": 2},
           "DC": {"N4": 2, "C5": 1, "C6": 1}, "DT": {"N3": 1, "C7": 3, "C6": 1}}
_HEADER = {"", "HEADER", "TITLE", "REMARK", "CRYST1", "ORIGX1", "ORIGX2", "ORIGX3",
           "SCALE1", "SCALE2", "SCALE3", "END"}


def _canonical_parent(source, code, roles):
    """Require the same named, neutral canonical base, including its tautomer and glycosidic bond."""
    values = {k.lower(): v for k, v in component_values(source, code).items()}
    elements, bonds, charges, neighbors = _graph(values)
    heavy = {n for n, e in elements.items() if e not in {"H", "D"}}
    base = heavy - _SUGAR.keys() - set(roles.values())
    matches = [p for p in _SUBSTITUENTS if base == set(_BASE_ATOMS[p[-1]].split())]
    if len(matches) != 1:
        raise ValueError("The source base must match the exact named atoms of a canonical deoxy parent")
    parent, = matches
    for field, expected in (("mon_nstd_parent_comp_id", parent), ("one_letter_code", parent[-1])):
        if any(v not in {".", "?", expected} for v in values.get("_chem_comp." + field, [])):
            raise ValueError("The declared chemical parent disagrees with the source base")
    ring = ["N1", "C2", "N3", "C4", "C5", "C6", "N1"]
    edges = list(zip(ring, ring[1:])) + _SUBSTITUENTS[parent]
    if parent in ("DA", "DG"):
        purine = ["C4", "N9", "C8", "N7", "C5"]
        edges += list(zip(purine, purine[1:])) + [("C1'", "N9")]
    else:
        edges += [("C1'", "N1")]
    actual = {frozenset((n, a)) for n in base for a in neighbors[n] if a in heavy}
    if actual != {frozenset(edge) for edge in edges}:
        raise ValueError("The source base or glycosidic bonds differ from the canonical parent")
    # With these named edges and the ordinary valences, the attached hydrogens
    # distinguish keto/amino forms without selecting a particular Kekulé form.
    for n in base:
        orders = [bonds[tuple(sorted((n, a)))] for a in neighbors[n]]
        hydrogen = sum(elements[a] == "H" for a in neighbors[n])
        if (elements[n] != n[0] or charges[n] != 0 or hydrogen != _BASE_H[parent].get(n, 0)
                or any(o not in {"SINGLE", "DOUBLE"} for o in orders)
                or len(orders) + orders.count("DOUBLE") != {"C": 4, "N": 3, "O": 2}[n[0]]):
            raise ValueError("The source base elements, valences, charges or hydrogens differ from the canonical parent")
    return parent, base


def _site(line):
    return (line[21].strip() or "_") + ":" + str(int(line[22:26]))


def _xyz(line):
    return tuple(float(line[i:i+8]) for i in (30, 38, 46))


def _pdb_records(raw, sites, edges):
    """Keep original records and line endings. Refuse dependent records we cannot update."""
    lines = raw.decode("ascii").splitlines(keepends=True)
    records = defaultdict(dict)
    segments, serials = {}, set()
    segment, previous = 0, None
    for index, line in enumerate(lines):
        kind = line[:6].strip()
        if kind in _HEADER:
            continue
        if kind not in {"ATOM", "HETATM", "TER"} or (kind != "TER" and line[:6] not in {"ATOM  ", "HETATM"}):
            raise ValueError(f"Unsupported PDB record in phosphorothioate seed: {kind}")
        if kind != "TER" or line[6:].strip():
            serial = line[6:11].strip()
            if not serial.isdecimal() or int(serial) <= 0 or int(serial) in serials:
                raise ValueError("Require unique positive decimal PDB atom and TER serials")
            serials.add(int(serial))
        if kind == "TER":
            if line[17:27].strip() and (previous is None or line[17:27] != previous):
                raise ValueError("A TER record does not identify the preceding residue")
            segment += 1
            previous = None
            continue
        site, atom = _site(line), line[12:16].strip()
        records[site][atom] = index
        segments[site] = segment
        previous = line[17:27]
        occupancy = float(line[54:60])
        if not isfinite(occupancy) or not 0 <= occupancy <= 1:
            raise ValueError(f"Invalid PDB occupancy at {site} {atom}")
        if site in sites and (occupancy == 0 or not isfinite(float(line[60:66]))
                              or line[78:80].strip() or line[76:78].strip().upper() in {"H", "D"}):
            raise ValueError(f"Require occupied, hydrogen-free target records with unambiguous charge at {site}")
    if any(segments[d] != segments[a] for d, a in edges):
        raise ValueError("A declared internal strand connection crosses an explicit PDB TER")
    return lines, records


def _placement(p, previous, oxygen, hand, target):
    choices = []
    for keep, replace in (("OP1", "OP2"), ("OP2", "OP1")):
        tip = oxygen[replace]
        length = dist(p, tip)
        if not _MIN_PO <= length <= _MAX_PO:
            raise ValueError("A canonical nonbridging oxygen is outside the bonded P–O range")
        sulfur = tuple(x + (y-x)*target/length for x, y in zip(p, tip))
        volume = _observed("chirality", [p, previous, oxygen[keep], sulfur])
        if abs(volume) <= VOLUME_EPSILON:
            raise ValueError("The two canonical oxygen rays give a degenerate phosphorus hand")
        if (volume > 0) == (hand == "positive"):
            choices.append((keep, replace, sulfur))
    if len(choices) != 1:
        raise ValueError("Require one oxygen ray matching the ordered phosphorus hand")
    return choices[0]


def _atom_field(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9']{0,3}", name):
        raise ValueError("The source atom name cannot be represented exactly in the PDB")
    return (" " + name).ljust(4) if len(name) < 4 else name


def _sulfur_contacts(lines, tips, records):
    """Gross same-image heavy-atom coincidences only; this is not a crystal contact search."""
    occupied = [(i, _xyz(lines[i]), lines[i][76:78].strip().upper()) for atoms in records.values() for i in atoms.values()
                if float(lines[i][54:60]) > 0 and lines[i][76:78].strip().upper() not in {"H", "D"}]
    for site, tip in tips.items():
        xyz = _xyz(lines[tip])
        for i, other, element in occupied:
            if i in (tip, records[site]["P"]):
                continue
            separation = dist(xyz, other)
            if element == "P" and separation <= _PS_CONTACT_LIMIT:
                raise ValueError(f"Additional same-image phosphorus within bonding distance of the sulfur at {site}")
            if separation < 1.5:
                raise ValueError(f"Same-image heavy atom overlaps the unbridged sulfur at {site} within 1.5 Å")


def construct_phosphorothioate_seed(model, output, *, source, numerical_reference, code,
                                    contexts, hands, link_inputs):
    """Publish a fresh PDB after verifying every specified hand, sugar and polymer link.

    One component may occupy several declared positions. An existing occupied site
    is checked in place. To construct a site, its canonical base, deoxyribose and
    both occupied phosphate oxygen rays must be present with exact atom identities.
    The PDB can carry ordinary headers and crystal transforms. Atom/sequence/link
    annotations, model numbers, alternate locations and insertion codes need separate
    treatment. This operation neither fits coordinates nor assigns absolute Rp/Sp.
    """
    model, output, source, reference = map(Path, (model, output, source, numerical_reference))
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    if not isinstance(code, str) or not re.fullmatch("[A-Z0-9]{1,3}", code) or code in _SUBSTITUENTS:
        raise ValueError("Require a distinct PDB-compatible modified component identity")
    raw = model.read_bytes()
    inventory = _model(raw)
    # Ask the common context validator about the intended product first. Its
    # coverage check also catches occupied occurrences omitted from the request.
    if not isinstance(hands, dict):
        raise ValueError("Supply an ordered hand for every phosphorothioate site")
    intended = {s: {"component": code} if s in hands else row for s, row in inventory.items()}
    sites, edges = _contexts(contexts, hands, intended, code)
    lines, records = _pdb_records(raw, sites, edges)
    check_declared_contacts(sites, _atoms(lines), _MAX_PO)
    product = prepare_internal_phosphorothioate(source, reference, code)
    if product["status"] != "PREPARED":
        raise ValueError("The internal component requires review: " + "; ".join(product["review_reasons"]))
    roles = product["roles"]
    if roles["phosphorus"] != "P":
        raise ValueError("Explicit native link selection requires the PDB phosphorus named P")
    parent, base = _canonical_parent(source, code, roles)
    target, = [t["target"] for t in product["retained_phosphate_terms"]
               if t["kind"] == "bond" and "sulfur" in t["roles"]]
    if not 1.5 < target <= _PS_CONTACT_LIMIT:
        raise ValueError("The supplied P–S target is outside the bonded phosphorothioate range")
    names = {n: n[0] for n in base | _SUGAR.keys() | {"P", "OP1", "OP2"}}
    oxygen_field, sulfur_field = [_atom_field(roles[k]) for k in ("retained_oxygen", "sulfur")]
    reports, tips = {}, {}
    for site, context in sites.items():
        host = inventory[site]["component"]
        row = dict(site=site, host_component=host, action="VALIDATED_EXISTING")
        atoms = records[site]
        if host != code:
            if host != parent or inventory[site]["atoms"] != names:
                raise ValueError(f"The occupied model differs from the exact {parent} canonical parent at {site}")
            donor_site = context["incoming_site"]
            if inventory[donor_site]["atoms"].get("O3'") != "O":
                raise ValueError(f"Missing or incorrect incoming 3′ oxygen at {donor_site}")
            p = _xyz(lines[atoms["P"]])
            oxygens = {name: _xyz(lines[atoms[name]]) for name in ("OP1", "OP2")}
            previous = _xyz(lines[records[donor_site]["O3'"]])
            keep, replace, sulfur = _placement(p, previous, oxygens, hands[site], target)
            fields = [f"{v:8.3f}" for v in sulfur]
            if any(len(v) != 8 for v in fields):
                raise ValueError("The constructed sulfur exceeds PDB coordinate field width")
            for i in atoms.values():
                lines[i] = lines[i][:17] + f"{code:>3}" + lines[i][20:]
            i = atoms[keep]
            lines[i] = lines[i][:12] + oxygen_field + lines[i][16:]
            i = atoms[replace]
            line = lines[i]
            lines[i] = line[:12] + sulfur_field + line[16:30] + "".join(fields) + line[54:76] + " S" + line[78:]
            tips[site] = i
            row.update(action="CONSTRUCTED", host_oxygen_replaced=replace, host_oxygen_retained=keep)
        else:
            if roles["sulfur"] not in atoms or "P" not in atoms:
                raise ValueError(f"Missing occupied sulfur or phosphorus at {site}")
            tips[site] = atoms[roles["sulfur"]]
        length = dist(_xyz(lines[tips[site]]), _xyz(lines[atoms["P"]]))
        if not 1.5 < length <= _PS_CONTACT_LIMIT:
            raise ValueError(f"Occupied sulfur is outside the bonded P–S range at {site}")
        row.update(observed_P_S_A=length)
        reports[site] = row
    _sulfur_contacts(lines, tips, records)
    candidate = "".join(lines).encode("ascii")
    with TemporaryDirectory(dir=output.parent, prefix=".sulfur-seed-") as tmp:
        stage = Path(tmp) / "candidate.pdb"
        stage.write_bytes(candidate)
        checked = prepare_internal_phosphorothioate_sites(source, reference, stage, Path(tmp)/"checked", code=code,
            contexts=contexts, hands=hands, link_inputs=link_inputs)
        accepted = checked["component_preparation"]
        inputs = checked["link_requests"]["inputs"]
        if (model.read_bytes() != raw or stage.read_bytes() != candidate
                or any(sha256(p.read_bytes()).hexdigest() != product[k] or product[k] != accepted[k]
                       for p, k in ((source, "source_sha256"), (reference, "reference_sha256")))
                or any(sha256(Path(path).read_bytes()).hexdigest() != pair[k]
                       for paths, pair in zip(link_inputs, inputs, strict=True)
                       for path, k in zip(paths, ("cif_sha256", "phil_sha256")))):
            raise ValueError("A model or source used to construct the phosphorothioate changed")
        for plan in checked["sites"]:
            reports[plan["site"]]["site_geometry"] = plan["site_geometry"]
        receipt = dict(schema_version=1, policy_id=POLICY_ID, status="CONSTRUCTED_REVIEW", component=code,
                       parent_sha256=sha256(raw).hexdigest(), output_sha256=sha256(candidate).hexdigest(),
                       source_sha256=product["source_sha256"], reference_sha256=product["reference_sha256"],
                       internal_component_sha256=product["output_sha256"], roles=roles, canonical_component=parent,
                       target_P_S_A=target, sites=[reports[s] for s in sorted(reports)],
                       link_inputs=[{k: row[k] for k in ("input_index", "link_id", "sites", "cif_sha256", "phil_sha256")}
                                    for row in inputs], native_qualification="NOT_RUN", absolute_cip_assignment="NOT_RUN",
                       automatic_adoption=False)
        os.link(stage, output)
    return receipt
