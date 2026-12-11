"""Source-declared thiophene may change representation, not chemistry."""
from math import cos, sin, pi
import pytest
from tests.test_cif_five_ring_representation import pair as cn_pair, inspect, A, B, POLICY as OLD
from tests.test_cif_aromatic_representation import add_angles
from tests.test_cif_stereochemistry_audit import write

POLICY='cif-source-declared-neutral-thiophene-aromatic-v1'

def pair():
    v,g=cn_pair(('N','C','C','C','C'))
    for d in (v,g):
        for k in d:
            if k.startswith((A,B)):d[k].pop(5)
        d[A+'type_symbol'][0]='S'
        for axis in 'xyz':
            d[A+'pdbx_model_Cartn_'+axis+'_ideal']=[str(0 if axis=='z' else (1.2 if n.startswith('r') else 2.2)*(cos if axis=='x' else sin)(2*pi*int(n[1:])/5)) for n in d[A+'atom_id']]
    g[A+'type_energy'][0]='S';add_angles(g)
    return v,g

@pytest.mark.parametrize('renamed',[False,True])
def test_complete_thiophene_is_new_policy_only_and_source_selected(tmp_path,renamed):
    from nasolve.cif_generation_input import source_selected_generation
    from nasolve.cif_source_representation import generation_representation_contract
    v,g=pair()
    if renamed:
        mapping={n:'Z'+str(i) for i,n in enumerate(v[A+'atom_id'])}
        for d in (v,g):
            for k in d:
                if k.split('.')[-1].startswith('atom_id'):d[k]=[mapping.get(x,x) for x in d[k]]
                if k.startswith((A,B)):d[k]=list(reversed(d[k]))
    r=inspect(tmp_path,v,g,POLICY)
    assert r['status']=='CANDIDATE_REVIEW'
    assert r['bond_representation']['status']=='SOURCE_DECLARED_EQUIVALENT'
    ring=r['bond_representation']['equivalent_rings'][0]
    assert ring['family']=='neutral-thiophene-single-bridge-substituents'
    assert 'source_divalent_sulfur' in ring
    assert inspect(tmp_path,v,g,OLD)['status']=='REJECTED'
    source=tmp_path/'source.cif';initial={'source_input_policy':'cif-source-reader-preparation-v1'}
    assert source_selected_generation(source,'Q17',initial)['bond_representation_policy']==POLICY
    contract=generation_representation_contract(source,'Q17',POLICY)
    assert len(contract['allowed_systems'])==1 and len(contract['allowed_systems'][0])==5

@pytest.mark.parametrize('defect',['partial','charge','changed_charge','missing_charge','flags','hydrogen',
    'sulfur_substituent','sulfur_double','one_double','changed_atom','nitrogen','second_sulfur','outside_order','chord'])
def test_thiophene_flags_cannot_authorize_wrong_valence_or_changed_state(tmp_path,defect):
    v,g=pair()
    if defect=='partial':g[B+'type'][0]='single'
    if defect=='charge':
        for d in (v,g):d[A+'charge'][0]='1'
    if defect=='changed_charge':g[A+'charge'][0]='1'
    if defect=='missing_charge':v[A+'charge'][0]='?'
    if defect=='flags':v[B+'pdbx_aromatic_flag'][0]='N'
    if defect=='hydrogen':g[A+'type_symbol'][-1]='D'
    if defect=='sulfur_substituent':
        for d in (v,g):d[B+'atom_id_1'][5]='r0'
        add_angles(g)
    if defect=='sulfur_double':v[B+'value_order'][0]='DOUB'
    if defect=='one_double':v[B+'value_order'][1]='SING'
    if defect=='changed_atom':g[A+'type_symbol'][0]='O'
    if defect=='nitrogen':
        for d in (v,g):d[A+'type_symbol'][1]='N'
    if defect=='second_sulfur':
        for d in (v,g):
            d[A+'type_symbol'][1]='S'
            for k in d:
                if k.startswith((A,B)):d[k].pop(5)
        add_angles(g)
    if defect=='outside_order':g[B+'type'][5]='double'
    if defect=='chord':
        for d in (v,g):
            for k in d:
                if k.startswith(B):d[k].append('Q17' if k.endswith('comp_id') else 'r1' if k.endswith('atom_id_1') else 'r4' if k.endswith('atom_id_2') else '1.4' if k.endswith('value_dist') else '0.02' if k.endswith('value_dist_esd') else 'N' if k.endswith('pdbx_aromatic_flag') else 'SING')
        add_angles(g)
    result=inspect(tmp_path,v,g,POLICY)
    assert result['status']=='REJECTED'

@pytest.mark.parametrize('defect',['none','partial','outside','charge'])
def test_thiophene_native_contract_checks_complete_ring_and_source_charge(tmp_path,defect):
    from nasolve.cif_source_representation import generation_representation_contract,native_representation_check
    from tests.test_cif_source_representation import expected,snapshot
    v,g=pair();source=write(tmp_path/'source.cif',v);e=expected(source);n=snapshot(e)
    contract=generation_representation_contract(source,'Q17',POLICY)
    allowed={tuple(edge) for edge in contract['allowed_systems'][0]}
    for row in n['bonds']:
        if tuple(row['atoms']) in allowed:row['native_order']=1.5
    if defect=='partial':next(row for row in n['bonds'] if tuple(row['atoms']) in allowed)['native_order']=1
    if defect=='outside':next(row for row in n['bonds'] if tuple(row['atoms']) not in allowed)['native_order']=2
    if defect=='charge':n['atoms'][0]['native_atom_charge']=1
    r=native_representation_check(n,e,contract,coordinates=True,charges=True)
    assert (r['status']=='SOURCE_REPRESENTATION_PASS')==(defect=='none')
