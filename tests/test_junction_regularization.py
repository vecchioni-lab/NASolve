"""A late Rwork comparison, on the exact registered phosphates only."""
import json
from pathlib import Path

import pytest

from nasolve import cli


def test_doctor_has_a_separate_junction_path():
    args = cli.build_parser().parse_args([
        "refine-doctor", "run_001", "--from", "refine-004", "--regularize-junctions", "new review",
    ])
    assert args.regularize_junctions == Path("new review")
    assert args.from_checkpoint == "refine-004"
    assert args.max_trials is None and args.cycles is None


def _model(work, digest="a", flag="b"):
    return dict(r_work=work, r_free=0.25, observations_sha256=digest, selector="F",
                finish=dict(flags_sha256=flag, work=40, free=6))


def test_report_only_after_five_real_cycles_and_same_signed_support():
    from nasolve.junction_regularization import compare_work
    full = [(i, 5) for i in range(1, 6)]
    parent = _model(.2978)
    child = _model(.3004)
    for steps in ([], full[:4], full[1:], full + full[-1:], [(1, 1)]):
        with pytest.raises(ValueError, match="five"):
            compare_work(parent, child, steps)
    comparison = compare_work(parent, child, full)
    assert comparison["change"] == pytest.approx(.0026)
    assert comparison["crossed_030"] is True
    assert compare_work(_model(.41), _model(.35), full)["crossed_030"] is False
    for changed in (_model(.21, flag="c"), _model(.21, digest="c"), dict(child, selector="I")):
        mismatch = compare_work(parent, changed, full)
        assert mismatch["status"] == "UNASSESSED" and "change" not in mismatch


def test_long_fit_changes_only_the_minimization_cap_over_the_manual_recipe(tmp_path):
    from nasolve.autorefine import (
        ReflectionPlan, build_refine_command, reflection_selector_policy, write_recipe_parameters,
    )

    opts = dict(selector_policy=reflection_selector_policy("2.2.1-6174"),
                observations=tmp_path / "original.mtz",
                reflection_plan=ReflectionPlan(("F", "SIGF"), "FreeR_flag", 0, False, (), None, False, False, None),
                macro_cycles=5, processor_count=1, anomalous_atom_selections=(),
                optimize_weights=False, xyz_wxc_scale=0.1)
    write_recipe_parameters(tmp_path / "ordinary", **opts)
    write_recipe_parameters(tmp_path / "long", long_junction_fit=True, **opts)
    normal = (tmp_path / "ordinary").read_text()
    extended = (tmp_path / "long").read_text()
    line = "    max_number_of_iterations = 200\n"
    assert extended.count(line) == 1 and extended.replace(line, "") == normal
    assert "wxc_scale = 0.1" in extended
    command = build_refine_command(tmp_path / "phenix.refine", tmp_path / "parent.pdb", opts["observations"],
                                   [], tmp_path / "long", opts["reflection_plan"])
    assert "xray_data.r_free_flags.generate=False" in command
    assert "xray_data.r_free_flags.test_flag_value=0" in command


@pytest.mark.parametrize("conflict", ["missing", "new-group", "short", "arbitrary"])
def test_long_fit_requires_a_five_cycle_restart_before_writing(tmp_path, conflict):
    from nasolve.autorefine import AutoRefineError, execute_autorefine
    from nasolve.refinement_phosphate import PhosphateRequest

    kwargs = dict(phosphate_request=PhosphateRequest(tmp_path / "receipt.json"))
    if conflict == "missing":
        kwargs.clear()
    elif conflict == "new-group":
        kwargs["phosphate_request"] = PhosphateRequest(tmp_path / "receipt.json", junctions=tmp_path / "other")
    elif conflict == "short":
        kwargs["macro_cycles"] = 1
    else:
        kwargs["recipe"] = "different"
    with pytest.raises(AutoRefineError, match="long junction fit"):
        execute_autorefine(tmp_path, tmp_path / "phenix.refine", tmp_path / "dump",
                           phenix_version="2.2.1-6174", from_checkpoint="refine-004",
                           long_junction_fit=True, **kwargs)
    assert not list(tmp_path.iterdir())


def test_rejects_a_bookmark_shadow_and_an_unregistered_run_before_capture(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from nasolve import junction_regularization as trial

    row = dict(id="refine-002", kind="refinement", outputs={})
    registry = dict(checkpoints=[row], bookmarks={"refine-001": "refine-002"})
    monkeypatch.setattr(trial, "read_registry", lambda run: (run, registry))
    monkeypatch.setattr(trial, "_prior_intent", lambda *args: None)
    install = SimpleNamespace(executables={"phenix.python": tmp_path / "python"})
    for checkpoint, reason in ((None, "--from"), ("refine-001", "bookmark"), ("refine-002", "registered")):
        with pytest.raises(ValueError, match=reason):
            trial.regularize_junctions(tmp_path, checkpoint, tmp_path / "outside", install, None)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("mode", ["valid", "different-image", "different-source", "incomplete", "invalid-flags"])
def test_sibling_comparison_uses_one_receipt_and_never_adopts(tmp_path, monkeypatch, mode):
    from hashlib import sha256
    from types import SimpleNamespace as NS
    from nasolve import junction_regularization as trial
    from nasolve.campaign_records import read_record

    run = tmp_path / "run"
    run.mkdir()
    (run / "report.json").write_text("{}")
    folder = tmp_path / "new"
    capture = folder / "native.json"
    starting = dict(id="refine-004", observations={})
    registry = dict(checkpoints=[starting], current="postmr")
    installed = NS(executables={k: Path(k) for k in ("phenix.python", "phenix.refine", "phenix.mtz.dump")},
                   environment={}, version="2.2.1-6174")
    visits = []
    monkeypatch.setattr(trial, "read_registry", lambda path: (run, registry))
    monkeypatch.setattr(trial, "_literal", lambda reg, name: next(q for q in reg["checkpoints"] if q["id"] == name))
    monkeypatch.setattr(trial, "_ref_path", lambda ref, title, root: root / "report.json")
    monkeypatch.setattr(trial, "build_reflection_plan", lambda *a, **kw: NS(free_r_label="Free", free_r_test_value=0))
    monkeypatch.setattr(trial, "audit_free_r_flags", lambda *a: NS(valid=mode != "invalid-flags",
                        log_path=folder / "audit", warnings=[], status="OK"))

    def take(run, parent, output, tools):
        assert not visits and parent == starting["id"] and tools is installed
        output.mkdir()
        capture.write_bytes(b"exact")
        return dict(checkpoint=parent, model_sha256="p",
                    receipt=dict(relative_path=capture.name, sha256=sha256(b"exact").hexdigest()))

    def snapshot(run, reg, item):
        links = [dict(ancestor="postmr", continuation_id=i, sites=["B:16", "F:17"],
                      oxygen_operator_xyz="a", reference_terms_sha256="v") for i in (1, 2)]
        if mode == "different-image" and len(visits) == 2:
            links[1]["oxygen_operator_xyz"] = "b"
        if mode == "different-source" and len(visits) == 2:
            links.pop()
        return dict(_model([.41, .28, .34][len(visits)]), model_sha256="p", links=links)

    def execute(path, *args, **opts):
        assert path == run and opts["from_checkpoint"] == "refine-004"
        assert opts["macro_cycles"] == 5 and opts["long_junction_fit"] and opts["correct_native_parallelity"]
        assert opts["phosphate_request"] == trial.PhosphateRequest(capture)
        visits.append(opts["recipe"])
        name = "refine-00" + str(4 + len(visits))
        registry["checkpoints"].append(dict(id=name, parent=starting["id"], usable=True,
                                             recipe=visits[-1], outputs=dict(full_log=dict(sha256="log"))))
        return NS(checkpoint_id=name, selected_as_current=False)

    monkeypatch.setattr(trial, "capture_checkpoint_native", take)
    monkeypatch.setattr(trial, "execute_autorefine", execute)
    monkeypatch.setattr(trial, "_snapshot", snapshot)
    monkeypatch.setattr(trial, "_reported_diffraction_targets", lambda text: [
        dict(macro_cycle=i, total_cycles=5) for i in range(1, 5 if mode == "incomplete" else 6)])
    call = (run, starting["id"], folder, installed, None)
    review = folder / "junctions-review.json"
    if mode != "valid":
        with pytest.raises(ValueError, match="Free-R|five|image"):
            trial.regularize_junctions(*call)
        assert not review.exists()
        assert len(visits) == {"invalid-flags": 0, "incomplete": 1}.get(mode, 2)
    else:
        result = trial.regularize_junctions(*call)
        assert result["status"] == "INSPECTION_REQUIRED"
        assert result["r_work"]["crossed_030"] is True
        assert json.loads(json.dumps(result)) == read_record(review)
        assert visits == ["AutoRefine/default", "AutoRefine/geometry-conservative"]
    assert registry["current"] == "postmr"
