"""Reproducible native input projection; the original remains chemical authority.

This composes existing input adapters, with no SDK, source discovery, chemical
perception or execution. Temporary files are tool-owned and always removed.
"""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

POLICY_ID = 'cif-source-reader-preparation-v1'
CYCLE_LOCAL_INPUT_POLICY = 'cif-source-reader-cycle-local-flags-v1'
CONNECTED_INPUT_POLICY = 'cif-source-reader-connected-atoms-v1'
ORDINARY_INPUT_POLICY = 'source-preserving-v1'
SOURCE_SELECTED_INPUT_POLICY = 'source-preserving-v2'


def ordinary_generation_options(policy):
    """Resolve the explicit caller recipe into existing frozen generation options.

    This mapping is versioned independently of future adapters. It grants no
    chemical authority or fallback: original-source and native checks still own
    qualification. Absence leaves old requests and defaults unchanged.
    """
    if policy is None:
        return {}
    if type(policy) is str and policy == SOURCE_SELECTED_INPUT_POLICY:
        return dict(source_input_policy=POLICY_ID, select_source_representation=True)
    if type(policy) is not str or policy != ORDINARY_INPUT_POLICY:
        raise ValueError('Unsupported dictionary_input_policy')
    return dict(source_input_policy='cif-source-reader-preparation-v1',
                bond_representation_policy='cif-source-declared-neutral-purine-aromatic-v1')


def source_selected_generation(source, code, generation):
    """Bind one frozen source to an existing representation or the exact-order reader."""
    from .cif_purine_representation import POLICY_ID as PURINE_POLICY
    from .cif_purine_representation import EXACT_POLICY_ID, OXO_POLICY_ID, THIOXO_POLICY_ID, FIVE_RING_POLICY_ID, THIOPHENE_POLICY_ID
    from .cif_source_representation import UnsupportedAromaticConversion, generation_representation_contract

    if "bond_representation_policy" in generation:
        raise ValueError("Cannot combine an explicit bond representation with source selection")
    for policy in (PURINE_POLICY, OXO_POLICY_ID, THIOXO_POLICY_ID, FIVE_RING_POLICY_ID, THIOPHENE_POLICY_ID):
        try:
            generation_representation_contract(source, code, policy)
        except UnsupportedAromaticConversion:
            continue
        return dict(generation, bond_representation_policy=policy)
    return dict(generation, bond_representation_policy=EXACT_POLICY_ID)


def validate_source_input_policy(policy):
    if policy not in (None, POLICY_ID, CYCLE_LOCAL_INPUT_POLICY, CONNECTED_INPUT_POLICY):
        raise ValueError('Unsupported source input preparation policy')


def _digest(data):
    return dict(sha256=sha256(data).hexdigest(), size=len(data))


def _cycle_local_flags(source, consumer, code):
    """Project only proven single inter-ring bridge flags in a reader copy."""
    from .cif_source_representation import generation_representation_contract
    from .cif_purine_representation import CYCLE_LOCAL_POLICY_ID
    from .cif_stereochemistry_audit import _values, _graph, _stereo
    from .ligand_profiles import _emit
    from .cif_linked_preparation import component_values
    contract = generation_representation_contract(source, code, CYCLE_LOCAL_POLICY_ID)
    original, values = _values(source, code), component_values(consumer, code)
    normalized = {key.lower(): value for key, value in values.items()}
    if _graph(original)[:3] != _graph(normalized)[:3] or _stereo(original) != _stereo(normalized):
        raise ValueError('Cycle-local reader projection requires identical declared chemical state')
    bridges = {tuple(row['atoms']) for row in contract['retained_single_bridges']}
    before = consumer.read_bytes()
    changes = []
    b = '_chem_comp_bond.'
    for i, edge in enumerate(zip(values[b+'atom_id_1'], values[b+'atom_id_2'])):
        edge = tuple(sorted(edge))
        if edge not in bridges:
            continue
        for field in (b+'pdbx_aromatic_flag', b+'aromatic'):
            if field in values:
                if values[field][i] != 'Y':
                    raise ValueError('Reader bridge flag differs from the source proof')
                values[field][i] = 'N'
                changes.append(dict(atoms=list(edge), field=field, before='Y', after='N'))
    if bridges and {tuple(row['atoms']) for row in changes} != bridges:
        raise ValueError('Reader lacks the exact source-bound bridge flags')
    if changes:
        consumer.write_text(_emit(values), encoding='utf-8')
        if _values(consumer, code) != {key.lower(): value for key, value in values.items()}:
            raise ValueError('Reader serialization changed fields beyond the projected flags')
    return dict(policy_id=CYCLE_LOCAL_INPUT_POLICY, source_contract=contract,
                before=_digest(before), after=_digest(consumer.read_bytes()), changes=changes,
                bond_orders_hydrogens_charges_stereo_coordinates='PRESERVED', native_bond_order_editing='NOT_RUN')


def source_input_files(original, code, *, policy=POLICY_ID):
    """Derive exact graph/reader files from original bytes, without modifying them."""
    validate_source_input_policy(policy)
    if policy is None:
        raise ValueError('Require an explicit source input preparation policy')
    from .cif_numerical_recovery import prepare_graph_generation_source
    from .cif_elbow_input import prepare_elbow_source_dialect_input, prepare_elbow_phosphate_bond_order
    with TemporaryDirectory(prefix='cif-generation-input-') as temporary:
        root=Path(temporary).resolve(strict=True)
        source, graph, reader, consumer=[root/name for name in ('source.cif','graph.cif','reader.cif','consumer.cif')]
        source.write_bytes(original)
        reading_source = source
        atom_order = None
        if policy == CONNECTED_INPUT_POLICY:
            from .cif_connected_atom_order import prepare_connected_atom_order
            reading_source = root/'ordered.cif'
            atom_order = prepare_connected_atom_order(source, code, reading_source)
        graph_report=prepare_graph_generation_source(reading_source,code,graph)
        reader_report=prepare_elbow_source_dialect_input(reading_source,graph,code,reader)
        dialect=reader_report['consumer_reader_dialect']
        order_report=None
        if dialect=='MONOMER_LIBRARY_CIF':
            order_report=prepare_elbow_phosphate_bond_order(reader,code,consumer)
        else:
            consumer.write_bytes(reader.read_bytes())
        cycle_report = None
        if policy == CYCLE_LOCAL_INPUT_POLICY:
            if dialect != 'CHEMICAL_COMPONENTS_CIF':
                raise ValueError('Cycle-local flags require a chemical-components reader input')
            cycle_report = _cycle_local_flags(source, consumer, code)
        # Keep exact original/derived identities and the actual seed origin. Large
        # repeated assessment inventories are reproduced by the existing adapters.
        report=dict(schema_version=1,policy_id=policy,component=code,
            source=_digest(original),graph_policy=graph_report['policy_id'],
            coordinate_origin=graph_report['coordinate_origin'],
            reader_policy=reader_report['policy_id'],reader_dialect=dialect,
            phosphate_order=order_report,chemical_declarations='PRESERVED',
            native_qualification='NOT_RUN',automatic_adoption=False)
        if cycle_report is not None:
            report['cycle_local_flags'] = cycle_report
            report['chemical_declarations'] = 'EXPLICIT_SINGLE_BRIDGE_FLAGS_PROJECTED; OTHER_DECLARATIONS_PRESERVED'
        if atom_order is not None:
            report['connected_atom_order'] = {
                key: atom_order[key] for key in ('policy_id', 'source_sha256', 'consumer_sha256', 'changed')
            }
            report['connected_atom_order']['atom_count'] = len(atom_order['output_atom_order'])
        files={f'prepared/{p.name}':p.read_bytes() for p in (graph,reader,consumer)}
        report['files']={name:_digest(data) for name,data in files.items()}
        files['prepared/preparation.json']=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
        if source.read_bytes()!=original:
            raise ValueError('Generation input projection changed its original source')
    binding=dict(policy_id=policy,consumer=_digest(files['prepared/consumer.cif']),
        reader_dialect=dialect,input_files={name:_digest(data) for name,data in files.items()})
    return binding,files


def generation_source(config):
    """Return the native input reference from an already validated request."""
    if config['recipe'].get('source_input_policy') is None:
        return 'source.cif',config['source'],config['recipe']['expected_dialect']
    prepared=config['source_preparation']
    return 'prepared/consumer.cif',prepared['consumer'],prepared['reader_dialect']
