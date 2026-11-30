"""Ordinary mixed return publication with controlled native phase evidence.

Real metal source/registry/input readers run here. The native phase consumer is
controlled at its boundary; the retained genuine numbered FT run covers it.
"""
from copy import deepcopy
import importlib
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from . import test_refinement_mixed_execution as fixture
from nasolve import checkpoints as cp
from nasolve.campaign_records import read_record,write_record


def completed(tmp_path,monkeypatch):
    case=fixture.setup(tmp_path,monkeypatch)
    case.reference,command,_=fixture.prepare(case)
    request=fixture.read(case,case.reference)
    case.owner=importlib.import_module('nasolve.refinement_mixed_checkpoint')
    from nasolve.cif_mixed_phase import phase_arguments
    root=case.directory/'mixed_runtime'
    model=case.directory/'refined_001.pdb';model.write_bytes((case.run/request['binding']['sources']['model']['relative_path']).read_bytes())
    mtz=case.directory/'refined_001.mtz';mtz.write_bytes(b'controlled native map output')
    outputs={k:cp._file_reference(p,case.run) for k,p in [('model',model),('map_coefficients',mtz)]}
    records={};case.processes={}
    for i,phase in enumerate(('preflight','refine')):
        directory=root/phase;directory.mkdir();(directory/'calls').mkdir()
        policy=root/(phase+'-inputs')/'parameters.phil';policy.parent.mkdir();policy.write_text('controlled derived policy')
        paths=[case.run/r['relative_path'] if r['anchor']=='run' else case.run.parent.parent/r['relative_path'] for r in request['inputs']]
        args=phase_arguments(request,paths,policy,phase)
        result=dict(status='COMPLETE',arguments=args,outputs={} if phase=='preflight' else outputs,
                    r_work=.31,r_free=.34,preflight_admission_sha256='a'*64)
        native=dict(pid=1200+i,usage_observations=[])
        (root/(phase+'-mixed.json')).write_text(json.dumps(result))
        (directory/'result.json').write_text(json.dumps(native))
        record=dict(status='STOPPED',command=[*command[:3],phase,case.reference['sha256'],*(['a'*64] if phase=='refine' else [])],
            cwd=str(case.directory),timeout_seconds=120 if phase=='preflight' else 600,
            start_utc='2026-11-30T10:00:00+00:00',seconds=1.,returncode=0,stopped_verified=True,group_alive_after=False,
            identity=dict(pid=1200+i,pgid=1200+i,host='controlled',boot_id='boot',start_marker='start'),
            process_owner_sha256=case.owner._process_owner_sha256())
        process=case.directory/(phase+'-process.json');process.write_text(json.dumps(record));case.processes[phase]=cp._file_reference(process,case.run)
        records[phase]=(request,result,native)
    (root/'preflight-admission.json').write_text('{"controlled_admission":true}')
    def phase_reader(run,reference,*,checkpoint,phase,_request=None):
        assert reference==case.reference and checkpoint=='refine-001'
        return deepcopy(records[phase])
    monkeypatch.setattr(case.owner,'validate_phase',phase_reader)
    return case


def seal(case):
    return case.owner.finish_execution(case.run,case.reference,checkpoint='refine-001',
        preflight_process=case.processes['preflight'],refinement_process=case.processes['refine'],
        phenix_version='2.2.1-6174')


def test_completed_child_enters_registry_as_review_with_original_experiment(tmp_path,monkeypatch):
    case=completed(tmp_path,monkeypatch);before=cp.read_registry(case.run)[1]
    with patch('subprocess.Popen',side_effect=AssertionError('Saved publication must not rerun Phenix')):
        execution=seal(case)
        node=case.owner.publish_completed_execution(case.run,execution,checkpoint='refine-001',
            expected_registry_sha256=before['record_sha256'])
        _,registry=cp.read_registry(case.run)
    assert node.checkpoint_id=='refine-001' and node.usable and node.status=='REVIEW'
    assert registry['schema_version']==7 and registry['current']==before['current']
    assert registry['checkpoints'][:-1]==before['checkpoints']
    saved=registry['checkpoints'][-1]
    assert saved['parent']==case.node and saved['observations']==before['checkpoints'][-1]['observations']
    assert saved['phases']['source']=='external-declared-autosol'
    assert saved['phases']['labels']==['HLA','HLB','HLC','HLD']
    assert saved['metrics']=={'r_work':.31,'r_free':.34}
    assert saved['scientific_acceptance']=='NOT_ASSESSED'
    assert saved['outputs']['mixed_execution']==execution
    # The old held node has not been promoted, even though its exact child exists.
    assert cp.resolve_checkpoint(registry,case.node)['usable'] is False


@pytest.mark.parametrize('defect',['running','returncode','alive','unverified','wrong_pid','wrong_entry','wrong_cwd','wrong_request','owner'])
def test_process_or_command_mismatch_prevents_sealing(tmp_path,monkeypatch,defect):
    case=completed(tmp_path,monkeypatch);ref=case.processes['refine'];p=case.run/ref['relative_path'];r=json.loads(p.read_bytes())
    if defect=='running':r['status']='RUNNING'
    elif defect=='returncode':r['returncode']=1
    elif defect=='alive':r['group_alive_after']=True
    elif defect=='unverified':r['stopped_verified']=False
    elif defect=='wrong_pid':r['identity']['pid']+=1
    elif defect=='wrong_entry':r['command'][2]='/another/entry.py'
    elif defect=='wrong_cwd':r['cwd']='/another/round_001'
    elif defect=='wrong_request':r['command'][4]='0'*64
    else:r['process_owner_sha256']='0'*64
    p.write_text(json.dumps(r));case.processes['refine']=cp._file_reference(p,case.run)
    with pytest.raises(ValueError):seal(case)
    assert not (case.directory/'mixed_runtime/execution.json').exists()


@pytest.mark.parametrize('defect',['phase','process','model','map','record'])
def test_changed_completed_files_cannot_be_published(tmp_path,monkeypatch,defect):
    case=completed(tmp_path,monkeypatch);execution=seal(case);before=cp.registry_path(case.run).read_bytes()
    path={'phase':case.directory/'mixed_runtime/refine-mixed.json','process':case.run/case.processes['refine']['relative_path'],
          'model':case.directory/'refined_001.pdb','map':case.directory/'refined_001.mtz','record':case.run/execution['relative_path']}[defect]
    path.write_bytes(path.read_bytes()+b'changed')
    with pytest.raises((ValueError,cp.CheckpointError)):
        case.owner.publish_completed_execution(case.run,execution,checkpoint='refine-001',expected_registry_sha256=read_record(cp.registry_path(case.run))['record_sha256'])
    assert cp.registry_path(case.run).read_bytes()==before


def test_newer_registry_choice_is_preserved_with_completed_output(tmp_path,monkeypatch):
    case=completed(tmp_path,monkeypatch);before=cp.read_registry(case.run)[1];execution=seal(case)
    cp.add_checkpoint(case.run,name='Newer choice',parent='postmr')
    with pytest.raises(cp.CheckpointError,match='changed'):
        case.owner.publish_completed_execution(case.run,execution,checkpoint='refine-001',expected_registry_sha256=before['record_sha256'])
    assert (case.run/execution['relative_path']).is_file()
    assert cp.read_registry(case.run)[1]['bookmarks']['Newer choice']=='postmr'


def test_schema7_refuses_old_reader_and_generic_continuation(tmp_path,monkeypatch):
    case=completed(tmp_path,monkeypatch);execution=seal(case);before=cp.read_registry(case.run)[1]
    case.owner.publish_completed_execution(case.run,execution,checkpoint='refine-001',expected_registry_sha256=before['record_sha256'])
    _,registry=cp.read_registry(case.run);node=cp.resolve_checkpoint(registry,'refine-001')
    from nasolve.refinement_parallelity import require_runtime_continuation
    with pytest.raises(ValueError,match='mixed'):
        require_runtime_continuation(registry,node,True,run=case.run,registered_phosphate=True)
    with pytest.raises(cp.CheckpointError,match='mixed'):
        cp.add_checkpoint(case.run,name='Unqualified manual child',parent='refine-001',model=case.directory/'refined_001.pdb')
    with monkeypatch.context() as old:
        old.setattr(cp,'READABLE_SCHEMA_VERSIONS',{1,2,3,4,5,6})
        with pytest.raises(cp.CheckpointError,match='Unsupported checkpoint schema'):cp.read_registry(case.run)
