"""External prepared-source CLI binds real strand and measured-data authority."""

import json
from pathlib import Path
import shutil

import pytest

from nasolve import prepared_refinement


@pytest.fixture
def inputs(tmp_path):
    gemmi = pytest.importorskip("gemmi")
    np = pytest.importorskip("numpy")
    source = tmp_path / "source"
    source.mkdir()
    frame = Path(__file__).resolve().parents[1] / "MR_frames/5W6W/5W6W_noPO4.pdb"
    model = source / "model.pdb"
    records = ["CRYST1  100.000  100.000   90.000  90.00  90.00 120.00 P 65        6"]
    for chain in ("A", "D"):
        for row in frame.read_text().splitlines():
            if row.startswith("ATOM  ") and row[21] == chain and int(row[22:26]) in (1, 2):
                records.append(row)
        records.append("TER")
    model.write_text("\n".join([*records, "END", ""]))
    rows = [
        (1, 0, 2, 14, 2, 2),
        (1, 1, 3, 31, 1, 0),
        (0, 0, 6, 17, 2, 5),
    ]

    def mtz(filename, group, observations):
        table = gemmi.Mtz(with_base=True)
        table.spacegroup = gemmi.find_spacegroup_by_name(group)
        table.set_cell_for_all(gemmi.UnitCell(100, 100, 90, 90, 90, 120))
        table.add_dataset("synthetic")
        for label, col_type in [("F", "F"), ("SIGF", "Q"), ("FreeR_flag", "I")]:
            table.add_column(label, col_type)
        table.set_data(np.asarray(observations, dtype=np.float32))
        table.update_reso()
        table.write_to_file(str(source / filename))
        return source / filename

    observations = mtz("retained.mtz", "P 65", rows)
    original = mtz("original.mtz", "P 6", [*rows, (0, 0, 2, 15, 2, 0)])
    (source / "pairs.json").write_text(json.dumps([
        {"id": "G-and-C", "source": ["A", 1], "target": ["D", 1], "image": "x,y,z"},
    ]))
    restraint = source / "reviewed.phil"
    restraint.write_text("# Deliberately empty optional adjustments for the CLI binding test.\n")
    source_note = source / "construction.txt"
    source_note.write_text("Two short segments retained from the public 5W6W reference frame.\n")

    return {
        "source": source,
        "model": model,
        "observations": observations,
        "original": original,
        "rows": rows,
        "mtz": mtz,
        "arguments": [
            "--model", str(model), "--observations", str(observations),
            "--original-observations", str(original), "--test-value", "0",
            "--restraint", str(restraint), "--source-record", str(source_note),
            "--source-label", "public canonical frame binding test",
            "--pair-spec", str(source / "pairs.json"),
        ],
    }


def test_cli_prepare_and_reopen_from_only_the_detached_bundle(tmp_path, inputs, capsys):
    root = tmp_path / "review"
    assert prepared_refinement.main(["prepare", str(root), *inputs["arguments"]]) == 0
    result = json.loads(capsys.readouterr().out)
    observations = result["evidence"]["observations"]
    assert (observations["work"], observations["test"]) == (2, 1)
    assert observations["omitted_absences"] == [{"hkl": [0, 0, 2], "original_flag": 0}]
    chemistry = result["evidence"]["chemistry"]
    assert chemistry["five_prime_hydroxyls"] == [["A", 1], ["D", 1]]
    assert chemistry["backbone_links"] == [["A", 1, 2], ["D", 1, 2]]
    assert not (root / "AutoRefine").exists()
    shutil.rmtree(inputs["source"])
    detached = root.rename(tmp_path / "detached")
    assert prepared_refinement.main(["inspect", str(detached)]) == 0
    assert json.loads(capsys.readouterr().out) == result


@pytest.mark.parametrize("alteration", ["changed_flag", "unjustified_omission"])
def test_reflection_authority_refuses_before_output(tmp_path, inputs, capsys, alteration):
    rows = inputs["rows"][:]
    if alteration == "changed_flag":
        rows[0] = (*rows[0][:-1], 0)
    else:
        rows.pop()
    inputs["mtz"]("retained.mtz", "P 65", rows)
    root = tmp_path / "review"
    assert prepared_refinement.main(["prepare", str(root), *inputs["arguments"]]) == 2
    assert not root.exists()
    message = capsys.readouterr().err
    assert ("original Free R flag" if alteration == "changed_flag" else "measured absences") in message


def test_reopening_refuses_a_changed_model_even_when_the_input_root_is_gone(tmp_path, inputs, capsys):
    root = tmp_path / "review"
    assert prepared_refinement.main(["prepare", str(root), *inputs["arguments"]]) == 0
    capsys.readouterr()
    with (root / "inputs/model.pdb").open("a") as handle:
        handle.write("REMARK changed bytes\n")
    assert prepared_refinement.main(["inspect", str(root)]) == 2
    assert "missing, redirected or changed" in capsys.readouterr().err


def test_an_incomplete_attempt_leaves_the_root_and_cannot_be_overwritten(tmp_path, inputs, capsys):
    root = tmp_path / "review"
    assert prepared_refinement.main(["prepare", str(root), *inputs["arguments"]]) == 0
    capsys.readouterr()
    (root / "preflight_001").mkdir()
    receipt = (root / "prepared-source.json").read_bytes()
    assert prepared_refinement.main(["inspect", str(root), "--attempt", "1"]) == 2
    assert "preflight.json" in capsys.readouterr().err
    assert (root / "prepared-source.json").read_bytes() == receipt


def test_prepare_refuses_unbound_phil_includes(tmp_path, inputs, capsys):
    (inputs["source"] / "reviewed.phil").write_text("include file shared-model.phil\n")
    root = tmp_path / "review"
    assert prepared_refinement.main(["prepare", str(root), *inputs["arguments"]]) == 2
    assert "included declarations expanded" in capsys.readouterr().err
    assert not root.exists()
