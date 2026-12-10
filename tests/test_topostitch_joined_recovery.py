from dataclasses import FrozenInstanceError, replace
import math
import pytest

from nasolve.topostitch_partitioned_motion import (
    AnchoredJoinRetraction, JoinCorrectedMotion, PartitionedMotion)
from nasolve.topostitch_transport import CoordinateMask, TaperedMotion
from nasolve.topostitch_trial import recover_joined_motion


def example():
    ref=((0.,0.,0.),(0.,1.,0.),(0.,0.,1.),(2.,0.,0.),(5.,5.,5.))
    mask=CoordinateMask(ref,(0,1,2,3),3.)
    body=TaperedMotion(CoordinateMask(ref,(0,1,2),3.),ref[0],(1.,1.,1.,0.,0.),'a'*64)
    motion=PartitionedMotion(mask,(body,),(3,),'a'*64)
    return JoinCorrectedMotion(motion,AnchoredJoinRetraction(ref,(3,),[(3,0,2.)]),replace(mask,max_displacement_angstrom=1.))


def score(points):
    gradient=tuple((0.,2*(p[1]-.5),0.) if i<4 else (0.,0.,0.) for i,p in enumerate(points))
    return dict(submitted_points=points,scored_points=points,
                target=sum((p[1]-.5)**2 for p in points[:4]),gradient=gradient)


def advance(state):
    q=list(state.parameters);q[4]+=.05;q[7]+=.05
    return q


def run(**kwargs):
    settings=dict(motion=example(),propose=advance,evaluate=score,qualify=lambda p:True,
                  initial_parameters=[0.]*9,max_steps=2,max_evaluations=6,timeout_seconds=10.)
    settings.update(kwargs)
    return recover_joined_motion(**settings)


def test_two_steps_score_actual_corrected_points_and_keep_immutable_states():
    result=run()
    assert result.status=='STEP_LIMIT' and result.evaluation_calls==6
    assert len(result.accepted_states)==3 and all(a.accepted for a in result.attempts)
    state=result.last_accepted
    assert state.target<result.accepted_states[0].target
    assert state.points==example().points(state.parameters)
    assert math.dist(state.points[0],state.points[3])==2.
    assert state.points[4]==example().original_mask.reference[4]
    with pytest.raises(FrozenInstanceError):state.target=0.
    with pytest.raises(TypeError):state.points[0][0]=3.
    assert not result.scientific_acceptance and not result.converged


def test_failed_proposal_retains_exact_previous_state():
    def proposal(state):
        if state.parameters[4]>0:raise RuntimeError('Restoration budget exhausted')
        return advance(state)
    result=run(propose=proposal,max_steps=5,max_evaluations=12)
    assert result.status=='FAILED_TRIAL_RETAINED_LAST_ACCEPTED'
    assert result.evaluation_calls==4 and len(result.accepted_states)==2
    assert result.last_accepted is result.accepted_states[-1]
    assert result.last_accepted.parameters==tuple(advance(result.accepted_states[0]))
    assert 'budget exhausted' in result.error


@pytest.mark.parametrize('fault',['stale_points','submitted_points','short_gradient','nan_gradient','nan_target','replay','boolean_target'])
def test_bad_score_cannot_replace_accepted_state(fault):
    calls=[]
    def bad(points):
        calls.append(points);row=score(points)
        if len(calls)>2:
            if fault=='stale_points':row['scored_points']=calls[0]
            if fault=='submitted_points':row['submitted_points']=calls[0]
            if fault=='short_gradient':row['gradient']=row['gradient'][:-1]
            if fault=='nan_gradient':row['gradient']=list(row['gradient']);row['gradient'][0]=(float('nan'),0.,0.)
            if fault=='nan_target':row['target']=float('nan')
            if fault=='boolean_target':row['target']=False
            if fault=='replay' and len(calls)==4:row['target']+=.01
        return row
    result=run(evaluate=bad)
    assert result.status=='FAILED_TRIAL_RETAINED_LAST_ACCEPTED'
    assert result.last_accepted is result.accepted_states[0]
    assert len(result.accepted_states)==1
    assert result.evaluation_calls==(4 if fault=='replay' else 3)


def test_nearby_scored_pose_cannot_reuse_exact_receipt():
    def nearby(points):
        row=score(points);p=list(points);p[0]=(math.nextafter(p[0][0],math.inf),p[0][1],p[0][2]);row['scored_points']=p
        return row
    result=run(evaluate=nearby)
    assert result.last_accepted is None and result.status=='FAILED_INITIAL'
    assert result.evaluation_calls==1


def test_original_limit_rejects_corrected_pose_before_scoring():
    q=[0.]*6+[-.5,math.sqrt(.75),0.]
    result=run(propose=lambda state:q)
    assert result.status=='FAILED_TRIAL_RETAINED_LAST_ACCEPTED'
    assert result.evaluation_calls==2 and 'bound' in result.error


def test_chemical_qualification_before_score():
    calls=[]
    def qualify(points):calls.append(points);return len(calls)==1
    result=run(qualify=qualify)
    assert result.evaluation_calls==2 and len(calls)==2
    assert 'qualification' in result.error


def test_short_budget_preserves_last_accepted_without_half_evaluating_trial():
    result=run(max_evaluations=5)
    assert result.status=='EVALUATION_LIMIT' and result.evaluation_calls==4
    assert len(result.accepted_states)==2


def test_failed_callback_spends_attempt_and_retains_state():
    calls=[]
    def broken(points):
        calls.append(points)
        if len(calls)>2:raise RuntimeError('native failure')
        return score(points)
    result=run(evaluate=broken)
    assert result.evaluation_calls==3 and len(result.accepted_states)==1


def test_actual_step_prediction_ignores_proposer_metadata():
    # The caller supplies only parameters; it cannot claim a different slope.
    result=run(propose=lambda state:[0.]*9)
    assert result.status=='NO_DESCENT' and result.evaluation_calls==2


def test_insufficient_decrease_does_not_accept_trial():
    def flat(points):row=score(points);row['target']=10.;return row
    result=run(evaluate=flat)
    assert result.status=='NO_SUFFICIENT_DECREASE' and result.evaluation_calls==4
    assert len(result.accepted_states)==1
    assert result.attempts[0].candidate is not None and not result.attempts[0].accepted


def test_process_interrupt_propagates():
    def interrupted(state):raise KeyboardInterrupt
    with pytest.raises(KeyboardInterrupt):run(propose=interrupted)


@pytest.mark.parametrize('patch',[dict(max_steps=0),dict(max_steps=True),dict(max_evaluations=1),dict(timeout_seconds=0.),dict(armijo_coefficient=0.),dict(armijo_coefficient=1.),dict(motion=example().motion),dict(propose=None)])
def test_invalid_contract_fails_before_callback(patch):
    with pytest.raises(ValueError):run(**patch)


def test_deadline_after_callback_cannot_accept_late_result(monkeypatch):
    clock=[0.]
    monkeypatch.setattr('nasolve.topostitch_trial.time.monotonic',lambda:clock[0])
    def late(points):clock[0]=11.;return score(points)
    result=run(evaluate=late)
    assert result.status=='TIME_LIMIT' and result.evaluation_calls==1
    assert result.last_accepted is None


def test_tiny_negative_prediction_cannot_accept_unchanged_score():
    def tiny(points):
        row=score(points);row['target']=10.
        row['gradient']=tuple((0.,-1e-300,0.) for p in points)
        return row
    result=run(evaluate=tiny)
    assert result.attempts[0].prediction<0
    assert 10.+1e-4*result.attempts[0].prediction==10.
    assert result.status=='NO_SUFFICIENT_DECREASE' and len(result.accepted_states)==1


def test_invalid_initial_geometry_never_scores():
    result=run(initial_parameters=[0.]*6+[-.5,math.sqrt(.75),0.])
    assert result.status=='FAILED_INITIAL' and result.evaluation_calls==0
    assert result.last_accepted is None


def test_gradient_replay_is_checked_in_full_including_held_atoms():
    calls=[]
    def changing(points):
        calls.append(points);row=score(points)
        if len(calls)==4:
            row['gradient']=list(row['gradient']);row['gradient'][-1]=(1.,0.,0.)
        return row
    result=run(evaluate=changing)
    assert result.status=='FAILED_TRIAL_RETAINED_LAST_ACCEPTED'
    assert result.evaluation_calls==4 and len(result.accepted_states)==1


def test_prediction_uses_restored_parameters_and_correction_pullback():
    result=run();motion=example()
    for before,attempt in zip(result.accepted_states,result.attempts):
        pulled=motion.pullback(before.parameters,before.gradient)
        assert attempt.prediction==math.fsum(g*(b-a) for g,a,b in zip(pulled,before.parameters,attempt.parameters))


def test_callback_owned_lists_are_copied_before_replay():
    buffer=score(example().points([0.]*9));buffer['gradient']=list(buffer['gradient'])
    calls=[]
    def reused(points):
        calls.append(points)
        if len(calls)==2:buffer['gradient'][0]=(999.,0.,0.)
        return buffer
    result=run(evaluate=reused)
    assert result.status=='FAILED_INITIAL' and 'replay' in result.error
    assert result.last_accepted is None


def test_step_cap_is_measured_from_last_accepted_pose_not_original():
    result=run(max_step_angstrom=.06)
    assert result.status=='STEP_LIMIT' and len(result.accepted_states)==3
    assert math.dist(result.last_accepted.points[0],example().original_mask.reference[0])>.06
    assert all(max(math.dist(p,q) for p,q in zip(a.points,b.points))<=.06
               for a,b in zip(result.accepted_states,result.accepted_states[1:]))


def test_corrected_step_exceeding_cap_never_reaches_qualifier_or_score():
    motion=example();motion=replace(motion,original_mask=replace(motion.original_mask,max_displacement_angstrom=2.))
    q=[0.]*6+[-.5,math.sqrt(.75),0.];calls=[]
    # Raw endpoint travels1 Å; restoring its2 Å attachment moves it farther.
    assert math.hypot(*q[6:])<=1.
    assert math.dist(motion.points(q)[3],motion.original_mask.reference[3])>1.
    result=run(motion=motion,propose=lambda state:q,max_step_angstrom=1.,
               qualify=lambda p:calls.append(p) is None)
    assert result.status=='STEP_MOTION_LIMIT' and result.evaluation_calls==2
    assert len(calls)==1 and len(result.accepted_states)==1
    assert result.attempts[0].candidate is None


def test_later_step_cap_refusal_keeps_exact_previous_accepted_state():
    def larger(state):
        q=advance(state)
        if state.parameters[4]>0:q[4]+=.1;q[7]+=.1
        return q
    result=run(propose=larger,max_step_angstrom=.06)
    assert result.status=='STEP_MOTION_LIMIT' and result.evaluation_calls==4
    assert len(result.accepted_states)==2
    assert result.last_accepted is result.attempts[0].candidate


@pytest.mark.parametrize('cap',[0.,-1.,float('inf'),float('nan'),True,'0.1'])
def test_invalid_step_cap_fails_before_callback(cap):
    with pytest.raises(ValueError):run(max_step_angstrom=cap)


def test_optional_step_cap_does_not_replace_original_physical_cap():
    q=[0.]*6+[-.5,math.sqrt(.75),0.]
    result=run(propose=lambda state:q,max_step_angstrom=2.)
    assert result.status=='FAILED_TRIAL_RETAINED_LAST_ACCEPTED'
    assert 'declared bound' in result.error and result.evaluation_calls==2
