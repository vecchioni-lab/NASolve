"""Compare the order of four named oxygens around two explicitly chosen phosphorus atoms."""
from hashlib import sha256
from math import dist, hypot, isfinite
from pathlib import Path

from .cif_captured_geometry import _observed
from .phosphate import _MAX_PO, _MIN_PO


OXYGENS = ("O3'", "O5'", "OP1", "OP2")


def additional_phosphate_atom(phosphate, atoms, p, *, sulfur_distance=_MAX_PO):
    """Find an occupied extra terminal atom or heavy atom in the local phosphate sphere."""
    for (site, name), (_, xyz, element, occupancy) in atoms.items():
        if site != phosphate or not occupancy or element in {"H", "D", "T"} or name in {"P", "O5'", "OP1", "OP2"}:
            continue
        distance_limit = sulfur_distance if element == "S" else _MAX_PO
        if name in {"OP3", "O3P"} or dist(p, xyz) <= distance_limit:
            return name
    return None


def _volume_and_bound(points, radii):
    """Bound the change in a triple product under the written coordinate rounding.

    Each difference vector's error norm is bounded by the sum of its endpoint radii.
    Expand the determinant multilinearly and bound each of the seven error terms
    by the product of its three vector norms (Hadamard's inequality).
    """
    a, b, c = (dist(p, points[0]) for p in points[1:])
    x, y, z = (r + radii[0] for r in radii[1:])
    bound = x*b*c + a*y*c + a*b*z + x*y*c + x*b*z + a*y*z + x*y*z
    return _observed("chirality", points), bound


def measure_named_oxygens(phosphate, o3, atoms, halfwidths, point, op, cell):
    """Use the phosphate-image reader's identified atoms, donor transform and unit cell."""
    result = dict(status="UNASSESSED", ordered_volume_A3=None, rounding_bound_A3=None,
                  P_O_lengths_A={}, sign=None)
    if phosphate == o3 and op.triplet() == "x,y,z":
        return dict(result, reason="The declared donor and phosphate must be distinct residue copies")
    p = point(phosphate, "P", "P", required=True)
    positions, radii = [], []
    for name in OXYGENS:
        donor = name == "O3'"
        site = o3 if donor else phosphate
        xyz = point(site, name, "O", apply_image=donor)
        if xyz is None:
            return dict(result, reason=f"Require an occupied O atom named {name} at {site}")
        positions.append(xyz)
        widths = halfwidths[site, name]
        if donor:
            # A cell translation changes the centre but not its coordinate error.
            rotation = cell.op_as_transform(op).mat.tolist()
            widths = [sum(abs(m)*h for m, h in zip(row, widths)) for row in rotation]
        radii.append(hypot(*widths))
        result["P_O_lengths_A"][name] = dist(p, xyz)

    extra = additional_phosphate_atom(phosphate, atoms, p)
    if extra is not None:
        return dict(result, reason=f"Additional occupied {extra} at {phosphate} is incompatible with this four-oxygen reading")
    for name, length in result["P_O_lengths_A"].items():
        if not _MIN_PO <= length <= _MAX_PO:
            return dict(result, reason=f"P to {name} distance is outside the {_MIN_PO}–{_MAX_PO} Å coordination window")
    volume, bound = _volume_and_bound(positions, radii)
    result["ordered_volume_A3"] = volume
    if not isfinite(bound):
        return dict(result, reason="Coordinate precision is too coarse to bound the named oxygen order")
    result["rounding_bound_A3"] = bound
    if abs(volume) <= bound:
        return dict(result, reason="Named oxygen order is unresolved at the written coordinate precision")
    # Inside a tetrahedron, replacing any one vertex with P preserves its sign.
    p_radius = hypot(*halfwidths[phosphate, "P"])
    unresolved_face = False
    for i in range(len(positions)):
        vertices = positions.copy()
        vertices[i] = p
        errors = radii.copy()
        errors[i] = p_radius
        partial, uncertainty = _volume_and_bound(vertices, errors)
        if abs(partial) <= uncertainty:
            unresolved_face = True
        elif (partial > 0) != (volume > 0):
            return dict(result, reason="Phosphorus is outside the four named oxygen positions")
    if unresolved_face:
        return dict(result, reason="The position of P against an oxygen face is unresolved at the written precision")
    return dict(result, status="MEASURED", sign=1 if volume > 0 else -1)


def with_oxygen_order_reference(model, inspection, reference):
    """Compare the bound candidate and an independently declared reference PDB and image."""
    if reference is None:
        return inspection
    from .cif_phosphate_image import PhosphateEndpointUnavailable, _inspect_coordinates

    if not isinstance(reference, (tuple, list)) or len(reference) != 4:
        raise ValueError("Require a reference PDB, phosphate site, O3' site and explicit donor image")
    ref_model, ref_p, ref_o3, ref_image = reference
    if not isinstance(ref_model, (str, Path)) or not str(ref_model).strip():
        raise ValueError("Require a reference PDB path")
    if not all(isinstance(field, str) and field.strip() for field in (ref_p, ref_o3, ref_image)):
        raise ValueError("The reference phosphate, O3' site and crystal image must all be explicit")
    model, ref_model = Path(model), Path(ref_model)
    candidate_digest = inspection["model_sha256"]
    ref_digest = sha256(ref_model.read_bytes()).hexdigest()

    def reading(path, digest, p_site, o3_site, image):
        selected = dict(model_sha256=digest, phosphate_site=p_site, o3_site=o3_site, o3_image=image)
        try:
            read = _inspect_coordinates(path, phosphate=p_site, o3=o3_site, o3_image=image, measure_oxygen_order=True)
        except PhosphateEndpointUnavailable as exc:
            return dict(selected, status="UNASSESSED", reason=str(exc))
        if read["model_sha256"] != digest:
            raise ValueError("Model changed during the named oxygen comparison")
        selected.update({key: read[key] for key in ("phosphate", "o3", "o3_image", "space_group", "cell")})
        return dict(read["named_oxygen_order"], **selected)

    p_atom, donor = inspection["phosphate"], inspection["o3"]
    if "image_ranking" in inspection or not (p_atom and donor and inspection["o3_image"]):
        candidate = dict(status="UNASSESSED", model_sha256=candidate_digest, phosphate=p_atom, o3=donor,
                         o3_image=inspection["o3_image"], reason="Require an explicitly chosen or registered donor image")
    else:
        candidate = reading(model, candidate_digest, p_atom[0], donor[0], inspection["o3_image"])
    host = reading(ref_model, ref_digest, ref_p, ref_o3, ref_image)
    if sha256(model.read_bytes()).hexdigest() != candidate_digest or sha256(ref_model.read_bytes()).hexdigest() != ref_digest:
        raise ValueError("Model changed during the named oxygen comparison")
    relation = None
    if candidate["status"] == host["status"] == "MEASURED":
        relation = "SAME" if candidate["sign"] == host["sign"] else "OPPOSITE"
    comparison = dict(method="named-phosphate-oxygen-order-v1", status="MEASURED" if relation else "UNASSESSED",
                      ordered_oxygens=list(OXYGENS),
                      volume_definition="det(O5' - donor O3', OP1 - donor O3', OP2 - donor O3'), equal to six times the signed tetrahedral volume",
                      rounding_basis="Cartesian coordinate fields at the written cell and declared crystal operation",
                      relation=relation, candidate=candidate, reference=host)
    return dict(inspection, oxygen_order_comparison=comparison)
