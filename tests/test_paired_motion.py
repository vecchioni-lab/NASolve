"""Diagnostic only. Never send an unsupported request to the usual selector."""
import json
import gemmi
import numpy as np
import pytest

from nasolve import cli
from .test_checkpoint_density import packet
from nasolve.checkpoints import _file_reference


def example(tmp_path):
    run = packet(tmp_path)
    model = run / 'AutoRefine/round_001/refined_001.pdb'
    lines = [model.read_text().splitlines()[0]]
    for i in range(1, 7):
        for j, (name, dx) in enumerate([(" P  ", 0), (" C4'", 2), (" O3'", 4.4)]):
            pos = float(6*i + dx + (4 if i >= 4 else 0))
            lines.append(f"ATOM  {3*i+j:5} {name}  DT A{i:4}    {pos:8.3f}{0.:8.3f}{0.:8.3f}"
                         f"{1.:6.2f}{23.:6.2f}          {name.strip()[0]:>2}  ")
    model.write_text('\n'.join(lines + ['END', '']))
    registry = run/'AutoRefine/checkpoints.json'
    doc = json.loads(registry.read_text())
    doc['checkpoints'][1]['model'] = _file_reference(model, run)
    observations = run/'measured.mtz'
    observations.write_bytes(b"input")
    doc['checkpoints'][1]['observations'] = _file_reference(observations, run)
    registry.write_text(json.dumps(doc))
    return run, model, model.with_suffix('.mtz')


def test_check_flags_breaks_and_retains_registry(tmp_path, monkeypatch):
    run, model, maps = example(tmp_path)
    before = (run/'AutoRefine/checkpoints.json').read_bytes()
    for fn in ['discover_phenix', 'save_config', 'execute_refine_doctor']:
        monkeypatch.setattr(cli, fn, lambda *a, **kw: pytest.fail('unexpected launch or state change'))
    out = tmp_path/'new inspection'
    assert cli.main(['refine-doctor', str(run), '--from', 'refine-001', '--helix-check', str(out)]) == 0
    report = json.loads((out/'helix.json').read_text())
    assert report['checkpoint'] == 'refine-001' and not report['selection_applied']
    assert all('nearby_green' in row for row in report['sites'])
    assert len(report['sites']) == 6 and report['breaks'] == [['A:3','A:4']]
    assert (out/'index.html').exists() and (out/'sites.tsv').exists()
    assert (run/'AutoRefine/checkpoints.json').read_bytes() == before
    assert cli.main(['refine-doctor','--helix-files', str(model), str(maps), '--helix-check', str(out)]) == 2
    model.write_text(model.read_text()+'\n')
    assert cli.main(['refine-doctor',str(run),'--from','refine-001','--helix-check',str(tmp_path/'bad')]) == 2


def test_explicit_inputs_and_conflicts(tmp_path):
    run, model, maps = example(tmp_path)
    args = ['refine-doctor', '--helix-files', str(model), str(maps)]
    result = tmp_path/'review'
    assert cli.main(args + ['--helix-check', str(result)]) == 0
    assert json.loads((result/'helix.json').read_text())['checkpoint'] is None
    assert cli.main(args + ['--cycles','2','--helix-check',str(tmp_path/'unwanted')]) == 2
    assert cli.main(args) == 2
    assert cli.main(args + ['--helix-check',str(tmp_path/'x'),'--try-helix',str(result/'helix.json')]) == 2
    model.write_text(model.read_text().replace('20.000','30.000'))
    assert cli.main(args + ['--helix-check',str(tmp_path/'wrong-cell')]) == 2


def test_refinement_observes_returned_checkpoint(tmp_path,monkeypatch):
    from types import SimpleNamespace
    from nasolve import refinement_paired_motion as helix
    from nasolve.config import AppConfig
    run,_,_ = example(tmp_path)
    path=tmp_path/'note.json'
    path.write_text('{}')
    outcome=SimpleNamespace(status='AUTOREFINE_REVIEW',message='fixture',exit_code=0,run_directory=run,
        checkpoint_id='refine-001',parent_checkpoint='postmr',report_path=path,
        model_path=None,model_cif=None,reflection_cif=None,map_coefficients=None,statistics={},
        log_path=path,selected_as_current=False)
    monkeypatch.setattr(cli,'execute_autorefine',lambda *a,**kw:outcome)
    monkeypatch.setattr(cli,'load_config',lambda:AppConfig())
    monkeypatch.setattr(cli,'save_config',lambda *a:None)
    monkeypatch.setattr(cli,'remember_phenix',lambda *a:None)
    monkeypatch.setattr(cli,'resolve_view_profile',lambda *a,**kw:None)
    monkeypatch.setattr(cli,'discover_phenix',lambda *a,**kw:SimpleNamespace(
        version='2.2.1',environment={},executables={'phenix.refine':path,'phenix.mtz.dump':path}))
    out=tmp_path/'new'
    assert cli.main(['autorefine',str(run),'--helix-check',str(out)])==0
    assert json.loads((out/'helix.json').read_text())['checkpoint']=='refine-001'
    assert 'id="mapRange" type="range" min="0.2" max="2" step="0.2"' in (out/'index.html').read_text()


def test_clusters_need_same_unbroken_rail():
    from nasolve.refinement_paired_motion import _windows
    rows=[dict(connected=k!=0, site=f"A:{k}", red=k in {0,4,7,10}, mixed=k==4,
               green=None if k!=4 else {}) for k in range(11)]
    rows[6]['connected']=False
    result=_windows(rows)
    assert [r['sites'] for r in result]==[['A:0','A:1','A:2','A:3','A:4'],['A:7','A:8','A:9','A:10']]
    assert result[0]['candidates']==result[0]['mixed']==1
    rows[4]['red']=False
    assert _windows(rows)==result[1:]


def test_invalid_inputs_stop_before_discovery(tmp_path,monkeypatch):
    import hashlib
    from nasolve import phenix_runtime
    monkeypatch.setattr(phenix_runtime,'discover_phenix',lambda *a,**kw:pytest.fail("native discovery"))
    _,m,t=example(tmp_path)
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    req=dict(schema="nasolve.helix-motion/1",input_sha256=dict(model=digest(m),maps=digest(t)),work_only=True,
             work=dict(file=t.name,sha256=digest(t)),factors=dict(file=t.name,sha256=digest(t)),tracks=[])
    p=t.parent/'try.json'
    out=tmp_path/'trial'
    for work in [req['work'],dict(file=t.name,sha256="0"*64),dict(file='../'+t.name,sha256=digest(t))]:
        p.write_text(json.dumps(dict(req,work=work)))
        assert cli.main(['refine-doctor','--helix-files',str(m),str(t),'--helix-check',str(out),
                         '--try-helix',str(p)])==2
        assert not out.exists()


def test_nearby_lobe_is_distinct_from_an_escape():
    from nasolve.refinement_paired_motion import _lobes
    offsets = np.array([[2.,0,0],[3.,0,0]])
    main, diff = np.array([.5,1.]), np.array([4.,3.])
    near, escape = _lobes(offsets, main, diff, red=False)
    assert near['diff'] == 4 and escape is None
    near, escape = _lobes(offsets, main, diff, red=True)
    assert near['main'] == .5 and escape['shift'] == [3.,0,0]
    assert _lobes(offsets, main, diff-2, red=True) == (None, None)


def test_paired_display_uses_validated_images_and_compares_only_complete_roles():
    from nasolve.refinement_paired_motion import paired_display, comparison_views
    track = dict(left=['U:1','U:2','U:3'], right=['V:1','K:5','K:4'],
                 step=np.array([12.,-4.,18.]), tips=1)
    panel, = paired_display({'tracks':[track]})
    assert panel == dict(axis=track['left'], partner=track['right'],
                         tips=1, partner_shift=[-12.,4.,-18.])
    parent, zero, moved = {}, {}, {}
    comparison_views(parent, {'zero':zero,'moved':moved})
    assert parent['current_role']=='parent' and moved['current_role']=='moved'
    assert parent['compare'] == {'zero':'zero/index.html','moved':'moved/index.html'}
    assert moved['compare'] == {'parent':'../index.html','zero':'../zero/index.html'}
    assert zero['compare'] == {'parent':'../index.html','moved':'../moved/index.html'}
    with pytest.raises(ValueError):
        comparison_views({}, {'../foreign':{}})


def test_standalone_map_has_no_invented_rail_or_comparison(tmp_path):
    _, model, maps = example(tmp_path)
    out = tmp_path/'view'
    assert cli.main(['refine-doctor','--helix-files',str(model),str(maps),'--helix-check',str(out)]) == 0
    screen = json.loads((out/'helix.json').read_text())
    assert 'paired' not in screen and 'compare' not in screen
    assert 'id="diffLevel"' in (out/'index.html').read_text()


def test_bend_windows_lift_the_return_and_count_distinct_stations():
    pytest.importorskip('scipy')
    from nasolve.topostitch_helix_motion import turns
    i = np.arange(21)
    left, right = ([f'{c}:{j}' for j in order] for c,order in [('U',i+1),('V',21-i)])
    step = np.array([0.,0.,21*3.4])
    tr = dict(left=left, right=right, tips=2, step=step)
    names = "C1' N1 C2 N3 C4 C5 C6".split()
    g = dict(tracks=[tr], table={s:('A',dict.fromkeys(names,k)) for k,s in enumerate(left+right)})
    xyz = np.zeros((42,3))
    xyz[:,2] = np.tile(i*3.4,2)
    xyz[21:23] += step
    rows = turns(g,xyz)
    assert len(rows)==42 and max(r['ring_deg'] for r in rows)<1.e-5
    tr.update(tips=0,step=np.zeros(3))
    xyz[21:23] -= step
    xyz[:,0] = np.tile(3.4*np.maximum(0,i-10),2)
    rows = turns(g,xyz)
    assert len(rows)==8
    centre, = (r for r in rows if r['window']==21)
    assert (centre['axis'],centre['partner'])==('U:11','V:11')
    assert centre['ring_deg']==pytest.approx(45.)
    assert centre['sugar_deg']==pytest.approx(45.)
    tr.update(left=left[:12],right=right[:12],tips=1,step=step)
    assert turns(g,xyz)==[]


def test_motion_lifts_partner_back_and_preserves_a_finite_flank():
    pytest.importorskip("scipy")
    from nasolve.topostitch_helix_motion import frames
    from nasolve.topostitch_helix import _span, _contacts
    assert _span("L:12..10")==["L:12","L:11","L:10"]
    assert _contacts("TA")==[("N3","N1"),("O4","N6")]
    with pytest.raises(ValueError): _contacts("TT")
    z=np.arange(12.)*3.3
    xyz=np.zeros((24,3))
    xyz[:12,0]=4
    xyz[12:,0]=-4
    xyz[:,2]=np.tile(z,2)
    step=np.array([0.,0.,3.3*12])
    track=dict(centres=xyz[:12]*[0,0,1],step=step,tips=2,left=[str(j) for j in range(12)],
               groups=[([j],[j+12]) for j in range(12)])
    g=dict(table={str(j):('A',{"C1'":j})for j in range(12)},xyz=xyz,tracks=[track])
    xyz[12:14]+=step
    centre,ids,axes,coefs,_=frames(g)
    np.testing.assert_allclose(centre[12:14]-centre[:2],[step,step])
    np.testing.assert_array_equal(ids[:12],ids[12:])
    np.testing.assert_allclose(np.linalg.det(axes),1.)
    np.testing.assert_allclose(coefs.sum(1),1.)
    # Move a directed stretch across an open end in the declared mate.
    # Both rails travel together. No connection to a new successor is made.
    from nasolve.topostitch_helix import guide_window
    track['right'] = [f"V:{j}" for j in range(12, 0, -1)]
    track['left'] = [f"U:{j}" for j in range(1, 13)]
    g['table'] = {f"U:{j+1}":('A',{"C1'":j}) for j in range(12)}
    span = ["U:10","U:3"]
    selection = guide_window(g,span)
    assert selection['axis']==['U:10','U:11','U:12','U:1','U:2','U:3']
    assert selection['partner']==['V:3','V:2','V:1','V:12','V:11','V:10']
    local, pairs, _, weights, _ = frames(dict(g,window=selection))
    np.testing.assert_allclose(local[12:14]-local[:2],[step,step])
    assert np.array_equal(np.flatnonzero(weights[pairs].any(1)),sorted(selection['atoms']))
    assert not weights[3:9].any()
    assert np.array_equal(weights[pairs[:12]],weights[pairs[12:]])
    for bad in (None, [], "U:10..3", ["U:1","V:4"], ["U:2","U:1"], ["U:7","U:7"]):
        with pytest.raises(ValueError):
            guide_window(g,bad)
    xyz[12:14]-=step
    track['tips']=0
    with pytest.raises(ValueError,match="repeat"):
        guide_window(g,span)
    with pytest.raises(ValueError,match="flank"):
        guide_window(g,["U:1","U:6"])
    assert guide_window(g,["U:4","U:9"])["axis"]==track['left'][3:9]
    assert (frames(g)[3][[0,-1]]==0.).all()


def test_map_context_has_one_whole_translation_and_no_invented_link():
    from nasolve.refinement_paired_motion import _nearby
    s=gemmi.Structure()
    s.cell=gemmi.UnitCell(40,45,50,90,90,90)
    s.spacegroup_hm='P 1'
    got=_nearby([dict(site='A:1',xyz=[1,0,0]),dict(site='A:2',xyz=[2,0,0]),
                 dict(site='Z:7',xyz=[38,0,0])],dict(patches={'A:1':''}),s)
    assert len(got['A:1'])==1
    point=got['A:1'][0]
    assert point['op']=='x,y,z' and point['cell']==[-1,0,0] and point['site']=='Z:7'
    np.testing.assert_allclose(point['shift'],[-3,0,0])


def test_helix_view_options_and_actual_atoms(tmp_path):
    _, model, maps = example(tmp_path)
    out = tmp_path/'view'
    assert cli.main(['refine-doctor','--helix-files',str(model),str(maps),'--helix-check',str(out)]) == 0
    report = json.loads((out/'helix.json').read_text())
    scene = report['nucleotides']
    layer = [scene['copies'][i] for i in scene['near']['A:1']]
    a = next(r for r in layer if r['site']=='A:1' and r['asu'])
    assert [r[0] for r in a['atoms']] == ['P', "C4'", "O3'"]
    assert not a['sticks']
    html = (out/'index.html').read_text()
    for key in ('fade','bases','symmetry','contrast'):
        assert f'id="{key}"' in html


def test_helix_copies_use_one_full_screw_even_without_a_phosphate():
    from nasolve.refinement_paired_motion import _nucleotide_scene
    s = gemmi.Structure()
    s.spacegroup_hm = 'P 65'
    s.cell = gemmi.UnitCell(51,51,56,90,90,120)
    model = gemmi.Model(1)
    chain = gemmi.Chain('G')
    residue = gemmi.Residue()
    residue.name, residue.seqid = 'DC', gemmi.SeqId('2')
    for name, x in [('N1',0),('C2',1.36),('O2',2.57)]:
        a = gemmi.Atom()
        a.name, a.element = name, gemmi.Element(name[0])
        a.pos = gemmi.Position(22+x,12,9)
        residue.add_atom(a)
    chain.add_residue(residue)
    model.add_chain(chain)
    op = gemmi.Op('y,-x+y,z+1/6')
    def mate(a):
        frac = op.apply_to_xyz(s.cell.fractionalize(a.pos).tolist())
        return s.cell.orthogonalize(gemmi.Fractional(frac[0]+1,frac[1]-1,frac[2])).tolist()
    rows = [{'site':'B:1','xyz':mate(residue[0])}]
    scene = _nucleotide_scene(s, model, rows)
    layer = [scene['copies'][i] for i in scene['near']['B:1']]
    image = next(r for r in layer if r['op']==op.triplet() and r['cell']==[1,-1,0])
    assert not image['asu'] and image['site']=='G:2' and image['sticks']==[[0,1],[1,2]]
    np.testing.assert_allclose([a[2] for a in image['atoms']], [mate(a) for a in residue], atol=1e-7)


def test_signed_rows_and_work_provenance(tmp_path):
    from nasolve.topostitch_helix import support
    cell=gemmi.UnitCell(32,38,41,90,90,90)
    hkl=np.column_stack([np.arange(1,66),-np.arange(1,66),np.ones(65)])
    def mtz(name,columns,rows=hkl):
        m=gemmi.Mtz(with_base=True)
        m.spacegroup=gemmi.find_spacegroup_by_name('P 1')
        m.set_cell_for_all(cell)
        m.add_dataset('toy')
        values=[]
        for label,val in columns.items():
            m.add_column(label,'Q' if label.startswith('SIG') else 'F')
            values.append(np.full(len(rows),val))
        m.set_data(np.column_stack([rows,*values]).astype('f'))
        path=tmp_path/name
        m.write_to_file(str(path))
        return path
    w=mtz("work.mtz",dict(F=10,SIGF=1))
    z=dict(FOBS=10,SIGFOBS=1,FMODEL=8,FCALC=8,PHIFCALC=0,K_MASK=0,FMASK=0,PHIFMASK=0,
           R_FREE_FLAGS=0,K_ISOTROPIC=1,K_ANISOTROPIC=1)
    t={'F-obs':10,'SIGF-obs':1,'F-obs-filtered':10,'SIGF-obs-filtered':1,
       'F-model':8,'PHIF-model':0,'2FOFCWT_no_fill':4,'PH2FOFCWT_no_fill':20,'FOFCWT':2,'PHFOFCWT':5}
    f=mtz('native.mtz',z,hkl[::-1])
    a=mtz('map.mtz',t)
    assert len(support(w,f,a,cell)[0])==65
    # The stored result is formed before single-precision rounding. Two
    # near-opposed terms 10001.00032 and 10000 can print as 10001 and 10000.
    work2=mtz('work2.mtz',dict(F=1000,SIGF=1))
    native=dict(z,FOBS=1000,FMODEL=1.00032,PHIFMODEL=0,FCALC=10001,
                FMASK=10000,PHIFMASK=180,K_MASK=1)
    paired={**t,'F-obs':1000,'F-obs-filtered':1000,'F-model':1.00032}
    factors2=mtz('cancel.mtz',native,hkl[::-1])
    maps2=mtz('cancel-map.mtz',paired)
    with pytest.raises(ValueError,match='amplitude replay'):
        support(work2,factors2,maps2,cell)
    audit={}
    support(work2,factors2,maps2,cell,release_audit=audit)
    assert audit['outside_point_tolerance']==65 and audit['max_fraction']<1
    for changed,other in [
            ({'PHIFMODEL':15},{}),
            ({'PHIFMODEL':15},{'PHIF-model':15}),
            ({'K_MASK':1.00001},{}),
            ({'K_ISOTROPIC':-1,'K_ANISOTROPIC':-1},{}),
            ({'FMODEL':1.003},{'F-model':1.003}),
            ({'FOBS':100},{'F-obs-filtered':100,'SIGF-obs-filtered':0.1})]:
        z2={**native,**changed}
        if 'FOBS' in changed:
            z2['SIGFOBS']=0.1
        receipt={}
        with pytest.raises(ValueError):
            support(work2,mtz('alter.mtz',z2),mtz('alt.mtz',{**paired,**other}),cell,
                    release_audit=receipt)
        assert not receipt
    with pytest.raises(ValueError,match='test observations'):
        support(w,mtz('flags.mtz',dict(z,R_FREE_FLAGS=1)),a,cell)
    with pytest.raises(ValueError,match='signed work set'):
        support(w,f,mtz('wrong.mtz',t,-hkl),cell)
    with pytest.raises(ValueError,match='uncertainties'):
        support(w,f,mtz('sig.mtz',{**t,'SIGF-obs':3}),cell)
    with pytest.raises(ValueError,match='separated'):
        support(f,f,a,cell)


def test_deposit_retains_main_only_rows_but_never_drives_motion(tmp_path):
    from nasolve.refinement_paired_motion import _read_maps
    s=gemmi.Structure()
    s.cell=gemmi.UnitCell(40,45,50,90,90,90)
    s.spacegroup_hm='P 1'
    s.info['_entry.id']='X123'
    f=tmp_path/'x123-sf.cif'
    raw="""data_rx123sf
_cell.entry_id x123
_cell.length_a 40
_cell.length_b 45
_cell.length_c 50
_cell.angle_alpha 90
_cell.angle_beta 90
_cell.angle_gamma 90
_symmetry.space_group_name_H-M 'P 1'
loop_
_refln.index_h
_refln.index_k
_refln.index_l
_refln.pdbx_FWT
_refln.pdbx_PHWT
_refln.pdbx_DELFWT
_refln.pdbx_DELPHWT
2 1 0 8 100 4 10
1 2 2 9 75 2 20
1 5 2 2 37 ? ?
"""
    f.write_text(raw)
    grids,meta,_=_read_maps(s,f)
    assert [v['coefficient_pairs'] for v in meta]==[3,2]
    assert [v['amplitude'] for v in meta]==['pdbx_FWT','pdbx_DELFWT']
    assert len(grids)==2
    for bad in (raw.replace('entry_id x123','entry_id z000'),
                raw+raw.replace('data_rx123sf','data_rx123sfB'),
                raw.replace('2 37 ? ?', '? ? 8 10')):
        f.write_text(bad)
        with pytest.raises(ValueError):
            _read_maps(s,f)
