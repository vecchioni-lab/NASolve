"""A representation cut selects a whole registered group, never a displayed break."""
from dataclasses import replace
import json
from pathlib import Path

import pytest

from nasolve.cli import build_parser
from nasolve.refinement_phosphate import request_from_args


def test_junction_shortcut_requires_one_explicit_group_and_current_capture():
    parser = build_parser()
    base = ["autorefine", "run", "--junctions", "joint/preview.json"]
    capture = ["--native-receipt", "native.json"]
    parent = ["--from", "manual-001"]
    args = [*base, *parent, *capture]
    choice = request_from_args(parser.parse_args(args))
    assert choice.junctions == Path("joint/preview.json")
    assert choice.native_receipt == Path("native.json")
    for more in (parent, capture, [*parent, *capture, "--registration", "r"],
                 [*parent, *capture, "--prepared-backbone-source", "other"],
                 [*parent, *capture, "--registration-checkpoint", "postmr"],
                 [*parent, *capture, "--junctions", "other/preview.json"]):
        with pytest.raises(ValueError, match="--junctions"):
            request_from_args(parser.parse_args([*base, *more]))
    with pytest.raises(SystemExit):
        parser.parse_args([*args, "--registered-continuation", "1"])


@pytest.mark.parametrize("count", [1, 2])
def test_pine_uses_original_group_after_moving_and_keeps_inherited_sources(tmp_path, monkeypatch, count):
    from .test_topostitch_continuations import build_relabel_preview, joint_packet, request
    from nasolve import refinement_phosphate as ph
    from nasolve.refinement_junctions import prepare_junctions

    partial, rows = joint_packet(tmp_path)
    # The older binding fixture deliberately leaves A's other end unassigned.
    discovery = json.loads((partial / "discovery.json").read_bytes())
    declarations = json.loads((partial / "proposal.json").read_bytes())["backbone_continuations"][:count]
    for strand in discovery["strands"]:
        if strand["strand_id"] == "A" or (count == 1 and strand["strand_id"] == "D"):
            strand["five_prime_boundary"] = "unknown"
        if count == 1 and strand["strand_id"] == "C":
            strand["three_prime_boundary"] = "unknown"
    exact = tmp_path / "exact.json"
    exact.write_text(json.dumps(discovery))
    args, _, _ = request((partial / "source.pdb", exact, partial / "registration.json"), declarations, forest=True)
    root = tmp_path / "complete"
    build_relabel_preview(**args, output_directory=root)
    observations = [r for r in rows if r["registered_continuation"]["continuation_id"] <= count]
    root = root.rename(tmp_path / "Pine's moved cut")
    source = root / "source.pdb"
    parent = {"id": "manual-001", "model": {"sha256": observations[0]["model_sha256"]}}
    choice = ph.PhosphateRequest(tmp_path / "receipt", junctions=root / "preview.json")
    before = {p: p.read_bytes() for p in root.iterdir()}
    inherited = None
    monkeypatch.setattr(ph, "_prior_intent", lambda *args: inherited)
    monkeypatch.setattr(ph, "_bound_path", lambda *args: source)
    checked = []

    def prepare(run, registry, start, request, **kwargs):
        assert start == parent and request.native_receipt == choice.native_receipt
        assert request.junctions is None
        if inherited is None:
            assert (request.registered.identifier, *request.additional_ids) == (1, 2)[:count]
            assert json.loads(request.registered.continuations.read_bytes()) == json.loads(
                (root / "proposal.json").read_bytes())["backbone_continuations"]
        else:
            assert request.registered is None and not request.additional_ids
        checked.append(request)
        return {"inspections": observations} if count == 2 else {"inspection": observations[0]}

    monkeypatch.setattr(ph, "prepare_intent", prepare)
    with pytest.raises(ValueError, match="representation end"):
        prepare_junctions(tmp_path, {}, parent, replace(choice, junctions=partial / "preview.json"),
                          phenix_version="test", python_executable="test")
    for prior in (None, {"ancestor": "postmr"}):
        inherited = prior
        result = prepare_junctions(tmp_path, {}, parent, choice, phenix_version="test", python_executable="test")
        assert ph._inspections(result) == observations
        assert ("inspection" in result) == (count == 1)
    assert len(checked) == 2 and all(p.read_bytes() == raw for p, raw in before.items())
    if count == 2:
        observations.pop()
        with pytest.raises(ValueError, match="complete"):
            prepare_junctions(tmp_path, {}, parent, choice, phenix_version="test", python_executable="test")
    (root / "proposal.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="changed"):
        prepare_junctions(tmp_path, {}, parent, choice, phenix_version="test", python_executable="test")
