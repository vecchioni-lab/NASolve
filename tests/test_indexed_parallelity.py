"""Live native array reads must not change the signed, historical force calculation."""
from copy import deepcopy
from types import ModuleType, SimpleNamespace as NS
import json

import pytest

from nasolve import cif_parallelity_kernel as module
from tests.test_cif_parallelity_kernel import Buffer, setup


class IndexedArray(list):
    def __iter__(self):
        raise AssertionError("Should use native element reads")


class Proxies(list):
    pass


class API:
    """Only the native implementation knows how to consume the raw objects."""

    def __init__(self, native):
        self.native = native
        self.sums = []
        self.orders = []

    @staticmethod
    def plain(p):
        return NS(**dict(vars(p), i_seqs=p.i_seqs[:], j_seqs=p.j_seqs[:]))

    def parallelity(self, *, sites_cart, proxy):
        self.orders.append(proxy.i_seqs[:])
        row = self.native.parallelity(sites_cart=sites_cart, proxy=self.plain(proxy))
        return NS(residual=row.residual, gradients=lambda: IndexedArray(row.gradients()))

    def parallelity_proxy(self, *, i_seqs, j_seqs, proxy):
        assert type(i_seqs) is type(j_seqs) is IndexedArray
        return NS(**dict(vars(proxy), i_seqs=i_seqs, j_seqs=j_seqs))

    def parallelity_residual_sum(self, *, sites_cart, proxies, gradient_array):
        self.sums.append(proxies)
        return self.native.parallelity_residual_sum(sites_cart, [self.plain(p) for p in proxies], gradient_array)


def live(monkeypatch):
    points, p, base, flex = setup()
    api = API(base)
    monkeypatch.setattr(module, '_indexed_types', lambda: (IndexedArray, IndexedArray, Proxies), raising=False)
    return points, p, base, flex, api


def native(p):
    return NS(**dict(vars(p), i_seqs=IndexedArray(p.i_seqs), j_seqs=IndexedArray(p.j_seqs)))


@pytest.mark.parametrize('mode', ['force', 'none', 'empty'])
def test_both_orientations_and_native_sums_are_preserved(monkeypatch, mode):
    points, p, base, flex, api = live(monkeypatch)
    q = deepcopy(p)
    q.i_seqs = [0, 1, 4]
    planes = [p, q, p]
    proxies = Proxies(map(native, planes))
    sites = Buffer(points)
    src = {'force': Buffer([(.3, .4, .5)] * len(points)), 'none': None, 'empty': Buffer([])}
    old, new = deepcopy(src[mode]), deepcopy(src[mode])
    ref = module.ParallelityKernel(base, flex)
    trial = module.ParallelityKernel(api, flex)
    before = module.parallelity_parameters(planes, site_count=len(points))
    expect = ref(sites_cart=sites, proxies=planes, gradient_array=old)
    assert module.parallelity_parameters(proxies, site_count=len(points)) == before
    actual = trial(sites_cart=sites, proxies=proxies, gradient_array=new)
    assert actual.hex() == expect.hex() and new == old and sites == points
    assert api.orders == [idx for a in planes for idx in (a.i_seqs, a.j_seqs)]
    assert len(api.sums) == 2 and all(x is proxies for x in api.sums)
    assert trial.statistics() == ref.statistics()


@pytest.mark.parametrize('defect', ['index', 'symmetry', 'weight', 'gradient', 'residual'])
def test_live_change_rechecked_without_partial_writes(monkeypatch, defect):
    points, p, base, flex, api = live(monkeypatch)
    proxies = Proxies([native(p)])
    kernel = module.ParallelityKernel(api, flex)
    buffer = Buffer([(.3, .4, .5)] * len(points))
    kernel(sites_cart=Buffer(points), proxies=proxies, gradient_array=buffer)
    saved = deepcopy(buffer)
    if defect == 'index':
        proxies[0].i_seqs[0] = len(points)
    elif defect == 'symmetry':
        proxies[0].sym_ops = ['x+1,y,z']
    elif defect == 'weight':
        proxies[0].weight = -1.
    else:
        base.defect = defect
    with pytest.raises(ValueError):
        kernel(sites_cart=Buffer(points), proxies=proxies, gradient_array=buffer)
    assert buffer == saved and kernel.statistics()['successful_calls'] == 1
    if defect in ('index', 'symmetry', 'weight'):
        assert len(api.sums) == 2


def test_unsupported_container_keeps_standard_iterator(monkeypatch):
    points, p, base, flex, _ = live(monkeypatch)
    class Other(list):
        def __getitem__(self, key):
            raise AssertionError('unrecognized array must use its iterator')
    p.i_seqs = Other(p.i_seqs)
    assert module.parallelity_parameters([p], site_count=len(points))[0]['i_seqs'] == list(p.i_seqs)
    kernel = module.ParallelityKernel(base, flex)
    kernel(sites_cart=Buffer(points), proxies=[p], gradient_array=None)
    assert kernel.statistics()['successful_calls'] == 1


def test_round_local_sources_are_still_the_certified_original(monkeypatch, tmp_path):
    from nasolve import refinement_parallelity as runtime
    from hashlib import sha256
    from pathlib import Path
    for policy in runtime._CHEMISTRY_POLICIES:
        original = runtime._code(policy)
        assert {k:sha256(v).hexdigest() for k,v in original.items()} == runtime._expected_code(policy)
    frozen = 'refinement-runtime-plane-kernel.json'
    source = Path(runtime.__file__).parent/'data'/frozen
    value = json.loads(source.read_bytes())
    value['cif_parallelity_kernel.py'] += '# altered'
    old = Path.read_text
    monkeypatch.setattr(Path, 'read_text', lambda self,*a,**kw:
        json.dumps(value) if self == source else old(self,*a,**kw))
    with pytest.raises(ValueError, match='qualified runtime'):
        runtime._code()


@pytest.mark.parametrize('mismatch', ['missing', 'unreadable', 'arrays', 'geometry', None])
def test_only_the_verified_binary_pair_enables_positional_reads(tmp_path, monkeypatch, mismatch):
    import sys
    from hashlib import sha256

    arrays = ModuleType('scitbx_array_family_flex_ext')
    geometry = ModuleType('cctbx_geometry_restraints_ext')
    arrays.size_t, arrays.vec3_double = IndexedArray, tuple
    geometry.shared_parallelity_proxy = Proxies
    for lib, label, pin in ((arrays, 'arrays', '_ARRAY_SHA'), (geometry, 'geometry', '_GEOMETRY_SHA')):
        blob = tmp_path / label
        lib.__file__ = str(blob)
        monkeypatch.setattr(module, pin, sha256(label.encode()).hexdigest())
        if mismatch != 'unreadable':
            blob.write_bytes(b'other' if mismatch == label else label.encode())
        monkeypatch.setitem(sys.modules, lib.__name__, lib)
    if mismatch == 'missing':
        monkeypatch.delitem(sys.modules, arrays.__name__)
    expected = (IndexedArray, tuple, Proxies) if mismatch is None else None
    assert module._indexed_types() == expected


def test_live_reader_rechecks_valid_changed_memberships_and_weights(monkeypatch):
    points, p, base, flex, api = live(monkeypatch)
    trial = module.ParallelityKernel(api, flex)
    reference = module.ParallelityKernel(base, flex)
    a = Buffer([(.3, .4, .5)] * len(points))
    b = deepcopy(a)
    planes = Proxies([native(p)])
    for changed in (False, True):
        if changed:
            p.i_seqs = [0, 1, 4]
            p.weight *= 2
            planes[0] = native(p)
        v = trial(sites_cart=Buffer(points), proxies=planes, gradient_array=a)
        u = reference(sites_cart=Buffer(points), proxies=[p], gradient_array=b)
        assert u.hex() == v.hex() and a == b
        assert api.orders[-2:] == [p.i_seqs, p.j_seqs]
        assert module.parallelity_parameters(planes, site_count=len(points))[0]['weight'] == p.weight


def test_original_request_bypasses_native_detection_and_preserves_statistics(monkeypatch, capsys):
    import sys

    points, p, base, flex = setup()
    kernel = module.ParallelityKernel(base, flex)
    monkeypatch.setenv('NASOLVE_PLANE_READS', 'original')
    for key in ('scitbx_array_family_flex_ext', 'cctbx_geometry_restraints_ext'):
        monkeypatch.setitem(sys.modules, key, ModuleType(key))
    def unexpected(*args):
        pytest.fail('Explicit original reads must not inspect the binary pair')
    monkeypatch.setattr(module, '_verified_types', unexpected)
    for _ in range(2):
        kernel(sites_cart=Buffer(points), proxies=[p], gradient_array=None)
    output = capsys.readouterr()
    assert output.out == ''
    assert output.err.count('NASolve plane reads original (requested)') == 1
    assert set(kernel.statistics()) == {'policy_id', 'successful_calls', 'gradient_calls',
                                        'energy_only_calls', 'maximum_proxy_count'}


def test_realized_modes_reported_once_each_to_worker_log(monkeypatch, capsys):
    points, p, base, flex = setup()
    monkeypatch.delenv('NASOLVE_PLANE_READS', raising=False)
    monkeypatch.setattr(module, '_indexed_types', lambda: (list, list, Proxies))
    kernel = module.ParallelityKernel(base, flex)
    for proxies in (Proxies(), Proxies([p]), Proxies([p]), [p]):
        kernel(sites_cart=Buffer(points), proxies=proxies, gradient_array=None)
    output = capsys.readouterr()
    assert output.out == ''
    assert output.err.count('NASolve plane reads indexed') == 1
    assert output.err.count('NASolve plane reads original') == 1


def test_unknown_read_mode_refused_before_native_calls(monkeypatch):
    points, p, base, flex = setup()
    monkeypatch.setenv('NASOLVE_PLANE_READS', 'unverified')
    kernel = module.ParallelityKernel(base, flex)
    with pytest.raises(ValueError, match='NASOLVE_PLANE_READS'):
        kernel(sites_cart=Buffer(points), proxies=[p], gradient_array=None)
    assert kernel.statistics()['successful_calls'] == 0
