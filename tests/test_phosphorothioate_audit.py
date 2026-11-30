"""A source-bound sulfur site shares the ordinary phosphate and flank checks."""
from hashlib import sha256
from math import dist, sqrt

import pytest

from nasolve.phosphate import PhosphateError, audit_phosphates, sanitize_phosphates
from .test_cif_phosphorothioate_sites import CODE, case
from .test_phosphate import atom as pdb_atom, phosphate


def xyz(line):
    return tuple(float(line[i:i + 8]) for i in (30, 38, 46))


def moved(line, point):
    return line[:30] + "".join(f"{v:8.3f}" for v in point) + line[54:]


def find(lines, number, name):
    return next(i for i, line in enumerate(lines) if line.startswith(("ATOM  ", "HETATM"))
                and line[21] == "D" and int(line[22:26]) == number and line[12:16].strip() == name)


def model_case(tmp_path, leave="OP3", sulfur="S2P"):
    args, opts = case(tmp_path, leave=leave, sulfur=sulfur)
    source, reference, model, _ = args
    lines = model.read_text().splitlines()[:-1]
    # The synthetic dictionary uses an ordinary guanosine coordinate arm. Put
    # the sulfur on that ray at the independently supplied numerical P–S target.
    center = xyz(lines[find(lines, 4, "P")])
    s = find(lines, 4, sulfur)
    ray = xyz(lines[s])
    lines[s] = moved(lines[s], [v + 1.949*(a-v)/dist(center, ray) for v, a in zip(center, ray)])
    # Complete the neighbouring oxygen phosphate as a tetrahedron around its
    # existing incoming O3', which is along the negative x direction.
    p5 = xyz(lines[find(lines, 5, "P")])
    rays = [(1/3, sqrt(8/9), 0), (1/3, -sqrt(2/9), sqrt(2/3)), (1/3, -sqrt(2/9), -sqrt(2/3))]
    for atom, direction in zip(("OP1", "OP2", "O5'"), rays):
        i = find(lines, 5, atom)
        lines[i] = moved(lines[i], [c + 1.5*v for c, v in zip(p5, direction)])
    o5 = lines[find(lines, 5, "O5'")]
    lines.append(moved(o5[:6] + "  999" + o5[11:12] + " C5'" + o5[16:76] + " C",
                       [c + 2.8*v for c, v in zip(p5, rays[-1])]))
    # Each ordinary flank has the four backbone names used by the full-model
    # context reader. The extra 5' and 3' ends face away from the linked interior.
    for number, first, second, direction in [(3, "O5'", "C5'", -1), (5, "O3'", "C3'", 1)]:
        i = find(lines, number, "C3'" if number == 3 else "C5'")
        template = lines[i]
        origin = xyz(template)
        for serial, name, offset in ((990 + number, first, 7), (980 + number, second, 6)):
            other = template[:6] + f"{serial:5d}" + template[11:12] + f"{name:>4}" + template[16:76] + f"{name[0]:>2}"
            lines.insert(i + 1, moved(other, (origin[0] + direction*offset, *origin[1:])))
    terminal = [x.rstrip("\n") for x in phosphate(chain="A", number=1, residue="DC", terminal=True,
                                                  shift=30, start=100) if int(x[22:26]) == 1]
    model.write_text("\n".join([*lines, "TER", *terminal, "END", ""]))
    declarations = {CODE: dict(source=source, reference=reference, contexts=opts["contexts"],
                               hands=opts["hands"], links=opts["link_inputs"])}
    return model, declarations


def audit(model, declarations):
    return audit_phosphates(model, allow_op3_sites=("A:1",), inspect_sites=("A:1", "D:4", "D:5"),
                            phosphorothioates=declarations)


@pytest.mark.parametrize("leave,sulfur", [("OP3", "S2P"), ("OP2", "SP")])
def test_only_the_declared_sulfur_changes_its_audited_chemistry(tmp_path, leave, sulfur):
    model, declarations = model_case(tmp_path, leave, sulfur)
    raw = model.read_bytes()
    with pytest.raises(PhosphateError, match="D:4: expected one OP2"):
        audit_phosphates(model, allow_op3_sites=("A:1",), inspect_sites=("D:4",))
    baseline = audit_phosphates(model, allow_op3_sites=("A:1",), inspect_sites=("D:5",))
    report = audit(model, declarations)
    ordinary = [row for row in report["checked"] if row["site"] != "D:4"]
    assert ordinary == baseline["checked"] and report["retained"] == baseline["retained"]
    row, = [r for r in report["checked"] if r["site"] == "D:4"]
    assert (row["incoming_site"], row["outgoing_site"]) == ("D:3", "D:5")
    assert set(row["p_o_distances_angstrom"]) == {"D:3/O3'", "D:4/O5'", "D:4/OP1"}
    assert len(row["o_p_o_angles_degrees"]) == len(row["o_p_s_angles_degrees"]) == 3
    assert all(sulfur in key for key in row["o_p_s_angles_degrees"])
    assert row["p_s_distance_angstrom"] == pytest.approx(1.949, abs=.001)
    assert row["p_s_reference"]["target_angstrom"] == 1.949
    assert row["p_s_reference"]["sigma_angstrom"] == .02
    assert abs(row["p_s_reference"]["residual_sigma"]) < .05
    chemistry = row["chemistry"]
    assert chemistry["roles"]["leaving_oxygen"] == leave and chemistry["roles"]["sulfur"] == sulfur
    assert chemistry["source_sha256"] == sha256(declarations[CODE]["source"].read_bytes()).hexdigest()
    assert chemistry["reference_sha256"] == sha256(declarations[CODE]["reference"].read_bytes()).hexdigest()
    assert chemistry["phosphorus_hand"]["declared_hand"] == declarations[CODE]["hands"]["D:4"]
    assert chemistry["phosphorus_hand"]["ordered_neighbors"] == [["D:3", "O3'"], ["D:4", "OP1"], ["D:4", sulfur]]
    assert set(row["sugar_hands"]) == {"C1'", "C3'", "C4'"}
    for side, paths in zip(("incoming", "outgoing"), declarations[CODE]["links"], strict=True):
        for key, path in zip(("cif_sha256", "phil_sha256"), paths, strict=True):
            assert chemistry["links"][side][key] == sha256(path.read_bytes()).hexdigest()
    out = tmp_path / "sanitized.pdb"
    cleaned = sanitize_phosphates(model, out, allow_op3_sites=("A:1",), phosphorothioates=declarations)
    assert cleaned["checked"] == report["checked"]
    assert out.read_bytes() == model.read_bytes() == raw


def link(first, second, *, sym="1555"):
    line = list(" " * 80)
    line[:6] = "LINK  "
    line[12:27], line[42:57] = first[12:27], second[12:27]
    line[59:65], line[66:72] = "  1555", f"{sym:>6}"
    return "".join(line)


@pytest.mark.parametrize(("defect", "message"), [
    ("passthrough", "passthrough"), ("terminal", "terminal"), ("wrong_hand", "ordered hand"),
    ("flip", "chiral linkage"), ("protected_op3", "terminal phosphate is incomplete"),
    ("ordinary_op2", "A:1: expected one OP2"), ("missing_flank_oxygen", "partner phosphate"),
    ("undeclared", "every instance"), ("extra_role", "declaration"),
    ("foreign_conect", "CONECT"), ("foreign_link", "LINK"), ("symmetry", "symmetry LINK"),
    ("phantom_oxygen", "LINK"), ("false_component", "LINK"), ("alternate", "LINK"),
    ("duplicate_conect", "CONECT"), ("bad_serial", "CONECT"), ("stretched", "P.S"),
    ("wrong_reference", "internal component"), ("disconnected_target", "reference P.S target"),
    ("crossed_ter", "D:4|flank|boundary"),
    ("competing_incoming", "contact|incoming"), ("competing_outgoing", "contact|outgoing"),
    ("foreign_sulfur_bond", "CONECT"), ("absent_p_at_port", "LINK"), ("foreign_next_p", "CONECT"),
    ("intracomponent_ps_link", "LINK"), ("foreign_bystander_p", "CONECT"), ("unverified_linkr", "LINK"),
    ("extra_close_oxygen", "additional close"), ("extra_close_sulfur", "additional close"),
])
def test_dubious_source_contacts_or_records_stop_before_writing(tmp_path, defect, message):
    model, declaration = model_case(tmp_path)
    lines = model.read_text().splitlines()
    p, o, sulfur = (lines[find(lines, 4, n)] for n in ("P", "OP1", "S2P"))
    before, after = (lines[find(lines, idx, n)] for idx, n in ((3, "O3'"), (5, "P")))
    extra = {}
    spec = declaration[CODE]
    if defect == "passthrough":
        extra["passthrough_sites"] = ("D:4",)
    elif defect == "terminal":
        extra["allow_op3_sites"] = ("A:1", "D:4")
    elif defect == "wrong_hand":
        spec["hands"]["D:4"] = {"positive":"negative", "negative":"positive"}[spec["hands"]["D:4"]]
    elif defect == "flip":
        lines[lines.index(sulfur)], lines[lines.index(o)] = moved(sulfur, xyz(o)), moved(o, xyz(sulfur))
    elif defect == "protected_op3":
        lines.pop(next(i for i,l in enumerate(lines) if l[21:22] == "A" and l[12:16].strip() == "OP3"))
    elif defect == "ordinary_op2":
        lines.pop(next(i for i,l in enumerate(lines) if l[21:22] == "A" and l[12:16].strip() == "OP2"))
    elif defect == "missing_flank_oxygen":
        lines.pop(find(lines, 5, "OP2"))
    elif defect == "undeclared":
        lines.insert(-1, p[:21] + "B" + p[22:])
    elif defect == "extra_role":
        spec["roles"] = {"sulfur": "S2P"}
    elif defect == "foreign_conect":
        foreign = lines[find(lines, 4, "C3'")]
        lines.insert(-1, "CONECT" + foreign[6:11] + p[6:11])
    elif defect in ("foreign_sulfur_bond", "foreign_next_p"):
        foreign = lines[find(lines, 4, "C3'")]
        atom = sulfur if defect == "foreign_sulfur_bond" else after
        lines.insert(-1, "CONECT" + foreign[6:11] + atom[6:11])
    elif defect == "absent_p_at_port":
        lines.insert(-1, link(before, p[:22] + " 999" + p[26:]))
    elif defect == "foreign_bystander_p":
        terminal = next(l for l in lines if l[21:22] == "A" and l[12:16].strip() == "P")
        lines.insert(-1, "CONECT" + terminal[6:11] + lines[find(lines, 4, "C3'")][6:11])
    elif defect in ("extra_close_oxygen", "extra_close_sulfur"):
        atom, code = ("O", "HOH") if defect == "extra_close_oxygen" else ("S", "S")
        lines.insert(-1, pdb_atom(975, atom, code, "Z", 2, xyz(sulfur)).rstrip("\n"))
    elif defect == "unverified_linkr":
        lines.insert(-1, "LINKR " + link(p, o)[6:])
    elif defect == "intracomponent_ps_link":
        lines.insert(-1, link(p, sulfur))
    elif defect == "foreign_link":
        lines.insert(-1, link(p, lines[find(lines, 4, "C3'")]))
    elif defect == "symmetry":
        lines.insert(-1, link(o, p, sym="2555"))
    elif defect == "phantom_oxygen":
        lines.insert(-1, link(p, o[:12] + " OP2" + o[16:]))
    elif defect == "false_component":
        lines.insert(-1, link(p[:17] + "  U" + p[20:], before))
    elif defect == "alternate":
        lines.insert(-1, link(before[:16] + "A" + before[17:], p))
    elif defect == "duplicate_conect":
        lines.insert(-1, "CONECT" + p[6:11] + o[6:11] + o[6:11])
    elif defect == "bad_serial":
        lines.insert(-1, "CONECT" + p[6:11] + "12345")
    elif defect == "stretched":
        lines[lines.index(sulfur)] = moved(sulfur, [c + 1.3*(s-c) for c,s in zip(xyz(p),xyz(sulfur))])
    elif defect == "wrong_reference":
        spec["reference"] = spec["source"]
    elif defect == "disconnected_target":
        text = spec["reference"].read_text()
        assert text.count("1.949 ") == 1
        spec["reference"].write_text(text.replace("1.949 ", "4.000 "))
    elif defect == "crossed_ter":
        lines.insert(find(lines, 4, "P"), "TER")
    else:
        # A second contact across a different chain is invisible to the
        # ordinary same-segment search but conflicts with a checked sulfur flank.
        atom = before if defect == "competing_incoming" else after
        lines.insert(-1, atom[:6] + "  997" + atom[11:21] + "B" + atom[22:])
    model.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match=message):
        sanitize_phosphates(model, tmp_path / "held.pdb", phosphorothioates=declaration,
                            **{"allow_op3_sites": ("A:1",), **extra})
    assert not (tmp_path / "held.pdb").exists()


def test_corroborated_records_and_geometry_review_are_separate(tmp_path):
    model, declarations = model_case(tmp_path)
    lines = model.read_text().splitlines()
    p, sulfur, o3 = (lines[find(lines, 4, n)] for n in ("P", "S2P", "O3'"))
    next_p = lines[find(lines, 5, "P")]
    # A bond within the established CCTBX gross connectivity range can still
    # merit a Phenix-style geometry review against its particular dictionary.
    lines[lines.index(sulfur)] = moved(sulfur, [a + 1.07*(b-a) for a,b in zip(xyz(p), xyz(sulfur))])
    lines[-1:-1] = [link(lines[find(lines, 3, "O3'")], p), link(next_p, o3),
                    "CONECT" + p[6:11] + sulfur[6:11], "CONECT" + sulfur[6:11] + p[6:11]]
    model.write_text("\n".join(lines) + "\n")
    row = next(r for r in audit(model, declarations)["checked"] if r["site"] == "D:4")
    assert row["p_s_reference"]["geometry_review"] is True
    assert row["p_s_reference"]["residual_sigma"] > row["p_s_reference"]["geometry_outlier_cutoff_sigma"]
    assert row["p_s_distance_angstrom"] < row["p_s_reference"]["connectivity_max_angstrom"]


def test_cleanup_cannot_overwrite_the_authoritative_chemistry(tmp_path):
    model, declarations = model_case(tmp_path)
    source = declarations[CODE]["source"]
    raw = source.read_bytes()
    with pytest.raises(PhosphateError, match="separate from its chemical inputs"):
        sanitize_phosphates(model, source, allow_op3_sites=("A:1",), phosphorothioates=declarations)
    assert source.read_bytes() == raw


def test_reference_must_retain_both_declared_ports(tmp_path):
    model, declarations = model_case(tmp_path)
    lines = model.read_text().splitlines()
    original = tmp_path/"parent.pdb"
    i = find(lines, 5, "P")
    lines[i] = moved(lines[i], (80, 80, 80))
    original.write_text("\n".join(lines) + "\n")
    with pytest.raises(PhosphateError, match="Missing O3'-P contact"):
        audit_phosphates(model, reference_model=original, phosphorothioates=declarations, allow_op3_sites=("A:1",))


def test_legacy_newlines_and_explicit_mixed_model_bytes(tmp_path):
    model, declarations = model_case(tmp_path)
    lf = model.read_bytes()
    crlf = lf.replace(b"\n", b"\r\n")
    model.write_bytes(crlf)
    for name, options in (("default", {}), ("empty", {"phosphorothioates": {}})):
        output = tmp_path / (name + ".pdb")
        result = sanitize_phosphates(model, output, allow_op3_sites=("A:1",), **options)
        assert output.read_bytes() == lf
        assert result["input_sha256"] == sha256(crlf).hexdigest()
        assert result["output_sha256"] == sha256(lf).hexdigest()
    output = tmp_path / "checked-sulfur.pdb"
    result = sanitize_phosphates(model, output, allow_op3_sites=("A:1",), phosphorothioates=declarations)
    assert output.read_bytes() == crlf
    assert result["input_sha256"] == result["output_sha256"] == sha256(crlf).hexdigest()
