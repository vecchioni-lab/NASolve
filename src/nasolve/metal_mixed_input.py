"""Bind held metal construction inputs to existing mixed numerical owners.

This explicit input policy does not make the held model usable, allocate a
numbered round, apply image forces or observe an accepted refinement return.
Generic same-model parent admission and historical workers remain unchanged.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace

from .campaign_records import read_record
from .metal_checkpoint import _file, _reference, _need
from .metal_native_input import review_metal_native_input
from .metal.context import _metadata_snapshot, parse_pdb
from .metal.binding import AtomKey
from .refinement_mixed_parent import _fields
from .refinement_parameter_scope import ParameterScope, scope_digest
from .refinement_parameter_files import rebind_miller_files
from .refinement_parameter_composition import compose_parameters
from .refinement_diffraction_source import read_source_arrays
from .refinement_diffraction_observation import DiffractionReference, make_reference
from .refinement_mixed_source_guard import SourceMixedGuard

POLICY_ID = 'source-backed-metal-mixed-input-v1'


def _phosphate_inputs(run, review, model, receipt):
    from .cif_phosphate_continuation import RegisteredContinuation, inspect_inherited_continuation
    from .cif_phosphate_restraints import phosphate_bond_phil
    from .cif_phosphate_runtime import RegisteredPhosphateRuntime
    proof = review['registered_native_review']
    refs = proof['registered_sources']
    paths = [_file(run, refs[key], 'registered '+key)
             for key in ('registration', 'discovery', 'continuations')]
    original = _file(run, refs['registration_model'], 'registered original model')
    identifiers = [row['id'] for row in proof['registered_partners']]
    _need(identifiers and identifiers == sorted(set(identifiers)), 'Require the complete ordered crystal-link set')
    rows = [inspect_inherited_continuation(original, model, RegisteredContinuation(i, *paths),
                                         native_receipt=receipt) for i in identifiers]
    _need(RegisteredPhosphateRuntime.check_group(rows) == tuple(identifiers),
          'Constructed crystal-link coverage changed')
    _need(all(row['model_sha256'] == review['model']['sha256']
              and row['registered_continuation']['frame_transfer']['source_model_sha256'] == refs['registration_model']['sha256']
              and row['native_reference_links']['native_receipt_sha256'] == review['native_receipt']['sha256']
              for row in rows), 'Crystal-link inputs differ from verified construction or capture')
    bond = ''.join(phosphate_bond_phil(row) for row in rows)
    return dict(status='REGISTERED_IMAGE_INPUTS_BOUND', inspections=rows, bond_phil=bond,
        bond_sha256=sha256(bond.encode()).hexdigest(),
        sources={key:deepcopy(refs[key]) for key in ('registration','discovery','continuations')},
        registration_model=deepcopy(refs['registration_model']), constructed_model=deepcopy(review['model']),
        image_forces_applied=False)


def _diffraction(arrays, sources):
    from .metal._xyz_native import reflection_signature, phase_signature
    rows = arrays.observations
    fo = SimpleNamespace(indices=lambda:[r[0] for r in rows], data=lambda:[r[1] for r in rows],
                         sigmas=lambda:[r[2] for r in rows], anomalous_flag=lambda:False)
    flags = SimpleNamespace(indices=lambda:arrays.flags[0], data=lambda:arrays.flags[1])
    hl = SimpleNamespace(indices=lambda:arrays.hl[0], data=lambda:arrays.hl[1])
    observation, phases = json.loads(json.dumps([
        reflection_signature(SimpleNamespace(f_obs=lambda:fo, r_free_flags=lambda:flags)),
        phase_signature(hl)], allow_nan=False))
    record = make_reference(observations=observation, phases=phases,
        data_sha256=sources['observations']['sha256'], phases_sha256=sources['phases']['sha256'])
    return DiffractionReference(record, expected_sha256=scope_digest(record)), observation, phases, record


def bind_metal_mixed_input(run, *, request_reference, _registry=None):
    """Read explicit policy/scope and original experiment for a held construction.

    The caller supplies a checksummed schema-1 request, exact held input and final
    native receipt, ordered supplements, explicit parameter scope and a separate
    child policy with original data/phase bindings. The declared added metals
    must be mobile in XYZ and excluded from B groups. All Q/f′/f″ remain protected
    through the existing ParameterScope. No fixed chain/site or metal count is
    assumed here. The current held-input policy supplies its own discovery limits.
    """
    from .checkpoints import registry_path
    from .refinement_mixed_parent_native import check_policy
    run = registry_path(Path(run)).parent.parent
    before = _metadata_snapshot(run)
    request_path = _file(run, request_reference, 'metal mixed request')
    raw = request_path.read_bytes(); request = json.loads(raw)
    _fields(request, 'schema_version policy_id checkpoint_id held_input native_receipt supplementary_phils scope policy runtime',
            'metal mixed request')
    _need(type(request['schema_version']) is int and request['schema_version'] == 1
          and request['policy_id'] == POLICY_ID, 'Unsupported metal mixed input policy')
    _fields(request['policy'], 'source bindings', 'metal child policy')
    _fields(request['runtime'], 'cell_roundoff_ulps witness_native_normalization', 'metal runtime')
    _need(isinstance(request['supplementary_phils'], list), 'Require explicit ordered supplemental PHIL references')
    receipt = _file(run, request['native_receipt'], 'metal final native receipt')
    supplements = [_file(run, ref, 'metal supplemental PHIL') for ref in request['supplementary_phils']]
    context = {} if _registry is None else {'_registry':_registry}
    review = review_metal_native_input(run, checkpoint=request['checkpoint_id'], native_receipt=receipt,
                                     supplementary_phils=supplements, **context)
    _need(review['held_input'] == request['held_input'], 'Declared held input differs from the exact checkpoint')
    _need(review['native_receipt'] == request['native_receipt']
          and review['supplementary_phils'] == request['supplementary_phils'], 'Declared native input identities differ')
    held = read_record(_file(run, request['held_input'], 'held metal input'))
    hypothesis = json.loads(_file(run, review['hypothesis'], 'metal hypothesis').read_bytes())
    selectors = held['selectors']; experiment = held['experiment']
    sources = dict(model=review['model'], observations=held['parent']['observations'],
        phases=experiment['phase_reference'],
        restraints=[*held['parent']['restraints'],hypothesis['files']['restraints'],*request['supplementary_phils']])
    paths = {key:_file(run, sources[key], 'metal '+key) for key in ('model','observations','phases')}
    paths['restraints'] = [_file(run, ref, 'metal restraint') for ref in sources['restraints']]
    source = paths['model'].read_bytes()
    scope = ParameterScope(request['scope'], expected_sha256=scope_digest(request['scope']))
    packet = scope.record()
    _need(packet['source_model_sha256'] == sources['model']['sha256'] and packet['real_space'] is False,
          'Metal mixed scope must use this constructed model and reciprocal XYZ')
    atoms = parse_pdb(source).snapshot.atoms
    indices = {atom.key:i for i,atom in enumerate(atoms)}
    metal = sorted(indices[AtomKey(**row['key'])] for row in review['construction_delta']['sites'])
    adp = {i for group in packet['adp_groups'] for i in group}
    _need(len(atoms) == len(packet['initial_atoms']) and metal
          and set(metal).issubset(packet['xyz_indices']) and not set(metal).intersection(adp),
          'Declared metal XYZ must be mobile while its B stays protected')
    policy_path = _file(run, request['policy']['source'], 'metal child policy')
    _need(policy_path not in [paths['model'],paths['observations'],paths['phases'],*paths['restraints']],
          'Require a separate new metal child policy')
    original_policy = policy_path.read_bytes(); bindings = request['policy']['bindings']
    _need(isinstance(bindings,list) and len(bindings)==2, 'Require original data and phase bindings')
    mapped = []
    for row,key in zip(bindings,('observations','phases')):
        _fields(row,'historical_file source_reference','metal file binding')
        path = _file(run,row['source_reference'],'metal policy '+key)
        _need(_reference(run,path)==sources[key], 'Metal policy binding differs from original '+key)
        mapped.append(dict(row,resolved_file=str(path),sha256=sources[key]['sha256']))
    rebased, derivation = rebind_miller_files(original_policy,
        expected_policy_sha256=request['policy']['source']['sha256'],bindings=mapped)
    policy, composition = compose_parameters(rebased,expected_policy_sha256=sha256(rebased).hexdigest(),
                                            scope=scope,source=source)
    check_policy(policy,source,scope,paths,selectors)
    arrays = read_source_arrays(data_file=paths['observations'],phase_file=paths['phases'],**selectors)
    diffraction, observation, phase, record = _diffraction(arrays,sources)
    _need((observation['count'],observation['free_count'],phase['count']) ==
          (experiment['observations'],experiment['free_count'],experiment['phases']),
          'Original metal experiment counts changed')
    phosphate = _phosphate_inputs(run,review,paths['model'],receipt)
    def recheck():
        _need(_file(run,request_reference,'metal mixed request').read_bytes()==raw,'Metal mixed request changed')
        _need(_file(run,request['policy']['source'],'metal child policy').read_bytes()==original_policy,
              'Metal child policy changed')
        _need(review_metal_native_input(run,checkpoint=request['checkpoint_id'],native_receipt=receipt,
              supplementary_phils=supplements, **context)==review, 'Metal source/native proof changed')
        _need(_metadata_snapshot(run)==before,'Ordinary metadata changed during metal binding')
    recheck()
    value = dict(schema_version=1,policy_id=POLICY_ID,status='METAL_MIXED_INPUTS_BOUND_NOT_EXECUTED',
        request=deepcopy(request_reference),checkpoint_id=request['checkpoint_id'],ordinary_parent_id=held['parent']['id'],
        held_input=deepcopy(request['held_input']),native_input=review,sources=deepcopy(sources),selectors=deepcopy(selectors),
        scope_sha256=scope_digest(packet),diffraction_sha256=scope_digest(record),protected_metal_B_indices=metal,
        file_derivation=derivation,composition=composition,runtime=deepcopy(request['runtime']),
        observations=observation['count'],free_count=observation['free_count'],phases=phase['count'],
        source_cell=list(arrays.crystal.unit_cell().parameters()),source_space_group=str(arrays.crystal.space_group_info()),
        phase_origin=experiment['phase_origin'],producer_scope=experiment['producer_scope'],
        phosphate=phosphate,image_forces_applied=False,ordinary_refinement_admission=False,
        refinement='NOT_RUN',scientific_acceptance='NOT_ASSESSED')
    bound = BoundMetalInput(policy,value,scope,diffraction,arrays.crystal,source,recheck,request['runtime'])
    SourceMixedGuard(scope,diffraction,source=source,crystal=arrays.crystal,recheck=recheck,**request['runtime'])
    return bound


class BoundMetalInput:
    """Call-local inputs and guard factory; the numbered execution owner is separate."""
    def __init__(self,policy,receipt,scope,diffraction,crystal,source,recheck,runtime):
        self.policy=policy;self._receipt=deepcopy(receipt)
        self._scope,self._diffraction,self._crystal=scope,diffraction,crystal
        self._source,self._recheck,self._runtime=source,recheck,deepcopy(runtime)

    def receipt(self):
        return deepcopy(self._receipt)

    def guard(self):
        self._recheck()
        return _MetalInputGuard(self)


class _MetalInputGuard(SourceMixedGuard):
    def __init__(self,bound):
        self._bound=bound
        super().__init__(bound._scope,bound._diffraction,source=bound._source,
                         crystal=bound._crystal,recheck=bound._recheck,**bound._runtime)

    def summary(self):
        return dict(super().summary(),metal_input_binding=self._bound.receipt())
