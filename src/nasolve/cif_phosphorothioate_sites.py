"""Bind a prepared internal phosphorothioate to its two declared, occupied PDB flanks."""
from collections import defaultdict
from hashlib import sha256
from math import dist, isfinite
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from .cif_attachment_sites import _model, _object, _site
from .cif_captured_geometry import _observed
from .cif_internal_phosphorothioate import prepare_internal_phosphorothioate
from .cif_linked_preparation import _selection, atom_rows, component_values
from .cif_stereochemistry_audit import _coordinates, _volume, VOLUME_EPSILON
from .cif_terminal_qualification import projection_site_plan
from .refinement_cif_links import read_cif_link_requests

POLICY_ID = "cif-deoxy-phosphorothioate-explicit-sites-v1"
_HAND = {"positive": 1, "negative": -1}
# A gross-collapse review screen for these three proven deoxy sugar centres.
# C645's wrong dictionary left 2–8% of their original volumes, with the same
# signs. The qualified local-fit controls retained over 60% even in their
# smallest pucker. The midpoint compares a site with its own source geometry.
_MIN_SUGAR_VOLUME_FRACTION = 0.5
_MAX_O3_P = 2.2  # Same contact ceiling as inspect_sulfur_links on a declared link.


def _contexts(contexts, hands, model, code):
    if not isinstance(contexts, list) or not 1 <= len(contexts) <= 256 or not isinstance(hands, dict):
        raise ValueError("Require explicit internal sites and one ordered phosphorus hand per site")
    sites = {}
    for c in contexts:
        _object(c, ("site", "five_prime_state", "three_prime_state", "incoming_site", "outgoing_site"),
                ("symmetry_operation", "experimental_passthrough"))
        site, incoming, outgoing = [_site(c[k]) for k in ("site", "incoming_site", "outgoing_site")]
        if (site in sites or len({site, incoming, outgoing}) != 3 or incoming not in model or outgoing not in model
                or c["five_prime_state"] != "linked" or c["three_prime_state"] != "linked"
                or c.get("symmetry_operation") not in (None, "x,y,z") or c.get("experimental_passthrough", False) is not False):
            raise ValueError("Require two distinct, declared same-image flanks for each internal phosphorothioate")
        sites[site] = c
    owned = {s for s, row in model.items() if row["component"] == code}
    if (sites.keys() != owned or hands.keys() != owned
            or any(not isinstance(h, str) or h not in _HAND for h in hands.values())):
        raise ValueError("The site contexts and ordered positive/negative hands must cover every instance exactly once")
    incoming, outgoing = {}, {}
    for site, c in sites.items():
        for donor, acceptor in ((c["incoming_site"], site), (site, c["outgoing_site"])):
            if incoming.setdefault(acceptor, donor) != donor or outgoing.setdefault(donor, acceptor) != acceptor:
                raise ValueError("Overlapping contexts assign two covalent partners to the same phosphate or 3′ oxygen")
    return sites, set(outgoing.items())


def _occupied(raw, owned, wanted):
    result = defaultdict(dict)
    for line in raw.decode("ascii").splitlines():
        if line[:6] not in {"ATOM  ", "HETATM"}:
            continue
        site = (line[21].strip() or "_") + ":" + str(int(line[22:26]))
        atom = line[12:16].strip()
        if site not in owned and atom not in wanted.get(site, {}):
            continue
        element = line[76:78].strip().upper()
        expected = wanted.get(site, {}).get(atom)
        if expected is not None and expected != element:
            raise ValueError(f"Incorrect element for linkage atom at {site} {atom}")
        occupancy = float(line[54:60])
        if not (isfinite(occupancy) and 0 < occupancy <= 1):
            raise ValueError(f"Unoccupied or invalid atom at {site} {atom}")
        result[site][atom] = [float(line[i:i+8]) for i in (30, 38, 46)]
    if any(not names.keys() <= result[site].keys() for site, names in wanted.items()):
        raise ValueError("A named partner phosphate or 3′ donor atom is missing from the model")
    return result


def _sugar(product, ideal, xyz, observed, expected, site):
    heavy = {n: r["type_symbol"].upper() for n, r in expected.items() if r["type_symbol"].upper() not in {"H", "D"}}
    if ({n: e for n, e in observed.items() if e not in {"H", "D"}} != heavy
            or any(n not in expected or expected[n]["type_symbol"].upper() != e for n, e in observed.items())):
        raise ValueError(f"Occupied heavy atoms or modeled hydrogen names differ from the exact internal component at {site}")
    checks = {}
    for center, spec in product["sugar_chirality"].items():
        adjacent = spec["neighbors"]
        reference = _volume(ideal, center, adjacent)
        volume = _volume(xyz, center, adjacent)
        if reference is None or volume is None or min(abs(reference), abs(volume)) <= VOLUME_EPSILON:
            raise ValueError(f"Missing or degenerate sugar hand at {site} {center}")
        ratio = volume/reference
        if ratio < _MIN_SUGAR_VOLUME_FRACTION:
            raise ValueError(f"Reversed or near-planar sugar at {site} {center}; signed volume fraction {ratio:.4g}")
        checks[center] = dict(neighbors=adjacent, reference_volume_A3=reference, observed_volume_A3=volume,
                              fraction_of_reference=ratio)
    return checks


def _edge_terms(terms, donor, acceptor, roles, coordinates, hand):
    """Check named source terms and, when supplied, their occupied coordinates."""
    d = lambda atom: (donor, atom)
    a = lambda atom: (acceptor, atom)
    o3, c3 = d("O3'"), d("C3'")
    p, o5 = a(roles["phosphorus"]), a(roles["carbon_linked_oxygen"])
    keep, tip = a(roles["retained_oxygen"]), a(roles["sulfur"] if hand else "OP2")
    pair = (o3, p)
    angles = {(o3,p,terminal) for terminal in (o5,keep,tip)} | {(c3,o3,p)}
    torsions = {(d("C4'"),c3,o3,p), (c3,o3,p,o5), (o3,p,o5,a("C5'"))}
    found_angles, bonds, signed = set(), [], None
    for term in terms:
        kind = term["kind"]
        ends = tuple((s, n) for s, _, n in term["endpoints"])
        parameters = term["source_parameters"]
        if kind == "bond":
            if (ends not in (pair, pair[::-1]) or term.get("source_bond_type", "").lower() != "single"
                    or parameters["target"] > _MAX_O3_P):
                raise ValueError("Each flank must have exactly one named single O3′–P bond")
            bonds.append(term)
        elif kind == "angle":
            ordered = ends if ends in angles else ends[::-1]
            if ordered not in angles:
                raise ValueError("Unexpected phosphate or donor-side angle in the selected flank")
            found_angles.add(ordered)
        elif kind == "dihedral":
            if ends not in torsions and ends[::-1] not in torsions:
                raise ValueError("Unexpected torsion path in the selected flank")
        elif kind == "chirality":
            if signed is not None or ends[0] != p:
                raise ValueError("Unexpected or duplicate chiral center in the selected flank")
            if hand:
                order = (o3,keep,tip)
                if set(ends[1:]) != set(order):
                    raise ValueError("The signed linkage must use preceding O3′, retained oxygen and sulfur about P")
                positions = [order.index(n) for n in ends[1:]]
                inversions = sum(x > y for i,x in enumerate(positions) for y in positions[i+1:])
                if parameters["volume_sign"] * (-1 if inversions % 2 else 1) != _HAND[hand]:
                    raise ValueError("The CIF phosphorus sign contradicts the separately declared ordered hand")
            elif o3 not in ends[1:] or not set(ends[1:]) <= {o3,o5,keep,tip}:
                raise ValueError("Unexpected oxygen labeling term on the outgoing ordinary phosphate")
            if coordinates is not None:
                actual = _observed("chirality",[coordinates[e] for e in ends])
                if actual * parameters["volume_sign"] <= VOLUME_EPSILON:
                    raise ValueError("The occupied coordinates disagree with the supplied chiral linkage term")
            signed = term["source_row"]
    if len(bonds) != 1 or (hand and (found_angles != angles or signed is None)):
        raise ValueError("Require one bond on each flank and four angles plus one signed hand on every owned phosphate")
    if coordinates is None:
        return
    distance = dist(coordinates[o3], coordinates[p])
    if not bonds[0]["source_parameters"]["target"]/2 < distance <= _MAX_O3_P:
        raise ValueError(f"Named same-image O3′–P contact is outside the linked-site range: {distance:.4g} Å")
    if hand:
        shell = [coordinates[n] for n in (tip,o5,o3,keep)]
        total = _observed("chirality",shell)
        for i in range(4):
            part = _observed("chirality",[*shell[:i],coordinates[p],*shell[i+1:]])
            if abs(part) <= VOLUME_EPSILON or part * total <= 0:
                raise ValueError("The named phosphorus is outside or on a face of its four-neighbor tetrahedron")
    return dict(donor=donor, acceptor=acceptor, link_id=bonds[0]["link_id"], observed_O3_P_A=distance,
                declared_angles=len(found_angles), source_terms=len(terms), signed_source_row=signed)


def _publish(staging, destination):
    destination.mkdir()
    published = []
    try:
        for file in sorted(staging.iterdir()):
            path = destination/file.name
            os.link(file,path)
            published.append(path)
    except BaseException:
        for path in published:
            path.unlink()
        destination.rmdir()
        raise


def prepare_internal_phosphorothioate_sites(source, numerical_reference, model, output, *, code,
                                            contexts, hands, link_inputs, component_type_policy=None):
    """Prepare site files in a fresh directory only after all owned sites and both flanks bind."""
    source, reference, model, output = map(Path, (source,numerical_reference,model,output))
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    raw = model.read_bytes()
    model_sites = _model(raw)
    sites, edges = _contexts(contexts, hands, model_sites, code)
    bound = read_cif_link_requests(model, link_inputs)
    if bound["status"] != "BOUND" or bound["model_sha256"] != sha256(raw).hexdigest():
        raise ValueError("The model and explicit link requests do not bind uniquely: " + "; ".join(bound["review_reasons"]))
    term_groups = defaultdict(list)
    for term in bound["terms"]:
        term_groups[term["input_index"]].append(term)
    available = {frozenset(s for s,_ in request["sites"]):term_groups[request["input_index"]] for request in bound["inputs"]}
    if len(available) != len(edges) or {frozenset(pair) for pair in edges} != set(available):
        raise ValueError("The explicit link list must cover only the declared incoming and outgoing flanks")
    product = prepare_internal_phosphorothioate(source, reference, code, component_type_policy=component_type_policy)
    if product["status"] != "PREPARED":
        raise ValueError("The internal component requires review: " + "; ".join(product["review_reasons"]))
    text = product.pop("cif_text")
    roles = product["roles"]
    if roles["phosphorus"] != "P":
        raise ValueError("The ordinary native site binder currently requires P as the modeled phosphorus name")
    wanted = defaultdict(dict)
    for d, a in edges:
        wanted[d].update({"C3'":"C", "O3'":"O"})
        if a not in sites:
            partner = model_sites[a]["atoms"]
            if "S" in partner.values() or set(partner) & {"OP3","O3P","O1P","O2P"}:
                raise ValueError("Outgoing sulfur, an extra phosphate oxygen or ambiguous labels need their own reference")
            wanted[a].update({"P":"P", "O5'":"O", "OP1":"O", "OP2":"O"})
    for item in bound["selected_atoms"]:
        site, _, name = item["endpoint"]
        if site not in sites and name in {"C4'", "C5'"}:
            wanted[site][name] = "C"
    xyz = _occupied(raw, sites, wanted)
    selected = {(s,n):item["xyz"] for item in bound["selected_atoms"] for s,_,n in [item["endpoint"]]}
    for site, atoms in xyz.items():
        selected.update({(site,n):coord for n,coord in atoms.items()})
    ordinary = {"phosphorus":"P", "carbon_linked_oxygen":"O5'", "retained_oxygen":"OP1"}
    flanks = {}
    for d,a in sorted(edges):
        terms = available[frozenset((d,a))]
        # The public source parser has already verified all declared endpoints are occupied.
        flanks[(d,a)] = _edge_terms(terms,d,a,roles if a in sites else ordinary,selected,hands.get(a))
    ideal = _coordinates({k.lower():v for k,v in component_values(reference,code).items()},source=False)[1]
    plans = []
    with TemporaryDirectory(prefix=".phosphorothioate-",dir=output.parent) as temporary:
        stage = Path(temporary)
        base = stage/"base_dictionary.cif"
        base.write_text(text,encoding="utf-8")
        definition = component_values(base,code)
        atoms = atom_rows(definition)
        groups = definition.get("_chem_comp.group",[])
        if len(groups) != 1 or groups[0].lower() != "non-polymer":
            raise ValueError("The current independent native reference uses the numerical non-polymer group")
        (stage/"site_modifications.cif").write_text("data_mod_phosphorothioate_sites\n# No modifications.\n")
        (stage/"site_modifications.phil").write_text("")
        for site,c in sorted(sites.items()):
            sugars = _sugar(product,ideal,xyz[site],model_sites[site]["atoms"],atoms,site)
            d,a = c["incoming_site"],c["outgoing_site"]
            order = [(d,"O3'"),(site,roles["retained_oxygen"]),(site,roles["sulfur"])]
            volume = _observed("chirality",[xyz[site][roles["phosphorus"]],*[selected[n] for n in order]])
            filename = "projected_"+site.replace(":","_")+".cif"
            (stage/filename).write_text(text,encoding="utf-8")
            plans.append({**c, **projection_site_plan(base,code,site),
                "selection":_selection(site,code), "modification_id":None, "deleted_atoms":product["removed_atoms"],
                "energy_type_changes":[{"atom_id":"O3'","after":"OC2"}], "source_polymer_type":"DNA LINKING",
                "expected_native_group":groups[0], "expected_native_classification":"undetermined",
                "source_configuration_projection":[dict(center=n,status="RETAINED_SOURCE_NEIGHBORS",
                    ordered_neighbors=v["neighbors"]) for n,v in product["sugar_chirality"].items()],
                "site_geometry":{"sugar_hands":sugars,"phosphorus":{"declared_hand":hands[site],
                    "ordered_neighbors":[list(n) for n in order],"observed_volume_A3":volume},
                    "incoming":flanks[(d,site)],"outgoing":flanks[(site,a)]}, "projection_filename":filename})
        if (model.read_bytes()!=raw or sha256(source.read_bytes()).hexdigest()!=product["source_sha256"]
                or sha256(reference.read_bytes()).hexdigest()!=product["reference_sha256"]
                or any(sha256(Path(path).read_bytes()).hexdigest()!=request[k+"_sha256"]
                       for pair,request in zip(link_inputs,bound["inputs"],strict=True) for k,path in zip(("cif","phil"),pair))):
            raise ValueError("A supplied model, chemical definition or link changed during preparation")
        _publish(stage,output)
    return dict(schema_version=1,policy_id=POLICY_ID,status="PREPARED_REVIEW",component=code,roles=roles,
                component_preparation=product,sites=plans,sugar_minimum_reference_fraction=_MIN_SUGAR_VOLUME_FRACTION,
                link_requests={k:v for k,v in bound.items() if k!="selected_atoms"},native_qualification="NOT_ASSESSED",
                force_authority="EXPLICIT_SUPPLIED_LINKS",absolute_cip_assignment="NOT_RUN",automatic_adoption=False)
