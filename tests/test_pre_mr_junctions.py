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
