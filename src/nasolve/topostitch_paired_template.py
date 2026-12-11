"""Pure preparation of explicitly reviewed canonical paired windows.

The arithmetic is the qualified W525 two-flank construction. A candidate is
neither a chemical acceptance nor a native execution request. Partner choice,
directed chemistry, covariance and scientific bounds remain caller authority.
Only complete, isotropic canonical DNA PDB inventories are supported here.
Optional topology-fit libraries are imported only when construction is called.
"""
from __future__ import annotations

from hashlib import sha256
import json
import math
from pathlib import PurePosixPath
import re

from .topostitch_coordinates import ResidueSite, _read_atoms, _residue
from .topostitch_transport import CoordinateMask, TaperedMotion, crystallographic_image

STRATEGY = "tapered-paired-template-v1"
KIND = "topostitch-paired-template-request"
AUTHORITY_KIND = "reviewed-paired-construction-input"
_COMMON = {"source", "template", "windows", "terminal_inventory", "protected_sites", "movement_screen"}
_PHOSPHATE = {"P", "OP1", "OP2"}


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(value, fields, label):
    _need(isinstance(value, dict) and set(value) == set(fields), f"Unsupported or missing {label} fields")


def _reference(value):
    _fields(value, {"anchor", "path", "sha256"}, "reference")
    _need(isinstance(value["anchor"], str) and bool(value["anchor"].strip()), "Require a declared reference anchor")
    path = value["path"]
    _need(isinstance(path, str) and bool(path) and "\\" not in path and "\x00" not in path,
          "Require a relative anchored path")
    parsed = PurePosixPath(path)
    _need(not parsed.is_absolute() and ".." not in parsed.parts and ":" not in path,
          "Reference path escapes its declared anchor")
    _need(isinstance(value["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None,
          "Require a lowercase SHA-256 reference")


def _site(value):
    _need(isinstance(value, list) and len(value) == 2, "Require [chain, residue_number] site")
    site = ResidueSite(value[0], value[1])
    return site.chain, site.residue_number


def _sites(value, label):
    _need(isinstance(value, list), f"Require explicit {label} sites")
    result = [_site(row) for row in value]
    _need(len(set(result)) == len(result), f"Duplicate {label} site")
    return result


def _atom_name(value):
    _need(isinstance(value, str) and re.fullmatch(r"[A-Z0-9']{1,4}", value) is not None,
          "Require an explicit canonical atom name")
    return value


def _contracts(request, authority):
    # Detach from caller mutations and reject non-JSON/NaN values before work.
    try:
        request, authority = json.loads(json.dumps([request, authority], allow_nan=False))
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("Require finite JSON request and authority objects") from exc
    _fields(request, _COMMON | {"schema_version", "kind", "strategy", "authority"}, "request")
    _fields(authority, _COMMON | {"schema_version", "kind", "strategy", "routing_scope", "cell", "space_group", "provenance"}, "authority")
    for value, kind in ((request, KIND), (authority, AUTHORITY_KIND)):
        _need(type(value["schema_version"]) is int and value["schema_version"] == 1,
              "Unsupported paired-template schema")
        _need(value["kind"] == kind and value["strategy"] == STRATEGY,
              "Unsupported paired-template kind or strategy")
    _reference(request["authority"])
    for key in sorted(_COMMON):
        _need(request[key] == authority[key], "Request differs from reviewed " + key)
    _need(authority["routing_scope"] == "explicit-distinct-end-occurrences",
          "Self-image incidence is not qualified")
    for key in ("source", "template"):
        _reference(request[key])
    _need(isinstance(authority["provenance"], list) and bool(authority["provenance"]),
          "Require reviewed source provenance")
    for ref in authority["provenance"]:
        _reference(ref)
    screen = request["movement_screen"]
    _need(isinstance(screen, dict), "Require an explicit movement screen")
    mode = screen.get("mode")
    _need(mode in ("report_only", "original_source_cap"), "Unsupported movement screening")
    screen_fields = {"mode"} if mode == "report_only" else {"mode", "cap_A"}
    if "reason" in screen:
        screen_fields.add("reason")
        _need(isinstance(screen["reason"], str) and bool(screen["reason"].strip()),
              "Movement-screen reason must be a nonempty string")
    _fields(screen, screen_fields, "movement screen")
    if mode == "original_source_cap":
        cap = screen["cap_A"]
        _need(type(cap) in (int, float) and math.isfinite(cap) and cap > 0,
              "Require a finite positive original-source cap")
    return request, authority


def _model(data, np):
    """Reuse the coordinate/identity reader; add a strict writable PDB envelope."""
    from .junction_population_reference import _BACKBONE, _BASE_ATOMS

    _need(isinstance(data, bytes), "Require exact PDB bytes")
    parsed = _read_atoms(data)
    lines = data.decode("ascii").splitlines(keepends=True)
    _need(all(line[:6] in ("ATOM  ", "HETATM") for line in lines
              if line[:6].strip() in ("ATOM", "HETATM")), "Malformed PDB atom record prefix")
    # Transport of ADPs/uncertainties needs a separately qualified receiver.
    _need(not any(line[:6] in {"ANISOU", "SIGATM", "SIGUIJ"} for line in lines),
          "Anisotropic or uncertainty records are not qualified for this construction")
    components, inventories = {}, {}
    for site in parsed:
        _need(not site.insertion_code, "Insertion codes are unsupported")
        base, xyz = _residue(parsed, site)
        key = (site.chain, site.residue_number)
        component = "D" + base
        required = (_BACKBONE - _PHOSPHATE) | set(_BASE_ATOMS[base].split())
        names = set(xyz)
        _need(names in (required, required | _PHOSPHATE),
              f"Incomplete or unsupported canonical atom inventory at {key}")
        components[key], inventories[key] = component, names
    coordinates = {}
    for line in lines:
        if line[:6] not in ("ATOM  ", "HETATM"):
            continue
        name = line[12:16].strip()
        _need("*" not in name and not line[16:17].strip() and not line[26:27].strip(),
              "Alternate conformers, insertion codes or atom aliases are unsupported")
        key = (line[21:22].strip(), int(line[22:26]), name)
        try:
            occ, b = float(line[54:60]), float(line[60:66])
        except ValueError as exc:
            raise ValueError("Require explicit isotropic occupancy and B values") from exc
        _need(math.isfinite(occ) and 0 < occ <= 1 and math.isfinite(b) and b >= 0,
              "Require finite positive occupancy and nonnegative isotropic B")
        _need(line[76:78].strip() == name[0], "Element differs from canonical atom identity")
        _need(not line[78:80].strip(), "Charged atom records are unsupported")
        _need(key not in coordinates, "Duplicate atom identity")
        point = np.array([float(line[i:i + 8]) for i in (30, 38, 46)])
        _need(all(len(f"{value:8.3f}") == 8 for value in point), "Source coordinates overflow PDB fields")
        coordinates[key] = point
    return lines, coordinates, components, inventories


def _windows(request, components, template_components, source_inventory, template_inventory, ends, protected):
    values = request["windows"]
    _need(isinstance(values, list) and bool(values), "No explicit windows")
    result, fixed_physical, inner_physical = [], set(), set()
    for window in values:
        _fields(window, {"ordered_template_pairs", "mapping", "fixed_template_sites", "anchor_atoms", "pivot_atom"}, "window")
        pairs = window["ordered_template_pairs"]
        _need(isinstance(pairs, list) and len(pairs) >= 3, "Need ordered complete paired flanks and interior")
        _need(all(isinstance(pair, list) and len(pair) == 2 for pair in pairs), "Require two sites per pair")
        pairs = [[_site(site) for site in pair] for pair in pairs]
        sites = [site for pair in pairs for site in pair]
        _need(len(sites) == len(set(sites)) and set(sites) == set(template_components),
              "Template sites must occur in one complete pair")
        _need(all((template_components[a], template_components[b]) in
                  {("DA", "DT"), ("DT", "DA"), ("DG", "DC"), ("DC", "DG")} for a, b in pairs),
              "Unsupported noncanonical template pair")
        fixed = set(_sites(window["fixed_template_sites"], "fixed template"))
        outer = set(pairs[0] + pairs[-1])
        _need(fixed == outer, "Only exact paired outer flanks qualified")
        _need(isinstance(window["anchor_atoms"], list) and bool(window["anchor_atoms"]), "Require explicit flank anchors")
        anchors = [_atom_name(atom) for atom in window["anchor_atoms"]]
        _need(len(anchors) == len(set(anchors)), "Duplicate flank anchor")
        pivot = _atom_name(window["pivot_atom"])
        rows = window["mapping"]
        _need(isinstance(rows, list), "Require an explicit physical map")
        mapping = {}
        for row in rows:
            _fields(row, {"template_site", "source_site", "image"}, "mapping")
            site, dest = _site(row["template_site"]), _site(row["source_site"])
            _need(site not in mapping, "Ambiguous physical map")
            _need(isinstance(row["image"], str) and bool(row["image"]), "Require explicit image operator")
            mapping[site] = (dest, row["image"])
            (fixed_physical if site in outer else inner_physical).add(dest)
        _need(set(mapping) == set(sites), "Incomplete physical map")
        for site, (dest, _) in mapping.items():
            _need(dest in components and components[dest] == template_components[site],
                  "Target/template chemical identity mismatch")
            present, expected = source_inventory[dest], template_inventory[site]
            if not (present & _PHOSPHATE):
                _need(dest in ends and ends[dest] == "OH", "Missing explicit actual 5primeOH authority")
            if site in outer:
                continue  # Preserve real held phosphates missing at template termini.
            _need(dest not in protected, "Protected site would move")
            _need(present <= expected, "Template lacks real source atoms")
            missing = expected - present
            _need(not missing or (missing == _PHOSPHATE and ends.get(dest) == "OH"),
                  "Undeclared temporary atom removal")
        result.append((pairs, outer, mapping, anchors, pivot))
    # The W525 regression: a matching authority cannot excuse an internally
    # contradictory held/write assignment, within or between windows.
    _need(not fixed_physical & inner_physical, "Physical site is both held and writable across paired windows")
    for _, _, mapping, _, _ in result:
        _need(len({dest for dest, _ in mapping.values()}) == len(mapping),
              "Repeated physical residue/self-image incidence is not qualified")
    return result


def construct_paired_template(source_bytes: bytes, template_bytes: bytes, request: dict, authority: dict):
    """Return ``(candidate_bytes, report)`` without I/O, jobs or acceptance.

    The outer persistence owner resolves and authenticates referenced authority
    and provenance files. This function additionally verifies exact source and
    template byte hashes, scientific-field agreement and internal semantics.
    Invalid/unsupported input raises ValueError; missing optional libraries
    raise RuntimeError. The caller must retain a refusal without adopting it.
    """
    request, authority = _contracts(request, authority)
    for role, data in (("source", source_bytes), ("template", template_bytes)):
        _need(isinstance(data, bytes) and sha256(data).hexdigest() == request[role]["sha256"],
              role.capitalize() + " checksum mismatch")
    try:
        import numpy as np
        from scipy.spatial.transform import Rotation
    except ImportError as exc:
        raise RuntimeError("Paired-template preparation requires NASolve[topology-fit]") from exc
    from .topostitch_periodic import crystal_from_pdb_bytes

    lines, src, components, source_inventory = _model(source_bytes, np)
    _, tpl, tc, template_inventory = _model(template_bytes, np)
    gemmi, cell, group = crystal_from_pdb_bytes(source_bytes)
    _need(list(cell.parameters) == authority["cell"] and group == authority["space_group"],
          "Source frame differs from review")
    # Validate the review metric/types even when numeric equality would accept bool.
    crystallographic_image(authority["cell"], authority["space_group"], "x,y,z")
    frac, orth = np.array(cell.frac.mat), np.array(cell.orth.mat)

    def image(text):
        crystallographic_image(authority["cell"], authority["space_group"], text)
        return gemmi.Op(text)

    def transform(point, operation):
        # Preserve W525's arithmetic order/rounding after the shared image
        # owner has checked proper rotation, cell metric and group membership.
        return orth @ np.array(operation.apply_to_xyz((frac @ point).tolist()))

    ends = {}
    _need(isinstance(request["terminal_inventory"], list), "Require explicit terminal inventory")
    for row in request["terminal_inventory"]:
        _fields(row, {"site", "five_prime"}, "terminal inventory")
        site = _site(row["site"])
        _need(site not in ends, "Duplicate terminal identity")
        _need(site in components and row["five_prime"] in ("OH", "phosphate"), "Unsupported or missing terminal site")
        ends[site] = row["five_prime"]
        expected = set() if ends[site] == "OH" else _PHOSPHATE
        _need(source_inventory[site] & _PHOSPHATE == expected, "Terminal chemistry/atom inventory conflict")
    protected = set(_sites(request["protected_sites"], "protected"))
    _need(protected <= set(components), "Missing protected source site")
    windows = _windows(request, components, tc, source_inventory, template_inventory, ends, protected)
    candidate = {key: value.copy() for key, value in src.items()}
    writes, removed, measurements = set(), [], []

    for wi, (pairs, outer, raw_mapping, anchors, pivot) in enumerate(windows):
        mapping = {site: (dest, image(op)) for site, (dest, op) in raw_mapping.items()}

        def gather(key):
            dest, op = mapping[key[:2]]
            return transform(src[(*dest, key[2])], op)

        def fit(pair):
            keys = [(*site, atom) for site in pair for atom in anchors]
            _need(len(keys) >= 3 and all(key in tpl and (*mapping[key[:2]][0], key[2]) in src for key in keys),
                  "Missing flank anchor")
            a, b = np.array([tpl[key] for key in keys]), np.array([gather(key) for key in keys])
            _need(np.linalg.matrix_rank(a - a.mean(0), tol=1e-8) >= 2 and
                  np.linalg.matrix_rank(b - b.mean(0), tol=1e-8) >= 2, "Degenerate flank frame")
            u, _, vt = np.linalg.svd((a - a.mean(0)).T @ (b - b.mean(0)))
            r = u @ np.diag([1, 1, np.linalg.det(u @ vt)]) @ vt
            t = b.mean(0) - a.mean(0) @ r
            return r, t, float(np.sqrt(np.mean(np.sum((a @ r + t - b) ** 2, axis=1))))

        _need(all((*site, pivot) in tpl for pair in (pairs[0], pairs[-1]) for site in pair), "Missing pivot atom")
        r0, t0, f0 = fit(pairs[0])
        r1, t1, f1 = fit(pairs[-1])
        q = r0.T @ r1
        rv = Rotation.from_matrix(q.T).as_rotvec()
        _need(abs(np.linalg.norm(rv) - math.pi) > 1e-8, "Half-turn interpolation branch ambiguous")
        centre = sum(tpl[(*site, pivot)] for site in pairs[0]) / 2 @ r0 + t0
        delta = centre @ q + (t1 - t0 @ q) - centre
        order = {site: j for j, pair in enumerate(pairs) for site in pair}
        keys = list(tpl)
        weights = tuple(order[key[:2]] / (len(pairs) - 1) for key in keys)
        ref = np.array([tpl[key] @ r0 + t0 for key in keys])
        span = np.linalg.norm(sum(tpl[(*site, pivot)] for site in pairs[-1]) / 2 -
                              sum(tpl[(*site, pivot)] for site in pairs[0]) / 2)
        _need(math.isfinite(float(span)) and span > 0, "Zero or nonfinite template span")
        mask = CoordinateMask(tuple(tuple(map(float, point)) for point in ref),
                              tuple(i for i, weight in enumerate(weights) if weight > 0), float(2 * span))
        motion = TaperedMotion(mask, tuple(map(float, centre)), weights, request["template"]["sha256"])
        params = tuple(map(float, rv * 180 / np.pi)) + tuple(map(float, delta))
        placed = dict(zip(keys, np.array(mask.expand(motion.displacements(params)))))
        pair_error = 0.0
        for pair in pairs:
            pair_keys = [key for key in keys if key[:2] in pair]
            a = np.array([tpl[key] for key in pair_keys])
            b = np.array([placed[key] for key in pair_keys])
            pair_error = max(pair_error, float(np.max(abs(np.linalg.norm(a[:, None] - a, axis=2) -
                                                         np.linalg.norm(b[:, None] - b, axis=2)))))
        _need(pair_error < 1e-8, "Complete pair lost rigidity")
        for key in keys:
            if key[:2] in outer:
                continue
            site, op = mapping[key[:2]]
            dest = (*site, key[2])
            if dest not in src:
                removed.append({"window": wi, "template_atom": list(key), "source_atom": list(dest),
                                "chemistry": "explicit actual5primeOH"})
                continue
            _need(dest not in writes, "Conflicting simultaneous physical writes")
            writes.add(dest)
            candidate[dest] = transform(placed[key], op.inverse())
        measurements.append({"window": wi, "pairs": len(pairs), "flank_RMS_A": [f0, f1],
                             "parameters": list(params), "maximum_pair_distance_error_A": pair_error,
                             "template_span_A": float(span), "arithmetic_guard_A": float(2 * span)})

    output, written = [], {}
    for line in lines:
        if line[:6] in ("ATOM  ", "HETATM"):
            key = (line[21:22].strip(), int(line[22:26]), line[12:16].strip())
            if key in writes:
                fields = [f"{value:8.3f}" for value in candidate[key]]
                _need(all(math.isfinite(float(value)) and len(value) == 8 for value in fields),
                      "Candidate coordinates overflow PDB fields")
                # Exact no-op retains original numeric spelling (including
                # signed zero), as well as B/Q and all noncoordinate fields.
                if not np.array_equal(np.array([float(value) for value in fields]), src[key]):
                    line = line[:30] + "".join(fields) + line[54:]
            written[key] = np.array([float(line[i:i + 8]) for i in (30, 38, 46)])
        output.append(line)
    payload = "".join(output).encode("ascii")
    _need(set(written) == set(src), "Changed real atom inventory")
    _need(all(np.array_equal(written[key], src[key]) for key in src.keys() - writes), "Changed held coordinates")
    _need(all(a[:30] + a[54:] == b[:30] + b[54:] for a, b in zip(lines, output)), "Changed noncoordinate records")
    maximum = max(float(np.linalg.norm(written[key] - src[key])) for key in src)
    screen = request["movement_screen"]
    if screen["mode"] == "original_source_cap":
        _need(maximum <= screen["cap_A"], "Original-source construction cap exceeded")
    report = {"status": "PREPARED_REVIEW_REQUIRED", "scientific_acceptance": False,
              "windows": measurements, "mapped_write_atoms": len(writes),
              "mapped_write_atom_ids": [list(key) for key in src if key in writes],
              "held_atom_ids": [list(key) for key in src if key not in writes],
              "changed_atoms": sum(not np.array_equal(written[key], src[key]) for key in src),
              "max_source_displacement_A": maximum, "movement_screen": screen,
              "removed_temporary_atoms": removed, "source_sha256": sha256(source_bytes).hexdigest(),
              "template_sha256": sha256(template_bytes).hexdigest(), "output_sha256": sha256(payload).hexdigest(),
              "native_jobs": 0, "diffraction": False,
              "limitations": ["Explicit reviewed partners/windows only; no automatic routing",
                              "Complete isotropic canonical DNA only; modified chemistry and self-image incidence unassessed",
                              "Pair rigidity measured before exact outer restoration and PDB rounding; no backbone/stack equilibrium claim",
                              "Arithmetic guard is twice template span, not a physical movement allowance",
                              "Native graph, packing, recovery and diffraction remain unassessed; source chemistry/covariance authority is unchanged"]}
    return payload, report
