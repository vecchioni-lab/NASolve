"""Source-qualified internal sugar substitutions on an ordinary scaffold."""
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from .cif_acquisition_preparation import _freeze
from .cif_attachment_profiles import inspect_attachment_profile
from .cif_attachment_sites import _site
from .cif_base_displacement import POLICY_ID as BASE_B_POLICY, SITE_MEDIAN_POLICY
from .cif_dictionary_sites import _SNAPSHOT_FILES, _need, _read
from .cif_dictionary_store import resolve_dictionary_snapshot
from .cif_fana_component import _load
from .cif_furanose_bridge import prepare_furanose_bridge_seed, read_furanose_bridge_seed
from .cif_repair_attempt import _root
from .cif_whole_furanose import (MODEL_BASE_POLICY_ID, MODEL_EDGE_POLICY_ID, _uracil_attachment,
                                 prepare_base_anchored_furanose_from_model)
from .phenix_runtime import PhenixInstallation

DIRECTORY = 'PostMR/Coot/furanose'


def substitution_paths(count):
    """Keep the historical single-site layout and give each further construction step its own seed."""
    if count == 1:
        return (Path(DIRECTORY),)
    return tuple(Path("PostMR/Coot/furanose_steps") / f"{i:03d}" for i in range(1, count + 1))


def construction_sugars(verified):
    """Read the ordered decoded substitutions from either generation of construction evidence."""
    if "furanose_substitutions" in verified:
        return tuple(verified["furanose_substitutions"])
    single = verified.get("furanose_substitution")
    return (single,) if single else ()


def pending_sugar(verified):
    """Select the single outstanding local fit bound to the final sugar construction."""
    sugars = construction_sugars(verified)
    pending = [s for s in sugars if s.get("unfitted_pairing_edge_seed")]
    if not pending:
        return {}
    _need(len(pending) == 1 and pending[0] is sugars[-1],
          "The local fit must be bound to a single final pairing-edge seed")
    return pending[0]


def acquire_substitutions(choices, coot_directory):
    """Each catalogue choice receives an owned acquisition before Coot construction."""
    base = coot_directory / "furanose_acquisition"
    if len(choices) > 1:
        base.mkdir()
    qualified = []
    for index, choice in enumerate(choices, 1):
        if isinstance(choice, CatalogueSubstitution):
            destination = base if len(choices) == 1 else base / f"{index:03d}"
            try:
                choice = choice.acquire(destination)
            except (OSError, ValueError, RuntimeError) as exc:
                raise ValueError(f"Isolated dictionary preparation failed at {choice.site}: {exc}") from exc
        qualified.append(choice)
    by_code = {}
    for choice in qualified:
        if by_code.setdefault(choice.code, choice.entry_id) != choice.entry_id:
            raise ValueError(f"Multiple sites of {choice.code} selected different numerical chemistry")
    reviewing = [s for s in qualified if s.placement_policy == MODEL_EDGE_POLICY_ID]
    if reviewing and (len(reviewing) != 1 or reviewing[0] is not qualified[-1]):
        raise ValueError("The one sugar requiring a local fit must be the final sugar built")
    return tuple(qualified)


_LOCKED = 'two-o-four-c-methylene-furanose-phosphate-v1'
_FIT = dict(endpoint_weight=1000.0, max_base_displacement=2.0)


@dataclass(frozen=True)
class CatalogueSubstitution:
    site: str
    code: str
    source: Path
    source_bytes: bytes
    source_authority: str
    host: Path
    host_bytes: bytes
    workbook: Path
    workbook_bytes: bytes
    store: Path
    phenix: PhenixInstallation
    consumer: dict
    generation: dict
    native_seconds: int
    acquisition_seconds: int

    def verify_source(self, path, authority):
        _need(authority == self.source_authority and _read(path) == self.source_bytes,
              'Sugar source or its authority changed after planning')

    def acquire(self, directory):
        """Use the ordinary isolated-dictionary owner after PostMR reserves its directory."""
        from .cif_acquisition_attempt import acquire_dictionary_attempt, read_acquisition_result
        from .cif_rna_pucker import observed_ether_permission

        self.verify_source(self.source, self.source_authority)
        _need(_read(self.host) == self.host_bytes and _read(self.workbook) == self.workbook_bytes,
              'Sugar host dictionary or workbook changed before acquisition')
        options = dict(source_authority=self.source_authority, consumer=self.consumer, generation=self.generation,
                       phenix=self.phenix, native_timeout_seconds=self.native_seconds,
                       total_timeout_seconds=self.acquisition_seconds, max_attempts=1)
        if observed_ether_permission(self.generation.get('rna_pucker_table')):
            from .cif_acquisition_recovery import freeze_connected_order_snapshot
            from .cif_complete_order_recovery import acquire as acquire_with_recovery
            with TemporaryDirectory(prefix='sugar-source-order-', dir=directory.parent) as temp:
                retained = freeze_connected_order_snapshot(self.source, self.code, self.source_authority,
                    self.generation, self.consumer, self.store, Path(temp).resolve()/'snapshot')
                directory, result, _ = acquire_with_recovery(self.source, self.code, self.store, directory, 1,
                    dict(options, retained_snapshot=retained))
        else:
            result = acquire_dictionary_attempt(self.source, self.code, self.store, directory, **options)
        saved = read_acquisition_result(directory, result['attempt_number'])
        self.verify_source(saved['source'], saved['manifest']['request']['source_authority'])
        choice = capture_substitution(dict(site=self.site, snapshot=saved['directory'].parent,
                                           host_dictionary=self.host, workbook=self.workbook), self.consumer)
        _need(choice.entry_id == saved['entry_id'] and choice.host_bytes == self.host_bytes
              and choice.workbook_bytes == self.workbook_bytes, 'Sugar inputs changed during acquisition')
        return choice


def plan_catalogue_substitution(run_directory, site, configured, phenix, store, data_root, limits):
    """Read the frozen mutation, ordinary chemical sources and the installed restraint workbook."""
    from .component_normalization import preparation_targets
    from .postmr import _read_report, _solution_model, _target_sites, residue_name

    site = _site(site)
    run, report = _read_report(run_directory)
    model = _solution_model(run, report)
    targets = preparation_targets(_target_sites(report, model, run_directory=run), model)
    code = targets.get(site)
    _need(code is not None, 'Locked-sugar site must occur in the frozen mutation or sequence')
    return plan_sugar_sources(site, code, residue_name(model, site), configured, phenix, store, data_root, limits,
                             placement_policy=MODEL_BASE_POLICY_ID)


def plan_sugar_sources(site, code, host_code, configured, phenix, store, data_root, limits, *, placement_policy):
    """Bind the two original chemical sources, workbook and permitted native sugar tables."""
    from restraints import residue_library
    from .cif_generation_input import POLICY_ID as SOURCE_READER, source_selected_generation
    from .cif_rna_pucker import available_methyl_ether_tables, pucker_reference_permission
    from .curated_ligands import ligand_source, validate_ligand_dictionary

    sources = [ligand_source(c, data_root, ready_set_executable=configured.ready_set_executable)
               for c in (code, host_code)]
    for component, source in zip((code, host_code), sources, strict=True):
        validate_ligand_dictionary(component, source.path)
    target, host = sources
    workbook = Path(residue_library.__file__).parent/'data/Ligands.xlsx'
    original, host_bytes, workbook_bytes = (_read(p) for p in (target.path,host.path,workbook))
    generation = dict(configured.generation)
    if placement_policy == MODEL_EDGE_POLICY_ID:
        tables = available_methyl_ether_tables(phenix.root)
        _need(tables is not None, 'C-linked sugar construction requires both installed pucker tables')
        generation['rna_pucker_table'] = pucker_reference_permission(tables)
        _need(_source_placement_policy(target.path, code, workbook, generation['rna_pucker_table']) == placement_policy
              and _uracil_attachment(host.path, host_code, workbook) == 'N',
              'Pairing-edge construction requires a source-proven N-linked uracil-like host and C-linked target')
    else:
        profile = inspect_attachment_profile(target.path, code, workbook=workbook)
        if placement_policy == MODEL_BASE_POLICY_ID and profile['topology_status'] == 'NO_MATCH':
            diagnostic = inspect_attachment_profile(target.path, code, workbook=workbook, carbon_bridges=True)
            if bridge := diagnostic.get('carbon_bridge'):
                raise ValueError(f"{site} {code} has a 2′,4′ carbon bridge with a "
                                 f"{bridge['branch_order'].lower()} bond to {bridge['branch_atom']}. "
                                 "Its placement and both strand bonds still require a qualified construction method.")
        _need(placement_policy == MODEL_BASE_POLICY_ID and profile['topology_status'] == 'MATCH'
              and profile['matched_profile'] == _LOCKED,
              'Selected mutation lacks a source-declared 2′-O,4′-C bridged furanose')
    generation.setdefault('source_input_policy', SOURCE_READER)
    if 'bond_representation_policy' not in generation:
        generation = source_selected_generation(target.path, code, generation)
    return CatalogueSubstitution(site,code,target.path,original,target.authority,host.path,host_bytes,
        workbook,workbook_bytes,Path(store),phenix,configured.consumer,generation,
        limits.get('native_timeout_seconds',90),limits.get('component_timeout_seconds',600))


@dataclass(frozen=True)
class FuranoseInput:
    site: str
    code: str
    entry_id: str
    source_authority: str
    snapshot: Path
    files: dict[str, bytes]
    host: Path
    host_bytes: bytes
    workbook: Path
    workbook_bytes: bytes
    placement_policy: str

    def verify_source(self, path, authority):
        _need(authority == self.source_authority and _read(path) == self.files['entry/source.cif'],
              'Furanose construction differs from the selected chemical source or its authority')

    def verify(self):
        _need(all(_read(self.snapshot/name) == data for name, data in self.files.items())
              and _read(self.host) == self.host_bytes and _read(self.workbook) == self.workbook_bytes,
              'Selected furanose construction inputs changed')


def _placement_policy(snapshot, workbook):
    request = snapshot['manifest']['request']
    return _source_placement_policy(snapshot['source'], request['component'], workbook, request['recipe'].get('rna_pucker_table'))


def _source_placement_policy(source, code, workbook, tables):
    """Identify a construction route from the source graph, native tables and workbook."""
    from .cif_rna_pucker import observed_ether_permission, permitted_pucker_tables, require_pucker_source
    from .cif_stereochemistry_audit import _values

    observed = observed_ether_permission(tables)
    profile = inspect_attachment_profile(source, code, workbook=workbook, check_at_pair=observed)
    _need(profile['topology_status'] == 'MATCH', 'Require an unambiguous sugar attachment graph')
    if profile['matched_profile'] == _LOCKED:
        return MODEL_BASE_POLICY_ID
    _need(observed and profile['matched_profile'] == 'unbridged-furanose-phosphate-v1',
          'An unbridged sugar needs the paired native pucker qualification')
    permitted_pucker_tables(tables)
    require_pucker_source(_values(source, code), tables)
    _need(_uracil_attachment(source, code, workbook, profile) == 'C'
          and profile['at_pair_check']['status'] == 'AGREES',
          'C-linked sugar construction requires a source-verified NARestraints pairing edge')
    return MODEL_EDGE_POLICY_ID


def capture_substitution(selection, consumer):
    """Read only the declared qualified snapshot, host dictionary and NARestraints workbook."""
    _need(isinstance(selection, dict) and set(selection) == {'site','snapshot','host_dictionary','workbook'},
          'A furanose substitution needs a site, qualified snapshot, host dictionary and workbook')
    site = _site(selection['site'])
    directory = _root(selection['snapshot'])
    saved = resolve_dictionary_snapshot(directory)
    _need(saved['qualification_current'] and saved['manifest']['consumer'] == consumer,
          'Furanose construction requires a dictionary qualified for the selected consumer')
    code = saved['manifest']['request']['component']
    host, workbook = (Path(selection[k]).absolute() for k in ('host_dictionary','workbook'))
    choice = FuranoseInput(site, code, saved['entry_id'], saved['manifest']['request']['source_authority'],
                          directory, {n:_read(directory/n) for n in _SNAPSHOT_FILES},
                          host, _read(host), workbook, _read(workbook), _placement_policy(saved, workbook))
    _need(resolve_dictionary_snapshot(directory)['manifest'] == saved['manifest'],
          'Qualified furanose dictionary changed during selection')
    choice.verify()
    return choice


def build_substitution(choice, frame, prepared, run, report, *, stage=None):
    """Install the verified base-anchored seed on the phosphate-prepared Coot frame."""
    choice.verify()
    root = run / (DIRECTORY if stage is None else stage)
    root.mkdir(exist_ok=False)
    _freeze(root/'snapshot', choice.files, ['entry'])
    saved = resolve_dictionary_snapshot(root/'snapshot')
    with TemporaryDirectory(prefix='furanose-placement-', dir=root) as temporary:
        temp = Path(temporary)
        host, workbook = temp/'host.cif', temp/'Ligands.xlsx'
        host.write_bytes(choice.host_bytes)
        workbook.write_bytes(choice.workbook_bytes)
        equivalent_base = choice.placement_policy == MODEL_BASE_POLICY_ID
        placement = prepare_base_anchored_furanose_from_model(
            saved['source'], saved['dictionary'], host, workbook, frame, temp/'placement',
            code=choice.code, site=choice.site, postmr_report=report,
            canonical_at_edge=False if equivalent_base else None)
        _need(placement['policy_id'] == choice.placement_policy,
              'The host and target do not support the selected sugar placement')
        prepare_furanose_bridge_seed(temp/'placement', root/'seed', **_FIT,
                                     inherit_equivalent_base_b=equivalent_base, fallback_to_host_median=equivalent_base)
    choice.verify()
    model = root/'seed/model.pdb'
    if prepared is not None:
        with prepared.open('xb') as handle:
            handle.write(_read(model))
    return model


def build_substitutions(choices, frame, prepared, run, report):
    """Use each complete seed as the next substrate, with one copy of each intermediate."""
    if len(choices) == 1:
        build_substitution(choices[0], frame, prepared, run, report)
        return
    steps = substitution_paths(len(choices))
    (run / steps[0].parent).mkdir()
    for index, (choice, step) in enumerate(zip(choices, steps, strict=True), 1):
        try:
            destination = prepared if index == len(choices) else None
            frame = build_substitution(choice, frame, destination, run, report, stage=step)
        except (OSError, ValueError) as exc:
            raise ValueError(f"Sugar construction at {choice.site} stopped: {exc}") from exc


def read_substitution(root):
    """Recover the original qualified component and the exact two ports used in the model."""
    root = _root(root)
    _need({p.name for p in root.iterdir()} == {'snapshot','seed'}, 'Unexpected furanose construction members')
    _need({p.name for p in (root/'snapshot').iterdir()} == {'resolution.json','entry'},
          'Unexpected furanose dictionary snapshot members')
    original = resolve_dictionary_snapshot(root/'snapshot')
    seed = read_furanose_bridge_seed(root/'seed')
    placement = root/'seed/placement'
    placed = _load(placement/'placement.json')
    code = original['manifest']['request']['component']
    policy = _placement_policy(original, placement/'Ligands.xlsx')
    _need(original['qualification_current'] and placed['policy_id'] == policy and seed['component'] == placed['component'] == code
          and _read(placement/'source.cif') == _read(original['source'])
          and _read(placement/'numerical.cif') == _read(original['dictionary'])
          and 'ordinary_backbone' in placed
          and 'phosphate_leaving_atom' in placed and 'base_frame_source' in placed,
          'Furanose seed differs from the qualified source, ordinary partners or mapped base')
    if policy == MODEL_BASE_POLICY_ID:
        matched_base = dict(_FIT, base_b_policy=BASE_B_POLICY)
        supported = (matched_base, dict(matched_base, site_b_policy=SITE_MEDIAN_POLICY))
    else:
        supported = (dict(_FIT, site_b_policy=SITE_MEDIAN_POLICY),)
    _need(seed['config'] in supported,
          'Furanose seed differs from the supported fit and displacement policy')
    return dict(snapshot=original, model=root/'seed/model.pdb', host_frame=placement/'frame.pdb',
                context=placed['context'], workbook=placement/'Ligands.xlsx', code=code,
                **({'unfitted_pairing_edge_seed': True} if policy == MODEL_EDGE_POLICY_ID else {}))
