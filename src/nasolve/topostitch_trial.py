"""Bounded diagnostic native trials; never a model/checkpoint adoption policy."""
from dataclasses import dataclass
from hashlib import sha256
import importlib
import io
import json
import math
import time
from pathlib import Path

STEPS = (1e-4, 1e-5)
ABSOLUTE_BOUND = 1e-3


def check_masked_derivatives(evaluate, displacements):
    """Check every variable at both declared steps and repeat the exact endpoint.

    The tolerance is the predeclared W38 full-native diagnostic bound. Retain
    actual plus/minus targets for review; this is not an adjustable fit criterion.
    """
    values=list(displacements)
    if (not 0<len(values)<=1200 or any(type(v) not in (int,float) or not math.isfinite(v) for v in values)):
        raise ValueError('Require 1-1200 finite explicit displacement variables')
    start=evaluate(values)
    if (not math.isfinite(start['target']) or len(start['gradient'])!=len(values)
            or any(not math.isfinite(v) for v in start['gradient'])):
        raise ValueError('Incomplete finite objective/gradient')
    checks=[];samples=[]
    for step in STEPS:
        maximum=0.;worst=None;rows=[]
        for i in range(len(values)):
            plus=values.copy();minus=values.copy();plus[i]+=step;minus[i]-=step
            p=evaluate(plus)['target'];m=evaluate(minus)['target']
            numeric=(p-m)/(2*step);error=abs(numeric-start['gradient'][i])
            if not all(math.isfinite(v) for v in (p,m,numeric,error)):
                raise ValueError('Nonfinite derivative sample')
            if error>maximum:maximum,worst=error,i
            rows.append(dict(variable=i,plus_target=p,minus_target=m,numeric_gradient=numeric,absolute_error=error))
        checks.append(dict(step_angstrom=step,coordinate_count=len(values),max_absolute_error=maximum,worst_variable=worst))
        samples.append(dict(step_angstrom=step,rows=rows))
    repeat=evaluate(values)
    if start['target']!=repeat['target'] or tuple(start['gradient'])!=tuple(repeat['gradient']):
        raise ValueError('Endpoint objective/gradient changed on repeat')
    return dict(status='DERIVATIVES_PASS' if all(c['max_absolute_error']<=ABSOLUTE_BOUND for c in checks) else 'DERIVATIVE_REVIEW',
        absolute_bound=ABSOLUTE_BOUND,baseline=start,derivatives=checks,samples=samples,
        exact_repeat=True,evaluation_calls=2+4*len(values))



def _observe_failed_last_accepted(objective, result, sources, pinned):
    """Audit an accepted trace point, never a rejected/best/restored trial.

    This nested observation cannot replace the original optimizer failure or
    populate the successful trial's endpoint fields. It uses the existing mask,
    derivative policy and remaining evaluation budget; no candidate is emitted.
    """
    report=dict(status='NO_ACCEPTED_STEP',coordinate_origin='LAST_ACCEPTED_OPTIMIZER_STEP',
        optimizer_failure_preserved=True,scientific_acceptance=False,evaluation_calls=0)
    start_calls=objective._calls
    try:
        if sources()!=pinned:raise ValueError('Native optimizer sources changed')
        if not result['accepted_steps']:return report
        step=result['accepted_steps'][-1]
        saved=result['trace'][step['trace_index']]
        values=saved['displacements']
        report['accepted_step']=dict(step)
        if objective.binding_report()['max_evaluations']-objective._calls<2*(4*len(values)+2):
            report['status']='INSUFFICIENT_BUDGET';return report
        def evaluate(delta):
            value=objective.evaluate(delta)
            if objective._calls==start_calls+1:
                if (any(value[k]!=saved[k] for k in ('target','native_target','pair_target',
                        'unweighted_pair_target','tether_target'))
                        or math.hypot(*value['gradient'])!=saved['gradient_norm']):
                    raise ValueError('Last accepted trace scalar/gradient-norm replay differs')
                report['exact_trace_replay']=True
            return value
        full=check_masked_derivatives(evaluate,values)
        report['full_precision_derivatives']=full
        points=list(full['baseline']['points'])
        for i in objective.binding_report()['movable_indices']:
            points[i]=tuple(float(f'{v:.3f}') for v in points[i])
        rounded=check_masked_derivatives(objective.evaluate,objective._mask.displacements(points))
        report['serialized_derivatives']=rounded
        if sources()!=pinned:raise ValueError('Native optimizer sources changed')
        report['status']='DERIVATIVES_PASS' if full['status']==rounded['status']=='DERIVATIVES_PASS' else 'DERIVATIVE_REVIEW'
    except (ValueError,RuntimeError,OverflowError,OSError) as exc:
        report.update(status='FAILED',error=type(exc).__name__+': '+str(exc))
    finally:
        report['evaluation_calls']=objective._calls-start_calls
    return report


def _observe_failed_proposal(values, mask, binding):
    """Describe an unreturned objective call without evaluating its proposal.

    A displacement beyond the mask is an observation, not a classification of
    the original exception. The failed objective may have done partial work.
    No full point/displacement array or new candidate is retained here.
    """
    report = dict(status='UNAVAILABLE', coordinate_origin='OPTIMIZER_PROPOSAL',
        objective_returned=False, accepted_by_this_call=False,
        observation_evaluations=0, scientific_acceptance=False)
    try:
        if (len(values) != 3*len(mask.indices) or
                any(type(v) not in (int, float) or not math.isfinite(v) for v in values)):
            raise ValueError('Require complete finite proposed displacements')
        digest = lambda value: sha256(json.dumps(value, allow_nan=False,
            separators=(',', ':')).encode('ascii')).hexdigest()
        report.update(displacements_sha256=digest(values),
            mask_indices_sha256=digest(mask.indices),
            variable_count=len(values), motion_bound_angstrom=mask.max_displacement_angstrom)
        if 'source_model_sha256' in binding:
            report['source_model_sha256'] = binding['source_model_sha256']
        first = None
        for offset, index in enumerate(mask.indices):
            length = math.hypot(*values[3*offset:3*offset+3])
            if not math.isfinite(length):
                raise ValueError('Proposed displacement norm is not finite')
            if length > mask.max_displacement_angstrom:
                first = dict(source_atom_index=index, movable_atom_offset=offset,
                    displacement_angstrom=length, bound_angstrom=mask.max_displacement_angstrom)
                break
        report.update(status='OBSERVED', first_exceeding_displacement=first)
    except (AttributeError, TypeError, ValueError, OverflowError) as exc:
        report['error'] = type(exc).__name__+': '+str(exc)
    return report


def run_native_masked_trial(objective, *, max_iterations, max_calls, initial_displacements=None):
    """Use the installed scitbx optimizer with hard motion/evaluation bounds.

    Initial, full-precision and rounded endpoint derivatives are required. Errors
    and iteration limits remain explicit; no candidate file is written here.
    An optional explicit diagnostic start uses displacements from the original
    objective source. It does not rebase the mask/tether or adopt a prior trial.
    Callers authenticate any parent point and retain its original outcome; this
    stage independently checks its starting and ending derivatives and bounds.
    """
    if type(max_iterations) is not int or not 1<=max_iterations<=500 or type(max_calls) is not int or not 10<=max_calls<=5000:
        raise ValueError('Require 1-500 iterations and 10-5000 optimizer evaluations')
    from scitbx import lbfgs
    from scitbx.array_family import flex
    binding=objective.binding_report();count=3*len(binding['movable_indices'])
    if initial_displacements is None:
        initial_values=(0.,)*count
    else:
        if not isinstance(initial_displacements,(list,tuple)):
            raise ValueError('Require explicit diagnostic-start displacement numbers')
        initial_values=tuple(initial_displacements)
        objective._mask.expand(initial_values)  # Same source, order and hard bound.
    if 3*(4*count+2)+max_calls>binding['max_evaluations']-objective._calls:
        raise ValueError('Remaining mask evaluation budget cannot cover declared optimizer and three derivative audits')
    def sources():
        return [dict(module=name,sha256=sha256(Path(importlib.import_module(name).__file__).read_bytes()).hexdigest())
                for name in ('scitbx.lbfgs','scitbx_lbfgs_ext')]
    pinned=sources();log=io.StringIO()
    result=dict(schema_version=1,kind='topostitch-bounded-native-trial',status='FAILED',
        max_iterations=max_iterations,max_optimizer_calls=max_calls,optimizer_sources=pinned,
        accepted_steps=[],trace=[],optimization_started=False,refinement=False,automatic_adoption=False,
        scientific_acceptance=False)
    if initial_displacements is not None:
        result['initialization']=dict(coordinate_origin='EXPLICIT_DIAGNOSTIC_START',
            reference='ORIGINAL_OBJECTIVE_SOURCE',displacements=list(initial_values))
    try:
        initial=check_masked_derivatives(objective.evaluate,initial_values)
        result['initial_derivatives']=initial
        if initial['status']!='DERIVATIVES_PASS':
            result['status']='INITIAL_DERIVATIVE_REVIEW';return result
        class Evaluator:
            def __init__(self):self.x=flex.double(initial_values)
            def compute_functional_and_gradients(self):
                if len(result['trace'])>=max_calls:raise ValueError('Optimizer evaluation budget exhausted')
                proposal = tuple(self.x)
                try:
                    self.current=objective.evaluate(self.x)
                except (ValueError, RuntimeError, OverflowError):
                    result['failed_proposal'] = _observe_failed_proposal(proposal, getattr(objective, '_mask', None), binding)
                    raise
                result['trace'].append(dict(displacements=list(self.x),target=self.current['target'],
                    native_target=self.current['native_target'],pair_target=self.current['pair_target'],
                    unweighted_pair_target=self.current['unweighted_pair_target'],tether_target=self.current['tether_target'],
                    gradient_norm=math.hypot(*self.current['gradient'])))
                return self.current['target'],flex.double(self.current['gradient'])
            def callback_after_step(self,minimizer):
                if not result['trace'] or list(self.x)!=result['trace'][-1]['displacements']:
                    raise ValueError('Optimizer accepted point differs from the last evaluated trace')
                result['accepted_steps'].append(dict(iteration=int(minimizer.iter()),calls=int(minimizer.nfun()),trace_index=len(result['trace'])-1))
                return False
        evaluator=Evaluator();result['optimization_started']=True
        try:
            optimizer=lbfgs.run(target_evaluator=evaluator,
                termination_params=lbfgs.termination_parameters(max_iterations=max_iterations,max_calls=max_calls,
                    traditional_convergence_test=True,traditional_convergence_test_eps=1e-5),
                exception_handling_params=lbfgs.exception_handling_parameters(ignore_line_search_failed_rounding_errors=False),log=log)
            if sources()!=pinned:raise ValueError('Native optimizer sources changed')
            if optimizer.error is not None:
                raise RuntimeError('Native optimizer returned an error: '+str(optimizer.error))
            if (not 0<=int(optimizer.iter())<=max_iterations
                    or int(optimizer.nfun())!=len(result['trace'])):
                raise ValueError('Native optimizer counts differ from the bounded trace')
            # A restored/rejected line-search trial is not an accepted endpoint.
            # Keep the same admission rule as the collective-motion driver.
            if result['accepted_steps']:
                index=result['accepted_steps'][-1]['trace_index']
                if list(evaluator.x)!=result['trace'][index]['displacements']:
                    raise ValueError('Final displacement is not the last accepted optimizer step')
            elif list(evaluator.x)!=list(initial_values):
                raise ValueError('Final displacement changed without an accepted step')
        except (ValueError,RuntimeError,OverflowError) as exc:
            result['error']=type(exc).__name__+': '+str(exc)
            result['failure_endpoint']=_observe_failed_last_accepted(objective,result,sources,pinned)
            return result
        full=check_masked_derivatives(objective.evaluate,list(evaluator.x));result['full_precision_derivatives']=full
        points=list(initial['baseline']['points'])
        for i in binding['movable_indices']:
            points[i]=tuple(float(f'{v:.3f}') for v in full['baseline']['points'][i])
        rounded=check_masked_derivatives(objective.evaluate,objective._mask.displacements(points))
        result['serialized_derivatives']=rounded
        stops=[line.split('lbfgs minimizer stop: ',1)[1].strip() for line in log.getvalue().splitlines() if 'lbfgs minimizer stop: ' in line]
        result['stopping']=dict(reason=stops[-1] if stops else 'unreported',error=optimizer.error,
            iterations=int(optimizer.iter()),calls=int(optimizer.nfun()),max_iterations=max_iterations,
            native_criterion_met=bool(lbfgs.traditional_convergence_test(count,1e-5)(evaluator.x,flex.double(full['baseline']['gradient']))))
        result['status']='ENDPOINT_DERIVATIVES_PASS' if full['status']==rounded['status']=='DERIVATIVES_PASS' else 'ENDPOINT_DERIVATIVE_REVIEW'
        if sources()!=pinned:raise ValueError('Native optimizer sources changed')
    except (ValueError,RuntimeError,OverflowError) as exc:
        result.update(status='FAILED',error=type(exc).__name__+': '+str(exc))
    finally:
        result['optimizer_log']=log.getvalue()
        result['objective_evaluation_calls']=objective._calls
    return result


def observe_masked_coordinates(objective, cases, *, capture_pairs, describe_pairs=None, describe_native=None):
    """Observe actual native directed pairs at three explicitly bound coordinates.

    Fresh manager construction/context authentication belongs to the caller.
    Raw native gradients serve capture replay; the masked objective separately
    retains Cedar's corrected gradients. No optimization or derivative audit.
    """
    if list(cases)!=['source','full_precision','rounded']:
        raise ValueError('Require source, full-precision and rounded coordinate cases')
    binding=objective.binding_report()
    if binding['max_evaluations']-objective._calls<9:
        raise ValueError('Mask budget cannot cover three repeated endpoint observations')
    deltas={name:objective._mask.displacements(points) for name,points in cases.items()}
    result=dict(schema_version=1,kind='topostitch-native-coordinate-observations',status='FAILED',
        origin='FIXED_MANAGER_EVALUATION_NOT_REINTERPRETATION',normalization=False,
        coordinate_evaluation='SOURCE_PLUS_BINARY_DISPLACEMENTS',
        optimization=False,derivative_qualification='NOT_RUN',scientific_acceptance=False,
        automatic_adoption=False,cases=[])
    initial_calls=objective._calls
    try:
        for name,points in cases.items():
            evaluation=objective.evaluate(deltas[name])
            row=dict(name=name,points=[list(p) for p in evaluation['points']],evaluation=evaluation)
            result['cases'].append(row)
            if row['points']!=points:raise ValueError('Evaluated points differ from explicit coordinate case')
            repeat=objective.evaluate(deltas[name])
            inventory=capture_pairs([list(p) for p in points])
            row['nonbonded_inventory']=inventory
            final=objective.evaluate(deltas[name])
            for value in (repeat,final):
                if any(evaluation[k]!=value[k] for k in evaluation if k!='evaluation_calls'):
                    raise ValueError('Endpoint objective changed around directed pair capture')
            snapshots=[]
            for raw in inventory['snapshots']:
                if (not math.isclose(raw['target'],evaluation['native_target'],abs_tol=1e-8,rel_tol=1e-10)
                        or raw['proxy_counts']!=evaluation['native_proxy_counts']):
                    raise ValueError('Directed capture and composed native evaluation differ')
                snapshots.append(dict(target=raw['target'],gradient=raw['gradient'],
                    gradient_norm=math.hypot(*raw['gradient']),terms=evaluation['native_components'],
                    proxy_counts=raw['proxy_counts']))
            if len(snapshots)!=2:raise ValueError('Require two actual native snapshots')
            row.update(native_energy_snapshots=snapshots,exact_repeat=True)
            if describe_pairs is not None:
                attribution=describe_pairs(points)
                if not math.isclose(attribution['target'],evaluation['unweighted_pair_target'],rel_tol=1e-10,abs_tol=1e-8):
                    raise ValueError('Individual pair attribution differs from the composed raw pair target')
                row['pair_attribution']=attribution
            if describe_native is not None:
                row['native_terms']=describe_native(points,evaluation['native_components'])
        result['status']='COORDINATE_OBSERVATIONS_REVIEW'
    except (ValueError,RuntimeError,OverflowError,KeyError,TypeError) as exc:
        result['error']=type(exc).__name__+': '+str(exc)
    result['objective_evaluation_calls']=objective._calls-initial_calls
    return result


def run_native_motion_trial(evaluate, motion, *, initial_parameters,
                            max_iterations, max_optimizer_calls, max_evaluations):
    """Bound one source-qualified six-parameter callback with installed L-BFGS.

    A caller may supply ``lambda p: objective.evaluate_motion(motion, p)``.
    Native construction, chemistry, correction and process lifetime remain with
    that caller. This driver verifies the prescribed points and finite scalar/
    gradient, counts callback attempts, and audits derivatives before and after
    optimization. It neither writes coordinates nor qualifies PDB rounding.
    A source digest supplied on the motion is a binding, not authentication.
    """
    from .topostitch_transport import TaperedMotion
    from .topostitch_recipe import recipe_digest
    if (not callable(evaluate) or not isinstance(motion,TaperedMotion)
            or motion.source_model_sha256 is None):
        raise ValueError('Require a callable and a source-bound TaperedMotion')
    limits=((max_iterations,1,500),(max_optimizer_calls,1,5000),(max_evaluations,1,100000))
    if any(type(value) is not int or not lower<=value<=upper for value,lower,upper in limits):
        raise ValueError('Invalid declared iteration or evaluation limits')
    # Two 26-call audits and one exact baseline restoration are reserved.
    if max_evaluations<53+max_optimizer_calls:
        raise ValueError('Budget cannot cover optimizer, two derivative audits and restoration')
    initial=motion.parameters(initial_parameters)
    motion.displacements(initial)
    from scitbx import lbfgs
    from scitbx.array_family import flex
    def sources():
        return [dict(module=name,sha256=sha256(Path(importlib.import_module(name).__file__).read_bytes()).hexdigest())
                for name in ('scitbx.lbfgs','scitbx_lbfgs_ext')]
    pinned=sources();log=io.StringIO();calls=0;baseline=None;restoring=False;interrupted=False
    result=dict(schema_version=1,kind='topostitch-bounded-native-motion-trial',status='FAILED',
        parameterization='tapered-rotation-degrees-translation-angstrom-v1',
        parameter_units=['degree']*3+['angstrom']*3,initial_parameters=list(initial),
        motion_binding=dict(source_model_sha256=motion.source_model_sha256,
            reference_points_sha256=recipe_digest(motion.mask.reference),
            movable_indices=list(motion.mask.indices),origin=list(motion.origin),weights=list(motion.weights),
            max_displacement_angstrom=motion.mask.max_displacement_angstrom),
        max_iterations=max_iterations,max_optimizer_calls=max_optimizer_calls,
        max_callback_evaluations=max_evaluations,optimizer_sources=pinned,
        trace=[],accepted_steps=[],optimization_started=False,refinement=False,
        automatic_adoption=False,scientific_acceptance=False,runtime_authority=False,
        coordinate_writer_called=False,serialized_endpoint_qualified=False)
    def checked(parameters):
        nonlocal calls,baseline
        values=motion.parameters(list(parameters))
        expected=motion.mask.expand(motion.displacements(values))
        if calls>=max_evaluations-(0 if restoring else 1):
            raise ValueError('Motion callback evaluation budget exhausted')
        calls+=1  # Count attempted callbacks, including ones which raise.
        row=evaluate(list(values))
        try:
            target=row['target'];gradient=tuple(row['gradient'])
            points=tuple(tuple(p)for p in row['points'])
        except (KeyError,TypeError) as exc:
            raise ValueError('Incomplete motion callback result') from exc
        if (type(target) not in (int,float) or not math.isfinite(target)
                or len(gradient)!=6 or any(type(v) not in (int,float)or not math.isfinite(v)for v in gradient)):
            raise ValueError('Require a finite target and six physical-unit gradients')
        if (points!=expected or any(type(v) not in (int,float)or not math.isfinite(v)for p in points for v in p)):
            raise ValueError('Callback points differ from the exact declared motion')
        value=dict(target=target,gradient=gradient,points=points)
        if baseline is None and values==initial:baseline=value
        return value
    def audit(parameters):
        report=check_masked_derivatives(checked,list(parameters))
        # The arithmetic policy is shared; its legacy Cartesian unit label is not.
        for name in ('derivatives','samples'):
            for row in report[name]:row['step']=row.pop('step_angstrom')
        report['parameter_units']=list(result['parameter_units'])
        return report
    try:
        result['initial_derivatives']=audit(initial)
        if result['initial_derivatives']['status']!='DERIVATIVES_PASS':
            result['status']='INITIAL_DERIVATIVE_REVIEW';return result
        class Evaluator:
            def __init__(self):self.x=flex.double(initial)
            def compute_functional_and_gradients(self):
                if len(result['trace'])>=max_optimizer_calls:
                    raise ValueError('Motion optimizer evaluation budget exhausted')
                row=checked(self.x)
                result['trace'].append(dict(parameters=list(self.x),target=row['target'],
                    gradient=list(row['gradient']),gradient_norm=math.hypot(*row['gradient'])))
                return row['target'],flex.double(row['gradient'])
            def callback_after_step(self,minimizer):
                if not result['trace']or list(self.x)!=result['trace'][-1]['parameters']:
                    raise ValueError('Accepted motion differs from last evaluated trace')
                result['accepted_steps'].append(dict(iteration=int(minimizer.iter()),calls=int(minimizer.nfun()),trace_index=len(result['trace'])-1))
                return False
        evaluator=Evaluator();result['optimization_started']=True
        optimizer=lbfgs.run(target_evaluator=evaluator,
            termination_params=lbfgs.termination_parameters(max_iterations=max_iterations,max_calls=max_optimizer_calls,
                traditional_convergence_test=True,traditional_convergence_test_eps=1e-5),
            exception_handling_params=lbfgs.exception_handling_parameters(ignore_line_search_failed_rounding_errors=False),log=log)
        if sources()!=pinned:raise ValueError('Native optimizer sources changed')
        if optimizer.error is not None:
            raise RuntimeError('Native optimizer returned an error: '+str(optimizer.error))
        if (not 0<=int(optimizer.iter())<=max_iterations
                or int(optimizer.nfun())!=len(result['trace'])):
            raise ValueError('Native optimizer counts differ from the bounded trace')
        # Native line searches may restore a point; only its actual accepted trace
        # may become the successful endpoint. A failed call never reaches here.
        if result['accepted_steps']:
            index=result['accepted_steps'][-1]['trace_index']
            if list(evaluator.x)!=result['trace'][index]['parameters']:
                raise ValueError('Final motion is not the last accepted optimizer step')
        elif list(evaluator.x)!=list(initial):
            raise ValueError('Final motion changed without an accepted step')
        final=audit(list(evaluator.x));result['full_precision_derivatives']=final
        stops=[line.split('lbfgs minimizer stop: ',1)[1].strip()for line in log.getvalue().splitlines()if 'lbfgs minimizer stop: 'in line]
        result['stopping']=dict(reason=stops[-1]if stops else'unreported',error=optimizer.error,
            iterations=int(optimizer.iter()),calls=int(optimizer.nfun()),
            native_criterion_met=bool(lbfgs.traditional_convergence_test(6,1e-5)(evaluator.x,flex.double(final['baseline']['gradient']))))
        result['status']='ENDPOINT_DERIVATIVES_PASS'if final['status']=='DERIVATIVES_PASS'else'ENDPOINT_DERIVATIVE_REVIEW'
        if sources()!=pinned:raise ValueError('Native optimizer sources changed')
    except (ValueError,RuntimeError,OverflowError,OSError) as exc:
        result.update(status='FAILED',error=type(exc).__name__+': '+str(exc))
    except BaseException:
        interrupted=True;raise
    finally:
        result['baseline_restoration']=dict(status='NOT_AVAILABLE')
        if interrupted:result['baseline_restoration']['status']='NOT_ATTEMPTED_AFTER_INTERRUPT'
        elif baseline is not None:
            restoring=True
            try:
                repeat=checked(initial)
                if repeat!=baseline:raise ValueError('Motion baseline restoration differs')
                result['baseline_restoration']=dict(status='EXACT_REPEAT')
            except (ValueError,RuntimeError,OverflowError,OSError) as exc:
                error=type(exc).__name__+': '+str(exc)
                result['baseline_restoration']=dict(status='FAILED',error=error)
                result['status']='FAILED';result.setdefault('error',error)
        if not interrupted:
            try:
                if sources()!=pinned:raise ValueError('Native optimizer sources changed')
            except (ValueError,OSError) as exc:
                result['status']='FAILED';result.setdefault('error',type(exc).__name__+': '+str(exc))
        result['callback_evaluations']=calls;result['optimizer_log']=log.getvalue()
    return result


def observe_registered_zero(masks, *, evaluate_native, gradient_counts, continuation_ids):
    """Observe one full native target twice, then project its gradient at zero.

    Trusted callers own exact source/manager/frame binding, native packing and
    the registered force lifetime. ``gradient_counts`` is Cedar's live counter
    reader; every evaluation must visit every declared image group together.
    No native construction, pair recipe, tether, derivative probe or optimizer
    is introduced. This does not qualify NativeMaskedObjective admission.
    Exceptions propagate to the caller that owns hook restoration.
    """
    from .topostitch_transport import CoordinateMask
    if (not isinstance(masks, dict) or not masks
            or any(not isinstance(name, str) or not name or not isinstance(mask, CoordinateMask)
                   for name, mask in masks.items())):
        raise ValueError('Require named explicit coordinate masks')
    masks = dict(masks)
    points = next(iter(masks.values())).reference
    if any(mask.reference != points for mask in masks.values()):
        raise ValueError('Zero-step masks must share the exact source coordinates')
    ids = tuple(continuation_ids)
    if (not ids or any(type(i) is not int or i < 1 for i in ids) or len(set(ids)) != len(ids)):
        raise ValueError('Require distinct positive continuation IDs in native order')
    if not callable(evaluate_native) or not callable(gradient_counts):
        raise ValueError('Require trusted native evaluator and live counter reader')

    def counts():
        value = gradient_counts()
        if not isinstance(value, dict) or set(value) != {'joint_full_gradients', 'groups'}:
            raise ValueError('Incomplete registered gradient counters')
        groups = value['groups']
        if (not isinstance(groups, list) or len(groups) != len(ids)
                or any(not isinstance(row, dict) or set(row) != {'continuation_id', 'full_gradients'}
                       or type(row['continuation_id']) is not int or row['continuation_id'] != identifier
                       for row, identifier in zip(groups, ids))):
            raise ValueError('Registered gradient group identity/order changed')
        numbers = (value['joint_full_gradients'], *(r['full_gradients'] for r in groups))
        if any(type(n) is not int or n < 1 for n in numbers):
            raise ValueError('Require prior complete native gradient observations')
        return numbers

    observations = []
    counter_trace = []
    for _ in range(2):
        before = counts()
        if counter_trace and before != counter_trace[-1]['after']:
            raise ValueError('Registered gradient counters changed between evaluations')
        raw = evaluate_native(points)
        after = counts()
        if any(b != a+1 for a, b in zip(before, after)):
            raise ValueError('Native evaluation did not visit every complete image group exactly once')
        try:
            # Detach before repeating: a reused mutable native report cannot
            # rewrite the first observation and manufacture repeat agreement.
            value = json.loads(json.dumps(raw, allow_nan=False))
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError('Native observation must contain finite JSON data') from exc
        if (not isinstance(value, dict) or type(value.get('target')) not in (int, float)
                or not isinstance(value.get('gradient'), list) or len(value['gradient']) != 3*len(points)
                or any(type(v) not in (int, float) for v in value['gradient'])):
            raise ValueError('Require a complete finite full-native target and gradient')
        observations.append(value)
        counter_trace.append(dict(before=before, after=after))
    if observations[0] != observations[1]:
        raise ValueError('Full-native zero-step observation changed on repeat')
    value = observations[0]
    vectors = tuple(tuple(value['gradient'][3*i:3*i+3]) for i in range(len(points)))
    projected = {}
    for name, mask in masks.items():
        if mask.expand((0.,)*(3*len(mask.indices))) != points:
            raise ValueError('Zero displacement changed source coordinates')
        projected[name] = dict(indices=list(mask.indices), gradient=list(mask.project(vectors)),
                               variable_count=3*len(mask.indices))
    return dict(schema_version=1, kind='topostitch-registered-zero-observation',
        baseline=value, masks=projected, continuation_ids=list(ids),
        counter_order=['joint', *ids], gradient_counter_trace=counter_trace,
        evaluation_calls=2, exact_repeat=True, full_gradient_shared_by_masks=True,
        optimization=False, derivative_check=False, native_masked_objective_admitted=False,
        scientific_acceptance=False, runtime_authority=False,
        limitations=['Caller owns source/manager/frame authentication and packing evidence.',
                     'Projections share one full gradient; they are not independent derivative tests.',
                     'Caller must verify restoration after leaving the native force lifetime.',
                     'No pair binding or optimizer admission is established.'])


@dataclass(frozen=True)
class MotionRecoveryState:
    """One exactly replayed evaluation in the motion's actual scoring frame."""
    parameters: tuple
    submitted_points: tuple
    points: tuple
    target: float
    gradient: tuple


@dataclass(frozen=True)
class MotionRecoveryAttempt:
    """An attempted move; an evaluated candidate is not necessarily accepted."""
    parameters: tuple | None
    prediction: float | None
    candidate: MotionRecoveryState | None
    accepted: bool
    error: str | None = None


@dataclass(frozen=True)
class MotionRecoveryResult:
    """In-memory diagnostic result, not a restart or persisted receipt schema."""
    status: str
    accepted_states: tuple
    attempts: tuple
    evaluation_calls: int
    error: str | None
    converged: bool = False
    scientific_acceptance: bool = False

    @property
    def last_accepted(self):
        return self.accepted_states[-1] if self.accepted_states else None


def recover_joined_motion(motion, propose, evaluate, qualify, *, initial_parameters,
                          max_steps, max_evaluations, timeout_seconds,
                          armijo_coefficient=1e-4, max_step_angstrom=None):
    """Advance explicit corrected poses while retaining the last accepted state.

    This experimental callback driver neither constructs a native objective nor
    chooses an optimizer. ``propose(state)`` returns complete new parameters;
    ``qualify(points)`` must return True for the caller's finite chemical gates.
    ``evaluate(points)`` returns target, full ordered Cartesian gradient (N by 3),
    submitted_points and scored_points. Both coordinate arrays must equal the
    corrected motion EXACTLY, and every evaluation is repeated before acceptance.
    Configure the motion in the actual native scoring frame. A round-trip which
    changes its coordinates refuses; closeness cannot authenticate a stale score.

    The caller owns source/identity/frame authentication, force/image accumulation,
    process deadlines, native state restoration and persistence. In particular a
    native callback must report the coordinates it actually scored, not echo the
    request as a substitute for observing them. This driver cannot inspect an
    opaque native manager. NativeMaskedObjective admission is unchanged.

    JoinCorrectedMotion owns stage/original limits. Optional max_step_angstrom
    additionally caps EVERY atom's Cartesian displacement from its coordinates
    in the last accepted state, after correction and before qualification/scoring.
    It is not a centroid, RMS, raw-parameter or original-source displacement cap.
    Omitting it preserves the stage/original-only behavior. No new allowance is
    granted by a successful step. The sufficient-decrease test
    uses its pullback at the last accepted pose dotted with the actual returned
    parameter change; proposer-supplied slopes are never trusted. The caller's
    qualifier must check the additional finite geometry, e.g. signs and angles.
    Failed/budget-limited trials never replace the last accepted state. No step
    limit or stopped proposal means convergence, chemical acceptance or adoption.

    Callback attempts (including exceptions) consume the score budget. Two calls
    are reserved per complete evaluation. The deadline is checked before/after
    callbacks, not a preemptive timeout for a blocked external process. Interrupts
    propagate; durable crash recovery is deliberately outside this in-memory API.
    """
    from .topostitch_partitioned_motion import JoinCorrectedMotion
    from .topostitch_transport import _vector
    if (not isinstance(motion, JoinCorrectedMotion)
            or not all(callable(f) for f in (propose, evaluate, qualify))):
        raise ValueError('Require corrected motion and explicit proposal, score and qualification callbacks')
    for value, lower, upper in ((max_steps,1,100),(max_evaluations,2,100000)):
        if type(value) is not int or not lower <= value <= upper:
            raise ValueError('Invalid bounded recovery iteration/evaluation limit')
    if (type(timeout_seconds) not in (int,float) or not math.isfinite(timeout_seconds)
            or not 0 < timeout_seconds <= 86400):
        raise ValueError('Require a finite recovery deadline within one day')
    if (type(armijo_coefficient) not in (int,float) or not math.isfinite(armijo_coefficient)
            or not 0 < armijo_coefficient < 1):
        raise ValueError('Require a sufficient-decrease coefficient between zero and one')
    if max_step_angstrom is not None and (
            type(max_step_angstrom) not in (int,float)
            or not math.isfinite(max_step_angstrom) or max_step_angstrom<=0):
        raise ValueError('Require a positive finite per-atom step cap or None')
    initial=motion.motion.parameters(initial_parameters)
    started=time.monotonic();calls=0;accepted=[];attempts=[];error=None
    class Deadline(RuntimeError):pass
    class EvaluationLimit(RuntimeError):pass
    class StepMotionLimit(RuntimeError):pass
    def deadline():
        if time.monotonic()-started >= timeout_seconds:
            raise Deadline('Recovery deadline exceeded')
    def points_and_qualification(parameters, previous=None):
        deadline();points=motion.points(parameters)
        if previous is not None and max_step_angstrom is not None:
            distance=max(math.dist(a,b) for a,b in zip(previous.points,points))
            if not math.isfinite(distance) or distance>max_step_angstrom:
                raise StepMotionLimit(f'Corrected per-atom step {distance:.17g} A exceeds {max_step_angstrom:.17g} A')
        valid=qualify(points);deadline()
        if valid is not True:
            raise ValueError('Finite geometry qualification must return True')
        return points
    def coordinates(value):
        if not isinstance(value,(tuple,list)) or len(value)!=len(motion.original_mask.reference):
            raise ValueError('Require complete ordered Cartesian coordinates/gradient')
        return tuple(_vector(row) for row in value)
    def checked(parameters,points):
        nonlocal calls
        if calls+2>max_evaluations:
            raise EvaluationLimit('Two score calls required for exact replay')
        records=[]
        for _ in range(2):
            deadline();calls+=1
            row=evaluate(points);deadline()
            if not isinstance(row,dict):raise ValueError('Require an explicit score record')
            submitted=coordinates(row['submitted_points']);scored=coordinates(row['scored_points'])
            gradient=coordinates(row['gradient']);target=row['target']
            if (type(target) not in (int,float) or not math.isfinite(target)
                    or submitted!=points or scored!=points):
                raise ValueError('Require finite score on the exact submitted and actual scored pose')
            records.append(MotionRecoveryState(parameters,submitted,scored,float(target),gradient))
        if records[0]!=records[1]:raise ValueError('Score or full gradient changed on exact replay')
        return records[0]
    status='FAILED_INITIAL'
    try:
        points=points_and_qualification(initial)
        accepted.append(checked(initial,points))
        status='STEP_LIMIT'
        for _ in range(max_steps):
            parameters=None;prediction=None;candidate=None
            try:
                deadline()
                if calls+2>max_evaluations:raise EvaluationLimit('No complete trial/replay budget remains')
                last=accepted[-1]
                parameters=motion.motion.parameters(propose(last));deadline()
                points=points_and_qualification(parameters,last)
                pulled=motion.pullback(last.parameters,last.gradient)
                prediction=math.fsum(g*(b-a) for g,a,b in zip(pulled,last.parameters,parameters))
                if not math.isfinite(prediction):raise ValueError('Nonfinite actual-step prediction')
                if prediction>=0:
                    attempts.append(MotionRecoveryAttempt(parameters,prediction,None,False))
                    status='NO_DESCENT';break
                candidate=checked(parameters,points)
                threshold=last.target+armijo_coefficient*prediction
                if not math.isfinite(threshold):raise ValueError('Nonfinite sufficient-decrease threshold')
                good=candidate.target<last.target and candidate.target<=threshold
                attempts.append(MotionRecoveryAttempt(parameters,prediction,candidate,good))
                if not good:status='NO_SUFFICIENT_DECREASE';break
                accepted.append(candidate)
            except Exception as exc:
                attempts.append(MotionRecoveryAttempt(parameters,prediction,candidate,False,
                    type(exc).__name__+': '+str(exc)))
                raise
    except Deadline as exc:
        status='TIME_LIMIT';error=str(exc)
    except EvaluationLimit as exc:
        status='EVALUATION_LIMIT';error=str(exc)
    except StepMotionLimit as exc:
        status='STEP_MOTION_LIMIT';error=str(exc)
    except Exception as exc:
        status='FAILED_TRIAL_RETAINED_LAST_ACCEPTED' if accepted else 'FAILED_INITIAL'
        error=type(exc).__name__+': '+str(exc)
    return MotionRecoveryResult(status,tuple(accepted),tuple(attempts),calls,error)
