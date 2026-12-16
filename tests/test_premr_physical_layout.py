"""Physical layout inputs must reach every drawing-campaign consumer."""
import json

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from nasolve.pre_mr import verify_search
from nasolve.pre_mr_batch import prepare_batch
from .test_pre_mr_batch import requested, templates
from .test_pre_mr_drawing import triangle_draw
from .test_pre_mr_placements import install_test_launcher

pytest.importorskip("gemmi")


def inputs(root, monkeypatch):
    request, data = requested(root)
    drawing, text = triangle_draw()
    target = request.parent / "order file.txt"
    target.write_text(text)
    axes = list("BDF")
    card = request.parent / "physical.json"
    card.write_text(json.dumps({
        "schema": "nasolve.duplex-layout/1", "axes": axes, "physical_five_prime": "hydroxyl",
        "pair_runs": [run for group in drawing["groups"] for run in group["runs"]],
        "target_sha256": file_sha256(target),
    }))
    row = data["datasets"][0]
    del row["drawing"]
    row.update(layout=card.name, target=target.name, centre="G", axes=axes)
    templates(monkeypatch, target)
    request.write_text(json.dumps(data))
    return request, data, target, card


def test_mixed_original_inputs_reopen_without_their_source_paths(tmp_path, monkeypatch):
    request, _, target, card = inputs(tmp_path, monkeypatch)
    out = tmp_path / "campaign"
    assert main(["campaign", "premr", str(request), "--out", str(out), "--coot", str(target),
                 "--build-whole-on-fallback", "--max-new-searches", "0"]) == 0
    first, second = json.loads((out / "prepared/batch.json").read_bytes())["datasets"]
    assert first["status"] == second["status"] == "READY_FOR_PHASER"
    assert first["input_sha256"]["layout"] == file_sha256(card)
    assert "drawing" not in first["input_sha256"] and "layout" not in second["input_sha256"]
    assert first["design_repeat"]["centre"] == "G"
    assert first["design_repeat"]["status"] == "THREEFOLD_DESIGN"
    plan = json.loads((out / "placements/plan.json").read_bytes())
    role = plan["cases"][first["id"]]["roles"]["whole"]["build_on_fallback"]
    assert role["centre"] == "G" and role["starts"] == {"G": 1}
    packet = out / "placements/cases/first crystal/duplexes"
    assert (packet / "origin/layout.json").read_bytes() == card.read_bytes()
    assert not (packet / "origin/drawing.json").exists()
    assert verify_search(packet)["target_nucleotides"] == 24
    assert not (packet / "searches").exists()
    request.parent.rename(tmp_path / "previous")
    moved = out.rename(tmp_path / "moved")
    assert main(["campaign", "premr", str(moved), "--max-new-searches", "0", "--review-ranks"]) == 0
    (moved / "placements/cases/first crystal/duplexes/origin/layout.json").write_text("{}")
    assert main(["campaign", "premr", str(moved), "--max-new-searches", "0"]) == 2


def test_physical_centre_and_order_reach_fallback_after_search(tmp_path, monkeypatch):
    from nasolve import premr_campaign_build

    request, _, target, _ = inputs(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    seen = []

    def capture(_out, **kwargs):
        seen.append((kwargs["centre"], kwargs["starts"], kwargs["axes"]))
        raise ValueError("Stop before external geometry")

    monkeypatch.setattr(premr_campaign_build, "build_whole", capture)
    out = tmp_path / "campaign"
    assert main(["campaign", "premr", str(request), "--out", str(out), "--coot", str(target),
                 "--build-whole-on-fallback", "--dataset", "first crystal"]) == 0
    assert seen == [("G", {"G": 1}, list("BDF"))]
    whole = json.loads((out / "placements/progress.json").read_bytes())["datasets"]["first crystal"]["whole"]
    assert whole["status"] == "CONSTRUCTION_REVIEW" and "external geometry" in whole["next"]


@pytest.mark.parametrize("change", ["ambiguous", "no-centre", "override", "issues", "null"])
def test_layout_has_one_physical_authority(tmp_path, monkeypatch, change):
    request, data, _, card = inputs(tmp_path, monkeypatch)
    row = data["datasets"][0]
    if change == "ambiguous":
        row.update(drawing=card.name)
    elif change == "no-centre":
        del row["centre"]
    elif change == "override":
        row["strand_starts"] = ["G=2"]
    elif change == "issues":
        row["accepted_issues"] = ["duplicate-label"]
    else:
        row["centre"] = None
    request.write_text(json.dumps(data))
    out = tmp_path / "out"
    with pytest.raises(ValueError):
        prepare_batch(request, out)
    assert not out.exists()


@pytest.mark.parametrize("change", ["order", "axis-order", "centre", "schema", "duplicate"])
def test_bad_layout_does_not_start_coot_or_discard_valid_sibling(tmp_path, monkeypatch, change):
    request, data, target, card = inputs(tmp_path, monkeypatch)
    if change == "order":
        target.write_text(target.read_text() + "\n")
    elif change == "axis-order":
        data["datasets"][0]["axes"] = list("DFB")
    elif change == "centre":
        data["datasets"][0]["centre"] = "A"
    elif change == "schema":
        card.write_text(card.read_text().replace("layout/1", "layout/2"))
    else:
        card.write_text('{"axes":[],' + card.read_text()[1:])
    request.write_text(json.dumps(data))
    out = tmp_path / "prepared"
    bad, good = prepare_batch(request, out, target)["datasets"]
    assert bad["stage"] == "layout" and bad["status"] == "REVIEW"
    assert not (out / "datasets/first crystal/parts").exists()
    assert good["status"] == "READY_FOR_PHASER"


def test_physical_order_and_centre_follow_rank_into_doctor(tmp_path, monkeypatch):
    from nasolve import premr_rank_review
    request, _, target, _ = inputs(tmp_path, monkeypatch)
    out = tmp_path / "prepared"
    first, _ = prepare_batch(request, out, target)["datasets"]
    root = out / first["packet"]
    setup = verify_search(root)
    seen = []

    def inspect(model, design, order, **kwargs):
        assert design == root / "origin/layout.json"
        assert order.read_bytes() == target.read_bytes()
        assert kwargs["axes"] == list("BDF") and kwargs["centre"] == "G"
        seen.append((kwargs["target_starts"], kwargs.get("source_starts")))
        return {"action": "REVIEW_BACKBONE_PATHS"}

    monkeypatch.setattr(premr_rank_review, "assess", inspect)
    for role in ("duplexes", "whole"):
        details = premr_rank_review._doctor(tmp_path, root, setup, tmp_path / "rank.pdb", role)
        assert details["action"] == "REVIEW_BACKBONE_PATHS"
    assert seen == [({"G": 1}, None), ({"G": 1}, {"G": 1})]


def test_rank_reopens_an_actual_physical_order_after_relocation(tmp_path, monkeypatch):
    from nasolve.premr_rank_review import _doctor
    from .test_drawn_register_constructor import inputs as register_inputs

    model, drawing, *_ = register_inputs(tmp_path, source=3, target=3)
    reviewed = json.loads(drawing.with_name("layout.json").read_bytes())
    assert reviewed.pop("drawing")["starts"] == {"G": 3}
    reviewed["schema"] = "nasolve.duplex-layout/1"
    request, _, target, card = inputs(tmp_path, monkeypatch)
    target.write_bytes(drawing.with_name("target.txt").read_bytes())
    card.write_text(json.dumps(reviewed))
    out = tmp_path / "prepared"
    first, _ = prepare_batch(request, out, target)["datasets"]
    root = (out / first["packet"]).rename(tmp_path / "moved")
    request.parent.rename(tmp_path / "original-data")
    drawing.parent.rename(tmp_path / "original-review")
    stage = tmp_path / "assessment"
    stage.mkdir()
    result = _doctor(stage, root, verify_search(root), model, "whole")
    doctor = json.loads((stage / result["doctor"]).read_bytes())
    assert doctor["action"] == "MEASURE_DIFFERENCE_MAP"
    assert doctor["source_centre_start"] == doctor["target_centre_start"] == 1
    assert doctor["design"]["centre"] == "G"
    assert doctor["design"]["target_join_count"] == 17
    assert doctor["construction"] and doctor["inputs"]["design"]["sha256"] == first["input_sha256"]["layout"]
    assert not doctor["adopted"]


def test_relabelled_centre_cannot_enter_a_prepared_campaign(tmp_path, monkeypatch):
    request, data, target, _ = inputs(tmp_path, monkeypatch)
    out = tmp_path / "prepared"
    prepare_batch(request, out, target)
    data["datasets"][0]["centre"] = "A"
    (out / "request.json").write_text(json.dumps(data))
    record = json.loads((out / "batch.json").read_bytes())
    record["request"]["sha256"] = file_sha256(out / "request.json")
    (out / "batch.json").write_text(json.dumps(record))
    execution = tmp_path / "execution"
    assert main(["campaign", "premr", str(out), "--out", str(execution), "--max-new-searches", "0"]) == 2
    assert not execution.exists()
