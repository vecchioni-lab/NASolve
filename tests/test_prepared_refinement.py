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


def test_prepared_source_exposes_a_separate_refinement_and_inspection_command(tmp_path, inputs, capsys):
    root = tmp_path / "review"
    assert prepared_refinement.main(["prepare", str(root), *inputs["arguments"]]) == 0
    capsys.readouterr()
    with pytest.raises(SystemExit) as finished:
        prepared_refinement.main(["refine", "--help"])
    assert finished.value.code == 0
    assert "--timeout" in capsys.readouterr().out
    assert prepared_refinement.main(["inspect", str(root), "--refinement", "1"]) == 2
    assert "refinement.json" in capsys.readouterr().err
    assert not (root / "refinement_001").exists()


@pytest.mark.parametrize("failure", [None, "force", "writer", "flags", "timeout", "printed_b", "tensor"])
def test_numbered_refinement_reopens_without_relaunch(tmp_path, inputs, capsys, monkeypatch, failure):
    """Exercise the public handoff across the existing native owner's boundary."""
    from contextlib import contextmanager
    import subprocess
    from types import SimpleNamespace

    import gemmi
    import numpy as np

    from nasolve import campaign_process, refinement_counted, refinement_parallelity
    from nasolve.campaign_records import read_record, write_record
    from nasolve.run_context import artifact_reference

    if failure in ("printed_b", "tensor"):
        # 0.2003 A² in each diagonal field implies B=15.81505… after
        # ANISOU rounding. The original full precision B can print 15.81.
        parent = inputs["source"] / "model.pdb"
        lines = parent.read_text().splitlines()
        atom = lines[1]
        assert atom.startswith("ATOM  ")
        lines[1] = atom[:60] + " 15.81" + atom[66:]
        tensor = (2003, 2003, 2003, 1, 2, 3)
        lines.insert(2, "ANISOU" + atom[6:27] + " " + "".join(f"{v:7}" for v in tensor) + atom[70:])
        parent.write_text("\n".join([*lines, ""]))
    root = tmp_path / "review"
    assert prepared_refinement.main(["prepare", str(root), *inputs["arguments"]]) == 0
    source_bytes = (root / "prepared-source.json").read_bytes()
    evidence = json.loads(capsys.readouterr().out)["evidence"]
    phases = []
    budgets = []

    def prepare_execution(attempt, *, checkpoint, parent, inputs, runtime_policy, **kwargs):
        assert checkpoint == prepared_refinement.CHECKPOINT
        assert kwargs["macro_cycles"] == 1
        request = attempt / "request.json"
        write_record(request, {"parent": parent, "policy_id": runtime_policy,
                    "inputs": [artifact_reference(path, attempt) for path in inputs],
                    "counted_intent": {"current_recipe_sha256": evidence["current_recipe_sha256"]}})
        return prepared_refinement._reference(request, attempt), ["preflight"], ["refine"]

    def read_request(attempt, reference, *, checkpoint):
        return read_record(prepared_refinement._file(attempt, reference))

    def seal_admission(attempt, request, *, checkpoint, preflight_returncode):
        assert preflight_returncode == 0
        path = attempt / "admission.json"
        write_record(path, {"scope": {"cycles": 1}, "compiled_binding_sha256": "compiled",
                            "provider_selection_sha256": "providers"})
        return prepared_refinement._reference(path, attempt)

    def read_admission(attempt, request, admission, *, checkpoint):
        return read_record(prepared_refinement._file(attempt, admission))

    def inventory(attempt, admission, chemistry):
        changed = failure == "force" and attempt.name.startswith("refinement_")
        return {"backbone_links": 2, "native_terms": 99,
                "native_term_sha256": "changed" if changed else "native", "image_terms": 7}

    @contextmanager
    def refinement_command(attempt, request, admission, **options):
        yield ["refine"]

    def finish_execution(attempt, request, *, checkpoint, preflight_returncode,
                         refinement_returncode, counted_admission):
        assert preflight_returncode == refinement_returncode == 0
        path = attempt / "execution.json"
        write_record(path, {"request": request, "counted_admission": counted_admission})
        return prepared_refinement._reference(path, attempt)

    def validate_execution(attempt, execution, **options):
        assert options["parent"] == "prepared-source"
        return read_record(prepared_refinement._file(attempt, execution))

    def native_process(command, *, cwd, log_path, timeout_seconds, on_process, **options):
        phases.append(command[0])
        budgets.append(timeout_seconds)
        log_path.write_text("native process fixture\n")
        on_process({"pid": 12345})
        if command[0] == "preflight":
            return 0
        if failure == "timeout":
            error = subprocess.TimeoutExpired(command, timeout_seconds)
            error.stopped_verified = True
            raise error
        written_model = cwd / "refined_001.pdb"
        shutil.copyfile(root / "inputs/model.pdb", written_model)
        if failure in ("printed_b", "tensor"):
            lines = written_model.read_text().splitlines()
            if failure == "printed_b":
                lines[1] = lines[1][:60] + " 15.82" + lines[1][66:]
            else:
                lines[2] = lines[2][:63] + "      4" + lines[2][70:]
            written_model.write_text("\n".join([*lines, ""]))
        table = gemmi.read_mtz_file(str(root / "inputs/observations.mtz"))
        for before, after in (("F", "F-obs"), ("SIGF", "SIGF-obs"), ("FreeR_flag", "R-free-flags")):
            table.column_with_label(before).label = after
        for label, kind in (("F-obs-filtered", "F"), ("SIGF-obs-filtered", "Q")):
            table.add_column(label, kind)
        rows = [(*row, row[3], row[4]) for row in inputs["rows"]]
        if failure == "flags":
            rows[1] = (*rows[1][:5], 2, *rows[1][6:])
        table.set_data(np.asarray(rows, dtype=np.float32))
        table.write_to_file(str(cwd / "refined_001.mtz"))
        native = cwd / "parallelity_runtime/refine"
        native.mkdir(parents=True)
        digest = "wrong" if failure == "writer" else prepared_refinement.file_sha256(written_model)
        (native / "result.json").write_text(json.dumps(
            {"written_model": {"sha256": digest, "size": written_model.stat().st_size}}))
        return 0

    phenix = SimpleNamespace(version="2.2.1-6174", environment={},
                             executables={"phenix.python": Path("python"), "phenix.refine": Path("phenix.refine")})
    monkeypatch.setattr(prepared_refinement, "_discover_native", lambda _: phenix)
    monkeypatch.setattr(refinement_parallelity, "prepare_execution", prepare_execution)
    monkeypatch.setattr(refinement_parallelity, "read_execution_request", read_request)
    monkeypatch.setattr(refinement_parallelity, "finish_execution", finish_execution)
    monkeypatch.setattr(refinement_parallelity, "validate_execution", validate_execution)
    monkeypatch.setattr(refinement_counted, "seal_admission", seal_admission)
    monkeypatch.setattr(refinement_counted, "read_admission", read_admission)
    monkeypatch.setattr(refinement_counted, "refinement_command", refinement_command)
    monkeypatch.setattr(prepared_refinement, "_native_inventory", inventory)
    monkeypatch.setattr(campaign_process, "run_owned_command", native_process)
    monkeypatch.setattr(subprocess, "Popen", lambda *args, **kwargs: SimpleNamespace(pid=12344, wait=lambda **kw: 0))

    assert prepared_refinement.main(["preflight", str(root)]) == 0
    prior = json.loads(capsys.readouterr().out)["preflight"]
    preflight_file = root / "preflight_001/preflight.json"
    preflight_bytes = preflight_file.read_bytes()
    assert prior["status"] == "PREFLIGHT_ADMITTED_REVIEW"

    expected_status = 0 if failure in (None, "printed_b") else 2
    command = ["refine", str(root), "--preflight", "1", "--timeout", "10"]
    assert prepared_refinement.main(command) == expected_status
    refined = json.loads(capsys.readouterr().out)["refinement"]
    assert phases == (["preflight"] if failure == "force" else ["preflight", "refine"])
    assert all(0 < budget < 10 for budget in budgets)
    if len(budgets) == 2:
        assert budgets[1] < budgets[0]
    if expected_status == 0:
        assert refined["status"] == "REFINEMENT_WRITTEN_REVIEW"
        assert (refined["child"]["work"], refined["child"]["test"]) == (2, 1)
        assert refined["execution"] is not None
    else:
        assert refined["status"] == "REFINEMENT_REFUSED"
        assert refined["child"] is None
        assert refined["error"]["phase"] == {
            "force": "admission", "writer": "write", "flags": "write", "timeout": "refine", "tensor": "write",
        }[failure]
        if failure == "timeout":
            assert refined["error"]["process_stop_verified"] is True
    assert prepared_refinement.main(command) == 2
    assert "File exists" in capsys.readouterr().err
    assert (root / "prepared-source.json").read_bytes() == source_bytes
    assert preflight_file.read_bytes() == preflight_bytes
    assert not (root / "preflight_001/AutoRefine/round_001/parallelity_runtime/refine").exists()

    shutil.rmtree(inputs["source"])
    detached = root.rename(tmp_path / "relocated")
    assert prepared_refinement.main(["inspect", str(detached), "--refinement", "1"]) == expected_status
    default = json.loads(capsys.readouterr().out)
    assert default["refinement"] == refined and "final_pairs" not in default
    view = ["inspect", str(detached), "--refinement", "1", "--pair-geometry"]
    if expected_status == 0:
        model = detached / "refinement_001" / refined["child"]["model"]["relative_path"]
        source = default["prepared_source"]
        row = {"pair_id": "G-and-C", "purpose": "selected", "geometry": {
            "bond": {"count": 3, "rms_deviation_angstrom": 0.167},
            "angle": {"count": 0, "rms_deviation_degrees": None},
        }}
        native = {
            "pairs": [row], "pair_geometry": row["geometry"], "force_sites_sha256": "force",
            "source_model_sha256": source["files"]["model"]["sha256"],
            "recipe_sha256": evidence["current_recipe_sha256"], "unclassified_native_terms": [],
            "coverage": {"native_requested_term_count": 0, "additive_requested_term_count": 3},
        }

        def saved(run, reference, *, checkpoint, parent, model):
            assert run == detached / "refinement_001" and parent == "prepared-source"
            assert reference == refined["execution"] and checkpoint == prepared_refinement.CHECKPOINT
            assert model == run / refined["child"]["model"]["relative_path"]
            return native

        monkeypatch.setattr(refinement_parallelity, "read_execution_pair_geometry", saved)
        assert prepared_refinement.main(view) == 0
        output = capsys.readouterr().out
        assert "A1 → D1" in output and "x,y,z" in output and "0.167" in output
        assert "UNASSESSED" in output and "—" in output
        assert prepared_refinement.main([*view, "json"]) == 0
        result = json.loads(capsys.readouterr().out)
        pairs = result.pop("final_pairs")
        assert result == default
        assert pairs["scientific_acceptance"] is False and pairs["covalent_geometry"] == "UNASSESSED"
        assert pairs["written_model_sha256"] == refined["child"]["model"]["sha256"]
        first, = pairs["pairs"]
        assert first["geometry"] == row["geometry"] and first["pair_id"] == "G-and-C"
        assert first["target_operator_xyz"] == "x,y,z"
        assert [s["chain"] for s in first["sites"]] == ["A", "D"]
        for rec, key in [(native, "source_model_sha256"), (native, "recipe_sha256"), (row, "pair_id")]:
            with monkeypatch.context() as bad:
                bad.setitem(rec, key, "wrong")
                assert prepared_refinement.main(view) == 2
                assert "pair" in capsys.readouterr().err.lower()
        monkeypatch.setattr(refinement_parallelity, "read_execution_pair_geometry", lambda *a, **kw: None)
        assert prepared_refinement.main(view) == 2
        assert "capture" in capsys.readouterr().err
        assert prepared_refinement.main(["inspect", str(detached), "--pair-geometry"]) == 2
        assert "--refinement" in capsys.readouterr().err
        with model.open("a") as handle:
            handle.write("REMARK changed writer bytes\n")
        assert prepared_refinement.main(["inspect", str(detached), "--refinement", "1"]) == 2
        assert "native writer evidence" in capsys.readouterr().err
    else:
        assert prepared_refinement.main(view) == 2
        assert "written" in capsys.readouterr().err
    assert phases == (["preflight"] if failure == "force" else ["preflight", "refine"])


@pytest.mark.parametrize("change", ["B", "Q", "missing", "detached", "reversed", "isotropic", "invalid_parent"])
def test_fixed_adps_reject_an_unexplained_change(change):
    atom = b"ATOM      1  N1   DC A   1       1.000   2.000   3.000  1.00 15.81           N  "
    tensor = b"ANISOU" + atom[6:27] + b" " + b"   2003   2003   2003      1      2      3"
    old = atom + b"\n" + tensor
    new = old.replace(b"15.81", b"15.82")
    if change == "B":
        new = new.replace(b"15.82", b"15.83")
    elif change == "Q":
        new = new.replace(b"  1.00 ", b"  0.90 ")
    elif change == "missing":
        new = atom
    elif change == "detached":
        new = new.replace(b"ANISOU    1", b"ANISOU    2")
    elif change == "reversed":
        old, new = new, old
    elif change == "isotropic":
        old, new = atom, atom.replace(b"15.81", b"15.82")
    else:
        old = old.replace(b"15.81", b"15.80")
    with pytest.raises(ValueError):
        prepared_refinement._check_fixed_adps(old, new)
