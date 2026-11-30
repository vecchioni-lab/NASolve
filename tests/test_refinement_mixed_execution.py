"""Numbered mixed-input preparation: no native execution in these controls."""
from copy import deepcopy
from hashlib import sha256
import importlib
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pytest

from . import test_metal_mixed_input as fixture
from nasolve.campaign_records import write_record
from nasolve.checkpoints import _file_reference


def test_mixed_worker_keeps_its_qualified_path_resolver():
    from nasolve.refinement_mixed_execution import _code

    native_sources = _code()
    assert "code/_nasolve_refinement/run_context.py" in native_sources


def setup(tmp_path, monkeypatch):
    case, binding = fixture.setup(tmp_path, monkeypatch)
    monkeypatch.setattr(binding, '_phosphate_inputs', lambda *a:dict(
        status='CONTROLLED_REGISTERED_OWNER', inspections=[{'controlled':'image owner'}],
        bond_phil='# controlled native bond input\n', sources={}, image_forces_applied=False))
    case.reference = fixture.save(case)
    case.directory = case.run/'AutoRefine/round_001'
    case.directory.mkdir()
    case.module = importlib.import_module('nasolve.refinement_mixed_execution')
    return case


def prepare(case, **options):
    return case.module.prepare_execution(case.run, checkpoint='refine-001', parent=case.node,
        mixed_request=case.reference, python_executable=Path(sys.executable),
        macro_cycles=options.get('cycles',1))


def read(case, reference):
    return case.module.read_execution_request(case.run, reference, checkpoint='refine-001')


def test_numbered_request_keeps_parent_experiment_and_exact_frozen_helpers(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch)
    registry=(case.run/'AutoRefine/checkpoints.json').read_bytes()
    with patch('subprocess.Popen',side_effect=AssertionError('Preparation must not launch native work')):
        reference,preflight,refine=prepare(case)
        value=read(case,reference)
    assert (case.run/'AutoRefine/checkpoints.json').read_bytes()==registry
    assert value['checkpoint']=='refine-001' and value['parent']==case.node
    assert value['native']['scope']['adp_groups']==case.request['scope']['adp_groups']
    assert value['binding']['protected_metal_B_indices']==[case.metal]
    assert value['binding']['free_count']==1 and value['binding']['observations']==3
    assert preflight[-2:]==['preflight',reference['sha256']]
    assert refine is None
    assert not (case.directory/'mixed_runtime/preflight').exists()
    with pytest.raises(FileExistsError):prepare(case)


@pytest.mark.parametrize('cycles',[True,0,6,1.5])
def test_unbounded_or_ambiguous_cycles_refuse_before_freezing(tmp_path,monkeypatch,cycles):
    case=setup(tmp_path,monkeypatch)
    with pytest.raises(ValueError,match='cycles'):prepare(case,cycles=cycles)
    assert list(case.directory.iterdir())==[]


def test_wrong_parent_and_unallocated_round_refuse(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch)
    with pytest.raises(ValueError,match='parent'):
        case.module.prepare_execution(case.run,checkpoint='refine-001',parent='postmr',
            mixed_request=case.reference,python_executable=Path(sys.executable),macro_cycles=1)
    case.directory.rmdir()
    with pytest.raises(ValueError,match='allocate'):prepare(case)


@pytest.mark.parametrize('defect',['source','helper','policy','bond','scope','restraint_order','boolean_schema'])
def test_changed_runtime_inputs_cannot_be_received(tmp_path,monkeypatch,defect):
    case=setup(tmp_path,monkeypatch);reference,_,_=prepare(case)
    value=read(case,reference)
    path=case.run/reference['relative_path']
    if defect=='source':
        case.policy.write_bytes(case.policy.read_bytes()+b'changed')
    elif defect in ('helper','policy','bond'):
        relative={'helper':'code/_nasolve_refinement/cif_mixed_phase.py','policy':'parameters.phil',
                  'bond':'crystal-bonds.phil'}[defect]
        target=path.parent/relative;target.write_bytes(target.read_bytes()+b'changed')
    else:
        if defect=='scope':value['native']['scope']['adp_groups'].append([case.metal])
        elif defect=='restraint_order':value['inputs'][2],value['inputs'][3]=value['inputs'][3],value['inputs'][2]
        else:value['schema_version']=True
        value.pop('record_sha256');write_record(path,value,replace=True)
        reference=_file_reference(path,case.run)
    with pytest.raises((ValueError,RuntimeError)):read(case,reference)


def test_relocation_rebinds_policy_from_declared_sources(tmp_path,monkeypatch):
    case=setup(tmp_path/'original',monkeypatch);reference,_,_=prepare(case)
    value=read(case,reference)
    original=tmp_path/'original';moved=tmp_path/'moved';original.rename(moved)
    case.run=moved/'dataset/AutoMR/run_001'
    assert not original.exists()
    after=read(case,reference)
    assert after==value


def test_new_bundle_imports_without_full_metal_or_registry_owners(tmp_path):
    from nasolve.refinement_mixed_execution import _code
    payload=_code()
    for name,raw in payload.items():
        target=tmp_path/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
    code="""
from _nasolve_refinement.cif_mixed_phase import run_phase
from _nasolve_refinement.refinement_mixed_observation import observe_source_return
import sys
assert not any(n.startswith('nasolve') for n in sys.modules)
assert '_nasolve_refinement.metal.fdp' not in sys.modules
assert '_nasolve_refinement.checkpoints' not in sys.modules
"""
    import os
    result=subprocess.run([sys.executable,'-c',code],cwd=tmp_path,
        env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONPATH=str(tmp_path/'code')),
        capture_output=True,text=True,timeout=30)
    assert result.returncode==0,result.stdout+result.stderr


def test_historical_worker_bytes_remain_exact():
    from nasolve.refinement_parallelity import _code,_expected_code,V3_POLICY_ID,V9_POLICY_ID,V10_POLICY_ID,V11_POLICY_ID,V12_POLICY_ID
    for policy in (V3_POLICY_ID,V9_POLICY_ID,V10_POLICY_ID,V11_POLICY_ID,V12_POLICY_ID):
        assert {name:sha256(raw).hexdigest() for name,raw in _code(policy).items()}==_expected_code(policy)


def test_image_force_reader_keeps_the_native_bond_and_all_seven_image_terms():
    from nasolve.refinement_mixed_execution import _check_image_edges
    inspection=dict(registered_continuation={'continuation_id':1},o3_image='-y,x-y,z')
    edge=dict(continuation_id=1,oxygen_operator_xyz='-y,x-y,z',full_gradient_calls=1,
        families={'bond_simple':1,'angle':4,'dihedral':3},
        bond={'bonds':1,'second_shell_pairs':4,'remaining_nonbonded':0})
    images=dict(edges=[edge],bindings_restored=True,joint_full_gradients=1)
    _check_image_edges(images,[inspection])
    for defect in ('bond','dihedral','operator','exclusion','gradient'):
        broken=deepcopy(images);row=broken['edges'][0]
        if defect=='bond':row['families'].pop('bond_simple')
        elif defect=='dihedral':row['families']['dihedral']=2
        elif defect=='operator':row['oxygen_operator_xyz']='x,y,z'
        elif defect=='exclusion':row['bond']['remaining_nonbonded']=1
        else:broken['joint_full_gradients']=0
        with pytest.raises(ValueError):_check_image_edges(broken,[inspection])


def test_historical_command_paths_keep_each_declared_anchor_without_old_files(tmp_path,monkeypatch):
    from nasolve.cif_mixed_phase import phase_arguments
    from nasolve.refinement_mixed_execution import _historical_arguments
    case=setup(tmp_path,monkeypatch);reference,_,_=prepare(case);request=read(case,reference)
    old_run=Path('/absent-repository/dataset/AutoMR/run_001')
    roots={'run':old_run,'dataset':old_run.parent.parent,'repository':old_run.parents[2]}
    paths=[roots[r['anchor']]/r['relative_path'] for r in request['inputs']]
    policy=old_run/'AutoRefine/round_001/mixed_runtime/refine-inputs/parameters.phil'
    args=phase_arguments(request,paths,policy,'refine')
    assert _historical_arguments(request,'refine',args)==(args,old_run)
    for defect in ('model','restraint_order','root','policy','phase','option'):
        bad=list(args)
        if defect=='model':bad[1]=str(old_run/'other.pdb')
        elif defect=='restraint_order':bad[2],bad[3]=bad[3],bad[2]
        elif defect=='root':bad[1]=bad[1].replace('/absent-repository/','/different-repository/')
        elif defect=='policy':bad[len(paths)-1]=str(policy).replace('round_001','round_002')
        elif defect=='phase':bad[len(paths)]='experimental_phases.file_name=another.mtz'
        else:bad[-1]='refinement.main.number_of_macro_cycles=5'
        with pytest.raises(ValueError):_historical_arguments(request,'refine',bad)
