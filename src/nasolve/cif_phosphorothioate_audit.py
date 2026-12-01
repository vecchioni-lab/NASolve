"""Bind explicit internal deoxy sulfur chemistry to the coordinates being audited."""
from collections import defaultdict
from math import dist, isfinite
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from .cif_phosphorothioate_sites import prepare_internal_phosphorothioate_sites
from .phosphate import PhosphateError, _link_end


# CCTBX's distance-based connectivity table, as shipped with Phenix 2.2.1-6174:
# cctbx.eltbx.distance_based_connectivity.expected_bond_lengths_by_element_pair
# and cctbx.crystal.distance_based_connectivity.build_simple_two_way_bond_sets.
# The element-pair value and default search factor identify possible bonds.
# The numerical CIF independently provides the target for this particular P–S.
_PS_CONTACT_LIMIT = 1.7 * 1.3
# mmtbx.validation.restraints.restraint_validation defaults to four sigmas.
_BOND_OUTLIER_SIGMA = 4.0


def checked_sites(model, declarations, model_sha256, *, destination=None):
    """Rederive each site's chemistry and both ports from the original model and CIFs."""
    result = {}
    digests = {}
    link_definitions = {}
    fields = {"source", "reference", "hands", "contexts", "links"}
    for code, declaration in declarations.items():
        if (not isinstance(code, str) or not re.fullmatch(r"[A-Za-z0-9]{1,3}", code)
                or not isinstance(declaration, dict) or set(declaration) != fields):
            raise PhosphateError("Require an exact component, chemical source, numerical reference, "
                                 "sites, hands and link selections in each phosphorothioate declaration")
        with TemporaryDirectory(prefix="nasolve-phosphate-audit-") as tmp:
            try:
                proof = prepare_internal_phosphorothioate_sites(
                    declaration["source"], declaration["reference"], model, Path(tmp) / "projection",
                    code=code, contexts=declaration["contexts"], hands=declaration["hands"],
                    link_inputs=declaration["links"])
            except (TypeError, ValueError) as exc:
                raise PhosphateError(f"Phosphorothioate {code}: {exc}") from exc
        if proof["link_requests"]["model_sha256"] != model_sha256:
            raise PhosphateError("The model changed before its phosphorothioate declarations were bound")
        preparation = proof["component_preparation"]
        bond, = [term for term in preparation["retained_phosphate_terms"]
                 if term["kind"] == "bond" and "sulfur" in term["roles"]]
        # Bind by the selected pair of actual sites. A link identifier can be
        # used at different positions and CIF row order need not follow the strand.
        requests = {frozenset(s for s, _ in r["sites"]): r for r in proof["link_requests"]["inputs"]}
        inputs = [(declaration["source"], preparation["source_sha256"]),
                  (declaration["reference"], preparation["reference_sha256"])]
        for files, request in zip(declaration["links"], proof["link_requests"]["inputs"], strict=True):
            cif_digest = request["cif_sha256"]
            if link_definitions.setdefault(request["link_id"], cif_digest) != cif_digest:
                raise PhosphateError("Different phosphorothioate link definitions share an identifier")
            inputs.extend(zip(files, (cif_digest, request["phil_sha256"]), strict=True))
        for path, digest in inputs:
            path = Path(path)
            if digests.setdefault(path, digest) != digest:
                raise PhosphateError("A chemical input changed between phosphorothioate declarations")
            if destination is not None and destination.exists() and destination.samefile(path):
                raise PhosphateError("Phosphate cleanup requires an output separate from its chemical inputs")
        for plan in proof["sites"]:
            site = plan["site"]
            if site in result:
                raise PhosphateError(f"Competing phosphorothioate declarations at {site}")
            geometry = plan["site_geometry"]
            links = {}
            for side in ("incoming", "outgoing"):
                flank = geometry[side]
                request = requests[frozenset((flank["donor"], flank["acceptor"]))]
                links[side] = {k: request[k] for k in ("link_id", "sites", "cif_sha256", "phil_sha256")}
            hand = geometry["phosphorus"]
            chemistry = dict(policy_id=proof["policy_id"], roles=proof["roles"], links=links,
                             source_sha256=preparation["source_sha256"], reference_sha256=preparation["reference_sha256"],
                             phosphorus_hand={k: hand[k] for k in ("declared_hand", "ordered_neighbors")})
            result[site] = dict(chemistry=chemistry, bond=bond, site_geometry=geometry,
                                incoming_site=plan["incoming_site"], outgoing_site=plan["outgoing_site"])
    return result, digests


def check_declared_contacts(sites, atoms, max_po):
    """Both atoms of each declared port must have exactly one same-segment partner."""
    edges = {(s["incoming_site"], site) for site, s in sites.items()}
    edges.update((site, s["outgoing_site"]) for site, s in sites.items())
    donors = {a for a, _ in edges}
    acceptors = {b for _, b in edges}
    if len(donors) != len(edges) or len(acceptors) != len(edges):
        raise PhosphateError("Two declared phosphorothioate flanks compete for a phosphorus or 3′ oxygen")
    oxygens = [a for a in atoms if a.name == "O3'"]
    phosphorus = [a for a in atoms if a.name == "P"]
    found = set()
    for o in oxygens:
        for p in phosphorus:
            if o.site not in donors and p.site not in acceptors:
                continue
            if dist(o.xyz, p.xyz) <= max_po:
                if o.key[:3] != p.key[:3] or (o.site, p.site) not in edges:
                    raise PhosphateError(f"Unexpected O3'-P contact at {o.site} to {p.site}; "
                                         "the declared flanks must be unique and within one chain/TER segment")
                found.add((o.site, p.site))
    if found != edges:
        raise PhosphateError(f"Missing O3'-P contact for declared phosphorothioate flanks: {sorted(edges-found)}")


def check_phosphate_neighbors(sites, atoms, lines, phosphorus_neighbors, max_po):
    """Close the observed sulfur shell and the explicit P, S and O3′ bond records."""
    sulfurs = [a for a in atoms if a.line[76:78].strip().upper() == "S"]
    oxygens = [a for a in atoms if a.line[76:78].strip().upper() == "O"]
    for p, neighbors in phosphorus_neighbors.items():
        candidates = [(s, _PS_CONTACT_LIMIT) for s in sulfurs]
        if p.site in sites:
            candidates.extend((o, max_po) for o in oxygens)
        for atom, limit in candidates:
            if atom not in neighbors and dist(p.xyz, atom.xyz) <= limit:
                raise PhosphateError(f"Phosphate {p.site}: additional close {atom.site}/{atom.name} "
                                     "requires review against the four declared covalent partners")
    inventory = {(a.site, a.line[12:16].strip()): a for a in atoms}
    shells = {}
    for site, witness in sites.items():
        roles = witness["chemistry"]["roles"]
        shells[site, roles["sulfur"]] = {(site, "P")}
        for donor, acceptor in ((witness["incoming_site"], site), (site, witness["outgoing_site"])):
            shells[donor, "O3'"] = {(donor, "C3'"), (acceptor, "P")}
    protected = dict(phosphorus_neighbors)
    protected.update({inventory[key]: {inventory[n] for n in neighbors} for key, neighbors in shells.items()})
    by_address = {_link_end(a.line, 0): a for a in protected}
    by_serial = defaultdict(list)
    def serial(value):
        return str(int(value)) if value.isdecimal() else value

    for atom in atoms:
        by_serial[serial(atom.serial)].append(atom)
    protected_serials = {serial(a.serial) for a in protected}

    def identity(line, offset):
        return (*_link_end(line, offset)[:2], line[12+offset:16+offset].strip(),
                line[17+offset:20+offset].strip(), line[16+offset:17+offset].strip())

    linked = set()
    connected = set()
    for line in lines:
        if line[:6].strip() in {"LINK", "LINKR"}:
            for offset, other in ((0, 30), (30, 0)):
                atom = by_address.get(_link_end(line, offset))
                if atom is None:
                    continue
                if line[:6] != "LINK  ":
                    raise PhosphateError(f"Phosphate {atom.site}: unsupported explicit LINK record")
                if any(line[i:i+6].strip() not in ("", "1555", "1_555") for i in (59, 66)):
                    raise PhosphateError(f"Phosphate {atom.site}: symmetry LINK requires inspection")
                partner = identity(line, other)
                if (identity(line, offset) != identity(atom.line, 0)
                        or partner not in {identity(a.line, 0) for a in protected[atom]}
                        or (atom, partner) in linked):
                    raise PhosphateError(f"Phosphate {atom.site}: LINK differs from the verified covalent partners "
                                         "or repeats a bond")
                linked.add((atom, partner))
        elif line.startswith("CONECT"):
            serials = [serial(line[i:i+5].strip()) for i in range(6, len(line.rstrip()), 5)]
            if not protected_serials.intersection(serials):
                continue
            if not 2 <= len(serials) <= 5 or not all(serials) or len(set(serials)) != len(serials):
                raise PhosphateError("Incomplete, repeated or ambiguous phosphorothioate CONECT")
            for other in serials[1:]:
                pair = (serials[0], other)
                if not protected_serials.intersection(pair):
                    continue
                if any(len(by_serial[s]) != 1 for s in pair) or pair in connected:
                    raise PhosphateError("Phosphorothioate CONECT has a missing, ambiguous or repeated endpoint")
                a, b = (by_serial[s][0] for s in pair)
                if (a in protected and b not in protected[a]) or (b in protected and a not in protected[b]):
                    raise PhosphateError(f"Phosphate {a.site} to {b.site}: CONECT differs from the verified covalent partners")
                connected.add(pair)


def sulfur_measurement(p, sulfur, witness):
    """Measure the actual arm and report its deviation from the supplied reference."""
    distance = dist(p.xyz, sulfur.xyz)
    bond = witness["bond"]
    if bond["target"] > _PS_CONTACT_LIMIT:
        raise PhosphateError(f"Phosphate {p.site}: the reference P–S target {bond['target']:.4f} A exceeds "
                             f"the CCTBX P/S connectivity maximum {_PS_CONTACT_LIMIT:.2f} A")
    deviation = (distance - bond["target"]) / bond["sigma"]
    if not isfinite(deviation) or not 0 < distance <= _PS_CONTACT_LIMIT:
        raise PhosphateError(f"Phosphate {p.site}: P–S distance {distance:.4f} A is outside the CCTBX "
                             f"P/S connectivity screen (maximum {_PS_CONTACT_LIMIT:.2f} A); "
                             f"supplied target {bond['target']:.4f} +/- {bond['sigma']:.4f} A, "
                             f"deviation {deviation:+.2f} sigma")
    geometry = witness["site_geometry"]
    return dict(chemistry=witness["chemistry"], p_s_distance_angstrom=round(distance, 6),
                p_s_reference=dict(target_angstrom=bond["target"], sigma_angstrom=bond["sigma"],
                                   residual_sigma=round(deviation, 5), connectivity_max_angstrom=_PS_CONTACT_LIMIT,
                                   connectivity_criterion="cctbx.crystal.distance_based_connectivity.build_simple_two_way_bond_sets",
                                   geometry_review_criterion="mmtbx.validation.restraints.bonds",
                                   geometry_outlier_cutoff_sigma=_BOND_OUTLIER_SIGMA,
                                   geometry_review=abs(deviation) > _BOND_OUTLIER_SIGMA),
                phosphorus_volume_A3=geometry["phosphorus"]["observed_volume_A3"],
                outgoing_o3_p_angstrom=geometry["outgoing"]["observed_O3_P_A"],
                sugar_hands=geometry["sugar_hands"])
