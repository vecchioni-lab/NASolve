"""Resumable, serial developer audit of frozen component sources.

This is an isolated dictionary gauntlet, not polymer construction or refinement.
Native acquisition, qualification and stopped-process checks retain their owners.
"""
from pathlib import Path
from hashlib import sha256
from importlib.resources import files
from collections import Counter
import argparse
import json
import os
import re
import shutil
import time
import zipfile

from .campaign_process import exclusive_lock

POLICY = 'cif-catalogue-gauntlet-v1'

def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()

def write(p, data):
    """Atomic compact progress; a crash cannot publish a partial JSON result."""
    p = Path(p)
    temp = p.with_name(p.name + '.writing')
    if temp.is_symlink() or p.is_symlink():
        raise ValueError('Symlinked progress output')
    with temp.open('w') as f:
        json.dump(data, f, indent=2, sort_keys=True, allow_nan=False)
        f.write('\n'); f.flush(); os.fsync(f.fileno())
    os.replace(temp, p)
    fd = os.open(p.parent, os.O_RDONLY)
    try: os.fsync(fd)
    finally: os.close(fd)

def result_write(p, value):
    value = dict(value)
    value['record_sha256'] = sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()
    write(p, value)

def result_read(p):
    value = read(p)
    claimed = value.pop('record_sha256')
    if sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest() != claimed:
        raise ValueError('Saved result changed')
    return value

def read(p):
    return json.loads(Path(p).read_text())

def directory(p):
    p = Path(p).absolute()
    if any(x.is_symlink() for x in (p, *p.parents)):
        raise ValueError('Audit paths cannot traverse symlinks')
    return p

def runtime_digest():
    root = Path(__file__).parent
    return sha256(''.join(str(p.relative_to(root)) + ':' + digest(p) + '\n'
                         for p in sorted(root.rglob('*.py'))).encode()).hexdigest()

def reviewed_catalogue_component(code, rows):
    """Use only reviewed identities; never apply single-letter user aliases to CCD rows."""
    from .component_normalization import POLICY as preferred_policy, preferred_component
    if code == 'DB':
        expected={'Base Analog':'B','Sugar Type':'DNA','Glycosidic atom':'N9','N2':'O2','O6':'N6'}
        if not rows or any(any(r.get(k)!=v for k,v in expected.items())
                           or 'DEOXYISOGUANINE' not in str(r.get('Name','')).upper()
                           or 'placeholder' not in str(r.get('Notes','')).lower() for r in rows):
            raise ValueError('DB placeholder disagrees with reviewed deoxy-isoguanine identity')
        return 'IGU', 'catalogue-placeholder-deoxyisoguanine-v1'
    target=preferred_component(code)
    return target, preferred_policy if target!=code else None


def initialize(root, ready_set, codes=None, holds=None, *, reviewed_preparation=False):
    from restraints.residue_library import load_residue_records
    from .curated_ligands import ligand_source, LigandDictionarySource
    root = directory(root)
    if root.exists(): raise FileExistsError(root)
    workbook = files('restraints').joinpath('data', 'Ligands.xlsx').read_bytes()
    records = load_residue_records()
    available = {r['Ligand code'] for r in records}
    chosen = sorted(available if codes is None else set(codes))
    if not chosen or not set(chosen) <= available or any(not isinstance(c,str) or not re.fullmatch(r'[A-Z0-9]{1,5}',c) for c in chosen): raise ValueError('Unknown or unsafe catalogue selection')
    holds = {} if holds is None else holds
    if not isinstance(holds, dict) or not set(holds) <= set(chosen): raise ValueError('Hold requires a selected component')
    for hold in holds.values(): validate_hold(hold)
    root.mkdir(parents=True)
    (root/'sources').mkdir(); (root/'passes').mkdir()
    (root/'Ligands.xlsx').write_bytes(workbook)
    entries = []
    for code in chosen:
        row = dict(code=code, catalogue=[r for r in records if r['Ligand code']==code])
        if code in holds: row['hold'] = holds[code]
        selected_code, policy = reviewed_catalogue_component(code,row['catalogue']) if reviewed_preparation else (code,None)
        if policy is not None:row.update(prepared_component=selected_code,identity_policy=policy)
        try:
            if len(selected_code) <= 3:
                selected = ligand_source(selected_code, ready_set_executable=Path(ready_set))
            else:
                # The existing catalogue supports five-character CCD IDs even
                # where the ordinary PDB mutation interface is three-character.
                from .cif_phenix_configuration import _library
                from .cif_catalogue import _source
                ccd = _library(Path(ready_set).resolve().parent.parent)/'chem_data/chemical_components'
                info, _ = _source(ccd, selected_code)
                if info['status'] != 'RECORDED': raise ValueError('Installed CCD: '+info['status'])
                selected = LigandDictionarySource(selected_code, ccd/info['reference']['path'], 'NATIVE', 'installed-phenix-ccd')
            source = selected.path.read_bytes()
            target = root/'sources'/(code+'.cif')
            target.write_bytes(source)
            row.update(source='sources/'+code+'.cif', source_sha256=digest(target),
                       authority=selected.authority, source_kind=selected.kind)
        except (ValueError, OSError, KeyError) as exc:
            row.update(source_error=type(exc).__name__+': '+str(exc))
        entries.append(row)
    plan = dict(policy=POLICY, workbook_sha256=sha256(workbook).hexdigest(), entries=entries,
                scope='ISOLATED_SOURCE_GENERATION_AND_NATIVE_QUALIFICATION; NO_POLYMER_OR_DIFFRACTION')
    if reviewed_preparation:plan['input_mode']='reviewed-preparation-v1'
    write(root/'plan.json', plan)
    return plan

def validate_hold(hold):
    if (not isinstance(hold, dict) or set(hold) != {'owner', 'milestone', 'reason'}
            or any(not isinstance(v, str) or not v.strip() for v in hold.values())):
        raise ValueError('Hold requires an explicit owner, milestone and reason')


def verify_plan(root):
    plan = read(root/'plan.json')
    if plan['policy'] != POLICY or digest(root/'Ligands.xlsx') != plan['workbook_sha256']:
        raise ValueError('Frozen catalogue changed')
    mode=plan.get('input_mode','literal-source')
    if mode not in {'literal-source','reviewed-preparation-v1'}:raise ValueError('Unknown catalogue input mode')
    for row in plan['entries']:
        target,policy=reviewed_catalogue_component(row['code'],row.get('catalogue',[])) if mode=='reviewed-preparation-v1' else (row['code'],None)
        if row.get('prepared_component',row['code'])!=target or row.get('identity_policy')!=policy:
            raise ValueError('Frozen catalogue identity route changed')
        if policy is None and 'prepared_component' in row:raise ValueError('Unexpected catalogue identity route')
        if 'hold' in row: validate_hold(row['hold'])
        if not re.fullmatch(r'[A-Z0-9]{1,5}', row['code']): raise ValueError('Invalid catalogue code')
        if 'source' in row:
            if not re.fullmatch(r'[A-Z0-9]{1,5}', row['code']) or row['source'] != 'sources/'+row['code']+'.cif':
                raise ValueError('Invalid frozen source path')
            p = root/row['source']
            if p.is_symlink() or digest(p) != row['source_sha256']: raise ValueError('Frozen source changed')
    return plan

def native_context(phenix_root, threads):
    from .phenix_runtime import installation_from_candidate
    from .cif_phenix_configuration import configure_dictionary_engine
    from .cif_generation_input import POLICY_ID
    env = dict(os.environ, OPENBLAS_NUM_THREADS=str(threads), OMP_NUM_THREADS=str(threads),
               VECLIB_MAXIMUM_THREADS=str(threads), PYTHONDONTWRITEBYTECODE='1')
    sdk = installation_from_candidate(phenix_root, 'explicit gauntlet', env)
    cfg = configure_dictionary_engine(sdk, expected_dialect='CHEMICAL_COMPONENTS_CIF',
        source_input_policy=POLICY_ID, single_block_steps=180, timeout_seconds=180, max_attempts=3)
    return sdk, cfg

def acquire_or_resume(source, code, store, request, authority, sdk, cfg, generation, recovery=None):
    from .cif_acquisition_attempt import acquire_dictionary_attempt, inspect_acquisition_request, read_acquisition_result
    state = inspect_acquisition_request(request)
    attempts = state.get('attempts', [])
    if attempts and attempts[-1]['state']=='STOPPED':
        last = attempts[-1]
        if last['finished']['outcome']=='RETURNED':
            read_acquisition_result(request, last['number'])
            return read(request/'attempts'/f"attempt-{last['number']:04d}"/'result.json')['acquisition']
        if last['finished'].get('error_type') not in {'KeyboardInterrupt', 'SystemExit'}:
            raise ValueError('Previous native attempt failed; retained for comparison, not silently repeated')
    if state['state'] != 'NOT_RECORDED' and state['availability'] != 'AVAILABLE':
        raise RuntimeError('Acquisition is live, unknown or exhausted; no duplicate job launched')
    result = acquire_dictionary_attempt(source, code, store, request, source_authority=authority,
        consumer=cfg.consumer, generation=generation, phenix=sdk, connected_order_failure=recovery,
        native_timeout_seconds=90, total_timeout_seconds=300, max_attempts=3)
    return result['acquisition']

def source_pucker_generation(source, code, generation, installation):
    """Use existing source-eligible RNA permissions, never a residue-name list.

    These request both literal-source and native-overlay qualification. They do
    not excuse a target mismatch or select a linked reaction for a polymer.
    """
    from .cif_stereochemistry_audit import _values
    from .cif_rna_pucker import (available_hydroxyl_tables, available_methyl_ether_tables,
                                pucker_reference_permission, require_pucker_source)
    if 'rna_pucker_table' in generation:
        return generation
    values = _values(source, code)
    if [' '.join(t.upper().split()) for t in values.get('_chem_comp.type', ())] != ['RNA LINKING']:
        return generation
    hydroxyl = available_hydroxyl_tables(installation)
    if hydroxyl is not None:
        pin = pucker_reference_permission(hydroxyl)
        try:
            require_pucker_source(values, pin)
        except ValueError:
            pass
        else:
            return dict(generation, rna_pucker_table=pin)
    tables = available_methyl_ether_tables(installation)
    if tables is not None:
        permission = pucker_reference_permission(tables)
        try:
            require_pucker_source(values, permission)
        except ValueError:
            pass
        else:
            return dict(generation, rna_pucker_table=permission)
    return generation


def probe(root, entry, case, store, sdk, cfg):
    from .cif_generation_input import source_selected_generation
    from .cif_acquisition_attempt import inspect_acquisition_request
    from .cif_acquisition_recovery import read_connected_order_failure
    if 'source' not in entry: return dict(status='SOURCE_UNAVAILABLE', detail=entry['source_error'])
    source = root/entry['source']; code = entry.get('prepared_component',entry['code'])
    generation = source_selected_generation(source, code, cfg.generation)
    generation = source_pucker_generation(source, code, generation, sdk.root)
    first = case/'request'
    try:
        result = acquire_or_resume(source, code, store, first, entry['authority'], sdk, cfg, generation)
        return dict(status='ISOLATED_QUALIFIED', acquisition=result, recovery=False)
    except (ValueError, RuntimeError) as exc:
        state = inspect_acquisition_request(first)
        if state.get('availability')=='BLOCKED' and state['state']!='NOT_RECORDED': raise
        attempts = state.get('attempts', [])
        proof = read_connected_order_failure(first, len(attempts)) if attempts else None
        if proof is None: raise exc
        result = acquire_or_resume(source, code, store, case/'recovery', entry['authority'], sdk, cfg,
                                   generation, recovery=(first, len(attempts)))
        return dict(status='ISOLATED_QUALIFIED', acquisition=result, recovery=True)

def tree(root):
    result = {}
    for p in sorted(root.rglob('*')):
        if p.is_symlink(): raise ValueError('Unexpected symlink in native evidence')
        if p.is_file(): result[p.relative_to(root).as_posix()] = digest(p)
        elif not p.is_dir(): raise ValueError('Unexpected special evidence file')
    return result

def archive_case(case):
    """Lossless verified capsule, then prune only this completed owned work tree.

    Interrupted deletion resumes by checking the remaining subset against the
    already verified archive. No input, store entry or other run is removed.
    """
    case = directory(case)
    result = result_read(case/'result.json')
    if result.get('status') in {'INTERRUPTED','BLOCKED'}: return
    work = case/'work'; archive = case/'evidence.zip'; receipt = case/'archive.json'
    if not work.exists() and not archive.exists(): return
    if archive.exists():
        saved = read(receipt)
        if digest(archive) != saved['sha256']: raise ValueError('Archived evidence changed')
        members = saved['members']
        with zipfile.ZipFile(archive) as z:
            if {n:sha256(z.read(n)).hexdigest() for n in z.namelist()} != members:
                raise ValueError('Archive member receipt changed')
    else:
        members = tree(work)
        temporary = case/'evidence.zip.writing'
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for name in members: z.write(work/name, name)
        with zipfile.ZipFile(temporary) as z:
            if {n:sha256(z.read(n)).hexdigest() for n in z.namelist()} != members:
                raise ValueError('Archive verification failed')
        write(receipt, dict(sha256=digest(temporary), members=members))
        os.replace(temporary, archive)
    if work.exists():
        remaining = tree(work)
        if any(members.get(n)!=h for n,h in remaining.items()):
            raise ValueError('Native evidence changed before pruning')
        shutil.rmtree(work)

def run(root, pass_id, *, phenix_root=None, threads=2, seconds=3600, max_cases=None,
        max_disk_mb=2048, archive=True, runner=None, identity=None):
    root = directory(root); plan = verify_plan(root)
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', pass_id): raise ValueError('Invalid pass ID')
    if not 1 <= threads <= 4 or seconds <= 0 or max_disk_mb <= 0: raise ValueError('Invalid resource bounds')
    folder = directory(root/'passes'/pass_id); folder.mkdir(exist_ok=True)
    with exclusive_lock(folder/'pass.lock'):
        sdk=cfg=None
        native_binding={'mode':'injected-test'}
        if runner is None:
            from .cif_generation_acquisition import generation_dictionary_options
            sdk,cfg=native_context(phenix_root,threads)
            native_binding=dict(consumer=cfg.consumer, generation=generation_dictionary_options(cfg.generation))
        binding = dict(policy=POLICY, plan_sha256=digest(root/'plan.json'),
                       runtime_sha256=identity or runtime_digest(), threads=threads, native=native_binding,
                       recipe='source-preserving-v2;180-steps;180s-builder;90s-native;300s-attempt;3-interruption-attempts')
        config = folder/'pass.json'
        if config.exists() and read(config)!=binding: raise ValueError('Changed code/plan/recipe: start a new pass ID')
        if not config.exists(): write(config, binding)
        started = time.monotonic(); completed=0
        for entry in plan['entries']:
            case = directory(folder/entry['code']); case.mkdir(exist_ok=True); result_path=case/'result.json'
            saved = result_read(result_path) if result_path.exists() else None
            if saved and (saved.get('code')!=entry['code'] or saved.get('pass_sha256')!=digest(config) or saved.get('source_sha256')!=entry.get('source_sha256')): raise ValueError('Result binding changed')
            if saved and saved['status'] not in {'INTERRUPTED','BLOCKED'}:
                if archive: archive_case(case)
                continue
            if time.monotonic()-started >= seconds or (max_cases is not None and completed >= max_cases): break
            size = sum(p.stat().st_size for p in root.rglob('*') if p.is_file())
            if size >= max_disk_mb*1024**2 or shutil.disk_usage(root).free < 2*1024**3: break
            work = case/'work'; work.mkdir(exist_ok=True)
            print('START '+entry['code'], flush=True); start=time.monotonic()
            try:
                if 'hold' in entry:
                    value=dict(status='HELD', hold=entry['hold'])
                elif runner is None:
                    if sdk is None: sdk,cfg=native_context(phenix_root,threads)
                    value=probe(root,entry,work,folder/'store',sdk,cfg)
                else: value=runner(root,entry,work)
            except KeyboardInterrupt:
                result_write(result_path,dict(code=entry['code'],status='INTERRUPTED',source_sha256=entry.get('source_sha256'),pass_sha256=digest(config),elapsed_seconds=time.monotonic()-start))
                raise
            except Exception as exc:
                # Unknown ownership cannot be archived or restarted blindly.
                from .cif_acquisition_attempt import inspect_acquisition_request
                states=[inspect_acquisition_request(work/n) for n in ['request','recovery'] if (work/n).exists()]
                blocked=any(s['state']!='NOT_RECORDED' and s['availability']=='BLOCKED' for s in states)
                value=dict(status='BLOCKED' if blocked else 'REVIEW',error_type=type(exc).__name__,detail=str(exc))
            if 'prepared_component' in entry:value.update(prepared_component=entry['prepared_component'],identity_policy=entry['identity_policy'])
            value.update(code=entry['code'],source_sha256=entry.get('source_sha256'),pass_sha256=digest(config),elapsed_seconds=round(time.monotonic()-start,3))
            result_write(result_path,value);completed+=1
            if archive: archive_case(case)
            print('DONE '+entry['code']+' '+value['status'],flush=True)
            if value['status'] == 'BLOCKED':
                # Do not accumulate more jobs while an earlier worker's
                # ownership or stopping state remains unknown.
                break
        return summary(root,pass_id)

def summary(root, pass_id):
    root=directory(root);plan=verify_plan(root);folder=root/'passes'/pass_id
    outcomes=[]
    for entry in plan['entries']:
        p=folder/entry['code']/'result.json'
        outcomes.append(result_read(p) if p.exists() else dict(code=entry['code'],status='PENDING'))
    return dict(pass_id=pass_id,total=len(outcomes),counts=dict(Counter(r['status'] for r in outcomes)),results=outcomes)

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    p=sub.add_parser('plan');p.add_argument('root',type=Path);p.add_argument('--phenix-root',type=Path,required=True);p.add_argument('--codes',nargs='+');p.add_argument('--holds',type=Path);p.add_argument('--reviewed-preparation',action='store_true')
    p=sub.add_parser('run');p.add_argument('root',type=Path);p.add_argument('--pass-id',required=True);p.add_argument('--phenix-root',type=Path,required=True)
    p.add_argument('--threads',type=int,default=2);p.add_argument('--seconds',type=int,default=3600);p.add_argument('--max-cases',type=int);p.add_argument('--max-disk-mb',type=int,default=2048);p.add_argument('--keep-expanded',action='store_true')
    p=sub.add_parser('status');p.add_argument('root',type=Path);p.add_argument('--pass-id',required=True)
    args=parser.parse_args(argv)
    if args.action=='plan':
        result=initialize(args.root,args.phenix_root/'bin/phenix.ready_set',args.codes,read(args.holds) if args.holds else None,reviewed_preparation=args.reviewed_preparation)
        print(json.dumps(dict(entries=len(result['entries']),plan=str(args.root/'plan.json'))));return 0
    if args.action=='status': result=summary(args.root,args.pass_id)
    else: result=run(args.root,args.pass_id,phenix_root=args.phenix_root,threads=args.threads,seconds=args.seconds,
                    max_cases=args.max_cases,max_disk_mb=args.max_disk_mb,archive=not args.keep_expanded)
    print(json.dumps(result,indent=2));return 0

if __name__=='__main__': raise SystemExit(main())
