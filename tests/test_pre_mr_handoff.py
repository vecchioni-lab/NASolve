"""An explicitly chosen whole-DNA rank retains its measured observations in the real downstream callers."""
import json
import shutil

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from .helpers import make_dataset
from .test_pre_mr_placements import install_test_launcher
from .test_pre_mr_scaffold import inputs, build
from .test_pre_mr_workset import source_mtz, ROWS


@pytest.fixture
def experiment(tmp_path, monkeypatch):
    import gemmi

    dataset = make_dataset(tmp_path / "original", include_model=False)
    seq, template = inputs(dataset)
    library = dataset / "library"
    assert main(build(seq, template, library)) == 0
    dataset.joinpath("nasolve.txt").write_text(
        f"[automr]\nmode = nonstandard\nmodel = library/model.pdb\nsequence_file = {seq.name}\n")
    observed = dataset / "staraniso-alldata.mtz"
    source_mtz(observed, ROWS, labels=("F", "SIGF", "HELD_BIN"))
    table = gemmi.read_mtz_file(str(observed))
    table.spacegroup = gemmi.find_spacegroup_by_name("P 1")
    table.set_cell_for_all(gemmi.UnitCell(30, 31, 32, 90, 90, 90))
    table.add_column("FreeR_flag", "I")
    table.columns[-1].array[:] = [0, 1, 1, 0]
    table.write_to_file(str(observed))
    packet = tmp_path / "packet"
    assert main(["premr", "prepare", "--scaffold", str(library),
                 "--observed-mtz", str(observed), "--free-label", "HELD_BIN", "--test-flag-value", "1",
                 "--out", str(packet)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "handoff")
    assert main(["premr", "run", str(packet)]) == 0
    return dataset, packet, seq, observed


def test_selected_second_rank_through_postmr_and_reflection_reader_after_move(experiment, tmp_path, monkeypatch):
    from nasolve.autorefine import build_reflection_plan, AutoRefineError
    from nasolve.postmr import _read_report, _solution_model, PostMRPreparationError
    from nasolve.autosol import _original_phaser_model, AutoSolPreparationError
    from nasolve.coot_view import _phaser_map, CootViewError
    from nasolve.run_context import resolve_artifact_path
    from nasolve.pre_mr_handoff import handoff_placement

    dataset, packet, _, original = experiment
    rank = packet / "searches/run_001/PHASER.2.pdb"
    placed_sha = file_sha256(rank)
    map_sha = file_sha256(rank.with_suffix(".mtz"))
    source_record = file_sha256(packet / "searches/run_001/result.json")
    received = handoff_placement(packet, 1, 2, dataset)
    assert received.name == "run_001" and file_sha256(packet / "searches/run_001/result.json") == source_record
    assert main(["premr", "handoff", str(packet), "--run", "1", "--rank", "1", "--dataset", str(dataset)]) == 0
    assert (dataset / "AutoMR/run_002/report.json").is_file()
    # The source search and all old absolute locations are unavailable to the downstream process.
    packet.rename(tmp_path / "archived")
    moved = dataset.rename(tmp_path / "relocated")
    original = moved / original.name
    run, report = _read_report(moved / "AutoMR/run_001")
    assert report["status"] == "MR_SUCCESS" and report["execution"]["phaser_ran"] is False
    phaser = report["execution"]["phaser"]
    assert phaser["selected_rank"] == 2 and phaser["best_tfz"] == pytest.approx(9.4)
    assert file_sha256(_solution_model(run, report)) == placed_sha and file_sha256(_phaser_map(run, report)) == map_sha
    assert file_sha256(_original_phaser_model(run, report)) == placed_sha
    receipt = resolve_artifact_path(phaser["imported_placement"], run)
    record = json.loads(receipt.read_bytes())
    assert record["pose"]["result"]["sha256"] == source_record
    assert record["chemistry"]["internal_links"] == 2
    assert str(tmp_path) not in receipt.read_text()
    monkeypatch.setattr("nasolve.autorefine._run_mtz_dump",
                        lambda *args: "FreeR_flag HELD_BIN IMEAN SIGIMEAN F SIGF\n")
    plan = build_reflection_plan(report, original, tmp_path / "dump", run_directory=run)
    assert (plan.observation_labels, plan.free_r_label, plan.free_r_test_value) == (("F","SIGF"), "HELD_BIN", 1)
    altered = tmp_path / "other.mtz"
    shutil.copyfile(original, altered)
    with altered.open("ab") as stream:
        stream.write(b"changed")
    with pytest.raises(AutoRefineError):
        build_reflection_plan(report, altered, tmp_path / "dump", run_directory=run)
    with pytest.raises(AutoRefineError):
        build_reflection_plan(report, original, tmp_path / "dump")
    declared = report["execution"].pop("placement_source")
    with pytest.raises(AutoRefineError):
        build_reflection_plan(report, original, tmp_path / "dump", run_directory=run)
    report["execution"]["placement_source"] = declared
    (run / "Phaser/mr_solution.mtz").write_bytes(b"unrelated map")
    with pytest.raises(CootViewError):
        _phaser_map(run, report)
    receipt.write_text("{}")
    with pytest.raises(AutoRefineError):
        build_reflection_plan(report, original, tmp_path / "dump", run_directory=run)
    (run / "Phaser/mr_solution.pdb").write_text("END\n")
    with pytest.raises(PostMRPreparationError):
        _solution_model(run, report)
    with pytest.raises(AutoSolPreparationError):
        _original_phaser_model(run, report)


def test_fixed_setting_handoff_rechecks_native_log_before_allocating(experiment, tmp_path, monkeypatch):
    dataset, packet, _, observed = experiment
    install_test_launcher(tmp_path, monkeypatch, "handoff", tested_groups=(("P 1",),))
    assert main(["premr", "run", str(packet), "--fixed-space-group"]) == 0
    moved = packet.rename(tmp_path / "moved-packet")
    assert main(["premr", "verify", str(moved), "--run", "2", "--observed-mtz", str(observed)]) == 0
    log = moved / "searches/run_002/launcher.log"
    original_log = log.read_bytes()
    handoff = ["premr", "handoff", str(moved), "--run", "2", "--rank", "1", "--dataset", str(dataset)]
    log.write_bytes(original_log.replace(b"     P 1", b"     P -1", 1))
    assert main(handoff) == 2
    assert not (dataset / "AutoMR").exists()
    log.write_bytes(original_log)
    assert main(handoff) == 0
    receipt = json.loads((dataset / "AutoMR/run_001/Phaser/premr-placement.json").read_bytes())
    assert receipt["pose"]["fixed_space_group"] == {"requested": "P 1", "tested_groups": [["P 1"]], "verified": True}
    assert (receipt["work_selection"]["flag_label"], receipt["work_selection"]["test_value"]) == ("HELD_BIN", 1)


@pytest.mark.parametrize("problem", ["changed-source", "different-strands", "changed-data", "missing-rank"])
def test_unmatched_request_never_allocates_an_ordinary_run(experiment, problem):
    from nasolve.pre_mr_handoff import handoff_placement

    dataset, packet, seq, observations = experiment
    rank = 2
    if problem == "changed-source":
        with (dataset / "library/model.pdb").open("a") as stream:
            stream.write("REMARK another input\n")
    if problem == "different-strands":
        seq.write_text("Q = TTC\n")
    if problem == "changed-data":
        with observations.open("ab") as stream:
            stream.write(b"other experiment")
    if problem == "missing-rank":
        rank = 3
    with pytest.raises((ValueError, RuntimeError)):
        handoff_placement(packet, 1, rank, dataset)
    assert not (dataset / "AutoMR").exists()


@pytest.mark.parametrize("change", ["another-body", "partial", "multiple-copies", "one-repeat", "crossing", "changed-setting"])
def test_a_high_score_cannot_admit_unassembled_or_reindexed_model(experiment, monkeypatch, change):
    from nasolve import pre_mr_handoff
    from nasolve.pre_mr_pose import read_pose

    dataset, packet, _, original = experiment
    pose = read_pose(packet, 1, 1, observed_mtz=original)
    if change == "another-body":
        pose["bodies"] *= 2
    elif change == "partial":
        pose["bodies"][0]["nucleotides"] -= 1
    elif change == "multiple-copies":
        pose["target_copies"] = 2
    elif change == "one-repeat":
        pose["asu_repeat"] = {"nucleotides": pose["target_nucleotides"]}
    elif change == "crossing":
        pose["strand_crossings"] = [{"O3_prime_P_distance_A": 31.0}]
    else:
        pose["map_frame"]["same_input_setting"] = False
    monkeypatch.setattr(pre_mr_handoff, "read_pose", lambda *args, **kw: pose)
    with pytest.raises(ValueError):
        pre_mr_handoff.handoff_placement(packet, 1, 1, dataset)
    assert not (dataset / "AutoMR").exists()


def test_a_continuing_physical_strand_cannot_be_split_into_far_apart_pieces(tmp_path):
    from nasolve.pre_mr_handoff import _whole_model

    seq, template = inputs(tmp_path)
    out = tmp_path / "measured"
    assert main(build(seq, template, out)) == 0
    model = out / "model.pdb"
    lines = model.read_text().splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("ATOM") and int(line[22:26]) > 1:
            lines[i] = line[:30] + f"{float(line[30:38])+12:8.3f}" + line[38:]
    model.write_text("".join(lines))
    with pytest.raises(ValueError, match="O3′–P"):
        _whole_model(model, {"Q": "TCC"})


def test_native_score_gates_remain_in_force_at_the_exact_boundaries():
    from nasolve.phaser import tfz_status

    assert [tfz_status(v) for v in [6.99, 7.0, 7.99, 8.0]] == [
        "MR_FAILED", "MR_REVIEW", "MR_REVIEW", "MR_SUCCESS"]


def test_recover_original_flags_for_an_existing_work_only_search(experiment, tmp_path, monkeypatch):
    from nasolve.pre_mr_handoff import handoff_placement
    from nasolve.pre_mr_reflections import OriginalFlags

    dataset, flagged, _, original = experiment
    legacy = tmp_path / "older-search"
    assert main(["premr", "prepare", "--scaffold", str(dataset / "library"),
                 "--work-mtz", str(flagged / "inputs/work.mtz"), "--out", str(legacy)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "handoff")
    assert main(["premr", "run", str(legacy)]) == 0
    source_hash = file_sha256(legacy / "searches/run_001/result.json")
    with pytest.raises(ValueError, match="original"):
        handoff_placement(legacy, 1, 2, dataset)
    # This withholds the same number of reflections, but an entirely different Miller index.
    wrong = OriginalFlags("F", "SIGF", "HELD_BIN", 0)
    with pytest.raises(ValueError, match="work"):
        handoff_placement(legacy, 1, 2, dataset, original_flags=wrong)
    assert not (dataset / "AutoMR").exists()
    assert main(["premr", "handoff", str(legacy), "--run", "1", "--rank", "2", "--dataset", str(dataset),
                 "--free-label", "HELD_BIN", "--test-flag-value", "1", "--amplitudes", "F", "SIGF"]) == 0
    run = dataset / "AutoMR/run_001"
    receipt = json.loads((run / "Phaser/premr-placement.json").read_bytes())
    assert receipt["work_selection_origin"] == "matched_at_handoff"
    assert receipt["pose"]["work_selection"] is None
    assert receipt["work_selection"]["source_sha256"] == file_sha256(original)
    assert file_sha256(legacy / "searches/run_001/result.json") == source_hash
    assert not (legacy / "searches/run_002").exists()


def test_interrupted_transfer_cannot_be_refined_and_retry_gets_its_own_run(experiment, monkeypatch):
    from nasolve.pre_mr_handoff import handoff_placement
    from nasolve.postmr import _read_report, PostMRPreparationError

    dataset, packet, _, _ = experiment
    copy = shutil.copyfile

    def interrupt(source, destination, *args, **kwargs):
        if getattr(destination, "name", None) == "mr_solution.mtz":
            raise OSError("simulated interruption while copying map")
        return copy(source, destination, *args, **kwargs)

    with monkeypatch.context() as context:
        context.setattr(shutil, "copyfile", interrupt)
        with pytest.raises(OSError, match="interruption"):
            handoff_placement(packet, 1, 1, dataset)
    partial = dataset / "AutoMR/run_001"
    proof = json.loads((partial / "report.json").read_bytes())
    assert proof["status"] == "PREMR_HANDOFF_PENDING"
    assert proof["execution"]["source_selection"]["rank"] == 1
    with pytest.raises(PostMRPreparationError):
        _read_report(partial)
    before = file_sha256(partial / "report.json")
    completed = handoff_placement(packet, 1, 1, dataset)
    assert completed.name == "run_002" and file_sha256(partial / "report.json") == before
