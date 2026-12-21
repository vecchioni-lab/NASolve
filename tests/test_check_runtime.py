"""Checking dependencies must preserve personal choices and diagnose write failures separately."""
import json

import pytest

from nasolve import cli
from nasolve.config import ConfigError, load_config
from nasolve.coot_runtime import CootInstallation
from nasolve.phenix_runtime import PhenixInstallation


@pytest.fixture
def settings(tmp_path, monkeypatch):
    path = tmp_path / 'settings.json'
    monkeypatch.setenv('NASOLVE_CONFIG_FILE', str(path))
    for key in ('NASOLVE_PHENIX_ROOT', 'NASOLVE_COOT'):
        monkeypatch.delenv(key, raising=False)
    phenix = PhenixInstallation(tmp_path, None, '2.2', {'phenix.phaser': tmp_path / 'phaser'}, {}, 'PATH')
    coot = CootInstallation(tmp_path / 'coot', '1.3', 'PATH')
    monkeypatch.setattr(cli, '_narestraints_version', lambda: '1.2')
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **kw: phenix)
    monkeypatch.setattr(cli, 'discover_coot', lambda *a, **kw: coot)
    return path


def test_first_discovery_saves_both_once(settings, capsys):
    assert cli.main(['check', '--offline']) == 0
    assert capsys.readouterr().out.count('Remembered:') == 1
    original = load_config()
    assert original.phenix.root == str(settings.parent)
    assert original.coot.executable == str(settings.parent / 'coot')
    saved = settings.read_bytes()
    assert cli.main(['check', '--offline']) == 0
    assert 'Remembered:' not in capsys.readouterr().out
    assert settings.read_bytes() == saved


def test_optional_cache_write_denied_but_configure_still_fails(settings, monkeypatch, capsys):
    def denied(*args, **kwargs):
        raise PermissionError('read only')
    monkeypatch.setattr('os.replace', denied)
    assert cli.main(['check', '--offline']) == 0
    out, err = capsys.readouterr()
    assert 'Phenix 2.2: OK' in out and 'Coot 1.3: OK' in out
    assert 'Remembered:' not in out and 'NOT CONFIGURED' not in out
    assert str(settings) in err and 'NASOLVE_CONFIG_FILE' in err and 'writable' in err
    assert not list(settings.parent.iterdir())
    monkeypatch.setattr(cli, 'installation_from_candidate', lambda path: cli.discover_phenix())
    assert cli.main(['configure', 'phenix', '/chosen']) == 1
    assert 'configuration failed' in capsys.readouterr().err
    assert not settings.exists()


@pytest.mark.parametrize('env', ['NASOLVE_PHENIX_ROOT', 'NASOLVE_COOT', 'command-line'])
def test_temporary_paths_never_seed_settings(settings, monkeypatch, env):
    args = ['check', '--offline']
    if env == 'command-line':
        args = ['--phenix-root', '/one-off', *args]
    else:
        monkeypatch.setenv(env, '/one-off')
    monkeypatch.setattr(cli, 'installation_from_candidate', lambda *a, **kw: cli.discover_phenix())
    assert cli.main(args) == 0
    assert not settings.exists()


def test_invalid_explicit_path_cannot_pass_via_different_discovery(settings):
    assert cli.main(['--phenix-root', str(settings.parent / 'missing'), 'check', '--offline']) == 1
    assert not settings.exists()


def test_pause_without_config_does_not_recreate_settings(settings):
    marker = settings.with_name(settings.name + '.private-donors-off')
    marker.write_bytes(b'personal pause')
    assert cli.main(['check', '--offline']) == 0
    assert not settings.exists() and marker.read_bytes() == b'personal pause'
    assert not load_config().private_donors


def test_deliberate_settings_including_unknown_fields_are_byte_preserved(settings):
    prior = {'phenix': {'root': '/mine'}, 'coot': {'executable': '/mine/coot'},
             'workspace': {'run': '/active'}, 'lab': [1, 2], 'private_donors': False}
    settings.write_text(json.dumps(prior))
    saved = settings.read_bytes()
    assert cli.main(['check', '--offline']) == 0
    assert settings.read_bytes() == saved and not load_config().private_donors


@pytest.mark.parametrize('bad', ['{', '{"schema_version": 99}', '{"private_donors": "off"}',
                                 '{"phenix":{"root":[]}}', '{"coot":{"executable":3}}'])
def test_corrupt_or_unsupported_config_stays_a_hard_failure(settings, capsys, bad):
    settings.write_text(bad)
    assert cli.main(['check', '--offline']) == 1
    out, err = capsys.readouterr()
    assert 'configur' in (out + err).lower() and 'Remembered:' not in out
    assert settings.read_text() == bad


def test_cannot_publish_over_a_concurrent_config(settings, monkeypatch):
    real_save = cli.save_config
    other = b'{"workspace":{"run":"/other"}}'
    def concurrent(*args, **kw):
        result = real_save(*args, **kw)
        settings.write_bytes(other)
        return result
    monkeypatch.setattr(cli, 'save_config', concurrent)
    assert cli.main(['check', '--offline']) == 0
    assert settings.read_bytes() == other


def test_failed_preference_read_never_becomes_a_cache_warning(settings, monkeypatch):
    def failed():
        raise ConfigError('Cannot check private donor preference')
    monkeypatch.setattr(cli, 'load_config', failed)
    assert cli.main(['check', '--offline']) == 1
    assert not settings.exists()


def test_missing_required_tool_cannot_seed_settings(settings, monkeypatch):
    monkeypatch.setattr(cli, '_narestraints_version', lambda: 'not installed')
    assert cli.main(['check', '--offline']) == 1
    assert not settings.exists()


def test_pause_during_first_save_keeps_only_the_pause_marker(settings, monkeypatch):
    real_save = cli.save_config
    marker = settings.with_name(settings.name + '.private-donors-off')

    def pause(*args, **kw):
        result = real_save(*args, **kw)
        marker.write_bytes(b'pause')
        return result

    monkeypatch.setattr(cli, 'save_config', pause)
    assert cli.main(['check', '--offline']) == 0
    assert not settings.exists() and not load_config().private_donors
    assert list(settings.parent.iterdir()) == [marker]
