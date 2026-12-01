"""Pin first-publication observations to the dataset explicitly recorded at MR."""
from hashlib import sha256
import json
from pathlib import PureWindowsPath

import pytest

from nasolve.checkpoints import CheckpointError, _required_observations, inherited_paths, read_registry, registry_path
from nasolve.cif_postmr_publication import publish_checked_preparation
from tests.test_cif_postmr_publication import setup as checked_fixture


@pytest.mark.parametrize('producer', ['posix', 'windows_drive', 'windows_unc'])
def test_first_publication_reopens_nested_observations_after_dataset_rename(tmp_path, monkeypatch, producer):
    old_run, exact, _ = checked_fixture(tmp_path/'producer', monkeypatch)
    old = old_run.parents[1]
    nested = 'diffraction/crystal-01/staraniso.mtz'
    original = old/nested
    original.parent.mkdir(parents=True)
    (old/'staraniso.mtz').rename(original)
    report_path = old_run/'report.json'
    report = json.loads(report_path.read_bytes())
    if producer == 'posix':
        report['dataset'] = str(old)
        report['inputs']['reflections'] = str(original)
    else:
        root = PureWindowsPath(r'Z:\Study\Original') if producer == 'windows_drive' else PureWindowsPath(r'\\Host\Share\Original')
        report['dataset'] = str(root).upper()
        report['inputs']['reflections'] = str(root/nested)
    report_path.write_text(json.dumps(report))
    moved = tmp_path/'relocated'/'renamed-crystal'
    moved.parent.mkdir()
    old.rename(moved)
    assert not old.exists()
    new_run = moved/old_run.relative_to(old)
    (moved/'staraniso.mtz').write_bytes(b'other observations with the same basename')
    runtime = exact['runtime']
    runtime['model'] = new_run/runtime['model'].relative_to(old_run)
    for key in ('dictionaries', 'phils'):
        runtime[key] = [new_run/path.relative_to(old_run) for path in runtime[key]]
    monkeypatch.setattr('nasolve.cif_complete_request.read_dictionary_request_result', lambda *args: exact)
    assert not (new_run/'PostMR/report.json').exists() and not registry_path(new_run).exists()
    receipt = publish_checked_preparation(new_run, attempt_number=1)
    reference = receipt['checked_preparation']['observations']
    assert reference == {'anchor':'dataset', 'relative_path':nested, 'size':(moved/nested).stat().st_size,
                         'sha256':report['inputs']['reflections_sha256']}
    assert inherited_paths(read_registry(new_run)[1]['checkpoints'][0], new_run)['observations'] == moved/nested


@pytest.mark.parametrize('copy_state', ['missing', 'changed'])
def test_declared_relative_copy_cannot_be_replaced_by_the_historical_file_or_a_decoy(tmp_path, copy_state):
    original = tmp_path/'producer'/'old-dataset'
    nested = 'diffraction/set-1/obs.mtz'
    old_file = original/nested
    old_file.parent.mkdir(parents=True)
    correct = b'original observations'
    old_file.write_bytes(correct)
    moved = tmp_path/'consumer'/'new-name'
    run = moved/'AutoMR/run_047'
    run.mkdir(parents=True)
    (moved/'obs.mtz').write_bytes(correct)
    (run/'obs.mtz').write_bytes(correct)
    if copy_state == 'changed':
        (moved/nested).parent.mkdir(parents=True)
        (moved/nested).write_bytes(b'different observations')
    report = {'dataset':str(original), 'inputs':{'reflections':str(old_file), 'reflections_sha256':sha256(correct).hexdigest()}}
    with pytest.raises(CheckpointError, match='observations|reflections'):
        _required_observations(report, run)


def test_legacy_unpinned_or_explicitly_external_observations_keep_their_resolution(tmp_path):
    dataset = tmp_path/'old-project'
    nested = dataset/'original'/'obs.mtz'
    nested.parent.mkdir(parents=True)
    nested.write_bytes(b'unpinned')
    other = tmp_path/'old-project-external'/'obs.mtz'
    other.parent.mkdir()
    other.write_bytes(b'external')
    run = tmp_path/'new-project'/'AutoMR/run_001'
    run.mkdir(parents=True)
    assert _required_observations({'dataset':str(dataset), 'inputs':{'reflections':str(nested)}}, run) == nested
    external = {'reflections':str(other), 'reflections_sha256':sha256(other.read_bytes()).hexdigest()}
    assert _required_observations({'dataset':str(dataset), 'inputs':external}, run) == other
