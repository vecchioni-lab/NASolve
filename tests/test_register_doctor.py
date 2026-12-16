"""A drawing can distinguish a missing path, a wrong sequence and a plausible nick."""
import json
from pathlib import Path

import pytest

gemmi = pytest.importorskip("gemmi")
pytest.importorskip("numpy")

from .test_drawn_register_constructor import inputs
from .test_nick_register import compare, comparison_inputs


def assess_inputs(model, drawing, order, out):
    from nasolve.register_doctor import assess
    return assess(model, drawing, order, axes=["B", "D", "F"], out=out)


def test_source_and_order_can_independently_nominate_one_centre_cut(tmp_path):
    model, drawing, order, _, _ = inputs(tmp_path)
    out = tmp_path / "result"
    result = assess_inputs(model, drawing, order, out)
    assert result["action"] == "COMPARE_ORDERED_CENTRE_CUT"
    assert result["model"]["site_count"] == 24
    assert result["model"]["joined_steps"] == 17
    assert result["parent"]["sha256"] == result["inputs"]["model"]["sha256"]
    assert result["source_centre_start"] == 1 and result["target_centre_start"] == 3
    assert (out / result["construction"]).is_file()
    assert result["map_review"] is None


@pytest.mark.parametrize("change, action", [("break", "REVIEW_BACKBONE_PATHS"),
                                             ("letter", "RETHREAD_SEQUENCE"),
                                             ("cap", "REVIEW_TERMINAL_CHEMISTRY")])
def test_chemical_decision_precedes_any_recut(tmp_path, change, action):
    model, drawing, order, _, _ = inputs(tmp_path, cap=change=="cap")
    st = gemmi.read_structure(str(model))
    if change == "break":
        st[0][0][1].find_atom("P", "*").pos.x += 7
    if change == "letter":
        r = st[0][0][1]
        r.name = "DA" if r.name != "DA" else "DT"
    st.make_mmcif_document().write_file(str(model))
    report = assess_inputs(model, drawing, order, tmp_path / "result")
    assert report["action"] == action
    assert report["construction"] is None
    if change == "break":
        assert report["model"]["broken_steps"][0]["O3_P_A"] > 2.1


def test_existing_packet_yields_reversible_site_specific_decision(tmp_path):
    from nasolve.register_triage import followup
    paths = comparison_inputs(tmp_path, source_start=2, alternative_start=4)
    out = tmp_path / "packet"
    packet = compare(paths, out, include_reversed=True)
    decision = followup(out / "packet.json")
    assert decision == json.loads((out / packet["repair_decision"]).read_bytes())
    assert decision["next"]["action"] == "TEST_LOCAL_CENTRE_CUT"
    chosen = decision["trials"][decision["next"]["trial_index"]]
    assert chosen["target_centre_start"] == 4 and chosen["rod_shift"] == 0
    assert chosen["nominated_sites"] == [["V", 102, ""]]
    assert decision["parent"]["sha256"] == packet["inputs"]["model"]["sha256"]
    assert len(decision["assignments"]) == 12
    assert any(x["action"] == "CHECK_TERMINAL_PHOSPHATE" for x in decision["sites"])
    assert not decision["adopted"]


def test_order_signal_without_map_peak_is_retained(tmp_path):
    from nasolve.register_triage import followup
    paths = comparison_inputs(tmp_path, terminal_phosphate=False, source_start=2, alternative_start=4)
    packet = tmp_path / "packet"
    compare(paths, packet, threshold=1.e6)
    decision = followup(packet / "packet.json")
    assert decision["next"]["action"] == "COMPARE_ORDERED_CENTRE_CUT"
    assert decision["sites"] == []


def test_relocation_and_corrupt_trial_member(tmp_path):
    from nasolve.register_triage import followup
    inputs_ = comparison_inputs(tmp_path)
    packet = tmp_path / "packet"
    report = compare(inputs_, packet)
    expected = followup(packet / "packet.json")
    new = tmp_path / "moved"
    packet.rename(new)
    inputs_[0].parent.rename(tmp_path / "originals-unavailable")
    assert expected == followup(new / "packet.json")
    member = next(c["links"]["Preview"] for c in report["candidates"] if c["rod_shift"] == 0)
    (new / member).write_text("{}")
    with pytest.raises(ValueError, match="changed|fingerprint|digest"):
        followup(new / "packet.json")


def test_native_recovery_advances_only_its_own_trial_and_checks_files(tmp_path):
    from nasolve.model_assessment import file_sha256
    from nasolve.register_triage import followup

    packet = tmp_path / "packet"
    compare(comparison_inputs(tmp_path, source_start=2, alternative_start=4), packet)
    parent = followup(packet / "packet.json")
    index = parent["next"]["trial_index"]
    seed = parent["trials"][index]["seed_sha256s"][0]
    receipt = {"schema": "nasolve.register-recovery/1", "source_model_sha256": parent["parent"]["sha256"],
               "seed_model_sha256": seed, "geometry_phil_sha256": "a"*64, "stage": "geometry",
               "written_model": None, "status": "UNTESTED"}

    def returned(directory, body):
        directory.mkdir()
        request = directory / "request.json"
        request.write_text(json.dumps({key: body[key] for key in
                           ("source_model_sha256", "seed_model_sha256", "geometry_phil_sha256")}))
        report = {**body, "request_sha256": file_sha256(request)}
        if body["status"] == "WRITTEN_GEOMETRY_PASS":
            writer = directory / "written.pdb"
            writer.write_text("END\n")
            report["written_model"] = {"path": writer.name, "sha256": file_sha256(writer)}
        native = directory / "native-return.json"
        native.write_text(json.dumps(report))
        report["native_return"] = {"path": native.name, "sha256": file_sha256(native)}
        path = directory / "recovery.json"
        path.write_text(json.dumps(report))
        return path

    pending = returned(tmp_path / "pending", receipt)
    assert followup(packet / "packet.json", [pending])["next"] == parent["next"]
    hold = returned(tmp_path / "hold", {**receipt, "status": "MEASURED_GEOMETRY_HOLD"})
    passed = returned(tmp_path / "passed", {**receipt, "status": "WRITTEN_GEOMETRY_PASS", "stage": "written_geometry"})
    held = followup(packet / "packet.json", [hold])
    assert held["next"]["trial_index"] != index
    assert held["parent"] == parent["parent"]
    assert followup(packet / "packet.json", [passed])["next"] == {
        "action": "COMPARE_MATCHED_REFINEMENT", "trial_index": index}
    assert followup(packet / "packet.json", [hold, passed])["next"]["action"] == "REVIEW_CONFLICTING_RETURNS"
    (passed.parent / "native-return.json").write_text("{}")
    with pytest.raises(ValueError, match="fingerprint"):
        followup(packet / "packet.json", [passed])


def test_viewer_opens_the_proposed_assignment_on_request(tmp_path):
    packet = tmp_path / "packet"
    compare(comparison_inputs(tmp_path, source_start=2, alternative_start=4), packet)
    html = (packet / "index.html").read_text()
    assert 'id="inspect-proposed"' in html
    assert "Inspect the proposed centre cut" in html
    assert 'href="repair-decision.json"' in html
