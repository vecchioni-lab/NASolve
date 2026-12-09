"""Owned two-seed component qualification with conservative, portable readback.

This explicit callback qualifies isolated numerics only. It does not acquire a
source, choose chemistry, retry an attempt, adopt a model or qualify refinement.
"""
from hashlib import sha256
import math
from pathlib import Path
import re
from time import monotonic

from .failure_reporting import add_failure_note
from .campaign_records import path_in, read_record, write_record
from .cif_outer_context import OuterAllowance
from .cif_attachment_native import _capture
from .cif_candidate_qualification import CandidateQualificationProcesses, inspect_candidate_qualification_processes
from .cif_candidate_usability import reassess_complete_candidate, qualify_candidate_native, covalent_proxy_signature
from .cif_component_runtime import _tree
from .cif_dictionary_sites import _consumer, _bind_capture, _need, _read
from .cif_dictionary_store import _bytes, _json, _snapshot_destination
from .cif_generation_process import _valid_attempt_identity
from .cif_native_validation import inspect_native_bundle, NATIVE_POLICY_ID
from .cif_postmr_cache import verify_current_consumer
from .cif_triple_bond_audit import component_control_model_bytes

POLICY_ID = 'cif-two-seed-qualification-execution-v1'
LITERAL_EXECUTION = 'cif-two-seed-source-literal-rna-v1'
LITERAL_USABILITY = 'cif-isolated-source-literal-rna-usability-v1'
_LITERAL_PHIL = b'pdb_interpretation {\n secondary_structure.enabled = False\n rna_sugar_pucker_analysis.enable = False\n}\n'
ANCHOR = 'qualification_directory'
REPORT = 'qualification_execution.json'
_PHIL = b'pdb_interpretation {\n secondary_structure.enabled = False\n}\n'
_SEEDS = ('source', 'candidate')


class CandidateNativeTargetMismatch(ValueError):
    """Both seed jobs returned, and their native chemistry did not pass every check."""


class CandidateQualificationBudgetExceeded(TimeoutError):
    """No allowance remains; partial evidence grants no usable qualification."""


def _protocol(code, consumer, native_limit, total_limit, policy, *, literal_rna_basis=None, table_pin=None, observed_table_pins=None):
    _need(isinstance(code,str) and re.fullmatch(r'[A-Z0-9]{1,3}',code), 'Unsupported isolated component code')
    _consumer(consumer)
    _need(type(native_limit) is int and 1 <= native_limit <= 600
          and type(total_limit) is int and 1 <= total_limit <= 3600, 'Require bounded integer qualification deadlines')
    _need(policy is None or isinstance(policy,str), 'Invalid explicit representation policy')
    protocol = dict(policy_id=POLICY_ID, component=code, consumer=_json(_bytes(consumer)),
        native_timeout_seconds=native_limit, total_timeout_seconds=total_limit,
        bond_representation_policy=policy, seeds=list(_SEEDS))
    if literal_rna_basis is not None:
        _need(isinstance(literal_rna_basis,str) and re.fullmatch(r'[a-f0-9]{64}',literal_rna_basis),
              'Require an identified original RNA pucker review')
        protocol.update(policy_id=LITERAL_EXECUTION,literal_rna={'default_review_sha256':literal_rna_basis})
    if table_pin is not None:
        from .cif_rna_pucker import validate_table_pin
        _need(literal_rna_basis is not None, 'Only a literal RNA comparison can freeze the pucker table')
        validate_table_pin(table_pin)
        protocol['literal_rna']['table'] = table_pin
    if observed_table_pins is not None:
        from .cif_rna_pucker import validate_table_pin
        _need(literal_rna_basis is not None and table_pin is None and isinstance(observed_table_pins,dict)
              and set(observed_table_pins) in ({"rna3p"}, {"rna2p","rna3p"}),
              "Require the exact observed pucker tables, including rna3p, for a separate literal control")
        for modifier, pin in observed_table_pins.items():
            validate_table_pin(pin, modifier=modifier)
        protocol["policy_id"] = "cif-two-seed-source-literal-observed-rna-v1"
        protocol["literal_rna"]["tables"] = dict(observed_table_pins)
    return protocol


def _ref(path, root):
    data=_read(path)
    return dict(anchor=ANCHOR,path=path.relative_to(root).as_posix(),sha256=sha256(data).hexdigest(),size=len(data))


def _resolve(root, ref):
    _need(isinstance(ref,dict) and ref.get('anchor')==ANCHOR, 'Qualification artifact anchor differs')
    path=path_in(root,ref.get('path'))
    _need(_ref(path,root)==ref, 'Qualification artifact checksum differs')
    return path


def _inventory(root):
    return {n:dict(sha256=sha256(b).hexdigest(),size=len(b)) for n,b in _tree(root).items() if n!=REPORT}


def _inputs(root):
    base=root/'inputs';p=_json(_read(base/'protocol.json'))
    basis=p.get('literal_rna',{})
    _need(isinstance(basis,dict),'Invalid literal RNA basis')
    expected=_protocol(p['component'],p['consumer'],p['native_timeout_seconds'],p['total_timeout_seconds'],
                       p['bond_representation_policy'],literal_rna_basis=basis.get('default_review_sha256'),table_pin=basis.get('table'),
                       observed_table_pins=basis.get('tables'))
    _need(p==expected, 'Qualification protocol differs')
    paths=[base/'source/source.cif',base/'candidate/candidate.cif']
    models=[base/'models'/(seed+'.pdb') for seed in _SEEDS]
    expected_files={'protocol.json','isolated.phil','source/source.cif','candidate/candidate.cif','models/source.pdb','models/candidate.pdb'}
    tables = {"rna2p":basis["table"]} if "table" in basis else basis.get("tables", {})
    for modifier, pin in tables.items():
        from .cif_rna_pucker import table_bytes
        name = modifier + ".cif"
        table_bytes(base/name, pin, modifier=modifier)
        expected_files.add(name)
    _need(set(_tree(base))==expected_files, 'Qualification input scope differs')
    _need(_read(base/'isolated.phil')==(_LITERAL_PHIL if 'literal_rna' in p else _PHIL), 'Isolated qualification PHIL differs')
    for cif,model in zip(paths,models):
        _need(component_control_model_bytes(cif,p['component'])[0]==_read(model), 'Qualification coordinate seed differs from its dictionary')
    return p,paths,models,base/'isolated.phil'


def _owned_native_capture(root, ref, i, p, model, candidate, phil, state):
    """Read one original completed seed through its recorded job and checked files."""
    receipt=_resolve(root,ref);phase=f'native-{i:03d}'
    _need(receipt.name=='native_receipt.json' and receipt.parent.parent==root/'native'/f'{i:03d}', 'Native capture belongs to another phase')
    job=state['phases'][phase]['job'];finished=state['phases'][phase]['finished']
    _need(job['cwd']==dict(anchor=ANCHOR,path=receipt.parent.relative_to(root).as_posix())
          and job['timeout_seconds']<=min(p['native_timeout_seconds'],p['total_timeout_seconds']), 'Native ownership/deadline differs')
    _need(finished['status']=='COMPLETED' and finished['returncode']==0,
          f"Native qualification failed for {_SEEDS[i]} seed ({finished['status']}, return code {finished['returncode']}); inspect {receipt}")
    capture,native,_=_capture(receipt,_read(model))
    _bind_capture(capture,p['consumer'],model,[candidate],[phil])
    rows=capture['inputs'];spec=_json(_read(receipt.parent/'native_spec.json'))
    _need(spec==dict(policy_id=NATIVE_POLICY_ID,model=rows[0]['path'],dictionaries=[rows[1]['path']],phil_files=[rows[2]['path']],
        phil_namespace_policy='direct',inventory_detail='linked',policy_inventory=True,energy_inventory=True), 'Isolated native specification differs')
    _need(capture['execution']['timeout_seconds']==job['timeout_seconds'], 'Native deadline differs from its owned intent')
    _need(set(_tree(receipt.parent))=={'native_receipt.json'}|{r['path'] for r in capture['outputs']}, 'Native capture inventory differs')
    return native


def _derive(root, refs, state):
    p,paths,models,phil=_inputs(root)
    _need(isinstance(refs,list) and len(refs)==2, 'Require both independent native captures')
    qualifications=[];signatures=[];failures=[]
    for i,(ref,model) in enumerate(zip(refs,models)):
        native = _owned_native_capture(root, ref, i, p, model, paths[1], phil, state)
        q=qualify_candidate_native(*paths,model,p['component'],native,bond_representation_policy=p['bond_representation_policy'])
        if 'literal_rna' in p:
            q.update(policy_id=LITERAL_USABILITY,literal_rna=dict(p['literal_rna']))
            mappings=native.get('monomer_mappings',{}).get('rows',[])
            q['checks']['no_native_pucker_overlay']=(len(mappings)==1 and
                mappings[0].get('chem_mod_ids')=={'status':'RECORDED','ids':[]})
            q['native_usable']=all(q['checks'].values())
            q['status']='ISOLATED_NATIVE_USABILITY_PASS' if q['native_usable'] else 'REVIEW'
        if q['native_usable'] is not True:
            failed = ', '.join(name for name, passed in q['checks'].items() if not passed)
            rows = native.get('monomer_mappings', {}).get('rows', [])
            mods = rows[0].get('chem_mod_ids') if len(rows) == 1 else None
            if isinstance(mods, dict) and mods.get('status') == 'RECORDED' and mods.get('ids'):
                failed += ' (Phenix modifications: ' + ', '.join(map(str, mods['ids'])) + ')'
            failures.append(f'{_SEEDS[i]}: {failed}')
        else:
            qualifications.append(q);signatures.append(covalent_proxy_signature(native))
    if failures:
        raise CandidateNativeTargetMismatch('Independent coordinate seed is not natively usable: ' + '; '.join(failures))
    _need(signatures[0]==signatures[1], 'Covalent proxy signatures differ between coordinate seeds')
    return dict(qualification=qualifications[0],seed_qualifications=qualifications,same_covalent_proxies=True)


def read_candidate_qualification(directory):
    """Rederive completed isolated qualification without SDK access or mutation."""
    root=Path(directory).absolute();inventory=_inventory(root)
    report=read_record(root/REPORT);p,_,_,_=_inputs(root)
    fields={'schema_version','policy_id','status','scope','automatic_adoption','protocol','native_receipts',
            'elapsed_seconds','outputs','process_header_sha256','process_finish_sha256','qualification',
            'seed_qualifications','same_covalent_proxies','record_sha256'}
    _need(set(report)==fields, 'Unexpected qualification report fields')
    _need(report.get('schema_version')==1 and type(report['schema_version']) is int
          and report.get('policy_id')==p['policy_id'] and report.get('status')=='ISOLATED_NATIVE_USABILITY_PASS'
          and report.get('automatic_adoption') is False and report.get('scope')=='ISOLATED_COMPONENT_ONLY'
          and report.get('outputs')==inventory, 'Qualification report scope/inventory differs')
    elapsed=report.get('elapsed_seconds')
    _need(type(elapsed) in (int,float) and math.isfinite(elapsed) and 0<=elapsed<p['total_timeout_seconds'], 'Qualification elapsed allowance differs')
    state=inspect_candidate_qualification_processes(root)
    _need(state['state']=='STOPPED' and state['finished']['outcome']=='RETURNED'
          and set(state['phases'])=={'native-000','native-001'}
          and report.get('process_header_sha256')==state['header']['record_sha256']
          and report.get('process_finish_sha256')==state['finished']['record_sha256'], 'Qualification ownership is incomplete')
    _need(report.get('protocol')==_ref(root/'inputs/protocol.json',root), 'Qualification protocol binding differs')
    derived=_derive(root,report.get('native_receipts'),state)
    _need(all(report.get(k)==v for k,v in derived.items()), 'Saved qualification does not reproduce')
    _need(_inventory(root)==inventory, 'Qualification changed during inspection')
    return report


def execute_candidate_qualification(source,candidate,code,consumer,phenix,output,*,
        native_timeout_seconds=90,total_timeout_seconds=180,bond_representation_policy=None,_attempt_identity=None,_remaining_seconds=None,
        _literal_rna_basis=None,_literal_rna_table=None,_literal_rna_tables=None):
    """Run both isolated seeds once within a cooperative monotonic allowance.

    Time begins before preflight. Each job receives at most whole seconds left;
    late local work is refused before publication. Final atomic publication and
    owned cleanup are cooperative, not a hard wall-clock kill. Failed/interrupted
    work is preserved and must use a fresh output; no retry is inferred. An optional
    enclosing allowance also clamps both jobs and the publication boundaries.
    """
    started=monotonic()
    outer=OuterAllowance(_remaining_seconds,monotonic,CandidateQualificationBudgetExceeded)
    observed_pins = None
    if _literal_rna_tables is not None:
        _need(isinstance(_literal_rna_tables,dict)
              and all(isinstance(v,(tuple,list)) and len(v)==2 for v in _literal_rna_tables.values()),
              "Require the declared table path and fingerprint for each observed sugar state")
        observed_pins = {m:pin for m, (_,pin) in _literal_rna_tables.items()}
    p=_protocol(code,consumer,native_timeout_seconds,total_timeout_seconds,bond_representation_policy,
                literal_rna_basis=_literal_rna_basis,table_pin=_literal_rna_table[1] if _literal_rna_table else None,
                observed_table_pins=observed_pins)
    _need(_attempt_identity is None or _valid_attempt_identity(_attempt_identity), 'Invalid parent attempt identity')
    def remaining(minimum=0):
        cap=outer.remaining()
        value=total_timeout_seconds-(monotonic()-started)
        if cap is not None:value=min(value,cap)
        if value<=0 or value<minimum:raise CandidateQualificationBudgetExceeded('Qualification allowance exhausted; partial output is not usable')
        return value
    originals=[Path(source).absolute(),Path(candidate).absolute()];before=[_read(path) for path in originals]
    root=_snapshot_destination(output).resolve();installation=Path(phenix.root).resolve()
    _need(not root.is_relative_to(installation) and not installation.is_relative_to(root)
          and not any(path.resolve().is_relative_to(root) for path in originals), 'Qualification output overlaps selected inputs/installation')
    _need(verify_current_consumer(phenix,phenix.executables['phenix.ready_set'],p['consumer']), 'Selected native consumer differs')
    _need(reassess_complete_candidate(*originals,code,bond_representation_policy=bond_representation_policy)['candidate_status']=='CANDIDATE_REVIEW', 'Candidate does not preserve declared chemistry')
    # Reject unrepresentable coordinate seeds or changed tables before creating
    # an output that could otherwise look like an interrupted, unowned job.
    model_bytes=[component_control_model_bytes(path,code)[0] for path in originals]
    tables = {"rna2p":_literal_rna_table} if _literal_rna_table is not None else (_literal_rna_tables or {})
    table_payloads={}
    for modifier, (table, pin) in tables.items():
        from .cif_rna_pucker import table_bytes
        table_payloads[modifier]=table_bytes(table,pin,modifier=modifier)
    _need([_read(path) for path in originals]==before, 'Selected qualification inputs changed during preflight')
    remaining();root.mkdir(parents=True,exist_ok=False)
    base=root/'inputs';base.mkdir()
    for seed,data in zip(_SEEDS,before):
        folder=base/seed;folder.mkdir();(folder/(seed+'.cif')).write_bytes(data)
    for modifier,data in table_payloads.items():
        (base/(modifier+".cif")).write_bytes(data)
    (base/'protocol.json').write_bytes(_bytes(p));(base/'isolated.phil').write_bytes(_LITERAL_PHIL if 'literal_rna' in p else _PHIL)
    (base/'models').mkdir()
    for seed,data in zip(_SEEDS,model_bytes):
        (base/'models'/(seed+'.pdb')).write_bytes(data)
    p,paths,models,phil=_inputs(root)
    owner=CandidateQualificationProcesses(root,attempt_identity=_attempt_identity);sealed=False
    try:
        refs=[]
        for i,model in enumerate(models):
            limit=min(native_timeout_seconds,int(remaining(1)))
            result=inspect_native_bundle(model,[paths[1]],root/'native'/f'{i:03d}',phenix.executables['phenix.python'],environment=phenix.environment,
                phenix_version=phenix.version,timeout_seconds=limit,phil_files=[phil],inventory_detail='linked',policy_inventory=True,energy_inventory=True,
                _process_runner=owner.runner(f'native-{i:03d}'))
            remaining();receipt=Path(result['native_directory']).absolute()/'native_receipt.json'
            _need(receipt.parent.parent==root/'native'/f'{i:03d}', 'Native adapter returned another capture')
            refs.append(_ref(receipt,root))
        state=inspect_candidate_qualification_processes(root);derived=_derive(root,refs,state)
        _need([_read(path) for path in originals]==before, 'Selected qualification inputs changed')
        _need(verify_current_consumer(phenix,phenix.executables['phenix.ready_set'],p['consumer']), 'Native consumer changed during qualification')
        remaining();_need(owner.finish('RETURNED'), 'Native cleanup remains unverified');sealed=True
        state=inspect_candidate_qualification_processes(root);inventory=_inventory(root)
        remaining();elapsed=monotonic()-started
        report=dict(schema_version=1,policy_id=p['policy_id'],status='ISOLATED_NATIVE_USABILITY_PASS',scope='ISOLATED_COMPONENT_ONLY',automatic_adoption=False,
            protocol=_ref(base/'protocol.json',root),native_receipts=refs,elapsed_seconds=elapsed,outputs=inventory,
            process_header_sha256=state['header']['record_sha256'],process_finish_sha256=state['finished']['record_sha256'],**derived)
        remaining()  # final cooperative boundary, before atomic publication
        return write_record(root/REPORT,report)
    except BaseException as exc:
        if not sealed:
            try:owner.finish('RAISED')
            except Exception as seal_error:add_failure_note(exc, 'Ownership completion could not be sealed', seal_error)
        raise


def make_candidate_qualifier(phenix,code,*,native_timeout_seconds=90,total_timeout_seconds=180,bond_representation_policy=None):
    """Return the four-argument callback accepted by cache-first acquisition.

    Creating the callback performs no SDK discovery or execution, so cache hits
    remain independent of the installation. Evidence is retained in fresh output.
    """
    def qualify(source,candidate,consumer,output):
        result=execute_candidate_qualification(source,candidate,code,consumer,phenix,output,
            native_timeout_seconds=native_timeout_seconds,total_timeout_seconds=total_timeout_seconds,bond_representation_policy=bond_representation_policy)
        return result['qualification']
    return qualify
