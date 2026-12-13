import json
from types import SimpleNamespace

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from .test_pre_mr_drawing import write_inputs
from .test_pre_mr_parts import coot_templates
from .test_pre_mr_workset import ROWS, source_mtz


def requested(tmp_path):
    inputs = tmp_path / "data"
    inputs.mkdir()
    drawing, target = write_inputs(inputs)
    source_mtz(inputs / "one.mtz", ROWS)
    source_mtz(inputs / "two.mtz", ROWS, labels=("F2", "S2", "FRE2"))
    shared = {"drawing": drawing.name, "target": target.name, "axes": ["A", "B"], "five_prime": "hydroxyl"}
    one = {**shared, "id": "first crystal", "observations": "one.mtz", "amplitude": "FP", "sigma": "SIGFP",
           "free_label": "FREE", "test_value": 0}
    two = {**shared, "id": "second", "observations": "two.mtz", "amplitude": "F2", "sigma": "S2",
           "free_label": "FRE2", "test_value": 1}
    return inputs / "collection.json", {"schema": "nasolve.premr-drawing-batch/1", "datasets": [one, two]}


def run(request, data, output, coot):
    request.write_text(json.dumps(data))
    return main(["premr", "batch-prepare", str(request), "--coot", str(coot), "--out", str(output)])


def templates(monkeypatch, coot):
    from nasolve import pre_mr_parts

    monkeypatch.setattr(pre_mr_parts, "installation_from_candidate",
                        lambda _: SimpleNamespace(version="synthetic", executable=coot))
    monkeypatch.setattr(pre_mr_parts, "_templates", coot_templates)


def test_distinct_crystals_prepare_only_their_own_work_rows_and_relocate(tmp_path, monkeypatch):
    pytest.importorskip("gemmi")
    request, data = requested(tmp_path)
    coot = request.parent / "sequence.txt"
    templates(monkeypatch, coot)
    output = tmp_path / "prepared"
    assert run(request, data, output, coot) == 0
    result = json.loads((output / "batch.json").read_bytes())
    assert result["status"] == "PREPARED"
    assert result["request"]["sha256"] == file_sha256(request)
    assert [d["status"] for d in result["datasets"]] == ["READY_FOR_PHASER"] * 2
    inputs = request.parent
    previous = file_sha256(output / "batch.json")
    assert run(request, data, output, coot) == 2
    assert file_sha256(output / "batch.json") == previous
    proofs = []
    for item, spec in zip(result["datasets"], data["datasets"], strict=True):
        packet = output / item["packet"]
        assert not (packet / "searches").exists()
        assert (packet / "origin/drawing.json").read_bytes() == (inputs / "from-drawing.json").read_bytes()
        setup = json.loads((packet / "setup.json").read_bytes())
        assert setup["status"] == "UNPLACED" and len(setup["bodies"]) == 2
        assert item["setup_sha256"] == file_sha256(packet / "setup.json")
        selection = setup["work_selection"]
        assert selection["source_sha256"] == file_sha256(inputs / spec["observations"])
        assert (selection["flag_label"], selection["test_value"]) == (spec["free_label"], spec["test_value"])
        assert main(["premr", "verify", str(packet), "--observed-mtz", str(inputs / spec["observations"])]) == 0
        proofs.append(selection["work_sha256"])
    assert proofs[0] != proofs[1]
    moved = tmp_path / "relocated"
    output.rename(moved)
    inputs.rename(tmp_path / "unavailable-original")
    for entry in result["datasets"]:
        assert main(["premr", "verify", str(moved / entry["packet"])]) == 0


def test_one_held_drawing_does_not_replace_another_crystals_packet(tmp_path, monkeypatch):
    request, data = requested(tmp_path)
    first = data["datasets"][0]
    first["accepted_issues"] = ["not-the-drawing"]
    coot = request.parent / "sequence.txt"
    templates(monkeypatch, coot)
    root = tmp_path / "mixed"
    assert run(request, data, root, coot) == 2
    result = json.loads((root / "batch.json").read_bytes())
    assert result["status"] == "REVIEW"
    held, ready = result["datasets"]
    assert held["status"] == "REVIEW" and held["stage"] == "layout" and "accept-issue" in held["reason"]
    assert "packet" not in held and ready["status"] == "READY_FOR_PHASER"
    assert not (root / "datasets" / held["id"] / "search/setup.json").exists()
    assert main(["premr", "verify", str(root / ready["packet"])]) == 0


def test_wrong_original_test_value_leaves_one_search_in_review(tmp_path, monkeypatch):
    request, data = requested(tmp_path)
    data["datasets"][1]["test_value"] = 91
    coot = request.parent / "sequence.txt"
    templates(monkeypatch, coot)
    out = tmp_path / "flag-review"
    assert run(request, data, out, coot) == 2
    ready, held = json.loads((out / "batch.json").read_bytes())["datasets"]
    assert ready["status"] == "READY_FOR_PHASER"
    assert held["status"] == "REVIEW" and held["stage"] == "search" and "test value" in held["reason"]
    assert "packet" not in held
    assert not (out / "datasets" / held["id"] / "search/setup.json").exists()


def test_an_order_cannot_change_after_another_crystals_build_starts(tmp_path, monkeypatch):
    from nasolve import pre_mr_batch

    request, data = requested(tmp_path)
    coot = request.parent / "sequence.txt"
    templates(monkeypatch, coot)
    build = pre_mr_batch.build_parts
    second_target = request.parent / "next.fa"
    second_target.write_bytes((request.parent / data["datasets"][1]["target"]).read_bytes())
    data["datasets"][1]["target"] = second_target.name
    original_digest = file_sha256(second_target)

    def change_next_source(*args):
        result = build(*args)
        second_target.write_bytes(second_target.read_bytes() + b"\n")
        return result

    monkeypatch.setattr(pre_mr_batch, "build_parts", change_next_source)
    out = tmp_path / "changed"
    assert run(request, data, out, coot) == 2
    first, second = json.loads((out / "batch.json").read_bytes())["datasets"]
    assert first["status"] == "READY_FOR_PHASER" and second["status"] == "REVIEW"
    assert "changed" in second["reason"] and second["input_sha256"]["target"] == original_digest


@pytest.mark.parametrize("alter", [
    lambda jobs: jobs[1].update(id=jobs[0]["id"].upper()),
    lambda jobs: jobs[1].update(id="../first"),
    lambda jobs: jobs[1].update(test_value=True),
    lambda jobs: jobs[1].update(test_vaule=0),
])
def test_invalid_declarations_are_refused_before_writing_or_building(tmp_path, alter):
    request, data = requested(tmp_path)
    alter(data["datasets"])
    out = tmp_path / "invalid"
    assert run(request, data, out, request) == 2
    assert not out.exists()
