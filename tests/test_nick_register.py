"""Compare the same measured phosphate across ordered, fixed molecular tracks."""
from hashlib import sha256
import json

import pytest

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")
from nasolve.nick_register import compare_nick_registers, main
from .test_fixed_track_seed import complete_triangle


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def comparison_inputs(tmp_path, *, partial=False, symmetric=False, terminal_phosphate=True, alternative_start=3,
                      source_start=1):
    # Put excess model density at one actual internal P (G3 is author V102)
    # and a resolved terminal P. Keep source and destination names distinct.
    folder = tmp_path / "experiment"
    folder.mkdir()
    m, l, target = complete_triangle(folder, terminal_phosphate=terminal_phosphate, symmetric=symmetric, as_cif=True,
                                    centre_start=source_start, source_centre_start=source_start)
    ledger = json.loads(l.read_text())
    model = gemmi.read_structure(str(m))
    model.cell = gemmi.UnitCell(64, 64, 64, 90, 90, 90)
    if partial:
        r = model[0][0][0]
        del r[next(i for i,a in enumerate(r) if a.name == "C2'")]
    model.make_mmcif_document().write_file(str(m))
    ledger["model_sha256"] = digest(m)
    l.write_text(json.dumps(ledger))
    alt_order = folder / f"G-at-{alternative_start}.fa"
    s = dict(ledger["drawing_sequences"])
    s["G"] = s["G"][alternative_start-1:] + s["G"][:alternative_start-1]
    alt_order.write_text("".join(f">{c}\n{seq}\n" for c,seq in s.items()))
    crystal = gemmi.FloatGrid(64, 64, 64)
    crystal.unit_cell, crystal.spacegroup = model.cell, model.find_spacegroup()
    axes = np.ogrid[:64, :64, :64]
    cloud = np.zeros(crystal.shape)
    for site in (model[0][0][0 if terminal_phosphate else 1], model[0][-1][2]):
        p = site.find_atom("P", "*").pos.tolist()
        r2 = sum(((v-q+32) % 64 - 32) ** 2 for v,q in zip(axes, p))
        cloud -= np.exp(-r2/(2*1.5**2))
    np.asarray(crystal)[:] = cloud
    table = gemmi.Mtz(with_base=True)
    table.spacegroup = crystal.spacegroup
    table.add_dataset("control")
    table.set_cell_for_all(crystal.unit_cell)
    table.add_column("DELF", "F")
    table.add_column("PHDEL", "P")
    table.set_data(gemmi.transform_map_to_f_phi(crystal).prepare_asu_data(dmin=5.5))
    mtz = folder / "signed.mtz"
    table.write_to_file(str(mtz))
    return m, mtz, l, [(source_start,target), (alternative_start,alt_order)]


def compare(paths, out, **options):
    return compare_nick_registers(*paths, amplitude="DELF", phase="PHDEL", out=out, **options)


def test_packet_tracks_actual_phosphate_through_every_cut_and_moves_intact(tmp_path):
    inputs = comparison_inputs(tmp_path)
    before = {p: digest(p) for p in (*inputs[:3], *(p for _,p in inputs[3]))}
    out = tmp_path / "packet"
    record = compare(inputs, out, include_reversed=True)
    assert record["schema"] == "nasolve.nick-register/1"
    assert len(record["candidates"]) == 12
    assert sum(r["status"] == "SEED_FOR_GEOMETRY_REVIEW" for r in record["candidates"]) == 6
    assert sum(r["status"] == "PREVIEW_ONLY_REVERSED" for r in record["candidates"]) == 6
    assert before == {p: digest(p) for p in before}
    first,cut = [r for r in record["candidates"] if r["rod_shift"] == 0]
    for role, expected in ((first, "internal_P"), (cut, "five_prime_OH")):
        g = next(f for f in role["flagged_phosphates"] if f["source_drawing"] == ["G",3])
        assert g["model"] == ["V",102,""] and g["target_state"] == expected and g["p_sigma"] < -3
        a = next(f for f in role["flagged_phosphates"] if f["source_drawing"] == ["A",1])
        assert a["source_state"] == a["target_state"] == "five_prime_P"
        assert g["source_state"] == "internal_P"
        assert role["junction_summary"]["crossover_count"] > 0
        assert role["links"]["Opening density"].endswith("/opening-density.json")
        assert json.loads((out/role["links"]["Opening density"]).read_bytes())
    assert first["conserved_joins"] == 17 and cut["added_joins"] == 1
    assert cut["source_5prime_P_count"] == 1 and cut["target_5prime_P_count"] == 1
    # Use only packet-relative links and data after detaching both source and destination.
    inputs[0].parent.rename(tmp_path/"removed-original")
    moved = tmp_path/"moved"/"packet"
    moved.parent.mkdir()
    out.rename(moved)
    assert (moved/record["viewer"]).is_file()
    for member in record["files"]:
        p = moved/member["path"]
        assert p.is_relative_to(moved) and digest(p) == member["sha256"]
    assert json.loads((moved/"packet.json").read_bytes()) == record
    assert not list(moved.rglob("*.log"))


def test_incomplete_chemistry_preserves_all_previews_and_qualified_junctions(tmp_path):
    inputs = comparison_inputs(tmp_path, partial=True)
    result = compare(inputs,tmp_path/"partial")
    assert all(c["status"] == "SEED_UNAVAILABLE" and "inventory" in c["reason"] for c in result["candidates"])
    assert all("Preview" in c["links"] and "Junctions" in c["links"] for c in result["candidates"])


def test_inapplicable_unequal_track_permutation_does_not_hide_other_candidates(tmp_path):
    m,mtz,l,hs = comparison_inputs(tmp_path)
    ledger = json.loads(l.read_text())
    # Move an entire continuous rod to a disjoint set of slot numbers.
    for site in ledger["sites"]:
        if site["track"][0] == "B":
            site["track"][2] += 30
    l.write_text(json.dumps(ledger))
    result = compare((m,mtz,l,hs),tmp_path/"unequal")
    assert [c["status"] for c in result["candidates"]] == ["SEED_FOR_GEOMETRY_REVIEW", "INAPPLICABLE_TRACKS", "INAPPLICABLE_TRACKS"]*2
    assert "fixed slot" in result["candidates"][1]["reason"]


def test_malformed_order_or_cell_leaves_destination_reusable_and_existing_bytes_intact(tmp_path):
    m,mtz,l,hs = comparison_inputs(tmp_path)
    out = tmp_path/"try"
    bad = tmp_path/"other.fa"
    bad.write_text(">A\nGACT\n")
    with pytest.raises(ValueError):
        compare((m,mtz,l,[(3,bad)]), out)
    assert not out.exists()
    normal = compare((m,mtz,l,hs[:1]), out)
    sealed = digest(out/"packet.json")
    with pytest.raises((ValueError, FileExistsError), match="exist|new|fresh"):
        compare((m,mtz,l,hs), out)
    assert digest(out/"packet.json") == sealed and normal["candidates"]


def test_cli_renders_comparison_and_refuses_malformed_hypothesis(tmp_path,capsys):
    m,mtz,l,hs = comparison_inputs(tmp_path)
    args = [str(m),str(mtz),str(l),"--amplitude","DELF","--phase","PHDEL","--out",str(tmp_path/"out")]
    assert main([*args,"--hypothesis","1",str(hs[0][1])]) == 0
    assert "index.html" in capsys.readouterr().out
    assert main([*args[:-1],str(tmp_path/"bad"),"--hypothesis","OH",str(hs[0][1])]) != 0
    assert "centre" in capsys.readouterr().err.lower()


def test_kernel_lock_rejects_parallel_publication_without_building_twice(tmp_path, monkeypatch):
    import os
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    import nasolve.nick_register as workflow

    if os.name != "posix":
        pytest.skip("POSIX destination-lock behavior")
    inputs = comparison_inputs(tmp_path)
    out = tmp_path/"concurrent"
    start, release = Event(), Event()
    original = workflow._build_packet
    def blocked(*args, **kwargs):
        start.set()
        assert release.wait(12)
        return original(*args, **kwargs)
    monkeypatch.setattr(workflow, "_build_packet", blocked)
    with ThreadPoolExecutor(max_workers=1) as pool:
        active = pool.submit(compare, inputs, out)
        try:
            assert start.wait(8)
            assert not out.exists()
            with pytest.raises(RuntimeError, match="lock|owns"):
                compare(inputs, out)
        finally:
            release.set()
        result = active.result()
    assert len(result["candidates"]) == 6 and (out/"packet.json").is_file()


def test_packet_has_no_data_choice_when_contour_flags_nothing(tmp_path):
    paths = comparison_inputs(tmp_path)
    model, mtz, ledger, hs = paths
    out = tmp_path/"quiet"
    q = compare((model,mtz,ledger,hs[:1]),out,threshold=1.e6)
    assert q["phosphorus_distribution"]["at_or_below_contour"] == 0
    assert len(q["candidates"]) == 3
    assert all(c["flagged_phosphates"] == [] for c in q["candidates"])
    assert all(c["status"] == "SEED_FOR_GEOMETRY_REVIEW" for c in q["candidates"])


def test_multiple_flagged_p_conformers_remain_attached_to_same_physical_residue(tmp_path):
    m, mtz, ledger_path, hs = comparison_inputs(tmp_path)
    model = gemmi.read_structure(str(m))
    r = model[0][-1][2]
    p = r.find_atom("P", "*")
    other = p.clone()
    p.altloc, p.occ = "A", .5
    other.altloc, other.occ = "B", .5
    other.pos.x += .18
    r.add_atom(other)
    model.make_mmcif_document().write_file(str(m))
    ledger = json.loads(ledger_path.read_text())
    ledger["model_sha256"] = digest(m)
    next(s for s in ledger["sites"] if s["drawing"] == ["G", 3])["altloc"] = "A"
    ledger_path.write_text(json.dumps(ledger))
    result = compare((m,mtz,ledger_path,hs[1:]), tmp_path/"alternate")
    role = result["candidates"][0]
    assert role["status"] == "SEED_UNAVAILABLE"
    flags = [s for s in role["flagged_phosphates"] if s["source_drawing"] == ["G",3]]
    assert {(s["altloc"], s["conformer_selected"], s["target_state"]) for s in flags} == {
        ("A", True, "five_prime_OH"), ("B", False, "five_prime_OH")}

def test_symmetric_relabelling_preserves_the_physical_chemistry_key(tmp_path):
    paths = comparison_inputs(tmp_path, symmetric=True, terminal_phosphate=False, alternative_start=5)
    q = compare(paths, tmp_path/"symmetric")
    unchanged = next(c for c in q["candidates"] if c["hypothesis"] == 1 and c["rod_shift"] == 0)
    relabelled = next(c for c in q["candidates"] if c["hypothesis"] == 2 and c["rod_shift"] == 1)
    other = next(c for c in q["candidates"] if c["hypothesis"] == 2 and c["rod_shift"] == 0)
    assert unchanged["fixed_site_chemistry_sha256"] == relabelled["fixed_site_chemistry_sha256"]
    assert unchanged["fixed_site_chemistry_sha256"] != other["fixed_site_chemistry_sha256"]
    assert relabelled["changed_bases"] == relabelled["added_joins"] == 0


def test_reviewed_naprep_layout_authors_the_same_fixed_track_inputs(tmp_path):
    from nasolve.fixed_track_ledger import main as make_ledger
    from .test_fixed_track_ledger import registered_fixture

    m, mtz, manual, hs = comparison_inputs(tmp_path, terminal_phosphate=False)
    drawing = tmp_path/"reviewed-layout"
    drawing.mkdir()
    _, layout, assignments, _ = registered_fixture(drawing, centre_start=1)
    ledger_dir = tmp_path/"bound-author-chains"
    options = [arg for drawing,author in assignments.items() for arg in ("--chain", f"{drawing}={author}")]
    assert make_ledger([str(m), str(layout), "--output", str(ledger_dir), *options]) == 0
    made = json.loads((ledger_dir/"ledger.json").read_bytes())
    expected = json.loads(manual.read_bytes())
    assert sorted(made.pop("sites"), key=lambda s: s["drawing"]) == sorted(expected.pop("sites"), key=lambda s: s["drawing"])
    assert made == expected
    q = compare((m,mtz,ledger_dir/"ledger.json",hs), tmp_path/"from-layout")
    assert len(q["candidates"]) == 6
    assert all(c["status"] == "SEED_FOR_GEOMETRY_REVIEW" for c in q["candidates"])
    assert all(c["target_5prime_P_count"] == 0 for c in q["candidates"])


def test_sticky_end_readout_distinguishes_no_neighbour_from_no_measurement():
    from nasolve.register_triage import sticky_note

    empty = dict(status="measured", complete_end_coverage=True, interfaces=[])
    incomplete = dict(empty, complete_end_coverage=False)
    seen = dict(empty, interfaces=[{"ends": ["A", "F"]}])

    def note(*observations):
        rows = [{"sticky_end_inspection": value} for value in observations]
        return sticky_note({"assignments": rows}, 20)

    assert not note()
    assert "unassessed" in note(incomplete)
    assert "0 interfaces" in note(empty, empty)
    assert "20 Å" in note(empty)
    assert "0 interfaces" not in note(empty, seen)
    assert "unassessed" in note(empty, incomplete)
    assert "0 interfaces" not in note(incomplete)
