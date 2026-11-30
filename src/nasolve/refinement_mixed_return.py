"""Post-exit observation of an existing mixed guard's exact returned driver.

No replay, file export, process-closure proof or checkpoint adoption. The numbered
owner separately binds synchronized written output and its frozen command.
"""
from copy import deepcopy
from .refinement_parameter_scope import scope_digest
from .refinement_mixed_observation import observe_source_return

POLICY_ID = 'ordinary-mixed-return-observation-v1'


def observe_return(parent, driver, *, guard):
    """Verify the same completed state after callbacks restore; do not alter it.

    Permitted XYZ/B motion during refinement is not permission to change the
    returned state after finish. Compare its full-precision digest exactly, then
    reuse source/witness/target checks and revalidate ordinary parent ancestry.
    This observation is call-local evidence for the existing output owner.
    """
    from .refinement_mixed_parent import _ParentGuard, _need
    _need(isinstance(guard, _ParentGuard) and guard._parent is parent,
          'Return requires this exact parent-bound guard')
    observed = observe_source_return(driver, guard=guard)
    record = guard.summary()
    result = dict(schema_version=1, policy_id=POLICY_ID, status='OBSERVED_NOT_ADOPTED',
        checkpoint_id=parent._receipt['checkpoint_id'], parent_request=parent._receipt['request'],
        parent_binding_sha256=scope_digest(parent.receipt()), guard_sha256=scope_digest(record),
        sources=parent._receipt['sources'], derived_policy_sha256=parent._receipt['composition']['result_sha256'],
        **observed, parent_sources_unchanged=True,
        written_output='SEPARATE_OWNER_REQUIRED', process_closure='SEPARATE_OWNER_REQUIRED',
        scientific_approval='NOT_RUN', checkpoint_adoption=False)
    return deepcopy(result)
