"""Read the exact completed source-bound driver after native hooks restore.

The source owner authenticates ancestry; written output, process closure and
scientific acceptance remain separate. This observer never launches or exports.
"""
from copy import deepcopy
import os

from .refinement_parameter_native import observe_model
from .refinement_diffraction_observation import observe_diffraction
from .refinement_mixed_source_guard import SourceMixedGuard


def observe_source_return(driver, *, guard):
    """Observe one same-process completed return without allowing further motion."""
    def need(value, message):
        if not value:
            raise ValueError(message)

    need(isinstance(guard, SourceMixedGuard), 'Return requires a source-bound mixed guard')
    record = guard.summary()
    need(record['status'] == 'OBSERVED' and record['bindings_restored'] is True
         and guard._finished and guard._pid == os.getpid(),
         'Return requires completed guard exit with restored callbacks in this process')
    need(driver is guard._driver, 'Return requires the exact observed driver')
    need(all(getattr(cls, name) is guard._originals[role]
             for role, (cls, name) in guard._hooks.items()),
         'Native callback changed after guard exit')
    guard._verify()
    guard._source_recheck()
    fm = driver.fmodels.fmodel_xray()
    need(driver.fmodels.fmodel_neutron() is None, 'Unexpected returned neutron model')
    need(type(driver.params.main.nproc) is int and driver.params.main.nproc == 1,
         'Returned process policy changed')
    current = observe_model(guard.scope, driver.model, fm, driver.params)
    need(current == record['final'], 'Returned atomic state differs from the completed guard state')
    need(driver.iparams.refinement.dry_run is record['dry_run'], 'Returned execution mode changed')
    need(record['dry_run'] or driver.macro_cycle == record['macro_cycles'] == driver.params.main.number_of_macro_cycles,
         'Returned macrocycle count changed')
    diffraction = observe_diffraction(guard.diffraction, fm,
                                     cell_roundoff_ulps=guard._cell_roundoff_ulps)
    guard._target(fm, fm.target_functor(alpha_beta=fm.alpha_beta()))
    guard._source_recheck()
    guard._verify()
    need(guard.summary() == record, 'Post-exit observation changed guard evidence')
    return deepcopy(dict(state=current, diffraction=diffraction, dry_run=record['dry_run'],
        macro_cycles=record['macro_cycles'], callbacks_restored=True, exact_returned_driver=True))
