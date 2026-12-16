"""The drawn chemical route must bind to the actual, single placed crystal body."""
import json
from hashlib import sha256

import pytest

from nasolve.cli import main
from .test_pre_mr_slice import shared, library, command, read


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def frozen_phaser(folder, cut):
    """Tiny, explicit one-body native-file fixture, including a measured work amplitude and a map."""
    import gemmi
    import numpy as np
    model = folder / "Model"
    phaser = folder / "Phaser"
    model.mkdir(parents=True)
    phaser.mkdir()
    raw = (cut / "model.pdb").read_bytes()
    (model / "input_model.pdb").write_bytes(raw)
    (folder / "nasolve.input.txt").write_bytes((cut / "nasolve.txt").read_bytes())
    pdb = phaser / "mr_solution.pdb"
    header = b"REMARK ENSEMBLE nasolve_model EULER 0 0 0 FRAC 0 0 0\nCRYST1   90.000   90.000   75.000  90.00  90.00 120.00 R 3           9\n"
    pdb.write_bytes(header + raw)
    work = folder.parent / "work.mtz"
    def mtz(path, columns, values):
        m = gemmi.Mtz(with_base=True)
        m.spacegroup = gemmi.find_spacegroup_by_name("R 3:H")
        m.set_cell_for_all(gemmi.UnitCell(90, 90, 75, 90, 90, 120))
        m.add_dataset("measurements")
        for name, kind in columns:
            m.add_column(name, kind)
        m.set_data(np.array([[1, 1, 0, 13, 1.2, *values]], dtype=np.float32))
        m.write_to_file(str(path))
    amp = [("F", "F"), ("SIGF", "Q")]
    mtz(work, amp, [])
    maps = phaser / "mr_solution.mtz"
    mtz(maps, [*amp, ("FWT", "F"), ("PHWT", "P")], [8, 70])
    result = {"status": "MR_REVIEW", "mode": "nonstandard", "inputs": {"model_sha256": digest(cut/"model.pdb"),
              "reflections_sha256": digest(work)}, "execution": {"phaser": {"return_code": 0,
              "ensemble_count": 1, "search_copies": 1, "ensemble_id": "nasolve_model",
              "solution_pdb_sha256": digest(pdb), "solution_mtz_sha256": digest(maps),
              "best_tfz": 7.2, "best_llg": 80}}}
    (folder/"report.json").write_text(json.dumps(result))
    return work


def route(cut, parts, run, work, out, *args):
    return main(["premr", "junctions", "--slice", str(cut), "--parts", str(parts), "--automr-run", str(run),
                 "--work-mtz", str(work), "--out", str(out), *args])


def test_whole_image_junctions_bind_model_physical_ends_and_search_even_after_relocation(shared, tmp_path):
    cut = tmp_path / "slice"
    assert command(shared, cut, "--junction", "A:2", "--after-slot", "3") == 0
    run = tmp_path / "old" / "ordinary"
    work = frozen_phaser(run, cut)
    run = run.rename(tmp_path / "relocated")
    review = tmp_path / "images"
    assert route(cut, shared, run, work, review) == 0
    poses = json.loads((review / "junctions.json").read_bytes())
    assert poses["observations"]["matching"] == 1
    assert isinstance(poses["mixed_template_adjacencies"], list)
    assert not (review/"continuations.json").exists()
    g = poses["images"]["by_operation"][0]["generator"]
    out = tmp_path / "declared"
    assert route(cut, shared, run, work, out, f"--generator={g}") == 0
    ans = json.loads((out/"junctions.json").read_bytes())
    cont = json.loads((out/"continuations.json").read_bytes())
    assert ans["measured_model_sha256"] == digest(run/"Phaser/mr_solution.pdb")
    assert ans["physical_ends"] == read(cut)["ends"]
    assert ans["cut_protection"]["boundary_conflicts"] == read(cut)["cut_conflicts"]
    assert len(ans["physical_seams"]) == len(read(cut)["seams"])
    assert len(ans["design_crossovers"]) == len(read(cut)["design_crossovers"])
    assert all("distance_A" in edge and "operator" in edge for edge in ans["physical_seams"])
    assert all(len(row["represented_edges"]) == 3 for row in ans["complete_continuations"])
    assert len(cont) == len(ans["complete_continuations"])
    from nasolve.refinement_junctions import _birch_group
    placed = run / "Phaser/mr_solution.pdb"
    assert _birch_group(ans, placed, out) == cont
    for field, value in [("measured_model_sha256", "0"*64), ("registered_graph_sha256", "1"*64),
                         ("operators", []), ("complete_continuations", [])]:
        with pytest.raises(ValueError):
            _birch_group({**ans, field: value}, placed, out)
    for field, value in [("target_image", 8), ("distance_A", 0.1), ("operator", "x,y,z")]:
        changed = [{**ans["physical_seams"][0], field: value}, *ans["physical_seams"][1:]]
        with pytest.raises(ValueError):
            _birch_group({**ans, "physical_seams": changed}, placed, out)
    assert all((out/name).is_file() for name in ("registration.json","discovery.json"))
    assert all(e["from"]!="G:6" or e["to"]!="G:1" for e in ans["physical_seams"])
    assert route(cut, shared, run, work, out, f"--generator={g}") == 2


def test_never_register_a_partial_orbit_or_a_tampered_placed_body(shared, tmp_path):
    cut = tmp_path/"duplex"
    assert command(shared,cut)==0
    run = tmp_path/"one"/"ordinary"
    work=frozen_phaser(run,cut)
    images=tmp_path/"images"
    assert route(cut,shared,run,work,images)==0
    g=json.loads((images/"junctions.json").read_bytes())["images"]["by_operation"][0]["generator"]
    dest=tmp_path/"with-nick"
    assert route(cut,shared,run,work,dest,f"--generator={g}")==0
    ans=json.loads((dest/"junctions.json").read_bytes())
    assert any(len(q["represented_edges"])<3 for q in ans["incomplete_continuations"])
    from nasolve.refinement_junctions import _birch_group
    with pytest.raises(ValueError, match="complete measured"):
        _birch_group(ans, run/"Phaser/mr_solution.pdb", dest)
    assert all(len(q["represented_edges"])==3 for q in ans["complete_continuations"])
    assert route(cut,shared,run,work,tmp_path/"screw","--generator=-y,x-y,z+1/3")==2
    assert not (tmp_path/"screw").exists()
    (run/"Phaser/mr_solution.pdb").write_bytes((run/"Phaser/mr_solution.pdb").read_bytes()+b"\n")
    assert route(cut,shared,run,work,tmp_path/"stale")==2
    assert not (tmp_path/"stale").exists()


def test_junction_register_replays_input_intent_and_observations(shared, tmp_path):
    cut = tmp_path/"slice"
    card = tmp_path/"modifications.txt"
    card.write_text("[automr]\nmode = nonstandard\n[mutations]\nD:1 = ATL\n")
    assert command(shared,cut,"--mutation-card",str(card))==0
    run=tmp_path/"two"/"ordinary"
    work=frozen_phaser(run,cut)
    assert route(cut,shared,run,work,tmp_path/"missing-card")==2
    assert route(cut,shared,run,work,tmp_path/"verified","--mutation-card",str(card))==0
    report=read(cut)
    report["seams"][0]["target_image"]=(report["seams"][0]["target_image"]+1)%3
    (cut/"slice.json").write_text(json.dumps(report))
    assert route(cut,shared,run,work,tmp_path/"stale","--mutation-card",str(card))==2
    assert not (tmp_path/"stale").exists()


@pytest.mark.parametrize("changed", ["nonrigid", "amplitudes", "invalid-report"])
def test_rejects_incompatible_native_content_even_with_fresh_file_hashes(shared, tmp_path, changed):
    import gemmi

    cut = tmp_path / "cut"
    run = tmp_path / "dataset" / "ordinary"
    assert command(shared, cut) == 0
    work = frozen_phaser(run, cut)
    report = json.loads((run / "report.json").read_bytes())
    native = report["execution"]["phaser"]
    if changed == "nonrigid":
        path = run / "Phaser/mr_solution.pdb"
        rows = path.read_text().splitlines(keepends=True)
        index = next(i for i, row in enumerate(rows) if row.startswith("ATOM  "))
        row = rows[index]
        rows[index] = row[:30] + f"{float(row[30:38]) + 1:8.3f}" + row[38:]
        path.write_text("".join(rows))
        native["solution_pdb_sha256"] = digest(path)
    elif changed == "amplitudes":
        path = run / "Phaser/mr_solution.mtz"
        mtz = gemmi.read_mtz_file(str(path))
        mtz.column_with_label("F").array[0] += 1
        mtz.write_to_file(str(path))
        native["solution_mtz_sha256"] = digest(path)
    else:
        report = []
    (run / "report.json").write_text(json.dumps(report))
    out = tmp_path / "incompatible"
    assert route(cut, shared, run, work, out) == 2
    assert not out.exists()


def test_close_template_bond_can_represent_a_real_nick_in_one_physical_copy():
    from nasolve.pre_mr_junctions import _mixed_template_adjacencies

    source = {"ends": {"G": ["G:1", "G:51"]}, "representatives": [
        {"model_site": "X:35", "physical_sites_by_image": ["G:35", "G:1", "G:18"]},
        {"model_site": "X:34", "physical_sites_by_image": ["G:34", "G:51", "G:17"]},
        {"model_site": "X:33", "physical_sites_by_image": ["G:33", "G:50", "G:16"]},
    ]}
    coords = {("X:34", "O3'"): (0, 0, 0), ("X:35", "P"): (1.60, 0, 0)}
    row, = _mixed_template_adjacencies(source, coords)
    assert (row["model_from"], row["model_to"], row["distance_A"]) == ("X:34", "X:35", 1.60)
    assert [(e["image"], e["from"], e["to"], e["relation"]) for e in row["physical_copies"]] == [
        (0, "G:34", "G:35", "consecutive"),
        (1, "G:51", "G:1", "across_declared_ends"),
        (2, "G:17", "G:18", "consecutive"),
    ]
    assert _mixed_template_adjacencies(source, {})[0]["distance_A"] is None


def make_ranked_slice(tmp_path, monkeypatch, shared, *, other_composition=False, subset=False, cut=None):
    import gemmi
    import numpy as np
    from nasolve.automr_input import read_intent
    from .test_pre_mr import work_mtz
    from .test_pre_mr_placements import install_test_launcher

    if cut is None:
        cut = tmp_path / "crossing"
        assert command(shared, cut, "--junction", "auto") == 0
        assert read(cut)["mode"] == "junction_slice"
    strands = read_intent(cut / "nasolve.txt").sequences
    # Composition can be supplied as one equivalent fragment; the drawing is
    # still the authority for physical strand identities and connectivity.
    bases = "".join(strands.values())
    target = tmp_path / "composition.txt"
    target.write_text("Q = " + ("A" * len(bases) if other_composition else bases) + "\n")
    work = work_mtz(tmp_path / "work.mtz")
    table = gemmi.read_mtz_file(str(work))
    table.spacegroup = gemmi.find_spacegroup_by_name("P 3")
    table.set_cell_for_all(gemmi.UnitCell(60, 60, 90, 90, 90, 120))
    table.set_data(np.array([[1, 2, 3, 10, 1], [1, 2, 4, 8, 1]], dtype="float32"))
    table.write_to_file(str(work))
    packet = tmp_path / "numbered"
    assert main(["premr", "prepare", "--target-sequences", str(target), "--model", str(cut / "model.pdb"),
                 "--work-mtz", str(work), "--keep-placements", "4", "--out", str(packet)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "rigid-triangle", subset=subset)
    assert main(["premr", "run", str(packet)]) == 0
    return cut, packet


def test_review_all_written_ranks_preserves_alternatives(shared, tmp_path, monkeypatch):
    cut, packet = make_ranked_slice(tmp_path, monkeypatch, shared)
    original = (packet / "searches/run_001/result.json").read_bytes()
    args = ["premr", "junctions", "--packet", str(packet), "--run", "1", "--slice", str(cut),
            "--parts", str(shared), "--all-ranks"]
    out = tmp_path / "comparison"
    assert main([*args, "--out", str(out)]) == 0
    report = json.loads((out / "all-ranks.json").read_bytes())
    native = json.loads(original)
    assert report["selected_rank"] is None
    assert report["summary_only"] == native["summary_only"]
    assert report["unprinted_ranks"] == native.get("unprinted_ranks")
    assert len(report["placements"]) == len(native["placements"]) == 2
    assert report["result_sha256"] == sha256(original).hexdigest()
    for result, row in zip(report["placements"], native["placements"], strict=True):
        assert result["ranked_search"]["rank"] == row["rank"]
        assert result["measured_model_sha256"] == row["model"]["sha256"]
        assert len(result["images"]["by_operation"]) == 2
        assert result["physical_ends"] == read(cut)["ends"]
        assert "complete_continuations" not in result
    assert not (out / "continuations.json").exists()
    assert main([*args, "--generator=x,y,z", "--out", str(tmp_path / "invalid")]) == 2
    assert not (tmp_path / "invalid").exists()
    assert (packet / "searches/run_001/result.json").read_bytes() == original


def test_junctions_follow_the_requested_written_rank_after_relocation(shared, tmp_path, monkeypatch):
    cut, packet = make_ranked_slice(tmp_path, monkeypatch, shared)
    packet = packet.rename(tmp_path / "relocated")
    result_file = packet / "searches/run_001/result.json"
    original = result_file.read_bytes()
    run = json.loads(original)
    opts = ["premr", "junctions", "--slice", str(cut), "--parts", str(shared),
            "--packet", str(packet), "--run", "1"]
    first = tmp_path / "first-rank"
    assert main([*opts, "--rank", "1", "--out", str(first)]) == 0
    first_report = json.loads((first / "junctions.json").read_bytes())
    generator = first_report["images"]["by_operation"][0]["generator"]
    second = tmp_path / "second-rank"
    assert main([*opts, "--rank", "2", "--out", str(second)]) == 0
    second_report = json.loads((second / "junctions.json").read_bytes())
    for report, rank in ((first_report,1), (second_report,2)):
        placed = run["placements"][rank-1]
        assert report["schema"] == "nasolve.pre-mr-junctions/2"
        assert report["ranked_search"]["rank"] == rank and report["ranked_search"]["run"] == 1
        assert report["ranked_search"]["result_sha256"] == digest(result_file)
        assert report["source_sha256"] == digest(cut / "model.pdb")
        assert report["measured_model_sha256"] == placed["model"]["sha256"]
        assert report["map_sha256"] == placed["map"]["sha256"]
        assert report["observations"]["status"] == "EXACT"
        assert report["images"]["criterion"] == "smallest maximum physical seam distance per threefold operation"
    assert first_report["measured_model_sha256"] != second_report["measured_model_sha256"]
    chosen = tmp_path / "inspect-only"
    assert main([*opts, "--rank", "1", "--out", str(chosen), f"--generator={generator}"]) == 0
    data = json.loads((chosen/"junctions.json").read_bytes())
    assert data["native_refinement_run"] is False and data["physical_ends"] == read(cut)["ends"]
    assert all(len(row["represented_edges"]) == 3 for row in data["complete_continuations"])
    assert result_file.read_bytes() == original


@pytest.mark.parametrize("mismatch", ["other-slice", "composition", "rank", "subset", "work", "original", "packet-output"])
def test_ranked_junction_review_requires_the_same_body_and_observations(shared, tmp_path, monkeypatch, mismatch):
    cut, packet = make_ranked_slice(tmp_path, monkeypatch, shared, other_composition=mismatch == "composition",
                                   subset=mismatch == "subset")
    if mismatch == "other-slice":
        cut = tmp_path/"uncut"
        assert command(shared,cut) == 0
    options = []
    if mismatch == "work":
        decoy = tmp_path / "unrelated.mtz"
        decoy.write_bytes(b"not the submitted observations")
        options = ["--work-mtz", str(decoy)]
    if mismatch == "original":
        options = ["--observed-mtz", str(tmp_path / "work.mtz")]
    if mismatch == "subset":
        recorded = json.loads((packet / "searches/run_001/result.json").read_bytes())
        assert recorded["placements"][0]["map_frame"]["work_observations"]["status"] == "SUBSET"
    out = (packet if mismatch == "packet-output" else tmp_path) / "mistaken-readback"
    code = main(["premr", "junctions", "--slice", str(cut), "--parts", str(shared), "--packet", str(packet),
                 "--run", "1", "--rank", "3" if mismatch == "rank" else "1", "--out", str(out), *options])
    assert code == 2
    assert not out.exists()


def test_complete_slice_can_enter_an_ordinary_run_at_its_written_rank(shared, tmp_path, monkeypatch):
    import shutil
    import gemmi
    import numpy as np
    from .helpers import make_dataset
    from nasolve.postmr import _solution_model
    from nasolve.pre_mr_handoff import received_selection
    from nasolve.run_context import resolve_artifact_path

    cut, packet = make_ranked_slice(tmp_path, monkeypatch, shared)
    dataset = make_dataset(tmp_path / "ordinary", include_model=False)
    for name in ("model.pdb", "nasolve.txt"):
        shutil.copyfile(cut / name, dataset / name)
    original = dataset / "staraniso-alldata.mtz"
    table = gemmi.read_mtz_file(str(tmp_path / "work.mtz"))
    table.add_column("Held", "I")
    table.set_data(np.array([[1,2,3,10,1,3], [1,2,4,8,1,2], [1,2,5,9,2,0]], dtype="float32"))
    table.write_to_file(str(original))
    call = ["premr", "handoff", str(packet), "--run", "1", "--rank", "2", "--dataset", str(dataset),
            "--free-label", "Held", "--test-flag-value", "0"]
    # Whole physical DNA and a representational cut require different evidence.
    assert main(call) == 2
    assert main([*call, "--slice", str(cut)]) == 2
    assert main([*call, "--generator=x,y,z"]) == 2
    assert not (dataset / "AutoMR").exists()
    inspect = tmp_path / "unselected-images"
    assert main(["premr", "junctions", "--slice", str(cut), "--parts", str(shared), "--packet", str(packet),
                 "--run", "1", "--rank", "2", "--out", str(inspect)]) == 0
    generator = json.loads((inspect / "junctions.json").read_bytes())["images"]["by_operation"][0]["generator"]
    assert main([*call, "--slice", str(cut), "--parts", str(shared), f"--generator={generator}"]) == 4  # Fixture rank 2 has TFZ 5.4.
    run = dataset / "AutoMR/run_001"
    report = json.loads((run / "report.json").read_bytes())
    receipt = json.loads((run / "Phaser/premr-placement.json").read_bytes())
    assert report["status"] == "MR_FAILED"
    assert receipt["schema"] == "nasolve.pre-mr-handoff/2"
    assert receipt["chemistry"]["kind"] == "drawing_slice"
    assert receipt["chemistry"]["design"]["representatives"] == read(cut)["representatives"]
    review = receipt["chemistry"]["junctions"]
    assert review["ranked_search"]["rank"] == 2 and review["physical_ends"] == read(cut)["ends"]
    placed = packet / "searches/run_001/PHASER.2.pdb"
    assert _solution_model(run, report).read_bytes() == placed.read_bytes()
    stitch = tmp_path / "stitch"
    assert main(["premr", "stitch-register", "--target-sequences", str(shared / "target.txt"),
                 "--layout", str(shared / "layout.json"), "--after", "A:2", "--out", str(stitch)]) == 0
    stitch = stitch.rename(tmp_path / "relocated-stitch")
    for source in (packet, shared, cut):
        source.rename(source.with_name(source.name + "-offline"))
    dataset = dataset.rename(tmp_path / "relocated")
    run = dataset / "AutoMR/run_001"
    data = resolve_artifact_path(receipt["original_observations"], run)
    assert received_selection(report, run, data).test_value == 0
    assert _solution_model(run, report).read_bytes() == (run / "Phaser/mr_solution.pdb").read_bytes()
    assert receipt["work_selection"]["withheld"] == 1 and receipt["work_selection"]["work"] == 2

    from nasolve.checkpoints import add_checkpoint, read_registry

    prepared = run / "PostMR/Model/prepared.pdb"
    prepared.parent.mkdir(parents=True)
    shutil.copyfile(run / "Phaser/mr_solution.pdb", prepared)
    report.update(stage="postmr", postmr={"status": "POSTMR_READY", "prepared_model": str(prepared),
                                          "prepared_sha256": digest(prepared), "restraints": []})
    (run / "report.json").write_text(json.dumps(report))
    # The transferred review carries its drawing directly, without three loose registration files.
    from nasolve.refinement_junctions import _birch_group, _handoff
    from nasolve.checkpoints import resolve_checkpoint
    stage = tmp_path / "handoff-registration"
    stage.mkdir()
    _, registry = read_registry(run)
    start = resolve_checkpoint(registry, "postmr")
    receipt_path = run / "Phaser/premr-placement.json"
    rebuilt = _handoff(receipt_path, run, start, prepared, stage)
    assert _birch_group(rebuilt, prepared, stage) == json.loads((stage / "continuations.json").read_bytes())
    detached = tmp_path / "premr-placement.json"
    detached.write_bytes(receipt_path.read_bytes())
    with pytest.raises(ValueError, match="original drawing-slice handoff"):
        _handoff(detached, run, start, prepared, stage)
    # A valid model and unchanged receipt cannot vouch for a replaced placed map.
    placed_map = resolve_artifact_path(report["execution"]["phaser"]["solution_mtz"], run)
    original_map = placed_map.read_bytes()
    placed_map.write_bytes(original_map + b"changed")
    with pytest.raises(ValueError, match="original drawing-slice handoff"):
        _handoff(receipt_path, run, start, prepared, stage)
    placed_map.write_bytes(original_map)
    # The audit must follow an imported coordinate change without refitting it or choosing another image.
    rows = prepared.read_text().splitlines(keepends=True)
    i = next(i for i, line in enumerate(rows) if line.startswith("ATOM") and line[12:16].strip() == "O3'")
    rows[i] = rows[i][:30] + f"{float(rows[i][30:38])+0.75:8.3f}" + rows[i][38:]
    # Move only the acceptor oxygen to expose an attachment change independently of O3′–P.
    for j, line in enumerate(rows):
        if line.startswith("ATOM") and line[12:16].strip() == "O5'":
            rows[j] = line[:30] + f"{float(line[30:38])+2.1:8.3f}" + line[38:]
    moved = tmp_path / "moved.pdb"
    moved.write_text("".join(rows))
    node = add_checkpoint(run, name="manual change", parent="postmr", model=moved)
    path = tmp_path / "geometry.json"
    argv = ["premr", "checkpoint-geometry", str(run), "--checkpoint", node.checkpoint_id, "--out", str(path)]
    assert main(argv) == 0
    audit = json.loads(path.read_bytes())
    design = receipt["chemistry"]["design"]
    assert audit["checkpoint"]["id"] == node.checkpoint_id and audit["checkpoint"]["model_sha256"] == digest(moved)
    assert audit["operators"] == review["operators"]
    assert len(audit["links"]) == design["coverage"]["physical_links"]
    assert all((e["from"], e["to"]) != ("G:6", "G:1") for e in audit["links"])
    for e in audit["links"]:
        assert int(e["to"].split(":")[1]) == int(e["from"].split(":")[1])+1
    assert any(e["placed_distance_A"] != e["distance_A"] for e in audit["links"])
    assert audit["work_selection"]["withheld"] == 1
    oxygen_path = tmp_path / "enclosures.json"
    assert main([*argv[:-1], str(oxygen_path), "--phosphate-enclosure"]) == 0
    enclosures = json.loads(oxygen_path.read_bytes())
    assert enclosures["schema"] == "nasolve.pre-mr-checkpoint-geometry/2"
    assert enclosures["links"] == audit["links"]
    groups = enclosures["crossover_phosphates"]
    assert sorted((e["from"], e["to"]) for e in audit["links"] if e["design_crossover"]) == sorted(
        (a, b) for group in groups for a, b in group["physical_links"])
    for group in groups:
        assert group["donor_image"] == gemmi.Op(group["phosphate_image"]).inverse().triplet()
        assert group["checkpoint"]["model_sha256"] == digest(moved)
        assert group["placed"]["model_sha256"] == digest(prepared)
        assert group["checkpoint"]["status"] in ("MEASURED", "UNASSESSED")
    traced_path = tmp_path / "resequenced-sites.json"
    request = [*argv[:-1], str(traced_path), "--stitch-register", str(stitch), "--offset", "1", "--phosphate-enclosure"]
    assert main(request) == 0
    traced = json.loads(traced_path.read_bytes())
    assert traced["schema"] == "nasolve.pre-mr-checkpoint-geometry/3"
    hypothesis = traced["stitch_hypothesis"]
    assert hypothesis["register_sha256"] == digest(stitch / "register.json")
    assert hypothesis["offset"] == 1 and hypothesis["coordinate_role"] == "MEASURED_UNDER_DECLARED_REGISTER"
    chosen = json.loads((stitch / "register.json").read_bytes())["alternatives"][2]
    assert hypothesis["changed_pairs"] == chosen["changed_pairs"]
    assert {r["from"] for r in traced["links"] if r["stitch_crossover"]} == set(chosen["all_crossovers_after"])
    assert {r["from"] for r in traced["links"] if r["design_crossover"]} != set(chosen["all_crossovers_after"])
    assert traced["crossover_phosphates"] == groups
    assert {a for row in hypothesis["crossover_phosphates"] for a,b in row["physical_links"]} == set(chosen["all_crossovers_after"])
    assert [r["distance_A"] for r in traced["links"]] == [r["distance_A"] for r in audit["links"]]
    assert all("angles_degrees" in r for r in traced["links"] if r["stitch_crossover"])
    assert not any("stitch_crossover" in r for r in audit["links"])
    assert audit["schema"] == "nasolve.pre-mr-checkpoint-geometry/1"
    assert not any("sugar_attachments_A" in r for r in [*audit["links"], *enclosures["links"], *traced["links"]])
    model_points = []
    for path in (prepared, moved):
        st = gemmi.read_structure(str(path))
        model_points.append((st.cell, {(f"{ch.name}:{res.seqid.num}", a.name): a.pos
                             for ch in st[0] for res in ch for a in res}))
    for stitching in (False, True):
        for oxygen in (False, True):
            geometry_path = tmp_path / f"sugars-{stitching}-{oxygen}.json"
            args = [*argv[:-1], str(geometry_path), "--sugar-attachments"]
            if stitching:
                args.extend(["--stitch-register", str(stitch), "--offset", "1"])
            if oxygen:
                args.append("--phosphate-enclosure")
            assert main(args) == 0
            geometry = json.loads(geometry_path.read_bytes())
            assert geometry["schema"] == "nasolve.pre-mr-checkpoint-geometry/4"
            assert ("stitch_hypothesis" in geometry) == stitching
            assert ("crossover_phosphates" in geometry) == oxygen
            if stitching:
                assert ("crossover_phosphates" in geometry["stitch_hypothesis"]) == oxygen
            original_links = traced["links"] if stitching else audit["links"]
            for row, original in zip(geometry["links"], original_links, strict=True):
                assert {k: v for k, v in row.items() if not k.endswith("sugar_attachments_A")} == original
                crossing = row["design_crossover"] or row.get("stitch_crossover", False)
                for field, (cell, points) in zip(("placed_sugar_attachments_A", "sugar_attachments_A"), model_points, strict=True):
                    assert (field in row) == crossing
                    if crossing:
                        donor, acceptor = row["source_site"], row["target_site"]
                        c3 = points[donor, "C3'"]
                        c5 = points[acceptor, "C5'"]
                        image = gemmi.Op(row["operator"])
                        transformed = image.apply_to_xyz(list(cell.fractionalize(c5)))
                        mate = cell.orthogonalize(gemmi.Fractional(*transformed))
                        assert row[field] == pytest.approx({
                            "C3'-O3'": c3.dist(points[donor, "O3'"]),
                            "O5'-C5'": c5.dist(points[acceptor, "O5'"]),
                            "C3'-C5'": c3.dist(mate),
                        })
                if crossing:
                    assert row["sugar_attachments_A"]["O5'-C5'"] != row["placed_sugar_attachments_A"]["O5'-C5'"]
    incomplete_args = [*argv[:-1], str(tmp_path / "incomplete-stitch.json")]
    assert main([*incomplete_args, "--stitch-register", str(stitch)]) == 2
    assert main([*incomplete_args, "--offset", "0"]) == 2
    from .test_pre_mr_stitch_register import drawing
    other = tmp_path / "other-stitch"
    other.mkdir()
    assert main([*drawing(other), "--after", "A:3", "--out", str(other / "packet")]) == 0
    assert main([*incomplete_args, "--stitch-register", str(other / "packet"), "--offset", "1"]) == 2
    assert not (tmp_path / "incomplete-stitch.json").exists()
    assert read_registry(run)[1]["current"] == "postmr"
    assert main(argv) == 2
    alien = tmp_path / "different-frame.pdb"
    alien.write_text(moved.read_text().replace("CRYST1   60.000", "CRYST1   61.000"))
    assert alien.read_bytes() != moved.read_bytes()
    wrong = add_checkpoint(run, name="other cell", parent="postmr", model=alien)
    assert main([*argv[:3], "--checkpoint", wrong.checkpoint_id, "--out", str(tmp_path / "wrong.json")]) == 2
    assert not (tmp_path / "wrong.json").exists()
    truncated = tmp_path / "missing-site.pdb"
    truncated.write_text("".join(rows[:i] + rows[i + 1:]))
    missing = add_checkpoint(run, name="missing atom", parent="postmr", model=truncated)
    assert main([*argv[:3], "--checkpoint", missing.checkpoint_id, "--out", str(tmp_path / "incomplete.json")]) == 2
    assert not (tmp_path / "incomplete.json").exists()


def test_sugar_measurements_keep_individually_available_distances():
    from nasolve.pre_mr_checkpoint_geometry import _crossover_geometry
    from nasolve.topostitch_transport import crystallographic_image

    row = {"source_site": "A:1", "target_site": "B:4"}
    points = {("A:1", "C3'"): (0, 0, 0), ("B:4", "O5'"): (3, 4, 0),
              ("B:4", "C5'"): (3, 2, 0)}
    identity = crystallographic_image((20, 20, 20, 90, 90, 90), "P 1", "x,y,z")
    measured = _crossover_geometry(row, points, identity, sugar_attachments=True)["sugar_attachments_A"]
    assert measured["C3'-O3'"] is None
    assert measured["O5'-C5'"] == pytest.approx(2.0)
    assert measured["C3'-C5'"] == pytest.approx(13**0.5)
