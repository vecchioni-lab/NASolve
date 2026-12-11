import json
from hashlib import sha256

import pytest

from nasolve.pre_mr_prediction import prediction_inputs
from .test_pre_mr import model


def make_handoff(root):
    logged = root / "naprep"
    logged.mkdir()
    body = model(root / "candidate.pdb")
    seq = root / "target.txt"
    seq.write_text("A = A\n")
    source = logged / "returned.cif"
    source.write_text("source fixture")
    card = root / "nasolve.txt"
    card.write_text("[automr]\nmode = nonstandard\nmodel = candidate.pdb\nsequence_file = target.txt\n")

    def bound(path, key="file"):
        return {key: str(path.relative_to(root)), "sha256": sha256(path.read_bytes()).hexdigest()}

    record = {
        "schema": "naprep.handoff/1",
        "sequence": bound(seq),
        "model": bound(body),
        "nasolve": bound(card, "input"),
        "source_model": bound(source),
        "provider": {"engine": "AlphaFold Server", "selection": "model_0"},
        "design": {"id": "drawing-1"},
    }
    receipt = logged / "naprep-provenance.json"
    receipt.write_text(json.dumps(record))
    return receipt, record


def test_whole_handoff_and_refusal_when_prediction_changes(tmp_path):
    make_handoff(tmp_path)
    target, body, evidence = prediction_inputs(tmp_path)
    assert body.name == "candidate.pdb" and target.name == "target.txt"
    assert evidence["design"] == "drawing-1"
    (tmp_path / "naprep/returned.cif").write_text("replaced")
    with pytest.raises(ValueError, match="source_model"):
        prediction_inputs(tmp_path)


def test_correctly_hashed_wrong_sequence_is_not_a_handoff(tmp_path):
    receipt, r = make_handoff(tmp_path)
    seq = tmp_path / "target.txt"
    seq.write_text("A = G\n")
    r["sequence"]["sha256"] = sha256(seq.read_bytes()).hexdigest()
    receipt.write_text(json.dumps(r))
    with pytest.raises(ValueError, match="different sequence"):
        prediction_inputs(tmp_path)


def test_handoff_digest_cannot_point_outside_dataset(tmp_path):
    root = tmp_path / "dataset"
    root.mkdir()
    receipt, r = make_handoff(root)
    external = tmp_path / "returned.cif"
    (root / "naprep/returned.cif").rename(external)
    r["source_model"]["file"] = "../returned.cif"
    receipt.write_text(json.dumps(r))
    with pytest.raises(ValueError, match="source_model"):
        prediction_inputs(root)


def test_prediction_to_search_packet_keeps_source_after_relocation(tmp_path):
    from nasolve.cli import main
    from .test_pre_mr import work_mtz

    handoff = tmp_path / "prediction"
    handoff.mkdir()
    receipt, _ = make_handoff(handoff)
    packet = tmp_path / "trial"
    assert (
        main(
            [
                "pre-mr",
                "prepare",
                "--naprep-handoff",
                str(handoff),
                "--work-mtz",
                str(work_mtz(tmp_path / "work.mtz")),
                "--out",
                str(packet),
            ]
        )
        == 0
    )
    assert (packet / "origin/naprep-provenance.json").read_bytes() == receipt.read_bytes()
    receipt.unlink()
    relocated = tmp_path / "moved"
    packet.rename(relocated)
    assert main(["pre-mr", "verify", str(relocated)]) == 0
    setup = relocated / "setup.json"
    original = setup.read_bytes()
    altered = json.loads(original)
    altered["prediction_source"]["design"] = "mislabelled"
    setup.write_text(json.dumps(altered))
    assert main(["pre-mr", "verify", str(relocated)]) == 2
    setup.write_bytes(original)
    (relocated / "origin/naprep-provenance.json").write_bytes(b"{}")
    assert main(["pre-mr", "verify", str(relocated)]) == 2
