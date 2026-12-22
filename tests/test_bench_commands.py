"""Short lab commands reuse the explicit readers and never infer a contact."""
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from nasolve import cli
from nasolve.config import AppConfig, WorkspaceSettings


def test_continue_uses_same_current_checkpoint_and_explicit_overrides():
    def forwarded(cmd):
        with patch.object(cli, "_autorefine", return_value=0) as call:
            assert cli.main(cmd) == 0
        fields = vars(call.call_args.args[0]).copy()
        fields.pop("command")
        fields.pop("refine_action", None)
        return fields
    for tail in ([], ["old/run", "--from", "B", "--cycles", "2", "--no-weight-search"]):
        assert forwarded(["refine", "continue", *tail]) == forwarded(["autorefine", *tail])


def test_short_status_is_read_only_and_does_not_guess(tmp_path, monkeypatch, capsys):
    from .test_checkpoints import make_checkpoint_run
    run = make_checkpoint_run(tmp_path)
    config = AppConfig(workspace=WorkspaceSettings(run=str(run)))
    monkeypatch.setattr(cli, "load_config", lambda: config)
    with patch.object(cli, "save_config") as save:
        assert cli.main(["refine", "status"]) == 0
        short = capsys.readouterr().out
        assert cli.main(["checkpoints", "list", str(run)]) == 0
        assert short == capsys.readouterr().out and short
        save.assert_not_called()


def test_sticky_check_written_model_matches_long_form(tmp_path, monkeypatch):
    pytest.importorskip("gemmi")
    from .test_topostitch_chi import duplex, review
    duplex(tmp_path)
    monkeypatch.chdir(tmp_path)
    before = Path("model.cif").read_bytes()
    assert cli.main(["sticky", "end", "check", "A:11,12", "B:5,4", "x,y,z",
                     "--model", "model.cif"]) == 0
    edge = json.loads(Path("sticky-end/review.json").read_bytes())["edges"][0]
    assert edge == review(tmp_path, maps=False)
    assert Path("model.cif").read_bytes() == before
    assert "preview" not in edge


def test_force_is_a_checked_proposal(tmp_path, capsys):
    pytest.importorskip("scipy")
    pytest.importorskip("gemmi")
    from .test_topostitch_fit import fit_inputs, change
    paths = fit_inputs(tmp_path)
    change(paths, max_residual_evaluations=2)
    paths[0].rename(tmp_path / "model.pdb")
    files = {p.name: p.read_bytes() for p in tmp_path.iterdir() if p.is_file()}
    assert cli.main(["sticky", "end", "force", str(tmp_path)]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "BUDGET_EXHAUSTED"
    assert {p.name: p.read_bytes() for p in tmp_path.iterdir() if p.is_file()} == files
    (tmp_path / "model.pdb").write_bytes(files["model.pdb"] + b"\n")
    assert cli.main(["sticky", "end", "force", str(tmp_path)]) == 2
    assert not capsys.readouterr().out
