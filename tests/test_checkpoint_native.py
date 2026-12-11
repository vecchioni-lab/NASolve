"""Bind a fresh Phenix reading to one explicitly named, unmodified checkpoint."""
import json
import shutil
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest

from nasolve.checkpoints import _file_reference, add_checkpoint, read_registry
from nasolve.cli import main
from nasolve.refinement_inputs import refinement_input_bytes
from nasolve.cif_native_monomers import FULL_MODEL_PHIL
from .test_checkpoints import make_checkpoint_run


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def native_stub(monkeypatch, *, fail=False, alter_pins=False, after=None):
    from nasolve import cif_native_validation, cli

    installation = SimpleNamespace(
        executables={"phenix.python": Path("phenix.python")}, environment={}, version="2.2.1-6174"
    )
    monkeypatch.setattr(cli, "discover_phenix", lambda config, explicit=None: installation)
    seen = []

    def capture(model, dictionaries, output_parent, executable, **options):
        assert options["inventory_detail"] == "linked" and options["policy_inventory"]
        assert options["phil_namespace_policy"] == "refinement-root-to-interpreter-v1"
        assert options["installed_library_only"] == (not dictionaries)
        assert executable == installation.executables["phenix.python"]
        files = [model, *dictionaries, *options["phil_files"]]
        seen.append([p.read_bytes() for p in files])
        native = output_parent / "cif-native-test"
        native.mkdir(parents=True)
        for p in files:
            assert output_parent != p.parent and p.parent not in output_parent.parents
        roles = ["model", *(["dictionary"] * len(dictionaries)), *(["phil"] * len(options["phil_files"]))]
        pins = [
            {"role": role, "sha256": digest(path), "size": path.stat().st_size}
            for role, path in zip(roles, files, strict=True)
        ]
        if alter_pins:
            pins.reverse()
        result = {
            "status": "FAILED" if fail else "REVIEW",
            "native_directory": str(native),
            "inputs": pins,
            "execution": {"returncode": 1 if fail else 0},
        }
        (native / "native_receipt.json").write_text(json.dumps(result))
        if after:
            after()
        return result

    monkeypatch.setattr(cif_native_validation, "inspect_native_bundle", capture)
    return seen


def args(run, output, name="postmr"):
    return ["checkpoints", "capture-native", str(run), "--from", name, "--out", str(output), "--json"]


def test_named_checkpoint_roundtrips_order_namespace_and_relocated_evidence(tmp_path, monkeypatch, capsys):
    src = make_checkpoint_run(tmp_path / "old")
    source = src / "PostMR/Restraints/narestraints.phil"
    source.write_bytes(FULL_MODEL_PHIL.encode())
    report = json.loads((src / "report.json").read_bytes())
    inputs = [source, src / "PostMR/Restraints/C38.cif", src / "PostMR/ReadySet/prepared_model.ligands.cif"]
    report["postmr"]["refinement_restraints"] = [_file_reference(path, src) for path in inputs]
    (src / "report.json").write_text(json.dumps(report))
    new_model = src / "replacement.pdb"
    new_model.write_bytes((src / "PostMR/Model/readyset_model.pdb").read_bytes() + b"\n")
    imported = add_checkpoint(src, name="measured placement", model=new_model)
    new_root = tmp_path / "relocated"
    shutil.copytree(src.parent.parent, new_root / "dataset")
    shutil.rmtree(tmp_path / "old")
    run = new_root / "dataset/AutoMR/run_001"
    _, before = read_registry(run)
    seen = native_stub(monkeypatch)
    out = tmp_path / "capture"
    assert main(args(run, out, "measured placement")) == 0
    result = json.loads(capsys.readouterr().out)
    assert result == json.loads((out / "capture.json").read_text())
    assert result["checkpoint"] == imported.checkpoint_id and result["native_status"] == "REVIEW"
    new_model_bytes = (run / "replacement.pdb").read_bytes()
    assert seen == [[new_model_bytes, b"data_C38\n", b"data_readyset\n",
                     refinement_input_bytes(FULL_MODEL_PHIL.encode())]]
    assert result["model_sha256"] == sha256(new_model_bytes).hexdigest()
    assert [row["role"] for row in result["sources"]] == ["model", "dictionary", "dictionary", "phil"]
    assert result["sources"][-1]["source_sha256"] != result["sources"][-1]["execution_sha256"]
    moved = out.rename(tmp_path / "moved-capture")
    receipt = moved / result["receipt"]["relative_path"]
    assert digest(receipt) == result["receipt"]["sha256"]
    _, after = read_registry(run)
    assert after == before


def test_existing_destination_and_numbered_run_are_preserved(tmp_path, monkeypatch, capsys):
    run = make_checkpoint_run(tmp_path)
    seen = native_stub(monkeypatch)
    used = tmp_path / "used"
    used.mkdir()
    for out in (used, run / "unexpected-native-reading"):
        assert main(args(run, out)) == 2
    assert not (run / "unexpected-native-reading").exists() and not list(used.iterdir()) and not seen
    assert not (run / "AutoRefine").exists()


def test_native_failure_retains_receipt_without_success(tmp_path, monkeypatch, capsys):
    run = make_checkpoint_run(tmp_path)
    seen = native_stub(monkeypatch, fail=True)
    out = tmp_path / "refused"
    assert main(args(run, out)) == 2
    report = json.loads((out / "capture.json").read_bytes())
    assert seen and report["native_status"] == "FAILED"
    assert (out / report["receipt"]["relative_path"]).is_file()
    assert not (run / "AutoRefine").exists()


def test_source_changed_during_capture_cannot_create_completed_binding(tmp_path, monkeypatch):
    run = make_checkpoint_run(tmp_path)
    model = run / "PostMR/Model/readyset_model.pdb"
    seen = native_stub(monkeypatch, after=lambda: model.write_bytes(b"changed"))
    out = tmp_path / "changed"
    assert main(args(run, out)) == 2
    assert seen and not (out / "capture.json").exists()
    assert list(out.rglob("native_receipt.json"))


def test_explicit_checkpoint_required_and_bad_reference_is_early(tmp_path, monkeypatch):
    run = make_checkpoint_run(tmp_path)
    seen = native_stub(monkeypatch)
    out = tmp_path / "never"
    with pytest.raises(SystemExit):
        main(["checkpoints", "capture-native", str(run), "--out", str(out)])
    assert main(args(run, out, "unknown")) == 2
    assert not seen and not out.exists()


def test_native_reading_with_different_input_order_cannot_back_a_checkpoint(tmp_path, monkeypatch):
    run = make_checkpoint_run(tmp_path)
    seen = native_stub(monkeypatch, alter_pins=True)
    out = tmp_path / "wrong-order"
    assert main(args(run, out)) == 2
    assert seen and not (out / "capture.json").exists()
    assert list(out.rglob("native_receipt.json"))
