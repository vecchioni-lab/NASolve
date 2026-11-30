"""Receive a completed numbered mixed return through the ordinary registry.

The native worker and process owner remain separate. This module seals their
saved evidence and publishes an unselected REVIEW child, never science approval.
"""
from copy import deepcopy
from datetime import datetime,timezone
from hashlib import sha256
import json
import math
from pathlib import Path

from .campaign_records import path_in,read_record,write_record
from .refinement_inputs import _bound_path,_directory
from .metal_checkpoint import MIXED_CHECKPOINT_SCHEMA as CHECKPOINT_SCHEMA
from .refinement_mixed_execution import (
    POLICY_ID,_need,read_execution_request,validate_phase,_historical_arguments,
)

RECIPE = 'AutoRefine/metal-mixed-v1'
# Exact existing owned-process implementation used to qualify this policy.
PROCESS_OWNER_SHA256 = 'a8f17502b6e029052e6fb0f194464d8c9861d077ddaa3e8c19c043b2ffc14ded'


def _process_owner_sha256():
    from . import campaign_process
    return sha256(Path(campaign_process.__file__).read_bytes()).hexdigest()


def _marked(node):
    return (node.get('recipe') == RECIPE or
            isinstance(node.get('outputs'),dict) and 'mixed_execution' in node['outputs'])


def _check_process(record,request,reference,result,native,phase):
    args,old_run = _historical_arguments(request,phase,result['arguments'])
    root = old_run/_directory(request['checkpoint'])/'mixed_runtime'
    command = record.get('command')
    expected_tail = ['-B',str(root/'entry.py'),phase,reference['sha256']]
    if phase == 'refine':
        expected_tail.append(result['preflight_admission_sha256'])
    _need(isinstance(command,list) and len(command)==len(expected_tail)+1
          and isinstance(command[0],str) and Path(command[0]).is_absolute()
          and command[1:]==expected_tail and record.get('cwd')==str(root.parent),
          'Mixed process command or working directory differs from the qualified phase')
    identity=record.get('identity',{})
    _need(record.get('status')=='STOPPED' and type(record.get('returncode')) is int
          and record['returncode']==0 and record.get('stopped_verified') is True
          and record.get('group_alive_after') is False
          and record.get('process_owner_sha256')==PROCESS_OWNER_SHA256,
          'Mixed phase needs successful stopped-process evidence from its qualified owner')
    _need(type(identity.get('pid')) is int and identity['pid']>0
          and type(identity.get('pgid')) is int and identity['pgid']==identity['pid']==native.get('pid')
          and all(isinstance(identity.get(k),str) and identity[k] for k in ('host','boot_id','start_marker')),
          'Mixed native process differs from its owned child')
    _need(type(record.get('timeout_seconds')) in (int,float) and math.isfinite(record['timeout_seconds'])
          and 0<record['timeout_seconds']<=1800 and type(record.get('seconds')) in (int,float)
          and math.isfinite(record['seconds']) and record['seconds']>=0,
          'Mixed process lacks a finite bounded duration')


def _phase_files(run,checkpoint,phases):
    from .checkpoints import _file_reference
    root=path_in(run,_directory(checkpoint)+'/mixed_runtime')
    files=[root/'preflight-admission.json']
    for phase,(_,result,native) in phases.items():
        files.extend([root/(phase+'-mixed.json'),root/phase/'result.json',
                      root/(phase+'-inputs')/'parameters.phil'])
        files.extend(path_in(root/phase/'calls',name) for name in native['usage_observations'])
        files.extend(_bound_path(ref,'mixed phase output',run) for ref in result['outputs'].values())
    return {p.relative_to(run).as_posix():_file_reference(p,run) for p in files}


def _review(run,reference,checkpoint,processes,registry):
    _need(set(processes)=={'preflight','refine'},'Require both owned mixed process records')
    request=read_execution_request(run,reference,checkpoint=checkpoint,_registry=registry)
    phases={phase:validate_phase(run,reference,checkpoint=checkpoint,phase=phase,_request=request)
            for phase in ('preflight','refine')}
    for phase,(_,result,native) in phases.items():
        process=json.loads(_bound_path(processes[phase],'mixed process closure',run).read_bytes())
        _check_process(process,request,reference,result,native,phase)
    return request,phases,_phase_files(run,checkpoint,phases)


def finish_execution(run,reference,*,checkpoint,preflight_process,refinement_process,phenix_version):
    """Seal successful saved phases; no process, selection or registry mutation.

    Existing numbered runs may be received without repeating their native fit.
    Every source, phase and process proof is independently checked before sealing.
    """
    from . import checkpoints as cp
    run,registry=cp.read_registry(run)
    _need(phenix_version=='2.2.1-6174','Mixed native policy is qualified for Phenix 2.2.1-6174')
    processes=dict(preflight=deepcopy(preflight_process),refine=deepcopy(refinement_process))
    request,phases,files=_review(run,reference,checkpoint,processes,registry)
    final=phases['refine'][1]
    record=dict(schema_version=1,policy_id=POLICY_ID,status='COMPLETE_FOR_REVIEW',
        checkpoint=checkpoint,parent=request['parent'],created_utc=datetime.now(timezone.utc).isoformat(),
        phenix_version=phenix_version,request=deepcopy(reference),processes=processes,files=files,
        outputs=deepcopy(final['outputs']),metrics={k:final[k] for k in ('r_work','r_free')},
        scientific_acceptance='NOT_ASSESSED',automatic_selection=False)
    path=path_in(run,_directory(checkpoint)+'/mixed_runtime/execution.json')
    write_record(path,record)
    return cp._file_reference(path,run)


def read_execution(run,reference,*,checkpoint,_registry=None):
    """Cold replay with explicit run anchors; historical paths are never opened."""
    from . import checkpoints as cp
    if _registry is None:
        run,registry=cp.read_registry(run)
    else:
        run,registry=Path(run).resolve(),_registry
    path=path_in(run,_directory(checkpoint)+'/mixed_runtime/execution.json')
    _need(_bound_path(reference,'mixed execution',run)==path,'Mixed execution belongs to another round')
    record=read_record(path)
    _need(set(record)=={'schema_version','policy_id','status','checkpoint','parent','created_utc','phenix_version',
        'request','processes','files','outputs','metrics','scientific_acceptance','automatic_selection','record_sha256'}
        and type(record['schema_version']) is int and record['schema_version']==1
        and record['policy_id']==POLICY_ID and record['status']=='COMPLETE_FOR_REVIEW'
        and record['checkpoint']==checkpoint and record['phenix_version']=='2.2.1-6174'
        and record['scientific_acceptance']=='NOT_ASSESSED' and record['automatic_selection'] is False,
        'Unsupported or relabelled mixed execution record')
    _need(isinstance(record['files'],dict),'Missing mixed evidence inventory')
    for name,ref in record['files'].items():
        _need(_bound_path(ref,'sealed mixed evidence',run)==path_in(run,name),'Mixed evidence path changed')
    request,phases,files=_review(run,record['request'],checkpoint,record['processes'],registry)
    final=phases['refine'][1]
    _need(files==record['files'] and request['parent']==record['parent']
          and record['outputs']==final['outputs'] and record['metrics']=={k:final[k] for k in ('r_work','r_free')},
          'Mixed completion differs from its exact saved phases or ancestry')
    return record,request


def _payload(record,request,reference):
    sources=request['binding']['sources'];phase=request['binding']['phase_origin']
    outputs=dict(record['outputs'],mixed_execution=deepcopy(reference))
    outputs.pop('model')
    if request['input_adaptation'] is not None:
        outputs['refinement_inputs']=deepcopy(request['input_adaptation'])
    return dict(id=record['checkpoint'],parent=record['parent'],kind='refinement',status='REVIEW',usable=True,
        created_utc=record['created_utc'],recipe=RECIPE,phenix_version=record['phenix_version'],label=None,
        model=deepcopy(record['outputs']['model']),observations=deepcopy(sources['observations']),
        phases=dict(deepcopy(sources['phases']),labels=deepcopy(request['binding']['selectors']['phase_labels']),source=phase),
        restraints=deepcopy(sources['restraints']),metrics=deepcopy(record['metrics']),outputs=outputs,
        scientific_acceptance='NOT_ASSESSED')


def validate_checkpoint(run,node,registry):
    _need(registry['schema_version']==CHECKPOINT_SCHEMA,'Mixed return requires checkpoint registry schema 7')
    outputs=node.get('outputs',{})
    _need(isinstance(outputs,dict) and isinstance(outputs.get('mixed_execution'),dict),
          'A metal construction needs its qualified mixed execution consumer')
    reference=outputs['mixed_execution']
    record,request=read_execution(run,reference,checkpoint=node['id'],_registry=registry)
    _need(node==_payload(record,request,reference),'Mixed checkpoint differs from its verified native return')
    _need(record['parent'] in {p['id'] for p in registry['checkpoints'] if p.get('kind')=='metal-construction'},
          'Mixed execution requires its held metal construction parent')
    return record


def publish_completed_execution(run,reference,*,checkpoint,expected_registry_sha256):
    """Append one reviewed child with the existing guarded ordinary registry owner."""
    from . import checkpoints as cp
    from .metal_checkpoint import validate_metal_checkpoints
    from .cif_postmr_publication import validate_preparation_lineage
    from .refinement_inputs import validate_checkpoint_refinement_inputs
    run,registry=cp.read_registry(run)
    if registry.get('record_sha256')!=expected_registry_sha256:
        raise cp.CheckpointError('Checkpoint registry changed; preserve the completed mixed output and newer choices')
    record,request=read_execution(run,reference,checkpoint=checkpoint,_registry=registry)
    payload=_payload(record,request,reference)
    candidate=dict(registry,schema_version=CHECKPOINT_SCHEMA,checkpoints=[*registry['checkpoints'],payload])
    _need(checkpoint not in {p['id'] for p in registry['checkpoints']},'Mixed checkpoint already exists')
    validate_preparation_lineage(candidate,payload)
    validate_checkpoint_refinement_inputs(run,payload)
    validate_metal_checkpoints(run,candidate)
    registry['schema_version']=CHECKPOINT_SCHEMA
    cp.append_checkpoint(run,registry,payload,select=False)
    return cp.checkpoint_record(payload,run)


def require_mixed_continuation(registry,selected):
    """Refuse an undeclared continuation before ordinary allocation or import."""
    if not any(isinstance(p,dict) and _marked(p) for p in registry.get('checkpoints',[])):
        return
    from .checkpoint_candidate import _lineage
    lineage=set(_lineage(registry,selected))
    _need(not any(p.get('id') in lineage and _marked(p) for p in registry['checkpoints']),
          'This checkpoint retains a protected mixed XYZ/B experiment and crystal links; '
          'its next child requires an explicitly qualified mixed continuation')
