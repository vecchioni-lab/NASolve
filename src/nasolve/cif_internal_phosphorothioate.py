"""Build an internal deoxy phosphorothioate component from two explicit CIFs.

The chemical source declares atom identities, bond orders and leaving groups.
The caller-selected numerical reference supplies targets for the internal
component. An incoming bond, its forces and the occupied phosphorus hand
belong to the separately specified link between two actual residues.
"""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import isfinite
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

from .cif_attachment_sites import _neutral_hydroxyl_hydrogens
from .cif_doctor import assess_dictionaries, source_stereocentre_conflicts
from .cif_linked_preparation import _prune, _render, atom_rows, component_values
from .cif_stereochemistry_audit import _graph, _stereo, audit_candidate_stereochemistry
from .cif_sulfur_phosphate import source_sulfur_phosphates
from .curated_ligands import _dictionary_category
from .dictionary_compatibility import normalize_torsion_block
from .postmr_restoration import _SUGAR, _SUGAR_EDGES

POLICY_ID = "cif-internal-deoxy-phosphorothioate-v1"
SOURCE_TYPE_POLICY = "cif-phosphorothioate-source-linking-type-v1"
_CHIR = "_chem_comp_chir."
_SUGAR_HAND = {"C1'": "R", "C3'": "S", "C4'": "R"}
_H = {"H", "D"}
_RESTRAINT_CATEGORIES = {"_chem_comp_atom", "_chem_comp_bond", "_chem_comp_angle",
                         "_chem_comp_tor", "_chem_comp_chir", "_chem_comp_plane_atom"}
_ISOLATED_ANNOTATIONS = {"_chem_comp_acedrg", "_pdbx_chem_comp_descriptor",
                         "_pdbx_chem_comp_identifier", "_pdbx_chem_comp_description_generator"}


def component_type_options(reaction):
    """Validate the frozen reaction fields and retain the exact optional rendering choice."""
    if not isinstance(reaction, dict) or set(reaction) - {"component_type_policy"} != {"reference", "hands", "links"}:
        raise ValueError("Require a phosphorothioate reference, requested hands and ordered links")
    if "component_type_policy" not in reaction:
        return {}
    if reaction["component_type_policy"] != SOURCE_TYPE_POLICY:
        raise ValueError("Unknown phosphorothioate component type policy")
    return {"component_type_policy": SOURCE_TYPE_POLICY}


def _input(path, code):
    records = assess_dictionaries([path], stage="internal-component-input")["components"]
    selected = [record for record in records if record["component_id"] == code]
    if len(selected) != 1 or selected[0]["verdicts"]["graph"] != "PASS":
        raise ValueError(f"Require one graph-valid component with the exact identity {code}")
    return {key.lower(): col for key, col in component_values(path, code).items()}, selected[0]


def _heavy_bonds(elements, bonds):
    return {edge: order for edge, order in bonds.items() if all(elements[n] not in _H for n in edge)}


def _source_roles(source, graph):
    elements, bonds, _, neighbors = graph
    centers = [name for name, element in elements.items() if element == "P"]
    if len(centers) != 1:
        raise ValueError("Require one named phosphorus atom")
    row, = source_sulfur_phosphates(source, centers)
    if row["status"] != "SOURCE_ROLES_IDENTIFIED":
        raise ValueError("The chemical source must distinguish the retained and departing oxygen and the sulfur")
    roles = {"phosphorus": centers[0], **row["roles"]}
    if source.get("_chem_comp.type") != ["DNA LINKING"] or any(elements.get(n) != e for n, e in _SUGAR.items()):
        raise ValueError("Require an explicit DNA-linking chemical source with the ordinary deoxyribose scaffold")
    sugar_edges = {frozenset(edge) for edge in bonds if all(n in _SUGAR for n in edge)}
    if (sugar_edges != _SUGAR_EDGES or any(bonds[tuple(sorted(edge))] != "SINGLE" for edge in sugar_edges)
            or roles["carbon_linked_oxygen"] != "O5'"):
        raise ValueError("The declared phosphate ester must attach to the 5′ end of a deoxyribose")
    scaffold = set(_SUGAR) | set(roles.values())
    base_edges = [(sugar, other) for sugar in _SUGAR for other in neighbors[sugar]
                  if elements[other] not in _H and other not in scaffold]
    if (len(base_edges) != 1 or base_edges[0][0] != "C1'" or elements[base_edges[0][1]] != "N"
            or bonds[tuple(sorted(base_edges[0]))] != "SINGLE"):
        raise ValueError("Require an unbridged, N-glycosidic deoxyribose")
    return roles


def _chemical_states(source, reference, roles):
    sg, rg = _graph(source), _graph(reference)
    se, sb, sq, sn = sg
    re, rb, rq, rn = rg
    heavy = {n: e for n, e in se.items() if e not in _H}
    if (heavy != {n: e for n, e in re.items() if e not in _H}
            or _heavy_bonds(se, sb) != _heavy_bonds(re, rb)):
        raise ValueError("The named heavy atoms or their declared bond orders differ between the two sources")
    if any(q is None or not isfinite(q) or not q.is_integer() for q in (*sq.values(), *rq.values())):
        raise ValueError("Require explicit integer formal charges for every atom in both sources")
    p, sulfur = roles["phosphorus"], roles["sulfur"]
    tips = {roles["leaving_oxygen"], roles["retained_oxygen"]}
    if (sb[tuple(sorted((p, sulfur)))] != "DOUBLE" or sn[sulfur] != {p}
            or sq[sulfur] != 0 or rq[sulfur] != 0 or rn[sulfur] != {p}):
        raise ValueError("Require an unprotonated double-bonded sulfur; a sulfur acid needs its own reference")
    for n in tips:
        if (sb[tuple(sorted((p, n)))] != "SINGLE" or not _neutral_hydroxyl_hydrogens(n, *sg)
                or rq[n] != -1 or rn[n] != {p}):
            raise ValueError("Require two source phosphate hydroxyls and their unprotonated anionic reference oxygens")
    for elements, bonds, charges, neighbors in (sg, rg):
        if any(charges[n] != 0 or len(adj) != 1 or bonds[tuple(sorted((n, next(iter(adj)))))] != "SINGLE"
               for n, adj in neighbors.items() if elements[n] in _H):
            raise ValueError("Unassigned or charged hydrogen in the component")
    for n in heavy.keys() - tips:
        sh = Counter(se[h] for h in sn[n] if se[h] in _H)
        rh = Counter(re[h] for h in rn[n] if re[h] in _H)
        if sq[n] != rq[n] or sh != rh:
            raise ValueError("A formal charge or hydrogen attachment outside the two phosphate oxygens differs")
    sugar_hydrogens = {"C1'": 1, "C2'": 2, "C3'": 1, "C4'": 1, "C5'": 2, "O5'": 0, "O4'": 0, "O3'": 1}
    if any(sq[n] != 0 or sum(se[h] in _H for h in sn[n]) != count for n, count in sugar_hydrogens.items()):
        raise ValueError("Require the neutral deoxyribose hydrogen inventory before ester formation")
    if sum(sq.values()) != 0 or sum(rq.values()) != -2 or sq[p] != 0:
        raise ValueError("Require an isolated neutral chemical source and a numerical dianion before linkage")
    for values, charges in ((source, sq), (reference, rq)):
        reported = values.get("_chem_comp.pdbx_formal_charge")
        if reported and float(reported[0]) != sum(charges.values()):
            raise ValueError("The component total formal charge conflicts with its atom charges")
    h_src = _neutral_hydroxyl_hydrogens("O3'", *sg)
    h_ref = _neutral_hydroxyl_hydrogens("O3'", *rg)
    if not h_src or not h_ref:
        raise ValueError("Require one explicit neutral 3′ hydroxyl before forming the outgoing ester")
    if "_chem_comp_atom.pdbx_leaving_atom_flag" in reference:
        declared, = source_sulfur_phosphates(reference, [p])
        if declared.get("roles") != {k: v for k, v in roles.items() if k != "phosphorus"}:
            raise ValueError("The chemical source and numerical reference disagree on leaving-atom roles")
    return next(iter(h_ref))


def _sugar_stereo(source, reference, code, source_values, ref_values, roles):
    p = roles["phosphorus"]
    markers = _stereo(source_values)
    if ({n: s for n, s in markers.items() if s in {"R", "S"}} != _SUGAR_HAND
            or markers[p] != "N" or _stereo(ref_values)[p] not in {"?", "N"}):
        raise ValueError("Require the declared deoxy-D sugar hands and an unassigned isolated phosphorus")
    # The whole isolated graphs intentionally differ by two acidic protons.
    # Compare the three declared source hands against the actual signed
    # numerical terms and both coordinate sets, independent of that change.
    audit = audit_candidate_stereochemistry(source, reference, code)
    sugar = {}
    for center in audit["centres"]:
        terms = center["terms"]
        if (center["atom_label"] == "CONFLICT" or len(terms) != 1
                or not terms[0]["valid_declared_tetrahedron"] or terms[0]["target_matches_both_coordinates"] is not True):
            raise ValueError("A signed sugar restraint is absent, inverted, ambiguous or disagrees with the chemical source")
        sugar[center["center"]] = dict(source_label=center["source_atom_label"],
                                       neighbors=terms[0]["ordered_neighbors"], sign=terms[0]["target_sign"])
    extra = audit["other_generated_terms"]
    if (set(sugar) != set(_SUGAR_HAND) or len(extra) != 1 or extra[0]["center"] != p
            or not extra[0]["valid_declared_tetrahedron"] or extra[0]["target_sign"] != "both"):
        raise ValueError("Require exactly three witnessed sugar hands and one unsigned isolated phosphorus term")
    return sugar


def _phosphate_terms(values, roles):
    p = roles["phosphorus"]
    retained = {roles[k]: k for k in ("sulfur", "retained_oxygen", "carbon_linked_oxygen")}
    names = {p: "phosphorus", **retained}
    expected = {("bond", tuple(sorted((p, n)))) for n in retained}
    expected.update(("angle", min((a, p, b), (b, p, a))) for a, b in combinations(retained, 2))
    result = {}
    for kind, size, field, units in (("bond", 2, "dist", "angstrom"), ("angle", 3, "angle", "degree")):
        prefix = "_chem_comp_" + kind + "."
        columns = [values[prefix+"atom_id_"+str(i)] for i in range(1, size+1)]
        target, sigma = [values[prefix+"value_"+field+s] for s in ("", "_esd")]
        for *atoms, value, width in zip(*columns, target, sigma, strict=True):
            key = (kind, min(tuple(atoms), tuple(reversed(atoms))))
            if key not in expected:
                continue
            value, width = float(value), float(width)
            if (key in result or not (isfinite(value) and value > 0 and isfinite(width) and width > 0)
                    or (kind == "angle" and value >= 180)):
                raise ValueError("Duplicate or invalid retained phosphate target or uncertainty")
            result[key] = dict(kind=kind, atoms=atoms, roles=[names[a] for a in atoms],
                               target=value, sigma=width, units=units)
    if result.keys() != expected:
        raise ValueError("The reference must supply each of three retained phosphate bonds and three angles")
    return list(result.values())


def _build(source, reference, code, component_type_policy):
    sv, source_record = _input(source, code)
    rv, reference_record = _input(reference, code)
    if any(tag.startswith(("_chem_comp_chir.", "_chem_comp_angle.", "_chem_comp_tor.", "_chem_comp_plane_atom."))
           or tag in {"_chem_comp_atom.type_energy", "_chem_comp_bond.value_dist"} for tag in sv):
        raise ValueError("The chemical input must declare the isolated CCD source separately from numerical restraints")
    unknown = {tag.split(".", 1)[0] for tag in rv} - _RESTRAINT_CATEGORIES - _ISOLATED_ANNOTATIONS - {"data_", "_chem_comp"}
    if unknown:
        raise ValueError("Unsupported numerical CIF categories: " + ", ".join(sorted(unknown)))
    if any("partial_charge" in tag for tag in rv):
        raise ValueError("Free-component partial charges cannot be transferred to the internal state")
    for values in (sv, rv):
        if any(set(col) != {code} for tag, col in values.items() if tag.startswith("_chem_comp_") and tag.endswith(".comp_id")):
            raise ValueError("A component row belongs to a different chemical identity")
    roles = _source_roles(sv, _graph(sv))
    hydrogen = _chemical_states(sv, rv, roles)
    hands = _sugar_stereo(source, reference, code, sv, rv, roles)
    targets = _phosphate_terms(rv, roles)
    # An otherwise correct signed sugar can still be flattened by an
    # overlapping plane. Reuse the source-relative plane/bond check.
    conflicts = source_stereocentre_conflicts([source_record], [reference_record], planes=True, bonds=True)
    if conflicts:
        raise ValueError("Numerical restraints conflict with source stereochemistry: " +
                         ", ".join(sorted({finding["code"] for finding in conflicts})))
    findings = [f["code"] for f in reference_record["findings"] if f["status"] in {"REVIEW", "FAIL", "ERROR"}]
    if reference_record["verdicts"]["numerical"] in {"FAIL", "ERROR"} or any(
            item != "plane-angle-compatibility" for item in findings):
        raise ValueError("The numerical reference has unresolved restraint findings: " + ", ".join(sorted(set(findings))))
    # Remove free-component descriptors and AceDRG atom types, whose strings
    # describe the original isolated valences. Only CIF restraint data are emitted.
    model = {k: v for k, v in rv.items() if k.split(".", 1)[0] in _RESTRAINT_CATEGORIES
             or k in {"_chem_comp.id", "_chem_comp.three_letter_code", "_chem_comp.group", "_chem_comp.name",
                      "_chem_comp.number_atoms_all", "_chem_comp.number_atoms_nh", "_chem_comp.desc_level"}}
    type_evidence = {}
    if component_type_policy is not None:
        if component_type_policy != SOURCE_TYPE_POLICY:
            raise ValueError("Unknown phosphorothioate component type policy")
        # Select a single complete metadata table before copying the one field.
        # A second table or a repeated tag must not hide a conflicting native type.
        source_type = _dictionary_category(source, "_chem_comp", component=code)["type"]
        numerical_type = _dictionary_category(reference, "_chem_comp", component=code).get("type")
        if source_type != sv["_chem_comp.type"] or (numerical_type is not None
                and [" ".join(v.upper().split()) for v in numerical_type] != source_type):
            raise ValueError("Numerical reference conflicts with the source polymer classification")
        model["_chem_comp.type"] = source_type
        type_evidence = dict(component_type_policy=SOURCE_TYPE_POLICY, source_component_type=source_type[0])
    row = model[_CHIR+"atom_id_centre"].index(roles["phosphorus"])
    for key in model:
        if key.startswith(_CHIR):
            model[key] = model[key][:row]+model[key][row+1:]
    leaving = roles["leaving_oxygen"]
    model = _prune(model, {leaving, hydrogen}, outgoing=True)
    model["_chem_comp.name"] = ["Internal phosphorothioate component " + code]
    model, torsions = normalize_torsion_block(model)
    if any(event["status"] == "WARNING" for event in torsions):
        raise ValueError("The numerical reference contains unresolved competing torsion rows")
    atoms = atom_rows(model)
    if sum(_graph(model)[2].values()) != -1 or set(model[_CHIR+"atom_id_centre"]) != set(hands):
        raise ValueError("Projected charge or sugar chirality changed unexpectedly")
    if any(r.get("type_energy", "?") in {"", "?", "."} for r in atoms.values()):
        raise ValueError("Require numerical atom energy types throughout the component")
    return _render(model, code), dict(roles=roles, removed_atoms=[leaving, hydrogen], formal_charge=-1,
        sugar_chirality=hands, retained_phosphate_terms=targets, torsion_normalization=torsions,
        reference_review_findings=sorted(set(findings)), **type_evidence)


def prepare_internal_phosphorothioate(source: Path, numerical: Path, code: str, *, output: Path | None = None,
                                      component_type_policy: str | None = None) -> dict:
    """Render one diagnostic internal component, or publish it at a new explicit path.

    Both supplied files must refer to the same chemical identity. Their content
    digests identify the caller's chosen references. A scientific refusal
    returns REVIEW. An inaccessible input or occupied output raises OSError.
    SOURCE_TYPE_POLICY retains the source linking type and rejects a conflicting
    numerical classification. An absent policy reproduces the historical CIF.
    """
    source, numerical = Path(source), Path(numerical)
    originals = [p.read_bytes() for p in (source, numerical)]
    record = dict(schema_version=1, policy_id=POLICY_ID, component=code, status="REVIEW", roles=None, review_reasons=[],
                  source_sha256=sha256(originals[0]).hexdigest(), reference_sha256=sha256(originals[1]).hexdigest(),
                  native_qualification="NOT_RUN", automatic_adoption=False,
                  limits=["Both flanks require explicit occupied connections.",
                          "The named incoming bond, its target widths and the signed P hand require separate evidence.",
                          "The supplied formal charges describe the component representation; partial charges are unassessed."])
    try:
        text, details = _build(source, numerical, code, component_type_policy)
    except (KeyError, ValueError) as exc:
        record["review_reasons"] = [str(exc)]
        return record
    finally:
        if [p.read_bytes() for p in (source, numerical)] != originals:
            raise ValueError("One of the explicit inputs changed during the component preparation")
    payload = text.encode("utf-8")
    record.update(details, status="PREPARED", output_sha256=sha256(payload).hexdigest())
    if output is None:
        record["cif_text"] = text
    else:
        path = Path(output)
        with NamedTemporaryFile(dir=path.parent) as tmp:
            tmp.write(payload)
            tmp.flush()
            os.fsync(tmp.fileno())
            os.link(tmp.name, path)
    return record
