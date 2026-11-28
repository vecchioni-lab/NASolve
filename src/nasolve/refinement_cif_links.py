"""Compare explicit site-selected CIF link restraints with a written Phenix PDB and GEO."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from math import asin, degrees, dist, isfinite, sqrt
from pathlib import Path
import re

from Bio.PDB.PDBExceptions import PDBConstructionException

from .cif_captured_geometry import _observed
from .cif_dihedral_conditioning import dihedral_geometry
from .cif_doctor import _cif_tokens, _duplicate_tags
from .cif_fana_junction import _weight
from .cif_na_policy import _parse, _path
from .cif_phosphate_angles import _label, _reads_as, visit_printed_angles
from .cif_printed_parallelity import _NUMBER, _SECTION
from .cif_terminal_qualification import _rows
from .ligand_profiles import _blocks
from .refinement_link_geometry import _model_labels, _printed_rows, _within


POLICY_ID = "phenix-site-selected-cif-link-readback-v1"
REQUEST_POLICY_ID = "phenix-site-selected-cif-link-requests-v1"
_ORIGIN = "User cif_link"
_KINDS = {"Bond": "bond", "Bond angle": "angle", "Dihedral angle": "dihedral", "Chirality": "chirality"}
_CATEGORIES = {"_chem_link_bond": "bond", "_chem_link_angle": "angle",
               "_chem_link_tor": "dihedral", "_chem_link_chir": "chirality"}
_ENDS = {"bond": (1, 2), "angle": (1, 2, 3), "dihedral": (1, 2, 3, 4), "chirality": ("centre", 1, 2, 3)}
_META = {"id", "name", "comp_id_1", "comp_id_2", "group_comp_1", "group_comp_2", "mod_id_1", "mod_id_2"}
_SELECTOR = re.compile(r"chain\s+([A-Za-z0-9])\s+and\s+(?:resseq|resid)\s+(-?(?:0|[1-9][0-9]*))"
                       r"\s+and\s+resname\s+([A-Z0-9]{1,3})")
_ARM_ERROR = sqrt(3) * .001  # Two F8.3 Cartesian endpoints can move by this much relative to one another.


def _need(condition, reason):
    if not condition:
        raise ValueError(reason)


def _digest(data):
    return sha256(data).hexdigest()


def _number(value):
    _need(isinstance(value, str) and _NUMBER.fullmatch(value) and isfinite(float(value)),
          f"Expected a finite numeric value, found {value!r}")
    return float(value)


def _key(kind, endpoints):
    atoms = tuple(tuple(a) for a in endpoints)
    if kind == "chirality":
        return kind, (atoms[0], *sorted(atoms[1:]))
    return kind, min(atoms, atoms[::-1])


def _hand_basis(endpoints):
    neighbors = endpoints[1:]
    return -1 if sum(a > b for i, a in enumerate(neighbors) for b in neighbors[i+1:]) % 2 else 1


def _selection(data):
    nodes, _ = _parse(data.decode("utf-8"))
    blocks = []
    for node in nodes:
        scope = _path(node)
        if scope == "pdb_interpretation.apply_cif_link":
            _need(not node["children"] and set(node["fields"]) == {"data_link", "residue_selection_1", "residue_selection_2"},
                  "Require data_link and both residue selections in each apply_cif_link block")
            blocks.append(node["fields"])
        else:
            _need(scope in {"refinement", "pdb_interpretation"} and not node["fields"],
                  f"Unsupported link PHIL scope or fields in {scope}")
    _need(len(blocks) == 1, "Require one explicit apply_cif_link block per CIF/PHIL pair")
    fields = blocks[0]
    _need(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_+.-]*", fields["data_link"]), "Unsupported PHIL data_link identifier")
    sites = []
    for i in (1, 2):
        selected = _SELECTOR.fullmatch(fields[f"residue_selection_{i}"])
        _need(selected, f"Require literal chain, residue number and component in residue_selection_{i}")
        sites.append((selected[1] + ":" + selected[2], selected[3]))
    _need(sites[0][0] != sites[1][0], "Both residue selections name the same site")
    return fields["data_link"], sites


def _models(path, raw):
    read, labels = _model_labels(path)
    _need(read == raw, "Model changed during atom selection")
    elements = {}
    for line in raw.decode("ascii").splitlines():
        if line[:6] in {"ATOM  ", "HETATM"}:
            atom = labels[line[12:27]][0]
            try:
                occupied = 0 < float(line[54:60]) <= 1
            except ValueError:
                occupied = False
            if occupied:
                elements[atom] = line[76:78].strip().upper()
    return labels, elements


def _source_tables(path, data):
    """Retain each supported row. Reject CIF layouts that could hide a second definition."""
    tokens = list(_cif_tokens(data.decode("utf-8")))
    _need(tokens and not tokens[0][1] and tokens[0][0].lower().startswith("data_"), "Require CIF data blocks")
    blocks = _blocks(path)
    _need(tokens == [t for block in blocks for t in _cif_tokens(block.text)], "CIF blocks differ from the supplied bytes")
    _need(len(blocks) == 2, "Require one link_list and one named link definition per CIF")
    checked = {}
    for block in blocks:
        _need(not _duplicate_tags(block.text), "Duplicate CIF tags can conceal an earlier definition")
        values = {k.lower(): v for k, v in block.values.items() if k != "data_"}
        # The CIF1 reader can leave a last unattached token unrepresented.
        meaningful = sum(1 for value, quoted in _cif_tokens(block.text) if quoted or value.lower() != "loop_")
        _need(meaningful == 1 + sum(1 + len(column) for column in values.values()), "Unconsumed CIF fields or values")
        checked[block.values["data_"]] = values
    _need("link_list" in checked, "Missing CIF link_list")
    meta = checked.pop("link_list")
    name, definition = next(iter(checked.items()))
    _need(all(k.startswith("_chem_link.") for k in meta), "Unsupported category in the link_list")
    rows = _rows(meta, "_chem_link")
    _need(len(rows) == 1 and {"id", "comp_id_1", "comp_id_2"} <= rows[0].keys() <= _META,
          "Require one CIF link identifier and two explicit components")
    header = rows[0]
    _need(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_+.-]*", header["id"]), "Unsupported CIF link identifier")
    _need(name == "link_" + header["id"], "CIF link identifier and definition block differ")
    _need(all(re.fullmatch(r"[A-Z0-9]{1,3}", header[f"comp_id_{i}"]) for i in (1, 2)),
          "Unsupported CIF endpoint component identifier")
    reasons = []
    if any(header.get(field, ".") != "." for field in ("mod_id_1", "mod_id_2", "group_comp_1", "group_comp_2")):
        reasons.append("Additional CIF modifications or group selectors require separate verification")
    categories = dict.fromkeys(tag.split(".")[0] for tag in definition)
    supported, unsupported = [], {}
    for category in categories:
        rows = _rows(definition, category)
        if category in _CATEGORIES and rows:
            supported.extend((_CATEGORIES[category], row) for row in rows)
        else:
            unsupported[category] = len(rows)
            reasons.append(f"Unsupported or empty CIF category {category} ({len(rows)} rows)")
    return header, supported, unsupported, reasons


def _term(kind, row, link_id, sites):
    allowed = {"link_id", "id"}
    roles = []
    for i in _ENDS[kind]:
        side, atom = f"atom_{i}_comp_id", f"atom_id_{i}"
        allowed.update((side, atom))
        _need(row.get(side) in {"1", "2"} and row.get(atom) not in {None, "", ".", "?"},
              "Incomplete CIF atom or component-number endpoint")
        roles.append((int(row[side])-1, row[atom]))
    _need(len(set(roles)) == len(roles), "A CIF restraint names a repeated endpoint")
    _need(row.get("link_id") == link_id, "CIF term names another link")
    if kind == "chirality":
        sign = {"positiv": 1, "positive": 1, "negativ": -1, "negative": -1}.get(row.get("volume_sign", "").lower())
        _need(sign, "Require a single signed CIF chiral hand")
        allowed.add("volume_sign")
        parameters = dict(volume_sign=sign)
    else:
        field = "value_dist" if kind == "bond" else "value_angle"
        target, sigma = _number(row.get(field)), _number(row.get(field + "_esd"))
        _need(sigma > 0, "CIF width must be positive")
        _weight(sigma)
        _need(kind != "bond" or target > 0, "CIF bond target must be positive")
        _need(kind != "angle" or 0 < target <= 180, "CIF angle target must be in (0, 180]")
        allowed.update((field, field + "_esd"))
        parameters = dict(target=target, sigma=sigma)
        if kind == "dihedral":
            raw_period = row.get("period", "")
            _need(re.fullmatch(r"[1-9][0-9]*", raw_period) and int(raw_period) <= 2147483647,
                  "Require a positive integer CIF torsion periodicity")
            allowed.add("period")
            parameters["periodicity"] = int(raw_period)
        if kind == "bond":
            allowed.add("type")  # Source annotation; a GEO distance does not measure the chemical bond order.
            _need(row.get("type", ".").lower() in {".", "?", "single", "double", "triple", "aromatic", "arom", "deloc"},
                  "Unsupported CIF bond-type annotation")
    _need(row.keys() <= allowed, f"Unsupported CIF {kind} fields: {', '.join(sorted(row.keys() - allowed))}")
    atoms = [[*sites[side], atom] for side, atom in roles] if sites else []
    return atoms, parameters


def _read_source(record, cif_path, cif, phil, prepared, written, terms):
    reasons = record["review_reasons"]
    sites = None
    try:
        selected, sites = _selection(phil)
        record.update(selected_link=selected, sites=[list(site) for site in sites])
    except ValueError as exc:
        reasons.append(str(exc))
    header, rows, unsupported, issues = _source_tables(cif_path, cif)
    link_id = header["id"]
    record.update(link_id=link_id, unsupported_source_categories=unsupported, source_counts_complete=not unsupported)
    reasons.extend(issues)
    if sites and (record["selected_link"] != link_id or [s[1] for s in sites] != [header["comp_id_1"], header["comp_id_2"]]):
        reasons.append("PHIL data_link or selected component order differs from the CIF link_list")
    cross_bonds = 0
    identifiers = set()
    ordinals = Counter()
    for kind, row in rows:
        ordinals[kind] += 1
        term = dict(input_index=record["input_index"], link_id=link_id, kind=kind, source_row=ordinals[kind], endpoints=[],
                    source_parameters={}, review_reasons=[])
        terms.append(term)
        identifier = row.get("id")
        if identifier and identifier not in {".", "?"}:
            term["source_id"] = identifier
            if (kind, identifier) in identifiers:
                reasons.append(f"Duplicate CIF {kind} identifier {identifier}")
            identifiers.add((kind, identifier))
        try:
            atoms, params = _term(kind, row, link_id, sites)
            term.update(endpoints=atoms, source_parameters=params)
            if kind == "bond" and "type" in row:
                term["source_bond_type"] = row["type"]
            _need(atoms, "CIF atom endpoints lack verified PHIL residue selections")
            if kind == "bond" and atoms[0][0] != atoms[1][0]:
                cross_bonds += 1
            for atom in map(tuple, atoms):
                _need(atom in written, f"Missing or unoccupied written endpoint {atom}")
                _need(atom in prepared, f"Missing or unoccupied preparation endpoint {atom}")
                _need(written[atom] == prepared[atom], f"Element differs between preparation and written endpoint {atom}")
        except ValueError as exc:
            term["review_reasons"].append(str(exc))
    if not cross_bonds:
        reasons.append("Require a source bond connecting the two selected residues")


def _four_atom_rows(lines, labels, kind, count):
    entries = []
    subtotals = {}
    lines = iter(lines)
    headers = (["both_signs", "ideal", "model", "delta", "sigma", "weight", "residual"],) if kind == "chirality" else (
        ["ideal", "model", "delta", t, "sigma", "weight", "residual"] for t in ("sinusoidal", "harmonic"))
    headers = list(headers)
    for line in lines:
        line = line.strip()
        if not line or line == "Sorted by residual:":
            continue
        summary = re.fullmatch(r"(sinusoidal|harmonic):\s*([0-9]+)", line) if kind == "dihedral" else None
        if summary:
            _need(summary[1] not in subtotals, f"Duplicate dihedral subtotal for {summary[1]}")
            subtotals[summary[1]] = int(summary[2])
            continue
        start = line.split(maxsplit=1)
        _need(len(start) == 2 and start[0] == kind, f"Unrecognized {kind} row")
        try:
            names = [start[1], next(lines).strip(), next(lines).strip(), next(lines).strip()]
            fields, values = next(lines).split(), next(lines).split()
        except StopIteration as exc:
            raise ValueError(f"Incomplete {kind} row") from exc
        _need(fields in headers and len(values) == len(fields), f"Unsupported {kind} value columns")
        atoms, ops = zip(*(_label(name, labels) for name in names))
        entries.append((atoms, ops, dict(zip(fields, values))))
    _need(len(entries) == count, f"Printed {kind} row count differs from the section heading")
    if subtotals:
        _need(subtotals == {mode: sum(mode in values for _, _, values in entries) for mode in ("sinusoidal", "harmonic")},
              "Dihedral potential subtotals differ from the printed rows")
    return entries


def _native_rows(section, body, labels):
    kind, origin, count = section["kind"], section["origin"], section["header_count"]
    heading = f"{section['category']} | {origin} | restraints: {count}\n"
    if kind == "bond":
        _, rows = _printed_rows(heading + "\n".join(body), labels,
                                intra_components={atom[1] for atom, xyz in labels.values()})
        return [(atoms, (None, image), values) for atoms, _, values, image in rows]
    if kind == "angle":
        entries = []
        fields = ("ideal", "model", "delta", "sigma", "weight", "residual")
        visit_printed_angles(heading + "\n".join(body), labels,
                             lambda atoms, images, origin, v: entries.append((atoms, images, dict(zip(fields, v)))))
        return entries
    return _four_atom_rows(body, labels, kind, count)


def _geometry(text, labels, wanted, reasons):
    sections, observed = [], []
    lines = text.splitlines()
    starts = []
    current = None
    for i, line in enumerate(lines):
        heading = _SECTION.fullmatch(line) if "|" in line else None
        if heading:
            current = _KINDS.get(heading[1])
            starts.append((i, heading.groups()))
        elif "|" in line or "cif_link" in line.lower():
            reasons.append(f"Unrecognized geometry section at line {i+1}")
        else:
            marker = re.match(r"\s*(bond|angle|dihedral|chirality)\s+", line)
            if marker and marker[1] != current:
                reasons.append(f"{marker[1]} row outside its geometry section at line {i+1}")
    seen = set()
    for n, (start, (category, origin, unit, total)) in enumerate(starts):
        kind = _KINDS.get(category)
        link_origin = "ciflink" in re.sub(r"[\s_-]", "", origin.lower())
        if link_origin and origin != _ORIGIN:
            reasons.append(f"Unsupported CIF link origin {origin}")
        if kind is None and not link_origin:
            continue
        body = lines[start+1:starts[n+1][0] if n+1 < len(starts) else len(lines)]
        row_count = sum(line.split(maxsplit=1)[:1] == [kind] for line in body) if kind else None
        entry = dict(category=category, kind=kind, origin=origin, header_count=int(total), row_count=row_count)
        sections.append(entry)
        if (category, origin) in seen:
            reasons.append(f"Duplicate {category} section for {origin}")
        seen.add((category, origin))
        if not kind or unit != "restraints":
            reasons.append(f"Unsupported {category} | {origin} | {unit} section ({total} printed)")
            continue
        try:
            rows = _native_rows(entry, body, labels)
        except ValueError as exc:
            reasons.append(f"{category} | {origin}: {exc}")
            continue
        for atoms, images, values in rows:
            if origin == _ORIGIN or _key(kind, atoms) in wanted:
                observed.append(dict(kind=kind, origin=origin, endpoints=[list(a) for a in atoms],
                                     images=list(images), printed=values, remeasured_model=None))
    return sections, observed


def _wrapped(value, turn):
    return (value + turn/2) % turn - turn/2


def _half_unit(token):
    return float(Decimal(1).scaleb(Decimal(token).as_tuple().exponent)/2)


def _measurement(kind, points, printed, period):
    native = _number(printed)
    if kind == "angle":
        value, agrees = _reads_as(points, printed)
        _need(agrees, "Printed angle differs from the written coordinates or is undefined")
        return value
    if kind == "bond":
        value, error = dist(*points), _ARM_ERROR
        _need(value > error, "Bond endpoints coincide at written coordinate precision")
    elif kind == "chirality":
        value = _observed("chirality", points)
        a, b, c = (dist(points[0], p) for p in points[1:])
        # Expand the determinant multilinearly under errors in each centre-to-ligand vector.
        error = _ARM_ERROR * (a*b + a*c + b*c + _ARM_ERROR*(a+b+c) + _ARM_ERROR**2)
        _need(abs(value) > error, "Chiral hand is unresolved at written coordinate precision")
    else:
        from Bio.PDB.vectors import Vector, calc_dihedral

        condition = dihedral_geometry(points)
        _need(not condition["near_collinear_review"], "Near-collinear or coincident atoms leave an unstable torsion")
        arms = [dist(a, b) for a, b in zip(points, points[1:])]
        # A normal from two arms of lengths a,b moves by at most e(a+b)+e².
        # Align the uncertain central axis before measuring the two signed normal directions.
        errors = [_ARM_ERROR / arms[1]]
        for i, norm in enumerate(condition["plane_normal_norms_angstrom2"]):
            errors.append(_ARM_ERROR * (arms[i] + arms[i+1] + _ARM_ERROR) / norm)
        _need(max(errors) < 1, "Torsion plane is unresolved at written coordinate precision")
        error = degrees(2*asin(errors[0]) + asin(errors[1]) + asin(errors[2]))
        _need(error + _half_unit(printed) < min(90, 180/period), "Torsion winding is unresolved at written precision")
        value = degrees(calc_dihedral(*(Vector(*p) for p in points)))
        _need(isfinite(value) and _within(native + _wrapped(value-native, 360), printed, extra=error),
              "Printed signed torsion differs from the written coordinates")
        return value
    _need(_within(value, printed, extra=error), f"Printed {kind} differs from the written coordinates")
    return value


def _compare(term, row, coords):
    kind, p, fields = term["kind"], term["source_parameters"], row["printed"]
    _need(all(image in (None, "x,y,z") for image in row["images"]), "Crystal-image link endpoints require separate verification")
    for field in ("ideal", "model", "delta", "sigma", "weight", "residual"):
        _number(fields[field])
    precision = -3 if kind == "bond" else -2
    _need(all(Decimal(fields[k]).as_tuple().exponent <= precision for k in ("ideal", "model", "delta"))
          and all(len(Decimal(fields[k]).as_tuple().digits) >= 3 for k in ("sigma", "weight")),
          "Insufficient printed precision for source and coordinate comparison")
    ideal, native, sigma, weight = (float(fields[k]) for k in ("ideal", "model", "sigma", "weight"))
    _need(sigma > 0 and weight > 0 and float(fields["residual"]) >= 0, "Invalid native width, weight or residual")
    _need(float(fields.get("slack", 0)) == 0, "Nonzero printed slack changes the declared link restraint")
    period = p.get("periodicity", 1)
    points = [coords[tuple(atom)] for atom in row["endpoints"]]
    row["remeasured_model"] = _measurement(kind, points, fields["model"], period)
    if kind == "dihedral":
        _need(fields.get("sinusoidal") == str(period), "Native sinusoidal periodicity differs from the CIF")
    turn = 360/period if kind == "dihedral" else None
    if kind != "chirality":
        target = ideal + _wrapped(p["target"]-ideal, turn) if turn else p["target"]
        _need(_within(target, fields["ideal"]), "Native target differs from the CIF")
        _need(_within(p["sigma"], fields["sigma"]) and _within(_weight(p["sigma"]), fields["weight"]),
              "Native width or weight differs from the CIF width")
    else:
        _need(fields["both_signs"] == "False", "Native chirality does not specify a single hand")
        hand = p["volume_sign"] * _hand_basis(term["endpoints"]) * _hand_basis(row["endpoints"])
        _need(ideal * hand > 0, "Native ideal volume specifies the opposite CIF hand")
        # The CIF declares only a sign. Check consistency of the two native printed width fields.
        h, w = _half_unit(fields["sigma"]), _half_unit(fields["weight"])
        _need(sigma > h and (sigma+h)**-2 <= weight+w and (sigma-h)**-2 >= weight-w,
              "Printed chiral sigma and weight are inconsistent")
    delta = ideal - native
    if turn:
        _need(abs(float(fields["delta"])) <= turn/2 + _half_unit(fields["delta"]),
              "Printed torsion delta is outside the nearest periodic interval")
        delta = float(fields["delta"]) + _wrapped(delta - float(fields["delta"]), turn)
    _need(_within(delta, fields["delta"], extra=_half_unit(fields["model"]) + _half_unit(fields["ideal"])),
          "Printed delta is inconsistent with the printed target and model")
    if kind == "chirality":
        _need(native * hand > 0 and row["remeasured_model"] * hand > 0, "Written chiral volume has the opposite CIF hand")


@dataclass
class _Declarations:
    inputs: list
    terms: list
    owners: dict
    expected: Counter
    reasons: list
    labels: dict
    elements: dict
    snapshots: dict

    def check_unchanged(self):
        _need(all(path.read_bytes() == data for path, data in self.snapshots.items()), "Inputs changed during CIF link inspection")

    def finish_term(self, term, success):
        issues = term["review_reasons"]
        if self.inputs[term["input_index"]]["review_reasons"]:
            issues.append("The source CIF/PHIL pair requires review")
        term["status"] = "REVIEW" if issues else success
        self.reasons.extend(f"{term['link_id']} {term['kind']} {term['endpoints']}: {r}" for r in issues)


def _bind_sources(model, link_inputs, *, prep=None, geometry=None):
    _need(isinstance(link_inputs, (list, tuple)) and link_inputs
          and all(isinstance(pair, (list, tuple)) and len(pair) == 2 for pair in link_inputs),
          "Require ordered (link CIF, site-selection PHIL) pairs")
    pairs = [(Path(cif), Path(phil)) for cif, phil in link_inputs]
    paths = [p for p in (model, geometry, prep) if p is not None] + [p for pair in pairs for p in pair]
    snapshots = {p: p.read_bytes() for p in dict.fromkeys(paths)}
    reasons, inputs, terms = [], [], []
    labels, written, prepared = {}, {}, {}
    try:
        labels, written = _models(model, snapshots[model])
        prepared = _models(prep, snapshots[prep])[1] if prep is not None and prep != model else written
    except (ValueError, PDBConstructionException) as exc:
        reasons.append(str(exc))
    source_ids, selections = defaultdict(list), defaultdict(list)
    for i, (cif, phil) in enumerate(pairs):
        record = dict(input_index=i, cif_sha256=_digest(snapshots[cif]), phil_sha256=_digest(snapshots[phil]),
                      source_counts_complete=False, review_reasons=[])
        inputs.append(record)
        try:
            _read_source(record, cif, snapshots[cif], snapshots[phil], prepared, written, terms)
        except (ValueError, IndexError, ZeroDivisionError) as exc:
            record["review_reasons"].append(f"Unreadable link definition: {exc}")
        if "link_id" in record:
            source_ids[record["link_id"]].append(record)
        if "sites" in record:
            sites = tuple(sorted(tuple(s) for s in record["sites"]))
            selections[sites].append(record)
    for group in source_ids.values():
        if len({r["cif_sha256"] for r in group}) > 1:
            for record in group:
                record["review_reasons"].append("Different CIF definitions share a link identifier")
    for group in selections.values():
        if len(group) > 1:
            for record in group:
                record["review_reasons"].append("Multiple link declarations select the same pair of sites")
    for record in inputs:
        reasons.extend(f"Input {record['input_index']}: {r}" for r in record["review_reasons"])
    owners = defaultdict(list)
    for n, term in enumerate(terms):
        if term["endpoints"]:
            owners[_key(term["kind"], term["endpoints"])].append(n)
    for overlap in owners.values():
        if len(overlap) > 1:
            for index in overlap:
                terms[index]["review_reasons"].append("Duplicate or overlapping source endpoints")
    return _Declarations(inputs, terms, owners, Counter(t["kind"] for t in terms), reasons, labels, written, snapshots)


def read_cif_link_requests(model, link_inputs):
    """Bind an ordered list of (link CIF, selection PHIL) paths to one explicit PDB.

    BOUND means that the source terms name unique, occupied endpoints in the
    supplied model. Terms retain source order, signs, targets, widths and
    periodicities. Selected atoms retain the written coordinates and elements.
    An unsupported source, conflicting definition or unbound site yields REVIEW.
    Native proxy assignment and experimental or chemical qualification require
    separate evidence. Unreadable files propagate their file access error.
    """
    model = Path(model)
    bound = _bind_sources(model, link_inputs)
    for term in bound.terms:
        bound.finish_term(term, "BOUND")
    selected = {tuple(atom) for term in bound.terms for atom in term["endpoints"]}
    coords = dict(bound.labels.values())
    atoms = [dict(endpoint=list(atom), element=bound.elements[atom], xyz=list(coords[atom]))
             for atom in sorted(selected) if atom in bound.elements]
    bound.check_unchanged()
    return dict(schema_version=1, policy_id=REQUEST_POLICY_ID, status="REVIEW" if bound.reasons else "BOUND",
                model_sha256=_digest(bound.snapshots[model]), inputs=bound.inputs, terms=bound.terms,
                expected_counts={k: bound.expected[k] for k in _ENDS}, selected_atoms=atoms, review_reasons=bound.reasons,
                scope="Explicit CIF definitions and PHIL-selected occupied PDB endpoints. A chiral CIF contributes "
                      "its ordered sign. Targets, widths and bond types come only from their named source fields.",
                native_membership="NOT_ASSESSED", scientific_approval="NOT_ASSESSED", automatic_adoption=False)


def read_refined_cif_links(model, geometry, link_inputs, *, preparation_model=None):
    """Read all declared and printed link terms from one model/GEO pair without writing.

    Supply an ordered sequence of (dedicated CIF, site-selection PHIL) paths. Each
    CIF names one link and both components. Each PHIL selects one literal chain,
    residue number and component for each side. Optionally bind the same occupied
    element-identified endpoints independently in the original preparation model.
    MATCH concerns numerical restraint realization and the measured hand at this
    stage. File access errors propagate. Ambiguous or unsupported evidence yields
    REVIEW. The caller pins the files to the refinement's actual input lineage.
    """
    model, geometry = Path(model), Path(geometry)
    prep = Path(preparation_model) if preparation_model is not None else None
    bound = _bind_sources(model, link_inputs, prep=prep, geometry=geometry)
    snapshots, terms, reasons = bound.snapshots, bound.terms, bound.reasons
    for term in terms:
        term["observation_indices"] = []
    try:
        sections, observations = _geometry(snapshots[geometry].decode("utf-8"), bound.labels, bound.owners, reasons)
    except UnicodeError as exc:
        reasons.append(f"Geometry is unreadable: {exc}")
        sections, observations = [], []
    for n, row in enumerate(observations):
        owners = bound.owners.get(_key(row["kind"], row["endpoints"]), ())
        if not owners:
            reasons.append(f"Unbound {row['origin']} {row['kind']} at {row['endpoints']}")
        for owner in owners:
            terms[owner]["observation_indices"].append(n)
    coords = dict(bound.labels.values())
    matched, consistent = Counter(), Counter()
    for term in terms:
        issues, evidence = term["review_reasons"], term["observation_indices"]
        term["numerical_status"] = "UNASSESSED"
        if not evidence:
            issues.append("Missing native proxy for the declared endpoints")
        elif len(evidence) != 1:
            issues.append("Multiple native proxies share the declared endpoints")
        else:
            row = observations[evidence[0]]
            if not issues:
                try:
                    _compare(term, row, coords)
                    term["numerical_status"] = "MATCH"
                    consistent[term["kind"]] += 1
                except (ValueError, OverflowError, ZeroDivisionError) as exc:
                    term["numerical_status"] = "REVIEW"
                    issues.append(str(exc))
            if row["origin"] != _ORIGIN:
                issues.append(f"Printed origin {row['origin']!r} does not establish a User cif_link assignment")
        bound.finish_term(term, "MATCH")
        if term["status"] == "MATCH":
            matched[term["kind"]] += 1
    printed = Counter()
    for section in sections:
        if section["origin"] == _ORIGIN and section["kind"]:
            printed[section["kind"]] += section["row_count"]
    if not reasons and (not bound.expected or bound.expected != printed or bound.expected != matched):
        reasons.append("CIF declarations and verified User cif_link row counts differ")
    bound.check_unchanged()
    return dict(schema_version=1, policy_id=POLICY_ID, status="REVIEW" if reasons else "MATCH",
                model_sha256=_digest(snapshots[model]), geometry_sha256=_digest(snapshots[geometry]),
                preparation_model_sha256=_digest(snapshots[prep]) if prep is not None else None,
                inputs=bound.inputs, expected_counts={k: bound.expected[k] for k in _ENDS},
                printed_counts={k: printed[k] for k in _ENDS}, matched_counts={k: matched[k] for k in _ENDS},
                numerically_consistent_counts={k: consistent[k] for k in _ENDS},
                sections=sections, terms=terms, observations=observations, review_reasons=reasons,
                scope="One unambiguous written PDB model, occupied same-image site-selected CIF bonds, angles, "
                      "positive-period sinusoidal torsions and single-hand "
                      "chirality. Source targets and widths are compared at native printed precision. A chiral CIF "
                      "sign verifies the ordered hand only. The ideal volume and width are Phenix observations. "
                      "Chemical bond order, energy, source chemistry and agreement with diffraction are separate assessments.",
                automatic_adoption=False, scientific_approval="NOT_ASSESSED")
