"""Consecutive sugar substitutions must replay on the original and preceding whole models."""
from copy import deepcopy
from shutil import copytree

import pytest

from nasolve import postmr_furanose
from nasolve.campaign_records import write_record
from nasolve.phosphate import sanitize_phosphates
from nasolve.postmr import FURANOSE_METHOD, MutationAction
from nasolve.postmr_lineage import (FURANOSE_POLICY_ID, RECORD_PATH, _reference, begin_postmr_construction,
                                    finish_postmr_construction, read_postmr_construction)
from tests.test_cif_model_context import report
from tests.test_postmr_furanose_lineage import sugar_inputs


@pytest.fixture(scope='module')
def staged(tmp_path_factory):
    root = tmp_path_factory.mktemp('two-linked-sugars')
    selection, consumer, frame = sugar_inputs(root)
    run = root/'run'
    model_dir = run/'PostMR/Model'
    source_dir = run/'PostMR/Coot/source_dictionaries'
    model_dir.mkdir(parents=True)
    source_dir.mkdir(parents=True)
    source = source_dir/'Z99.cif'
    source.write_bytes((selection['snapshot']/'entry/source.cif').read_bytes())
    # A second independent chain carries the same qualified component and two ports.
    first = frame.read_text().splitlines(keepends=True)
    second = [line[:6] + f'{len(first)+int(line[6:11]):5d}' + line[11:21] + 'B' + line[22:38]
              + f'{float(line[38:46])+40:8.3f}' + line[46:]
              for line in first if line.startswith('ATOM')]
    original = model_dir/'mr_solution.pdb'
    original.write_text(''.join(first[:-1] + second) + 'TER\nEND\n')
    after = model_dir/'after_coot.pdb'
    after.write_bytes(original.read_bytes())
    sites = ['B:11', 'A:11']   # the chemistry runs in a different order than the card
    actions = [MutationAction(site, 'HST', 'Z99', FURANOSE_METHOD) for site in reversed(sites)]
    started = begin_postmr_construction(run, original, original, {'Z99': source}, actions)
    frame = model_dir/'checked.pdb'
    sanitize_phosphates(after, frame, reference_model=original)
    choices = [postmr_furanose.capture_substitution(dict(selection, site=site), consumer) for site in sites]
    postmr_furanose.build_substitutions(choices, frame, model_dir/'prepared_model.pdb', run, report())
    return run, started, sites


def finish(run, started, sites):
    return finish_postmr_construction(run, started, run/'PostMR/Model/prepared_model.pdb',
        dict(model=run/'PostMR/Model/after_coot.pdb', raw_model=None, coot_log=None, furanose_sites=sites))


@pytest.fixture(scope='module')
def sealed(staged, tmp_path_factory):
    original, started, sites = staged
    run = tmp_path_factory.mktemp('sealed-multiple')/'run'
    copytree(original, run)
    return run, finish(run, started, sites)


def test_checked_sugars_reopen_in_actual_construction_order_and_freeze_each_stage(sealed, tmp_path):
    run, record = sealed
    assert record['schema_version'] == 3 and record['policy_id'] == FURANOSE_POLICY_ID
    assert 'furanose_substitution' not in record
    names = ['B:11', 'A:11']
    for i, (step, site) in enumerate(zip(record['furanose_substitutions'], names, strict=True), 1):
        assert set(step) == {'site', 'snapshot', 'seed'} and step['site'] == site
        for key, name in [('snapshot', 'snapshot/resolution.json'), ('seed', 'seed/receipt.json')]:
            assert step[key] == _reference(run/f'PostMR/Coot/furanose_steps/{i:03d}'/name, run)
    built = read_postmr_construction(run)
    moved = tmp_path/'elsewhere'
    for name, data in built['files'].items():
        dest = moved/name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    cold = read_postmr_construction(moved)
    assert cold['files'] == built['files'] and cold['report'] == record
    first, last = cold['furanose_substitutions']
    assert [s['context']['site'] for s in (first, last)] == names
    for seed, chain in zip((first, last), 'BA', strict=True):
        assert seed['code'] == 'Z99'
        assert [seed['context']['ports'][port]['partner']['site'] for port in ('phosphate','alcohol')] == [
            f'{chain}:10', f'{chain}:12']
    assert first['model'].read_bytes() == last['host_frame'].read_bytes()
    assert last['model'].read_bytes() == cold['model'].read_bytes()


@pytest.mark.parametrize('bad', ['reordered', 'repeated', 'wrong_receipt', 'one_omitted', 'missing_group',
                                 'extra_group', 'legacy_tree', 'first_frame', 'last_model', 'dictionary'])
def test_even_rehashed_changes_to_group_and_whole_model_are_rejected(sealed, tmp_path, bad):
    original, template = sealed
    run = tmp_path/'run'
    copytree(original, run)
    record = deepcopy(template)
    steps = record['furanose_substitutions']
    group = run/'PostMR/Coot/furanose_steps'
    if bad == 'reordered':
        steps.reverse()
    elif bad == 'repeated':
        steps[1]['site'] = steps[0]['site']
    elif bad == 'wrong_receipt':
        steps[1]['seed'] = steps[0]['seed']
    elif bad == 'one_omitted':
        steps.pop()
    elif bad == 'missing_group':
        (group/'002').rename(tmp_path/'missing')
    elif bad == 'extra_group':
        (group/'003').mkdir()
    elif bad == 'legacy_tree':
        (run/postmr_furanose.DIRECTORY).mkdir()
    else:
        if bad == 'dictionary':
            refs, role = record['inputs']['dictionaries'], 'Z99'
        else:
            refs, role = record['outputs'], 'after_coot' if bad == 'first_frame' else 'prepared'
        path = run/refs[role]['path']
        path.write_bytes(path.read_bytes() + (b'# valid comment\n' if bad == 'dictionary' else b'REMARK other whole model\n'))
        refs[role] = _reference(path, run)
    write_record(run/RECORD_PATH, record, replace=True)
    with pytest.raises(ValueError, match='[Ff]uranose'):
        read_postmr_construction(run)


@pytest.mark.parametrize('change', ['old_version', 'both_fields', 'concealed_group'])
def test_older_schema_cannot_adopt_or_hide_multiple_stages(sealed, tmp_path, change):
    original, template = sealed
    run = tmp_path/'run'
    copytree(original, run)
    record = deepcopy(template)
    if change in {'both_fields', 'concealed_group'}:
        first = record['furanose_substitutions'][0]
        record['furanose_substitution'] = {k: first[k] for k in ('snapshot','seed')}
    if change != 'both_fields':
        record['schema_version'] = 1
    if change == 'concealed_group':
        del record['furanose_substitutions']
        record['controls']['actions'] = [a for a in record['controls']['actions'] if a['site'] == first['site']]
    write_record(run/RECORD_PATH, record, replace=True)
    with pytest.raises(ValueError, match='Invalid construction lineage|Undeclared numbered furanose'):
        read_postmr_construction(run)


@pytest.mark.parametrize('sites', [None, ['B:11'], ['B:11', 'B:11'], ['A:11', 'B:11']])
def test_sealing_requires_the_declared_complete_order(staged, tmp_path, sites):
    original, started, _ = staged
    run = tmp_path/'run'
    copytree(original, run)
    with pytest.raises(ValueError, match='[Ff]uranose'):
        finish(run, started, sites)
    assert not (run/RECORD_PATH).exists()


def test_valid_second_seed_cannot_silently_substitute_another_whole_frame(staged, tmp_path):
    original, started, sites = staged
    run = tmp_path/'run'
    copytree(original, run)
    last_dir = postmr_furanose.substitution_paths(2)[1]
    (run/last_dir).rename(tmp_path/'former-last')
    last = postmr_furanose.read_substitution(tmp_path/'former-last')
    selection = dict(site=sites[-1], snapshot=tmp_path/'former-last/snapshot',
                     host_dictionary=last['host_frame'].parent/'host.cif', workbook=last['workbook'])
    choice = postmr_furanose.capture_substitution(selection, last['snapshot']['manifest']['consumer'])
    different = tmp_path/'different.pdb'
    different.write_bytes(b'REMARK changed between placements\n' + last['host_frame'].read_bytes())
    final = run/'PostMR/Model/prepared_model.pdb'
    final.rename(tmp_path/'former-final.pdb')
    postmr_furanose.build_substitution(choice, different, final, run, report(), stage=last_dir)
    assert postmr_furanose.read_substitution(run/last_dir)['model'].read_bytes() == final.read_bytes()
    with pytest.raises(ValueError, match='A:11 differs from the preceding whole model'):
        finish(run, started, sites)
    assert not (run/RECORD_PATH).exists()


@pytest.mark.parametrize(('pending', 'error'), [({'A:11'}, None), ({'B:11'}, 'last|final'),
                                                 ({'A:11','B:11'}, 'one|multiple|single')])
def test_local_fit_can_only_be_requested_by_one_last_verified_seed(sealed, monkeypatch, pending, error):
    run, _ = sealed
    read = postmr_furanose.read_substitution

    def with_fit_classification(directory):
        seed = read(directory)
        # Isolate the lineage order decision from the separately tested source classifier.
        if seed['context']['site'] in pending:
            seed['unfitted_pairing_edge_seed'] = True
        return seed

    monkeypatch.setattr(postmr_furanose, 'read_substitution', with_fit_classification)
    if error:
        with pytest.raises(ValueError, match=error):
            read_postmr_construction(run)
    else:
        assert read_postmr_construction(run)['furanose_substitutions'][-1]['unfitted_pairing_edge_seed']
