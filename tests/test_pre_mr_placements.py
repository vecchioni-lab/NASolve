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


def install_test_launcher(tmp_path, monkeypatch, mode):
    script = tmp_path/"test-Phaser"
    script.write_text("#!" + sys.executable + "\nmode = " + repr(mode) + "\n" + """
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
if mode == "empty":
    print("EXIT STATUS: SUCCESS")
    sys.exit(0)
print("Version: 2.9.0")
cap_cases = ("cap", "cap-missing-rank", "cap-wrong", "cap-unannounced")
if mode in cap_cases:
    print("** There were 6 solutions")
    print("** Pdb and/or Mtz files have been written with results for 2 of these solutions")
if mode in ("limited", "wrong-count"):
    print("** There were 3 solutions")
    written = 2 if mode == "limited" else 3
    print(f"** Pdb and/or Mtz files have been written with results for {written} of these solutions")
for rank in (1, 2):
    base = root/"inputs/body_001.pdb"
    score = f"RFZ=4 TFZ=* LLG={40-rank} TFZ=={7.4-rank:.1f}"
    if mode == "handoff":
        score = f"RFZ=4 TFZ=* LLG={40-rank} TFZ=={11.4-rank:.1f}"
    tx = 0.333 * rank
    pdb = Path(f"PHASER.{rank}.pdb")
    mtz = pdb.with_suffix(".mtz")
    pose = f"body_001 EULER {45 * rank:.2f} 0.00 0.00 FRAC {tx:.3f} 0.000 0.000"
    pdb.write_text(f"REMARK  {score}\\nREMARK ENSEMBLE {pose}\\n"
                   "CRYST1   30.000   31.000   32.000  90.00  90.00  90.00 P 1           1\\n"
                   +base.read_text())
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
    if mode != "missing" or rank != 1:
        table.write_to_file(str(mtz))
    print(f"** Solution #{rank} written to PDB file:  {pdb.name}")
    print(f"** Solution #{rank} written to MTZ file:  {mtz.name}")
    print(f"   Solution #{rank} annotation (history):")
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
