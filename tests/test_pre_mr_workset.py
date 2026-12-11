import json

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from .test_pre_mr import model


def source_mtz(path, rows, *, labels=("FP", "SIGFP", "FREE"), flag_type="I", separate_sigma=False,
               measurement_cell=None):
    gemmi = pytest.importorskip("gemmi")
    np = pytest.importorskip("numpy")
    table = gemmi.Mtz(with_base=True)
    table.spacegroup = gemmi.find_spacegroup_by_name("P 21 21 21")
    table.set_cell_for_all(gemmi.UnitCell(37, 41, 53, 90, 90, 90))
    data = table.add_dataset("experiment")
    data.wavelength = 0.979
    if measurement_cell is not None:
        data.cell = gemmi.UnitCell(*measurement_cell)
    table.add_column(labels[0], "F", data.id)
    sigma_dataset = table.add_dataset("second").id if separate_sigma else data.id
    table.add_column(labels[1], "Q", sigma_dataset)
    table.add_column(labels[2], flag_type, data.id)
    table.add_column("PHIC", "P", data.id)
    table.set_data(np.array([[*row, 17] for row in rows], dtype="float32"))
    table.write_to_file(str(path))
    return path


ROWS = [
    [1, 2, 3, 10, 1, 0],
    [-2, -2, 3, 15, 0.75, 1],
    [3, 2, 3, 0, 0.5, 3],
    [4, 2, 3, float("nan"), float("nan"), float("nan")],
]


def prepare(tmp_path, observed, out, *extra):
    target = tmp_path / "target.txt"
    target.write_text("A = AC\n")
    return main(["premr", "prepare", "--model", str(model(tmp_path / "one.pdb")),
                 "--target-sequences", str(target), "--observed-mtz", str(observed),
                 "--amplitudes", "FP", "SIGFP", *extra, "--out", str(out)])


@pytest.mark.parametrize("free_value, expected", [(0, [1, 2]), (1, [0, 2]), (3, [0, 1])])
def test_original_flags_select_exact_work_rows_and_survive_relocation(tmp_path, free_value, expected):
    gemmi = pytest.importorskip("gemmi")
    observed = source_mtz(tmp_path / "measured.mtz", ROWS)
    packet = tmp_path / "trial"
    assert prepare(tmp_path, observed, packet, "--free-label", "FREE", "--test-flag-value", str(free_value)) == 0
    manifest = json.loads((packet / "setup.json").read_text())
    proof = manifest["work_selection"]
    assert proof["source_sha256"] == file_sha256(observed)
    assert proof["source_rows"] == 4
    assert (proof["work"], proof["withheld"], proof["unmeasured"]) == (2, 1, 1)
    assert manifest["observations"]["free_set_exclusion"] == "original_flags"
    work = gemmi.read_mtz_file(str(packet / "inputs/work.mtz"))
    assert work.column_labels() == ["H", "K", "L", "FP", "SIGFP"]
    assert work.array.tolist() == [ROWS[i][:5] for i in expected]
    assert work.spacegroup.xhm() == "P 21 21 21"
    assert work.cell.parameters[:3] == (37, 41, 53)
    assert work.dataset(work.columns[3].dataset_id).wavelength == pytest.approx(0.979)
    assert len(list(packet.rglob("*.mtz"))) == 1
    assert str(tmp_path) not in (packet / "setup.json").read_text()
    newer, moved = tmp_path / "moved-original.mtz", tmp_path / "moved-trial"
    observed.rename(newer)
    packet.rename(moved)
    assert main(["premr", "verify", str(moved)]) == 0
    assert main(["premr", "verify", str(moved), "--observed-mtz", str(newer)]) == 0
    # Changing a held-out observation leaves every search value intact but changes its source.
    alt = [list(row) for row in ROWS]
    alt[next(i for i, row in enumerate(alt) if row[5] == free_value)][3] += 2
    other = source_mtz(tmp_path / "other.mtz", alt)
    assert main(["premr", "verify", str(moved), "--observed-mtz", str(other)]) == 2


@pytest.mark.parametrize("arguments", [[], ["--free-label", "FREE"], ["--test-flag-value", "0"],
    ["--free-label", "ABSENT", "--test-flag-value", "0"], ["--free-label", "FREE", "--test-flag-value", "9"]])
def test_preparation_needs_explicit_original_test_convention(tmp_path, arguments):
    observed = source_mtz(tmp_path / "full.mtz", ROWS)
    out = tmp_path / "trial"
    assert prepare(tmp_path, observed, out, *arguments) == 2
    assert not (out / "setup.json").exists()


@pytest.mark.parametrize("bad_row", [
    [5, 2, 3, 12, 1, float("nan")],
    [5, 2, 3, 12, 1, 0.5],
    [5, 2, 3, 12, 1, -1],
    [5, 2, 3, float("nan"), 1, 1],
    [5, 2, 3, 12, 0, 1],
    [-1, -2, 3, 10, 1, 1],  # same observation as (1,2,3), in different work/free bins
])
def test_ambiguous_or_incomplete_measurements_stop_before_phaser(tmp_path, bad_row):
    observed = source_mtz(tmp_path / "ambiguous.mtz", [*ROWS, bad_row])
    packet = tmp_path / "trial"
    assert prepare(tmp_path, observed, packet, "--free-label", "FREE", "--test-flag-value", "0") == 2
    assert not (packet / "setup.json").exists()


@pytest.mark.parametrize("options", [{"flag_type": "R"}, {"separate_sigma": True},
                                     {"labels": ("FP", "SIGFP", "FP")}])
def test_wrong_flag_type_or_ambiguous_observation_columns_refused(tmp_path, options):
    observed = source_mtz(tmp_path / "ambiguous.mtz", ROWS, **options)
    packet = tmp_path / "trial"
    assert prepare(tmp_path, observed, packet, "--free-label", "FREE", "--test-flag-value", "0") == 2
    assert not (packet / "setup.json").exists()


def test_all_test_reflections_and_tampered_work_proof_are_caught(tmp_path):
    source = source_mtz(tmp_path / "single.mtz", [ROWS[0]])
    args = ["--free-label", "FREE", "--test-flag-value", "0"]
    assert prepare(tmp_path, source, tmp_path / "empty", *args) == 2
    valid = source_mtz(tmp_path / "complete.mtz", ROWS)
    packet = tmp_path / "ready"
    assert prepare(tmp_path, valid, packet, *args) == 0
    manifest = packet / "setup.json"
    record = json.loads(manifest.read_text())
    record["work_selection"]["work_sha256"] = "0" * 64
    manifest.write_text(json.dumps(record))
    assert main(["premr", "verify", str(packet)]) == 2


def test_selected_measurement_cell_follows_the_work_amplitudes(tmp_path):
    gemmi = pytest.importorskip("gemmi")
    cell = (39, 41, 53, 90, 90, 90)
    original = source_mtz(tmp_path / "datasets.mtz", ROWS, measurement_cell=cell)
    packet = tmp_path / "packet"
    assert prepare(tmp_path, original, packet, "--free-label", "FREE", "--test-flag-value", "0") == 0
    work = gemmi.read_mtz_file(str(packet / "inputs/work.mtz"))
    assert work.cell.parameters == cell
    assert work.dataset(work.columns[3].dataset_id).cell.parameters == cell
    assert main(["premr", "verify", str(packet), "--observed-mtz", str(original)]) == 0


def test_source_replay_binds_the_work_crystal_frame(tmp_path):
    gemmi = pytest.importorskip("gemmi")
    original = source_mtz(tmp_path / "source.mtz", ROWS)
    packet = tmp_path / "packet"
    assert prepare(tmp_path, original, packet, "--free-label", "FREE", "--test-flag-value", "0") == 0
    path = packet / "inputs/work.mtz"
    table = gemmi.read_mtz_file(str(path))
    wrong = (37, 41, 63, 90, 90, 90)
    table.set_cell_for_all(gemmi.UnitCell(*wrong))
    table.write_to_file(str(path))
    manifest = packet / "setup.json"
    record = json.loads(manifest.read_bytes())
    record["work_mtz"]["sha256"] = file_sha256(path)
    record["observations"]["cell"] = list(wrong)
    manifest.write_text(json.dumps(record))
    assert main(["premr", "verify", str(packet), "--observed-mtz", str(original)]) == 2


def test_original_replay_on_numbered_run_and_legacy_packet(tmp_path, monkeypatch):
    from .test_pre_mr_placements import install_test_launcher, prepared

    observed = source_mtz(tmp_path / "source.mtz", ROWS, labels=("F", "SIGF", "FreeR_flag"))
    target, packet = tmp_path / "seq.txt", tmp_path / "trial"
    target.write_text("A = A\n")
    assert main(["premr", "prepare", "--model", str(model(tmp_path / "model.pdb")),
                 "--target-sequences", str(target), "--observed-mtz", str(observed),
                 "--free-label", "FreeR_flag", "--test-flag-value", "0", "--out", str(packet)]) == 0
    install_test_launcher(tmp_path, monkeypatch, "empty")
    assert main(["premr", "run", str(packet)]) == 3
    assert main(["premr", "verify", str(packet), "--run", "1", "--observed-mtz", str(observed)]) == 0
    other = tmp_path / "legacy"
    other.mkdir()
    legacy = prepared(other)
    assert main(["premr", "verify", str(legacy)]) == 0
    assert main(["premr", "verify", str(legacy), "--observed-mtz", str(observed)]) == 2
