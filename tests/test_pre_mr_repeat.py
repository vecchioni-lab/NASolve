import json
from hashlib import sha256
from types import SimpleNamespace

import pytest

from nasolve.cli import main
from .test_pre_mr import work_mtz
from .test_pre_mr_parts import coot_templates


@pytest.fixture
def library(tmp_path, monkeypatch):
    """A 36-site synthetic design with three physical crossover strands and one central nick."""
    from nasolve import pre_mr_parts as parts

    root = tmp_path / "source"
    root.mkdir()
    strands = dict(A="TCGT", B="ACTCGA", C="TCGT", D="ACTCGA", E="TCGT", F="ACTCGA", G="GAGAGA")
    seq = root / "strands.txt"
    seq.write_text("".join(f"{c} = {v}\n" for c, v in strands.items()))
    runs = []
    for i, (axis, left, right) in enumerate(zip("BDF", "ACE", "CEA")):
        start = (2 * (-i % 3)) + 1
        runs.extend([[[axis, 1, 2], [left, 4, 3]], [[axis, 3, 4], ["G", start+1, start]],
                     [[axis, 5, 6], [right, 2, 1]]])
    card = root / "layout.json"
    card.write_text(json.dumps({"schema": "nasolve.duplex-layout/1", "target_sha256": sha256(seq.read_bytes()).hexdigest(),
                                "physical_five_prime": "hydroxyl", "axes": list("BDF"), "pair_runs": runs}))
    def noncollinear_templates(folder, plans, installation):
        coot_templates(folder, plans, installation)
        for index in range(1, len(plans) + 1):
            path = folder / f"template-{index}.pdb"
            rows = []
            for line in path.read_text().splitlines(keepends=True):
                if line.startswith("ATOM") and line[12:16].strip() == "C1'":
                    line = line[:38] + f"{1.:8.3f}" + line[46:]
                rows.append(line)
            path.write_text("".join(rows))

    monkeypatch.setattr(parts, "_templates", noncollinear_templates)
    monkeypatch.setattr(parts, "installation_from_candidate", lambda _: SimpleNamespace(version="test", executable=seq))
    folder = root / "parts"
    parts.build_parts(seq, card, folder, coot=seq)
    return folder


def make_repeat(library, path, *extra):
    return main(["premr", "repeat", "--parts", str(library), "--centre", "G", "--out", str(path), *extra])


def test_drawing_repeat_covers_every_physical_site_and_retains_the_one_nick(library, tmp_path):
    report = tmp_path / "repeat.json"
    assert make_repeat(library, report) == 0
    r = json.loads(report.read_bytes())
    assert r["schema"] == "nasolve.pre-mr-repeat/1"
    assert (r["design_nucleotides"], r["repeat_nucleotides"], r["centre_shift"]) == (36, 12, 2)
    assert r["selected_body"] == "body_003"  # B and D contain the two ends of G.
    assert r["bodies"][0] == r["selected_body"] and set(r["bodies"]) == {"body_001","body_002","body_003"}
    mapped = [tuple(pos) for site in r["sites"] for pos in site["physical_sites"]]
    assert len(mapped) == len(set(mapped)) == 36
    assert r["centre_ends"] == {"5prime": {"site": ["G",1], "body": "body_001"},
                                "3prime": {"site": ["G",6], "body": "body_002"}}
    # Repeating an internal nucleotide is a numbering operation. Only G1 is the physical 5' site.
    assert any(set(map(tuple, site["physical_sites"])) == {("G",1), ("G",3), ("G",5)} for site in r["sites"])
    explicit = tmp_path / "explicit.json"
    assert make_repeat(library, explicit, "--body", "body_001") == 0
    assert json.loads(explicit.read_bytes())["selected_body"] == "body_001"
    prior = report.read_bytes()
    assert make_repeat(library, report) == 2 and report.read_bytes() == prior


def test_one_repeat_scattering_is_explicit_and_replays_after_relocation(library, tmp_path, capsys):
    from nasolve.pre_mr_placements import _parameters
    import gemmi

    report = library.parent / "repeat.json"
    assert make_repeat(library, report) == 0
    mtz = work_mtz(library.parent / "r3.mtz")
    observations = gemmi.read_mtz_file(str(mtz))
    observations.spacegroup = gemmi.find_spacegroup_by_name("R 3:H")
    observations.set_cell_for_all(gemmi.UnitCell(60, 60, 90, 90, 90, 120))
    observations.write_to_file(str(mtz))
    common = ["premr", "prepare", "--parts", str(library), "--work-mtz", str(mtz)]
    whole = tmp_path / "all-three"
    assert main([*common, "--body", "body_003", "--out", str(whole)]) == 0
    assert "nres = 36" in (whole / "phaser.eff").read_text()
    packet = library.parent / "single"
    assert "ASU assumption" not in capsys.readouterr().out
    assert main([*common, "--asu-repeat", str(report), "--out", str(packet)]) == 0
    prepared = capsys.readouterr().out
    assert "ASU assumption · 12 nt per repeat · 36 nt in the design" in prepared
    assert "Prepared 1 search body" in prepared
    assert (packet / "origin/repeat.json").read_bytes() == report.read_bytes()
    assert (packet / "inputs/body_001.pdb").read_bytes() == (library / "body_003.pdb").read_bytes()
    record = json.loads((packet / "setup.json").read_bytes())
    assert record["schema"] == "nasolve.pre-mr-search/2" and record["target_nucleotides"] == 36
    assert record["asu_repeat"]["nucleotides"] == 12
    assert "nres = 12" in (packet / "phaser.eff").read_text() and "nres = 12" in _parameters(record)
    moved = packet.rename(tmp_path / "moved")
    library.parent.rename(tmp_path / "original-path-gone")
    capsys.readouterr()
    assert main(["premr", "verify", str(moved)]) == 0
    verified = capsys.readouterr().out
    assert "ASU assumption · 12 nt per repeat · 36 nt in the design" in verified
    assert "1 search body" in verified
    # An updated file hash cannot substitute a different assignment of physical sites.
    embedded = moved / "origin/repeat.json"
    forged = json.loads(embedded.read_bytes())
    forged["sites"][0]["physical_sites"].reverse()
    embedded.write_text(json.dumps(forged))
    record["sources"]["repeat.json"]["sha256"] = sha256(embedded.read_bytes()).hexdigest()
    (moved / "setup.json").write_text(json.dumps(record))
    assert main(["premr", "verify", str(moved)]) == 2


def test_contradictory_repeat_choices_are_refused(library, tmp_path):
    report = tmp_path / "repeat.json"
    assert make_repeat(library, report) == 0
    base = ["premr","prepare","--parts",str(library),"--asu-repeat",str(report),"--work-mtz",str(work_mtz(tmp_path/"w.mtz"))]
    for i, extra in enumerate((["--body","body_001"], ["--target-copies","2"])):
        out = tmp_path / str(i)
        assert main([*base,*extra,"--out",str(out)]) == 2
        assert not (out / "setup.json").exists()


@pytest.mark.parametrize("setting,allowed", [("P 1",False),("P 31",False),("P 32",False),("P 61",False),
                                             ("P 65",False),("P 63",True),("R 3:H",True),("P 21 3",True)])
def test_one_repeat_per_asu_requires_a_finite_crystal_orbit(setting, allowed):
    from nasolve.pre_mr_repeat_images import require_finite_triangle_setting
    pytest.importorskip("gemmi")

    if allowed:
        require_finite_triangle_setting(setting)
    else:
        with pytest.raises(ValueError, match="finite triangle"):
            require_finite_triangle_setting(setting)


def test_p1_can_search_the_same_fragment_with_the_full_molecular_composition(library,tmp_path):
    report = tmp_path / "repeat.json"
    assert make_repeat(library, report) == 0
    mtz = work_mtz(tmp_path / "p1.mtz")
    base = ["premr","prepare","--parts",str(library),"--work-mtz",str(mtz)]
    assert main([*base,"--asu-repeat",str(report),"--out",str(tmp_path/"wrong-content")]) == 2
    partial = tmp_path/"partial"
    assert main([*base,"--body","body_003","--out",str(partial)]) == 0
    assert "nres = 36" in (partial / "phaser.eff").read_text()


def test_whole_arm_images_can_close_after_translation_across_many_cells():
    gemmi = pytest.importorskip("gemmi")
    from nasolve.pre_mr_repeat_images import closest_closed_images

    cell = gemmi.UnitCell(60, 60, 75, 90, 90, 120)
    op = gemmi.Op("-y+7,x-y-9,z")
    pairs = []
    for frac, shift in [((0.13,0.07,0.02),1.6), ((0.21,0.19,0.06),-1.6)]:
        right = cell.orthogonalize(gemmi.Fractional(*frac))
        left = cell.orthogonalize(gemmi.Fractional(*op.apply_to_xyz(frac)))
        pairs.append(([left.x,left.y,left.z+shift], list(right)))
    result = closest_closed_images(cell.parameters, "R 3:H", pairs)
    best = result["by_operation"][0]
    assert best["generator"] == op.triplet()
    assert best["distances_A"] == pytest.approx([1.6,1.6])
    assert best["images"] == ["x,y,z",op.triplet(),op.combine(op).triplet()]
    assert len(result["by_operation"]) == 2
    assert all(gemmi.Op(q["images"][2]).combine(gemmi.Op(q["generator"])).triplet() == "x,y,z"
               for q in result["by_operation"])


def test_shortest_separate_contacts_can_require_incompatible_whole_arm_images():
    gemmi = pytest.importorskip("gemmi")
    from nasolve.pre_mr_repeat_images import closest_closed_images

    cell = gemmi.UnitCell(20,20,32,90,90,120)
    right = [2., 3., 5.]
    q = list(cell.fractionalize(gemmi.Position(*right)))
    pairs = []
    for xyz in ("-y,x-y,z","-y+1,x-y,z"):
        left = cell.orthogonalize(gemmi.Fractional(*gemmi.Op(xyz).apply_to_xyz(q)))
        pairs.append(([left.x,left.y,left.z+1.6],right))
    # Independently each contact can reach 1.6 Å. A single image cannot reach both.
    result = closest_closed_images(cell.parameters, "P 3", pairs)
    assert result["by_operation"][0]["maximum_A"] > 10
    with pytest.raises(ValueError,match="budget"):
        closest_closed_images(cell.parameters, "P 3", pairs, max_images=1)


def test_adjacent_atoms_in_a_template_can_belong_to_different_physical_strands(library, tmp_path):
    from nasolve.pre_mr_pose import _heavy_atoms
    from nasolve.pre_mr_repeat_images import template_breaks

    name = tmp_path / "repeat.json"
    assert make_repeat(library, name) == 0
    repeat = json.loads(name.read_bytes())
    manifest = json.loads((library / "parts.json").read_bytes())
    selected = next(b for b in manifest["bodies"] if b["id"] == repeat["selected_body"])
    atoms = _heavy_atoms(library, selected["model"])
    rows = template_breaks(repeat, selected["chain_ids"], atoms)
    assert len(rows) == 6  # two apparent continuations on each arm of this synthetic register
    assert all(row["donor"][0] != row["acceptor"][0] for row in rows)
    assert all(row["template_O3_P_A"] == pytest.approx(1.6) for row in rows)


def test_copying_an_internal_phosphate_can_put_it_across_the_one_centre_nick():
    from nasolve.pre_mr_repeat_images import template_breaks

    repeat = {"bodies": ["first", "second", "third"], "sites": [
        {"side": "A", "slot": 1, "base": "A", "physical_sites": [["G", 2], ["G", 4], ["G", 6]]},
        {"side": "A", "slot": 2, "base": "C", "physical_sites": [["G", 3], ["G", 5], ["G", 1]]},
    ]}
    atoms = {("D", 2, "", "DA", "O3'", "O"): [0, 0, 0], ("D", 3, "", "DC", "P", "P"): [1.6, 0, 0]}
    assert template_breaks(repeat, {"G": "D"}, atoms) == [
        {"body": "third", "donor": ["G", 6], "acceptor": ["G", 1], "acceptor_is_physical_5prime": True,
         "representative_has_P": True, "template_O3_P_A": 1.6}
    ]


def test_orbit_uses_the_donor_image_in_the_phosphate_frame(library, tmp_path):
    import gemmi
    from nasolve.pre_mr import _reference
    from nasolve.pre_mr_repeat_images import measure_repeat_orbits
    from nasolve.cif_phosphate_image import inspect_phosphate_image

    descriptor = library / "origin" / "repeat.json"
    descriptor.parent.mkdir()
    assert make_repeat(library, descriptor) == 0
    repeat = json.loads(descriptor.read_bytes())
    manifest = json.loads((library / "parts.json").read_bytes())
    body = next(b for b in manifest["bodies"] if b["id"] == repeat["selected_body"])
    search_body = library / (body["id"] + ".pdb")
    model = library / "placed.pdb"
    header = "CRYST1   60.000   60.000   90.000  90.00  90.00 120.00 P 3           3\n"
    model.write_text(header + search_body.read_text())
    pose = {"asu_repeat": True, "bodies": [{"library_body": body["id"], "chain_ids": body["chain_ids"]}],
            "sources": {"repeat.json": _reference(descriptor, library)}, "model": _reference(model, library),
            "map_frame": {"same_input_cell": True, "same_input_setting": True,
                          "cell": [60, 60, 90, 90, 90, 120], "space_group": "P 3"},
            "strand_crossings": manifest["strand_crossings"]}
    result = measure_repeat_orbits(library, pose)
    by_site = {tuple(site): row["physical_sites"][0] for row in repeat["sites"] for site in row["physical_sites"]}
    for operation in result["by_operation"]:
        powers = [gemmi.Op(name) for name in operation["images"]]
        for edge, distance, reading in zip(result["edges"], operation["distances_A"], operation["phosphates"], strict=True):
            strand, n = edge["strand"], edge["after"]
            donor = by_site[strand, n]
            acceptor = by_site[strand, n + 1]
            relative = powers[edge["acceptor_image"]].inverse().combine(powers[edge["donor_image"]])
            measured = inspect_phosphate_image(model, phosphate=f"{body['chain_ids'][acceptor[0]]}:{acceptor[1]}",
                o3=f"{body['chain_ids'][donor[0]]}:{donor[1]}", o3_image=relative.triplet(), all_phosphate_angles=True)
            assert reading["donor_image_relative_to_phosphate"] == relative.triplet()
            assert measured["distance_A"] == pytest.approx(distance, abs=1e-6)
            assert len(reading["angles_degrees"]) == 8
            assert reading["angles_degrees"]["O3'-P-OP1"] == measured["coordinate_angles_degrees"]["O3'-P-OP1"]
            assert reading["phosphate_atoms"]["OP3"] is None


def test_reopened_parts_verify_the_actual_atoms_even_when_file_hashes_agree(library, tmp_path):
    from nasolve.pre_mr_parts import parts_source, verify_parts_source

    path = library / "body_001.pdb"
    rows = path.read_text().splitlines(keepends=True)
    missing = next(i for i,row in enumerate(rows) if row.startswith("ATOM") and row[12:16].strip() == "OP2")
    path.write_text("".join(rows[:missing] + rows[missing+1:]))
    manifest = json.loads((library / "parts.json").read_bytes())
    body = manifest["bodies"][0]
    body["model"]["sha256"] = sha256(path.read_bytes()).hexdigest()
    raw = json.dumps(manifest).encode()
    proof = parts_source(manifest, raw, [body])
    with pytest.raises(ValueError, match="atom inventory"):
        verify_parts_source(proof, raw, target=library / "target.txt", layout=library / "layout.json", models=[path])


def test_paired_core_preserves_parent_end_chemistry_and_full_asu_scattering(library, tmp_path):
    from nasolve.pre_mr import verify_search

    folder = tmp_path / "core-search"
    args = ["premr", "prepare", "--parts", str(library), "--body", "body_003",
            "--work-mtz", str(work_mtz(tmp_path/"p1.mtz")), "--paired-core", "2", "4", "--out", str(folder)]
    assert main(args) == 0
    record = verify_search(folder)
    assert record["schema"] == "nasolve.pre-mr-search/3"
    assert record["paired_core"]["axis"] == "F"
    assert record["paired_core"]["axis_range"] == [2, 4]
    assert record["bodies"][0]["nucleotides"] == 6
    assert record["target_nucleotides"] == 36 and "nres = 36" in (folder/"phaser.eff").read_text()
    original = (library/"body_003.pdb").read_bytes()
    assert (folder/"origin/complete-body.pdb").read_bytes() == original
    lines = (folder/"inputs/body_001.pdb").read_bytes().splitlines()
    selected = [line for line in lines if line.startswith(b"ATOM")]
    assert all(line in original.splitlines() for line in selected)
    axis = json.loads((library/"parts.json").read_bytes())["bodies"][2]["chain_ids"]["F"].encode()
    first = [line[12:16].strip() for line in selected if line[21:22] == axis and int(line[22:26]) == 2]
    assert {b"P", b"OP1", b"OP2"} <= set(first)
    moved = folder.rename(tmp_path/"relocated")
    library.parent.rename(tmp_path/"old-source-gone")
    assert verify_search(moved)["paired_core"] == record["paired_core"]
    saved = json.loads((moved/"setup.json").read_bytes())
    saved["paired_core"]["axis_range"].reverse()
    (moved/"setup.json").write_text(json.dumps(saved))
    assert main(["premr", "verify", str(moved)]) == 2


def test_paired_core_uses_only_an_explicitly_selected_physical_axis(library, tmp_path):
    flags = str(work_mtz(tmp_path/"p1.mtz"))
    base = ["premr", "prepare", "--parts", str(library), "--work-mtz", flags, "--paired-core"]
    for i, (lo, hi, extra) in enumerate([(1, 2, []), (0, 2, ["--body", "body_003"]),
                                         (3, 1, ["--body", "body_003"]), (5, 9, ["--body", "body_003"])]):
        out = tmp_path/f"bad-core-{i}"
        assert main([*base, str(lo), str(hi), *extra, "--out", str(out)]) == 2
        assert not (out/"setup.json").exists()


def test_paired_core_cannot_promote_a_drawn_overhang_to_a_base_pair(tmp_path, monkeypatch):
    from nasolve import pre_mr_parts as parts
    from .test_pre_mr_parts import layout

    target = tmp_path / "target.txt"
    target.write_text("A = GACT\nB = GT\n")
    card = tmp_path / "layout.json"
    card.write_text(json.dumps(layout(target.read_bytes(), ["A"], [[["A", 2, 3], ["B", 2, 1]]])))
    monkeypatch.setattr(parts, "_templates", coot_templates)
    monkeypatch.setattr(parts, "installation_from_candidate", lambda _: SimpleNamespace(version="test", executable=card))
    source = tmp_path / "parts"
    parts.build_parts(target, card, source, coot=card)
    packet = tmp_path / "unpaired"
    args = ["premr", "prepare", "--parts", str(source), "--body", "body_001",
            "--work-mtz", str(work_mtz(tmp_path / "work.mtz")), "--paired-core"]
    assert main([*args, "1", "3", "--out", str(packet)]) == 2
    assert not (packet / "setup.json").exists()
    assert main([*args, "2", "3", "--out", str(tmp_path / "paired")]) == 0


def test_pose_outputs_keep_another_writers_file_and_undo_partial_publication(tmp_path, monkeypatch):
    import os
    from nasolve.pre_mr_pose import write_new_outputs

    coordinates = tmp_path / "projected.pdb"
    report = tmp_path / "pose.json"
    real_link = os.link

    def other_writer_finishes_first(source, destination):
        if destination == report:
            report.write_text("another completed report")
        real_link(source, destination)

    monkeypatch.setattr(os, "link", other_writer_finishes_first)
    with pytest.raises(ValueError, match="already exists"):
        write_new_outputs([(coordinates, b"one projection"), (report, b"one report")])
    assert report.read_text() == "another completed report"
    assert not coordinates.exists()


def test_core_pose_separates_scored_atoms_and_projected_phosphate_geometry(library, tmp_path, monkeypatch):
    import gemmi
    from .test_pre_mr_placements import install_test_launcher

    descriptor = tmp_path / "repeat.json"
    assert make_repeat(library, descriptor) == 0
    mtz = work_mtz(tmp_path/"p3.mtz")
    table = gemmi.read_mtz_file(str(mtz))
    table.spacegroup = gemmi.find_spacegroup_by_name("P 3")
    table.set_cell_for_all(gemmi.UnitCell(60, 60, 90, 90, 90, 120))
    table.write_to_file(str(mtz))
    folder = tmp_path/"packet"
    assert main(["premr", "prepare", "--parts", str(library), "--asu-repeat", str(descriptor),
                 "--paired-core", "3", "4", "--work-mtz", str(mtz), "--out", str(folder)]) == 0
    assert "nres = 12" in (folder/"phaser.eff").read_text()
    install_test_launcher(tmp_path, monkeypatch, "rigid-triangle")
    assert main(["premr", "run", str(folder)]) == 0
    model = folder/"searches/run_001/PHASER.2.pdb"
    native_hash = sha256(model.read_bytes()).hexdigest()
    assert main(["premr", "verify", str(folder), "--run", "1"]) == 0
    folder = folder.rename(tmp_path/"relocated")
    library.parent.rename(tmp_path/"archived-inputs")
    projected = tmp_path/"projected.pdb"
    report = tmp_path/"pose.json"
    cmd = ["premr", "pose", str(folder), "--run", "1", "--rank", "2", "--repeat-orbits"]
    assert main([*cmd, "--project-arm", str(projected), "--out", str(report)]) == 0
    pose = json.loads(report.read_bytes())
    assert pose["schema"] == "nasolve.pre-mr-pose/3"
    assert pose["model"]["sha256"] == native_hash and pose["bodies"][0]["nucleotides"] == 4
    assert pose["projection"]["parent_nucleotides"] == 12
    assert pose["projection"]["scored_core_nucleotides"] == 4
    assert pose["projection"]["model_sha256"] == sha256(projected.read_bytes()).hexdigest()
    assert pose["repeat_orbits"]["coordinate_basis"] == "rigid_projection_from_scored_core"
    assert pose["repeat_orbits"]["measured_model_sha256"] == pose["projection"]["model_sha256"]
    assert any(e.get("coverage") == "outside_scored_core" for row in pose["strand_crossings"]
               for e in [row["donor"], row["acceptor"]])
    assert sha256((folder/"searches/run_001/PHASER.2.pdb").read_bytes()).hexdigest() == native_hash
    assert main([*cmd, "--project-arm", str(projected)]) == 2
    assert main([*cmd, "--project-arm", str(folder/"origin/new-model.pdb")]) == 2


def test_unequal_open_strand_cannot_be_used_as_a_repeat(library, tmp_path):
    from nasolve.pre_mr_repeat import describe_repeat
    from nasolve.pre_mr_parts import select_parts

    target, _, proof = select_parts(library, None)
    # Change the two complementary bases together. Pairing remains valid while the labelled repeat changes.
    alt = tmp_path / "target.txt"
    alt.write_text(target.read_text().replace("B = ACTCGA","B = TCTCGA").replace("A = TCGT","A = TCGA"))
    card = json.loads((library / "layout.json").read_bytes())
    card["target_sha256"] = sha256(alt.read_bytes()).hexdigest()
    layout = tmp_path / "layout.json"
    layout.write_text(json.dumps(card))
    with pytest.raises(ValueError, match="three equivalent arms"):
        describe_repeat(alt, layout, proof, "G")


def test_design_guidance_checks_the_materialized_arms_and_keeps_an_untrusted_library_in_review(library):
    from nasolve.pre_mr_repeat import design_repeat_guidance

    result = design_repeat_guidance(library, centre="G")
    assert result["status"] == "THREEFOLD_DESIGN"
    assert (result["repeat_nucleotides"], result["whole_nucleotides"]) == (12, 36)
    assert [entry["physical_position"] for entry in result["centre_occurrences"]] == [1, 3, 5]
    changed = library / "body_001.pdb"
    changed.write_bytes(changed.read_bytes() + b"REMARK changed coordinates file\n")
    with pytest.raises(ValueError, match="differ from the checked construction"):
        design_repeat_guidance(library, centre="G")
