"""Ranked Phaser outcomes remain associated with their own native model, map and search."""
import json
import sys
from types import SimpleNamespace

import pytest

from nasolve.cli import main
from .test_pre_mr import model, work_mtz


def prepared(tmp_path, keep=4):
    original = tmp_path/"starting-material"
    original.mkdir()
    seq = original/"seq.txt"
    seq.write_text("A = A\n")
    target = tmp_path/"trial"
    args = ["premr", "prepare", "--target-sequences", str(seq), "--model", str(model(original/"input.pdb")),
            "--work-mtz", str(work_mtz(original/"work.mtz")), "--out", str(target)]
    if keep is not None:
        args += ["--keep-placements", str(keep)]
    assert main(args) == 0
    return target


def install_test_launcher(tmp_path, monkeypatch, mode, *, subset=False, tested_groups=()):
    script = tmp_path/"test-Phaser"
    script.write_text("#!" + sys.executable + f"\n{mode = !r}\n{subset = !r}\n{tested_groups = !r}\n" + """
from pathlib import Path
import gemmi
import sys
root = Path("../..")
if mode == "failed":
    print("EXIT STATUS: FAILURE")
    sys.exit(1)
if mode == "wait":
    import time
    time.sleep(20)
for group_list in tested_groups:
    print("   Space Group(s) to be tested:")
    for group in group_list:
        print(f"     {group}")
    print()
if mode == "empty":
    print("EXIT STATUS: SUCCESS")
    sys.exit(0)
print("Version: 2.9.0")
if mode == "ordered":
    for rows in ([("body_001","*"),("body_002","")], [("body_002","*"),("body_001","")],
                 [("body_001","+"),("body_002","*")]):
        print("** Search Order (next search *) (placed +):")
        for i,(name,state) in enumerate(rows,1):
            print(f"**    #{i}   {name} {state}")
        print()
cap_cases = ("cap", "cap-missing-rank", "cap-wrong", "cap-unannounced")
if mode in cap_cases:
    print("** There were 6 solutions")
    print("** Pdb and/or Mtz files have been written with results for 2 of these solutions")
if mode in ("limited", "wrong-count"):
    print("** There were 3 solutions")
    written = 2 if mode == "limited" else 3
    print(f"** Pdb and/or Mtz files have been written with results for {written} of these solutions")
single = mode.startswith("single")
if single and mode != "single-no-declaration":
    print("** SINGLE solution")
for rank in ((1,) if single else (1, 2)):
    base = root/"inputs/body_001.pdb"
    score = f"RFZ=4 TFZ=* LLG={40-rank} TFZ=={7.4-rank:.1f}"
    if mode == "handoff":
        score = f"RFZ=4 TFZ=* LLG={40-rank} TFZ=={11.4-rank:.1f}"
    tx = 0.333 * rank
    pdb = Path(f"PHASER.{rank}.pdb")
    mtz = pdb.with_suffix(".mtz")
    pose = f"body_001 EULER {45 * rank:.2f} 0.00 0.00 FRAC {tx:.3f} 0.000 0.000"
    if mode.startswith("single-repeat") and mode != "single-repeat-unmarked":
        score += " +TNCS"
    pdb.write_text(f"REMARK  {score}\\nREMARK ENSEMBLE {pose}\\n"
                   "CRYST1   30.000   31.000   32.000  90.00  90.00  90.00 P 1           1\\n"
                   +base.read_text())
    if mode.startswith("single-repeat"):
        second = pose.replace("0.333", "0.633")
        text = pdb.read_text().replace("CRYST1", "REMARK ENSEMBLE "+second+"\\nCRYST1")
        atom = next(line for line in text.splitlines() if line.startswith("ATOM"))
        extra = atom[:21]+"B"+atom[22:30]+"  10.000"+atom[38:]
        if mode == "single-repeat-wrong":
            extra = extra.replace("C1'", "C2'")
        if mode != "single-repeat-partial":
            text = text.replace("END\\n", extra+"\\nEND\\n")
        pdb.write_text(text)
    if mode in ("rigid", "wrapped", "handoff", "rigid-triangle"):
        import math
        z = math.radians(45 * rank)
        lines = []
        for line in pdb.read_text().splitlines(keepends=True):
            if mode == "rigid-triangle" and line.startswith("CRYST1"):
                line = "CRYST1   60.000   60.000   90.000  90.00  90.00 120.00 P 3           3\\n"
            if line.startswith("ATOM  "):
                x, y = float(line[30:38]), float(line[38:46])
                cell_a = 60 if mode == "rigid-triangle" else 30
                line = (line[:30] + f"{math.cos(z)*x - math.sin(z)*y + tx*cell_a:8.3f}"
                        + f"{math.sin(z)*x + math.cos(z)*y:8.3f}" + line[46:])
            lines.append(line)
        pdb.write_text("".join(lines))
    table = gemmi.read_mtz_file(str(root/"inputs/work.mtz"))
    if subset:
        assert table.nreflections > 1
        table.set_data(table.array[:-1].copy())
    if mode == "other-data" and rank == 1:
        table.column_with_label("F").array[0] += 0.1
    table.add_column("FWT","F"); table.add_column("PHWT","P")
    table.columns[-2].array[:] = rank; table.columns[-1].array[:] = 90
    if mode == "empty-map" and rank == 1:
        table.columns[-1].array[:] = float("nan")
    if mode == "damaged-model" and rank == 1:
        pdb.write_bytes(pdb.read_bytes() + bytes([255]))
    if mode == "other-frame" and rank == 1:
        table.set_cell_for_all(gemmi.UnitCell(33,31,32,90,90,90))
        pdb.write_text(pdb.read_text().replace("30.000", "33.000", 1))
    if mode == "other-group" and rank == 1:
        table.spacegroup = gemmi.find_spacegroup_by_name("P -1")
        pdb.write_text(pdb.read_text().replace("P 1           1", "P -1          2", 1))
    if mode != "missing" or rank != 1:
        table.write_to_file(str(mtz))
    report_label = "Solution" if single else f"Solution #{rank}"
    print(f"** {report_label} written to PDB file:  {pdb.name}")
    filename = "PHASER.2.mtz" if mode == "single-wrong-file" else mtz.name
    print(f"** {report_label} written to MTZ file:  {filename}")
    if mode == "single-outside-section":
        print("CPU Time: 0 days")
    print(f"   {report_label} annotation (history):")
    if mode == "wrapped":
        print("   SOLU SET RFZ=4 TFZ=4 LLG=12 TFZ==4.1")
        print("    PAK=2 " + score)
    else:
        print("   SOLU SET " + score)
    print("   SOLU SPAC P 3" if mode == "rigid-triangle" else "   SOLU SPAC P 1")
    if mode == "wrapped":
        print("    LLG=999 TFZ==99")
    if mode == "swapped" and rank == 1:
        pose = pose.replace("45.00", "90.00")
    print("   SOLU 6DIM ENSE "+pose+" BFAC 0")
    if mode.startswith("single-repeat"):
        print("   SOLU 6DIM ENSE "+second+" BFAC 0")
    print()
if mode in cap_cases:
    if mode != "cap-unannounced":
        limit = 3 if mode == "cap-wrong" else 2
        print(f"   Annotation shown below for a maximum of a further {limit} solutions")
    for index in (3, 5 if mode == "cap-missing-rank" else 4):
        print(f"   Solution #{index} annotation (history):")
        print("   SOLU SET RFZ=4 TFZ=* LLG=23 TFZ==4.6")
        print("   SOLU SPAC P 1")
        print("   SOLU 6DIM ENSE body_001 EULER 30.0 0.0 0.0 FRAC 0.21 0.00 0.00 BFAC 0")
        print()
if mode in ("limited", "wrong-count"):
    print("   Solution #3 annotation (history):")
    print("   SOLU SET RFZ=4 TFZ=* LLG=23 TFZ==4.6")
    print("   SOLU SPAC P 1")
    print("   SOLU 6DIM ENSE body_001 EULER 30.0 0.0 0.0 FRAC 0.21 0.00 0.00 BFAC 0")
    print()
print("EXIT STATUS: SUCCESS")
""")
    script.chmod(0o755)
    from nasolve import phenix_runtime
    import os
    monkeypatch.setattr(phenix_runtime, "discover_phenix", lambda *args, **kwargs: SimpleNamespace(
        version="2.2.1-test", environment=dict(os.environ), executables={"phenix.phaser":script}))


@pytest.mark.parametrize("mode", ["single-repeat", "single-repeat-unmarked", "single-repeat-wrong",
                                  "single-repeat-partial"])
def test_translational_ncs_warning_needs_complete_recorded_copies(tmp_path, monkeypatch, capsys, mode):
    from nasolve.pre_mr_placements import read_result

    packet = prepared(tmp_path)
    install_test_launcher(tmp_path, monkeypatch, mode)
    capsys.readouterr()
    for action, args, status in (("run", [], 3), ("verify", ["--run", "1"], 0)):
        assert main(["premr", action, str(packet), *args]) == status
        text = capsys.readouterr().out
        assert ("2 transforms and 2 complete heavy-atom inventories" in text) == (mode == "single-repeat")
        assert ("tncs.use = False" in text) == (mode == "single-repeat")
        assert "nasolve premr pose " not in text
        result = read_result(packet, 1)
        assert result["status"] == "OUTPUT_REVIEW"
        assert result["selected_rank"] is None


def test_retention_is_part_of_the_verified_parameters(tmp_path):
    packet = prepared(tmp_path)
    params = packet/"phaser.eff"
    lines = params.read_text()
    assert "topfiles = 4" in lines and "purge_rnp.enable = False" in lines
    assert "purge_translation.enable = False" in lines
    manifest = packet/"setup.json"
    data = json.loads(manifest.read_text())
    assert data["keep_placements"] == 4
    data["keep_placements"] = 2
    manifest.write_text(json.dumps(data))
    assert main(["premr","verify",str(packet)]) == 2


def test_submitted_order_is_executed_recorded_and_rechecked(tmp_path, monkeypatch):
    from nasolve.pre_mr_placements import _parameters, read_result

    target = tmp_path / "target.txt"
    target.write_text("A = AA\n")
    packet = tmp_path / "packet"
    args = ["premr", "prepare", "--model", str(model(tmp_path/"first.pdb")),
            "--model", str(model(tmp_path/"second.pdb")), "--target-sequences", str(target),
            "--work-mtz", str(work_mtz(tmp_path/"work.mtz")), "--search-order", "input-first", "--out", str(packet)]
    assert main(args) == 0
    data = json.loads((packet/"setup.json").read_bytes())
    assert data["search_order"] == "input-first" and data["schema"] == "nasolve.pre-mr-search/4"
    assert "search.order_auto = False" in (packet/"phaser.eff").read_text()
    assert "search.order_auto = False" in _parameters(data)
    install_test_launcher(tmp_path, monkeypatch, "ordered")
    assert main(["premr", "run", str(packet)]) == 0
    moved = packet.rename(tmp_path / "moved")
    result = read_result(moved, 1)
    order = result["search_order"]
    assert order["requested"] == "input-first"
    assert order["submitted"] == ["body_001", "body_002"]
    assert order["stages"] == [
        {"order":["body_001","body_002"],"next":"body_001","placed":[]},
        {"order":["body_002","body_001"],"next":"body_002","placed":[]},
        {"order":["body_001","body_002"],"next":"body_002","placed":["body_001"]}]
    assert order["initial_order_matches_input"] is True
    assert order["all_reported_orders_match_input"] is False
    assert main(["premr","verify",str(moved),"--run","1"]) == 0
    data["search_order"] = "auto"
    (moved/"setup.json").write_text(json.dumps(data))
    assert main(["premr","verify",str(moved)]) == 2


@pytest.mark.parametrize(("policy","manual"), [(None, False), ("auto", False), ("input-first", True)])
def test_search_order_is_bound_in_both_phaser_files(tmp_path, policy, manual):
    from nasolve.pre_mr import prepare_search, verify_search
    from nasolve.pre_mr_placements import _parameters

    target = tmp_path / "target.txt"
    target.write_text("A = AA\n")
    packet = tmp_path / "trial"
    record = prepare_search(target, 1, [model(tmp_path/"first.pdb"), model(tmp_path/"second.pdb")],
                            work_mtz(tmp_path/"data.mtz"), packet, search_order=policy)
    assert verify_search(packet) == record
    assert record["schema"] == ("nasolve.pre-mr-search/4" if policy else "nasolve.pre-mr-search/1")
    for parameters in ((packet/"phaser.eff").read_text(), _parameters(record)):
        assert ("    search.order_auto = False" in parameters) == manual
        assert "permutations = False" not in parameters
    record["search_order"] = None
    (packet/"setup.json").write_text(json.dumps(record))
    with pytest.raises(ValueError):
        verify_search(packet)


def test_printed_order_requires_matching_stage_progression():
    from nasolve.pre_mr_placements import _search_order_evidence

    header = "** Search Order (next search *) (placed +):"
    lines = [header, "** #1 body_001 *", "** #2 body_002", "",
             header, "** #1 body_001 +", "** #2 body_002 *"]
    names = ["body_001","body_002"]
    assert _search_order_evidence(lines, names, "input-first")["all_reported_orders_match_input"] is True
    lines[-2] = "** #1 body_001"
    assert _search_order_evidence(lines, names, "input-first")["all_reported_orders_match_input"] is False


def test_partial_order_log_does_not_certify_an_initial_search():
    from nasolve.pre_mr_placements import _search_order_evidence

    for text in ("", "** Search Order (next search *) (placed +):\n**    #1   body_001 *\n",
                 "** Search Order (next search *) (placed +):\n**    #1   body_004 *\n**    #2   body_002 \n",
                 "** Search Order (next search *) (placed +):\n** #1 body_001 *\n** #2 body_002\n** #3 ?? malformed row"):
        report = _search_order_evidence(text.splitlines(), ["body_001","body_002"], "input-first")
        assert report["initial_order_matches_input"] is None


def test_two_numbered_runs_preserve_each_rank_and_relocate(tmp_path, monkeypatch):
    packet = prepared(tmp_path)
    install_test_launcher(tmp_path,monkeypatch,"ok")
    assert main(["premr","run",str(packet)]) == 0
    first = packet/"searches/run_001"
    initial = (first/"result.json").read_bytes()
    result = json.loads(initial)
    assert result["status"] == "PLACEMENTS_RECORDED" and result["selected_rank"] is None
    assert [row["rank"] for row in result["placements"]] == [1,2]
    assert [row["tfz"] for row in result["placements"]] == [6.4,5.4]
    assert result["placements"][0]["poses"][0]["fractional_translation"] == [0.333,0,0]
    assert result["placements"][0]["map"]["sha256"] != result["placements"][1]["map"]["sha256"]
    assert not (first/"inputs").exists()
    assert main(["premr","run",str(packet)]) == 0
    assert (first/"result.json").read_bytes()==initial and (packet/"searches/run_002/result.json").is_file()
    new = packet.rename(tmp_path/"moved")
    (tmp_path/"starting-material").rename(tmp_path/"source-moved")
    assert main(["premr","verify",str(new),"--run","1"])==0
    data1 = new/"searches/run_001/PHASER.1.mtz"
    data1.write_bytes((new/"searches/run_001/PHASER.2.mtz").read_bytes())
    assert main(["premr","verify",str(new),"--run","1"])==2
    assert main(["premr","verify",str(new),"--run","2"])==0


def test_fixed_setting_is_opt_in_and_replayed_after_move(tmp_path, monkeypatch):
    packet = prepared(tmp_path)
    parent_parameters = (packet / "phaser.eff").read_bytes()
    install_test_launcher(tmp_path, monkeypatch, "ok", tested_groups=(("P 1",),))
    assert main(["premr", "run", str(packet)]) == 0
    assert main(["premr", "run", str(packet), "--fixed-space-group"]) == 0
    default = packet / "searches/run_001"
    fixed = packet / "searches/run_002"
    assert json.loads((default / "request.json").read_bytes())["schema"] == "nasolve.pre-mr-run/1"
    assert "fixed_space_group" not in json.loads((default / "result.json").read_bytes())
    assert b"sgalternative" not in (default / "phaser.eff").read_bytes()
    assert (packet / "phaser.eff").read_bytes() == parent_parameters
    request = json.loads((fixed / "request.json").read_bytes())
    parameters = (fixed / "phaser.eff").read_text()
    assert request["schema"] == "nasolve.pre-mr-run/2" and request["fixed_space_group"] == "P 1"
    assert 'crystal_symmetry.space_group = "P 1"' in parameters and 'sgalternative.select = "none"' in parameters
    result = json.loads((fixed / "result.json").read_bytes())
    assert result["schema"] == "nasolve.pre-mr-placements/4"
    assert result["fixed_space_group"] == {"requested": "P 1", "tested_groups": [["P 1"]], "verified": True}
    moved = packet.rename(tmp_path / "relocated")
    (tmp_path / "starting-material").rename(tmp_path / "source-moved")
    verify = ["premr", "verify", str(moved), "--run", "2"]
    assert main(verify) == 0
    fixed = moved / "searches/run_002"
    (fixed / "phaser.eff").write_text(parameters.replace('select = "none"', 'select = "hand"'))
    assert main(verify) == 2
    (fixed / "phaser.eff").write_text(parameters)
    request["fixed_space_group"] = "P -1"
    (fixed / "request.json").write_text(json.dumps(request))
    assert main(verify) == 2


@pytest.mark.parametrize(("mode", "groups", "status"), [
    ("ok", (), "OUTPUT_REVIEW"),
    ("ok", (("P 1",), ("P 1", "P -1")), "OUTPUT_REVIEW"),
    ("ok", (("P -1",),), "OUTPUT_REVIEW"),
    ("other-group", (("P 1",),), "OUTPUT_REVIEW"),
    ("empty", (("P 1",),), "NO_PLACEMENT"),
    ("empty", (), "OUTPUT_REVIEW"),
    ("failed", (), "NATIVE_FAILED"),
])
def test_fixed_setting_requires_native_evidence(tmp_path, monkeypatch, mode, groups, status):
    packet = prepared(tmp_path)
    install_test_launcher(tmp_path, monkeypatch, mode, tested_groups=groups)
    assert main(["premr", "run", str(packet), "--fixed-space-group"]) == 3
    result = json.loads((packet / "searches/run_001/result.json").read_bytes())
    assert result["status"] == status
    assert result["fixed_space_group"]["verified"] is (status == "NO_PLACEMENT")
    assert main(["premr", "verify", str(packet), "--run", "1"]) == 0
    assert main(["premr", "pose", str(packet), "--run", "1", "--rank", "1"]) == 2


@pytest.mark.parametrize(("mode","status"),[("missing","OUTPUT_REVIEW"),("swapped","OUTPUT_REVIEW"),("other-data","OUTPUT_REVIEW"),
                                           ("empty","NO_PLACEMENT"),("failed","NATIVE_FAILED")])
def test_native_failures_and_unmatched_ranks_remain_visible(tmp_path,monkeypatch,mode,status):
    packet=prepared(tmp_path)
    install_test_launcher(tmp_path,monkeypatch,mode)
    assert main(["premr","run",str(packet)])!=0
    report=json.loads((packet/"searches/run_001/result.json").read_bytes())
    assert report["status"]==status and report["selected_rank"] is None
    if mode in ("missing","swapped","other-data"):
        first,second=report["placements"]
        assert first["problems"] and second["problems"]==[]
        if mode=="missing":
            assert first["map"] is None
    assert main(["premr","verify",str(packet),"--run","1"])==0


def test_timeout_is_a_recorded_stop_and_another_run_can_finish(tmp_path, monkeypatch):
    packet = prepared(tmp_path)
    install_test_launcher(tmp_path, monkeypatch, "wait")
    assert main(["premr", "run", str(packet), "--timeout", "0.2"]) == 3
    first = packet/"searches/run_001/result.json"
    result = json.loads(first.read_bytes())
    assert result["status"] == "TIMED_OUT" and not result["placements"]
    assert main(["premr", "verify", str(packet), "--run", "1"]) == 0
    install_test_launcher(tmp_path, monkeypatch, "ok")
    assert main(["premr", "run", str(packet)]) == 0
    assert json.loads(first.read_bytes()) == result
    assert json.loads((packet / "searches/run_002/request.json").read_bytes())["timeout_seconds"] == 1200
    assert main(["premr", "run", str(packet), "--timeout", "3600"]) == 0
    assert json.loads((packet / "searches/run_003/request.json").read_bytes())["timeout_seconds"] == 1200


def test_unwritten_alternative_has_only_the_native_summary(tmp_path, monkeypatch):
    packet = prepared(tmp_path, keep=2)
    install_test_launcher(tmp_path, monkeypatch, "limited")
    assert main(["premr", "run", str(packet)]) == 0
    record = json.loads((packet/"searches/run_001/result.json").read_bytes())
    assert record["native_solution_count"] == 3 and record["native_written_count"] == 2
    assert [row["rank"] for row in record["placements"]] == [1, 2]
    summary, = record["summary_only"]
    assert summary["rank"] == 3 and summary["tfz"] == 4.6 and summary["llg"] == 23
    assert summary["poses"][0]["fractional_translation"] == [0.21, 0.0, 0.0]
    assert "model" not in summary and "map" not in summary
    assert main(["premr", "verify", str(packet), "--run", "1"]) == 0
    assert main(["premr", "pose", str(packet), "--run", "1", "--rank", "3"]) == 2


@pytest.mark.parametrize("mode", ["wrong-count", "empty-map", "damaged-model", "other-frame"])
def test_incomplete_native_evidence_cannot_become_a_qualified_output(tmp_path, monkeypatch, mode):
    packet = prepared(tmp_path, keep=2)
    install_test_launcher(tmp_path, monkeypatch, mode)
    assert main(["premr", "run", str(packet)]) == 3
    record = json.loads((packet/"searches/run_001/result.json").read_bytes())
    assert record["status"] == "OUTPUT_REVIEW" and record["selected_rank"] is None
    if mode == "wrong-count":
        assert record["problems"] and record["native_written_count"] == 3
    else:
        assert record["placements"][0]["problems"] and not record["placements"][1]["problems"]
    assert main(["premr", "verify", str(packet), "--run", "1"]) == 0


def test_symmetry_equivalent_observations_are_held_before_native(tmp_path):
    from nasolve.pre_mr import prepare_search
    import gemmi
    import numpy as np

    target = tmp_path/"target.txt"
    target.write_text("A = A\n")
    source = work_mtz(tmp_path/"work.mtz")
    work = gemmi.read_mtz_file(str(source))
    work.set_data(np.array([[1, 2, 3, 10., 1.], [-1, -2, -3, 12., 1.]], dtype="float32"))
    work.write_to_file(str(source))
    packet = tmp_path/"trial"
    prepare_search(target, 1, [model(tmp_path/"body.pdb")], source, packet)
    assert main(["premr", "run", str(packet)]) == 2
    assert not (packet/"searches").exists()


@pytest.mark.parametrize("mode", ["cap", "cap-missing-rank", "cap-wrong", "cap-unannounced"])
def test_native_history_print_cap_needs_the_announced_contiguous_prefix(tmp_path, monkeypatch, mode):
    from nasolve.pre_mr_placements import read_result
    from nasolve.pre_mr_pose import read_pose

    packet = prepared(tmp_path, keep=2)
    install_test_launcher(tmp_path, monkeypatch, mode)
    assert main(["premr", "run", str(packet)]) == (0 if mode == "cap" else 3)
    result = read_result(packet, 1)
    if mode == "cap":
        assert result["unprinted_ranks"] == {"first": 5, "last": 6, "count": 2}
        assert [r["rank"] for r in result["summary_only"]] == [3, 4]
        assert result["native_solution_count"] == 6
        with pytest.raises(ValueError, match="no individual"):
            read_pose(packet, 1, 5)
    else:
        assert result["status"] == "OUTPUT_REVIEW" and "unprinted_ranks" not in result

@pytest.mark.parametrize("mode", ["single", "single-no-declaration", "single-wrong-file", "single-outside-section"])
def test_single_solution_needs_its_announced_files_history_and_pose(tmp_path, monkeypatch, mode):
    from nasolve.pre_mr_placements import read_result

    packet = prepared(tmp_path)
    install_test_launcher(tmp_path, monkeypatch, mode)
    good = mode == "single"
    assert main(["premr", "run", str(packet)]) == (0 if good else 3)
    result = read_result(packet, 1)
    assert result["status"] == ("PLACEMENTS_RECORDED" if good else "OUTPUT_REVIEW")
    if good:
        assert result["native_solution_count"] == result["native_written_count"] == 1
        row, = result["placements"]
        assert (row["rank"], row["tfz"], row["llg"], row["problems"]) == (1, 6.4, 39.0, [])
        assert row["map_frame"]["work_observations"]["status"] == "EXACT"


def test_saved_single_solution_review_reopens_without_rewriting_history(tmp_path, monkeypatch):
    from nasolve.model_assessment import file_sha256
    from nasolve.pre_mr_placements import _result, _work_values, read_result
    from nasolve.pre_mr import verify_search

    packet = prepared(tmp_path)
    install_test_launcher(tmp_path, monkeypatch, "single")
    main(["premr", "run", str(packet)])
    folder = packet / "searches/run_001"
    result_file = folder / "result.json"
    request = json.loads((folder / "request.json").read_bytes())
    search = verify_search(packet)
    for schema in ("nasolve.pre-mr-placements/1", "nasolve.pre-mr-placements/2"):
        old = _result(packet, folder, request, search, 0, False, _work_values(packet, search), schema=schema)
        assert old["status"] == "OUTPUT_REVIEW"
        result_file.write_text(json.dumps(old))
        original_hash = file_sha256(result_file)
        new = read_result(packet, 1)
        assert new["status"] == "PLACEMENTS_RECORDED"
        assert new["recorded_status"] == "OUTPUT_REVIEW" and new["recorded_schema"] == schema
        assert file_sha256(result_file) == original_hash

    old["placements"][0]["model"]["sha256"] = "0" * 64
    result_file.write_text(json.dumps(old))
    with pytest.raises(ValueError, match="has changed"):
        read_result(packet, 1)
