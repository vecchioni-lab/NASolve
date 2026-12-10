"""Receiving/replay tests; the scientific arithmetic has its own pure-core tests."""
from hashlib import sha256
import json
from pathlib import Path
import shutil
import sys
import types

import pytest

from nasolve.topostitch_paired_prepare import build_paired_preparation, load_paired_preparation, main


def fixture(tmp_path, monkeypatch):
    source = tmp_path / 'original'
    source.mkdir()
    (source / 'model.pdb').write_bytes(b'original model bytes\n')
    (source / 'template.pdb').write_bytes(b'template bytes\n')
    (source / 'intent-proof.json').write_text('{"scope":"synthetic binding test"}\n')

    def ref(name):
        return {'anchor': 'DATA', 'path': name,
                'sha256': sha256((source / name).read_bytes()).hexdigest()}

    authority = {'kind': 'reviewed-paired-construction-input', 'schema_version': 1,
                 'provenance': [ref('intent-proof.json')]}
    (source / 'authority.json').write_text(json.dumps(authority))
    request = {'schema_version': 1, 'kind': 'topostitch-paired-template-request',
               'strategy': 'tapered-paired-template-v1', 'source': ref('model.pdb'),
               'template': ref('template.pdb'), 'authority': ref('authority.json')}
    request_path = source / 'request.json'
    request_path.write_text(json.dumps(request))

    def construct(model, template, request, authority):
        if request.get('refuse'):
            raise ValueError('Explicit synthetic construction refused')
        payload = model + template
        return payload, {'status': 'PREPARED_REVIEW_REQUIRED', 'scientific_acceptance': False,
                         'native_jobs': 0, 'diffraction': False,
                         'output_sha256': sha256(payload).hexdigest()}

    monkeypatch.setitem(sys.modules, 'nasolve.topostitch_paired_template',
                        types.SimpleNamespace(construct_paired_template=construct))
    return source, request_path, request


def build(source, request, out):
    return build_paired_preparation(request, anchors={'DATA': source}, output_directory=out)


def test_bundle_replays_after_original_inputs_are_gone(tmp_path, monkeypatch):
    source, request, _ = fixture(tmp_path, monkeypatch)
    out = tmp_path / 'trial'
    report = build(source, request, out)
    unchanged = (source / 'model.pdb').read_bytes()
    relocated = tmp_path / 'relocated'
    shutil.move(out, relocated)
    shutil.rmtree(source)
    before = {str(p.relative_to(relocated)): p.read_bytes() for p in relocated.rglob('*') if p.is_file()}
    assert load_paired_preparation(relocated) == report
    assert (relocated / report['unchanged_parent']['relative_path']).read_bytes() == unchanged
    assert report['workflow']['checkpoint_selection'] == 'UNCHANGED'
    assert report['scientific_acceptance'] is False
    assert before == {str(p.relative_to(relocated)): p.read_bytes() for p in relocated.rglob('*') if p.is_file()}


def test_refusal_retains_source_and_can_be_replayed(tmp_path, monkeypatch):
    source, request_path, request = fixture(tmp_path, monkeypatch)
    request['refuse'] = True
    request_path.write_text(json.dumps(request))
    out = tmp_path / 'refused'
    report = build(source, request_path, out)
    assert report['status'] == 'REFUSED'
    assert report['candidate'] is None
    assert not (out / 'candidate.pdb').exists()
    assert report['result']['error']['message'] == 'Explicit synthetic construction refused'
    assert (out / report['unchanged_parent']['relative_path']).read_bytes() == (source / 'model.pdb').read_bytes()
    assert load_paired_preparation(out) == report


@pytest.mark.parametrize('change', ['candidate', 'rehashed_candidate', 'acceptance', 'version', 'input_closure'])
def test_tampered_bundle_cannot_be_promoted(tmp_path, monkeypatch, change):
    source, request, _ = fixture(tmp_path, monkeypatch)
    out = tmp_path / 'trial'
    report = build(source, request, out)
    if change in ('candidate', 'rehashed_candidate'):
        payload = b'changed candidate\n'
        (out / 'candidate.pdb').write_bytes(payload)
        if change == 'rehashed_candidate':
            report['candidate'].update(sha256=sha256(payload).hexdigest(), size_bytes=len(payload))
    elif change == 'acceptance':
        report['scientific_acceptance'] = True
    elif change == 'version':
        report['schema_version'] = 2
    else:
        report['inputs'].append(report['inputs'][0])
    (out / 'preparation.json').write_text(json.dumps(report))
    with pytest.raises(ValueError):
        load_paired_preparation(out)


@pytest.mark.parametrize('change', ['hash', 'absolute', 'traversal', 'symlink', 'unknown_anchor'])
def test_invalid_source_binding_refuses_before_output(tmp_path, monkeypatch, change):
    source, request_path, request = fixture(tmp_path, monkeypatch)
    if change == 'hash':
        request['source']['sha256'] = '0' * 64
    elif change == 'absolute':
        request['source']['path'] = str(source / 'model.pdb')
    elif change == 'traversal':
        request['source']['path'] = '../original/model.pdb'
    elif change == 'unknown_anchor':
        request['source']['anchor'] = 'UNDECLARED'
    else:
        outside = tmp_path / 'outside.pdb'
        outside.write_bytes((source / 'model.pdb').read_bytes())
        (source / 'model.pdb').unlink()
        (source / 'model.pdb').symlink_to(outside)
    request_path.write_text(json.dumps(request))
    with pytest.raises(ValueError):
        build(source, request_path, tmp_path / 'refused')
    assert not (tmp_path / 'refused').exists()


def test_inputs_changed_during_construction_do_not_get_frozen(tmp_path, monkeypatch):
    source, request, _ = fixture(tmp_path, monkeypatch)
    module = sys.modules['nasolve.topostitch_paired_template']
    real = module.construct_paired_template

    def changes_source(*args):
        result = real(*args)
        (source / 'model.pdb').write_bytes(b'changed while constructing\n')
        return result

    module.construct_paired_template = changes_source
    with pytest.raises(ValueError, match='Inputs changed'):
        build(source, request, tmp_path / 'trial')
    assert not (tmp_path / 'trial').exists()


def test_existing_or_partial_output_is_never_overwritten(tmp_path, monkeypatch):
    source, request, _ = fixture(tmp_path, monkeypatch)
    out = tmp_path / 'trial'
    out.mkdir()
    (out / 'partial.txt').write_text('retained')
    with pytest.raises(FileExistsError):
        build(source, request, out)
    assert (out / 'partial.txt').read_text() == 'retained'


def test_cli_build_and_readonly_inspect(tmp_path, monkeypatch, capsys):
    source, request, _ = fixture(tmp_path, monkeypatch)
    out = tmp_path / 'trial'
    assert main(['paired', '--request', str(request), '--anchor', f'DATA={source}', '--out', str(out)]) == 0
    created = json.loads(capsys.readouterr().out)
    assert main(['inspect', str(out)]) == 0
    assert json.loads(capsys.readouterr().out) == created


def test_cli_keeps_refused_construction_distinct(tmp_path, monkeypatch, capsys):
    source, request_path, request = fixture(tmp_path, monkeypatch)
    request['refuse'] = True
    request_path.write_text(json.dumps(request))
    out = tmp_path / 'trial'
    assert main(['paired', '--request', str(request_path), '--anchor', f'DATA={source}', '--out', str(out)]) == 2
    assert json.loads(capsys.readouterr().out)['status'] == 'REFUSED'
    assert main(['inspect', str(out)]) == 2
    assert json.loads(capsys.readouterr().out)['status'] == 'REFUSED'


def test_cli_missing_optional_dependencies_does_not_create_output(tmp_path, monkeypatch, capsys):
    source, request, _ = fixture(tmp_path, monkeypatch)
    def unavailable(*args):
        raise RuntimeError('Paired-template preparation requires NASolve[topology-fit]')
    sys.modules['nasolve.topostitch_paired_template'].construct_paired_template = unavailable
    out = tmp_path / 'trial'
    assert main(['paired', '--request', str(request), '--anchor', f'DATA={source}', '--out', str(out)]) == 2
    assert 'requires NASolve[topology-fit]' in capsys.readouterr().err
    assert not out.exists()
