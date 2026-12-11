"""Disjoint rigid cores and flexible Cartesian coordinates, without admission.

The caller owns atom identity, chemistry, crystal-image choices and the native
objective. This module only composes existing bounded motion arithmetic. It
neither infers pairs nor changes refinement or optimizer interfaces.
"""
from dataclasses import dataclass, field
import math

from .topostitch_transport import CoordinateMask, TaperedMotion, _vector, _dot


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


@dataclass(frozen=True)
class DisjointJoinRetraction:
    """Retain selected-reference lengths for explicit disjoint Cartesian joins.

    Each join is ``(atom_a, atom_b, original_length_A)``. Its reference length
    must agree with that independently supplied length within the declared
    tolerance. Correction retains the *reference* length, not an ideal length.
    With two flexible ends it keeps the proposed midpoint; with one flexible
    end it keeps the other exactly at its reference coordinate. Other atoms
    pass through unchanged. Shared endpoints and collapsed directions refuse.

    This is a coordinate map and analytic gradient pullback, not permission to
    move atoms, a chemistry check or an optimizer. It does not preserve adjacent
    angles, chirality or displacement caps. Recheck the corrected pose against
    the original physical mask and native geometry before accepting it. Explicit
    common-frame coordinates are required; symmetry images are not inferred.
    """
    reference: tuple
    flexible_indices: tuple
    joins: tuple
    original_tolerance_A: float = field(default=1e-8, kw_only=True)
    _rows: tuple = field(init=False, repr=False)

    @staticmethod
    def _coordinates(values):
        if not isinstance(values, (tuple, list)) or not values:
            raise ValueError('Require complete Cartesian coordinates')
        return tuple(_vector(p) for p in values)

    def __post_init__(self):
        reference = self._coordinates(self.reference)
        if not isinstance(self.flexible_indices, (tuple, list)):
            raise ValueError('Require explicit flexible atom indices')
        flexible = tuple(self.flexible_indices)
        if (any(type(i) is not int or not 0 <= i < len(reference) for i in flexible)
                or len(set(flexible)) != len(flexible)):
            raise ValueError('Require distinct valid flexible atom indices')
        tolerance = self.original_tolerance_A
        if type(tolerance) not in (int, float) or not math.isfinite(tolerance) or tolerance <= 0:
            raise ValueError('Require a finite positive original-length tolerance')
        if not isinstance(self.joins, (tuple, list)) or not self.joins:
            raise ValueError('Require explicit disjoint joins')
        rows = []; joins = []; seen = set()
        for join in self.joins:
            if not isinstance(join, (tuple, list)) or len(join) != 3:
                raise ValueError('Require two join indices and original length')
            a, b, original = join
            if (any(type(i) is not int or not 0 <= i < len(reference) for i in (a, b))
                    or a == b or a in seen or b in seen):
                raise ValueError('Require disjoint valid join endpoints')
            ma, mb = a in flexible, b in flexible
            if not (ma or mb):
                raise ValueError('Each join needs a flexible endpoint')
            if type(original) not in (int, float) or not math.isfinite(original) or original <= 0:
                raise ValueError('Require finite positive original join lengths')
            vector = _vector(tuple(x-y for x, y in zip(reference[a], reference[b])))
            length = math.hypot(*vector)
            if not math.isfinite(length) or length <= 1e-12:
                raise ValueError('Collapsed reference join direction')
            if abs(length-original) > tolerance:
                raise ValueError('Reference join is outside original length gate')
            rows.append((a, b, ma, mb, length, tuple(v/length for v in vector)))
            joins.append((a, b, float(original))); seen.update((a, b))
        object.__setattr__(self, 'reference', reference)
        object.__setattr__(self, 'flexible_indices', flexible)
        object.__setattr__(self, 'joins', tuple(joins))
        object.__setattr__(self, 'original_tolerance_A', float(tolerance))
        object.__setattr__(self, '_rows', tuple(rows))

    def _proposal(self, points):
        p = self._coordinates(points)
        if len(p) != len(self.reference):
            raise ValueError('Complete Cartesian coordinate count changed')
        directions = []
        for a, b, ma, mb, length, _ in self._rows:
            if any(not mobile and p[i] != self.reference[i] for i, mobile in ((a, ma), (b, mb))):
                raise ValueError('Held join endpoint moved')
            vector = _vector(tuple(x-y for x, y in zip(p[a], p[b])))
            radius = math.hypot(*vector)
            if not math.isfinite(radius) or radius <= 1e-12*length:
                raise ValueError('Collapsed or nonfinite join direction')
            directions.append((radius, tuple(v/radius for v in vector)))
        return p, directions

    def apply(self, points):
        """Return corrected coordinates; never mutate caller-owned values."""
        p, directions = self._proposal(points); out = list(p)
        for (a, b, ma, mb, length, u0), (_, unit) in zip(self._rows, directions):
            change = tuple(length*(u-v) for u, v in zip(unit, u0))
            if ma and mb:
                centre = tuple(.5*(x-r)+.5*(y-s) for x, r, y, s in
                               zip(p[a], self.reference[a], p[b], self.reference[b]))
                out[a] = _vector(tuple(r+(c+.5*d) for r, c, d in zip(self.reference[a], centre, change)))
                out[b] = _vector(tuple(r+(c-.5*d) for r, c, d in zip(self.reference[b], centre, change)))
            elif ma:
                out[a] = _vector(tuple(r+d for r, d in zip(self.reference[a], change)))
            else:
                out[b] = _vector(tuple(r-d for r, d in zip(self.reference[b], change)))
        return tuple(out)

    def pullback(self, points, gradients):
        """Pull full corrected-coordinate gradients back to proposed coordinates.

        Held join endpoint gradients are zero. Unrelated atoms pass through;
        the owning motion mask subsequently projects into its movable order.
        Radial join directions are null modes, not invertible degrees of freedom.
        """
        p, directions = self._proposal(points); g = self._coordinates(gradients)
        if len(g) != len(p):
            raise ValueError('Require complete Cartesian gradients')
        out = list(g)
        for (a, b, ma, mb, length, _), (radius, u) in zip(self._rows, directions):
            def tangent(v):
                dot = _dot(u, v)
                return _vector(tuple((length/radius)*(x-dot*y) for x, y in zip(v, u)))
            if ma and mb:
                common = tuple(.5*x+.5*y for x, y in zip(g[a], g[b]))
                relative = tangent(tuple(.5*x-.5*y for x, y in zip(g[a], g[b])))
                out[a] = _vector(tuple(x+y for x, y in zip(common, relative)))
                out[b] = _vector(tuple(x-y for x, y in zip(common, relative)))
            elif ma:
                out[a] = tangent(g[a]); out[b] = (0., 0., 0.)
            else:
                out[b] = tangent(g[b]); out[a] = (0., 0., 0.)
        return tuple(out)


@dataclass(frozen=True)
class AnchoredJoinRetraction:
    """Retain independent flexible-to-anchor lengths while anchors may move.

    Joins are directed ``(flexible_atom, anchor_atom, original_length_A)``.
    Each flexible endpoint occurs once; an anchor may support several endpoints
    but cannot belong to the flexible set. Anchors pass through unchanged, so a
    partition can carry them in a rigid core or keep them fixed. This map does
    not itself authorize anchor movement or enforce a physical displacement cap.
    All coordinates must already occupy one explicit Cartesian frame.
    """
    reference: tuple
    flexible_indices: tuple
    joins: tuple
    original_tolerance_A: float = field(default=1e-8, kw_only=True)
    _rows: tuple = field(init=False, repr=False)

    def __post_init__(self):
        reference = DisjointJoinRetraction._coordinates(self.reference)
        if not isinstance(self.flexible_indices, (tuple, list)):
            raise ValueError('Require explicit flexible atom indices')
        flexible = tuple(self.flexible_indices)
        if (any(type(i) is not int or not 0 <= i < len(reference) for i in flexible)
                or len(set(flexible)) != len(flexible)):
            raise ValueError('Require distinct valid flexible atom indices')
        tolerance = self.original_tolerance_A
        if type(tolerance) not in (int, float) or not math.isfinite(tolerance) or tolerance <= 0:
            raise ValueError('Require a finite positive original-length tolerance')
        if not isinstance(self.joins, (tuple, list)) or not self.joins:
            raise ValueError('Require explicit anchored joins')
        rows = []; joins = []; seen = set()
        for join in self.joins:
            if not isinstance(join, (tuple, list)) or len(join) != 3:
                raise ValueError('Require flexible index, anchor index and original length')
            a, b, original = join
            if (any(type(i) is not int or not 0 <= i < len(reference) for i in (a, b))
                    or a not in flexible or b in flexible or a in seen):
                raise ValueError('Require independent flexible endpoints and nonflexible anchors')
            if type(original) not in (int, float) or not math.isfinite(original) or original <= 0:
                raise ValueError('Require finite positive original join lengths')
            vector = _vector(tuple(x-y for x, y in zip(reference[a], reference[b])))
            length = math.hypot(*vector)
            if not math.isfinite(length) or length <= 1e-12:
                raise ValueError('Collapsed reference join direction')
            if abs(length-original) > tolerance:
                raise ValueError('Reference join is outside original length gate')
            rows.append((a, b, length, tuple(v/length for v in vector)))
            joins.append((a, b, float(original))); seen.add(a)
        object.__setattr__(self, 'reference', reference)
        object.__setattr__(self, 'flexible_indices', flexible)
        object.__setattr__(self, 'joins', tuple(joins))
        object.__setattr__(self, 'original_tolerance_A', float(tolerance))
        object.__setattr__(self, '_rows', tuple(rows))

    def _proposal(self, points):
        p = DisjointJoinRetraction._coordinates(points)
        if len(p) != len(self.reference):
            raise ValueError('Complete Cartesian coordinate count changed')
        directions = []
        for a, b, length, _ in self._rows:
            vector = _vector(tuple(x-y for x, y in zip(p[a], p[b])))
            radius = math.hypot(*vector)
            if not math.isfinite(radius) or radius <= 1e-12*length:
                raise ValueError('Collapsed or nonfinite join direction')
            directions.append((radius, tuple(v/radius for v in vector)))
        return p, directions

    def apply(self, points):
        """Correct only independent flexible endpoints; carry every anchor exactly."""
        p, directions = self._proposal(points); out = list(p)
        for (a, b, length, u0), (_, u) in zip(self._rows, directions):
            out[a] = _vector(tuple(r+(anchor-base)+length*(unit-old)
                for r, anchor, base, unit, old in zip(self.reference[a], p[b], self.reference[b], u, u0)))
        return tuple(out)

    def pullback(self, points, gradients):
        """Accumulate endpoint forces onto shared anchors before rigid transport.

        With T=(l/r)(I-uu^T), endpoint force g contributes T g to its raw
        endpoint and (I-T)g to its anchor, in addition to the anchor's own force.
        Fixed-anchor forces are discarded only by the owning motion mask.
        """
        p, directions = self._proposal(points)
        g = DisjointJoinRetraction._coordinates(gradients)
        if len(g) != len(p):
            raise ValueError('Require complete Cartesian gradients')
        out = list(g)
        for (a, b, length, _), (radius, u) in zip(self._rows, directions):
            dot = _dot(u, g[a])
            tangent = _vector(tuple((length/radius)*(x-dot*y) for x, y in zip(g[a], u)))
            out[a] = tangent
            out[b] = _vector(tuple(current+(force-transverse)
                for current, force, transverse in zip(out[b], g[a], tangent)))
        return tuple(out)


@dataclass(frozen=True)
class JoinCorrectedMotion:
    """Compose a partition and explicit join correction under an original atom cap.

    ``motion.mask`` bounds construction relative to the stage reference.
    ``original_mask`` separately bounds the corrected physical pose relative to
    the original reference. Re-anchoring never resets that original allowance.
    Only corrected points are returned for scoring; no native callback is owned
    here. The caller still authenticates source identity, chemistry and images.
    """
    motion: PartitionedMotion
    retraction: DisjointJoinRetraction | AnchoredJoinRetraction
    original_mask: CoordinateMask

    def __post_init__(self):
        if (not isinstance(self.motion, PartitionedMotion)
                or not isinstance(self.retraction, (DisjointJoinRetraction, AnchoredJoinRetraction))
                or not isinstance(self.original_mask, CoordinateMask)):
            raise ValueError('Require explicit motion, join correction and original mask')
        stage = self.motion.mask; original = self.original_mask
        if (len(original.reference) != len(stage.reference)
                or set(original.indices) != set(stage.indices)):
            raise ValueError('Original and stage masks must cover the same atoms')
        if (self.retraction.reference != stage.reference
                or set(self.retraction.flexible_indices) != set(self.motion.flexible_indices)):
            raise ValueError('Join correction must share the exact stage and flexible atoms')
        original.displacements(stage.reference)  # Includes exact held anchors.
        for a, b, length in self.retraction.joins:
            if abs(math.dist(original.reference[a], original.reference[b])-length) > self.retraction.original_tolerance_A:
                raise ValueError('Join length differs from the original physical reference')

    def _poses(self, parameters):
        raw = self.motion.mask.expand(self.motion.displacements(parameters))
        corrected = self.retraction.apply(raw)
        self.motion.mask.displacements(corrected)
        self.original_mask.displacements(corrected)
        return raw, corrected

    def points(self, parameters):
        """Return only the corrected pose, checked against both coordinate masks.

        A raw construction outside the original ball may correct back inside;
        it must remain inside the stage envelope and is never returned to score.
        This is not the stricter raw-original check of older private adapters.
        """
        return self._poses(parameters)[1]

    def pullback(self, parameters, full_cartesian_gradient):
        """Pull full corrected-ASU forces to the partition's parameter order.

        The same corrected-pose guards apply even for zero forces. Accumulate
        symmetry-image forces into this ASU frame before calling this method.
        """
        raw, _ = self._poses(parameters)
        full = self.retraction.pullback(raw, full_cartesian_gradient)
        return self.motion.pullback(parameters, self.motion.mask.project(full))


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
