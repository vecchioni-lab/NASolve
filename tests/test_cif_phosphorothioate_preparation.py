"""Public frozen sulfur preparations. The isolated native receipt here is synthetic."""
import json
import shutil
from unittest.mock import patch

import pytest

from nasolve.cif_dictionary_bundle import prepare_dictionary_bundle, read_dictionary_bundle
from nasolve.cif_dictionary_sites import prepare_dictionary_sites, read_dictionary_sites
from nasolve.cif_dictionary_store import resolve_qualified_dictionary
from nasolve.cif_linked_preparation import _render, component_values
from nasolve.cif_postmr_cache import _API, _ENERGY
from nasolve.cif_stereochemistry_audit import _coordinates
from .test_cif_dictionary_bundle import CONTEXT
from .test_cif_fana import numerical
from .test_cif_phosphorothioate_sites import case
from .test_cif_preparation_qualification import POLICY, qualification


def public_inputs(directory):
    directory.mkdir()
    (source, reference, model, _), setup = case(directory)
    code = setup['code']
    values = component_values(source, code)
    xyz = _coordinates({k.lower():v for k,v in values.items()}, source=True)[1]
    for i, axis in enumerate('xyz'):
        values['_chem_comp_atom.'+axis] = [str(xyz[n][i]) for n in values['_chem_comp_atom.atom_id']]
    values = numerical(values)
    for k in ('_chem_comp_angle.comp_id', '_chem_comp_chir.comp_id'):
        values[k] = [code]*len(values[k])
    isolated = directory/'isolated.cif'
    isolated.write_text(_render(values, code))
    consumer = {'name':'Phenix/CCTBX', 'version':'SYNTHETIC', 'executable_sha256':'c'*64}
    for field, files in [('api_sources', _API), ('energy_sources', _ENERGY)]:
        consumer[field] = [{'anchor':'phenix_installation','path':'lib/site-packages/'+f,'sha256':'a'*64}
                           for f in files]
    snapshot = directory/'snapshot'
    resolve_qualified_dictionary(source, code, directory/'store', snapshot, source_authority='EXPLICIT',
        recipe={'policy_id':'SYNTHETIC_SULFUR_STORE','bond_representation_policy':POLICY},
        generator={'name':'SYNTHETIC','version':'test'}, consumer=consumer,
        acquire=lambda:dict(candidate=isolated, qualification=qualification(source,isolated,code),
            provenance=dict(converged=False,stopping='TEST',notes=['Synthetic isolated transport.'])))
    component = dict(snapshot=snapshot, contexts=setup['contexts'],
        phosphorothioate_reaction=dict(reference=reference,hands=setup['hands'],links=setup['link_inputs']))
    common = dict(model=model,consumer=consumer,native_context=CONTEXT,
                  expected_links=[['D:3','D:4'],['D:4','D:5']])
    return component, common


def prepare(mode, component, common, out):
    if mode=='site':
        return prepare_dictionary_sites(output=out,**component,**common)
    return prepare_dictionary_bundle([component],output=out,**common)


@pytest.mark.parametrize('mode',['site','bundle'])
def test_public_sulfur_authority_and_links_survive_cold_reopen(tmp_path, mode):
    originals=tmp_path/'originals'
    component, common=public_inputs(originals)
    reaction=component['phosphorothioate_reaction']
    declared_pairs=[(c.read_bytes(),p.read_bytes()) for c,p in reaction['links']]
    out=tmp_path/'prepared'
    receipt=prepare(mode,component,common,out)
    assert receipt['automatic_adoption'] is False and receipt['status']=='PREPARED_REVIEW'
    relocated=tmp_path/'relocated'
    out.rename(relocated)
    shutil.rmtree(originals)
    files={p.relative_to(relocated):(p.read_bytes(),p.stat().st_mtime_ns)
           for p in relocated.rglob('*') if p.is_file()}
    reader=read_dictionary_sites if mode=='site' else read_dictionary_bundle
    with patch('subprocess.Popen',side_effect=AssertionError('Reopening must not run Phenix')):
        reopened=reader(relocated)
    assert reopened['report']==receipt
    assert set(reopened['projections'])=={'D:4'}
    assert [(c.read_bytes(),p.read_bytes()) for c,p in reopened['link_inputs']]==declared_pairs
    for side in ('before','after'):
        dictionaries=reopened[side+'_dictionaries']
        phils=reopened[side+'_phils']
        for link, application in reopened['link_inputs']:
            assert dictionaries.count(link)==1 and phils.count(application)==1
    plan=reopened['preparation'] if mode=='site' else reopened['preparations'][0]
    site,=plan['sites']
    assert site['site_geometry']['phosphorus']['declared_hand']==reaction['hands']['D:4']
    assert plan['roles']['sulfur']=='S2P' and plan['roles']['leaving_oxygen']=='OP3'
    assert all((relocated/p).read_bytes()==value and (relocated/p).stat().st_mtime_ns==stamp
               for p,(value,stamp) in files.items())


@pytest.mark.parametrize('mode',['site','bundle'])
@pytest.mark.parametrize('fault',['flipped_hand','omitted_hand','omitted_site'])
def test_public_sulfur_requires_explicit_hand_at_every_exact_site(tmp_path, mode, fault):
    component,common=public_inputs(tmp_path/'originals')
    hands=component['phosphorothioate_reaction']['hands']
    if fault=='flipped_hand':
        hands['D:4']='negative' if hands['D:4']=='positive' else 'positive'
    elif fault=='omitted_hand':
        hands.clear()
    else:
        model=common['model']
        lines=model.read_text().splitlines()
        copies=[line[:6]+f'{i:5d}'+line[11:21]+'E'+line[22:]
                for i,line in enumerate(lines,1000) if line[17:20]=='XPS']
        assert copies
        model.write_text('\n'.join([*lines[:-1],*copies,'END'])+'\n')
    out=tmp_path/'out'
    with pytest.raises(ValueError,match='hand|site'):
        prepare(mode,component,common,out)
    assert not out.exists()


@pytest.mark.parametrize('mode',['site','bundle'])
def test_cold_reader_rederives_phosphorus_authorization(tmp_path,mode):
    from nasolve.cif_dictionary_bundle import _files
    component,common=public_inputs(tmp_path/'originals')
    out=tmp_path/'out'
    prepare(mode,component,common,out)
    shutil.rmtree(tmp_path/'originals')
    path=(out if mode=='site' else out/'components/XPS')/'site_receipt.json'
    receipt=json.loads(path.read_bytes())
    hands=receipt['phosphorothioate_reaction']['hands']
    hands['D:4']='negative' if hands['D:4']=='positive' else 'positive'
    path.write_text(json.dumps(receipt))
    if mode=='bundle':
        envelope=out/'bundle_receipt.json'
        bundle=json.loads(envelope.read_bytes())
        bundle['files']=_files(out)
        envelope.write_text(json.dumps(bundle))
    reader=read_dictionary_sites if mode=='site' else read_dictionary_bundle
    with pytest.raises(ValueError,match='hand'):
        reader(out)
