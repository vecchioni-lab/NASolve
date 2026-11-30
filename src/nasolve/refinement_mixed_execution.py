"""Freeze an opt-in mixed policy in an existing numbered refinement round.

Preparation and reading only: AutoRefine owns round allocation, the process and
checkpoint publication. Historical native policies remain byte-identical.
"""
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path

from .campaign_records import path_in, read_record, write_record
from .refinement_inputs import _directory, _bound_path, prepare_refinement_inputs, validate_refinement_inputs
from .cif_mixed_phase import POLICY_ID

_ENTRY = b'''from pathlib import Path
import sys
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root/'code'))
from _nasolve_refinement.cif_mixed_phase import run_phase
if len(sys.argv) not in (3,4):
    raise ValueError('Require exact mixed phase and request checksum')
run_phase(root, *sys.argv[1:])
'''
_ADDITIONAL = (
    'cif_mixed_phase.py', 'run_context.py', 'refinement_mixed_observation.py',
    'refinement_mixed_runtime.py', 'refinement_mixed_source_guard.py', 'refinement_parameter_scope.py',
    'refinement_parameter_native.py', 'refinement_diffraction_observation.py', 'refinement_diffraction_source.py',
    'refinement_normalization.py', 'refinement_runtime_timing.py', 'refinement_parameter_files.py',
    'refinement_parameter_composition.py', 'refinement_parameter_text.py',
    'metal/recipe.py', 'metal/_xyz_native.py', 'metal/_diffraction_audit.py',
    'data/refinement-mixed-native-profile.json', 'data/refinement-mixed-normalization-native-profile.json',
)


def _need(value, message):
    if not value:
        raise ValueError(message)


def _code():
    from .refinement_parallelity import _code as existing_code, V12_POLICY_ID
    # Reuse the already-qualified compatibility/output/grouped image owners,
    # including their historical transitive helper closure.
    code = existing_code(V12_POLICY_ID)
    package = Path(__file__).parent
    expected = json.loads((package/'data/refinement-mixed-execution-sources.json').read_bytes())
    _need(set(expected) == set(_ADDITIONAL), 'Mixed helper closure differs from its policy')
    for name in _ADDITIONAL:
        raw = (package/name).read_bytes()
        _need(sha256(raw).hexdigest() == expected[name], 'Mixed helper differs from its qualified policy: '+name)
        code['code/_nasolve_refinement/'+name] = raw
    code['entry.py'] = _ENTRY
    code['code/_nasolve_refinement/metal/__init__.py'] = b''
    return code


def prepare_execution(run, *, checkpoint, parent, mixed_request, python_executable, macro_cycles, _bound=None):
    """Freeze the typed metal input in a fresh, already-allocated ordinary round.

    No process or registry mutation occurs here. Cycles are explicitly bounded;
    both phases use the same input/model/policy and existing native writer.
    """
    from .metal_mixed_input import bind_metal_mixed_input
    from .checkpoints import _file_reference
    from .metal_checkpoint import _file
    _need(type(macro_cycles) is int and 1 <= macro_cycles <= 5, 'Require one to five explicit mixed cycles')
    run = Path(run).resolve()
    directory = path_in(run, _directory(checkpoint))
    _need(directory.is_dir(), 'Ordinary owner must allocate the numbered round first')
    bound = _bound if _bound is not None else bind_metal_mixed_input(run, request_reference=mixed_request)
    binding = bound.receipt()
    _need(binding['request'] == mixed_request, 'Mixed input binding belongs to another request')
    bound._recheck()
    _need(parent == binding['checkpoint_id'], 'Mixed round parent differs from its held construction')
    _need(binding['phosphate']['inspections'], 'Mixed policy requires declared crystal-link owners')
    payload = _code()
    sources = binding['sources']
    source_paths = {k:_file(run, sources[k], 'mixed '+k) for k in ('model','observations','phases')}
    execution, adaptation = prepare_refinement_inputs(run, sources['restraints'], checkpoint=checkpoint)
    root = directory/'mixed_runtime'
    root.mkdir()
    for name, raw in payload.items():
        path = path_in(root, name)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as handle:
            handle.write(raw)
    policy = root/'parameters.phil'
    policy.write_bytes(bound.policy)
    bond = root/'crystal-bonds.phil'
    bond.write_text(binding['phosphate']['bond_phil'], encoding='ascii')
    inputs = [source_paths['observations'], source_paths['model'], *execution, bond, source_paths['phases'], policy]
    native = dict(scope=bound._scope.record(), diffraction=bound._diffraction.record(),
        runtime=deepcopy(bound._runtime), inspections=deepcopy(binding['phosphate']['inspections']),
        policy_files=[str(source_paths[k]) for k in ('observations','phases')])
    request = dict(schema_version=1, policy_id=POLICY_ID, checkpoint=checkpoint, parent=parent,
        macro_cycles=macro_cycles, mixed_request=deepcopy(mixed_request), binding=binding,
        native=native, input_adaptation=adaptation,
        inputs=[_file_reference(p,run) for p in inputs],
        code={name:_file_reference(root/name, run) for name in payload})
    bound._recheck()
    write_record(root/'request.json', request)
    reference = _file_reference(root/'request.json', run)
    prefix = [str(python_executable), '-B', str(root/'entry.py')]
    return reference, [*prefix,'preflight',reference['sha256']], None


def read_execution_request(run, reference, *, checkpoint, _registry=None):
    """Replay original input authority; saved data never runs code or Phenix."""
    from .metal_mixed_input import bind_metal_mixed_input
    from .checkpoints import _file_reference
    root = _directory(checkpoint)+'/mixed_runtime'
    _need(reference.get('anchor') == 'run' and reference.get('relative_path') == root+'/request.json',
          'Mixed request belongs to a different numbered round')
    record = read_record(_bound_path(reference, 'mixed execution request', run))
    _need(set(record) == {'schema_version','policy_id','checkpoint','parent','macro_cycles','mixed_request',
        'binding','native','input_adaptation','inputs','code','record_sha256'}
        and type(record['schema_version']) is int and record['schema_version'] == 1 and record['policy_id'] == POLICY_ID
        and record['checkpoint'] == checkpoint and type(record['macro_cycles']) is int
        and 1 <= record['macro_cycles'] <= 5, 'Unsupported mixed execution request')
    code = _code()
    _need(set(record['code']) == set(code), 'Mixed execution helper inventory changed')
    for name, raw in code.items():
        ref = record['code'][name]
        path = path_in(run, root+'/'+name)
        _need(_bound_path(ref, 'mixed execution helper', run) == path and path.read_bytes() == raw,
              'Mixed execution helper changed')
    context = {} if _registry is None else {'_registry':_registry}
    bound = bind_metal_mixed_input(run, request_reference=record['mixed_request'], **context)
    binding = bound.receipt()
    # Path spellings in a literal derivation are historical provenance. Scientific
    # source references, scope, restraints and effective non-file literals remain exact.
    before = deepcopy(record['binding']); after = deepcopy(binding)
    for value in (before, after):
        value.pop('file_derivation'); value.pop('composition')
    _need(before == after and record['parent'] == binding['checkpoint_id'], 'Mixed source binding changed')
    sources = binding['sources']
    if record['input_adaptation'] is not None:
        validate_refinement_inputs(run, sources['restraints'], record['input_adaptation'], checkpoint=checkpoint)
    paths = [_bound_path(ref, 'mixed execution input', run) for ref in record['inputs']]
    _need(len(paths) == len(sources['restraints'])+5, 'Mixed execution input inventory changed')
    _need(record['inputs'][0] == sources['observations'] and record['inputs'][1] == sources['model']
          and record['inputs'][-2] == sources['phases'], 'Mixed execution model or experiment changed')
    from .refinement_inputs import refinement_input_bytes
    from .metal_checkpoint import _file
    for path, source in zip(paths[2:-3], sources['restraints']):
        _need(path.read_bytes() == refinement_input_bytes(_file(run,source,'mixed original restraint').read_bytes()),
              'Mixed execution restraint bytes or order changed')
    _need(paths[-3] == path_in(run,root+'/crystal-bonds.phil')
          and paths[-3].read_text() == binding['phosphate']['bond_phil'], 'Mixed crystal bond input changed')
    _need(paths[-1] == path_in(run,root+'/parameters.phil'), 'Mixed policy belongs to another round')
    native = record['native']
    _need(set(native) == {'scope','diffraction','runtime','inspections','policy_files'}
          and native['scope'] == bound._scope.record() and native['diffraction'] == bound._diffraction.record()
          and native['runtime'] == bound._runtime and native['inspections'] == binding['phosphate']['inspections'],
          'Mixed native scope, diffraction or image construction changed')
    from .refinement_parameter_files import rebind_miller_files
    from .refinement_parameter_composition import compose_parameters
    # Recreate the original literal derivation using its recorded execution
    # spelling, while resolving every scientific source through its anchor.
    original = json.loads(_file(run,record['mixed_request'],'original mixed request').read_bytes())
    original_policy = _file(run,original['policy']['source'],'original mixed policy').read_bytes()
    old_mapping = [dict(row,resolved_file=old,sha256=row['source_reference']['sha256'])
                   for row,old in zip(original['policy']['bindings'],native['policy_files'])]
    rebased, derivation = rebind_miller_files(original_policy,
        expected_policy_sha256=original['policy']['source']['sha256'],bindings=old_mapping)
    old_policy, composition = compose_parameters(rebased,expected_policy_sha256=sha256(rebased).hexdigest(),
                                                scope=bound._scope,source=bound._source)
    _need(record['binding']['file_derivation'] == derivation and record['binding']['composition'] == composition
          and paths[-1].read_bytes() == old_policy, 'Saved mixed literal derivation changed')
    mappings = [dict(historical_file=old, resolved_file=str(path), source_reference=ref,sha256=ref['sha256'])
                for old,path,ref in zip(native['policy_files'], (paths[0],paths[-2]),
                                       (sources['observations'],sources['phases']))]
    policy, _ = rebind_miller_files(paths[-1].read_bytes(), expected_policy_sha256=record['inputs'][-1]['sha256'],
                                  bindings=mappings)
    _need(policy == bound.policy, 'Mixed policy differs from the typed source derivation')
    return record


def _check_image_edges(images, inspections):
    """Include the ordinary native bond plus its seven mapped image terms."""
    edges = images.get('edges',[])
    _need(images.get('bindings_restored') is True and type(images.get('joint_full_gradients')) is int
          and images['joint_full_gradients'] > 0 and len(edges) == len(inspections),
          'Not every crystal phosphate has completed force evidence')
    for edge,row in zip(edges,inspections):
        _need(edge['continuation_id'] == row['registered_continuation']['continuation_id']
              and edge['oxygen_operator_xyz'] == row['o3_image']
              and type(edge['full_gradient_calls']) is int and edge['full_gradient_calls'] > 0
              and edge['families'] == {'bond_simple':1,'angle':4,'dihedral':3}
              and edge['bond'] == {'bonds':1,'second_shell_pairs':4,'remaining_nonbonded':0}
              and all(type(n) is int for key in ('families','bond') for n in edge[key].values()),
              'Crystal phosphate force identity differs')


def _historical_arguments(request, phase, saved):
    """Verify every recorded position through its full declared anchor/path.

    This is lexical provenance validation, never a lookup of historical files.
    Operational reads still resolve and checksum the relocated anchored inputs.
    """
    from .cif_mixed_phase import phase_arguments
    refs = request['inputs']
    _need(isinstance(saved,list) and len(saved) >= len(refs)
          and all(isinstance(a,str) for a in saved), 'Mixed phase arguments are incomplete')
    old_paths = [Path(p) for p in saved[:len(refs)]]
    _need(all(p.is_absolute() and '..' not in p.parts for p in old_paths),
          'Mixed execution paths must be absolute provenance without traversal')
    suffix = Path(_directory(request['checkpoint']))/'mixed_runtime'/(phase+'-inputs')/'parameters.phil'
    old_policy = old_paths[-1]
    _need(old_policy.parts[-len(suffix.parts):] == suffix.parts, 'Mixed policy execution path changed')
    old_run = old_policy.parents[len(suffix.parts)-1]
    roots = {'run':old_run,'dataset':old_run.parent.parent}
    for path, ref in zip(old_paths[:-1], refs[:-1]):
        parts = Path(ref['relative_path']).parts
        _need(parts and path.parts[-len(parts):] == parts, 'Mixed input execution path changed')
        root = path.parents[len(parts)-1]
        anchor = ref['anchor']
        _need(anchor in ('run','dataset','repository'), 'Mixed execution requires explicit anchors')
        if anchor == 'repository' and anchor not in roots:
            _need(old_run.is_relative_to(root), 'Mixed repository provenance does not contain its run')
            roots[anchor] = root
        _need(root == roots[anchor], 'Mixed execution input anchor changed')
    expected = phase_arguments(request,old_paths,old_policy,phase)
    _need(saved == expected, 'Mixed phase options differ from its request')
    return expected,old_run


def validate_phase(run, reference, *, checkpoint, phase, _request=None):
    """Reuse the ordinary output/parallelity reader, then check mixed/image evidence."""
    from .refinement_parallelity import _phase
    from .refinement_parameter_scope import scope_digest
    _need(phase in ('preflight','refine'), 'Unknown mixed execution phase')
    request = read_execution_request(run,reference,checkpoint=checkpoint) if _request is None else _request
    relative = _directory(checkpoint)+'/mixed_runtime'
    root = path_in(run,relative)
    result = json.loads((root/(phase+'-mixed.json')).read_bytes())
    paths = [_bound_path(ref,'mixed phase input',run) for ref in request['inputs']]
    policy = root/(phase+'-inputs')/'parameters.phil'
    saved_arguments, _ = _historical_arguments(request,phase,result.get('arguments'))
    old_paths = saved_arguments[:len(paths)]
    native = _phase(run,relative,phase,request['code'],request,require_complete=True,mixed_arguments=saved_arguments)
    dry = phase == 'preflight'
    guard, returned, images = (result.get(k,{}) for k in ('guard','returned','images'))
    _need(type(result.get('schema_version')) is int and result['schema_version'] == 1
          and result.get('status') == 'COMPLETE' and result.get('policy_id') == POLICY_ID
          and result.get('request_sha256') == reference['sha256'] and result.get('phase') == phase,
          'Mixed phase did not complete for this numbered request')
    _need(all(type(result.get(k)) in (int,float) and math.isfinite(result[k]) and result[k] >= 0
              for k in ('r_work','r_free')), 'Mixed return has invalid refinement statistics')
    _need(guard.get('status') == 'OBSERVED' and guard.get('bindings_restored') is True
          and guard.get('scope_sha256') == request['binding']['scope_sha256']
          and guard.get('diffraction_sha256') == request['binding']['diffraction_sha256']
          and guard.get('dry_run') is dry and guard.get('macro_cycles') == (0 if dry else request['macro_cycles']),
          'Mixed parameter/experiment guard is incomplete')
    _need(returned.get('state') == guard.get('final') and returned.get('callbacks_restored') is True
          and returned.get('exact_returned_driver') is True and returned.get('dry_run') is dry
          and returned.get('macro_cycles') == guard['macro_cycles'], 'Mixed return differs from its completed guard')
    counts = guard.get('counts',{})
    _need(counts.get('initialize') == 1 and all(type(v) is int and v >= 0 for v in counts.values())
          and all((counts.get(k,0) == 0 if dry else counts.get(k,0) > 0)
                  for k in ('xyz','group_B','enabled_stages'))
          and native.get('macro_cycles') == guard['macro_cycles'], 'Mixed optimization coverage differs')
    diffraction = returned.get('diffraction',{})
    _need(diffraction.get('reference_sha256') == request['binding']['diffraction_sha256']
          and diffraction.get('target') == 'mlhl'
          and all(diffraction.get(k) == request['binding'][k] for k in ('observations','phases','free_count')),
          'Mixed return differs from its original experiment')
    expected = request['native']['inspections']
    edges = images.get('edges',[])
    _need(result.get('image_bindings_restored') is True, 'Crystal phosphate hooks were not restored')
    _check_image_edges(images,expected)
    from .refinement_parameter_files import rebind_miller_files
    mappings = [dict(historical_file=old,resolved_file=resolved,source_reference=ref,sha256=ref['sha256'])
                for old,resolved,ref in zip(request['native']['policy_files'],(old_paths[0],old_paths[-2]),
                                           (request['inputs'][0],request['inputs'][-2]))]
    effective,derivation = rebind_miller_files(paths[-1].read_bytes(),
        expected_policy_sha256=request['inputs'][-1]['sha256'],bindings=mappings)
    _need(policy.read_bytes() == effective and result.get('policy_derivation') == derivation,
          'Completed mixed phase policy differs from its input derivation')
    outputs = result.get('outputs')
    _need(isinstance(outputs,dict), 'Missing mixed output declaration')
    if dry:
        _need(not outputs, 'Preflight cannot report a refined model')
    else:
        from .cif_mixed_phase import _admission
        _admission(root,run,reference['sha256'],result.get('preflight_admission_sha256'))
        preflight = json.loads((root/'preflight-mixed.json').read_bytes())
        chemical = lambda rows:[{k:v for k,v in edge.items() if k != 'full_gradient_calls'} for edge in rows]
        _need(chemical(edges) == chemical(preflight['images']['edges']),
              'Refinement crystal chemistry differs from the admitted preflight')
        suffixes = {'model':'.pdb','model_cif':'.cif','map_coefficients':'.mtz','final_geometry':'_final.geo'}
        _need({'model','map_coefficients'}.issubset(outputs) and set(outputs).issubset(suffixes),
              'Missing or unknown mixed output roles')
        for role,ref in outputs.items():
            expected = path_in(run,_directory(checkpoint)+'/refined_001'+suffixes[role])
            _need(_bound_path(ref,'mixed written output',run) == expected,
                  'Mixed written output belongs to another numbered round')
        _need(outputs['model']['sha256'] == native['written_model']['sha256']
              and outputs['model']['size'] == native['written_model']['size'], 'Mixed written model identity differs')
    return request,result,native


def refinement_command(run, reference, *, checkpoint, python_executable, preflight_returncode):
    """Seal complete preflight evidence before the existing process owner launches."""
    from .checkpoints import _file_reference
    _need(type(preflight_returncode) is int and preflight_returncode == 0, 'Mixed preflight process did not succeed')
    request,result,native = validate_phase(run,reference,checkpoint=checkpoint,phase='preflight')
    root = path_in(run,_directory(checkpoint)+'/mixed_runtime')
    files = [root/'preflight-mixed.json',root/'preflight/result.json',root/'preflight-inputs/parameters.phil',
             *(root/'preflight/calls'/name for name in native['usage_observations'])]
    write_record(root/'preflight-admission.json',dict(schema_version=1,policy_id=POLICY_ID,
        status='PREFLIGHT_QUALIFIED',request_sha256=reference['sha256'],preflight_returncode=0,
        files=[_file_reference(p,run) for p in files]))
    admission = _file_reference(root/'preflight-admission.json',run)
    return [str(python_executable),'-B',str(root/'entry.py'),'refine',reference['sha256'],admission['sha256']]
