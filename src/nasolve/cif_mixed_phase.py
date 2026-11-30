"""One source-bound mixed phase, using the existing native/output/force owners.

This helper is copied into a numbered round. It never launches a process,
selects a checkpoint or reads a mutable registry. The outer ordinary owner must
authenticate the construction and original experiment before dispatch.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from .run_context import resolve_artifact_path
from .refinement_parameter_scope import ParameterScope, scope_digest
from .refinement_parameter_files import rebind_miller_files
from .refinement_diffraction_source import read_source_arrays
from .refinement_diffraction_observation import DiffractionReference
from .refinement_mixed_source_guard import SourceMixedGuard
from .refinement_mixed_observation import observe_source_return
from .cif_phosphate_runtime import RegisteredPhosphateRuntime
from .cif_phosphate_restraints import verify_phosphate_bond
from .cif_refinement_runtime import run_compatible_refinement, _save
from .cif_refinement_output import _hierarchy, _digest

POLICY_ID = 'round-local-metal-mixed-execution-v1'


def _need(value, message):
    if not value:
        raise ValueError(message)


def _file(run, ref):
    _need(isinstance(ref, dict) and ref.get('anchor') in ('run','dataset','repository'),
          'Mixed execution requires explicit portable input references')
    path = resolve_artifact_path(ref, run)
    _need(path is not None and type(ref.get('size')) is int and path.stat().st_size == ref['size'],
          'Mixed execution input is absent or changed')
    return path


def _read(root, expected):
    raw = (root/'request.json').read_bytes()
    _need(sha256(raw).hexdigest() == expected, 'Mixed request changed before native execution')
    record = json.loads(raw)
    _need(record['policy_id'] == POLICY_ID and record['schema_version'] == 1,
          'Unsupported mixed native request')
    run = root.parents[2]
    for name, ref in record['code'].items():
        _need(_file(run, ref) == root/name, 'Mixed helper is not in the declared round')
    paths = [_file(run, ref) for ref in record['inputs']]
    _file(run, record['mixed_request'])
    return record, run, paths


def _image_observation(owners, model, dry):
    geometry = model.restraints_manager.geometry
    for owner in owners:
        if dry and owner.full is None:
            owner.attach(model)
        _need(owner.live_terms is not None and geometry in owner.owned,
              'Final native model does not own every registered crystal phosphate')
        owner.owned[geometry].check_proxies(geometry)
    if dry:
        geometry.energies_sites(sites_cart=model.get_xray_structure().sites_cart(), compute_gradients=True)
    count = owners[0].joint_calls[(7,) * len(owners), True]
    _need(count > 0, 'No joint full gradients for the requested crystal phosphates')
    edges = []
    for owner in owners:
        bond = verify_phosphate_bond(model, owner.inspection, owner.live_terms)
        _need(bond == owner.bond, 'Native crystal phosphate bond/exclusion changed')
        edges.append(dict(continuation_id=owner.inspection['registered_continuation']['continuation_id'],
            oxygen_operator_xyz=owner.inspection['o3_image'], bond=bond,
            full_gradient_calls=owner.calls[7, True],
            families=dict(Counter(term['kind'] for term in owner.live_terms)),
            live_sources_sha256=scope_digest(owner.live_terms)))
    return dict(edges=edges, joint_full_gradients=count)


def phase_arguments(request, paths, execution_policy, phase):
    phases = paths[-2]
    result = [*map(str, paths[:-1]), str(execution_policy),
        'experimental_phases.file_name='+str(phases),
        'experimental_phases.labels='+','.join(request['binding']['selectors']['phase_labels']),
        'output.prefix='+('mixed_runtime/preflight/native' if phase == 'preflight' else 'refined'),
        'output.serial=1',
        'refinement.main.number_of_macro_cycles='+str(request['macro_cycles'])]
    if phase == 'preflight':
        result.append('refinement.dry_run=True')
    return result


def _admission(root, run, expected_request, expected_preflight):
    raw = (root/'preflight-admission.json').read_bytes()
    _need(sha256(raw).hexdigest() == expected_preflight, 'Mixed preflight admission changed')
    record = json.loads(raw)
    _need(record['policy_id'] == POLICY_ID and record['request_sha256'] == expected_request
          and record['preflight_returncode'] == 0 and record['status'] == 'PREFLIGHT_QUALIFIED',
          'Mixed refinement needs its completed preflight')
    for ref in record['files']:
        _file(run, ref)
    return record


def _outputs(root, result, runtime):
    """Use the actual final writer's serial and exact observed PDB digest."""
    from .run_context import artifact_reference
    serial = result.ofm.serial - int(result.params.output.write_def_file)
    prefix = Path(result.ofm.prefix).resolve()
    _need(prefix == root.parent/'refined' and serial == 1, 'Unexpected final native output identity')
    _need(_digest(_hierarchy(result.model)) == runtime['written_model']['model_state_sha256'],
          'Returned hierarchy differs from the exact written model observation')
    files = {}
    for role, suffix in (('model','.pdb'),('model_cif','.cif'),('map_coefficients','.mtz'),('final_geometry','_final.geo')):
        path = Path((str(prefix)+'_'+result.ofm.serial_format+suffix) % serial)
        if role in ('model','map_coefficients'):
            _need(path.is_file() and not path.is_symlink(), 'Required native model/map output is absent')
        if path.is_file():
            raw = path.read_bytes()
            files[role] = dict(artifact_reference(path,root.parents[2]), size=len(raw), sha256=sha256(raw).hexdigest())
    _need(files['model']['sha256'] == runtime['written_model']['sha256']
          and files['model']['size'] == runtime['written_model']['size'], 'Written PDB bytes differ from native observation')
    return files


def run_phase(root, phase, expected_sha256, expected_preflight=None):
    """Run exactly the declared phase with source checks before and after hooks."""
    root = Path(root).resolve()
    _need(phase in ('preflight','refine') and root.name == 'mixed_runtime'
          and root.parent == Path.cwd().resolve(), 'Mixed phase must run in its own numbered round')
    request, run, paths = _read(root, expected_sha256)
    dry = phase == 'preflight'
    _need((dry and expected_preflight is None) or (not dry and isinstance(expected_preflight,str)),
          'Refinement requires the exact preflight admission checksum')
    admitted = None if dry else _admission(root,run,expected_sha256,expected_preflight)
    native = request['native']
    scope = ParameterScope(native['scope'], expected_sha256=request['binding']['scope_sha256'])
    diffraction = DiffractionReference(native['diffraction'],
                                      expected_sha256=request['binding']['diffraction_sha256'])
    source = paths[1].read_bytes()
    data, phases = paths[0], paths[-2]
    arrays = read_source_arrays(data_file=data, phase_file=phases, **request['binding']['selectors'])
    policy = paths[-1].read_bytes()
    mappings = [dict(historical_file=old, resolved_file=str(path), source_reference=ref, sha256=ref['sha256'])
                for old, path, ref in zip(native['policy_files'], (data, phases),
                                         (request['inputs'][0], request['inputs'][-2]))]
    rebased, derivation = rebind_miller_files(policy, expected_policy_sha256=request['inputs'][-1]['sha256'],
                                             bindings=mappings)
    phase_input = root/(phase+'-inputs')
    phase_input.mkdir()
    execution_policy = phase_input/'parameters.phil'
    execution_policy.write_bytes(rebased)
    arguments = phase_arguments(request, paths, execution_policy, phase)

    def recheck():
        _need(_read(root, expected_sha256)[0] == request, 'Mixed input declaration changed during execution')
        _need(execution_policy.read_bytes() == rebased, 'Mixed execution policy changed')
        if admitted is not None:
            _need(_admission(root,run,expected_sha256,expected_preflight) == admitted,
                  'Mixed preflight admission changed during refinement')

    guard = SourceMixedGuard(scope, diffraction, source=source, crystal=arrays.crystal,
                            recheck=recheck, **native['runtime'])
    owners = [RegisteredPhosphateRuntime(row, source) for row in native['inspections']]
    RegisteredPhosphateRuntime.check_group(native['inspections'])
    result_path = root/(phase+'-mixed.json')
    _need(not result_path.exists() and not (root/phase).exists(), 'Mixed phase already exists; preserve it')
    record = dict(schema_version=1, policy_id=POLICY_ID, phase=phase, status='RUNNING',
        request_sha256=expected_sha256, arguments=arguments, policy_derivation=derivation,
        scientific_acceptance='NOT_ASSESSED', checkpoint_adoption=False)
    _save(result_path, record)
    try:
        with owners[0].active(*owners[1:]), guard:
            result = run_compatible_refinement(arguments, evidence_directory=root/phase, capture_written_model=True)
            guard.finish(result, dry_run=dry)
            images = _image_observation(owners, result.model, dry)
        returned = observe_source_return(result, guard=guard)
        _need(all(o.restored for o in owners), 'Crystal phosphate hooks did not restore')
        recheck()
        runtime = json.loads((root/phase/'result.json').read_bytes())
        outputs = {} if dry else _outputs(root, result, runtime)
        record.update(status='COMPLETE', returned=returned, images=dict(images, bindings_restored=True),
                      outputs=outputs, preflight_admission_sha256=expected_preflight,
                      r_work=result.fmodels.fmodel_xray().r_work(), r_free=result.fmodels.fmodel_xray().r_free())
        return result
    except BaseException as exc:
        record.update(status='FAILED', error=dict(type=type(exc).__name__, message=str(exc)))
        raise
    finally:
        record.update(guard=guard.summary(), image_bindings_restored=all(o.restored for o in owners))
        _save(result_path, record)
