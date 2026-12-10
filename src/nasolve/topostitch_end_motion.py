"""Signed relative pose of two explicitly framed, imaged DNA ends.

Frames already share one Cartesian crystal frame. This pure observer has no
topology, image, partner-selection or repair authority. The caller owns the
axis/radial definitions and supplies their convention explicitly.
"""
from __future__ import annotations

import math


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _vec(values):
    if (not isinstance(values, (tuple, list)) or len(values) != 3
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in values)):
        raise ValueError('Require three finite Cartesian values')
    return tuple(float(v) for v in values)


def _frame(frame):
    try:
        result = {key: _vec(frame[key]) for key in ('origin', 'x', 'y', 'z')}
    except (KeyError, TypeError) as exc:
        raise ValueError('Require origin and three explicit frame axes') from exc
    axes = [result[key] for key in ('x', 'y', 'z')]
    if (any(abs(_dot(a, b) - (i == j)) > 1e-7
            for i, a in enumerate(axes) for j, b in enumerate(axes))
            or _dot(_cross(*axes[:2]), axes[2]) < 1 - 1e-7):
        raise ValueError('Require a proper orthonormal frame; no silent normalization')
    return result


def describe_end_frame_offset(source, target_image, *, convention):
    """Report separation and shortest-swing signed twist without fitting atoms.

    Both z axes point outward, so the target facing direction is -z. The unique
    shortest proper rotation brings that direction onto source z. Then measure
    target x relative to source x about source z. Antipodal facing axes have no
    unique swing/twist split and return an explicitly unavailable twist.
    x must be a chemically labelled radial vector, not an unoriented plane line.

    These are raw relative coordinates, not residuals from an ideal connection.
    A matching end-length/register reference is needed to infer how much twist
    or axial motion would repair an interface. Tilt is an endpoint mismatch;
    it does not by itself establish a bend or its location. Reciprocal reporting
    can change signed projections. No threshold classifies repairability.
    """
    if not isinstance(convention, str) or not convention.strip():
        raise ValueError('Require the caller frame convention')
    a, b = _frame(source), _frame(target_image)
    delta = tuple(y-x for x, y in zip(a['origin'], b['origin']))
    local = [_dot(delta, a[key]) for key in ('x', 'y', 'z')]
    reverse = [_dot(tuple(-v for v in delta), b[key]) for key in ('x', 'y', 'z')]
    u, v = tuple(-value for value in b['z']), a['z']
    cosine = max(-1., min(1., _dot(u, v)))
    axis = _cross(u, v)
    twist = transported = None
    if cosine > -1 + 1e-12:  # Numerical degeneracy, not a chemical cutoff.
        # Rodrigues' shortest rotation I+[u×v]+[u×v]^2/(1+u·v).
        radial = b['x']
        first = _cross(axis, radial)
        second = _cross(axis, first)
        transported = tuple(radial[i] + first[i] + second[i]/(1+cosine) for i in range(3))
        twist = math.degrees(math.atan2(
            _dot(a['z'], _cross(a['x'], transported)), _dot(a['x'], transported)))
    return dict(
        kind='topostitch-end-frame-offset', schema_version=1, convention=convention,
        source_frame={key: list(value) for key, value in a.items()},
        target_image_frame={key: list(value) for key, value in b.items()},
        separation_vector_angstrom=list(delta), separation_angstrom=math.hypot(*delta),
        source_components_angstrom=dict(radial=local[0], tangential=local[1], axial=local[2]),
        source_lateral_angstrom=math.hypot(*local[:2]),
        target_components_angstrom=dict(radial=reverse[0], tangential=reverse[1], axial=reverse[2]),
        target_lateral_angstrom=math.hypot(*reverse[:2]),
        facing_axis_angle_degrees=math.degrees(math.acos(cosine)),
        transported_target_radial=list(transported) if transported is not None else None,
        signed_twist_after_axis_alignment_degrees=twist,
        twist_status='OBSERVED' if twist is not None else 'UNDEFINED_ANTIPODAL_FACING_AXES',
        ideal_connection_reference=None, repair_error_evaluated=False,
        scientific_acceptance=False, runtime_authority=False)
