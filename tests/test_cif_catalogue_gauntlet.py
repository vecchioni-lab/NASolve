"""Exercise interruption, frozen identity and verified evidence retention."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import zipfile
import pytest
from nasolve import cif_catalogue_gauntlet as m

@pytest.fixture
def planned(tmp_path):
    root=tmp_path/'audit';root.mkdir();(root/'sources').mkdir();(root/'passes').mkdir()
    (root/'Ligands.xlsx').write_bytes(b'workbook')
    entries=[]
    for code in ['AAA','BBB','CCC']:
        p=root/'sources'/(code+'.cif');p.write_text(code)
        entries.append(dict(code=code,source='sources/'+code+'.cif',source_sha256=m.digest(p),authority='EXPLICIT'))
    m.write(root/'plan.json',dict(policy=m.POLICY,workbook_sha256=m.digest(root/'Ligands.xlsx'),entries=entries))
    return root

def run(root, worker, **kw):
    return m.run(root,'test',runner=worker,identity='test-runtime',**kw)

def good(root, entry, work):
    (work/'evidence.txt').write_text(entry['code']*1000)
    return dict(status='ISOLATED_QUALIFIED')

def test_resume_skips_completed_and_losslessly_archives(planned):
    calls=[]
    def worker(*args):calls.append(args[1]['code']);return good(*args)
    first=run(planned,worker,max_cases=1)
    assert first['counts']=={'ISOLATED_QUALIFIED':1,'PENDING':2}
    case=planned/'passes/test/AAA'
    assert not (case/'work').exists()
    with zipfile.ZipFile(case/'evidence.zip') as z:assert z.read('evidence.txt')==b'AAA'*1000
    result=run(planned,worker)
    assert calls==['AAA','BBB','CCC'] and result['counts']=={'ISOLATED_QUALIFIED':3}

def test_interrupted_case_restarts_without_repeating_finished(planned):
    calls=[]
    def worker(root,entry,work):
        calls.append(entry['code'])
        if entry['code']=='BBB':
            (work/'partial.txt').write_text('preserve me');raise KeyboardInterrupt
        return good(root,entry,work)
    with pytest.raises(KeyboardInterrupt):run(planned,worker)
    assert calls==['AAA','BBB']
    assert (planned/'passes/test/BBB/work/partial.txt').read_text()=='preserve me'
    resumed=[]
    def finish(*args):resumed.append(args[1]['code']);return good(*args)
    assert run(planned,finish)['counts']=={'ISOLATED_QUALIFIED':3}
    assert resumed==['BBB','CCC']

def test_changed_runtime_requires_separate_pass(planned):
    run(planned,good,max_cases=1)
    with pytest.raises(ValueError,match='Changed code'):
        m.run(planned,'test',runner=good,identity='different')
    assert m.run(planned,'new',runner=good,identity='different',max_cases=1)['counts']['ISOLATED_QUALIFIED']==1

def test_source_and_result_tampering_refuse(planned):
    run(planned,good,max_cases=1)
    p=planned/'sources/BBB.cif';original=p.read_bytes();p.write_text('changed')
    with pytest.raises(ValueError,match='Frozen source changed'):run(planned,good)
    p.write_bytes(original)
    p=planned/'passes/test/AAA/result.json';data=json.loads(p.read_text());data['status']='OTHER';p.write_text(json.dumps(data))
    with pytest.raises(ValueError,match='Saved result changed'):run(planned,good)

def test_archive_corruption_preserves_expanded_evidence(planned):
    run(planned,good,max_cases=1,archive=False)
    case=planned/'passes/test/AAA';m.archive_case(case)
    (case/'work').mkdir();(case/'work/evidence.txt').write_text('new evidence')
    with pytest.raises(ValueError,match='changed before pruning'):m.archive_case(case)
    assert (case/'work/evidence.txt').read_text()=='new evidence'

def test_verified_partial_deletion_can_resume(planned):
    run(planned,good,max_cases=1,archive=False)
    case=planned/'passes/test/AAA';original=(case/'work/evidence.txt').read_bytes();m.archive_case(case)
    (case/'work').mkdir();(case/'work/evidence.txt').write_bytes(original)
    m.archive_case(case);assert not (case/'work').exists()

def test_live_acquisition_never_restarts(tmp_path,monkeypatch):
    from nasolve import cif_acquisition_attempt as a
    monkeypatch.setattr(a,'inspect_acquisition_request',lambda p:dict(state='RECORDED',availability='BLOCKED',attempts=[]))
    monkeypatch.setattr(a,'acquire_dictionary_attempt',lambda *a,**k:pytest.fail('launched duplicate'))
    with pytest.raises(RuntimeError,match='no duplicate'):
        m.acquire_or_resume(tmp_path/'s','ABC',tmp_path/'store',tmp_path/'request','EXPLICIT',None,None,{})

def test_kernel_lock_blocks_duplicate_batch(planned):
    folder=planned/'passes/test';folder.mkdir()
    from nasolve.campaign_process import exclusive_lock,CampaignProcessError
    with exclusive_lock(folder/'pass.lock'):
        with pytest.raises(CampaignProcessError,match='already active'):run(planned,good)

def test_failed_completed_case_does_not_repeat(planned):
    calls=[]
    def worker(*args):calls.append(args[1]['code']);raise ValueError('chemical review')
    assert run(planned,worker)['counts']=={'REVIEW':3}
    run(planned,worker);assert calls==['AAA','BBB','CCC']

def test_relocation_preserves_completed_outcomes(planned):
    run(planned,good)
    moved=planned.with_name('relocated');planned.rename(moved)
    assert run(moved,lambda *a:pytest.fail('reran native'))['counts']=={'ISOLATED_QUALIFIED':3}

def test_budget_boundary_keeps_pending(planned):
    result=run(planned,lambda *a:pytest.fail('exceeded disk allowance'),max_disk_mb=0.00001)
    assert result['counts']=={'PENDING':3}


def test_blocked_case_stops_pass_and_retains_work(planned):
    calls=[]
    def worker(root,entry,work):
        calls.append(entry['code']);(work/'partial.txt').write_text('keep')
        return dict(status='BLOCKED',detail='Unknown worker ownership')
    result=run(planned,worker)
    assert calls==['AAA'] and result['counts']=={'BLOCKED':1,'PENDING':2}
    assert (planned/'passes/test/AAA/work/partial.txt').read_text()=='keep'
    assert not (planned/'passes/test/AAA/evidence.zip').exists()


def test_archive_receipt_tampering_preserves_remaining_files(planned):
    run(planned,good,max_cases=1)
    case=planned/'passes/test/AAA';(case/'work').mkdir()
    (case/'work/evidence.txt').write_text('AAA'*1000)
    receipt=m.read(case/'archive.json');receipt['members']={}
    m.write(case/'archive.json',receipt)
    with pytest.raises(ValueError,match='member receipt changed'):m.archive_case(case)
    assert (case/'work/evidence.txt').exists()


def test_sealed_native_result_reused_after_outer_interruption(tmp_path,monkeypatch):
    from nasolve import cif_acquisition_attempt as a
    request=tmp_path/'request';attempt=request/'attempts/attempt-0001';attempt.mkdir(parents=True)
    m.write(attempt/'result.json',dict(acquisition={'status':'PREPARED_AND_FROZEN'}))
    monkeypatch.setattr(a,'inspect_acquisition_request',lambda p:dict(state='RECORDED',availability='AVAILABLE',attempts=[dict(state='STOPPED',number=1,finished=dict(outcome='RETURNED'))]))
    verified=[]
    monkeypatch.setattr(a,'read_acquisition_result',lambda p,n:verified.append((p,n)))
    monkeypatch.setattr(a,'acquire_dictionary_attempt',lambda *a,**k:pytest.fail('repeated sealed native job'))
    result=m.acquire_or_resume(tmp_path/'source','AAA',tmp_path/'store',request,'EXPLICIT',None,None,{})
    assert result['status']=='PREPARED_AND_FROZEN' and verified==[(request,1)]


@pytest.mark.parametrize('kind',['hydroxyl','ether','dna','unsupported','missing_table'])
def test_diagnostic_pucker_selection_requires_source_graph_and_installed_tables(tmp_path,kind):
    from tests.test_cif_phenix_configuration import sdk_at
    from tests.test_postmr_ribose_transport import local_component
    from nasolve.cif_stereochemistry_audit import _values
    from nasolve.ligand_profiles import _emit
    from nasolve.cif_rna_pucker import ETHER_PUCKER_PERMISSION, HYDROXYL_PUCKER_PERMISSION
    sdk,library=sdk_at(tmp_path/'sdk')
    for modifier in ('rna2p','rna3p'):
        table=library/'chem_data/geostd/rna_dna'/('mod_'+modifier+'.cif')
        table.parent.mkdir(parents=True,exist_ok=True)
        if kind!='missing_table':table.write_text('data_mod_'+modifier+'\n')
    if kind=='ether':
        source=tmp_path/'ether.cif';source.write_bytes((Path(__file__).parent/'fixtures/public_ccd/UY1.cif').read_bytes());code='UY1'
    else:source=local_component(tmp_path);code='RXG'
    values=_values(source,code)
    if kind=='dna':values['_chem_comp.type']=['DNA LINKING']
    if kind=='unsupported':values['_chem_comp_atom.charge'][values['_chem_comp_atom.atom_id'].index("O2'")]='1'
    source.write_text(_emit(values));before=source.read_bytes();original={'sentinel':True}
    result=m.source_pucker_generation(source,code,original,sdk.root)
    assert source.read_bytes()==before and original=={'sentinel':True}
    if kind in {'dna','unsupported','missing_table'}:assert result==original
    elif kind=='ether':assert result['rna_pucker_table']['policy_id']==ETHER_PUCKER_PERMISSION
    else:assert result['rna_pucker_table']['policy_id']==HYDROXYL_PUCKER_PERMISSION



def test_owned_milestone_exception_is_visible_and_never_executed(planned):
    plan=m.read(planned/'plan.json')
    plan['entries'][1]['hold']=dict(owner='Cedar',milestone='Q06',reason='Explicitly parked')
    m.write(planned/'plan.json',plan);calls=[]
    def worker(*args):calls.append(args[1]['code']);return good(*args)
    result=run(planned,worker)
    assert calls==['AAA','CCC'] and result['counts']=={'ISOLATED_QUALIFIED':2,'HELD':1}
    assert result['results'][1]['hold']['milestone']=='Q06'
    assert run(planned,lambda *a:pytest.fail('repeated completed cohort'))['counts']==result['counts']


def test_unowned_exception_is_rejected(planned):
    plan=m.read(planned/'plan.json');plan['entries'][0]['hold']={'reason':'skip'}
    m.write(planned/'plan.json',plan)
    with pytest.raises(ValueError,match='owner, milestone'):run(planned,good)


def test_reviewed_catalogue_plan_records_identity_without_relabelling_source(tmp_path,monkeypatch):
    from types import SimpleNamespace
    import restraints.residue_library as library
    from nasolve import curated_ligands
    rows=[{'Ligand code':'DB','Base Analog':'B','Sugar Type':'DNA','Glycosidic atom':'N9','N2':'O2','O6':'N6',
           'Name':"2'-DEOXYISOGUANINE-5'-MONOPHOSPHATE",'Notes':'placeholder: IGU wrong in pdb'},
          {'Ligand code':'1WA'}, {'Ligand code':'C'}]
    monkeypatch.setattr(library,'load_residue_records',lambda:rows)
    class Resources:
        def joinpath(self,*args):return tmp_path/'workbook'
    (tmp_path/'workbook').write_bytes(b'frozen catalogue')
    monkeypatch.setattr(m,'files',lambda name:Resources())
    calls=[]
    def source(code,**kwargs):
        calls.append(code)
        if code=='DB':raise FileNotFoundError('no DB source')
        p=tmp_path/(code+'.cif');p.write_text('data_'+code+'\n')
        return SimpleNamespace(path=p,authority='NATIVE',kind='test-source')
    monkeypatch.setattr(curated_ligands,'ligand_source',source)
    raw=m.initialize(tmp_path/'raw',tmp_path/'ready_set')
    assert 'source' not in next(e for e in raw['entries'] if e['code']=='DB')
    calls.clear()
    plan=m.initialize(tmp_path/'prepared',tmp_path/'ready_set',reviewed_preparation=True)
    assert calls==['DP','C','IGU']  # Literal RNA C must not become the user alias DC.
    bycode={e['code']:e for e in plan['entries']}
    assert bycode['DB']['prepared_component']=='IGU'
    assert bycode['1WA']['prepared_component']=='DP'
    assert 'prepared_component' not in bycode['C']
    assert (tmp_path/'prepared/sources/DB.cif').read_text()=='data_IGU\n'
    assert m.verify_plan(tmp_path/'prepared')==plan
    corrupted=deepcopy(plan);corrupted['entries'][-1]['prepared_component']='IG'
    m.write(tmp_path/'prepared/plan.json',corrupted)
    with pytest.raises(ValueError,match='identity'):m.verify_plan(tmp_path/'prepared')
    rows[0]['Sugar Type']='RNA'
    with pytest.raises(ValueError,match='placeholder'):m.initialize(tmp_path/'bad',tmp_path/'ready_set',reviewed_preparation=True)


def test_probe_uses_prepared_component_but_preserves_catalogue_row(tmp_path,monkeypatch):
    from types import SimpleNamespace
    from nasolve import cif_generation_input as generation
    entry={'code':'DB','prepared_component':'IGU','identity_policy':'catalogue-placeholder-deoxyisoguanine-v1',
           'source':'sources/DB.cif','authority':'NATIVE'}
    (tmp_path/'sources').mkdir();(tmp_path/'sources/DB.cif').write_text('data_IGU')
    seen=[]
    monkeypatch.setattr(generation,'source_selected_generation',lambda s,c,g:(seen.append(c) or g))
    monkeypatch.setattr(m,'source_pucker_generation',lambda s,c,g,r:(seen.append(c) or g))
    monkeypatch.setattr(m,'acquire_or_resume',lambda s,c,*a:(seen.append(c) or {'status':'qualified'}))
    result=m.probe(tmp_path,entry,tmp_path/'case',tmp_path/'store',SimpleNamespace(root=tmp_path),SimpleNamespace(generation={}))
    assert result['status']=='ISOLATED_QUALIFIED' and seen==['IGU']*3
    assert entry['code']=='DB'
