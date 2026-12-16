"""Privacy across configuration writers and interrupted drawing workflows."""
import json

import pytest

from nasolve.cli import main
from nasolve.config import AppConfig, load_config, save_config
from .test_pre_mr_batch import requested, templates


def test_personal_pause_survives_legacy_rewrite_and_stale_workspace_save(tmp_path, monkeypatch):
    path = tmp_path / "personal.json"
    monkeypatch.setenv("NASOLVE_CONFIG_FILE", str(path))
    stale = load_config()
    assert main(["configure", "private-donors", "off"]) == 0
    # Earlier schema-1 writers serialize the fields they know.
    payload = json.loads(path.read_bytes())
    assert payload.pop("private_donors") is False
    path.write_text(json.dumps(payload))
    assert not load_config().private_donors
    stale.workspace.dataset = "next"
    save_config(stale)
    assert json.loads(path.read_bytes())["private_donors"] is False
    assert load_config().workspace.dataset == "next"
    assert load_config(tmp_path / "another.json").private_donors
    assert main(["configure", "private-donors", "on"]) == 0
    assert load_config().private_donors
    assert load_config().workspace.dataset == "next"


def test_existing_off_is_not_lost_to_an_unrelated_save(tmp_path):
    path = tmp_path / "old.json"
    path.write_text('{"private_donors":false}')
    save_config(AppConfig(), path)
    assert not load_config(path).private_donors


def test_explicit_pause_also_secures_legacy_off(tmp_path, monkeypatch):
    path = tmp_path / "old.json"
    path.write_text('{"private_donors":false}')
    monkeypatch.setenv("NASOLVE_CONFIG_FILE", str(path))
    assert main(["configure", "private-donors", "off"]) == 0
    path.write_text('{}')
    assert not load_config(path).private_donors


def test_resume_honours_outer_stop_after_locked_placements(tmp_path, monkeypatch, capsys):
    from nasolve import premr_private_donors as donors
    from nasolve.campaign_process import exclusive_lock
    monkeypatch.setenv("NASOLVE_CONFIG_FILE", str(tmp_path / "config.json"))
    request, data = requested(tmp_path)
    request.write_text(json.dumps(data))
    coot = request.parent / "sequence.txt"
    templates(monkeypatch, coot)
    out = tmp_path / "workflow"
    base = ["campaign", "premr"]
    opts = ["--max-new-searches", "0", "--json"]
    resume = [*base, str(out), *opts]
    assert main([*base, str(request), "--out", str(out), "--coot", str(coot), *opts,
                 "--private-donors"]) == 0
    capsys.readouterr()
    with exclusive_lock(out / ".placements.premr-campaign.lock"):
        assert main([*resume, "--no-private-donors"]) == 2
    assert "lock" in capsys.readouterr().err
    policy = "private-donor-policy.json"
    assert json.loads((out / policy).read_bytes())["enabled"] is False
    assert json.loads((out / "placements" / policy).read_bytes())["enabled"] is True
    with monkeypatch.context() as m:
        def forbidden(*args, **kw):
            pytest.fail("paused workflow touched a saved donor location")
        m.setattr(donors, "remember_locations", forbidden)
        m.setattr(donors, "library_settings", forbidden)
        # The child may be the first folder reopened after the interrupted pause.
        assert main([*base, str(out / "placements"), *opts]) == 0
        assert json.loads(capsys.readouterr().out)["private_donors"] == {"enabled": False}
        assert main(resume) == 0
        assert json.loads(capsys.readouterr().out)["private_donors"] == {"enabled": False}
        assert main([*base, str(out / "placements"), *opts]) == 0
        assert json.loads(capsys.readouterr().out)["private_donors"] == {"enabled": False}
    assert main([*resume, "--private-donors"]) == 0
    assert json.loads(capsys.readouterr().out)["private_donors"]["enabled"] is True
    assert main([*base, str(out / "placements"), *opts, "--no-private-donors"]) == 0
    capsys.readouterr()
    assert main(resume) == 0
    assert json.loads(capsys.readouterr().out)["private_donors"] == {"enabled": False}


@pytest.mark.parametrize("foreign", [True, False])
def test_on_never_deletes_an_unknown_or_linked_marker(tmp_path, monkeypatch, foreign):
    config = tmp_path / "settings.json"
    monkeypatch.setenv("NASOLVE_CONFIG_FILE", str(config))
    marker = tmp_path / "settings.json.private-donors-off"
    target = tmp_path / "kept"
    target.write_bytes(b"NASolve private donors off v1\n")
    if foreign:
        marker.write_bytes(b"owned by another project")
    else:
        marker.symlink_to(target)
    before = marker.read_bytes()
    assert main(["configure", "private-donors", "on"]) != 0
    assert not load_config(config).private_donors
    assert marker.read_bytes() == before and target.exists()
