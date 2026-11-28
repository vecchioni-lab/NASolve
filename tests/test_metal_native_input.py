"""Metal construction authority stays separate from native backbone evidence.

The existing real hypothesis/source-array/registry readers are used. The whole
registered/native review is controlled at its owner boundary; genuine retained
capture checks cover that boundary separately without a new native execution.
"""
from hashlib import sha256
import importlib
from pathlib import Path

import pytest

from nasolve import checkpoints
from .test_metal_checkpoint import setup, module, publish


def case_input(tmp_path,monkeypatch):
    case=setup(tmp_path,monkeypatch);held=module(monkeypatch);case.node=publish(held,case).checkpoint_id
    m=importlib.import_module('nasolve.metal_native_input')
    receipt_hash=sha256(case.native.read_bytes()).hexdigest()
    def registered(run,parent,hypothesis,model,receipt,supplements):
        assert parent['id']=='postmr' and model==case.run/'Metal/hypothesis_001/model.pdb'
        return dict(status='CONSTRUCTED_NATIVE_INPUTS_VERIFIED',
            native_input_role='verified metal construction',
            native_candidate=dict(candidate_model_sha256=hypothesis['files']['model']['sha256'],
                                  native_receipt_sha256=receipt_hash),
            scientific_acceptance=False,image_forces_applied=False)
    monkeypatch.setattr(m,'_registered_native_review',registered)
    return case,m


def review(m,case,**kwargs):
    return m.review_metal_native_input(case.run,checkpoint=case.node,
        native_receipt=kwargs.get('native_receipt',case.native),supplementary_phils=[])


def test_retains_distinct_parent_construction_and_native_roles_without_writes(tmp_path,monkeypatch):
    case,m=case_input(tmp_path,monkeypatch)
    before={str(p):p.read_bytes() for p in case.run.rglob('*') if p.is_file()}
    value=review(m,case)
    assert value['status']=='METAL_NATIVE_INPUTS_VERIFIED_FOR_REVIEW'
    assert value['native_input_role']=='verified metal construction'
    assert value['ordinary_parent']['id']=='postmr' and value['checkpoint']==case.node
    assert value['execution_ready'] is False and value['ordinary_refinement_admission'] is False
    assert value['refinement']=='NOT_RUN' and value['scientific_acceptance']=='NOT_ASSESSED'
    assert value['hypothesis']['relative_path'].endswith('hypothesis_001/manifest.json')
    assert before=={str(p):p.read_bytes() for p in case.run.rglob('*') if p.is_file()}


@pytest.mark.parametrize('defect',['extra_atom','moved_DNA','source','native_receipt'])
def test_changed_construction_or_substituted_sources_refuse(tmp_path,monkeypatch,defect):
    case,m=case_input(tmp_path,monkeypatch)
    if defect=='native_receipt':
        wrong=case.run/'substituted-native.json';wrong.write_text('{"another_capture":true}')
        with pytest.raises(ValueError,match='native evidence'):
            review(m,case,native_receipt=wrong)
        return
    model=case.run/'Metal/hypothesis_001/model.pdb'
    if defect=='source':
        target=case.run/'model.pdb';target.write_bytes(target.read_bytes()+b'changed')
    elif defect=='extra_atom':
        atom=next(line for line in model.read_bytes().splitlines(keepends=True) if line[:6] in (b'ATOM  ',b'HETATM'))
        atom=atom[:6]+b'90001'+atom[11:22]+b'9999'+atom[26:]
        model.write_bytes(model.read_bytes()+atom)
    else:
        lines=model.read_text().splitlines(keepends=True)
        i=next(i for i,line in enumerate(lines) if line[:6] in ('ATOM  ','HETATM') and line[76:78].strip()!='HG')
        line=lines[i];lines[i]=line[:30]+f'{float(line[30:38])+.1:8.3f}'+line[38:]
        model.write_text(''.join(lines))
    with pytest.raises((ValueError,checkpoints.CheckpointError)):
        review(m,case)


def test_native_evidence_cannot_describe_another_candidate(tmp_path,monkeypatch):
    case,m=case_input(tmp_path,monkeypatch);original=m._registered_native_review
    def wrong(*args):
        value=original(*args);value['native_candidate']['candidate_model_sha256']='0'*64;return value
    monkeypatch.setattr(m,'_registered_native_review',wrong)
    with pytest.raises(ValueError,match='native evidence'):
        review(m,case)


def test_late_phase_change_after_native_read_refuses(tmp_path,monkeypatch):
    case,m=case_input(tmp_path,monkeypatch);original=m._registered_native_review
    def changed(*args):
        value=original(*args);phase=case.run/'external/phases.mtz';phase.write_bytes(phase.read_bytes()+b'changed');return value
    monkeypatch.setattr(m,'_registered_native_review',changed)
    before=checkpoints.registry_path(case.run).read_bytes()
    with pytest.raises((ValueError,checkpoints.CheckpointError)):
        review(m,case)
    assert checkpoints.registry_path(case.run).read_bytes()==before


def test_requires_exact_held_node_instead_of_current_alias(tmp_path,monkeypatch):
    case,m=case_input(tmp_path,monkeypatch)
    with pytest.raises(ValueError,match='held metal'):
        m.review_metal_native_input(case.run,checkpoint='postmr',native_receipt=case.native)
