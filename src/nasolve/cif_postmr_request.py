"""Prepare an owned dictionary request from ordinary sources and model intent.

This entry point freezes inputs only. The existing complete request owns cache
lookup, bounded generation, qualification, repair, recovery and immutable output.
It does not run ReadySet, replace a checkpoint or infer missing chemical intent.
"""
from copy import deepcopy
from pathlib import Path
from contextlib import nullcontext
from tempfile import TemporaryDirectory

from .cif_acquisition_sources import _codes, freeze_acquisition_sources, read_acquisition_sources
from .cif_complete_request import CAPTURE_ARTIFACT_POLICY, STAGED_ARTIFACT_POLICY, _LIMITS, _check_registered_chemistry, _compiler_input, _compiler_references, _continuation_fields, _construction_input, initialize_dictionary_request
from .cif_dictionary_sites import _consumer, _need, _read
from .cif_generation_acquisition import generation_dictionary_options
from .cif_acquisition_attempt import _generation_binding
from .cif_model_context import derive_prepared_model_context
from .cif_native_context import prepared_native_context
from .cif_prepared_repair_execution import _bond_target_declarations
from .cif_prepared_bond_discovery import bond_discovery_fields
from .cif_repair_attempt import _root
from .cif_restraint_context import derive_restraint_context


def initialize_postmr_dictionary_request(model, report, components, source_output, output, *,
        consumer, ready_set_executable, supplementary_phils, data_root=None, continuation_options=None, literal_na_inputs=None, explicit_na_policy=None, frozen_sources=None, construction_inputs=None, automatic_plane_support=False, bond_targets=None, automatic_bond_targets=False, select_anionic_phosphate=False, reader_control_policy=None, source_ribose_workbook=None, select_native_rna_pucker=False, saved_connected_order_store=None, automatic_connected_order=False, registered_preparation=None, registered_execution_policy=None, phosphorothioates=None, **execution_limits):
    """Freeze ordinary sources and derived contexts for one existing request.

    Components specify code/generation and optional retained_snapshot,
    terminal_resource, phosphate_atom_policy or an explicit furanose_reaction.
    The latter's port declarations must agree with the derived site links.
    source_ribose_workbook can select that same reaction for source-declared
    internal RNA. It binds the workbook, source leaving flag and two model links.
    saved_connected_order_store may supply already qualified reordered-source numerics
    when the exact ordinary recipe is absent. A match is frozen in the existing
    retained-snapshot role. No external program runs during selection.
    Site/link declarations are
    derived, never supplied as overrides. supplementary_phils is an explicit
    ordered sequence; an empty sequence declares absent custom restraints.
    Required but unsupported inputs must be converted faithfully, never omitted.
    With literal_na_inputs, supplementary_phils names the original ordered inputs;
    the frozen compiler artifact must match them and the exact model before its
    compiled PHIL is selected. Original evidence accompanies the owned request.
    An explicit reader_control_policy="cif-captured-reader-control-handoff-v1"
    admits the typed artifact; supplementary_phils still names every original
    captured input in order. Reader controls then travel in their own frozen role.
    The literal artifact may use native-capture or source-bound PDB identities;
    the latter also binds overlapping source bytes at complete intake. Neither
    mode replaces final native qualification or invents native capture indices.
    Alternatively explicit_na_policy binds an existing C80 artifact to the exact
    supplied compiled PHIL and model, without re-guessing or compiling relationships.
    Its selected component source bytes must agree with ordinary acquisition.

    Optional registered_preparation names registration_model, registration,
    discovery and continuations. This intake-only role uses this report intent,
    preserves image bonds separately and blocks execution pending a qualified
    native/result consumer. Omission keeps the existing local-only contract.
    New requests may explicitly choose registered_execution_policy=
    "registered-original-preparation-execution-v1" for the existing bounded owner;
    original native qualification is mandatory, ReadySet continuation is excluded,
    and publication remains unsupported. Historical requests are not upgraded.

    Optional frozen_sources consumes a previously frozen ordinary source selection
    without rediscovery. Its complete component set must match. In this mode,
    source_output, ready_set_executable and data_root must all be None; only output
    is a fresh destination. This preserves source evidence, not proof that a model
    was constructed from it. Optional construction_inputs supplies the ordinary
    run's C196 record and binds that producer join through the complete request.
    Only its declared files are frozen; old runs without a record cannot acquire
    construction claims retroactively. This does not enable ordinary adoption.

    Destinations must be fresh, disjoint and outside input/SDK trees.
    Failure preserves all partial work. Resume a published request through
    execute_dictionary_request_attempt at the same output, without reinitializing
    or reselecting sources. Current native qualification, including independent
    original qualification and the existing optional-failure policy, is mandatory.
    The caller still supplies the selected consumer and generation recipe/pins.
    Optional continuation_options freezes one selected-runtime continuation under
    the same owner; initialization never runs it. Optional automatic_plane_support
    freezes C244's source-selected support generation in that same request. It
    does not generate during intake or change absent/default request meaning.
    Optional bond_targets freezes explicit source-graph pairs, using the existing
    capture-partitioned v4 policy for that fresh request. It supplies no numerical
    targets and does not bypass native reference/qualification or fallback gates.
    Alternatively automatic_bond_targets freezes source/library-discovery intent,
    also using v4. Intake performs no lookup; continuation uses only saved intent.
    """
    _need(type(select_anionic_phosphate) is bool, "Require an explicit phosphate selection choice")
    bond_discovery_fields(automatic_bond_targets,bond_targets)
    from .cif_complete_order_recovery import permission as order_permission
    order_permission(automatic_connected_order)
    bond_targets = _bond_target_declarations(bond_targets)
    _need(type(automatic_plane_support) is bool, 'automatic_plane_support must be a boolean')
    _need(isinstance(components, (list, tuple)) and components,
          'Require explicit PostMR component generation settings')
    _need(type(select_native_rna_pucker) is bool and (not select_native_rna_pucker or source_ribose_workbook is not None),
          'Native RNA pucker selection requires source-backed ribose preparation')
    components = deepcopy(components)
    for item in components:
        _need(isinstance(item, dict) and {'code', 'generation'} <= item.keys()
              and item.keys() <= {'code', 'generation', 'retained_snapshot',
                                  'terminal_resource', 'phosphate_atom_policy', 'furanose_reaction'},
              'Unsupported PostMR component settings or manual context override')
        generation_dictionary_options(item['generation'])
        _generation_binding(item['generation'])
        if select_anionic_phosphate:
            _need(item.get("phosphate_atom_policy") is None and item["generation"].get("bond_representation_policy"),
                  "Source-selected phosphate requires strict generation and no manual phosphate policy")
    codes = _codes([item['code'] for item in components])
    _need(bond_targets is None or bond_targets.keys() <= set(codes),
          'Bond targets must belong to the prepared components')
    _consumer(consumer)
    bounds = {**_LIMITS, 'max_attempts': 5}
    _need(set(execution_limits) <= set(bounds)
          and all(type(v) is int and 1 <= v <= bounds[k] for k, v in execution_limits.items()),
          'Unsupported or unbounded PostMR request limit')
    _continuation_fields(continuation_options,_LIMITS)
    _need(isinstance(supplementary_phils, (list, tuple)), 'Require an explicit ordered PHIL sequence')
    _compiler_references(literal_na_inputs,explicit_na_policy)
    _need(reader_control_policy is None or (literal_na_inputs is not None and explicit_na_policy is None),
          'Reader-control handoff requires typed literal provenance')
    phils = list(supplementary_phils); literal_originals = []
    if literal_na_inputs is not None:
        literal_root = _root(literal_na_inputs)
        literal = _compiler_input('literal_na_inputs',literal_root, reader_control_policy=reader_control_policy)
        literal_originals = [(Path(p),_read(p)) for p in phils]
        _need(_read(model) == _read(literal['model'])
              and [data for _,data in literal_originals] == [_read(literal_root/r['path']) for r in literal['report']['original_phils']],
              'Literal provenance differs from original model or ordered PHIL inputs')
        phils = literal['phils']
    if explicit_na_policy is not None:
        compiled = _compiler_input('explicit_na_policy',_root(explicit_na_policy))
        _need(_read(model) == _read(compiled['model'])
              and [_read(p) for p in phils] == [_read(p) for p in compiled['phils']],
              'Explicit compiler differs from supplied model or compiled PHIL')
    if frozen_sources is not None:
        _need(source_output is None and ready_set_executable is None and data_root is None,
              'Frozen sources cannot be combined with source discovery settings')
    else:
        _need(source_output is not None, 'Require a fresh source selection destination')
    sources = _root(frozen_sources if frozen_sources is not None else source_output)
    request = _root(output)
    destinations = (request,) if frozen_sources is not None else (sources, request)
    for destination in destinations:
        if destination.exists(): raise FileExistsError(destination)
    _need(not sources.is_relative_to(request) and not request.is_relative_to(sources),
          'Source selection and complete request must be separate')
    protected = [_root(item['generation']['installation_root']) for item in components]
    if data_root is not None: protected.append(_root(data_root))
    if frozen_sources is not None: protected.append(sources)
    for value in _compiler_references(literal_na_inputs,explicit_na_policy).values(): protected.append(_root(value))
    protected += [_root(item['retained_snapshot']) for item in components
                  if item.get('retained_snapshot') is not None]
    inputs = [Path(model), *map(Path, phils)]
    inputs += [Path(item['terminal_resource']) for item in components
               if item.get('terminal_resource') is not None]
    _need(all(not d.is_relative_to(p) and not p.is_relative_to(d)
              for d in destinations for p in protected)
          and all(not p.absolute().is_relative_to(d) for d in destinations for p in inputs),
          'PostMR request destinations overlap an input or installation')
    registered_input = None
    if registered_preparation is None:
        model_context = derive_prepared_model_context(model, report, codes, phosphorothioates=phosphorothioates)
    else:
        from .cif_registered_preparation_input import capture_registered_backbone
        _need(isinstance(registered_preparation,dict) and 'report' not in registered_preparation,
              'Registered preparation uses the explicit ordinary report intent')
        _check_registered_chemistry(report, bool(phosphorothioates))
        registered_input = dict(registered_preparation,report=report)
        model_context = capture_registered_backbone(model,codes,registered_input)['view']
    restraint_context = derive_restraint_context(model, phils) if phils else None
    if construction_inputs is not None:
        # Read only the declared construction closure. Ordinary runs may contain
        # unrelated or unpublished artifacts; none are discovered or captured.
        _construction_input(construction_inputs, model, {}, model_context)
    native_context = prepared_native_context(model, model_context,
                          custom_restraints='required' if phils else 'absent')
    for item in components: item['contexts'] = model_context['contexts'][item['code']]
    if frozen_sources is None:
        freeze_acquisition_sources(codes, sources, data_root=data_root,
                                   ready_set_executable=ready_set_executable)
    if frozen_sources is not None or select_anionic_phosphate or source_ribose_workbook is not None or saved_connected_order_store is not None or phosphorothioates:
        selected = read_acquisition_sources(sources)
        _need(selected['report']['components'] == codes,
              'Frozen source components differ from the complete prepared-model request')
    if phosphorothioates:
        from .cif_internal_phosphorothioate import SOURCE_TYPE_POLICY
        for item in components:
            code = item['code']
            if code in phosphorothioates:
                authority = phosphorothioates[code]
                _need(_read(authority['source']) == _read(selected['sources'][code]['source']),
                      'Prepared phosphorothioate chemical source differs from the selected dictionary: ' + code)
                item['phosphorothioate_reaction'] = dict(reference=authority['reference'], hands=authority['hands'],
                                                       links=authority['links'], component_type_policy=SOURCE_TYPE_POLICY)
    if select_anionic_phosphate:
        from .cif_anionic_phosphate import select_anionic_phosphate as select_state
        for item in components:
            code = item["code"]
            if 'phosphorothioate_reaction' in item:
                continue
            policy = select_state(selected["sources"][code]["source"], code, item["contexts"])
            if policy is not None:
                item["phosphate_atom_policy"] = policy
    if source_ribose_workbook is not None:
        from hashlib import sha256
        from .cif_furanose_reaction import select_internal_ribose_reaction
        model_bytes = _read(model)
        _need(sha256(model_bytes).hexdigest() == model_context['model_sha256'], 'Prepared RNA model changed')
        for item in components:
            if (any(item.get(k) is not None for k in ('furanose_reaction','phosphorothioate_reaction',
                                                      'terminal_resource','phosphate_atom_policy'))
                    or not item['generation'].get('bond_representation_policy')):
                continue
            code = item['code']
            installation = item['generation']['installation_root']
            reaction = select_internal_ribose_reaction(selected['sources'][code]['source'], code,
                source_ribose_workbook, model_bytes, item['contexts'],
                methyl_ether_installation=installation if select_native_rna_pucker else None)
            if reaction is None:
                continue
            if select_native_rna_pucker:
                from .cif_dictionary_store import resolve_dictionary_snapshot
                from .cif_rna_pucker import pucker_reference_permission, select_reaction_pucker
                retained = item.get('retained_snapshot')
                prior = None if retained is None else resolve_dictionary_snapshot(retained)['manifest']['request']['recipe']
                reaction = select_reaction_pucker(reaction, installation, retained_recipe=prior)
                if reaction is None:
                    continue
                if 'rna_pucker_table' in reaction:
                    item['generation']['rna_pucker_table'] = pucker_reference_permission(reaction['rna_pucker_table'])
            item['furanose_reaction'] = reaction
    _need(all(_read(p) == data for p,data in literal_originals),
          'Literal original PHIL changed during source freezing')
    # Each independently verified repair in a mixture has its own working proof.
    artifact_options = {}
    if bond_targets is not None or automatic_bond_targets:
        policy = (STAGED_ARTIFACT_POLICY if len(codes) > 1 and automatic_plane_support
                  and automatic_bond_targets else CAPTURE_ARTIFACT_POLICY)
        artifact_options['artifact_policy'] = policy
    staging = (TemporaryDirectory(prefix='nasolve-checked-source-order-')
               if saved_connected_order_store is not None else nullcontext())
    with staging as temporary:
        if temporary is not None:
            from .cif_acquisition_recovery import freeze_connected_order_snapshot
            for item in components:
                if item.get('retained_snapshot') is not None:
                    continue
                code = item['code']
                choice = selected['sources'][code]
                snapshot = freeze_connected_order_snapshot(
                    choice['source'], code, choice['source_authority'], item['generation'], consumer,
                    saved_connected_order_store, Path(temporary).resolve() / code)
                if snapshot is not None:
                    item['retained_snapshot'] = snapshot
        return initialize_dictionary_request(sources, components, model, request,
            consumer=consumer, expected_links=model_context['expected_links'], native_context=native_context,
            supplementary_phils=phils, model_context=model_context if registered_input is None else None,
            registered_preparation=registered_input, registered_execution_policy=registered_execution_policy, restraint_context=restraint_context,
            continuation_options=continuation_options, literal_na_inputs=literal_na_inputs, explicit_na_policy=explicit_na_policy, construction_inputs=construction_inputs,
            **({'automatic_plane_support':True} if automatic_plane_support else {}),
            **({'bond_targets':bond_targets} if bond_targets is not None else {}),
            **({'automatic_bond_targets':True} if automatic_bond_targets else {}),
            **({'reader_control_policy':reader_control_policy} if reader_control_policy is not None else {}),
            **({'automatic_connected_order':True} if automatic_connected_order else {}),
            **artifact_options,
            **execution_limits)

def prepare_postmr_literal_inputs(model, supplementary_phils, frozen_sources, output, *,
                                 data_root=None, ready_set_executable=None):
    """Assemble source-bound literal intake using ordinary source precedence.

    Previously frozen component sources are authoritative and never rediscovered.
    Only additional codes named by explicit pair/stack declarations are selected
    from the ordinary catalogue/selected SDK. The existing C21/C80 compiler owns
    parsing, role checks and emitted bytes; no pairing guesses, native identities,
    numerical qualification, process ownership or new artifact schema are added.
    Inputs and live selection must remain unchanged through publication. A failed
    call preserves partial output and requires a fresh destination.
    """
    from .cif_acquisition_sources import _authority
    from .cif_explicit_na_policy import _model
    from .cif_literal_na_inputs import prepare_source_literal_na_inputs
    from .cif_na_policy import _literal_declarations
    from .curated_ligands import ligand_source

    root = _root(output)
    if root.exists(): raise FileExistsError(root)
    _need(isinstance(supplementary_phils, (list, tuple))
          and 1 <= len(supplementary_phils) <= 63, 'Require ordered original PHIL inputs')
    frozen_root = _root(frozen_sources)
    protected = [frozen_root] + ([_root(data_root)] if data_root is not None else [])
    _need(all(not root.is_relative_to(p) and not p.is_relative_to(root) for p in protected),
          'Literal output overlaps frozen sources or source catalogue')
    inputs = [Path(model), *map(Path, supplementary_phils)]
    _need(all(not p.absolute().is_relative_to(root) for p in inputs), 'Literal output overlaps original inputs')
    originals = {p: _read(p) for p in inputs}
    frozen = read_acquisition_sources(frozen_root)
    site_codes = _model(model)[3]
    declarations = _literal_declarations(supplementary_phils)[0]
    sites = {':'.join(site) for row in declarations for site in row['sites']}
    _need(sites <= site_codes.keys(), 'Literal declaration names an absent model site')
    _need(frozen['sources'].keys() <= set(site_codes.values()), 'Frozen source component is absent from model')
    codes = sorted({site_codes[site] for site in sites})
    choices = {}; sources = {}; selected_bytes = {}
    for code in codes:
        if code in frozen['sources']:
            sources[code] = frozen['sources'][code]['source']
        else:
            choice = ligand_source(code, data_root, ready_set_executable=ready_set_executable)
            _need(choice.code == code, 'Ordinary literal source component differs')
            _authority(code, choice.authority, choice.kind)
            choices[code] = choice; sources[code] = choice.path
        selected_bytes[code] = _read(sources[code])
    def unchanged():
        _need(all(_read(p) == data for p, data in originals.items()), 'Original literal input changed during source selection')
        _need(read_acquisition_sources(frozen_root)['report'] == frozen['report'], 'Frozen literal sources changed')
        _need(all(ligand_source(code, data_root, ready_set_executable=ready_set_executable) == choice
                  for code, choice in choices.items())
              and all(_read(sources[c]) == data for c, data in selected_bytes.items()),
              'Ordinary literal source selection changed')
    unchanged()
    result = prepare_source_literal_na_inputs(model, list(supplementary_phils), sources, root)
    unchanged()
    return result
