"""Explicit frozen one-or-more-component acquisition/preparation/repair requests.

No source rediscovery, automatic retry, ordinary adoption or chemistry policy is
implemented here. Existing child owners and scientific readers remain authoritative.
"""
from copy import deepcopy
import math
from pathlib import Path
from time import monotonic
import uuid

from .failure_reporting import add_failure_note
from .cif_numerical_replay import numerical_replay_scope
from .campaign_process import CampaignProcessError, coordinator_alive, current_process_identity, exclusive_lock
from .campaign_records import _sync_directory, now, path_in, read_record, write_record, serialized_record_size
from . import cif_acquisition_attempt as acquisition
from . import cif_complete_order_recovery as order_recovery
from . import cif_component_runtime as frozen_tree
from . import cif_repair_attempt as repair
from .cif_prepared_repair_execution import _source_plane_support_snapshot, _source_bond_target_choices, BOND_TARGET_POLICY
from .cif_acquisition_preparation import (
    _capture, _freeze, _freeze_furanose, _furanose_inputs, _terminal,
    _freeze_phosphorothioate, _phosphorothioate_inputs,
    prepare_acquired_dictionary_bundle, read_acquired_dictionary_bundle,
)
from .cif_acquisition_sources import read_acquisition_sources
from .cif_component_runtime import _tree
from .cif_dictionary_bundle import _context
from .cif_dictionary_sites import _consumer, _links, _model_inventory, _need, _read, _safe
from .cif_dictionary_store import _bytes, _json, make_dictionary_request, recipe_representation_policy, resolve_dictionary_snapshot, same_qualification_permissions
from .cif_generation_acquisition import generation_dictionary_options
from .cif_generation_attempt import _attempt_identity, generate_source_candidate_attempt, inspect_source_generation_request
from .cif_plane_coverage import audit_snapshot_trigonal_planes
from .cif_plane_generation import read_owned_plane_support, inspect_owned_plane_generation_failure
from .cif_generation_process import _valid_identity
from .cif_postmr_cache import verify_current_consumer
from .cif_repair_attempt import _root, _members, _inventory
from .cif_repair_process import _uuid
from .cif_runtime_bundle import resolve_runtime_bundle
from .cif_model_context import validate_prepared_model_context
from .postmr_lineage import read_postmr_construction
from .cif_restraint_context import validate_restraint_context
from .cif_literal_na_inputs import resolve_literal_na_inputs
from .cif_explicit_na_policy import read_explicit_na_policy
from . import cif_runtime_continuation as continuation
from .cif_runtime_continuation_process import inspect_runtime_continuation_processes, POLICY_ID as CONTINUATION_PROCESS_POLICY

from .cif_registered_execution import execution_fields as registered_execution_fields, review_execution_runtime
from .cif_prepared_bond_discovery import bond_discovery_fields
from . import cif_complete_stages as staged_artifacts
from .cif_interpretation_controls import control_fields, control_inputs, control_kwargs, reject_shadow_controls

POLICY_ID = 'cif-complete-dictionary-request-v1'
ANCHOR = 'dictionary_request_directory'
PLANE_GENERATION_POLICY = 'cif-complete-owned-plane-generation-v1'
LEGACY_ARTIFACT_POLICY = 'cif-complete-request-partitioned-artifacts-v1'
NESTED_ARTIFACT_POLICY = 'cif-complete-request-partitioned-artifacts-v2'
ARTIFACT_POLICY = 'cif-complete-request-partitioned-artifacts-v3'
CAPTURE_ARTIFACT_POLICY = 'cif-complete-request-partitioned-artifacts-v4'
STAGED_ARTIFACT_POLICY = staged_artifacts.POLICY_ID
_REPAIR_PREFIX = 'repair/attempts/attempt-0001/'
_RUNTIME_PREFIX = 'repair/attempts/attempt-0001/execution/runtime/'
_CAPTURE_PREFIX = 'repair/attempts/attempt-0001/execution/native/'
_COMPILER_INPUTS = {'literal_na_inputs':'literal_na', 'explicit_na_policy':'explicit_na'}
_LIMITS = dict(native_timeout_seconds=600, component_timeout_seconds=3600,
               attribution_timeout_seconds=300, derivative_timeout_seconds=600,
               total_timeout_seconds=3600)
_STOPPED = {'STOPPED', 'STOPPED_UNFINISHED', 'NOT_CREATED'}
_OUTCOMES = {'NO_SUPPORTED_GRAPH_REPAIR; BUNDLE_USABILITY_NOT_ASSESSED',
             'SOURCE_PREPARATION_UNQUALIFIED', 'NO_USABLE_BUNDLE', 'QUALIFIED_DIAGNOSTIC_RUNTIME'}


def _same(left, right):
    return _bytes(left) == _bytes(right)


def _component_config(source, code, authority, consumer, declaration, retained, limits, maximum):
    inputs = {'source.cif': _read(source)}
    if retained is not None:
        saved = resolve_dictionary_snapshot(retained); tree = _tree(retained)
        _need(set(tree) == acquisition._SNAPSHOT_FILES, 'Unexpected retained snapshot members')
        prior = saved['manifest']['request']
        _need(make_dictionary_request(source, code, source_authority=authority,
            **{k:prior[k] for k in ('recipe','generator')}) == prior
            and same_qualification_permissions(prior['recipe'],declaration['options']['recipe']),
            'Retained source/authority/representation permission differs')
        inputs.update({'retained/'+n:data for n,data in tree.items()})
    return acquisition._configuration(source, code, authority, declaration['options'], consumer,
        declaration['binding'], inputs, dict(native_timeout_seconds=limits['native_timeout_seconds'],
        total_timeout_seconds=limits['component_timeout_seconds']), maximum)


def _continuation_fields(options, limits):
    if options is None: return {}
    fields = {'readyset_timeout_seconds','restore_serialization'}
    policies = dict(execution_policy=continuation.POLICY_ID, process_policy=CONTINUATION_PROCESS_POLICY,
                    artifact_policy='cif-complete-continuation-artifacts-v1')
    from .cif_terminal_qualification import custom_request_policy_fields
    optional={'child_artifact_policy','native_nonbonded_policy','explicit_request_policy'}
    _need(isinstance(options,dict) and (set(options)-{'explicit_request_policy'}==fields or
          fields | policies.keys() <= set(options) <= fields | policies.keys() | optional),
          'Invalid complete-request continuation settings')
    policy_fields=custom_request_policy_fields(options.get('explicit_request_policy'))
    _need('explicit_request_policy' not in options or bool(policy_fields), 'Missing explicit request comparison policy')
    minimal=set(options)-policy_fields.keys()==fields
    policies.update(policy_fields)
    child_policy=(continuation.ARTIFACT_POLICY if minimal
                  else options.get('child_artifact_policy'))
    _need('child_artifact_policy' not in options or child_policy == continuation.ARTIFACT_POLICY,
          'Unsupported continuation child artifact policy')
    continuation._artifact_fields(child_policy)
    if child_policy is not None: policies['child_artifact_policy']=child_policy
    native_policy=(continuation.NATIVE_NONBONDED_POLICY if minimal
                   else options.get('native_nonbonded_policy'))
    _need('native_nonbonded_policy' not in options or native_policy==continuation.NATIVE_NONBONDED_POLICY,
          'Unsupported continuation nonbonded policy')
    continuation._native_fields(native_policy)
    if native_policy is not None: policies['native_nonbonded_policy']=native_policy
    _need(all(options.get(k,v) == v for k,v in policies.items()), 'Unsupported continuation policy')
    continuation._configuration(dict(native=limits['native_timeout_seconds'],
        readyset=options['readyset_timeout_seconds'],total=limits['total_timeout_seconds']),options['restore_serialization'],
        artifact_policy=child_policy,nonbonded_policy=native_policy,**policy_fields)
    return dict(continuation=dict(**policies,**{k:options[k] for k in sorted(fields)}))


def _continuation_parameters(config):
    from .cif_terminal_qualification import custom_request_policy_fields
    settings = config['continuation']; limits = config['limits']
    return dict(native_timeout_seconds=limits['native_timeout_seconds'],
        readyset_timeout_seconds=settings['readyset_timeout_seconds'],
        total_timeout_seconds=limits['total_timeout_seconds'],restore_serialization=settings['restore_serialization'],
        artifact_policy=settings.get('child_artifact_policy'),
        nonbonded_policy=settings.get('native_nonbonded_policy'),
        **custom_request_policy_fields(settings.get('explicit_request_policy')),
        **repair.compact_evidence_fields(config.get('compact_evidence',False)))


def _compiler_input(kind, directory, selected_sources=None, *, reader_control_policy=None, frozen_workbooks=None):
    """Resolve an existing compiler artifact; never compile or guess new intent."""
    if reader_control_policy is not None:
        from .cif_interpretation_controls import POLICY_ID as control_policy
        _need(reader_control_policy == control_policy and kind in ('literal_na_inputs', 'native_dictionary_parent'),
              'Reader-control handoff requires typed literal inputs and its explicit policy')
        from .cif_literal_na_controls import DICTIONARY_PARENT_POLICY_ID, POLICY_ID, inspect_typed_literal_na_inputs
        source_policy = DICTIONARY_PARENT_POLICY_ID if kind == 'native_dictionary_parent' else POLICY_ID
        result = inspect_typed_literal_na_inputs(directory, source_policy=source_policy)
        return dict(result, phils=result['compiled_restraint_phils'])
    if kind == 'literal_na_inputs':
        result=resolve_literal_na_inputs(directory)
        if selected_sources is not None:
            for code,ref in result['report'].get('source_components',{}).items():
                if code in selected_sources:
                    _need(_read(Path(directory)/ref['path'])==_read(selected_sources[code]['source']),
                          'Literal compiler source differs from selected acquisition source: '+code)
        return result
    _need(kind == 'explicit_na_policy', 'Unsupported compiler input kind')
    root = Path(directory); report = read_explicit_na_policy(root, frozen_workbooks=frozen_workbooks)
    if selected_sources is not None:
        for code, ref in report['inputs']['sources'].items():
            if code in selected_sources:
                _need(_read(root/ref['path']) == _read(selected_sources[code]['source']),
                      'Explicit compiler source differs from selected acquisition source: '+code)
    return dict(report=report,model=root/report['inputs']['model']['path'],
                phils=[root/report['compiled_phil']['path']])


def _read_owned_compiler(kind, inputs, controls, selected_sources=None):
    """Replay the pair recipe with the same catalogue frozen for this request's sugars."""
    workbooks = {}
    if kind == 'explicit_na_policy':
        for site in controls['sites'].values():
            if 'furanose_reaction' in site:
                path = _furanose_inputs(inputs, site)['furanose_reaction']['workbook']
                workbooks[path.stem] = path
    return _compiler_input(kind, inputs/_COMPILER_INPUTS[kind], selected_sources,
                           reader_control_policy=controls.get('interpretation_controls', {}).get('policy_id'),
                           frozen_workbooks=workbooks)


def _compiler_references(literal_na_inputs, explicit_na_policy):
    chosen = {name:value for name,value in [('literal_na_inputs',literal_na_inputs),
              ('explicit_na_policy',explicit_na_policy)] if value is not None}
    _need(len(chosen) <= 1, 'Require at most one compiler provenance mode')
    return chosen


def _check_registered_chemistry(report, has_sulfur):
    """Registered image topology has no owner for sulfur hand and both explicit link forces."""
    plan = report.get('post_mr_plan', {}) if isinstance(report, dict) else {}
    _need(not has_sulfur and not (isinstance(plan, dict) and 'phosphorothioate_recipe' in plan),
          'Registered crystal-backbone links and phosphorothioate chemistry require joint topology review')


def _construction_input(directory, model, sources, model_context):
    value = read_postmr_construction(directory)
    _need(model_context is not None and _read(value['model']) == _read(model),
          'Construction lineage differs from the exact prepared model')
    controls = value['report']['controls']; plan = model_context['intent']['post_mr_plan']
    _need(value['report'].get('phosphorothioate_substitution', {}).get('recipe') ==
          plan.get('phosphorothioate_recipe'), 'Construction and preparation declared different phosphorothioate recipes')
    _need(controls['allow_op3_sites'] == sorted(plan['allow_op3_sites'])
          and controls['passthrough_sites'] == sorted(plan['backbone_policy']['experimental_passthrough_sites']),
          'Construction lineage differs from prepared phosphate/backbone intent')
    for code,path in value['dictionaries'].items():
        if code not in sources:
            continue
        projected = value.get('projection_sources', {}).get(code)
        if projected is not None:
            # The projection reader binds the qualified chemical source and every
            # actually consumed site CIF. Numerical construction inputs retain
            # their own exact closure; they are not acquisition source files.
            _need(_read(projected['source']) == _read(sources[code]['source'])
                  and projected['source_authority'] == sources[code].get('source_authority'),
                  'Construction projection source differs from selected acquisition source/authority: '+code)
        else:
            _need(_read(path) == _read(sources[code]['source']),
                  'Construction dictionary differs from selected acquisition source: '+code)
    for code, projection in value.get('projection_contexts', {}).items():
        if code not in sources:
            continue
        fields = ('site','incoming_site','outgoing_site','five_prime_state','three_prime_state')
        def contexts(rows):
            return {row['site']: {key: row.get(key) for key in fields} for row in rows}
        _need(code in model_context.get('contexts', {})
              and contexts(projection['contexts']) == contexts(model_context['contexts'][code])
              and sorted(map(tuple, projection['expected_links'])) ==
                  sorted(map(tuple, model_context.get('expected_links', []))),
              'Construction projection end states/links differ from the actual prepared-model context: ' + code)
    return value


def _artifact_fields(policy):
    _need(policy is None or (type(policy) is str and policy in {LEGACY_ARTIFACT_POLICY, NESTED_ARTIFACT_POLICY, ARTIFACT_POLICY, CAPTURE_ARTIFACT_POLICY, STAGED_ARTIFACT_POLICY}),
          'Unsupported complete-request artifact policy')
    return {} if policy is None else dict(artifact_policy=policy)


def _artifact_partitions(policy, with_continuation):
    """Exact existing child owners; no child can borrow another's allowance.

    V3 separates the one owned repair attempt from the enclosing preparation.
    Its published runtime remains separately bounded as in V1/V2. Old policies
    retain their exact historical partition meanings. Explicit V4 additionally
    bounds raw native captures separately from derived repair evidence. Each
    logical partition and the shared physical archive keep their prior caps.
    V5 uses these same parent scopes plus separately recorded repair stages.
    V3 remains the default; no failed historical request is reinterpreted.
    """
    _artifact_fields(policy)
    _need(type(with_continuation) is bool, 'Invalid continuation partition choice')
    if policy is None:
        return ()
    prefixes = (_RUNTIME_PREFIX,)
    if policy in {ARTIFACT_POLICY, CAPTURE_ARTIFACT_POLICY, STAGED_ARTIFACT_POLICY}:
        prefixes += (_REPAIR_PREFIX,)
    if policy in {CAPTURE_ARTIFACT_POLICY, STAGED_ARTIFACT_POLICY}:
        prefixes += (_CAPTURE_PREFIX,)
    if with_continuation:
        prefixes += ('continuation/',)
        if policy in {NESTED_ARTIFACT_POLICY, ARTIFACT_POLICY, CAPTURE_ARTIFACT_POLICY, STAGED_ARTIFACT_POLICY}:
            prefixes += ('continuation/runtime/',)
    return tuple(sorted(prefixes, key=len, reverse=True))


def _artifact_options(config):
    return dict(**({'with_continuation':True} if 'continuation' in config else {}),
                **_artifact_fields(config.get('artifact_policy')))


def _configuration(inputs, controls, limits, maximum, *, qualify_no_repair=False, optional_failure_policy=None, model_context=None, registered_backbone=None, registered_execution_policy=None, restraint_context=None, continuation_options=None, literal_na_inputs=None, explicit_na_policy=None, construction_inputs=None, artifact_policy=None, compact_evidence=False, plane_support=None, automatic_plane_support=False, bond_targets=None, automatic_bond_targets=False, automatic_connected_order=False):
    registered_fields = registered_execution_fields(registered_execution_policy, registered_backbone, qualify_no_repair, continuation_options)
    order_permission = order_recovery.permission(automatic_connected_order)
    bond_discovery_fields(automatic_bond_targets,bond_targets)
    _need(not automatic_bond_targets or artifact_policy in (CAPTURE_ARTIFACT_POLICY, STAGED_ARTIFACT_POLICY),
          'Automatic bond discovery requires the v4 native-capture or v5 staged artifact policy')
    _need(type(automatic_plane_support) is bool and not (automatic_plane_support and plane_support is not None),
          'Require a boolean automatic plane choice separate from supplied support')
    _need(type(qualify_no_repair) is bool, "Require a boolean no-repair qualification mode")
    _need(set(limits) == set(_LIMITS) and all(type(v) is int and 1 <= v <= _LIMITS[k] for k,v in limits.items()),
          'Require bounded integer complete-request limits')
    _need(type(maximum) is int and 1 <= maximum <= 5, 'Require one to five outer attempts')
    _need(isinstance(controls,dict) and set(controls)-{'interpretation_controls'} == {'sites','consumer','expected_links','native_context','supplementary_phils'},
          'Unexpected complete-request controls')
    _consumer(controls['consumer']); _context(controls['native_context'])
    selected = read_acquisition_sources(inputs/'sources'); codes = selected['report']['components']
    _need(1 <= len(codes) <= 16 and isinstance(controls['sites'],dict) and set(controls['sites']) == set(codes),
          'Require complete selected component coverage')
    _need(bond_targets is None or (isinstance(bond_targets,dict)
          and set(bond_targets)=={'policy_id','choices'} and bond_targets['policy_id']==BOND_TARGET_POLICY
          and isinstance(bond_targets['choices'],dict) and bool(bond_targets['choices'])),
          'Invalid frozen complete bond target configuration')
    expected_bonds=_source_bond_target_choices(
        {code:row['source'] for code,row in selected['sources'].items()},
        None if bond_targets is None else bond_targets['choices'])
    _need(_same(expected_bonds,bond_targets),'Frozen complete bond targets changed')
    names = controls['supplementary_phils']
    _need(isinstance(names,list) and names == [f'phils/{i:03}.phil' for i in range(len(names))], 'Invalid shared PHIL order')
    reader_phils, _ = control_inputs(inputs, controls, prefix='')
    if reader_phils: reject_shadow_controls([inputs/n for n in names])
    allowed = {'model.pdb', *names, *[p.relative_to(inputs).as_posix() for p in reader_phils],
               *('sources/'+n for n in _tree(inputs/'sources'))}
    expected_support, support_files = _source_plane_support_snapshot(
        {code:row['source'] for code,row in selected['sources'].items()},
        repair._support_declarations(inputs/'plane-support',plane_support))
    _need(_same(expected_support,plane_support), 'Frozen complete plane support changed')
    allowed.update('plane-support/'+name for name in support_files)
    model_sites = _model_inventory(inputs/'model.pdb'); all_contexts = []; components = {}
    sulfur_inputs = {}
    for code in codes:
        site = controls['sites'][code]
        _need(isinstance(site,dict) and set(site)-{'furanose_reaction', 'phosphorothioate_reaction'} ==
              {'contexts','generation','retained','terminal_resource','phosphate_atom_policy'},
              'Unexpected complete component declaration')
        contexts = site['contexts']
        _need(isinstance(contexts,list) and contexts and all(isinstance(c,dict) and isinstance(c.get('site'),str) for c in contexts)
              and len({c['site'] for c in contexts}) == len(contexts)
              and {c['site'] for c in contexts} == {s for s,r in model_sites.items() if r['code'] == code},
              'Require each selected model site exactly once')
        all_contexts.extend(contexts)
        _furanose_inputs(inputs,site,allowed)
        sulfur = _phosphorothioate_inputs(inputs,site,allowed)
        if sulfur:
            reaction = sulfur['phosphorothioate_reaction']
            sulfur_inputs[code] = dict(source=selected['sources'][code]['source'], contexts=contexts,
                                      reference=reaction['reference'], hands=reaction['hands'], links=reaction['links'])
        _need(site['retained'] in (None, f'retained/{code}'), 'Invalid retained reference')
        retained = inputs/site['retained'] if site['retained'] is not None else None
        if retained is not None: allowed.update(f'retained/{code}/'+n for n in _tree(retained))
        generation = site['generation']
        _need(isinstance(generation,dict) and set(generation) == {'options','binding'}, 'Invalid generation declaration')
        if 'furanose_reaction' in site:
            _need(recipe_representation_policy(generation['options']['recipe']) is not None,
                  'Stored furanose chemistry requires an explicit isolated qualification policy')
            table=site['furanose_reaction'].get('rna_pucker_table')
            from .cif_rna_pucker import pucker_reference_permission
            _need(table is None or pucker_reference_permission(table)==generation['options']['recipe'].get('rna_pucker_table'),
                  'Linked RNA table differs from the selected acquisition recipe')
        choice = selected['sources'][code]
        components[code] = _component_config(choice['source'],code,choice['source_authority'],controls['consumer'],generation,retained,limits,maximum)
        resource = site['terminal_resource']
        if resource is not None:
            _need(_safe(resource) and resource.startswith(f'resources/{code}/') and len(resource.split('/')) == 3,
                  'Invalid terminal resource reference')
            allowed.update(f'resources/{code}/'+n for n in _terminal(inputs/resource,controls['consumer']))
    _need(_same(_links(inputs/'model.pdb',all_contexts,controls['expected_links']), controls['expected_links']), 'Model links differ')
    from .cif_native_context import RETAINED_TERMINAL_POLICY_ID, MAPPED_TERMINAL_POLICY_ID, prepared_native_context
    _need(model_context is None or registered_backbone is None, 'Select one preparation context owner')
    effective_context = model_context
    if registered_backbone is not None:
        from .cif_registered_preparation_input import read_registered_backbone, FILES, ROLE
        effective_context, _ = read_registered_backbone(inputs/'model.pdb', codes, inputs, registered_backbone)
        _check_registered_chemistry(effective_context['intent'], bool(sulfur_inputs))
        allowed.update(ROLE+'/'+name for name in (*FILES.values(),'intent.json'))
    retained = controls['native_context']['policy_id'] in (RETAINED_TERMINAL_POLICY_ID,MAPPED_TERMINAL_POLICY_ID)
    _need(not retained or effective_context is not None,
          'Retained terminal phosphates require frozen prepared-model intent')
    if effective_context is not None:
        derived = (validate_prepared_model_context(inputs/'model.pdb', model_context, phosphorothioates=sulfur_inputs)
                   if registered_backbone is None else effective_context)
        if retained:
            _need(_same(controls['native_context'], prepared_native_context(inputs/'model.pdb',derived,
                custom_restraints=controls['native_context']['custom_restraints'],
                retained_policy=controls['native_context']['policy_id'])),
                'Retained terminal phosphate context differs from frozen model intent')
        if restraint_context is None:
            _need(not names and controls['native_context']['custom_restraints'] == 'absent',
                  'Prepared-model bridge requires explicit ownership for supplementary PHIL')
        _need(derived['components'] == codes
              and _same(derived['contexts'], {code: controls['sites'][code]['contexts'] for code in codes})
              and _same(derived['expected_links'], controls['expected_links']),
              'Complete request differs from derived model context')
    if restraint_context is not None:
        _need(effective_context is not None and controls['native_context']['custom_restraints'] == 'required',
              'Explicit restraint ownership requires model context and required custom restraints')
        validate_restraint_context(inputs/'model.pdb', [inputs/n for n in names], restraint_context)
    compiler_refs = _compiler_references(literal_na_inputs,explicit_na_policy)
    _need(not reader_phils or set(compiler_refs) == {'literal_na_inputs'},
          'Reader controls require authenticated typed literal provenance')
    for kind,reference in compiler_refs.items():
        folder = _COMPILER_INPUTS[kind]
        compiled = _read_owned_compiler(kind, inputs, controls, selected['sources'])
        _need([_read(p) for p in compiled.get('interpretation_control_phils', [])]
              == [_read(p) for p in reader_phils], 'Captured interpretation control bytes or order differ')
        _need(reference == dict(anchor=ANCHOR,path='inputs/'+folder,policy_id=compiled['report']['policy_id'])
              and effective_context is not None and restraint_context is not None,
              'Compiler provenance requires both owned contexts and its exact reference')
        _need(_read(compiled['model']) == _read(inputs/'model.pdb')
              and [_read(p) for p in compiled['phils']] == [_read(inputs/n) for n in names],
              'Compiler provenance differs from owned model or ordered restraints')
        if kind == 'literal_na_inputs':
            _need(_same(compiled['report']['restraint_context'],restraint_context),
                  'Literal compiler context differs from owned restraints')
        allowed.update(folder+'/'+n for n in _tree(inputs/folder))
    construction_ref = {}
    if construction_inputs is not None:
        bound = _construction_input(inputs/'construction',inputs/'model.pdb',selected['sources'],effective_context)
        declared = bound.get('phosphorothioates', {})
        _need(set(declared) == set(sulfur_inputs), 'Phosphorothioate request is missing its construction chemistry')
        for code, recipe in declared.items():
            active = sulfur_inputs[code]
            _need(active['hands'] == recipe['hands']
                  and all(_read(active[k]) == _read(recipe[k]) for k in ('source', 'reference'))
                  and [[_read(p) for p in pair] for pair in active['links']] ==
                      [[_read(p) for p in pair] for pair in recipe['links']],
                  'Construction and numerical preparation use different phosphorothioate chemistry')
        if 'furanose_substitution' in bound:
            substitution = bound['furanose_substitution']
            code = substitution['code']
            site = controls['sites'].get(code, {})
            reaction = _furanose_inputs(inputs, site).get('furanose_reaction')
            retained_path = site.get('retained')
            _need(retained_path == 'retained/'+code and reaction is not None
                  and reaction['contexts'] == [substitution['context']]
                  and _read(reaction['workbook']) == _read(substitution['workbook'])
                  and substitution['snapshot']['manifest']['consumer'] == controls['consumer']
                  and substitution['snapshot']['manifest']['request']['source_authority'] == selected['sources'][code]['source_authority']
                  and resolve_dictionary_snapshot(inputs/retained_path)['manifest'] == substitution['snapshot']['manifest'],
                  'Prepared furanose chemistry differs from its constructed component, ports or qualified dictionary')
        reference = dict(anchor=ANCHOR,path='inputs/construction',policy_id=bound['report']['policy_id'])
        _need(construction_inputs == reference, 'Invalid construction lineage reference')
        allowed.update('construction/'+name for name in bound['files'])
        construction_ref['construction_inputs'] = reference
    files, directories = _capture(inputs)
    _need(set(files) == allowed, 'Unrequested complete-request input')
    expected_dirs = {str(p) for name in files for p in Path(name).parents if str(p) != '.'}
    if plane_support is not None:
        expected_dirs.update({'plane-support', *('plane-support/'+n for n in plane_support['directories'])})
    _need(set(directories) == expected_dirs, 'Unrequested complete-request directory')
    return _json(_bytes(dict(controls=controls,limits=limits,max_attempts=maximum,components=components,
        input_files=_inventory(files),input_directories=directories,
        **({'model_context':model_context} if model_context is not None else {}),
        **({'registered_backbone':registered_backbone} if registered_backbone is not None else {}), **registered_fields,
        **({'restraint_context':restraint_context} if restraint_context is not None else {}),
        **compiler_refs, **construction_ref, **_artifact_fields(artifact_policy),
        **repair.compact_evidence_fields(compact_evidence),
        **({'plane_support':plane_support} if plane_support is not None else {}),
        **({'bond_targets':bond_targets} if bond_targets is not None else {}),
        **bond_discovery_fields(automatic_bond_targets,bond_targets), **order_permission,
        **({'plane_generation_policy':PLANE_GENERATION_POLICY} if automatic_plane_support else {}),
        **({'qualify_no_repair':True} if qualify_no_repair else {}),**repair.failure_policy_fields(optional_failure_policy),
        **_continuation_fields(continuation_options,limits))))


def _request(root):
    r = read_record(path_in(root,'request.json'))
    _need(set(r) == {'schema_version','policy_id','request_id','created_utc','inputs','configuration','record_sha256'}
          and type(r['schema_version']) is int and r['schema_version'] == 1 and r['policy_id'] == POLICY_ID
          and _uuid(r['request_id']) and r['inputs'] == dict(anchor=ANCHOR,path='inputs'), 'Invalid complete request')
    c = r['configuration']
    expected = _configuration(root/'inputs',c['controls'],c['limits'],c['max_attempts'],qualify_no_repair=c.get('qualify_no_repair',False),optional_failure_policy=c.get('optional_failure_policy'),model_context=c.get('model_context'),registered_backbone=c.get('registered_backbone'),registered_execution_policy=c.get('registered_execution_policy'),restraint_context=c.get('restraint_context'),continuation_options=c.get('continuation'),literal_na_inputs=c.get('literal_na_inputs'),explicit_na_policy=c.get('explicit_na_policy'),construction_inputs=c.get('construction_inputs'),artifact_policy=c.get('artifact_policy'),compact_evidence=c.get('compact_evidence',False),plane_support=c.get('plane_support'),automatic_plane_support='plane_generation_policy' in c,bond_targets=c.get('bond_targets'),automatic_bond_targets='bond_discovery_policy' in c,automatic_connected_order='connected_order_policy' in c)
    _need(_same(c,expected), 'Frozen complete request changed')
    return r


def initialize_dictionary_request(source_selection, components, model, output, *, consumer,
        expected_links, native_context, supplementary_phils=(), native_timeout_seconds=90,
        component_timeout_seconds=600, attribution_timeout_seconds=90,
        derivative_timeout_seconds=300, total_timeout_seconds=900, max_attempts=2, qualify_no_repair=True, optional_failure_policy=repair.FALLBACK_POLICY_ID, model_context=None, registered_preparation=None, registered_execution_policy=None, restraint_context=None, continuation_options=None, literal_na_inputs=None, explicit_na_policy=None, construction_inputs=None, artifact_policy=ARTIFACT_POLICY, compact_evidence=True, plane_support=None, automatic_plane_support=False, bond_targets=None, automatic_bond_targets=False, reader_control_policy=None, automatic_connected_order=False):
    """Freeze all declared inputs before children exist. Require a fresh destination.

    One to sixteen component types declare code, contexts and generation settings, with optional
    retained_snapshot, terminal_resource, phosphate_atom_policy or one explicit linked
    reaction. A furanose reaction freezes its workbook and site ports. A
    phosphorothioate_reaction freezes a numerical reference, exact site hands and
    ordered (link CIF, application PHIL) pairs through acquired and stored preparation. Runtime SDK
    roots/environment are not saved as operational paths; execution supplies and
    revalidates them against the frozen recipe/pins/relative dispatchers. New
    requests independently qualify a no-repair original by default; historical
    requests without that frozen mode retain their original no-op behavior.
    Explicit registered_preparation instead freezes source model, registration,
    discovery, continuations and report intent as a distinct registered role.
    Only local selected components with canonical image endpoints are supported.
    Without the explicit execution policy below, inspection remains BLOCKED and
    no native/result consumer or execution is enabled.
    automatic_connected_order permits one separately owned, source-proven row
    reordering after an eligible failed acquisition, within its original time allowance.
    An optional prepared-model context is rederived from frozen model/intent;
    supplementary PHIL additionally requires a frozen explicit restraint context.
    Its bounded grammar keeps the composer as the only site-modifier owner.
    New requests require parenthesized atom-name alternatives; historical reads
    preserve their frozen meaning but ambiguous records cannot start new attempts.
    Optional literal_na_inputs freezes original native/PHIL/compiler provenance
    and must reproduce the exact supplied model and ordered compiled PHIL.
    reader_control_policy="cif-captured-reader-control-handoff-v1" additionally
    admits the typed captured-input artifact and freezes its separately ordered
    reader controls. These never enter supplementary_phils/restraint_context;
    downstream preparation carries them into the existing native dispatch.
    Omission preserves the historical refusal and request bytes.
    Alternatively explicit_na_policy retains an existing source-bound C80 artifact;
    overlapping source components must match the chosen acquisition bytes.
    The two provenance modes are mutually exclusive and never reselect relationships.
    Optional continuation_options freezes ReadySet timeout and lossless-serialization
    intent; the same outer attempt owns that child and its remaining allowance.
    registered_execution_policy="registered-original-preparation-execution-v1"
    explicitly enables the existing owner for a NEW registered request. Independent
    original qualification is required, ReadySet continuation is excluded, and
    every selected runtime must pass exact registered native-input review. No
    checkpoint/publication or applied image-force claim follows. Without this
    option registered requests retain their historical intake-only hold.

    Optional construction_inputs names an ordinary run carrying a C196 construction
    record. Freeze only its explicitly declared artifacts, never the whole run.
    Exact model, overlapping source bytes and site policy must match the request;
    this lineage is not scientific qualification and does not select a checkpoint.
    Omission preserves historical construction provenance exactly. New requests
    freeze a partitioned evidence policy: working evidence, the exact published
    repair runtime, and optional continuation working/published trees each keep
    their original bounds. C199 v1 keeps its flat continuation partition.
    artifact_policy=None explicitly retains the legacy flat/C184 inventory mode.
    Readers never upgrade historical requests without the field.
    New requests default to compact runtime evidence. The choice is frozen for
    repair and continuation; an absent field in a saved request retains legacy
    unpacked evidence. Explicit compact_evidence=False retains that old choice.
    Optional plane_support selects exact already completed owned generation by
    component/request/attempt. Freeze it with source inputs and pass that same
    choice through repair and readback; no generation or latest-attempt lookup.
    Alternatively automatic_plane_support=True freezes the existing graph screen
    and one fresh owned support generation per needed type per outer attempt.
    Children share the outer allowance; classified optional failure still needs
    independent qualification. Defaults and historical requests remain unchanged.
    Optional bond_targets freezes explicit source-neighborhood atom pairs through
    the existing prepared repair owner, continuation and retention. It does not
    authorize chemical identity changes or numerical acceptance. Alternatively,
    automatic_bond_targets=True freezes source/library-discovery intent; it requires
    CAPTURE_ARTIFACT_POLICY or STAGED_ARTIFACT_POLICY and excludes explicit bond_targets. Exact proposals are
    frozen inside each fresh owned repair, never substituted into old attempts.
    """
    order_recovery.permission(automatic_connected_order)
    bond_discovery_fields(automatic_bond_targets,bond_targets)
    _need(not automatic_bond_targets or artifact_policy in (CAPTURE_ARTIFACT_POLICY, STAGED_ARTIFACT_POLICY),
          'Automatic bond discovery requires the v4 native-capture or v5 staged artifact policy')
    _need(type(automatic_plane_support) is bool and not (automatic_plane_support and plane_support is not None),
          'Require a boolean automatic plane choice separate from supplied support')
    repair.compact_evidence_fields(compact_evidence)
    _artifact_fields(artifact_policy)
    root = _root(output)
    if root.exists(): raise FileExistsError(root)
    selected = read_acquisition_sources(source_selection); codes = selected['report']['components']
    _need(isinstance(components,(list,tuple)) and len(components) == len(codes), 'Incomplete component declarations')
    trees = {'sources':_root(source_selection)}; originals = {Path(model):_read(model)}
    files = {'model.pdb':originals[Path(model)]}; sites = {}; directories = set()
    _need(model_context is None or registered_preparation is None, 'Select one preparation context owner')
    registered_ref = None
    effective_context = model_context
    if registered_preparation is not None:
        from .cif_registered_preparation_input import capture_registered_backbone, ROLE
        if isinstance(registered_preparation, dict):
            _check_registered_chemistry(registered_preparation.get('report'), any(
                isinstance(item, dict) and item.get('phosphorothioate_reaction') is not None for item in components))
        capture = capture_registered_backbone(model,codes,registered_preparation)
        _need(all(path not in originals or originals[path] == raw
                  for path,raw in capture['originals'].items()), 'Registered preparation model changed')
        files.update(capture['files']); originals.update(capture['originals']); directories.add(ROLE)
        registered_ref, effective_context = capture['reference'], capture['view']
    support_config = _source_plane_support_snapshot(
        {code:row['source'] for code,row in selected['sources'].items()},plane_support)[0]
    bond_config=_source_bond_target_choices(
        {code:row['source'] for code,row in selected['sources'].items()},bond_targets)
    if support_config is not None:
        trees.update({'plane-support/'+code:_root(row['request_directory']) for code,row in plane_support.items()})
    compiler_refs = {}; reader_phils = []
    _need(reader_control_policy is None or (literal_na_inputs is not None and explicit_na_policy is None),
          'Reader-control handoff requires typed literal provenance')
    for kind,value in _compiler_references(literal_na_inputs,explicit_na_policy).items():
        folder = _COMPILER_INPUTS[kind]
        trees[folder] = _root(value)
        compiled = _compiler_input(kind,trees[folder],selected['sources'], reader_control_policy=reader_control_policy)
        reader_phils = compiled.get('interpretation_control_phils', [])
        compiler_refs[kind] = dict(anchor=ANCHOR,path='inputs/'+folder,policy_id=compiled['report']['policy_id'])
    role = control_fields(reader_phils, reader_control_policy, prefix='')
    if role: reject_shadow_controls(supplementary_phils)
    for item in components:
        _need(isinstance(item,dict) and {'code','contexts','generation'} <= item.keys()
            and item.keys() <= {'code','contexts','generation','retained_snapshot','terminal_resource',
                                'phosphate_atom_policy','furanose_reaction','phosphorothioate_reaction'},
            'Unexpected component declaration')
        code = item['code']; _need(code in codes and code not in sites, 'Duplicate or unselected component')
        generation = item['generation']; retained = item.get('retained_snapshot'); resource = item.get('terminal_resource')
        if retained is not None: trees[f'retained/{code}'] = _root(retained)
        relative = None
        if resource is not None:
            resource = Path(resource); relative = f'resources/{code}/{resource.name}'
            data = _terminal(resource,consumer); files.update({f'resources/{code}/'+n:b for n,b in data.items()})
            originals.update({resource.parent/n:b for n,b in data.items()})
        sites[code] = dict(contexts=item['contexts'],generation=dict(options=generation_dictionary_options(generation),
            binding=acquisition._generation_binding(generation)),retained=None if retained is None else f'retained/{code}',
            terminal_resource=relative,phosphate_atom_policy=item.get('phosphate_atom_policy'),
            **_freeze_furanose(item,files,originals), **_freeze_phosphorothioate(item,files,originals))
    controls = _json(_bytes(dict(sites=sites,consumer=consumer,expected_links=expected_links,native_context=native_context,
        supplementary_phils=[f'phils/{i:03}.phil' for i in range(len(supplementary_phils))])))
    controls.update(role)
    for i,p in enumerate(reader_phils):
        originals[Path(p)] = _read(p); files[f'reader_controls/{i:03}.phil'] = originals[Path(p)]
    limits = dict(native_timeout_seconds=native_timeout_seconds,component_timeout_seconds=component_timeout_seconds,
        attribution_timeout_seconds=attribution_timeout_seconds,derivative_timeout_seconds=derivative_timeout_seconds,
        total_timeout_seconds=total_timeout_seconds)
    for i,p in enumerate(supplementary_phils): originals[Path(p)] = _read(p); files[f'phils/{i:03}.phil'] = originals[Path(p)]
    construction_ref = None
    if construction_inputs is not None:
        source_root = _root(construction_inputs)
        bound = _construction_input(source_root,model,selected['sources'],effective_context)
        files.update({'construction/'+n:b for n,b in bound['files'].items()})
        originals.update({source_root/n:b for n,b in bound['files'].items()})
        directories.update(str(p) for n in bound['files'] for p in (Path('construction')/n).parents if str(p) != '.')
        construction_ref = dict(anchor=ANCHOR,path='inputs/construction',policy_id=bound['report']['policy_id'])
    captured = {}
    for name,p in trees.items():
        _need(not p.is_relative_to(root) and not root.is_relative_to(p), 'Complete request overlaps input tree')
        captured[name] = _capture(p); tree,dirs = captured[name]
        files.update({name+'/'+n:b for n,b in tree.items()}); directories.update([name,*[name+'/'+n for n in dirs]])
    _need(all(not p.resolve().is_relative_to(root) for p in originals), 'Complete request overlaps input file')
    def unchanged():
        _need(all(_capture(p) == captured[name] for name,p in trees.items())
              and all(_read(p) == b for p,b in originals.items()), 'Complete request source changed while freezing')
        _need(_source_bond_target_choices(
            {code:row['source'] for code,row in selected['sources'].items()},bond_targets)==bond_config,
            'Complete bond target choices changed while freezing')
    if restraint_context is not None:
        validate_restraint_context(model, supplementary_phils, restraint_context, require_scoped_names=True)
    unchanged(); root.mkdir(parents=True,exist_ok=False); _sync_directory(root.parent)
    _freeze(root/'inputs',files,sorted(directories))
    config = _configuration(root/'inputs',controls,limits,max_attempts,qualify_no_repair=qualify_no_repair,optional_failure_policy=optional_failure_policy,model_context=model_context,registered_backbone=registered_ref,registered_execution_policy=registered_execution_policy,restraint_context=restraint_context,continuation_options=continuation_options,construction_inputs=construction_ref,artifact_policy=artifact_policy,compact_evidence=compact_evidence,plane_support=support_config,automatic_plane_support=automatic_plane_support,bond_targets=bond_config,automatic_bond_targets=automatic_bond_targets,automatic_connected_order=automatic_connected_order,**compiler_refs); unchanged()
    r = write_record(root/'request.json',dict(schema_version=1,policy_id=POLICY_ID,request_id=str(uuid.uuid4()),
        created_utc=now(),inputs=dict(anchor=ANCHOR,path='inputs'),configuration=config))
    _request(root)
    return r


def _intent(attempt, number, request):
    r = read_record(attempt/'attempt.json')
    _need(set(r) == {'request_sha256','number','attempt_id','coordinator','created_utc','record_sha256'}
        and r['request_sha256'] == request['record_sha256'] and type(r['number']) is int and r['number'] == number
        and _uuid(r['attempt_id']) and _valid_identity(r['coordinator']), 'Invalid outer attempt intent')
    return r


def _owned_identity(parent, coordinator, intent):
    _need(parent == _attempt_identity(intent)
        and all(coordinator.get(k) == intent['coordinator'].get(k) for k in ('pid','pgid','host','boot_id','start_marker')),
        'Child belongs to another outer attempt or coordinator')


def _owned(child, intent):
    r = child['intent']; _owned_identity(r.get('parent_attempt'),r['coordinator'],intent)


def _continuation_child(attempt, intent, config, repaired):
    work = path_in(attempt,'continuation')
    if not work.exists(): return dict(state='NOT_CREATED',activity=False),None
    state = inspect_runtime_continuation_processes(work); header = state.get('header')
    if header is None:
        # A reserved directory without its header cannot prove no worker launched.
        return dict(state='UNKNOWN',activity=None),None
    _owned_identity(header.get('attempt_owner'),header['coordinator'],intent)
    _need(repaired['state'] == 'STOPPED' and repaired['finished']['outcome'] == 'RETURNED',
          'Continuation requires the completed selected repair child')
    execution = attempt/'repair/attempts/attempt-0001/execution'
    _need(_json(_read(execution/'repair_execution.json'))['status'] == 'QUALIFIED_DIAGNOSTIC_RUNTIME'
          and _tree(work/'inputs/runtime') == _tree(execution/'runtime'),
          'Continuation did not freeze the exact selected repair result')
    params = _continuation_parameters(config)
    expected = continuation._configuration(dict(native=params['native_timeout_seconds'],
        readyset=params['readyset_timeout_seconds'],total=params['total_timeout_seconds']),params['restore_serialization'],
        artifact_policy=params['artifact_policy'],nonbonded_policy=params['nonbonded_policy'],
        compact_evidence=params.get('compact_evidence',False),
        **continuation.custom_request_policy_fields(params.get('explicit_request_policy')))
    _need(_same(_json(_read(work/'inputs/configuration.json')),expected), 'Continuation limits differ from frozen outer intent')
    for phase,evidence in state['phases'].items():
        if 'job' in evidence:
            limit = params['readyset_timeout_seconds' if phase == 'readyset' else 'native_timeout_seconds']
            _need(evidence['job']['timeout_seconds'] <= limit, 'Continuation worker exceeded frozen limit')
    return state,dict(header=header['record_sha256'],finished=state.get('finished',{}).get('record_sha256'))


def _binding(request, child):
    return dict(request_sha256=request['record_sha256'],number=child['number'],attempt_sha256=child['intent']['record_sha256'],
        attempt_id=child['intent']['attempt_id'],finished_sha256=child.get('finished',{}).get('record_sha256'))


def _plane_plan(attempt):
    """Screen exact acquired source dictionaries, before any site-specific edits."""
    prepared = read_acquired_dictionary_bundle(attempt/'preparation')
    plan = {}
    for code in prepared['report']['selected_attempts']:
        audit = audit_snapshot_trigonal_planes(attempt/'preparation/bundle/components'/code/'snapshot', code)
        plan[code] = dict(source_sha256=audit['source_sha256'],dictionary_sha256=audit['dictionary_sha256'],
            coverage_policy=audit['policy_id'],coverage_status=audit['status'],missing_centres=audit['missing_explicit_planes'])
        if 'qualified_representation' in audit:
            plan[code]['qualified_representation'] = audit['qualified_representation']
    return plan


def _plane_children(attempt, intent, config):
    folder = attempt/'plane-generations'; states = {}; bindings = {}
    if not (attempt/'preparation/acquisition_preparation.json').exists():
        _need(not folder.exists(), 'Plane generation has no completed source preparation')
        return states,bindings
    plan = _plane_plan(attempt); needed = {c for c,p in plan.items() if p['missing_centres']}
    if folder.exists(): _members(folder,set(),needed)
    for code in sorted(needed):
        state = inspect_source_generation_request(folder/code); name = 'plane/'+code
        if state['state'] != 'RECORDED':
            states[name] = dict(state='NOT_CREATED' if state['state']=='NOT_RECORDED' else 'UNKNOWN',
                                activity=False if state['state']=='NOT_RECORDED' else None)
            bindings[name] = None; continue
        request = state['request']; g = request['configuration']
        c = config['components'][code]; r = c['dictionary_request']; b = c['generation_binding']
        _need(g['component']==code and g['source']==dict(sha256=r['source_sha256'],size=r['source_size'])
            and g['max_attempts']==1 and g['recipe']==dict(expected_dialect=r['recipe']['expected_dialect'],
                single_block_steps=r['recipe']['single_block_steps'],timeout_seconds=b['timeout_seconds'],
                bond_representation_policy=r['recipe'].get('bond_representation_policy'),multiple_planes=True,
                **({'source_input_policy':r['recipe']['source_input_policy']} if 'source_input_policy' in r['recipe'] else {}))
            and g['generator']['phenix_version']==r['generator']['version']
            and all(g['generator'][k]==r['generator'][k] for k in ('api_sources','prior_sources'))
            and {k:v['path'] for k,v in g['generator']['dispatchers'].items()}==b['dispatchers']
            and len(state['attempts'])<=1, 'Plane child differs from frozen source/recipe/allowance')
        if state['attempts']:
            child = state['attempts'][0]
            if 'intent' in child:
                _owned(child,intent); bindings[name] = _binding(request,child)
            else: bindings[name] = None
            states[name] = child
        else:
            states[name] = dict(state='NOT_CREATED',activity=False); bindings[name] = None
    return states,bindings


def _plane_outcomes(root, attempt, config):
    """Recompute decisions from exact owned evidence; never use an exception as a verdict."""
    sources = read_acquisition_sources(root/'inputs/sources')['sources']
    declarations = {}; outcomes = {}
    for code,screen in _plane_plan(attempt).items():
        row = dict(screen,status='NO_GENERATION_NEEDED')
        if screen['missing_centres']:
            request = attempt/'plane-generations'/code
            receipt = _json(_read(request/'attempts/attempt-0001/generation/source_candidate_receipt.json'))
            usable = receipt.get('status')=='CANDIDATE_REVIEW' and receipt.get('execution',{}).get('status')=='COMPLETED'
            proof = (read_owned_plane_support if usable else inspect_owned_plane_generation_failure)(sources[code]['source'],code,request,1)
            row.update(status='OWNED_SUPPORT_READY' if usable else 'KNOWN_GENERATION_FAILURE',proof=proof,
                request=dict(anchor='attempt_directory',path='plane-generations/'+code),attempt_number=1)
            if usable: declarations[code] = dict(request_directory=request,attempt_number=1)
            else:
                _need(config.get('qualify_no_repair') is True and config.get('optional_failure_policy')==repair.FALLBACK_POLICY_ID,
                      'Optional plane failure requires independent qualification and explicit fallback policy')
        outcomes[code] = row
    support = _source_plane_support_snapshot({c:r['source'] for c,r in sources.items()},declarations or None)[0]
    return declarations or None,support,dict(policy_id=PLANE_GENERATION_POLICY,components=outcomes)


def _children(root, attempt, intent, config, closed=None):
    states = {}; bindings = {}; identity = _attempt_identity(intent)
    for code, expected in config['components'].items():
        state = acquisition.inspect_acquisition_request(root/'acquisitions'/code)
        child = None; unknown = state['state'] not in {'NOT_RECORDED','RECORDED'}
        if state['state'] == 'RECORDED':
            _need(_same(state['request']['configuration'],expected), 'Component request differs from frozen outer intent')
            rows = [r for r in state['attempts'] if r.get('intent',{}).get('parent_attempt') == identity]
            _need(len(rows) <= 1, 'Multiple component children under one outer attempt')
            child = rows[0] if rows else None
            unknown = any('intent' not in r for r in state['attempts'])
        if child is not None:
            _owned(child,intent); states[code] = child; bindings[code] = _binding(state['request'],child)
        else:
            absent = not unknown or (closed is not None and closed.get(code) is None)
            states[code] = dict(state='NOT_CREATED' if absent else 'UNKNOWN',activity=False if absent else None)
            bindings[code] = None
        if order_recovery.eligible(config, code):
            secondary = order_recovery.inspect(root, code, intent['number'], expected, child)
            if secondary is not None:
                recovered_request, recovered = secondary
                key = 'order/' + code
                states[key] = recovered
                bindings[key] = None
                if 'intent' in recovered:
                    _owned(recovered, intent)
                    bindings[key] = _binding(recovered_request, recovered)
    if 'plane_generation_policy' in config:
        plane_states,plane_bindings = _plane_children(attempt,intent,config)
        states.update(plane_states); bindings.update(plane_bindings)
    state = repair.inspect_prepared_repair_request(attempt/'repair')
    if state['state'] == 'RECORDED':
        support = _plane_outcomes(root,attempt,config)[1] if 'plane_generation_policy' in config else config.get('plane_support')
        expected = repair._configuration(_tree(attempt/'preparation/bundle'),_repair_limits(config),1,qualify_no_repair=config.get('qualify_no_repair',False),optional_failure_policy=config.get('optional_failure_policy'),compact_evidence=config.get('compact_evidence',False),plane_support=support,bond_targets=config.get('bond_targets'),automatic_bond_targets='bond_discovery_policy' in config)
        _need(_same(state['request']['configuration'],expected) and len(state['attempts']) <= 1,
              'Prepared repair differs from enclosing input or limits')
        if state['attempts']:
            child = state['attempts'][0]
            if 'intent' in child:
                _owned(child,intent); bindings['repair'] = _binding(state['request'],child)
            else: bindings['repair'] = None
            states['repair'] = child
        else: states['repair'] = dict(state='NOT_CREATED',activity=False); bindings['repair'] = None
    else:
        states['repair'] = dict(state='NOT_CREATED' if state['state'] == 'NOT_RECORDED' else 'UNKNOWN',activity=False if state['state'] == 'NOT_RECORDED' else None)
        bindings['repair'] = None
    if 'continuation' in config:
        states['continuation'],bindings['continuation'] = _continuation_child(attempt,intent,config,states['repair'])
    return states,bindings


def _repair_limits(config):
    return {k:v for k,v in config['limits'].items() if k != 'component_timeout_seconds'}


def _attempt_files(attempt, *, with_continuation=False, artifact_policy=None):
    _artifact_fields(artifact_policy)
    if artifact_policy == STAGED_ARTIFACT_POLICY:
        from .cif_complete_staged_archive import view_inventory
        prefixes = _artifact_partitions(artifact_policy, with_continuation)
        inventory = view_inventory(attempt, prefixes)
        if inventory is None:
            inventory = staged_artifacts.working_inventory(attempt, prefixes)
        inventory['files'].pop('finished.json', None)
        return inventory
    if artifact_policy is not None:
        prefixes = _artifact_partitions(artifact_policy, with_continuation)
        files=frozen_tree._bounded_inventory(attempt,max_files=frozen_tree.MAX_FILES,
            max_bytes=frozen_tree.MAX_BYTES,partition_prefixes=prefixes)
        dirs=sorted(p.relative_to(attempt).as_posix() for p in attempt.rglob('*') if p.is_dir())
    elif with_continuation:
        # Preserve both bounded evidence trees. Do not enlarge either child's
        # artifact contract merely because the outer owner inventories them.
        files = frozen_tree._bounded_inventory(attempt,max_files=2*frozen_tree.MAX_FILES,max_bytes=2*frozen_tree.MAX_BYTES)
        dirs = sorted(p.relative_to(attempt).as_posix() for p in attempt.rglob('*') if p.is_dir())
        for nested in (False,True):
            rows = [data for name,data in files.items() if name.startswith('continuation/') == nested]
            _need(len(rows) <= frozen_tree.MAX_FILES and sum(r['size'] for r in rows) <= frozen_tree.MAX_BYTES,
                  'Complete-request evidence partition exceeds frozen bounds')
    else:
        files = frozen_tree._bounded_inventory(attempt,max_files=frozen_tree.MAX_FILES,max_bytes=frozen_tree.MAX_BYTES)
        dirs = sorted(p.relative_to(attempt).as_posix() for p in attempt.rglob('*') if p.is_dir())
    files.pop('finished.json',None)
    return dict(files=files,directories=dirs)


def _outer_provenance_fields(config):
    # Compiler and construction evidence belong to the outer request. Child
    # preparation consumes the exact model/PHIL already joined by _configuration.
    return {name:config[name] for name in (*_COMPILER_INPUTS,'construction_inputs','registered_execution_policy') if name in config}


def _result(root, attempt, intent, config, children, bindings):
    report = read_record(attempt/'result.json'); elapsed = report.get('elapsed_seconds')
    _need(type(elapsed) in (int,float) and math.isfinite(elapsed) and 0 <= elapsed < config['limits']['total_timeout_seconds'],
          'Invalid complete request elapsed allowance')
    chosen_bindings, recovered = order_recovery.selection(config['components'], children, bindings)
    prepared = read_acquired_dictionary_bundle(attempt/'preparation'); controls = config['controls']
    selection = {code:binding['number'] for code,binding in chosen_bindings.items()}
    pc = read_record(attempt/'preparation/preparation_intent.json')['controls']
    sites = {code:dict(attempt_number=selection[code],contexts=site['contexts'],phosphate_atom_policy=site['phosphate_atom_policy'],
        terminal_resource=None if site['terminal_resource'] is None else 'inputs/'+site['terminal_resource'],
        **{name:site[name] for name in ('furanose_reaction','phosphorothioate_reaction') if name in site})
        for code,site in controls['sites'].items()}
    expected = dict(components=sorted(selection),sites=sites,consumer=controls['consumer'],expected_links=controls['expected_links'],
        native_context=controls['native_context'],supplementary_phils=['inputs/'+n for n in controls['supplementary_phils']])
    if 'interpretation_controls' in controls:
        role = controls['interpretation_controls']
        expected['interpretation_controls'] = dict(policy_id=role['policy_id'], phils=['inputs/'+n for n in role['phils']])
    _need(_same(pc,expected), 'Prepared controls differ from complete frozen intent')
    outer_only = ('retained/',) + (('registered_backbone/',) if 'registered_execution_policy' in config else ()) + (('plane-support/',) if 'plane_support' in config else ()) + (('construction/',) if 'construction_inputs' in config else ()) + tuple(folder+'/' for name,folder in _COMPILER_INPUTS.items() if name in config)
    for name,data in _tree(root/'inputs').items():
        if not name.startswith(outer_only):
            _need(_read(attempt/'preparation/inputs'/name) == data, 'Prepared input differs from frozen outer intent')
    for code,chosen in prepared['report']['selected_attempts'].items():
        bound = chosen_bindings[code]
        _need(all(chosen[k] == bound[k] for k in ('request_sha256','attempt_sha256','attempt_id'))
            and chosen['attempt_number'] == bound['number'], 'Preparation selected another component attempt')
    execution = _json(_read(attempt/'repair/attempts/attempt-0001/execution/repair_execution.json'))
    _need(execution.get('status') in _OUTCOMES, 'Unsupported prepared-repair outcome')
    runtime = None
    if execution['status'] == 'QUALIFIED_DIAGNOSTIC_RUNTIME':
        runtime = resolve_runtime_bundle(attempt/'repair/attempts/attempt-0001/execution/runtime')
        _need(('evidence_storage' in runtime['manifest']) == config.get('compact_evidence',False),
              'Selected repair storage differs from frozen outer intent')
    registered_review = (review_execution_runtime(root,config,runtime)
                         if 'registered_execution_policy' in config else None)
    continued = None; continuation_fields = {}
    if 'continuation' in config:
        child = children['continuation']
        if runtime is None:
            _need(child['state'] == 'NOT_CREATED', 'Unusable repair must not start continuation')
        else:
            _need(child['state'] == 'STOPPED' and child['finished']['outcome'] == 'RETURNED',
                  'Qualified repair lacks its completed continuation')
            continued = continuation.read_runtime_continuation(attempt/'continuation')
            runtime = continued['runtime']
        continuation_fields = dict(continuation=None if continued is None else dict(anchor='attempt_directory',path='continuation'))
    expected = dict(schema_version=1,policy_id=POLICY_ID,attempt_sha256=intent['record_sha256'],selected_attempts=selection,
        preparation=dict(anchor='attempt_directory',path='preparation'),repair=dict(anchor='attempt_directory',path='repair'),
        status=execution['status'],automatic_adoption=False,elapsed_seconds=elapsed,**continuation_fields,**_outer_provenance_fields(config),
        **({'source_order_recoveries':recovered} if recovered else {}),
        **(dict(plane_generation=_plane_outcomes(root,attempt,config)[2]) if 'plane_generation_policy' in config else {}))
    _need(_same({k:v for k,v in report.items() if k != 'record_sha256'},expected), 'Complete request result claims differ')
    return dict(result=report,preparation=prepared,execution=execution,runtime=runtime,
        **({'registered_runtime_review':registered_review} if 'registered_execution_policy' in config else {}),
        **{name:_read_owned_compiler(name, root/'inputs', controls) for name in _COMPILER_INPUTS if name in config},
        **({'construction_inputs':read_postmr_construction(root/'inputs/construction')} if 'construction_inputs' in config else {}),
        **({'continuation':continued} if 'continuation' in config else {}))


def _attempt_state(root, attempt, number, request, result_sink=None):
    _members(attempt,{'attempt.json','result.json','finished.json'},
             {'preparation','repair'} | ({'continuation'} if 'continuation' in request['configuration'] else set())
             | ({'plane-generations'} if 'plane_generation_policy' in request['configuration'] else set()))
    if not (attempt/'attempt.json').exists():
        _need(not any(attempt.iterdir()), 'Outer output has no intent')
        return dict(number=number,state='UNKNOWN',activity=None)
    intent = _intent(attempt,number,request)
    finished = read_record(attempt/'finished.json') if (attempt/'finished.json').exists() else None
    caller = coordinator_alive(intent['coordinator']) if finished is None else None
    children,bindings = _children(root,attempt,intent,request['configuration'],None if finished is None else finished.get('children'))
    result = dict(number=number,intent=intent,children=children)
    if finished is not None:
        _need(set(finished) == {'attempt_sha256','outcome','error_type','stopped_verified','finished_utc','children','artifacts','record_sha256'}
            and finished['attempt_sha256'] == intent['record_sha256'] and finished['outcome'] in {'RETURNED','RAISED'}
            and finished['stopped_verified'] is True and _same(finished['children'],bindings)
            and _same(finished['artifacts'],_attempt_files(attempt,**_artifact_options(request['configuration'])))
            and all(r['state'] in {'STOPPED','NOT_CREATED'} for r in children.values()), 'Outer completion does not bind stopped children/files')
        if finished['outcome'] == 'RETURNED':
            value = _result(root,attempt,intent,request['configuration'],children,bindings)
            if result_sink is not None: result_sink.append(value)
        return dict(result,state='STOPPED',activity=False,finished=finished)
    safe = caller is False and all(r['state'] in _STOPPED for r in children.values())
    live = caller is True or any(r.get('activity') is True for r in children.values())
    return dict(result,state='STOPPED_UNFINISHED' if safe else 'LIVE' if live else 'UNKNOWN',activity=False if safe else True if live else None)


@numerical_replay_scope()
def _inspect_dictionary_request(directory, *, selected_attempt=None, result_sink=None, result_sinks=None):
    """Shared read-only validation with bounded pure numerical reuse for this read."""
    root = _root(directory)
    result = dict(schema_version=1,policy_id=POLICY_ID,state='NOT_RECORDED',availability='BLOCKED',attempts=[],retry_authorized=False)
    if not root.exists(): return result
    _members(root,{'request.json','request.lock'},{'inputs','acquisitions','attempts','retention'})
    from .cif_attempt_retention import validate_retention_layout, attempt_read_view, public_result
    validate_retention_layout(root)
    if not (root/'request.json').exists(): return dict(result,state='UNKNOWN')
    request = _request(root); config = request['configuration']; rows = []
    if (root/'attempts').exists():
        for number,p in enumerate(sorted((root/'attempts').iterdir()),1):
            _need(p.is_dir() and not p.is_symlink() and p.name == f'attempt-{number:04d}', 'Outer attempts must be consecutive immutable directories')
            sink=(result_sinks or {}).get(number, result_sink if number == selected_attempt else None)
            values=[] if sink is not None else None
            with attempt_read_view(root,p,number,request) as view:
                row=_attempt_state(root,view,number,request,values)
                rows.append(public_result(row,view,p) if view!=p else row)
                if sink is not None:
                    sink.extend(public_result(v,view,p) if view!=p else v for v in values)
    _need(len(rows) <= config['max_attempts'], 'Outer attempt allowance exceeded')
    unknown = False
    if (root/'acquisitions').exists():
        allowed = set(config['components'])
        for code in config['components']:
            if order_recovery.eligible(config, code):
                allowed.update(order_recovery.directory_name(code, r['number']) for r in rows if 'intent' in r)
        _members(root/'acquisitions',set(),allowed)
    owners = {_bytes(_attempt_identity(r['intent'])):r['intent'] for r in rows if 'intent' in r}
    for code,expected in config['components'].items():
        state = acquisition.inspect_acquisition_request(root/'acquisitions'/code)
        if state['state'] == 'RECORDED':
            _need(_same(state['request']['configuration'],expected), 'Operational component request changed')
            # Shared generation can be unresolved outside the numbered child
            # rows. Preserve the component owner's full conservative verdict.
            if state['availability'] == 'BLOCKED': unknown = True
            for child in state['attempts']:
                if 'intent' not in child: unknown = True; continue
                key = _bytes(child['intent'].get('parent_attempt'))
                _need(key in owners, 'Component child has no recorded enclosing owner'); _owned(child,owners[key])
        elif state['state'] != 'NOT_RECORDED': unknown = True
    if 'registered_backbone' in config and 'registered_execution_policy' not in config:
        _need(not rows and not any((root/'acquisitions').glob('*')),
              'Registered preparation intake cannot own execution children yet')
        return dict(result, state='RECORDED', request=request,
                    blocked_reason='Registered preparation native/result consumer is not qualified')
    safe = not unknown and all(r['state'] in {'STOPPED','STOPPED_UNFINISHED'} for r in rows)
    return dict(result,state='RECORDED',request=request,attempts=rows,
        availability='BLOCKED' if not safe else 'EXHAUSTED' if len(rows) == config['max_attempts'] else 'AVAILABLE')


def inspect_dictionary_request(directory):
    """Read advisory state without locks, signals, writes or retry authority."""
    return _inspect_dictionary_request(directory)


@numerical_replay_scope()
def _seal(root, attempt, intent, request, outcome, error=None, remaining=None):
    children,bindings = _children(root,attempt,intent,request['configuration'])
    if any(r['state'] not in {'STOPPED','NOT_CREATED'} for r in children.values()):
        raise CampaignProcessError('Complete request has unresolved child ownership')
    if outcome == 'RETURNED': _result(root,attempt,intent,request['configuration'],children,bindings)
    composed = 'continuation' in request['configuration']
    artifacts = _attempt_files(attempt,**_artifact_options(request['configuration']))
    # Scientific readback and inventory can be expensive; include them in the
    # final cooperative deadline check, leaving only atomic publication after it.
    completion = dict(attempt_sha256=intent['record_sha256'],outcome=outcome,error_type=error,
        stopped_verified=True,finished_utc=now(),children=bindings,artifacts=artifacts)
    # write_record adds one 64-character digest and a final newline. Reserve
    # that complete record too, so successful publication stays readable.
    completion_size = serialized_record_size(completion)
    policy = request['configuration'].get('artifact_policy')
    prefixes = (_artifact_partitions(policy, composed) if policy is not None
                else (('continuation/',) if composed else ()))
    partition = {n:r for n,r in artifacts['files'].items() if not n.startswith(prefixes)}
    _need(len(partition)+1 <= frozen_tree.MAX_FILES
          and completion_size <= frozen_tree.MAX_FILE_BYTES
          and sum(r['size'] for r in partition.values())+completion_size <= frozen_tree.MAX_BYTES,
          'Outer completion exceeds frozen artifact bounds')
    if policy == STAGED_ARTIFACT_POLICY:
        bounds = staged_artifacts.AttemptBounds(prefixes)
        for name, ref in artifacts['files'].items():
            bounds.charge(name, ref['size'])
        bounds.charge('finished.json', completion_size)
    if remaining is not None: remaining()
    write_record(attempt/'finished.json',completion)


def read_dictionary_request_result(directory, attempt_number):
    """Read one exact result through the same bounded history validation."""
    return read_dictionary_request_results(directory, [attempt_number])[attempt_number]


@numerical_replay_scope()
def read_dictionary_request_results(directory, attempt_numbers):
    """Read named exact results in one history replay, without a persistent cache.

    All completed historical attempts still validate. Retain only the explicitly
    requested results, in caller order, and recheck each selected owner/inventory.
    This lets one registry bind several preparation choices without replaying its
    whole chemistry history once per checkpoint. Identical pure numerical checks
    share only this call's bounded scope; all artifact/owner checks still execute.
    """
    _need(isinstance(attempt_numbers, (list, tuple)) and attempt_numbers
          and all(type(n) is int and n >= 1 for n in attempt_numbers)
          and len(attempt_numbers) == len(set(attempt_numbers)),
          'Require distinct exact positive outer attempt numbers')
    root = _root(directory)
    attempts = {n:root/'attempts'/f'attempt-{n:04d}' for n in attempt_numbers}
    paths = [root/'request.json', *(p/'finished.json' for p in attempts.values())]
    records = {p:_read(p) for p in paths if p.is_file()}
    values = {n:[] for n in attempt_numbers}
    state = _inspect_dictionary_request(root, result_sinks=values)
    for number, attempt in attempts.items():
        _need(number <= len(state['attempts']), 'Require an exact outer attempt number')
        row = state['attempts'][number-1]
        _need(row['state'] == 'STOPPED' and row['finished']['outcome'] == 'RETURNED' and len(values[number]) == 1,
              'Outer attempt did not return successfully')
        from .cif_attempt_retention import attempt_read_view
        with attempt_read_view(root,attempt,number,state['request']) as view:
            children, bindings = _children(root,view,row['intent'],state['request']['configuration'],row['finished']['children'])
            _need(_same(bindings,row['finished']['children'])
                  and all(r['state'] in {'STOPPED','NOT_CREATED'} for r in children.values())
                  and _same(_attempt_files(view,**_artifact_options(state['request']['configuration'])),row['finished']['artifacts']),
                  'Complete request changed during exact result read')
    _need(_same(_request(root),state['request']) and all(_read(p) == data for p,data in records.items()),
          'Complete request changed during exact result read')
    return {number:rows[0] for number,rows in values.items()}


def execute_dictionary_request_attempt(directory, phenix, store_root, *, generation, after_attempt=None):
    """Execute one explicit fresh attempt from frozen intent; never retry in place.

    generation maps each code to its explicit runtime SDK/environment settings.
    These must reproduce frozen recipe/pins/relative dispatchers. All callers for
    a logical request must share its directory; the cache is an explicit binding.
    Optional after_attempt binds an explicit continuation to the exact previous
    attempt count under the same lock, before any fresh attempt is reserved.
    """
    _need(after_attempt is None or (type(after_attempt) is int and after_attempt >= 0),
          'Require an exact nonnegative previous attempt number')
    started = monotonic(); root = _root(directory); store = _root(store_root); sdk = _root(phenix.root)
    _need(not store.is_relative_to(root) and not root.is_relative_to(store)
          and not root.is_relative_to(sdk) and not sdk.is_relative_to(root), 'Complete request overlaps cache or SDK')
    request = _request(root); config = request['configuration']; controls = config['controls']; limits = config['limits']
    _need('registered_backbone' not in config or 'registered_execution_policy' in config,
          'Registered preparation execution requires its explicit native/result consumer; intake only')
    if 'restraint_context' in config:
        validate_restraint_context(root/'inputs/model.pdb',
            [root/'inputs'/name for name in controls['supplementary_phils']],
            config['restraint_context'], require_scoped_names=True)
    generation = deepcopy(generation)
    _need(isinstance(generation,dict) and set(generation) == set(config['components']), 'Require every runtime generation binding')
    def remaining():
        value = limits['total_timeout_seconds'] - (monotonic()-started)
        if value <= 0: raise TimeoutError('Complete dictionary request allowance exhausted; preserve partial output')
        return value
    for code,g in generation.items():
        installed = _root(g['installation_root'])
        _need(not root.is_relative_to(installed) and not installed.is_relative_to(root), 'Complete request overlaps generator')
        _need(_same(dict(options=generation_dictionary_options(g),binding=acquisition._generation_binding(g)),controls['sites'][code]['generation']),
              'Runtime generation identity differs from frozen request')
    _need(verify_current_consumer(phenix,phenix.executables['phenix.ready_set'],controls['consumer']), 'Complete request consumer differs')
    remaining()
    with exclusive_lock(root/'request.lock'):
        state = inspect_dictionary_request(root)
        _need(state['request']['record_sha256'] == request['record_sha256'], 'Complete request changed before reservation')
        _need(after_attempt is None or len(state['attempts']) == after_attempt,
              'Recorded attempt count changed; inspect the exact attempts before continuing')
        if state['availability'] != 'AVAILABLE': raise CampaignProcessError('Complete request is '+state['availability'])
        remaining(); number = len(state['attempts'])+1
        attempt = root/'attempts'/f'attempt-{number:04d}'; attempt.mkdir(parents=True,exist_ok=False)
        _sync_directory(attempt.parent); _sync_directory(root)
        intent = write_record(attempt/'attempt.json',dict(request_sha256=request['record_sha256'],number=number,
            attempt_id=str(uuid.uuid4()),coordinator=current_process_identity(),created_utc=now()))
        parent = _attempt_identity(intent)
        try:
            selected = read_acquisition_sources(root/'inputs/sources'); components = []; recoveries = {}
            for code in config['components']:
                remaining(); site = controls['sites'][code]; choice = selected['sources'][code]
                directory = root/'acquisitions'/code
                options = dict(source_authority=choice['source_authority'],consumer=controls['consumer'],
                    generation=generation[code],phenix=phenix,
                    retained_snapshot=None if site['retained'] is None else root/'inputs'/site['retained'],
                    native_timeout_seconds=limits['native_timeout_seconds'],total_timeout_seconds=limits['component_timeout_seconds'],
                    max_attempts=config['max_attempts'],_parent_attempt_identity=parent,_remaining_seconds=remaining)
                if order_recovery.eligible(config, code):
                    directory, child, prior = order_recovery.acquire(choice['source'], code, store, directory, number, options)
                    if prior is not None:
                        recoveries[code] = prior
                else:
                    child = acquisition.acquire_dictionary_attempt(choice['source'], code, store, directory, **options)
                components.append(dict(code=code,request_directory=directory,attempt_number=child['attempt_number'],
                    contexts=site['contexts'],phosphate_atom_policy=site['phosphate_atom_policy'],
                    **_furanose_inputs(root/'inputs',site), **_phosphorothioate_inputs(root/'inputs',site),
                    **({'terminal_resource':root/'inputs'/site['terminal_resource']} if site['terminal_resource'] is not None else {})))
            remaining()
            prepare_acquired_dictionary_bundle(root/'inputs/sources',components,root/'inputs/model.pdb',attempt/'preparation',
                consumer=controls['consumer'],expected_links=controls['expected_links'],native_context=controls['native_context'],
                supplementary_phils=[root/'inputs'/n for n in controls['supplementary_phils']],
                **control_kwargs(root/'inputs', controls, prefix=''))
            remaining()
            plane_fields = {}; support_declarations = repair._support_declarations(root/'inputs/plane-support',config.get('plane_support'))
            if 'plane_generation_policy' in config:
                for code,screen in _plane_plan(attempt).items():
                    if not screen['missing_centres']: continue
                    remaining()
                    generate_source_candidate_attempt(source=selected['sources'][code]['source'],code=code,
                        request_directory=attempt/'plane-generations'/code,
                        **{**generation[code],'multiple_planes':True,'max_attempts':1},
                        _parent_attempt_identity=parent,_remaining_seconds=remaining)
                plane_children,_ = _plane_children(attempt,intent,config)
                _need(all(c['state']=='STOPPED' and c['finished']['outcome']=='RETURNED' for c in plane_children.values()),
                      'Plane support generation has an unfinished child')
                support_declarations,_,outcomes = _plane_outcomes(root,attempt,config)
                plane_fields = dict(plane_generation=outcomes)
            child = repair.execute_prepared_dictionary_repair_attempt(attempt/'preparation/bundle',phenix,attempt/'repair',
                **_repair_limits(config),max_attempts=1,_parent_attempt_identity=parent,_remaining_seconds=remaining,
                **({'qualify_no_repair':True} if config.get('qualify_no_repair',False) else {}),
                **repair.failure_policy_fields(config.get('optional_failure_policy')),
                **repair.compact_evidence_fields(config.get('compact_evidence',False)),
                **({'plane_support':support_declarations} if support_declarations is not None else {}),
                **({'bond_targets':config['bond_targets']['choices']} if 'bond_targets' in config else {}),
                **({'automatic_bond_targets':True} if 'bond_discovery_policy' in config else {}))
            continuation_fields = {}
            if 'continuation' in config:
                qualified = child['execution']['status'] == 'QUALIFIED_DIAGNOSTIC_RUNTIME'
                if qualified:
                    remaining()
                    continuation.execute_runtime_continuation(attempt/'repair/attempts/attempt-0001/execution/runtime',
                        phenix,attempt/'continuation',**_continuation_parameters(config),
                        _attempt_identity=parent,_remaining_seconds=remaining)
                continuation_fields = dict(continuation=dict(anchor='attempt_directory',path='continuation') if qualified else None)
            _need(_same(_request(root),request), 'Frozen complete intent changed during execution')
            remaining(); elapsed = monotonic()-started
            result = write_record(attempt/'result.json',dict(schema_version=1,policy_id=POLICY_ID,attempt_sha256=intent['record_sha256'],
                selected_attempts={c['code']:c['attempt_number'] for c in components},preparation=dict(anchor='attempt_directory',path='preparation'),
                repair=dict(anchor='attempt_directory',path='repair'),status=child['execution']['status'],automatic_adoption=False,elapsed_seconds=elapsed,
                **continuation_fields,**_outer_provenance_fields(config),**plane_fields,
                **({'source_order_recoveries':recoveries} if recoveries else {})))
            # Sealing owns the complete child/result validation and final deadline.
            # Repeating that same validation here consumes the frozen allowance.
            remaining(); _seal(root,attempt,intent,request,'RETURNED',remaining=remaining)
        except BaseException as exc:
            try: _seal(root,attempt,intent,request,'RAISED',type(exc).__name__)
            except Exception as error:
                add_failure_note(exc, 'Outer completion could not be sealed', error)
            raise
        return dict(request_id=request['request_id'],attempt_id=intent['attempt_id'],attempt_number=number,result=result)
