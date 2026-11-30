"""Public mixed dispatch reuses ordinary allocation, process and append owners."""
from copy import deepcopy
import importlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from nasolve import autorefine as ar,checkpoints as cp
from nasolve.campaign_records import read_record,write_record


def setup(tmp_path,monkeypatch,*,returncodes=(0,0)):
    m=importlib.import_module('nasolve.refinement_mixed_autorefine')
    run=tmp_path/'dataset/AutoMR/run_001';(run/'AutoRefine').mkdir(parents=True)
    source=run/'request.json';source.write_text('{"controlled_typed_input":true}')
    reference=cp._file_reference(source,run)
    registry=dict(schema_version=6,record_sha256='b'*64,current='postmr',bookmarks={},checkpoints=[
        dict(id='postmr',parent=None,restraints=[],usable=True),
        dict(id='metal-001',parent='postmr',kind='metal-construction',restraints=[],usable=False)])
    monkeypatch.setattr(cp,'read_registry',lambda p:(run,deepcopy(registry)))
    bound=SimpleNamespace(receipt=lambda:dict(checkpoint_id='metal-001',request=reference),_recheck=lambda:None)
    monkeypatch.setattr(m,'bind_metal_mixed_input',lambda *a,**kw:bound)
    events=[];calls=[]
    def prepare(run,*,checkpoint,parent,mixed_request,python_executable,macro_cycles,_bound):
        assert parent=='metal-001' and _bound is bound and mixed_request==reference
        d=run/'AutoRefine'/('round_'+checkpoint.split('-')[1]);root=d/'mixed_runtime';root.mkdir()
        p=root/'request.json';write_record(p,dict(controlled=True));ref=cp._file_reference(p,run)
        events.append('prepare');return ref,[str(python_executable),'-B',str(root/'entry.py'),'preflight',ref['sha256']],None
    monkeypatch.setattr(m,'prepare_execution',prepare)
    def owned(command,*,log_path,cwd,environment,timeout_seconds,on_process):
        index=len(calls);calls.append(command);events.append(command[3]);log_path.write_text('Controlled native phase\n')
        on_process(dict(pid=1000+index,pgid=1000+index,host='test',boot_id='boot',start_marker='start'))
        return returncodes[index]
    monkeypatch.setattr(m,'run_owned_command',owned);monkeypatch.setattr(m,'_group_alive',lambda p:False)
    def admit(run,ref,**kw):
        events.append('admission')
        pre=read_record(run/'AutoRefine'/('round_'+kw['checkpoint'].split('-')[1])/'mixed-preflight-process.json')
        assert pre['stopped_verified'] and pre['returncode']==0
        return [*calls[0][:3],'refine',ref['sha256'],'a'*64]
    monkeypatch.setattr(m,'refinement_command',admit)
    def seal(run,ref,**kw):
        events.append('seal');d=run/'AutoRefine'/('round_'+kw['checkpoint'].split('-')[1]);root=d/'mixed_runtime'
        for process in (kw['preflight_process'],kw['refinement_process']):assert read_record(run/process['relative_path'])['status']=='STOPPED'
        outputs={}
        for role,name in [('model','refined_001.pdb'),('map_coefficients','refined_001.mtz')]:
            p=d/name;p.write_bytes(b'controlled output');outputs[role]=cp._file_reference(p,run)
        p=root/'execution.json';write_record(p,dict(outputs=outputs,metrics={'r_work':.31,'r_free':.34},parent='metal-001'))
        return cp._file_reference(p,run)
    monkeypatch.setattr(m,'finish_execution',seal)
    def publish(*args,**kw):
        assert kw['expected_registry_sha256']=='b'*64;events.append('publish')
    monkeypatch.setattr(m,'publish_completed_execution',publish)
    monkeypatch.setattr(ar,'_update_run_report',lambda *a:events.append('report'))
    case=SimpleNamespace(module=m,run=run,reference=reference,events=events,calls=calls,registry=registry)
    return case


def execute(case,**changes):
    kw=dict(phenix_version='2.2.1-6174',phenix_python_executable=Path('/explicit/phenix.python'),
        from_checkpoint='metal-001',expected_registry_sha256='b'*64,recipe='AutoRefine/metal-mixed-v1',
        macro_cycles=1,processor_count=1,use_experimental_phases=True,real_space_sites=False,
        adp_mode='group',refine_occupancies=False,anomalous_mode='fixed',refine_coordinates=True,
        auto_select_success=False,correct_native_parallelity=True,
        metal_mixed_request=case.module.MixedRequest(case.reference))
    kw.update(changes)
    return ar.execute_autorefine(case.run,Path('/unused/phenix.refine'),Path('/unused/mtz.dump'),**kw)


def test_public_mixed_dispatch_keeps_owned_order_and_unselected_review(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch)
    with patch('subprocess.run',side_effect=AssertionError('Must use existing owned process API')):
        result=execute(case)
    assert case.events==['prepare','preflight','admission','refine','seal','publish','report']
    assert result.status=='AUTOREFINE_REVIEW' and result.checkpoint_id=='refine-001'
    assert result.parent_checkpoint=='metal-001' and result.selected_as_current is False
    assert result.statistics=={'r_work':.31,'r_free':.34}
    report=read_record(result.report_path)
    assert report['scientific_acceptance']=='NOT_ASSESSED' and report['outputs']['model']['anchor']=='run'
    assert report['checkpoint']==result.checkpoint_id


@pytest.mark.parametrize('change',[
    {'refine_occupancies':True},{'real_space_sites':True},{'use_experimental_phases':False},
    {'anomalous_mode':'refine'},{'adp_mode':'individual'},{'refine_coordinates':False},
    {'auto_select_success':True},{'processor_count':2},{'correct_native_parallelity':False},
    {'extra_restraints':[Path('extra.phil')]},{'counted_protocol':'other'},{'macro_cycles':True},
    {'recipe':'AutoRefine/default'},{'phenix_version':'unknown'},
])
def test_conflicting_recipe_choices_allocate_no_round(tmp_path,monkeypatch,change):
    case=setup(tmp_path,monkeypatch)
    with pytest.raises(ar.AutoRefineError):execute(case,**change)
    assert not case.calls and not list((case.run/'AutoRefine').glob('round_*'))


def test_wrong_parent_or_changed_registry_refuses_before_allocation(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch)
    for change in ({'from_checkpoint':'postmr'},{'expected_registry_sha256':'c'*64}):
        with pytest.raises(ar.AutoRefineError):execute(case,**change)
    assert not case.calls and not list((case.run/'AutoRefine').glob('round_*'))


def test_failed_preflight_preserves_attempt_and_does_not_launch_refine(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch,returncodes=(1,0))
    with pytest.raises(ar.AutoRefineError,match='preflight'):execute(case)
    assert case.events==['prepare','preflight']
    folder=case.run/'AutoRefine/round_001'
    assert read_record(folder/'mixed-preflight-process.json')['stopped_verified'] is True
    assert read_record(folder/'mixed-failure.json')['status']=='FAILED'
    assert (folder/'mixed_runtime/request.json').is_file()


def test_existing_number_is_preserved_and_new_mixed_attempt_uses_next(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch);old=case.run/'AutoRefine/round_001';old.mkdir();(old/'keep').write_bytes(b'previous incomplete attempt')
    result=execute(case)
    assert result.checkpoint_id=='refine-002' and (old/'keep').read_bytes()==b'previous incomplete attempt'
    # Preserve the old generic AutoRefine collision behavior.
    with pytest.raises(ar.AutoRefineError,match='already exists'):ar._allocate_round(case.run,case.registry)


@pytest.mark.parametrize('timeout',[0,-1,True,float('inf'),1801])
def test_unsafe_mixed_deadline_is_rejected(timeout):
    from nasolve.refinement_mixed_autorefine import MixedRequest
    with pytest.raises(ValueError):MixedRequest({},refinement_timeout_seconds=timeout)


def test_unverified_process_closure_never_admits_refinement(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch)
    monkeypatch.setattr(case.module,'_group_alive',lambda p:None)
    with pytest.raises(ar.AutoRefineError,match='stopped process'):execute(case)
    assert case.events==['prepare','preflight']
    proof=read_record(case.run/'AutoRefine/round_001/mixed-preflight-process.json')
    assert proof['group_alive_after'] is None and proof['stopped_verified'] is False


@pytest.mark.parametrize('interrupted',[False,True])
def test_owned_launch_failure_preserves_cleanup_proof_without_admission(tmp_path,monkeypatch,interrupted):
    case=setup(tmp_path,monkeypatch)
    failure=KeyboardInterrupt() if interrupted else RuntimeError('owned timeout')
    failure.stopped_verified=True
    def fail(command,**kw):
        kw['on_process'](dict(pid=123,pgid=123,host='test',boot_id='boot',start_marker='start'))
        raise failure
    monkeypatch.setattr(case.module,'run_owned_command',fail)
    with pytest.raises(KeyboardInterrupt if interrupted else ar.AutoRefineError):execute(case)
    folder=case.run/'AutoRefine/round_001'
    proof=read_record(folder/'mixed-preflight-process.json')
    assert proof['status']=='RAISED' and proof['stopped_verified'] is True
    assert read_record(folder/'mixed-failure.json')['status']==('INTERRUPTED' if interrupted else 'FAILED')
    assert case.events==['prepare']


def test_failed_refine_keeps_both_process_records_and_never_publishes(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch,returncodes=(0,1))
    with pytest.raises(ar.AutoRefineError,match='refine'):execute(case)
    assert case.events==['prepare','preflight','admission','refine']
    folder=case.run/'AutoRefine/round_001'
    assert read_record(folder/'mixed-refine-process.json')['stopped_verified'] is True
    assert not (folder/'mixed_runtime/execution.json').exists()


def test_competing_publication_preserves_completed_output_and_newer_registry(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch)
    def refuse(*a,**kw):raise cp.CheckpointError('Registry changed')
    monkeypatch.setattr(case.module,'publish_completed_execution',refuse)
    with pytest.raises(ar.AutoRefineError,match='Registry changed'):execute(case)
    folder=case.run/'AutoRefine/round_001'
    assert (folder/'mixed_runtime/execution.json').is_file() and (folder/'refined_001.pdb').is_file()
    assert read_record(folder/'mixed-failure.json')['checkpoint_published'] is False
    assert 'report' not in case.events


def test_report_failure_does_not_relabel_published_checkpoint_as_failed_refinement(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch)
    monkeypatch.setattr(ar,'_update_run_report',lambda *a:(_ for _ in ()).throw(OSError('Report unavailable')))
    with pytest.raises(ar.AutoRefineError,match='Report unavailable'):execute(case)
    folder=case.run/'AutoRefine/round_001'
    proof=read_record(folder/'mixed-failure.json')
    assert proof['checkpoint_published'] is True and proof['status']=='REPORT_INCOMPLETE'
    assert read_record(folder/'report.json')['status']=='AUTOREFINE_REVIEW'


@pytest.mark.parametrize('proof',[
    {'status':'RUNNING','stopped_verified':False},
    {'status':'RAISED','stopped_verified':False},
    {'status':'STOPPED','stopped_verified':True,'group_alive_after':None},
])
def test_unresolved_previous_owned_phase_blocks_a_new_attempt(tmp_path,monkeypatch,proof):
    case=setup(tmp_path,monkeypatch)
    old=case.run/'AutoRefine/round_001';old.mkdir()
    write_record(old/'mixed-preflight-process.json',dict(proof,process_owner_sha256=case.module.PROCESS_OWNER_SHA256))
    with pytest.raises(ar.AutoRefineError,match='unresolved'):execute(case)
    assert not case.events and not (case.run/'AutoRefine/round_002').exists()


def test_verified_owned_interruption_allows_a_new_number_without_touching_the_old_proof(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch)
    old=case.run/'AutoRefine/round_001';old.mkdir()
    path=old/'mixed-preflight-process.json'
    write_record(path,dict(status='RAISED',stopped_verified=True,process_owner_sha256=case.module.PROCESS_OWNER_SHA256))
    before=path.read_bytes();result=execute(case)
    assert result.checkpoint_id=='refine-002' and path.read_bytes()==before
