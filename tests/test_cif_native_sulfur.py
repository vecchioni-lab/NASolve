"""A native phosphorus volume may change only as its actual bonded geometry predicts."""
from copy import deepcopy
from itertools import combinations
from math import acos, degrees, hypot

import pytest

from nasolve.cif_dictionary_sites import _cross_site_proxies
from nasolve.cif_linked_qualification import site_definition_checks
from nasolve.cif_native_sulfur import normalized_sulfur_volumes, sulfur_site_roles
from nasolve.cif_phosphorothioate_sites import POLICY_ID, prepare_internal_phosphorothioate_sites
from .test_cif_phosphorothioate_sites import case


def geometry(z=1.7, order=(1,2,3), hand='positive'):
    # Cartesian vectors give an independent signed triple product. The program
    # sees only the incident lengths and angles, never these vectors.
    vectors={1:(1.6,0.,0.), 2:(-0.5,1.4,0.), 3:(-0.6,-0.7,z)}
    names=[(4,'AS','P'),(3,'DG',"O3'"),(4,'AS','OP1'),(4,'AS','S2P'),(4,'AS',"O5'")]
    atoms=[dict(i_seq=i,atom_id=name,label=f'{res}:{name}',
                identity=dict(model_id='',chain_id='D',resseq=str(res),icode='',resname=code,altloc=''))
           for i,(res,code,name) in enumerate(names)]

    def proxy(indices, **fields):
        return dict(i_seqs=list(indices),atoms=[atoms[i]['label'] for i in indices],**fields)

    lengths={i:hypot(*v) for i,v in vectors.items()}
    bonds=[proxy([i,0],distance_ideal=length,weight=1.) for i,length in lengths.items()]
    angles=[]
    for i,j in combinations(vectors,2):
        product=sum(a*b for a,b in zip(vectors[i],vectors[j],strict=True))
        angles.append(proxy([j,0,i],angle_ideal=degrees(acos(product/(lengths[i]*lengths[j]))),weight=1.))
    a,b,c=(vectors[i] for i in order)
    volume=(a[0]*(b[1]*c[2]-b[2]*c[1])
            +a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))
    chis=[proxy([0,*order],volume_ideal=volume,both_signs=False,weight=25.,origin_id=7)]
    native=dict(atoms=atoms,geometry=dict(proxy_details=dict(bond_simple=bonds,angle=angles,chirality=chis)))
    plan=dict(site='D:4',site_geometry=dict(phosphorus=dict(declared_hand=hand,
              ordered_neighbors=[['D:3',"O3'"],['D:4','OP1'],['D:4','S2P']])))
    sites=sulfur_site_roles([dict(policy_id=POLICY_ID,roles=dict(phosphorus='P'),sites=[plan])])
    return native,sites,volume


@pytest.mark.parametrize(('order','z','hand'),[
    ((1,2,3),1.7,'positive'), ((2,1,3),1.7,'positive'),
    ((2,3,1),1.7,'positive'), ((3,1,2),-1.7,'negative'), ((1,3,2),-1.7,'negative')])
def test_order_and_physical_hand_set_the_signed_volume(order,z,hand):
    native,sites,known=geometry(z,order,hand)
    original=deepcopy(native)
    normalized,amounts=normalized_sulfur_volumes(native,sites)
    observed,=normalized['geometry']['proxy_details']['chirality']
    expected,=original['geometry']['proxy_details']['chirality']
    assert observed=={**expected,'volume_ideal':1 if known>0 else -1}
    assert amounts['D:4']==pytest.approx(dict(native_volume_A3=known,geometry_volume_A3=known))
    assert native==original


@pytest.mark.parametrize('damage',['opposite_hand','wrong_volume','different_endpoint','unsigned',
    'missing_hand','duplicate_hand','missing_bond','duplicate_bond','missing_angle','duplicate_angle',
    'flat','impossible_angles'])
def test_sulfur_volume_requires_one_signed_restraint_and_unique_bonded_ideals(damage):
    native,sites,_=geometry()
    details=native['geometry']['proxy_details']
    chis=details['chirality']
    hand=chis[0]
    if damage=='opposite_hand':
        hand['volume_ideal']*=-1
    elif damage=='wrong_volume':
        hand['volume_ideal']+=.01
    elif damage=='different_endpoint':
        hand['i_seqs'][-1]=4
    elif damage=='unsigned':
        hand['both_signs']=True
    elif damage=='missing_hand':
        chis.clear()
    elif damage=='duplicate_hand':
        chis.append(deepcopy(hand))
    elif damage=='flat':
        details['angle'][0]['angle_ideal']=180.
    elif damage=='impossible_angles':
        for angle in details['angle']:
            angle['angle_ideal']=150.
    else:
        change,kind=damage.split('_')
        rows=details['bond_simple' if kind=='bond' else 'angle']
        if change=='duplicate':
            rows.append(deepcopy(rows[0]))
        else:
            rows.pop(0)
    with pytest.raises(ValueError):
        normalized_sulfur_volumes(native,sites)


def test_only_explained_change_in_magnitude_is_removed_from_cross_site_comparison():
    initial,sites,first=geometry()
    final,_,second=geometry(1.76)
    baseline,_=normalized_sulfur_volumes(initial,sites)
    updated,_=normalized_sulfur_volumes(final,sites)
    prior=_cross_site_proxies(baseline,'chirality')
    assert first!=second and prior==_cross_site_proxies(updated,'chirality')
    for field,value in [('weight',26.),('origin_id',8)]:
        modified=deepcopy(updated)
        modified['geometry']['proxy_details']['chirality'][0][field]=value
        assert prior!=_cross_site_proxies(modified,'chirality')
    reordered,_,_=geometry(order=(2,1,3))
    reordered,_=normalized_sulfur_volumes(reordered,sites)
    assert prior!=_cross_site_proxies(reordered,'chirality')


@pytest.mark.parametrize(('change','expected'),[
    ('verified','PASS'),('omitted_policy','REVIEW'),('ordinary_policy','REVIEW'),
    ('wrong_source_type','REVIEW'),('wrong_native_class','REVIEW'),('different_group','REVIEW')])
def test_observed_nonpolymer_group_needs_the_exact_sulfur_site_policy(tmp_path,change,expected):
    args,options=case(tmp_path)
    preparation=prepare_internal_phosphorothioate_sites(*args,**options)
    plan,=preparation['sites']
    metadata=dict(group=plan['expected_native_group'],classification=dict(status='RECORDED',value='undetermined'))
    native={'monomer_mappings':{'rows':[dict(site=plan['site'],metadata=metadata)]}}
    if change=='omitted_policy':
        preparation.pop('policy_id')
    elif change=='ordinary_policy':
        from nasolve.cif_dictionary_sites import FULL_MODEL_POLICY_ID
        preparation['policy_id']=FULL_MODEL_POLICY_ID
    elif change=='wrong_source_type':
        plan['source_polymer_type']='NON-POLYMER'
    elif change=='wrong_native_class':
        metadata['classification']['value']='DNA'
    elif change=='different_group':
        metadata['group']='DNA'
    results=site_definition_checks(native,[preparation])
    group,=[r for r in results if r['check']=='effective-site-polymer-group:D:4']
    assert group['status']==expected
    if change in ('omitted_policy','ordinary_policy'):
        assert not sulfur_site_roles([preparation])
