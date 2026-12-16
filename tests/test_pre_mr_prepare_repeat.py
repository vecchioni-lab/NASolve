"""A campaign may travel with the verified duplex packet alone."""
import json
import shlex

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from nasolve.pre_mr import verify_search
from .test_pre_mr_repeat import library
from .test_pre_mr_workset import ROWS, source_mtz

gemmi = pytest.importorskip("gemmi")


def measured(path, setting="P 63", bin_number=1):
    rows = [list(row) for row in ROWS]
    rows[1][-1] = bin_number
    table = gemmi.read_mtz_file(str(source_mtz(path, rows)))
    table.spacegroup = gemmi.find_spacegroup_by_name(setting)
    table.set_cell_for_all(gemmi.UnitCell(60, 60, 90, 90, 90, 120))
    table.write_to_file(str(path))
    return path


def original(file):
    return ["--observed-mtz", str(file), "--amplitudes", "FP", "SIGFP",
            "--free-label", "FREE", "--test-flag-value", "0"]


def from_packet(source, out, *extra):
    return main(["premr", "prepare-repeat", str(source), "--centre", "G", "--out", str(out), *extra])


def files(path):
    return {p.relative_to(path): file_sha256(p) for p in path.rglob("*") if p.is_file()}


def test_portable_repeat_equals_manual_even_with_different_search_aliases(library, tmp_path, capsys):
    source = tmp_path / "three"
    mtz = measured(tmp_path / "measured.mtz")
    profile = ["--keep-placements", "4", "--search-order", "input-first"]
    common = ["premr", "prepare", "--parts", str(library), *original(mtz), *profile]
    assert main([*common, "--body", "body_002", "--body", "body_003", "--body", "body_001",
                 "--out", str(source)]) == 0
    record, manual = tmp_path / "r.json", tmp_path / "explicit"
    assert main(["premr", "repeat", "--parts", str(library), "--centre", "G", "--out", str(record)]) == 0
    assert main([*common, "--asu-repeat", str(record), "--out", str(manual)]) == 0
    library.parent.rename(tmp_path / "old inputs")
    source = source.rename(tmp_path / "moved packet")
    before = files(source)
    capsys.readouterr()
    first = tmp_path / "first"
    assert from_packet(source, first, "--observed-mtz", str(mtz)) == 0
    text = capsys.readouterr().out
    assert "rechecked" in text and "body_003" in text and "UNPLACED" in text
    assert files(manual) == files(first)
    mtz.rename(tmp_path / "offline.mtz")
    out = tmp_path / "Sam's new repeat"
    assert from_packet(source, out) == 0
    text = capsys.readouterr().out
    assert "not reopened" in text and "12 nt" in text and "36 nt" in text
    check, = [shlex.split(line) for line in text.splitlines() if line.strip().startswith("nasolve premr verify ")]
    assert main(check[1:]) == 0
    assert files(out) == files(first)
    fewer = tmp_path / "retain-one"
    assert from_packet(source, fewer, "--keep-placements", "1") == 0
    assert verify_search(fewer)["keep_placements"] == 1
    originals = files(first)
    changed = {str(key) for key, value in files(fewer).items() if value != originals[key]}
    assert changed == {"setup.json", "phaser.eff"}
    assert files(source) == before
    assert from_packet(source, out) == 2 and files(out) == files(first)
    out = out.rename(tmp_path / "standalone")
    source.rename(tmp_path / "absent")
    assert verify_search(out)["asu_repeat"] == {"body": "body_003", "centre": "G", "nucleotides": 12}


def test_refuse_changed_bin_and_writes_inside_parent(library, tmp_path):
    parent = tmp_path / "arms"
    measured_file = measured(tmp_path / "one.mtz")
    assert main(["premr", "prepare", "--parts", str(library), *original(measured_file), "--out", str(parent)]) == 0
    before = files(parent)
    wrong = measured(tmp_path / "other.mtz", bin_number=2)  # Same working rows, different flags
    out = tmp_path / "other"
    assert from_packet(parent, out, "--observed-mtz", str(wrong)) == 2
    assert not out.exists()
    alias = tmp_path / "alias"
    alias.symlink_to(parent, target_is_directory=True)
    assert from_packet(parent, alias / "inputs" / "out") == 2
    assert from_packet(parent, parent / "out") == 2
    assert from_packet(parent, out, "--keep-placements", "0") == 2
    assert not out.exists()
    assert files(parent) == before
    # An unselected model is part of the experiment too.
    (parent / "inputs/body_001.pdb").write_text("changed\n")
    assert from_packet(parent, out) == 2
    assert not out.exists()


def test_refuse_sign_change_even_when_the_canonical_work_digest_matches(library, tmp_path):
    parent = tmp_path / "three"
    mtz = measured(tmp_path / "flagged.mtz")
    assert main(["premr", "prepare", "--parts", str(library), *original(mtz), "--out", str(parent)]) == 0
    work = parent / "inputs/work.mtz"
    table = gemmi.read_mtz_file(str(work))
    table.array[0, :3] *= -1
    table.write_to_file(str(work))
    record = parent / "setup.json"
    setup = json.loads(record.read_bytes())
    setup["work_mtz"]["sha256"] = file_sha256(work)
    record.write_text(json.dumps(setup))
    assert verify_search(parent, observed_mtz=mtz) == setup  # Same reciprocal ASU
    out = tmp_path / "wrong-sign"
    assert from_packet(parent, out, "--observed-mtz", str(mtz)) == 2
    assert not out.exists()


@pytest.mark.parametrize("failure", ["too few", "P 31", "P 1", "no flags", "two copies", "other centre"])
def test_no_fresh_packet_when_prerequisite_missing(failure, library, tmp_path):
    parent = tmp_path / "arms"
    mtz = measured(tmp_path / "observed.mtz", failure if failure.startswith("P ") else "P 63")
    options = original(mtz)
    if failure == "no flags":
        from .test_pre_mr import work_mtz
        options = ["--work-mtz", str(work_mtz(tmp_path / "only-work.mtz"))]
    if failure == "too few":
        options += ["--body", "body_001"]
    if failure == "two copies":
        options += ["--target-copies", "2"]
    assert main(["premr", "prepare", "--parts", str(library), *options, "--out", str(parent)]) == 0
    out = tmp_path / "invalid"
    centre = "B" if failure == "other centre" else "G"
    assert main(["premr", "prepare-repeat", str(parent), "--centre", centre, "--out", str(out)]) == 2
    assert not out.exists()
