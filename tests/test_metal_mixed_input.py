"""Bind declared metal inputs to existing numerical owners without execution."""
from copy import deepcopy
from hashlib import sha256
import importlib
import json
from unittest.mock import patch

import pytest

from .test_metal_native_input import case_input
from nasolve.campaign_records import read_record
from nasolve.checkpoints import _file_reference, CheckpointError
from nasolve.refinement_parameter_scope import make_scope


def setup(tmp_path, monkeypatch):
    pytest.importorskip('iotbx', reason='Explicit native Phenix library required')
    from iotbx import pdb
    from nasolve.refinement_parameter_native import capture_atoms
    case,_=case_input(tmp_path,monkeypatch)
    m=importlib.import_module('nasolve.metal_mixed_input')
    monkeypatch.setattr(m,'_phosphate_inputs',lambda *a:dict(inspections=[],bond_phil='',
        sources={},status='CONTROLLED_REGISTERED_OWNER',image_forces_applied=False))
    case.held=_file_reference(case.run/'AutoRefine/Checkpoints'/case.node/'input.json',case.run)
    held=read_record(case.run/case.held['relative_path'])
    manifest=json.loads((case.hypothesis/'manifest.json').read_bytes())
    model=case.run/manifest['files']['model']['relative_path'];raw=model.read_bytes()
    xs=pdb.input(source_info='synthetic metal construction',lines=raw.decode().splitlines()).xray_structure_simple()
    atoms=capture_atoms(xs);metal=len(atoms)-1
    scope=make_scope(source_model_sha256=sha256(raw).hexdigest(),initial_atoms=atoms,
                     xyz_indices=list(range(len(atoms))),adp_groups=[[i] for i in range(metal)])
    policy=case.run/'mixed-policy.phil'
    policy.write_text('''data_manager {
 miller_array {
  file = "original-data"
  labels { name = "F,SIGF" }
  labels { name = "FreeR_flag" }
 }
 miller_array {
  file = "original-phases"
  labels { name = "HLA,HLB,HLC,HLD" }
 }
 fmodel.xray_data {
  r_free_flags.test_flag_value = 0
  force_anomalous_flag_to_be_equal_to = False
  outliers_rejection = False
 }
}
refinement {
 main {
  target = mlhl
  use_experimental_phases = True
  nproc = 1
 }
 group_anomalous.find_automatically = False
 refine.anomalous_scatterers.group {
  selection = all
  f_prime = 0
  f_double_prime = 0
  refine = None
 }
}
''')
    case.policy=policy;case.metal=metal
    case.request=dict(schema_version=1,policy_id=m.POLICY_ID,checkpoint_id=case.node,
        held_input=case.held,native_receipt=_file_reference(case.native,case.run),supplementary_phils=[],
        scope=scope,policy=dict(source=_file_reference(policy,case.run),bindings=[
            dict(historical_file='original-data',source_reference=held['parent']['observations']),
            dict(historical_file='original-phases',source_reference=held['experiment']['phase_reference'])]),
        runtime=dict(cell_roundoff_ulps=0,witness_native_normalization=False))
    case.request_path=case.run/'metal-mixed-request.json'
    return case,m


def save(case):
    case.request_path.write_text(json.dumps(case.request,allow_nan=False))
    return _file_reference(case.request_path,case.run)


def bind(case,m):
    return m.bind_metal_mixed_input(case.run,request_reference=save(case))


def snapshot(case):
    return {str(p.relative_to(case.run)):p.read_bytes() for p in case.run.rglob('*') if p.is_file()}


def test_binds_constructed_model_and_original_diffraction_without_execution(tmp_path,monkeypatch):
    case,m=setup(tmp_path,monkeypatch);reference=save(case);before=snapshot(case)
    with patch('subprocess.Popen',side_effect=AssertionError('No native job')):
        bound=m.bind_metal_mixed_input(case.run,request_reference=reference)
        value=bound.receipt();guard=bound.guard()
    assert value['status']=='METAL_MIXED_INPUTS_BOUND_NOT_EXECUTED'
    assert value['checkpoint_id']==case.node and value['ordinary_parent_id']=='postmr'
    assert value['observations']==value['phases']==3 and value['free_count']==1
    assert value['protected_metal_B_indices']==[case.metal]
    assert value['image_forces_applied'] is False and value['ordinary_refinement_admission'] is False
    assert guard.summary()['metal_input_binding']==value
    value['ordinary_parent_id']='tampered';assert bound.receipt()['ordinary_parent_id']=='postmr'
    assert snapshot(case)==before


@pytest.mark.parametrize('defect',['metal_B','fixed_metal_xyz','wrong_source','real_space','atomic_identity'])
def test_scope_must_match_and_keep_metal_B_protected(tmp_path,monkeypatch,defect):
    case,m=setup(tmp_path,monkeypatch);scope=case.request['scope']
    if defect=='metal_B':scope['adp_groups'].append([case.metal])
    if defect=='fixed_metal_xyz':scope['xyz_indices'].remove(case.metal)
    if defect=='wrong_source':scope['source_model_sha256']='0'*64
    if defect=='real_space':scope['real_space']=True
    if defect=='atomic_identity':scope['initial_atoms'][0]['label']='different source atom'
    with pytest.raises(ValueError):bind(case,m)


@pytest.mark.parametrize('old,new',[
    ('target = mlhl','target = ml'),
    ('use_experimental_phases = True','use_experimental_phases = False'),
    ('test_flag_value = 0','test_flag_value = 1'),
    ('nproc = 1','nproc = 2')])
def test_policy_preserves_original_experiment(tmp_path,monkeypatch,old,new):
    case,m=setup(tmp_path,monkeypatch)
    case.policy.write_text(case.policy.read_text().replace(old,new))
    case.request['policy']['source']=_file_reference(case.policy,case.run)
    with pytest.raises(ValueError):bind(case,m)


def test_same_bytes_at_another_phase_path_do_not_establish_identity(tmp_path,monkeypatch):
    case,m=setup(tmp_path,monkeypatch);other=case.run/'other-phase.mtz'
    other.write_bytes((case.run/'external/phases.mtz').read_bytes())
    case.request['policy']['bindings'][1]['source_reference']=_file_reference(other,case.run)
    with pytest.raises(ValueError,match='binding'):bind(case,m)


def test_changed_inputs_after_binding_refuse_before_hooks(tmp_path,monkeypatch):
    case,m=setup(tmp_path,monkeypatch);bound=bind(case,m)
    for path in (case.policy,case.request_path,case.run/'external/phases.mtz',case.native):
        raw=path.read_bytes();path.write_bytes(raw+b'changed')
        try:
            with patch('nasolve.refinement_mixed_runtime._native_bindings',side_effect=AssertionError('No hooks')):
                with pytest.raises((ValueError,CheckpointError)):bound.guard()
        finally:path.write_bytes(raw)


def test_explicit_input_and_receipt_identities_are_required(tmp_path,monkeypatch):
    case,m=setup(tmp_path,monkeypatch)
    other=case.run/'other-input.json';other.write_bytes((case.run/case.held['relative_path']).read_bytes())
    case.request['held_input']=_file_reference(other,case.run)
    with pytest.raises(ValueError,match='held input'):bind(case,m)


def test_relocated_binding_uses_only_declared_anchors(tmp_path,monkeypatch):
    case,m=setup(tmp_path/'original',monkeypatch);reference=save(case)
    original=tmp_path/'original';moved=tmp_path/'moved';original.rename(moved)
    case.run=moved/'dataset/AutoMR/run_001';case.native=case.run/'native-receipt.json'
    assert not original.exists()
    bound=m.bind_metal_mixed_input(case.run,request_reference=reference)
    assert bound.receipt()['ordinary_parent_id']=='postmr'
    assert str(moved).encode() in bound.policy
