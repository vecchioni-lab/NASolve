"""Construct a review alternative for an internal oxygen phosphate between two supplied sugar frames."""
from collections import defaultdict
import gzip
from hashlib import sha256
from math import acos, cos, degrees, dist, sin, sqrt
import os
from pathlib import Path

import numpy as np

from .campaign_records import write_record
from .cif_attachment_sites import _site
from .cif_doctor import _rounding_halfwidth
from .cif_phosphate_oxygen_order import OXYGENS, assess_oxygen_tetrahedron, carry_named_oxygens
from .cif_phosphorothioate_audit import _PS_CONTACT_LIMIT
from .cif_stereochemistry_audit import _volume
from .cif_whole_furanose import _hand
from .phosphate import _MAX_PO, _MIN_PO, _link_end
from .topostitch_graph import _operator
from .topostitch_periodic import _gemmi, _op_key


ARM = ("P", "O5'", "C5'")
TIPS = ("OP1", "OP2")
FLANK = ("C4'", "C3'", "O4'")
MOBILE = (*ARM, *TIPS)
_DONOR_ATOMS = ("O3'", "C3'", "C2'", "C4'", "O4'", "C5'")
_RECEIVER_ATOMS = (*MOBILE, *FLANK)
_ORDINARY = {"DA", "DC", "DG", "DT", "A", "C", "G", "U"}
_SUGAR_HANDS = (("C3'", ("C2'", "C4'", "O3'")), ("C4'", ("C3'", "O4'", "C5'")))
# Broad CCTBX connectivity limits (Phenix 2.2.1, element-pair table × 1.3).
# The 1.2 Å floor excludes collapsed single bonds; these are construction limits.
_CC_MAX = 1.5 * 1.3
_CO_MAX = 1.4 * 1.3


def _coordinate_widths(raw, block, model_number, serials):
    """Read rounding intervals for just the five atoms, bound to their written serials."""
    widths = {}
    wanted = {str(serial) for serial in serials}
    if len(wanted) != 5:
        raise ValueError("Require five unique serials to read the phosphate coordinates")
    if block is None:
        def coordinate_rows():
            number = 1
            for line in raw.splitlines():
                if line.startswith(b"MODEL "):
                    number = int(line[6:].strip())
                elif number == model_number and line.startswith((b"ATOM  ", b"HETATM")):
                    yield (line[6:11].strip().decode(),
                           *(line[i:i+8].decode().strip() for i in (30, 38, 46)))
        rows = coordinate_rows()
    else:
        table = block.find("_atom_site.", ["id", "Cartn_x", "Cartn_y", "Cartn_z", "?pdbx_PDB_model_num"])
        rows = ((row.str(0), row.str(1), row.str(2), row.str(3)) for row in table
                if (row.str(4) if row.has(4) else "1") == str(model_number))
    for identifier, *fields in rows:
        if identifier not in wanted:
            continue
        interval = np.array([_rounding_halfwidth(field) for field in fields])
        if identifier in widths or min(interval) <= 0:
            raise ValueError("Missing or ambiguous coordinate precision for the phosphate")
        widths[identifier] = interval
    if widths.keys() != wanted:
        raise ValueError("Cannot bind the phosphate to its written coordinate precision")
    return [widths[str(serial)] for serial in serials]


def _check_recorded_bonds(raw, phosphate, donor, identity):
    """A moving atom must remain attached to every explicitly recorded partner."""
    p_chain, p_num = phosphate.split(":")
    d_chain, d_num = donor.split(":")
    arm = {name: (p_chain, p_num, name) for name in (*MOBILE, "C4'")}
    donor_o3 = (d_chain, d_num, "O3'")
    moving = {arm[name] for name in MOBILE}
    allowed = {frozenset(pair) for pair in ((arm["P"], donor_o3), (arm["P"], arm["OP1"]),
               (arm["P"], arm["OP2"]), (arm["P"], arm["O5'"]), (arm["O5'"], arm["C5'"]),
               (arm["C5'"], arm["C4'"]))}
    lines = raw.decode("ascii").splitlines()
    records = [line for line in lines if line.startswith(("LINK", "CONECT"))]
    if not records:
        return
    by_serial = defaultdict(list)
    identities = {}
    for line in lines:
        if line.startswith(("ATOM  ", "HETATM")):
            key = _link_end(line, 0)
            by_serial[line[6:11].strip()].append(key)
            if key in moving or key in {donor_o3, arm["C4'"]}:
                identities[key] = line[16:20]
    protected = {serial for serial, keys in by_serial.items() if moving.intersection(keys)}

    def check(a, b, same_image):
        if frozenset((a, b)) not in allowed:
            raise ValueError(f"A recorded bond on the moving arm joins {a} to {b} and requires separate chemistry")
        if not same_image or (donor_o3 in (a, b) and not identity):
            raise ValueError("An explicit bond on the moving arm requires independent crystal-image verification")

    for line in records:
        if line.startswith("LINK"):
            a, b = _link_end(line, 0), _link_end(line, 30)
            if not moving.intersection((a, b)):
                continue
            images = [line[i:i+6].strip().replace("_", "") or "1555" for i in (59, 66)]
            if any(not (4 <= len(code) <= 6 and code.isdecimal()) for code in images):
                raise ValueError("A LINK on the moving arm has an unreadable crystal image")
            check(a, b, images[0] == images[1])
            if (not line.startswith("LINK  ") or line[16:20] != identities.get(a)
                    or line[46:50] != identities.get(b)):
                raise ValueError("A LINK on the moving arm disagrees with the selected atom identities")
        else:
            ids = [line[i:i+5].strip() for i in range(6, len(line.rstrip()), 5)]
            if not protected.intersection(ids):
                continue
            if not 2 <= len(ids) <= 5 or len(set(ids)) != len(ids) or not all(ids):
                raise ValueError("Incomplete or repeated CONECT on the moving arm")
            for other in ids[1:]:
                if protected.intersection((ids[0], other)):
                    if len(by_serial[ids[0]]) != 1 or len(by_serial[other]) != 1:
                        raise ValueError("Ambiguous CONECT on the moving arm")
                    check(by_serial[ids[0]][0], by_serial[other][0], True)


def _unit(vector):
    length = np.linalg.norm(vector)
    if not np.isfinite(length) or length < 1.e-8:
        raise ValueError("A sugar or phosphate anchor is coincident or collinear")
    return vector / length


def _donor_frame(donor):
    x = _unit(donor["C3'"] - donor["O3'"])
    z = _unit(np.cross(x, donor["C4'"] - donor["O3'"]))
    return np.stack((x, np.cross(z, x), z))


def _torsion_fit(initial, target):
    """Fit three downstream sugar anchors by rotating five bonds, leaving both rings rigid.

    Each displaced point's Cartesian derivative is the axis crossed into its
    displacement from the pivot. A weak periodic prior keeps equivalent fits
    close to the measured starting torsions. The residual combines the mean
    squared anchor displacement with a 0.1 Å sine half-angle penalty for
    each torsion. The receiving anchors are virtual.
    """
    def evaluate(angles):
        points = initial.copy()
        for i, angle in enumerate(angles):
            axis = _unit(points[i + 1] - points[i])
            offsets = points[i + 2:] - points[i]
            parallel = np.outer(offsets @ axis, axis)
            radial = offsets - parallel
            points[i + 2:] = points[i] + parallel + radial * cos(angle) + np.cross(axis, radial) * sin(angle)
        anchors = (points[5:] - target) / sqrt(3)
        residual = np.r_[anchors.ravel(), .1 * np.sin(angles / 2)]
        jacobian = np.zeros((len(residual), len(angles)))
        for i, angle in enumerate(angles):
            axis = _unit(points[i + 1] - points[i])
            start = max(5, i + 2)
            derivative = np.cross(axis, points[start:] - points[i]) / sqrt(3)
            jacobian[3 * (start - 5):9, i] = derivative.ravel()
            jacobian[9 + i, i] = .05 * cos(angle / 2)
        return points, residual, jacobian

    angles = np.zeros(5)
    damping = .01
    points, residual, jacobian = evaluate(angles)
    for iteration in range(1, 201):
        if np.linalg.norm(jacobian.T @ residual, np.inf) < 1.e-8:
            break
        design = np.vstack((jacobian, sqrt(damping) * np.eye(5)))
        step = np.linalg.lstsq(design, np.r_[-residual, np.zeros(5)], rcond=None)[0]
        next_angles = (angles + step + np.pi) % (2 * np.pi) - np.pi
        trial, new_residual, new_jacobian = evaluate(next_angles)
        loss = float(residual @ residual)
        decrease = loss - float(new_residual @ new_residual)
        if decrease > 0:
            angles, points, residual, jacobian = next_angles, trial, new_residual, new_jacobian
            damping = max(1.e-9, damping / 3)
            if decrease < 1.e-12 * (1 + loss):
                break
        else:
            damping *= 5
            if damping > 1.e9:
                raise ValueError("Reference-arm fit stalled before convergence")
    else:
        raise ValueError("Reference-arm fit reached its iteration limit")
    return points, angles, iteration


def _coordinates(payload, *, donor, phosphate, image, model_number, host):
    gemmi = _gemmi()
    compressed = payload.startswith(b'\x1f\x8b')
    try:
        raw = gzip.decompress(payload) if compressed else payload
    except (OSError, EOFError) as exc:
        raise ValueError("The gzip reference model is incomplete or damaged") from exc
    first = next((line.strip() for line in raw.splitlines() if line.strip() and not line.lstrip().startswith(b"#")), b"")
    is_cif = first.lower().startswith(b"data_")
    if host and (is_cif or compressed):
        raise ValueError("The starting model must be a plain PDB so other records can be preserved exactly")
    block = gemmi.cif.read_string(raw).sole_block() if is_cif else None
    structure = gemmi.make_structure_from_block(block) if is_cif else gemmi.read_pdb_string(raw)
    if model_number is None:
        if len(structure) != 1:
            raise ValueError("Require one coordinate model or an explicit reference model number")
        model = structure[0]
    else:
        matching = [m for m in structure if m.num == model_number]
        if len(matching) != 1:
            raise ValueError("The requested reference model number is absent or ambiguous")
        model, = matching
    sg = structure.find_spacegroup()
    members = {_op_key(op) for op in sg.operations()} if sg else {_op_key(gemmi.Op('x,y,z'))}
    op = _operator(image, gemmi, members)
    identity = op.triplet() == 'x,y,z'
    if not identity and (sg is None or not structure.cell.is_crystal()):
        raise ValueError("A nonidentity donor image requires a defined crystal cell and space group")
    if _site(donor) == _site(phosphate):
        raise ValueError("Moving this arm requires two distinct asymmetric-unit residues")
    if host:
        _check_recorded_bonds(raw, phosphate, donor, identity)
    def site(selection, required, transform=False):
        chain, number = selection.split(':')
        rows = [res for ch in model if (ch.name or '_') == chain for res in ch
                if res.seqid.num == int(number)]
        if len(rows) != 1 or rows[0].seqid.icode.strip():
            raise ValueError(f"Missing or ambiguous author residue {selection}")
        res, = rows
        atoms = {}
        for atom in res:
            if atom.has_altloc() or atom.name in atoms:
                raise ValueError(f"Ambiguous atom or alternative conformation at {selection}")
            xyz = atom.pos
            if transform and not identity:
                xyz = structure.cell.orthogonalize(gemmi.Fractional(*op.apply_to_xyz(
                    structure.cell.fractionalize(xyz).tolist())))
            atoms[atom.name] = (atom.element.name.upper(), atom.occ, np.array(list(xyz)), atom.serial)
        for name in required:
            entry = atoms.get(name)
            if (entry is None or entry[0] != name[0] or entry[1] != 1
                    or not np.isfinite(entry[2]).all()):
                raise ValueError(f"Require one fully occupied {name} at {selection}")
        return res.name, atoms

    donor_code, da = site(donor, _DONOR_ATOMS, True)
    receiver_code, ra = site(phosphate, _RECEIVER_ATOMS)
    if host and receiver_code not in _ORDINARY:
        raise ValueError("The receiving arm currently requires ordinary RNA or DNA")
    d = {name: da[name][2] for name in _DONOR_ATOMS}
    r = {name: ra[name][2] for name in _RECEIVER_ATOMS}
    for name, (element, occ, xyz, _) in ra.items():
        if name in MOBILE or occ <= 0:
            continue
        if element in {'H', 'D', 'T'}:
            if host and any(dist(xyz, r[n]) < 1.3 for n in MOBILE):
                raise ValueError("Moving the arm would leave an attached hydrogen behind")
        elif name in {'OP3', 'O3P', 'O1P', 'O2P'} or dist(xyz, r['P']) <= (_PS_CONTACT_LIMIT if element == 'S' else _MAX_PO):
            raise ValueError("A terminal or additional phosphate substituent requires its own chemistry")
    points = [d["O3'"], *(r[name] for name in OXYGENS[1:])]
    if any(not _MIN_PO <= dist(xyz, r["P"]) <= _MAX_PO for xyz in points):
        raise ValueError("The declared image and four oxygen atoms must surround one bonded phosphate")
    serials = [da["O3'"][3], *(ra[name][3] for name in (*OXYGENS[1:], "P"))]
    widths = _coordinate_widths(raw, block, model.num, serials)
    if not identity:
        widths[0] = np.abs(structure.cell.op_as_transform(op).mat.tolist()) @ widths[0]
    radii = [float(np.linalg.norm(width)) for width in widths]
    order = assess_oxygen_tetrahedron(points, radii[:4], r["P"], radii[4], {"status": "UNASSESSED"})
    if order["status"] != "MEASURED":
        raise ValueError(order["reason"])
    return d, r, dict(donor=donor, donor_component=donor_code, phosphate=phosphate,
                      phosphate_component=receiver_code, o3_image=op.triplet(), model_number=model.num,
                      oxygen_order_sign=order["sign"], sha256=sha256(payload).hexdigest())


def _angle(a, b, c):
    return degrees(acos(np.clip(_unit(a - b) @ _unit(c - b), -1, 1)))


def _geometry(d, r):
    rays = [d["O3'"], r["O5'"], r["OP1"], r["OP2"]]
    return dict(
        C3_O3_A=dist(d["C3'"], d["O3'"]),
        O3_P_A=dist(d["O3'"], r["P"]), P_O5_A=dist(r["P"], r["O5'"]),
        O5_C5_A=dist(r["O5'"], r["C5'"]), C5_C4_A=dist(r["C5'"], r["C4'"]),
        donor_C3_O3_P_deg=_angle(d["C3'"], d["O3'"], r["P"]),
        P_O5_C5_deg=_angle(r["P"], r["O5'"], r["C5'"]),
        O5_C5_C4_deg=_angle(r["O5'"], r["C5'"], r["C4'"]),
        C5_C4_O4_deg=_angle(r["C5'"], r["C4'"], r["O4'"]),
        C5_C4_C3_deg=_angle(r["C5'"], r["C4'"], r["C3'"]),
        named_oxygen_volume_A3=float(np.linalg.det([point - rays[0] for point in rays[1:]])),
    )


def _replace_arm(payload, phosphate, coordinates):
    seen = set()
    lines = payload.splitlines(keepends=True)
    chain, number = phosphate.split(":")
    address = f"{' ' if chain == '_' else chain}{int(number):4d} ".encode("ascii")
    for i, line in enumerate(lines):
        if not line.startswith((b"ATOM  ", b"HETATM")) or line[21:27] != address:
            continue
        atom = line[12:16].strip().decode("ascii")
        if atom not in coordinates:
            continue
        if atom in seen or line[16:17].strip():
            raise ValueError("The five mutable PDB records must be uniquely identified")
        seen.add(atom)
        xyz = ''.join(f'{v:8.3f}' for v in coordinates[atom]).encode('ascii')
        if len(xyz) != 24:
            raise ValueError("The candidate exceeds the PDB coordinate fields")
        lines[i] = line[:30] + xyz + line[54:]
    if seen != set(MOBILE):
        raise ValueError("The written model lacks part of the expected phosphate arm")
    return b''.join(lines)


def build_phosphate_arm(model, reference, output, *, phosphate, o3, o3_image,
                        reference_phosphate, reference_o3, reference_o3_image, reference_model=None):
    """Write one new, unselected starting model for a local restraint fit."""
    model, reference, output = map(Path, (model, reference, output))
    host_bytes, ref_bytes = model.read_bytes(), reference.read_bytes()
    d, r, host = _coordinates(host_bytes, donor=o3, phosphate=phosphate, image=o3_image, model_number=None, host=True)
    df, rf, ref = _coordinates(ref_bytes, donor=reference_o3, phosphate=reference_phosphate,
                               image=reference_o3_image, model_number=reference_model, host=False)
    if host['donor_component'] != ref['donor_component']:
        raise ValueError("The measured reference must contain the same donating component")
    if any(not _hand(_volume(d, centre, ns), _volume(df, centre, ns)) for centre, ns in _SUGAR_HANDS):
        raise ValueError("The two donating sugars disagree at a stereocentre anchoring the arm")
    c4_hand = _SUGAR_HANDS[1]
    if not _hand(_volume(r, *c4_hand), _volume(rf, *c4_hand)):
        raise ValueError("The receiving sugar and reference arm disagree at C4′")
    before, measured = _geometry(d, r), _geometry(df, rf)
    if any(not 1.2 <= g["C3_O3_A"] <= _CO_MAX for g in (before, measured)):
        raise ValueError("The fixed donating sugar requires an intact C3′–O3′ bond")
    if not (1.2 <= measured["C5_C4_A"] <= _CC_MAX and 1.2 <= measured["O5_C5_A"] <= _CO_MAX):
        raise ValueError("Reference O5′–C5′–C4′ does not form a connected sugar arm")
    transform = _donor_frame(df).T @ _donor_frame(d)
    transferred = [d["O3'"] + (rf[n] - df["O3'"]) @ transform for n in (*ARM, *FLANK)]
    placed = np.array([d["C3'"], d["O3'"], *transferred])
    goals = np.array([r[n] for n in FLANK])
    points, torsions, iterations = _torsion_fit(placed, goals)
    proposed = dict(zip(ARM, points[2:5]))
    proposed.update(carry_named_oxygens({**r, "O3'": d["O3'"]}, {**proposed, "O3'": d["O3'"]}))
    payload = _replace_arm(host_bytes, phosphate, proposed)
    final_d, final_r, rebuilt = _coordinates(payload, donor=o3, phosphate=phosphate, image=o3_image,
                                             model_number=None, host=True)
    after = _geometry(final_d, final_r)
    if (host["oxygen_order_sign"] != rebuilt["oxygen_order_sign"]
            or not _hand(_volume(r, *c4_hand), _volume(final_r, *c4_hand))):
        raise ValueError("The candidate would reverse or flatten the phosphate or receiving sugar")
    if not 1.2 <= after["C5_C4_A"] <= _CC_MAX:
        raise ValueError("The reference arm cannot reach the receiving C4′ within the construction range")
    rms = float(np.sqrt(np.mean(np.sum((points[5:] - goals)**2, axis=1))))
    report = dict(
        schema_version=1, status="CONSTRUCTION_SEED_FOR_LOCAL_FIT",
        model=dict(host, anchor="model_directory", path=model.name),
        reference=dict(ref, anchor="reference_directory", path=reference.name),
        mobile_atom_names=list(MOBILE), changed_atom_count=sum(not np.array_equal(r[n], final_r[n]) for n in MOBILE),
        retained_oxygen_order="SAME", receiving_frame_rms_A=rms,
        torsions_deg=np.degrees(torsions).tolist(), iterations=iterations,
        measured_reference=measured, before=before, after=after,
        seed=dict(anchor="output_directory", path="seed.pdb", sha256=sha256(payload).hexdigest()),
        local_fit="NOT_RUN", diffraction="NOT_RUN", checkpoint_selected=False,
    )
    if model.read_bytes() != host_bytes or reference.read_bytes() != ref_bytes:
        raise ValueError("Input coordinates changed during reference construction")
    output.mkdir(exist_ok=False)
    with (output/'seed.pdb').open('xb') as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    return write_record(output / "construction.json", report)
