"""Disjoint rigid cores and flexible Cartesian coordinates, without admission.

The caller owns atom identity, chemistry, crystal-image choices and the native
objective. This module only composes existing bounded motion arithmetic. It
neither infers pairs nor changes refinement or optimizer interfaces.
"""
from dataclasses import dataclass
import math

from .topostitch_transport import CoordinateMask, TaperedMotion, _vector


@dataclass(frozen=True)
class PartitionedMotion:
    """Compose explicit rigid parts and free atoms in one reference ASU frame.

    Parameters are six per rigid part, in declared part order (rotation-vector
    degrees, then translation Angstrom), followed by three Cartesian Angstrom
    displacements per flexible index in its declared order. The outer mask order
    controls the returned Cartesian vector, independently of parameter order.

    Each part must share the complete reference, displacement cap and source
    digest, with unit weights on its own atoms. Parts and flexible indices must
    partition the outer mask exactly. All other atoms remain fixed. A digest is
    caller-supplied binding, not authentication or chemical permission. Crystal
    contacts and image-gradient accumulation remain with the existing objective;
    parts supplied in different representative frames are deliberately refused.
    """
    mask: CoordinateMask
    rigid_parts: tuple
    flexible_indices: tuple
    source_model_sha256: str

    def __post_init__(self):
        if not isinstance(self.mask, CoordinateMask):
            raise ValueError('Require an explicit complete coordinate mask')
        if (not isinstance(self.rigid_parts, (tuple, list)) or not self.rigid_parts
                or not isinstance(self.flexible_indices, (tuple, list)) or not self.flexible_indices):
            raise ValueError('Require both explicit rigid parts and flexible indices')
        digest = self.source_model_sha256
        if (not isinstance(digest, str) or len(digest) != 64
                or any(c not in '0123456789abcdef' for c in digest)):
            raise ValueError('Require an explicit source model SHA-256')
        parts = tuple(self.rigid_parts); flexible = tuple(self.flexible_indices)
        if (any(type(i) is not int for i in flexible)
                or len(set(flexible)) != len(flexible)):
            raise ValueError('Require distinct integer flexible atom indices')
        assigned = set(flexible)
        for part in parts:
            if (not isinstance(part, TaperedMotion)
                    or part.mask.reference != self.mask.reference
                    or part.mask.max_displacement_angstrom != self.mask.max_displacement_angstrom
                    or part.source_model_sha256 != digest):
                raise ValueError('Rigid parts must share the exact reference, cap and source')
            ids = set(part.mask.indices)
            if ids & assigned or any(part.weights[i] != 1. for i in ids):
                raise ValueError('Rigid parts require disjoint atoms with unit weights')
            assigned.update(ids)
        if assigned != set(self.mask.indices):
            raise ValueError('Parts must cover exactly the complete movable mask')
        object.__setattr__(self, 'rigid_parts', parts)
        object.__setattr__(self, 'flexible_indices', flexible)

    @property
    def parameter_count(self):
        return 6*len(self.rigid_parts) + 3*len(self.flexible_indices)

    def parameters(self, values):
        if not isinstance(values, (tuple, list)) or len(values) != self.parameter_count:
            raise ValueError('Require the complete ordered partition parameters')
        return tuple(v for start in range(0, len(values), 3)
                     for v in _vector(values[start:start+3]))

    def displacements(self, parameters):
        """Return bounded Cartesian displacements in the outer mask's order."""
        parameters = self.parameters(parameters)
        by_atom = {}
        for number, part in enumerate(self.rigid_parts):
            values = part.displacements(parameters[6*number:6*number+6])
            by_atom.update((i, values[3*j:3*j+3]) for j,i in enumerate(part.mask.indices))
        offset = 6*len(self.rigid_parts)
        by_atom.update((i, parameters[offset+3*j:offset+3*j+3])
                       for j,i in enumerate(self.flexible_indices))
        result = tuple(v for i in self.mask.indices for v in by_atom[i])
        self.mask.expand(result)
        return result

    def pullback(self, parameters, masked_gradient):
        """Pull the complete outer-mask gradient into the mixed parameter order.

        Registered symmetry forces must already be accumulated into ASU atom
        gradients. No force term, tether or normalization is added or removed.
        Validate the same finite-motion bounds even for a zero force vector.
        """
        parameters = self.parameters(parameters)
        self.displacements(parameters)
        gradient = tuple(masked_gradient)
        if len(gradient) != 3*len(self.mask.indices):
            raise ValueError('Require the complete outer-mask Cartesian gradient')
        by_atom = {i: _vector(gradient[3*j:3*j+3]) for j,i in enumerate(self.mask.indices)}
        result = []
        for number, part in enumerate(self.rigid_parts):
            local = tuple(v for i in part.mask.indices for v in by_atom[i])
            result.extend(part.pullback(parameters[6*number:6*number+6], local))
        result.extend(v for i in self.flexible_indices for v in by_atom[i])
        if not all(math.isfinite(v) for v in result):
            raise ValueError('Accumulated partition gradient exceeds finite range')
        return tuple(result)


def continue_partitioned_ray(motion, direction, measure, *, target_delta,
                             max_scale, max_evaluations, value_tolerance):
    """Reach one scalar change along a fixed parameter ray, without relaxation.

    ``measure`` receives complete ASU coordinates and must return a finite,
    continuous scalar over the declared bracket. The caller owns angular
    unwrapping, physical intent and native qualification. ``max_scale`` scales
    the supplied direction; it is not an atom-displacement limit. The motion's
    own bound remains active at every probe. No monotonicity, first-root or
    chemical-acceptance claim follows from bracketing a root.

    Use SciPy's bounded Brent root solver, not a geometry optimizer. Every actual
    measurement, including repeated endpoint/source checks, consumes the budget.
    A missing bracket, exhausted budget, unconverged root or changed measurement
    returns no parameters. Invalid inputs and coordinate-bound violations refuse.
    """
    if not isinstance(motion, PartitionedMotion) or not callable(measure):
        raise ValueError('Require explicit partitioned motion and scalar measurement')
    direction = motion.parameters(direction)
    if not any(direction):
        raise ValueError('Require a nonzero fixed parameter direction')
    for name,value in (('target_delta',target_delta),('max_scale',max_scale),('value_tolerance',value_tolerance)):
        if type(value) not in (int,float) or not math.isfinite(value) or (value == 0 if name=='target_delta' else value <= 0):
            raise ValueError('Invalid declared '+name)
    if type(max_evaluations) is not int or not 3 <= max_evaluations <= 10000:
        raise ValueError('Require a bounded scalar measurement budget')
    try:
        import scipy
        from scipy.optimize import brentq
    except ImportError as exc:
        raise RuntimeError('Scalar continuation requires NASolve[topology-fit]') from exc
    trace=[];cache={}
    result=dict(status='UNASSESSED',parameters=None,scale=None,observed_delta=None,
                evaluations=0,trace=trace,optimization=False,scientific_acceptance=False,
                solver='scipy.optimize.brentq',scipy_version=scipy.__version__)
    class LimitReached(RuntimeError):
        pass
    def evaluate(scale, *, repeat=False):
        if scale in cache and not repeat:return cache[scale]
        if len(trace)>=max_evaluations:raise LimitReached
        if not math.isfinite(scale) or not 0 <= scale <= max_scale:
            raise ValueError('Scalar continuation left the declared bracket')
        parameters=[scale*v for v in direction]
        points=motion.mask.expand(motion.displacements(parameters))
        value=measure(points)
        if type(value) not in (int,float) or not math.isfinite(value):
            raise ValueError('Require a finite scalar measurement')
        value=float(value);trace.append(dict(scale=scale,value=value,repeat=repeat))
        if not repeat:cache[scale]=value
        return value
    try:
        baseline=evaluate(0.);upper=evaluate(float(max_scale));target=baseline+target_delta
        if not math.isfinite(target) or target==baseline:
            raise ValueError('Target scalar exceeds finite range or loses the requested change')
        if (baseline<target and upper<target) or (baseline>target and upper>target):
            result['status']='TARGET_NOT_BRACKETED'
        else:
            scale,info=brentq(lambda x:evaluate(float(x))-target,0.,float(max_scale),
                xtol=1e-12,rtol=1e-14,maxiter=max_evaluations,full_output=True,disp=False)
            if not info.converged:
                result['status']='ROOT_NOT_CONVERGED'
            else:
                first=evaluate(float(scale));last=evaluate(float(scale),repeat=True)
                restored=evaluate(0.,repeat=True)
                if first!=last or restored!=baseline:
                    result['status']='MEASUREMENT_CHANGED'
                elif abs(last-target)>value_tolerance:
                    result['status']='TARGET_MISMATCH'
                else:
                    result.update(status='TARGET_REACHED',scale=float(scale),
                                  parameters=tuple(float(scale)*v for v in direction),
                                  observed_delta=last-baseline)
    except LimitReached:
        result['status']='EVALUATION_LIMIT'
    result['evaluations']=len(trace)
    return result
