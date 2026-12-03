import json
import shutil

import pytest

from nasolve.cli import main


@pytest.mark.parametrize("spelling", ["premr", "pre-mr"])
def test_premr_spellings_dispatch_to_the_same_action(tmp_path, spelling, capsys):
    packet = tmp_path / "missing"
    assert main([spelling, "verify", str(packet)]) == 2
    assert "missing" in capsys.readouterr().err


def work_mtz(path, extra=False):
    gemmi = pytest.importorskip("gemmi")
    np = pytest.importorskip("numpy")
    mtz = gemmi.Mtz(with_base=True)
    mtz.spacegroup = gemmi.find_spacegroup_by_name("P 1")
    mtz.set_cell_for_all(gemmi.UnitCell(30, 31, 32, 90, 90, 90))
    mtz.add_dataset("observed")
    mtz.add_column("F", "F")
    mtz.add_column("SIGF", "Q")
    row = [1, 2, 3, 10, 1]
    if extra:
        mtz.add_column("FreeR_flag", "I")
        row.append(0)
    mtz.set_data(np.array([row], dtype="float32"))
    mtz.write_to_file(str(path))
    return path


def model(path, base="DA"):
    path.write_text(
        f"ATOM      1  C1'  {base} A   1       1.000   2.000   3.000  1.00 20.00           C\nEND\n"
    )
    return path


def test_search_uses_target_strands_and_individual_bodies(tmp_path):
    input_dir = tmp_path / "inputs"
    input_dir.mkdir()
    target = input_dir / "target.txt"
    target.write_text("A = ACGT\nB = ACGT\n")
    a, b = model(input_dir / "one.pdb"), model(input_dir / "two.pdb", "DC")
    packet = tmp_path / "packet"
    args = [
        "pre-mr",
        "prepare",
        "--target-sequences",
        str(target),
        "--work-mtz",
        str(work_mtz(input_dir / "work.mtz")),
        "--model",
        str(a),
        "--model",
        str(b),
        "--out",
        str(packet),
    ]
    assert main(args) == 0
    record = json.loads((packet / "setup.json").read_text())
    assert record["target_nucleotides"] == 8
    assert [body["nucleotides"] for body in record["bodies"]] == [1, 1]
    assert record["status"] == "UNPLACED"
    # Running the Phaser recipe from its own directory must still work after moving it.
    relocated = tmp_path / "moved"
    packet.rename(relocated)
    shutil.rmtree(input_dir)
    assert main(["pre-mr", "verify", str(relocated)]) == 0
    eff = (relocated / "phaser.eff").read_text()
    assert "nres = 8" in eff and eff.count("copies = 1") == 2
    assert str(tmp_path) not in eff
    for key in ("target", "work_mtz"):
        assert (relocated / record[key]["relative_path"]).is_file()
    for body in record["bodies"]:
        assert (relocated / body["model"]["relative_path"]).is_file()
    assert "ensembles = body_001" in eff and "ensembles = body_002" in eff
    (relocated / "phaser.eff").write_text(eff.replace("nres = 8", "nres = 2"))
    assert main(["pre-mr", "verify", str(relocated)]) == 2


def test_setup_refuses_unseparated_reflections_and_preserves_existing_output(tmp_path):
    target = tmp_path / "target.txt"
    target.write_text("A = AC\n")
    pdb = model(tmp_path / "body.pdb")
    out = tmp_path / "output"
    mtz = work_mtz(tmp_path / "whole.mtz", extra=True)
    args = [
        "pre-mr",
        "prepare",
        "--target-sequences",
        str(target),
        "--work-mtz",
        str(mtz),
        "--model",
        str(pdb),
        "--out",
        str(out),
    ]
    assert main(args) == 2
    assert not (out / "setup.json").exists()
    protected = tmp_path / "protected"
    protected.mkdir()
    (protected / "original").write_bytes(b"keep")
    mtz = work_mtz(mtz)
    assert main([*args[:-1], str(protected)]) == 2
    assert list(protected.iterdir()) == [protected / "original"]


def test_asu_copy_count_is_independent_of_search_multiplicity(tmp_path):
    seq = tmp_path / "target.txt"
    seq.write_text("A = A\n")
    pdb = model(tmp_path / "fragment.pdb")
    mtz = work_mtz(tmp_path / "work.mtz")
    args = [
        "pre-mr",
        "prepare",
        "--target-sequences",
        str(seq),
        "--work-mtz",
        str(mtz),
        "--model",
        str(pdb),
        "--model",
        str(pdb),
    ]
    assert main([*args, "--out", str(tmp_path / "too_many")]) == 2
    out = tmp_path / "two"
    assert main([*args, "--target-copies", "2", "--out", str(out)]) == 0
    text = (out / "phaser.eff").read_text()
    assert "nres = 1" in text and "num = 2" in text and text.count("copies = 1") == 2
    assert main(["pre-mr", "verify", str(out)]) == 0
