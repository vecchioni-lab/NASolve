"""Crystal image and sulfur links need one topology before they can be published together."""
import json

import pytest

from nasolve.campaign_records import read_record, write_record
from nasolve.cif_ordinary_postmr import _read_ordinary_postmr_result
from nasolve.cif_postmr_publication import _payload
from nasolve.cif_postmr_request import initialize_postmr_dictionary_request
from nasolve.cif_registered_preparation_input import capture_registered_backbone
from tests.test_cif_postmr_publication import setup
from tests.test_cif_postmr_request import case, entry_case
from tests.test_phosphorothioate_polymer_context import prepared as sulfur_case
from tests.test_registered_preparation_request import registered_case
from tests.test_registered_postmr_publication import prepared as registered_publication, publish


JOINT = 'Registered crystal-backbone.*phosphorothioate.*joint topology review'


@pytest.mark.parametrize('declaration', ['report', 'bound_inputs', 'both'])
def test_ordinary_registered_request_preserves_an_explicit_sulfur_declaration(entry_case, sulfur_case, declaration):
    _, args, _, _, _, calls = registered_case(entry_case)
    _, sulfur, context, _ = sulfur_case
    if declaration in ('report', 'both'):
        args['report']['post_mr_plan']['phosphorothioate_recipe'] = context['intent']['post_mr_plan']['phosphorothioate_recipe']
    if declaration in ('bound_inputs', 'both'):
        args['phosphorothioates'] = sulfur
    with pytest.raises(ValueError, match=JOINT):
        initialize_postmr_dictionary_request(**args)
    assert not args['source_output'].exists() and not args['output'].exists() and not calls


def test_complete_request_cannot_attach_sulfur_to_a_registered_only_owner(entry_case, sulfur_case):
    owner, args, *_ = registered_case(entry_case)
    _, authorities, _, _ = sulfur_case
    request = initialize_postmr_dictionary_request(**args)
    controls = request['configuration']['controls']
    components = [dict(item, contexts=controls['sites'][item['code']]['contexts']) for item in args['components']]
    sulfur, = authorities.values()
    components[0]['phosphorothioate_reaction'] = {key: sulfur[key] for key in ('reference', 'hands', 'links')}
    combined = args['output'].with_name('combined-direct')
    with pytest.raises(ValueError, match=JOINT):
        owner.initialize_dictionary_request(args['source_output'], components, args['model'], combined,
            consumer=args['consumer'], expected_links=controls['expected_links'], native_context=controls['native_context'],
            registered_preparation=dict(args['registered_preparation'], report=args['report']))
    assert not combined.exists()


def test_registered_replay_rejects_an_unverified_sulfur_recipe_after_rehash(entry_case, sulfur_case):
    owner, args, *_ = registered_case(entry_case)
    _, _, context, _ = sulfur_case
    initialize_postmr_dictionary_request(**args)
    path = args['output'] / 'request.json'
    request = read_record(path)
    config = request['configuration']
    # Retain the original registered coordinates and both crystal partners. Bind
    # an added sulfur recipe in the intent and its digest, as an older reader could.
    args['report']['post_mr_plan']['phosphorothioate_recipe'] = context['intent']['post_mr_plan']['phosphorothioate_recipe']
    capture = capture_registered_backbone(args['model'], sorted(config['components']),
                                          dict(args['registered_preparation'], report=args['report']))
    for name, raw in capture['files'].items():
        (args['output'] / 'inputs' / name).write_bytes(raw)
    config['registered_backbone'] = capture['reference']
    write_record(path, request, replace=True)
    with pytest.raises(ValueError, match=JOINT):
        owner.inspect_dictionary_request(args['output'])


def test_registered_publication_protects_a_frozen_component_reaction(tmp_path, monkeypatch, entry_case):
    run, _, _ = registered_publication(tmp_path, monkeypatch, entry_case)
    path = run / 'PostMR/DictionaryEngine/request/request.json'
    request = read_record(path)
    # A substitute selected result cannot make the publication owner discard
    # a second chemical declaration when both independent owners are named.
    request['configuration']['controls'] = {'sites': {'ZZZ': {'phosphorothioate_reaction': {}}}}
    write_record(path, request, replace=True)
    root = run / 'report.json'
    before = root.read_bytes()
    with pytest.raises(ValueError, match=JOINT):
        publish(run)
    assert root.read_bytes() == before and not (run / 'PostMR/report.json').exists()


def test_plain_sulfur_publication_binds_the_original_input_model(tmp_path, monkeypatch, sulfur_case):
    original, _, context, topology = sulfur_case
    run, _, _ = setup(tmp_path, monkeypatch)
    checked, exact = _read_ordinary_postmr_result(run, attempt_number=1)
    request_dir = checked.request_directory
    selected = checked.model_path
    selected.write_bytes(b'REMARK Selected preparation\n' + original.read_bytes())
    frozen = request_dir / 'inputs/model.pdb'
    frozen.write_bytes(original.read_bytes())
    assert frozen.read_bytes() != selected.read_bytes()
    write_record(request_dir / 'request.json', {'configuration': {'model_context': context}}, replace=True)
    run_report = json.loads((run / 'report.json').read_bytes())
    run_report.update(context['intent'])
    payload = _payload(run, run_report, checked, exact, created='2026-11-30', previous_report_sha256='a' * 64)
    assert payload['checked_model_topology'] == topology
    frozen.write_bytes(selected.read_bytes())
    with pytest.raises(ValueError, match='original model matching the prepared checksum'):
        _payload(run, run_report, checked, exact, created='2026-11-30', previous_report_sha256='a' * 64)
