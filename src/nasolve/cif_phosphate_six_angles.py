"""Read the six named O–P–O angles in a phosphate-image observation."""
from itertools import combinations

from .cif_phosphate_oxygen_order import additional_phosphate_atom


LOCAL_OXYGENS = ("OP1", "OP2", "O5'")
OXYGEN_PAIRS = tuple(combinations(("O3'", *LOCAL_OXYGENS), 2))


def phosphate_angle_scope(phosphate, donor, atoms, p, image):
    """Explain an incompatible site or a missing named position without assigning bonds."""
    if phosphate == donor and image == "x,y,z":
        return "The donor and phosphate must be distinct residue copies", {}
    if p is not None:
        # Use the existing CCTBX P/S proximity screen only to withhold an oxygen-only interpretation.
        from .cif_phosphorothioate_audit import _PS_CONTACT_LIMIT
        extra = additional_phosphate_atom(phosphate, atoms, p, sulfur_distance=_PS_CONTACT_LIMIT)
        if extra is not None:
            return f"Additional occupied {extra} at {phosphate} is outside this four-oxygen reading", {}
    missing = {}
    for name in ("P", "O3'", *LOCAL_OXYGENS):
        site = donor if name == "O3'" else phosphate
        atom = atoms.get((site, name))
        element = "P" if name == "P" else "O"
        if atom is None or not atom[3]:
            missing[name] = f"Require an occupied {element} atom named {name} at {site}"
        elif atom[2] != element:
            return f"Occupied {name} at {site} is {atom[2]}, expected {element}", {}
        elif name == "O3'" and image is None:
            missing[name] = "The donor O3' image is unresolved"
    return None, missing


def _native_status(rows, coordinate, table, donor_image, crosses):
    if table is None:
        return "NOT_SUPPLIED", None
    if table["status"] != "OBSERVED":
        return table["status"], None
    if crosses and donor_image is None:
        return "UNASSESSED", None
    if not rows:
        return "NOT_PRINTED", None
    if coordinate is None:
        return "UNASSESSED", None
    same_image = [r for r in rows if r["image_relation"] != "OTHER_IMAGE"]
    if not same_image:
        return "OTHER_IMAGE", None
    if crosses and donor_image != "x,y,z":
        same_image = [r for r in same_image if r["image_relation"] == "REQUESTED_IMAGE"]
        if not same_image:
            return "IMAGE_UNSPECIFIED", None
    if len(same_image) != 1:
        return "AMBIGUOUS", None
    row = same_image[0]
    if row["coordinate_agreement"] == "UNAVAILABLE":
        return "UNASSESSED", None
    if row["coordinate_agreement"] not in {"BOTH", "CRYSTAL_MATE"}:
        return "COORDINATE_MISMATCH", None
    return "MATCHED", row


def _coverage(count):
    if count == len(OXYGEN_PAIRS):
        return "COMPLETE"
    return "PARTIAL" if count else "UNASSESSED"


def read_six_angles(angles, table, donor_image, *, reason=None, missing=None):
    """Summarize the existing PDB measurements and qualified Phenix angle rows."""
    missing = missing or {}
    rows = {}
    for left, right in OXYGEN_PAIRS:
        name = f"{left}-P-{right}"
        coordinate = None if reason else angles.get(name)
        obstacle = reason or ", ".join(missing[atom] for atom in (left, "P", right) if atom in missing)
        if coordinate is None and not obstacle:
            obstacle = "Angle is undefined for these coordinates"
        native_rows = [r for r in (table or {}).get("matches") or [] if r["angle"] == name]
        status, matched = _native_status(native_rows, coordinate, table, donor_image, left == "O3'")
        widths = (coordinate - matched["ideal_degrees"]) / matched["sigma_degrees"] if matched else None
        rows[name] = dict(coordinate_degrees=coordinate, coordinate_reason=obstacle or None,
                          native_status=status, printed_rows=native_rows,
                          matched_row=native_rows.index(matched) if matched else None, signed_widths=widths)
    coordinates = sum(r["coordinate_degrees"] is not None for r in rows.values())
    matched_rows = [r["printed_rows"][r["matched_row"]] for r in rows.values() if r["matched_row"] is not None]
    native = len(matched_rows)
    return dict(policy_id="ordinary-phosphate-six-angles-v1", coordinate_count=coordinates,
                coordinate_status=_coverage(coordinates), coordinate_reason=reason,
                native_count=native, native_status=_coverage(native) if table is not None else "NOT_SUPPLIED",
                matched_zero_weight_count=sum(row["weight"] == 0 for row in matched_rows),
                native_reason=table.get("reason") if table else None, angles=rows)


def print_six_angles(reading):
    native_summary = ("no GEO supplied" if reading["native_status"] == "NOT_SUPPLIED"
                      else f"{reading['native_count']}/6 matched to the supplied GEO")
    print(f"Six O–P–O angles  {reading['coordinate_count']}/6 measured, {native_summary}.")
    if reading["coordinate_reason"]:
        print(reading["coordinate_reason"])
    if reading["native_reason"]:
        print(reading["native_reason"])
    for name, row in reading["angles"].items():
        value = row["coordinate_degrees"]
        coordinate = f"{value:.2f}°" if value is not None else row["coordinate_reason"]
        native = row["native_status"].replace("_", " ").lower()
        if row["matched_row"] is not None:
            term = row["printed_rows"][row["matched_row"]]
            native = (f"{term['model_degrees']:.2f}°, target {term['ideal_degrees']:.2f} ± {term['sigma_degrees']:.2f}°, "
                      f"{row['signed_widths']:+.2f} widths, printed weight {term['weight']:g}")
            if term["weight"] == 0:
                native += " (geometric target only)"
        print(f"  {name}  PDB {coordinate}, GEO {native}")
