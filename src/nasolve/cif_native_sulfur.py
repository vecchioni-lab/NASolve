"""Read the signed volume Phenix derives from three bonded vectors at a declared P."""
from itertools import combinations
from math import cos, isclose, isfinite, prod, radians, sqrt

from .cif_linked_qualification import _site


def sulfur_site_roles(preparations):
    from .cif_phosphorothioate_sites import POLICY_ID
    return {plan["site"]: (preparation["roles"], plan) for preparation in preparations
            if preparation.get("policy_id") == POLICY_ID for plan in preparation["sites"]}


def normalized_sulfur_volumes(native, sites):
    """Account for a CIF sign whose target magnitude Phenix builds from local ideals.

    Retain the original ordering, weights, origin, sign, and every other restraint
    field. An omitted, duplicated, flat, ambiguous or unexplained term fails.
    """
    atoms = {(_site(a), a["atom_id"]): a["i_seq"] for a in native["atoms"]}
    details = native["geometry"]["proxy_details"]
    rows = list(details["chirality"])
    values = {}
    for site, (roles, plan) in sites.items():
        centre = atoms[site, roles["phosphorus"]]
        stated = plan["site_geometry"]["phosphorus"]
        order = [atoms[tuple(key)] for key in stated["ordered_neighbors"]]
        found = [(i, row) for i, row in enumerate(rows) if row["i_seqs"][0] == centre]
        if len(found) != 1:
            raise ValueError(f"Expected one active signed phosphorus restraint at {site}")
        position, row = found[0]
        ends = row["i_seqs"][1:]
        if len(ends) != 3 or set(ends) != set(order) or row["both_signs"] is not False:
            raise ValueError(f"Different phosphorus hand endpoints or unsigned restraint at {site}")
        parity = sum(order.index(i) > order.index(j) for i, j in combinations(ends, 2))
        sign = {"positive": 1, "negative": -1}[stated["declared_hand"]] * (-1)**parity
        lengths = []
        for atom in ends:
            legs = [bond["distance_ideal"] for bond in details["bond_simple"]
                    if set(bond["i_seqs"]) == {centre, atom}]
            if len(legs) != 1 or not isfinite(legs[0]) or legs[0] <= 0:
                raise ValueError(f"Missing or ambiguous phosphorus bond target at {site}")
            lengths.append(legs[0])
        cosines = []
        for left, right in combinations(ends, 2):
            opening = [angle["angle_ideal"] for angle in details["angle"]
                       if angle["i_seqs"] in ([left, centre, right], [right, centre, left])]
            if len(opening) != 1 or not 0 < opening[0] < 180:
                raise ValueError(f"Missing or ambiguous phosphorus angle target at {site}")
            cosines.append(cos(radians(opening[0])))
        determinant = 1 - sum(c*c for c in cosines) + 2*prod(cosines)
        if not determinant > 0:
            raise ValueError(f"Phosphorus bond angles do not define a handed volume at {site}")
        predicted = sign * prod(lengths) * sqrt(determinant)
        if not isclose(row["volume_ideal"], predicted, rel_tol=1e-7, abs_tol=1e-7):
            raise ValueError(f"Native signed phosphorus target disagrees with the bonded geometry at {site}")
        rows[position] = {**row, "volume_ideal": sign}
        values[site] = {"native_volume_A3": row["volume_ideal"], "geometry_volume_A3": predicted}
    geometry = {**native["geometry"], "proxy_details": {**details, "chirality": rows}}
    return {**native, "geometry": geometry}, values
