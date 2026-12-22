"""Explicit callable for complete native parallelity force accumulation.

This module never installs a hook. A caller must own and qualify the native
process, bind the exact native implementation, and restore any temporary binding.
No ordinary refinement option or automatic compatibility policy is implied.
"""
from functools import lru_cache
from hashlib import sha256
import math
import os
from pathlib import Path
import sys
from types import SimpleNamespace

from .cif_parallelity_correction import correct_parallelity_gradient

POLICY_ID = 'native-parallelity-kernel-adapter-v1'


# This is a read optimization for two CCTBX array classes. Leave the
# standalone correction (also copied into qualified geometry jobs) intact.
_ARRAY_SHA = '66d98dc54e059bbb0964471070942e3ba88619429c0f40f47cb934a92960e10e'
_GEOMETRY_SHA = '496677a82712ef7e8488ef675b98d0bb4f06741c12489f8a3d5fc15058b7612c'


@lru_cache(maxsize=1)
def _verified_types(arrays, geometry):
    # Cache only the identity of the loaded binary pair. Never store a
    # restraint, an atom index, a coordinate or a force between calls.
    try:
        for module, expected in ((arrays, _ARRAY_SHA), (geometry, _GEOMETRY_SHA)):
            if sha256(Path(module.__file__).read_bytes()).hexdigest() != expected:
                return None
        return arrays.size_t, arrays.vec3_double, geometry.shared_parallelity_proxy
    except (AttributeError, OSError, TypeError):
        return None


def _read_mode():
    mode = os.environ.get('NASOLVE_PLANE_READS', 'auto')
    if mode not in ('auto', 'original'):
        raise ValueError('NASOLVE_PLANE_READS must be auto or original')
    return mode


def _indexed_types():
    if _read_mode() == 'original':
        return None
    # Do not import scientific dependencies during ordinary NASolve startup.
    arrays = sys.modules.get('scitbx_array_family_flex_ext')
    geometry = sys.modules.get('cctbx_geometry_restraints_ext')
    if arrays is not None and geometry is not None:
        return _verified_types(arrays, geometry)
    return None


def _read(values, expected):
    if type(values) is expected:
        return [values[i] for i in range(len(values))]
    return list(values)


class _Plane:
    """Let the existing validator read the two native arrays by position."""

    def __init__(self, proxy, index_type):
        self.raw = proxy
        self.i_seqs = _read(proxy.i_seqs, index_type)
        self.j_seqs = _read(proxy.j_seqs, index_type)

    def __getattr__(self, field):
        return getattr(self.raw, field)


class _IndexedReads:
    """Expose only faster reads to the original two-orientation correction.

    Forward both native sums with the actual, ordered container and evaluate
    each individual restraint with its original native proxy. The native copy
    constructor still provides the second orientation and all its metadata.
    """

    def __init__(self, api, proxies, kinds):
        self.api = api
        self.original = proxies
        self.indices, self.vectors, _ = kinds
        self.planes = [_Plane(proxy, self.indices) for proxy in proxies]

    def parallelity(self, *, sites_cart, proxy):
        native = self.api.parallelity(sites_cart=sites_cart, proxy=proxy.raw)
        return SimpleNamespace(residual=native.residual,
                               gradients=lambda: _read(native.gradients(), self.vectors))

    def parallelity_proxy(self, *, i_seqs, j_seqs, proxy):
        if i_seqs is not proxy.j_seqs or j_seqs is not proxy.i_seqs:
            raise ValueError('Expected the reverse order of the same native plane')
        p = proxy.raw
        swapped = self.api.parallelity_proxy(i_seqs=p.j_seqs, j_seqs=p.i_seqs, proxy=p)
        return _Plane(swapped, self.indices)

    def parallelity_residual_sum(self, *, sites_cart, proxies, gradient_array):
        if proxies is not self.planes:
            raise ValueError('Changed plane collection during correction')
        return self.api.parallelity_residual_sum(
            sites_cart=sites_cart, proxies=self.original, gradient_array=gradient_array)


def parallelity_parameters(proxies, *, site_count):
    """Copy every consumed parameter for the supported Cartesian interface.

    Preserve ordered memberships, repeated restraints and shared atoms. Missing
    fields are unsupported, not assumed native defaults. The returned plain rows
    may be recorded with a caller's exact atom ordering and source identity; they
    do not themselves qualify a native version or approve chemical targets.
    """
    if type(site_count) is not int or site_count < 0:
        raise ValueError('Require a nonnegative native site count')
    kinds = _indexed_types()
    index_type = kinds[0] if kinds is not None and type(proxies) is kinds[2] else None
    rows = []
    try:
        for proxy in proxies:
            row = {key: _read(getattr(proxy, key), index_type) for key in ('i_seqs', 'j_seqs')}
            for indices in (row['i_seqs'], row['j_seqs']):
                if (len(indices) < 3
                        or any(type(i) is not int or not 0 <= i < site_count for i in indices)
                        or len(set(indices)) != len(indices)):
                    raise ValueError('Require unambiguous plane indices')
            for key in ('weight', 'target_angle_deg', 'slack', 'limit'):
                value = getattr(proxy, key)
                if type(value) not in (int, float) or not math.isfinite(value):
                    raise ValueError('Require finite native plane parameters')
                row[key] = value
            # These bounds are the native proxy constructor contract, not new
            # scientific acceptance thresholds or target retuning.
            if row['weight'] <= 0 or not 0 <= row['slack'] <= 90 or row['limit'] < 1:
                raise ValueError('Invalid native plane parameter bounds')
            row['top_out'], row['origin_id'] = proxy.top_out, proxy.origin_id
            if (type(row['top_out']) is not bool or type(row['origin_id']) is not int
                    or not 0 <= row['origin_id'] <= 255):
                raise ValueError('Invalid native plane mode or origin')
            sym_ops = proxy.sym_ops
            row['sym_ops'] = None if sym_ops is None else list(sym_ops)
            if row['sym_ops']:
                raise ValueError('Symmetry-bearing plane correction is unsupported')
            rows.append(row)
    except (AttributeError, TypeError) as exc:
        raise ValueError('Incomplete native parallelity interface') from exc
    return rows


class ParallelityKernel:
    """Preserve the native score and add checked forces to the supplied buffer.

    Only the keyword Cartesian interface is supported. Unit-cell/symmetry planes
    need another implementation. The existing both-first-planes correction owns
    proxy validation and numerical semantics; historical correction bytes stay
    unchanged. Counters are process-local observations, not execution receipts.
    """

    def __init__(self, gr, flex):
        self._flex = flex
        self._api = SimpleNamespace(**{name: getattr(gr, name) for name in (
            'parallelity', 'parallelity_proxy', 'parallelity_residual_sum')})
        if not all(callable(fn) for fn in vars(self._api).values()):
            raise ValueError('Require the explicit native parallelity interfaces')
        self._gradient_calls = self._energy_calls = self._max_proxies = 0
        self._reported_reads = set()

    def statistics(self):
        return dict(policy_id=POLICY_ID,
                    successful_calls=self._gradient_calls + self._energy_calls,
                    gradient_calls=self._gradient_calls,
                    energy_only_calls=self._energy_calls,
                    maximum_proxy_count=self._max_proxies)

    def __call__(self, *, sites_cart, proxies, gradient_array, unit_cell=None):
        if unit_cell is not None:
            raise ValueError('Unit-cell parallelity kernel is unsupported')
        count = len(sites_cart)
        points = [list(p) for p in sites_cart]
        if any(len(p) != 3 or not all(math.isfinite(x) for x in p) for p in points):
            raise ValueError('Require complete finite Cartesian sites')
        if gradient_array is not None and len(gradient_array) not in (0, count):
            raise ValueError('Incomplete caller gradient buffer')
        gradients = gradient_array is not None and len(gradient_array) != 0
        if gradients and (gradient_array is sites_cart or gradient_array.id() == sites_cart.id()):
            raise ValueError('Sites and gradients must have separate storage')
        incoming = list(gradient_array.as_double()) if gradients else []
        if not all(math.isfinite(x) for x in incoming):
            raise ValueError('Nonfinite incoming gradient')
        # Validate indices and the complete native parameter interface before
        # entering compiled code, which cannot safely inspect malformed indices.
        parallelity_parameters(proxies, site_count=count)
        # Never allow a failed native call/check to partially modify forces that
        # earlier restraints already added to the caller's array.
        buffer = self._flex.vec3_double(count, (0., 0., 0.))
        target = float(self._api.parallelity_residual_sum(
            sites_cart=sites_cart, proxies=proxies, gradient_array=buffer))
        if not math.isfinite(target):
            raise ValueError('Nonfinite native parallelity target')
        kinds = _indexed_types()
        indexed = count > 0 and kinds is not None and type(proxies) is kinds[2] and len(proxies) > 0
        if count and len(proxies) and indexed not in self._reported_reads:
            # Keep machine stdout and the exact, versioned statistics schema
            # unchanged. A worker can encounter more than one container type.
            if indexed:
                path = 'indexed (verified CCTBX arrays)'
            elif _read_mode() == 'original':
                path = 'original (requested)'
            else:
                path = 'original (compatibility)'
            if sys.stderr is not None:
                print('NASolve plane reads ' + path, file=sys.stderr, flush=True)
            self._reported_reads.add(indexed)
        if count:
            api = _IndexedReads(self._api, proxies, kinds) if indexed else self._api
            corrected = correct_parallelity_gradient(
                api, self._flex, api.planes if indexed else proxies, points, list(buffer.as_double()),
                native_residual=target, plane_order_safe=True)['gradient']
        elif len(proxies) or target != 0.:
            raise ValueError('Nonempty parallelity on an empty model')
        else:
            corrected = []
        if gradients:
            values = [math.fsum((a, b)) for a, b in zip(incoming, corrected)]
            if len(values) != 3*count or not all(math.isfinite(x) for x in values):
                raise ValueError('Invalid accumulated parallelity gradient')
            complete = self._flex.vec3_double([values[i:i+3] for i in range(0, len(values), 3)])
            gradient_array.set_selected(self._flex.size_t(range(count)), complete)
            self._gradient_calls += 1
        else:
            self._energy_calls += 1
        self._max_proxies = max(self._max_proxies, len(proxies))
        return target
