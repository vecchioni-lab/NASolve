"""Synthetic, complete canonical inventories; no private research coordinates."""
from copy import deepcopy
from hashlib import sha256
import math
import subprocess
import sys

import pytest

from .helpers import pdb_record


def _model(*, shift=False, omit=(), chains=("A", "B"), image=None):
    # Deliberately artificial coordinates test transport, not native chemistry.
    from nasolve.junction_population_reference import _BACKBONE, _BASE_ATOMS
    header = "CRYST1   60.000   60.000   80.000  90.00  90.00  90.00 P 1           1\n"
    lines = [header, "REMARK synthetic paired-window arithmetic control\n"]
    serial = 0
    for j in range(4):
        for side, (chain, code, number) in enumerate(((chains[0], "DC", j + 1), (chains[1], "DG", 4 - j))):
            names = sorted(_BACKBONE | set(_BASE_ATOMS[code[-1]].split()))
            for i, name in enumerate(names):
                if (chain, number, name) in omit:
                    continue
                xyz = [10 + side * 8 + math.cos(i * .7), 10 + math.sin(i * .7), 10 + j * 3.3 + (i % 3) * .1]
                if shift and j == 3:
                    xyz[1] += 3.0
                if image is not None:
                    xyz = image(xyz)
                serial += 1
                lines.append(pdb_record("ATOM", serial, name, code, chain, number,
                                        x=xyz[0], y=xyz[1], z=xyz[2], element=name[0]))
    return ("".join(lines) + "END\n").encode()


def _packet(source=None, template=None):
    source = _model() if source is None else source
    template = _model() if template is None else template
    def ref(name, data):
        return {"anchor": "test", "path": name, "sha256": sha256(data).hexdigest()}
    pairs = [[["A", j + 1], ["B", 4 - j]] for j in range(4)]
    window = {
        "ordered_template_pairs": pairs,
        "mapping": [{"template_site": s, "source_site": s, "image": "x,y,z"} for p in pairs for s in p],
        "fixed_template_sites": pairs[0] + pairs[-1],
        "anchor_atoms": ["C1'", "O4'", "C2'"], "pivot_atom": "C1'",
    }
    common = {"source": ref("source.pdb", source), "template": ref("template.pdb", template),
              "windows": [window], "terminal_inventory": [], "protected_sites": [],
              "movement_screen": {"mode": "report_only"}}
    authority = {"schema_version": 1, "kind": "reviewed-paired-construction-input",
                 "strategy": "tapered-paired-template-v1", "routing_scope": "explicit-distinct-end-occurrences",
                 "cell": [60, 60, 80, 90, 90, 90], "space_group": "P 1",
                 "provenance": [ref("review.json", b"review")], **deepcopy(common)}
    request = {"schema_version": 1, "kind": "topostitch-paired-template-request",
               "strategy": "tapered-paired-template-v1", "authority": ref("authority.json", b"authority"), **deepcopy(common)}
    return source, template, request, authority


def _construct(packet):
    from nasolve.topostitch_paired_template import construct_paired_template
    return construct_paired_template(*packet)


def _agree(packet, key, value):
    packet[2][key] = deepcopy(value)
    packet[3][key] = deepcopy(value)


def _xyz(data):
    return {(line[21:22].strip(), int(line[22:26]), line[12:16].strip()):
            tuple(float(line[i:i + 8]) for i in (30, 38, 46))
            for line in data.decode().splitlines() if line.startswith(("ATOM  ", "HETATM"))}


def test_identity_preserves_all_bytes_and_reports_review_only():
    packet = _packet()
    result, report = _construct(packet)
    assert result == packet[0]
    assert report["status"] == "PREPARED_REVIEW_REQUIRED"
    assert report["scientific_acceptance"] is False
    assert report["native_jobs"] == 0 and report["diffraction"] is False
    assert report["changed_atoms"] == 0
    assert report["output_sha256"] == sha256(result).hexdigest()
    assert set(map(tuple, report["mapped_write_atom_ids"])).isdisjoint(map(tuple, report["held_atom_ids"]))


def test_two_flank_motion_preserves_whole_pairs_and_outer_records():
    packet = _packet(source=_model(shift=True))
    candidate, report = _construct(packet)
    before, after, template = _xyz(packet[0]), _xyz(candidate), _xyz(packet[1])
    held = set(map(tuple, report["held_atom_ids"]))
    assert all(before[k] == after[k] for k in held)
    assert report["changed_atoms"] == report["mapped_write_atoms"] > 0
    assert report["windows"][0]["maximum_pair_distance_error_A"] < 1e-8
    for j in (1, 2):
        keys = [k for k in template if k[:2] in (("A", j + 1), ("B", 4 - j))]
        for a, b in zip(keys, keys[1:]):
            assert math.dist(after[a], after[b]) == pytest.approx(math.dist(template[a], template[b]), abs=.002)
    assert report["max_source_displacement_A"] == pytest.approx(2.0)


def test_physical_held_vs_write_alias_refuses_even_with_matching_authority():
    packet = _packet()
    windows = deepcopy(packet[2]["windows"])
    windows[0]["mapping"][0]["source_site"] = ["A", 2]
    _agree(packet, "windows", windows)
    with pytest.raises(ValueError, match="both held and writable"):
        _construct(packet)


def _change_coordinates(data, operation):
    lines = []
    for line in data.decode().splitlines(keepends=True):
        if line.startswith(("ATOM  ", "HETATM")):
            key = line[21:22].strip(), int(line[22:26]), line[12:16].strip()
            point = tuple(float(line[i:i + 8]) for i in (30, 38, 46))
            line = line[:30] + "".join(f"{value:8.3f}" for value in operation(key, point)) + line[54:]
        lines.append(line)
    return "".join(lines).encode()


def test_screw_image_and_lattice_translation_roundtrip_whole_partner():
    template = _model()
    source = _change_coordinates(template, lambda key, p: (-p[0], p[1] - 90, -p[2]) if key[0] == "B" else p)
    source = source[:55] + b"P 1 21 1   " + source[66:]
    packet = _packet(source, template)
    packet[3]["space_group"] = "P 1 21 1"
    windows = deepcopy(packet[2]["windows"])
    for row in windows[0]["mapping"]:
        if row["source_site"][0] == "B":
            row["image"] = "-x,y+3/2,-z"
    _agree(packet, "windows", windows)
    candidate, report = _construct(packet)
    assert candidate == source
    assert report["changed_atoms"] == 0
    assert max(report["windows"][0]["flank_RMS_A"]) < 1e-12


def test_pair_order_and_arbitrary_chain_labels_do_not_become_residue_weights():
    packet = _packet(source=_model(shift=True))
    expected, _ = _construct(packet)
    windows = deepcopy(packet[2]["windows"])
    windows[0]["ordered_template_pairs"].reverse()
    _agree(packet, "windows", windows)
    assert _construct(packet)[0] == expected
    translation = {"A": "Z", "B": "2"}
    def rename(data):
        return "".join(line[:21] + translation[line[21]] + line[22:]
                       if line.startswith(("ATOM  ", "HETATM")) else line
                       for line in data.decode().splitlines(keepends=True)).encode()
    renamed = _packet(rename(packet[0]), rename(packet[1]))
    windows = deepcopy(packet[2]["windows"])
    for window in windows:
        for pair in window["ordered_template_pairs"]:
            for site in pair:
                site[0] = translation.get(site[0], site[0])
        for site in window["fixed_template_sites"]:
            site[0] = translation.get(site[0], site[0])
        for row in window["mapping"]:
            for field in ("source_site", "template_site"):
                row[field][0] = translation.get(row[field][0], row[field][0])
    _agree(renamed, "windows", windows)
    assert _construct(renamed)[0] == rename(expected)


def test_actual_OH_removes_only_explicit_template_phosphate_and_preserves_real_held_P():
    phosphates = {"P", "OP1", "OP2"}
    source = _model(omit=[("A", 2, atom) for atom in phosphates])
    template = _model(omit=[("A", 1, atom) for atom in phosphates])
    packet = _packet(source, template)
    _agree(packet, "terminal_inventory", [{"site": ["A", 2], "five_prime": "OH"},
                                           {"site": ["A", 1], "five_prime": "phosphate"}])
    candidate, report = _construct(packet)
    assert candidate == source
    assert {row["source_atom"][2] for row in report["removed_temporary_atoms"]} == phosphates
    assert all(("A", 1, atom) in _xyz(candidate) for atom in phosphates)
    _agree(packet, "terminal_inventory", [{"site": ["A", 2], "five_prime": "phosphate"}])
    with pytest.raises(ValueError, match="Terminal chemistry"):
        _construct(packet)


def test_real_inner_phosphate_cannot_be_stripped_by_a_template_terminus():
    template = _model(omit=[("A", 2, atom) for atom in ("P", "OP1", "OP2")])
    with pytest.raises(ValueError, match="Template lacks real source atoms"):
        _construct(_packet(template=template))


def test_undeclared_OH_and_protected_writes_refuse():
    source = _model(omit=[("A", 2, atom) for atom in ("P", "OP1", "OP2")])
    with pytest.raises(ValueError, match="5primeOH authority"):
        _construct(_packet(source=source))
    packet = _packet()
    _agree(packet, "protected_sites", [["A", 2]])
    with pytest.raises(ValueError, match="Protected site would move"):
        _construct(packet)


@pytest.mark.parametrize("mode", ["duplicate_windows", "cross_window_alias", "within_window_inner_alias"])
def test_conflicting_occurrence_maps_refuse(mode):
    packet = _packet()
    windows = deepcopy(packet[2]["windows"])
    if mode == "within_window_inner_alias":
        windows[0]["mapping"][4]["source_site"] = ["A", 2]
        error = "Repeated physical residue"
    else:
        windows.append(deepcopy(windows[0]))
        error = "Conflicting simultaneous physical writes"
        if mode == "cross_window_alias":
            windows[1]["mapping"][0]["source_site"] = ["A", 2]
            error = "both held and writable"
    _agree(packet, "windows", windows)
    with pytest.raises(ValueError, match=error):
        _construct(packet)


@pytest.mark.parametrize("operator", ["-x,y,z", "x+1/2,y,z", "2*x,y,z", "not-an-operation"])
def test_invalid_or_nonmember_images_refuse(operator):
    packet = _packet()
    windows = deepcopy(packet[2]["windows"])
    windows[0]["mapping"][0]["image"] = operator
    _agree(packet, "windows", windows)
    with pytest.raises(ValueError):
        _construct(packet)


def test_changed_review_image_and_source_bytes_are_not_new_authority():
    packet = _packet()
    packet[2]["windows"][0]["mapping"][0]["image"] = "x+1,y,z"
    with pytest.raises(ValueError, match="Request differs from reviewed windows"):
        _construct(packet)
    packet = _packet()
    with pytest.raises(ValueError, match="Source checksum mismatch"):
        _construct((packet[0] + b"REMARK changed\n", *packet[1:]))
    with pytest.raises(ValueError, match="Template checksum mismatch"):
        _construct((packet[0], packet[1] + b"REMARK changed\n", *packet[2:]))


@pytest.mark.parametrize("field,value", [("schema_version", 2), ("schema_version", True),
                                        ("strategy", "other"), ("kind", "other"), ("unknown", 1)])
def test_unknown_request_contract_refuses(field, value):
    packet = _packet()
    packet[2][field] = value
    with pytest.raises(ValueError):
        _construct(packet)


@pytest.mark.parametrize("field,value", [("routing_scope", "self-image"), ("schema_version", 0),
                                        ("strategy", "other"), ("unknown", 1)])
def test_unknown_authority_contract_refuses(field, value):
    packet = _packet()
    packet[3][field] = value
    with pytest.raises(ValueError):
        _construct(packet)


@pytest.mark.parametrize("cap", [0, -1, True, "2", float("inf"), float("nan")])
def test_cap_is_explicit_positive_finite_and_typed(cap):
    packet = _packet()
    _agree(packet, "movement_screen", {"mode": "original_source_cap", "cap_A": cap})
    with pytest.raises(ValueError):
        _construct(packet)


def test_source_cap_is_separate_from_arithmetic_guard():
    packet = _packet(source=_model(shift=True))
    _, report = _construct(packet)
    assert report["windows"][0]["arithmetic_guard_A"] > 10
    _agree(packet, "movement_screen", {"mode": "original_source_cap", "cap_A": 1.99})
    with pytest.raises(ValueError, match="Original-source construction cap exceeded"):
        _construct(packet)
    _agree(packet, "movement_screen", {"mode": "original_source_cap", "cap_A": 2.0})
    assert _construct(packet)[1]["max_source_displacement_A"] == 2.0


def test_movement_reason_preserves_original_allowance_provenance_verbatim():
    packet = _packet()
    screen = {"mode": "report_only", "reason": "No construction cap was declared.\nA later native envelope is separate."}
    _agree(packet, "movement_screen", screen)
    assert _construct(packet)[1]["movement_screen"] == screen
    for value in (None, 2, "", "  "):
        _agree(packet, "movement_screen", {"mode": "report_only", "reason": value})
        with pytest.raises(ValueError, match="reason must be a nonempty string"):
            _construct(packet)


@pytest.mark.parametrize("edit", ["altloc", "icode", "incomplete", "modified", "element", "occupancy", "nan", "duplicate", "short", "anisou", "sigatm"])
def test_unsupported_or_malformed_model_refuses(edit):
    lines = _model().decode().splitlines(keepends=True)
    i = next(i for i, line in enumerate(lines) if line.startswith("ATOM"))
    line = lines[i]
    if edit == "altloc":
        lines[i] = line[:16] + "A" + line[17:]
    elif edit == "icode":
        lines[i] = line[:26] + "A" + line[27:]
    elif edit == "incomplete":
        del lines[i]
    elif edit == "modified":
        lines = [l[:17] + "5MC" + l[20:] if l.startswith("ATOM") and l[21:26] == line[21:26] else l for l in lines]
    elif edit == "element":
        lines[i] = line[:76] + " N" + line[78:]
    elif edit == "occupancy":
        lines[i] = line[:54] + "  0.00" + line[60:]
    elif edit == "nan":
        lines[i] = line[:30] + "     nan" + line[38:]
    elif edit == "duplicate":
        lines.insert(i, line)
    elif edit == "short":
        lines[i] = line[:45] + "\n"
    else:
        lines.insert(i + 1, edit.upper().ljust(6) + line[6:])
    with pytest.raises(ValueError):
        _construct(_packet(source="".join(lines).encode()))


def test_target_component_mismatch_and_noncomplementary_pair_refuse():
    # Build complete G inventory so the negative reaches the chemical mapping.
    source = _model(chains=("B", "A"))
    with pytest.raises(ValueError, match="chemical identity mismatch"):
        _construct(_packet(source=source))
    packet = _packet()
    windows = deepcopy(packet[2]["windows"])
    windows[0]["ordered_template_pairs"][0][1], windows[0]["ordered_template_pairs"][1][0] = (
        windows[0]["ordered_template_pairs"][1][0], windows[0]["ordered_template_pairs"][0][1])
    _agree(packet, "windows", windows)
    with pytest.raises(ValueError, match="noncanonical template pair"):
        _construct(packet)


def test_degenerate_flank_and_exact_half_turn_refuse():
    source = _change_coordinates(_model(), lambda key, p: (0, 0, 0) if key[:2] in (("A", 1), ("B", 4)) else p)
    with pytest.raises(ValueError, match="Degenerate flank frame"):
        _construct(_packet(source=source))
    source = _change_coordinates(_model(), lambda key, p: (-p[0], -p[1], p[2]) if key[:2] in (("A", 4), ("B", 1)) else p)
    with pytest.raises(ValueError, match="Half-turn"):
        _construct(_packet(source=source))


def test_pdb_coordinate_overflow_is_not_truncated_or_relabelled():
    template = _change_coordinates(_model(), lambda key, p: (p[0] + (9 if key[:2] in (("A", 2), ("B", 3)) else 0), p[1], p[2]))
    # Both real flanks fit under the field limit but the template's interior
    # protrudes beyond it after the common placement. No cap may hide this.
    source = _change_coordinates(_model(), lambda key, p: (p[0] + 9976, p[1], p[2]))
    with pytest.raises(ValueError, match="overflow PDB fields"):
        _construct(_packet(source, template))


def test_original_line_endings_and_missing_final_newline_are_preserved():
    source = _model().replace(b"\n", b"\r\n").removesuffix(b"\r\n")
    assert _construct(_packet(source=source))[0] == source


def test_exact_noop_keeps_signed_zero_coordinate_spelling():
    source = _change_coordinates(_model(), lambda key, p: (p[0] - 11, p[1], p[2]))
    source = source.replace(b"   0.000", b"  -0.000")
    assert _construct(_packet(source, source))[0] == source


def test_numerical_dependencies_are_lazy_and_missing_extra_is_explicit():
    code = """
import builtins
original_import = builtins.__import__
def guarded(name, *args, **kwargs):
    if name.split('.')[0] in {'numpy', 'scipy', 'gemmi'}:
        raise ImportError('deliberately unavailable optional library')
    return original_import(name, *args, **kwargs)
builtins.__import__ = guarded
from nasolve.topostitch_paired_template import construct_paired_template
builtins.__import__ = original_import
from tests.test_topostitch_paired_template import _packet
packet = _packet()
builtins.__import__ = guarded
try:
    construct_paired_template(*packet)
except RuntimeError as error:
    assert 'topology-fit' in str(error)
else:
    raise AssertionError('optional-dependency refusal was absent')
"""
    result = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
