"""Check the occupied oxygen positions of every declared internal Birch phosphate."""
from __future__ import annotations

from collections import Counter, defaultdict
import math

from .cif_doctor import _rounding_halfwidth
from .cif_phosphate_oxygen_order import measure_named_oxygens
from .topostitch_graph import _compose, _operator
from .topostitch_periodic import _crystal, _op_key


def _sites(raw, whole, gemmi, cell, group):
    members = {_op_key(op) for op in group.operations()}
    sites = defaultdict(list)
    fields = ("auth_asym_id label_asym_id auth_seq_id auth_comp_id label_atom_id type_symbol "
              "Cartn_x Cartn_y Cartn_z occupancy").split()
    block = gemmi.cif.read_string(raw).sole_block()
    for row in block.find("_atom_site.", fields):
        source = tuple(gemmi.cif.as_string(row[i]) for i in range(4))
        name, element = (gemmi.cif.as_string(row[i]) for i in (4, 5))
        occupancy = gemmi.cif.as_number(row[9])
        if occupancy == 0 or element in {"H", "D", "T"}:
            continue
        xyz = tuple(gemmi.cif.as_number(row[i]) for i in range(6, 9))
        half = tuple(_rounding_halfwidth(row[i]) for i in range(6, 9))
        sites[source].append((name, xyz, half, element, occupancy))

    positions, errors = {}, {}
    for rep in whole["representative"].values():
        original = tuple(rep["source_site"])
        op, shift = rep["source_image"]
        if len(shift) != 3 or any(type(n) is not int or abs(n) > 10000 for n in shift):
            raise ValueError("Check the three integer cell translations of the Birch source.")
        first = _operator(op, gemmi, members).translated([gemmi.Op.DEN * n for n in shift])
        for location, image in zip(rep["physical_sites"], whole["molecular_images"], strict=True):
            # Apply the site image and integer shift BEFORE the whole-molecule
            # operation. Wrapping the product would silently change the step.
            site = tuple(location)
            transform = cell.op_as_transform(_compose(_operator(image, gemmi, members), first))
            matrix = transform.mat.tolist()
            points = positions[site] = {}
            for name, xyz, half, element, occupancy in sites[original]:
                if (name in points or not 0 < occupancy <= 1 or not all(map(math.isfinite, xyz))
                        or min(half) <= 0):
                    errors[site] = f"Ambiguous or unmeasured atom {name} at {site[0]}{site[1]}"
                    continue
                pos = tuple(transform.apply(gemmi.Position(*xyz)).tolist())
                widths = tuple(sum(abs(m)*r for m, r in zip(line, half)) for line in matrix)
                points[name] = (pos, widths, element, occupancy)
    return positions, errors


def review_phosphates(raw, whole, measured):
    """Separate true internal steps from starts, nicks and unresolved assemblies."""
    result = {"inspected": 0, "sign": None, "issues": []}
    if not whole.get("molecular_images"):
        return result
    try:
        gemmi, cell, group = _crystal(measured["cell"], measured["space_group"])
        positions, errors = _sites(raw, whole, gemmi, cell, group)
    except RuntimeError as exc:
        raise ValueError(f"Cannot check the occupied Birch phosphate images. {exc}") from exc
    identity = gemmi.Op("x,y,z")

    def point(site, name, element, **_):
        record = positions[site].get(name)
        if record and record[2] == element:
            return record[0]
        return None

    def examine(left, right, expected):
        if left in errors or right in errors:
            return None, errors.get(left) or errors[right]
        if point(right, "P", "P") is None:
            return None, "Missing occupied incoming phosphorus"
        atoms = {(right, k): (right, pos, el, occ) for k, (pos, _, el, occ) in positions[right].items()}
        widths = {(s, k): v[1] for s in (left, right) for k, v in positions[s].items()}
        # Both residues and their precision bounds are already in one image.
        reading = measure_named_oxygens(right, left, atoms, widths, point, identity, cell)
        if reading["status"] != "MEASURED":
            return None, reading["reason"]
        if expected is None or not math.isclose(reading["P_O_lengths_A"]["O3'"], expected, abs_tol=1e-4):
            return None, "The directed O3′–P distance disagrees with the recorded images"
        return reading["sign"], None

    signs = Counter()
    for row in whole["physical_links"]:
        strand, i, j = row["strand"], row["donor"], row["acceptor"]
        result["inspected"] += 1
        sign, reason = examine((strand, i), (strand, j), row["O3_P_A"])
        if reason:
            result["issues"].append(dict(strand=strand, donor=i, acceptor=j, reason=reason))
        else:
            signs[sign] += 1
    if len(signs) == 1:
        result["sign"] = next(iter(signs))
    elif len(signs) > 1:
        result["issues"].append(dict(reason="Opposite OP1 and OP2 orders occur within one source"))
    return result
