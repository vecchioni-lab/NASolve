"""Read the six named O–P–O angles and the sugar angles at its two bridging oxygens."""
from itertools import combinations

from .cif_phosphate_oxygen_order import additional_phosphate_atom


LOCAL_OXYGENS = ("OP1", "OP2", "O5'")
OXYGEN_PAIRS = tuple(combinations(("O3'", *LOCAL_OXYGENS), 2))
PHOSPHATE_TRIPLETS = tuple((left, "P", right) for left, right in OXYGEN_PAIRS)
SUGAR_TRIPLETS = (("C3'", "O3'", "P"), ("P", "O5'", "C5'"))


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
    for site, name in ((donor, "C3'"), (phosphate, "C5'")):
        atom = atoms.get((site, name))
        if atom is None or atom[2] != "C" or not atom[3]:
            missing[name] = f"Require an occupied C atom named {name} at {site}"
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


def _coverage(count, total):
    if count == total:
        return "COMPLETE"
    return "PARTIAL" if count else "UNASSESSED"


def _read_group(triplets, angles, tables, donor_image, reason, missing):
    rows = {}
    for triplet in triplets:
        name = "-".join(triplet)
        coordinate = None if reason else angles.get(name)
        obstacle = reason or ", ".join(missing[atom] for atom in triplet if atom in missing)
        if coordinate is None and not obstacle:
            obstacle = "Angle is undefined for these coordinates"
        table = tables.get(name)
        native_rows = [r for r in (table or {}).get("matches") or [] if r["angle"] == name]
        status, matched = _native_status(native_rows, coordinate, table, donor_image, "O3'" in triplet)
        widths = (coordinate - matched["ideal_degrees"]) / matched["sigma_degrees"] if matched else None
        rows[name] = dict(coordinate_degrees=coordinate, coordinate_reason=obstacle or None,
                          native_status=status, printed_rows=native_rows,
                          matched_row=native_rows.index(matched) if matched else None, signed_widths=widths)
        if table and table.get("reason"):
            rows[name]["native_reason"] = table["reason"]
    coordinates = sum(r["coordinate_degrees"] is not None for r in rows.values())
    matched_rows = [r["printed_rows"][r["matched_row"]] for r in rows.values() if r["matched_row"] is not None]
    native = len(matched_rows)
    supplied = [t for t in tables.values() if t is not None]
    reasons = dict.fromkeys(t["reason"] for t in supplied if t.get("reason"))
    return dict(coordinate_count=coordinates, coordinate_status=_coverage(coordinates, len(rows)), coordinate_reason=reason,
                native_count=native, native_status=_coverage(native, len(rows)) if supplied else "NOT_SUPPLIED",
                matched_zero_weight_count=sum(row["weight"] == 0 for row in matched_rows),
                native_reason=". ".join(reasons) or None, angles=rows)


def read_six_angles(angles, table, donor_image, *, sugar_tables=None, reason=None, missing=None):
    """Keep the six-angle counts independent of the neighboring sugar positions."""
    missing = missing or {}
    central = {"-".join(names): table for names in PHOSPHATE_TRIPLETS}
    result = _read_group(PHOSPHATE_TRIPLETS, angles, central, donor_image, reason, missing)
    result["policy_id"] = "ordinary-phosphate-six-angles-v1"
    if sugar_tables is None:
        sugar_tables = {"-".join(names): table for names in SUGAR_TRIPLETS}
    result["sugar_linkage_angles"] = _read_group(SUGAR_TRIPLETS, angles, sugar_tables, donor_image, reason, missing)
    return result


def _print_group(title, reading):
    total = len(reading["angles"])
    native_summary = ("no GEO supplied" if reading["native_status"] == "NOT_SUPPLIED"
                      else f"{reading['native_count']}/{total} matched to the supplied GEO")
    print(f"{title}  {reading['coordinate_count']}/{total} measured, {native_summary}.")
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


def print_six_angles(reading):
    _print_group("Six O–P–O angles", reading)
    _print_group("Sugar linkage angles", reading["sugar_linkage_angles"])
