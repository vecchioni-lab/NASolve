"""Shape-only donor transfer into a selected, physical recipient duplex."""
from hashlib import sha256
import json
from types import SimpleNamespace

import pytest

from nasolve.cli import main
from nasolve import pre_mr_parts
from .test_pre_mr import work_mtz
from .test_pre_mr_parts import coot_templates, layout


@pytest.fixture
def recipient(tmp_path, monkeypatch):
    """Three physical ten-pair repeats, each with a six-pair middle."""
    seq, drawing = tmp_path / "sequence", tmp_path / "layout"
    seq.write_text("".join(f"{chain} = {bases}\n" for chain, bases in
                           zip("ABCDEFG", ["TTTT", "A"*10]*3 + ["T"*18])))
    runs = []
    for i, (axis, left, right) in enumerate(zip("BDF", "ACE", "CEA")):
        start = (6 * (-i % 3)) + 1
        runs.extend([[[axis, 1, 2], [left, 4, 3]], [[axis, 3, 8], ["G", start+5, start]],
                     [[axis, 9, 10], [right, 2, 1]]])
    drawing.write_text(json.dumps(layout(seq.read_bytes(), list("BDF"), runs)))

    def templates(folder, plans, installation):
        coot_templates(folder, plans, installation)
        for i, plan in enumerate(plans, 1):
            path = folder / f"template-{i}.pdb"
            lines = []
            for row in path.read_text().splitlines():
                n = int(row[22:26])
                sign = 1 if row[21] == "A" else -1
                x = 3.4 * (n if sign == 1 else 11-n)
                if row[12:16].strip() == "O3'":
                    x += sign * 1.8
                lines.append(row[:30] + f"{x:8.3f}{sign*5:8.3f}" + row[46:])
            path.write_text("\n".join(lines)+"\n")

    monkeypatch.setattr(pre_mr_parts, "_templates", templates)
    monkeypatch.setattr(pre_mr_parts, "installation_from_candidate",
                        lambda _: SimpleNamespace(version="fixture", executable=seq))
    parts = tmp_path / "straight"
    pre_mr_parts.build_parts(seq, drawing, parts, coot=seq)
    return parts


def test_repeat_accepts_one_registered_bend_and_replays_without_original_sources(recipient, tmp_path):
    import gemmi
    src = recipient
    repeat = tmp_path / "repeat.json"
    assert main(["premr", "repeat", "--parts", str(src), "--centre", "G",
                 "--body", "body_002", "--out", str(repeat)]) == 0
    mtz = work_mtz(tmp_path / "r3.mtz")
    data = gemmi.read_mtz_file(str(mtz))
    data.spacegroup = gemmi.find_spacegroup_by_name("R 3:H")
    data.set_cell_for_all(gemmi.UnitCell(60, 60, 90, 90, 90, 120))
    data.write_to_file(str(mtz))
    curve, packet, control = [tmp_path / n for n in ("curve", "packet", "control")]
    assert main(["premr","bend-body","--parts",str(src),"--body","body_002","--turn","10",
                 "--azimuth","90","--max-shift","10","--out",str(curve)]) == 0
    args = ["premr","prepare","--parts",str(src),"--asu-repeat",str(repeat),"--work-mtz",str(mtz)]
    assert main([*args, "--out", str(control)]) == 0
    assert main([*args, "--bent-body", "body_002", str(curve), "--out", str(packet)]) == 0
    assert (control/"phaser.eff").read_bytes() == (packet/"phaser.eff").read_bytes()
    assert "nres = 20" in (packet/"phaser.eff").read_text()
    assert (packet/"inputs/body_001.pdb").read_bytes() == (curve/"model.pdb").read_bytes()
    assert (packet/"origin/parent-body_002.pdb").read_bytes() == (src/"body_002.pdb").read_bytes()
    assert main([*args, "--bent-body", "body_001", str(curve), "--out", str(tmp_path/"wrong")]) == 2
    assert main([*args, "--bent-body", "body_002", str(curve),
                 "--paired-core", "3", "8", "--out", str(tmp_path/"core")]) == 2
    for path in (recipient, curve, repeat, mtz):
        path.rename(path.with_name("old-" + path.name))
    moved = packet.rename(tmp_path/"relocated")
    assert main(["premr", "verify", str(moved)]) == 0
    setup = moved / "setup.json"
    d = json.loads(setup.read_bytes())
    assert d["schema"] == "nasolve.pre-mr-search/6"
    d["schema"] = "nasolve.pre-mr-search/5"
    setup.write_text(json.dumps(d))
    assert main(["premr", "verify", str(moved)]) == 2


def test_borrowing_requires_a_real_verified_source(recipient, tmp_path, capsys):
    args = ["premr","borrow-bend","--parts",str(recipient),"--body","body_001",
            "--birch-donor",str(tmp_path/"absent"),"donor","--source-arm","B","--source-start","3",
            "--target-span","3","8","--max-shift","12","--out",str(tmp_path/"out")]
    assert main(args) == 2
    assert "absent" in capsys.readouterr().err
    assert not (tmp_path / "out").exists()


def test_one_repeat_does_not_admit_an_overstretched_prescribed_bend(recipient, tmp_path):
    import gemmi
    repeat, bend = tmp_path / "repeat.json", tmp_path / "bend"
    mtz = work_mtz(tmp_path / "p3.mtz")
    data = gemmi.read_mtz_file(str(mtz))
    data.spacegroup = gemmi.find_spacegroup_by_name("P 3")
    data.set_cell_for_all(gemmi.UnitCell(60, 60, 90, 90, 90, 120))
    data.write_to_file(str(mtz))
    assert main(["premr", "repeat", "--parts", str(recipient), "--centre", "G",
                 "--body", "body_002", "--out", str(repeat)]) == 0
    assert main(["premr", "bend-body", "--parts", str(recipient), "--body", "body_002",
                 "--turn", "50", "--window", "4", "5", "--azimuth", "90",
                 "--max-shift", "40", "--out", str(bend)]) == 0
    links = json.loads((bend / "body-bend.json").read_bytes())["internal_links"]
    assert any(step["after_A"] > 2.1 for step in links)
    packet = tmp_path / "blocked"
    assert main(["premr", "prepare", "--parts", str(recipient), "--asu-repeat", str(repeat),
                 "--bent-body", "body_002", str(bend), "--work-mtz", str(mtz), "--out", str(packet)]) == 2
    assert not packet.exists()


def _sha(text):
    return sha256(text.encode()).hexdigest()


def evidence(recipient, curve, *, gap=None, offset=0.0):
    """An independently specified parabolic line of paired sugars in three copies."""
    from nasolve.pre_mr_repeat import describe_repeat

    target, _, parts = pre_mr_parts.select_parts(recipient, ["body_001"])
    layout_path = recipient / "layout.json"
    repeat = describe_repeat(target, layout_path, parts, "G", "body_001")
    strands, _ = pre_mr_parts._layout(target, layout_path)
    xyz = {key: [None]*len(sequence) for key, sequence in strands.items()}
    representative, rows = {}, {}
    image = ["x,y,z", [0, 0, 0]]
    for s in repeat["sites"]:
        axis = s["side"] == "A"
        k = s["slot"]
        point = [3.4*k+offset, curve*(k-5)**2 + (5 if axis else -5), 0.]
        for strand, n in s["physical_sites"]:
            xyz[strand][n-1] = point
        label = [s["side"], s["side"], str(k), "D"+s["base"]]
        representative[s["side"]+str(k)] = dict(source_site=label, source_image=image,
                                                physical_sites=s["physical_sites"])
        role = "axis" if axis else "partner"
        row = rows.setdefault(k, dict(slot=k, annotated=True, complementary=True, C1_distance_A=10.))
        row[role], row[role+"_image"] = label, image
    seq, lay = target.read_text(), layout_path.read_text()
    coord = "a"*64
    geometry = json.dumps(dict(entry="TEST", mmcif_sha256=coord, paired_sites=list(rows.values())))
    links = [dict(strand=c, donor=p, acceptor=p+1, O3_P_A=3.9 if (c,p)==gap else 1.6)
             for c, sequence in strands.items() for p in range(1,len(sequence))]
    whole = json.dumps(dict(entry="TEST", coordinates_sha256=coord, layout_sha256=_sha(lay),
                            geometry_sha256=_sha(geometry), representative=representative, physical_links=links,
                            status="registered", C1_trace_xyz_A=xyz, molecular_images=["x,y,z","-y,x-y,z","-x+y,-x,z"]))
    bundle = dict(layout=lay, strands=seq, geometry=geometry, whole=whole)
    card = json.dumps(dict(name="donor", deposit=dict(sha256=coord, entry="TEST"),
                           drawing=dict(layout="layout",strands="strands"), geometry="geometry",
                           whole_molecule="whole", files={k:_sha(v) for k,v in bundle.items()}))
    return dict(card=card, card_sha256=_sha(card), **bundle)


def borrow_args(recipient, out, span=(3,8)):
    return ["premr", "borrow-bend", "--parts", str(recipient), "--body", "body_001",
            "--birch-donor", "fixture", "donor", "--source-arm", "B", "--source-start", "3",
            "--target-span", *map(str,span), "--max-shift", "20", "--out", str(out)]


def test_local_guide_preserves_target_and_removes_source_pose(recipient, tmp_path, monkeypatch):
    from nasolve import pre_mr_borrow
    outputs = []
    for n, offset in enumerate((0., 1000.)):
        donor = evidence(recipient, .11, offset=offset)
        monkeypatch.setattr(pre_mr_borrow, "read_donor", lambda *_: donor)
        out = tmp_path/f"body-{n}"
        assert main(borrow_args(recipient, out)) == 0
        assert main(["premr","inspect-bend-body","--parts",str(recipient),"--bend",str(out)]) == 0
        outputs.append((out/"model.pdb").read_bytes())
    before = (recipient/"body_001.pdb").read_bytes()
    assert outputs[0] == outputs[1] != before
    for row, updated in zip(before.splitlines(), outputs[0].splitlines(), strict=True):
        assert row[:30]+row[54:] == updated[:30]+updated[54:]
        if row.startswith(b"ATOM") and row[21:26] in (b"B   6", b"D   3"):
            assert row == updated
    path = out/"body-bend.json"
    saved = json.loads(path.read_bytes())
    assert saved["motion"]["anchor_slot"] == 6 and len(saved["motion"]["windows"]) == 4
    assert len(saved["internal_links"]) == 16
    saved["motion"]["recipe"]["evidence"]["whole"] += " "
    path.write_text(json.dumps(saved))
    assert main(["premr","inspect-bend-body","--parts",str(recipient),"--bend",str(out)]) == 2


def test_severe_new_backbone_distortion_keeps_diagnostic_but_refuses_search(recipient, tmp_path, monkeypatch):
    from nasolve import pre_mr_borrow
    donor = evidence(recipient, .75)
    monkeypatch.setattr(pre_mr_borrow, "read_donor", lambda *_: donor)
    out = tmp_path/"hold"
    assert main(borrow_args(recipient,out)) == 2
    r = json.loads((out/"body-bend.json").read_bytes())
    assert r["status"] == "REVIEW_BACKBONE" and r["out_of_range_links"]
    assert (out/"model.pdb").is_file()
    assert main(["premr","inspect-bend-body","--parts",str(recipient),"--bend",str(out)]) == 2
    packet = tmp_path/"search"
    assert main(["premr","prepare","--parts",str(recipient),"--bent-body","body_001",str(out),
                 "--work-mtz",str(work_mtz(tmp_path/"work.mtz")),"--out",str(packet)]) == 2
    assert not packet.exists()


@pytest.mark.parametrize("gap,span", [(("B",5),(3,8)), (("G",2),(3,8)), (None,(2,7)), (None,(3,5))])
def test_refuse_gaps_on_either_rail_and_unsupported_ranges(recipient, tmp_path, monkeypatch, gap, span):
    from nasolve import pre_mr_borrow
    donor = evidence(recipient, .1, gap=gap)
    monkeypatch.setattr(pre_mr_borrow, "read_donor", lambda *_: donor)
    assert main(borrow_args(recipient,tmp_path/"blocked",span)) == 2
    assert not (tmp_path/"blocked").exists()


def test_local_windows_refuse_ambiguous_half_turn():
    import numpy as np
    from nasolve.pre_mr_borrow import _halfway

    with pytest.raises(ValueError, match="unique proper"):
        _halfway(np.eye(3), np.diag([-1., -1., 1.]))


def test_coherent_but_different_source_is_rejected(recipient, tmp_path, monkeypatch):
    from nasolve import pre_mr_borrow

    donor = evidence(recipient, .1)
    card = json.loads(donor["card"])
    whole = json.loads(donor["whole"])
    whole["representative"]["A4"]["source_site"][3] = "DG"
    donor["whole"] = json.dumps(whole)
    card["files"]["whole"] = _sha(donor["whole"])
    donor["card"] = json.dumps(card)
    donor["card_sha256"] = _sha(donor["card"])
    monkeypatch.setattr(pre_mr_borrow, "read_donor", lambda *_: donor)
    assert main(borrow_args(recipient, tmp_path/"mismatch")) == 2
    assert not (tmp_path/"mismatch").exists()


def test_held_report_cannot_be_relabelled(recipient, tmp_path, monkeypatch):
    from nasolve import pre_mr_borrow

    donor = evidence(recipient, .75)
    monkeypatch.setattr(pre_mr_borrow, "read_donor", lambda *_: donor)
    out = tmp_path/"held"
    assert main(borrow_args(recipient, out)) == 2
    receipt = out/"body-bend.json"
    raw = json.loads(receipt.read_bytes())
    raw.update(status="UNPLACED_SEARCH_BODY", out_of_range_links=[])
    receipt.write_text(json.dumps(raw, indent=2, sort_keys=True) + "\n")
    assert main(["premr", "inspect-bend-body", "--parts", str(recipient), "--bend", str(out)]) == 2
    packet = tmp_path/"packet"
    assert main(["premr","prepare","--parts",str(recipient),"--bent-body","body_001",str(out),
                 "--work-mtz",str(work_mtz(tmp_path/"original.mtz")),"--out",str(packet)]) == 2
    assert not packet.exists()


def test_audited_borrow_checks_secondary_parent_before_arm_and_replays_after_move(
        recipient, tmp_path, monkeypatch, capsys):
    from nasolve import birch_sources, private_mr_donors
    from .test_birch_source_audit import _pack, _record, build

    folder = tmp_path / "library"
    folder.mkdir()
    snapshot = evidence(recipient, .11)
    card = json.loads(snapshot["card"])
    for name in ("card", "layout", "strands", "geometry", "whole"):
        (folder/name).write_text(snapshot[name])
    row = dict(name="donor", entry="TEST", equivalent_entries=["same"], topology="test",
               axis_nt=10, partition_bp=[2, 6, 2], resolution_A=4, arm_comparison={},
               card=dict(relative_path="card", sha256=snapshot["card_sha256"]))
    templates = [row, dict(row, name="related", entry="PREV", equivalent_entries=["old"])]
    _pack(folder, templates, [_record("TEST", "young", "PREV", sha256="a"*64),
                              _record("PREV", "family")])
    monkeypatch.setattr(birch_sources, "_inspect", lambda r, x, f:
                        ("a"*64 if x == row else _sha("PREV"), dict(holds=[])))
    build(folder)
    calls = []

    def template(root, record):
        calls.append(record)
        return card, {"arm_profile": {"measurement": {"molecular_images": [1], "observed_matches_drawing": True}}}

    monkeypatch.setattr(private_mr_donors, "template_design", template)

    out = tmp_path / "borrowed"
    args = borrow_args(recipient, out)
    args[args.index("fixture")] = str(folder)
    args[args.index("donor")] = "same"
    args.extend(["--source-audit", str(folder/"audit.json")])
    for refusal in (["--exclude", "old"], ["--exclude-family", "related"], ["--original-only"]):
        assert main(args + refusal) == 2
        assert "held" in capsys.readouterr().err
        assert not out.exists() and not calls
    assert main(args) == 0 and calls == [row]
    folder.rename(tmp_path/"offline")
    moved = out.rename(tmp_path/"moved")
    check = ["premr", "inspect-bend-body", "--parts", str(recipient), "--bend", str(moved)]
    assert main(check) == 0
    path = moved/"body-bend.json"
    body = json.loads(path.read_bytes())
    receipt = body["motion"]["recipe"]["source_check"]
    assert set(receipt["lineage"]) == {"PREV", "TEST"}
    assert str(folder) not in path.read_text()
    receipt["original_only"] = True
    path.write_text(json.dumps(body))
    assert main(check) == 2
    receipt["sha256"] = _sha(json.dumps({k: v for k, v in receipt.items() if k != "sha256"},
                                         sort_keys=True, separators=(",", ":")))
    path.write_text(json.dumps(body))
    assert main(check) == 2
    assert "cannot supply" in capsys.readouterr().err
