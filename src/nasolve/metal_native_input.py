"""Native-input review for an independently verified metal construction.

Keep ordinary ancestry, the declared metal addition and native model evidence
separate. Generic same-inventory backbone checks and historical workers retain
their meaning. This reader never allocates, selects or refines a checkpoint.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from .metal_checkpoint import KIND, _file, _reference, _need

POLICY_ID = 'source-backed-metal-native-input-v1'


def _registered_native_review(run, parent, hypothesis, model, receipt, supplements):
    from .postmr_lineage import read_postmr_construction
    from .cif_model_context import _local_backbone
    from .cif_registered_topology import validate_registered_model_topology
    from .cif_registered_preparation_context import derive_registered_preparation_context
    from .cif_phosphate_continuation import RegisteredContinuation, inspect_registered_backbone, _inherit_measured
    from .cif_prepared_backbone import _registered_partners, _native_candidate
    from .refinement_prepared_backbone import supplemental_inputs

    construction = read_postmr_construction(run)
    parent_model = _file(run, parent['model'], 'metal ordinary parent')
    _need(parent_model.read_bytes() == construction['model'].read_bytes(),
          'Metal native input currently requires the unchanged recorded Coot construction as its checked parent')
    preparation = json.loads(_file(run, parent['checked_preparation'], 'checked preparation').read_bytes())
    topology = preparation.get('checked_model_topology')
    _need(isinstance(topology, dict), 'Metal native review requires explicit registered topology')
    frozen_report = json.loads(_file(run, hypothesis['files']['report'], 'frozen metal report').read_bytes())
    validate_registered_model_topology(model, topology, frozen_report, run_directory=run)
    refs = topology['sources']
    paths = {key:_file(run, ref, 'metal registration '+key) for key,ref in refs.items()}
    context = derive_registered_preparation_context(model, topology['intent'], topology['components'],
        **{key:paths[key] for key in ('registration_model','registration','discovery','continuations')})
    registered = tuple(paths[key] for key in ('registration','discovery','continuations'))
    original = paths['registration_model']
    rows = inspect_registered_backbone(original, *registered)
    observed = [_inherit_measured(original, model,
        RegisteredContinuation(row['registered_continuation']['continuation_id'], *registered), row)
        for row in rows]
    local = _local_backbone(model, context['intent'], context['components'], review_open=True)
    old_local = _local_backbone(parent_model, context['intent'], context['components'], review_open=True)
    _need(local[1] == old_local[1] and set(local[3]) == set(old_local[3]),
          'Metal construction changed DNA connectivity or open ends')
    registration, partners = _registered_partners(observed, context['model_sha256'],
        local[0], local[1], local[3], context['protected_terminal_phosphates'])
    # Construction ancestry was proved by the held checkpoint's hypothesis
    # replay. This same-model call asks only whether the actual native input
    # has the complete registered backbone/reference terms. It must never be
    # presented as generic same-inventory Coot descent or a refined return.
    native = _native_candidate(model, model, receipt, registered, observed,
        local, context['intent'], context['components'])
    inherited = [_file(run, ref, 'metal inherited restraint') for ref in
        [*parent['restraints'], hypothesis['files']['restraints']]]
    captured = supplemental_inputs(receipt.parent, native['native_inputs'], model, inherited)
    _need(captured == tuple(path.read_bytes() for path in supplements),
          'Explicit supplements differ from the final native input order or bytes')
    _need(all((run/name).read_bytes() == data for name,data in construction['files'].items()),
          'Recorded Coot construction changed during metal native review')
    for key, ref in refs.items():
        _file(run, ref, 'final metal registration '+key)
    return dict(status='CONSTRUCTED_NATIVE_INPUTS_VERIFIED',
        native_input_role='verified metal construction',
        ordinary_parent_construction=dict(record_sha256=construction['report']['record_sha256'],
            model=deepcopy(parent['model']), relation='UNCHANGED_CHECKED_ORIGINAL'),
        registered_sources=deepcopy(refs), registration=registration,
        source_to_constructed_frame=[row['registered_continuation']['frame_transfer'] for row in observed],
        local_links=local[1], registered_partners=partners,
        protected_terminal_phosphates=context['protected_terminal_phosphates'],
        native_candidate=native, image_forces_applied=False, scientific_acceptance=False)


def review_metal_native_input(run, *, checkpoint, native_receipt, supplementary_phils=(), _registry=None):
    """Read final adapted inputs without promoting the held geometry.

    Supply an exact held metal checkpoint, a completed native capture and every
    additional PHIL in its explicit order. Native capture qualification does not
    authorize the supplements' scientific policy, an optimizer or image forces.
    The original checked parent must still be the recorded unchanged Coot model.
    All references are portable, checksummed and reopened through their owners.
    """
    from . import checkpoints as cp
    from .campaign_records import read_record
    from .metal.context import _metadata_snapshot
    run = cp.registry_path(Path(run)).parent.parent
    before = _metadata_snapshot(run)
    # A registry reader may reuse its already-verified held-input inventory.
    # Reentering read_registry here would recurse through a mixed child's proof.
    actual_run, registry = cp.read_registry(run) if _registry is None else (run, _registry)
    node = cp.resolve_checkpoint(registry, checkpoint)
    _need(actual_run == run and node['id'] == checkpoint and node.get('kind') == KIND
          and node.get('usable') is False, 'Require an exact held metal construction checkpoint')
    held_ref = node['metal_construction']
    held = read_record(_file(run, held_ref, 'held metal construction'))
    hypothesis = json.loads(_file(run, held['hypothesis'], 'verified metal hypothesis').read_bytes())
    parent = held['parent']
    model = _file(run, node['model'], 'constructed metal model')
    def explicit(value):
        path = Path(value).expanduser()
        return path if path.is_absolute() else run/path
    receipt = explicit(native_receipt)
    receipt_ref = _reference(run, receipt)
    _need(isinstance(supplementary_phils, (list, tuple)), 'Require explicit ordered supplemental PHIL paths')
    supplements = [explicit(value) for value in supplementary_phils]
    supplement_refs = [_reference(run, path) for path in supplements]
    _need(len({path.resolve() for path in supplements}) == len(supplements), 'Duplicate supplemental PHIL input')
    verified = _registered_native_review(run, parent, hypothesis, model, receipt, supplements)
    native = verified['native_candidate']
    _need(native['candidate_model_sha256'] == node['model']['sha256']
          and native['native_receipt_sha256'] == receipt_ref['sha256'],
          'Constructed model or native evidence differs from the declared capture')
    refs = [held_ref, held['hypothesis'], receipt_ref, held['native_receipt'],
        parent['model'], parent['observations'], parent['checked_preparation'],
        *parent['restraints'], *hypothesis['files'].values(), *supplement_refs,
        *held['experiment']['declaration']['sources'].values()]
    for reference in refs:
        _file(run, reference, 'final constructed native input')
    _need(_metadata_snapshot(run) == before, 'Ordinary metadata changed during metal native input review')
    return dict(schema_version=1, policy_id=POLICY_ID, status='METAL_NATIVE_INPUTS_VERIFIED_FOR_REVIEW',
        checkpoint=checkpoint, held_input=deepcopy(held_ref), ordinary_parent=deepcopy(parent),
        hypothesis=deepcopy(held['hypothesis']), model=deepcopy(node['model']),
        construction_delta=dict(verification='EXACT_HYPOTHESIS_REPLAY', sites=deepcopy(hypothesis['sites'])),
        native_input_role='verified metal construction', native_receipt=receipt_ref,
        supplementary_phils=supplement_refs, registered_native_review=verified,
        execution_ready=False, ordinary_refinement_admission=False, generic_coot_descent=False,
        image_forces_applied=False, refinement='NOT_RUN', scientific_acceptance='NOT_ASSESSED')
