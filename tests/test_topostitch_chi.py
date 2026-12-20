"""A controlled base inversion in a public canonical pair, with synthetic density."""
import json
from pathlib import Path

import pytest

g = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")

from nasolve.topostitch_chi import main
from .test_phosphate_duplex import FRAMES


def duplex(folder, *, turn=True, sugar_peak=False, offset=False):
    source = g.read_structure(str(FRAMES / "A_T.pdb"))
    s = g.Structure()
    s.cell, s.spacegroup_hm = g.UnitCell(40, 40, 40, 90, 90, 90), "P 1"
    m = g.Model(1)
    for chain, start in (("A", 11), ("B", 4)):
        c = g.Chain(chain)
        for i in (start, start+1):
            r = source[0][chain][str(i)][0].clone()
            for a in r:
                a.pos += g.Position(32, 21, -5)
            c.add_residue(r)
        m.add_chain(c)
    s.add_model(m)
    original = folder/"original.cif"
    s.make_mmcif_document().write_file(str(original))
    # Independent half-turn via reflection through the axis, retaining all sugars.
    r = s[0]["A"][1]
    if turn:
        o = np.array(r["C1'"][0].pos.tolist())
        v = np.array(r["N9"][0].pos.tolist()) - o
        for a in r:
            if "'" not in a.name and a.name not in ("OP1", "OP2", "P"):
                q = np.array(a.pos.tolist()) - o
                a.pos = g.Position(*(o + 2*v*(q@v)/(v@v) - q))
    if offset:
        for res in s[0]["B"]:
            for atom in res:
                atom.pos.x -= 40
    s.make_mmcif_document().write_file(str(folder/"model.cif"))
    grid = g.FloatGrid(48, 48, 48)
    grid.unit_cell, grid.spacegroup = s.cell, s.find_spacegroup()
    x, y, z = np.ogrid[:48, :48, :48]
    def at(p):
        return np.exp(-sum((q*40/48-u)**2 for q, u in zip((x, y, z), p.tolist()))/3)
    np.asarray(grid)[:] = sum(at(c.atom.pos) for c in g.read_structure(str(original))[0].all())
    mtz = g.Mtz(with_base=True)
    mtz.spacegroup = grid.spacegroup
    mtz.set_cell_for_all(grid.unit_cell)
    mtz.add_dataset("known")
    mtz.add_column("MAIN", "F")
    mtz.add_column("PHM", "P")
    mtz.set_data(g.transform_map_to_f_phi(grid).prepare_asu_data(dmin=2.5))
    np.asarray(grid)[:] = at(r["O4'"][0].pos) if sugar_peak else np.sin(x*2*np.pi/48)
    diff = g.transform_map_to_f_phi(grid).prepare_asu_data(dmin=2.5)
    mtz.add_column("DIFF", "F")
    mtz.add_column("PHD", "P")
    mtz.array[:, 5:] = np.column_stack((np.abs(diff.value_array), np.angle(diff.value_array, deg=True)))
    mtz.write_to_file(str(folder/"maps.mtz"))


def args(root, *, second="B:5,4", op="x,y,z", maps=True):
    cmd = [str(root/"model.cif"), "--edge", "A:11,12", second, op, "--out", str(root/"review")]
    if maps:
        cmd.extend(["--mtz", str(root/"maps.mtz"), "--main", "MAIN", "PHM", "--difference", "DIFF", "PHD"])
    return cmd


def review(folder, **kw):
    assert main(args(folder, **kw)) == 0
    return json.loads((folder/"review/review.json").read_text())["edges"][0]


@pytest.mark.parametrize("offset", [False, True])
def test_syn_adenine_recovers_in_the_registered_image_only(tmp_path, offset):
    duplex(tmp_path, offset=offset)
    before = (tmp_path/"model.cif").read_bytes()
    edge = review(tmp_path, op="x+1,y,z" if offset else "x,y,z")
    assert edge["polarity"] == "antiparallel"
    row = edge["pairs"][1]
    assert row["before"]["left"]["chi_class"] == "syn"
    assert row["after"]["left"]["chi_class"] == "anti"
    assert row["after"]["wc_A"]["N6-O4"] == pytest.approx(2.578, abs=.001)
    assert row["status"] == "ANTI_PREVIEW_REVIEW", row["holds"]
    for path in ("original.cif", "model.cif"):
        st = g.read_structure(str(tmp_path/path))
        child = g.read_structure(str(tmp_path/"review"/row["preview"]["path"]))
        for a, b in zip(st[0].all(), child[0].all(), strict=True):
            if a.chain.name == "A" or path == "model.cif":
                if path == "model.cif" and a.residue.seqid.num == 12 and "'" not in a.atom.name:
                    continue
                assert a.atom.pos.dist(b.atom.pos) < .0001
    assert before == (tmp_path/"model.cif").read_bytes()
    assert main(args(tmp_path)) == 2


def test_parallel_is_measured_but_never_turned(tmp_path):
    duplex(tmp_path)
    edge = review(tmp_path, second="B:4,5")
    assert edge["polarity"] == "parallel"
    assert all(r["status"] == "PARALLEL_EXCLUDED" and "after" not in r for r in edge["pairs"])


def test_sugar_blob_holds_an_otherwise_favorable_base_recovery(tmp_path):
    duplex(tmp_path, sugar_peak=True)
    row = review(tmp_path)["pairs"][1]
    assert "sugar_difference" in row["holds"] and "preview" not in row


def test_no_maps_no_preview(tmp_path):
    duplex(tmp_path)
    row = review(tmp_path, maps=False)["pairs"][1]
    assert "maps_absent" in row["holds"] and "preview" not in row


def test_anti_pair_is_preserved_and_explicit_probe_is_read_only(tmp_path):
    duplex(tmp_path, turn=False)
    edge = review(tmp_path)
    row = edge["pairs"][1]
    assert row["status"] == "ANTI_ANTI_REVIEW" and "after" not in row
    assert edge["pairs"][0]["status"] == "CHI_BOUNDARY_REVIEW"
    cmd = args(tmp_path)
    cmd[cmd.index("--out")+1] = str(tmp_path/"probe")
    assert main([*cmd, "--probe", "A:12"]) == 0
    p = json.loads((tmp_path/"probe/review.json").read_text())["edges"][0]["pairs"][1]
    assert p["status"] == "HOLD" and "preview" not in p
    assert p["after"]["left"]["chi_class"] == "syn"
    assert "explicit_comparison_only" in p["holds"]
    assert "loss_of_main_support" in p["holds"]


@pytest.mark.parametrize("error", ["absent", "duplicate", "modified", "occupancy", "broken", "altloc",
                                   "map_cell", "relabel", "operator", "bad_probe"])
def test_unsupported_or_unmatched_inputs_leave_no_candidate(tmp_path, error):
    duplex(tmp_path)
    cmd = args(tmp_path)
    path = tmp_path/"model.cif"
    s = g.read_structure(str(path))
    r = s[0]["A"][1]
    if error == "absent":
        r.remove_atom("N6", "*")
    if error == "duplicate":
        r.add_atom(r["N6"][0].clone())
    if error == "modified":
        r.name = "DG"
    if error == "occupancy":
        r["C4"][0].occ = .5
    if error == "broken":
        r["P"][0].pos.z += 3
    if error == "altloc":
        r["C5"][0].altloc = "B"
    if error == "map_cell":
        s.cell = g.UnitCell(55, 40, 40, 90, 90, 90)
    if error == "relabel":
        cmd[cmd.index("MAIN")] = "DIFF"
    if error == "operator":
        cmd[cmd.index("x,y,z")] = "y,x,-z"
    if error == "bad_probe":
        cmd.extend(["--probe", "Q:1"])
    s.make_mmcif_document().write_file(str(path))
    assert main(cmd) == 2
    assert not (tmp_path/"review").exists()


def test_competing_contacts_and_model_hash_drift_are_refused(tmp_path, capsys):
    from hashlib import sha256

    duplex(tmp_path)
    model = tmp_path/"model.cif"
    report = tmp_path/"contacts.json"
    edge = {"target_image": {"operator_xyz": "x,y,z"},
            "residue_pairs": [{"sites": [{"chain": "A", "residue_number": i},
                                         {"chain": "B", "residue_number": j}]}
                              for i, j in [(11, 5), (12, 4)]]}
    body = {"kind": "topostitch-contact-observations", "schema_version": 1,
            "source_model_sha256": sha256(model.read_bytes()).hexdigest(), "candidates": [edge]}
    cmd = [str(model), "--contacts", str(report), "--out", str(tmp_path/"review")]
    for changes in ({"source_model_sha256": "0"*64}, {"candidates": [edge, edge]}):
        report.write_text(json.dumps({"contact_assessment": {**body, **changes}}))
        assert main(cmd) == 2
    report.write_text(json.dumps({"contact_assessment": body}))
    assert main(cmd) == 0
    result = json.loads((tmp_path/"review/review.json").read_text())
    assert result["edges"][0]["pairs"][1]["half_turn_sites"] == ["A:12"]
    assert "Longest contact" not in capsys.readouterr().out


def test_new_crystal_clash_blocks_otherwise_supported_turn(tmp_path):
    duplex(tmp_path)
    s = g.read_structure(str(tmp_path/"model.cif"))
    other = g.Chain("L")
    r = g.Residue()
    r.name, r.seqid = "HOH", g.SeqId(4, " ")
    a = g.Atom()
    a.name, a.element = "O", g.Element("O")
    a.pos = g.read_structure(str(tmp_path/"original.cif"))[0]["A"][1]["N6"][0].pos + g.Position(40, 0, 1)
    r.add_atom(a)
    other.add_residue(r)
    s[0].add_chain(other)
    s.make_mmcif_document().write_file(str(tmp_path/"model.cif"))
    row = review(tmp_path)["pairs"][1]
    assert "short_contact" in row["holds"] and "preview" not in row
    assert row["after"]["base_shorts"][0]["distance_A"] == pytest.approx(1., abs=.001)


def test_contacted_syn_edge_stays_under_review():
    from nasolve.topostitch_chi import _alerts
    pair = {"left": {"base": "DT", "chi_class": "anti"}, "right": {"base": "DA", "chi_class": "syn"},
            "base_shorts": [], "planes": {"issues": [], "normal_angle_degrees": 2.},
            "wc_A": {"N6-O4": 2.9, "N1-N3": 5.0}, "competing_A": {"N7-N3": 3.1}}
    assert "possible_hoogsteen" in _alerts(pair)
    pair["right"]["chi_class"] = "anti"
    assert "possible_hoogsteen" not in _alerts(pair)


def test_unnamed_parallel_probe_cannot_force_a_turn(tmp_path):
    duplex(tmp_path)
    assert main(args(tmp_path, second="B:4,5") + ["--probe", "A:12"]) == 0
    body = json.loads((tmp_path/"review/review.json").read_text())
    assert all("after" not in p for p in body["edges"][0]["pairs"])


def test_changed_opposite_seam_does_not_create_a_new_backbone(tmp_path):
    duplex(tmp_path)
    row = review(tmp_path, op="x+1,y,z")["pairs"][1]
    assert "pair_distances" in row["holds"]
    assert "preview" not in row


def test_explicit_edge_gives_the_same_conditional_advice_with_either_spelling(tmp_path, capsys):
    duplex(tmp_path, offset=True, sugar_peak=True)
    ordinary = args(tmp_path, op="x+1,y,z")
    assert main(ordinary) == 0
    normal = capsys.readouterr().out
    assert "5.5 Å" in normal and "if" in normal.lower() and "drawing" in normal
    assert normal.count("Longest contact") == 2
    old = json.loads((tmp_path/"review/review.json").read_text())
    cmd = ordinary.copy()
    cmd[cmd.index("--edge")] = "--drawn-edge"
    cmd[cmd.index("--out")+1] = str(tmp_path/"drawn")
    assert main(cmd) == 0
    printed = capsys.readouterr().out
    assert "sugar_difference" in printed
    assert printed.replace(str(tmp_path/"drawn"), str(tmp_path/"review")) == normal
    saved = json.loads((tmp_path/"drawn/review.json").read_text())
    assert old == saved
    assert saved["automatic_adoption"] is False
    assert "preview" not in saved["edges"][0]["pairs"][1]
    assert "after" in saved["edges"][0]["pairs"][1]


@pytest.mark.parametrize("flag, option_first", [("--edge", False), ("-edge", True), ("--drawn-edge", True)])
def test_drawn_edge_off_keeps_every_measurement_and_source_warning(tmp_path, capsys, flag, option_first):
    duplex(tmp_path, sugar_peak=True)
    cmd = args(tmp_path)
    cmd[cmd.index("--edge")] = flag
    assert main(cmd) == 0
    normal = capsys.readouterr().out
    assert "Longest contact" in normal and "sugar_difference" in normal
    cmd[cmd.index("--out")+1] = str(tmp_path/"plain")
    toggle = ["--drawn-edge", "off"]
    assert main(toggle + cmd if option_first else cmd + toggle) == 0
    plain = capsys.readouterr().out
    assert "5.5 Å" not in plain and "Longest contact" not in plain
    wanted = [s for s in normal.splitlines() if "Longest contact" not in s and not s.startswith("If the drawing")]
    assert plain.replace(str(tmp_path/"plain"), str(tmp_path/"review")).splitlines() == wanted
    assert (tmp_path/"plain/review.json").read_bytes() == (tmp_path/"review/review.json").read_bytes()


def test_drawn_edge_mode_never_supplies_a_partner_or_promotes_a_contact_file(tmp_path):
    cmd = args(tmp_path, maps=False)
    for bad in (cmd + ["--drawn-edge", "maybe"],
                cmd + ["--drawn-edge", "off", "--drawn-edge", "on"],
                [cmd[0], "--drawn-edge", "off", *cmd[5:]],
                [cmd[0], "--contacts", "contacts.json", "--drawn-edge", "on", *cmd[5:]]):
        with pytest.raises(SystemExit) as exc:
            main(bad)
        assert exc.value.code == 2
        assert not (tmp_path/"review").exists()


def test_drawn_trial_uses_worst_contact_and_a_measured_neighbour_in_one_image():
    import math
    from nasolve.topostitch_chi import _drawn_advice

    def rung(i, distance, *, flags=(), uncertain=False):
        def side(name):
            return {"site": name, "chi_class": "anti", "near_boundary": uncertain}
        return {"before": {"wc_A": {"N1-N3": 2.90, "N6-O4": distance},
                           "left": side(f"A:{i}"), "right": side(f"B:{5-i}")},
                "input_alerts": [*flags, "maps_absent"]}

    def advice(*pairs, polarity="antiparallel"):
        return _drawn_advice({"pairs": pairs, "polarity": polarity})

    clean = rung(1, 3.60)
    within = rung(2, 5.50, flags=["pair_distances"])
    beyond = rung(3, math.nextafter(5.5, math.inf), flags=["pair_distances"])
    far = rung(4, 14., flags=["pair_distances"])
    assert "within" in advice(clean, within)[1]
    assert "wider" in advice(within, beyond)[1]
    assert "A:1" in advice(clean, far)[1]
    assert "wider" in advice(clean, beyond, far)[2]  # no cascade or wrap
    assert "wider" in advice(rung(1, 3., uncertain=True), far)[1]
    assert "wider" in advice(rung(1, 3., flags=["base_planes"]), far)[1]
    assert "wider" in advice(rung(1, 3., flags=["short_contact"]), far)[1]
    assert "wider" in advice(rung(1, 3., flags=["possible_hoogsteen"]), far)[1]
    assert "wider" in advice(rung(1, 3., flags=["sugar_difference"]), far)[1]
    assert "wider" in advice(clean, within, far)[2]
    opposed = rung(1, 3.)
    opposed["before"]["density"] = {"left": {"atoms": {"N6": {"difference": -3.0}}}}
    assert "wider" in advice(opposed, far)[1]
    assert "A:1" in advice(far, clean)[0]
    assert all(v is None for v in advice(clean, far, polarity="parallel"))
    other = rung(1, 3.)
    other["before"]["wc_A"] = {}
    assert advice(other, far)[0] is None
    assert "wider" in advice(other, far)[1]
