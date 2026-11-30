"""Shared return observation cannot imply ordinary parent admission."""
from unittest.mock import patch

import pytest

from . import test_refinement_mixed_parent as fixture

pytestmark=pytest.mark.skipif(not fixture.NATIVE,reason='Explicit native libraries required')


def test_source_guard_return_does_not_impersonate_an_ordinary_parent():
    from nasolve.refinement_mixed_source_guard import SourceMixedGuard
    from nasolve.refinement_mixed_observation import observe_source_return
    case=fixture.NativeParent();case.setUp()
    try:
        bound=case.bind();driver,hooks,_=case.scene()
        guard=SourceMixedGuard(bound._scope,bound._diffraction,source=bound._source,
            crystal=bound._crystal,recheck=bound._recheck,**bound._runtime)
        with patch('nasolve.refinement_mixed_runtime._native_bindings',return_value=(hooks,{},lambda:None)):
            with guard:driver.initialize();guard.finish(driver,dry_run=True)
        result=observe_source_return(driver,guard=guard)
        assert result['exact_returned_driver'] and result['callbacks_restored']
        assert 'checkpoint_id' not in result and 'checkpoint_adoption' not in result
        with pytest.raises(ValueError,match='parent-bound guard'):
            bound.observe_return(driver,guard=guard)
        atom=case.xs.scatterers()[0];atom.site=tuple(v+.001 for v in atom.site)
        with pytest.raises(ValueError,match='completed guard state'):observe_source_return(driver,guard=guard)
    finally:case.doCleanups()
