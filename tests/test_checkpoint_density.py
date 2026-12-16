"""One printed AutoRefine child, its parent and the child's fixed map."""
import json
from types import SimpleNamespace

import gemmi
import numpy as np
import pytest

from nasolve import cli
from nasolve.checkpoints import _file_reference
from .test_coot_view import make_view_run
from .test_density_inspection import meshes, unpack


def packet(tmp_path):
    run = make_view_run(tmp_path/'first')
    registry = run/'AutoRefine/checkpoints.json'
    child = json.loads(registry.read_text())['checkpoints'][0]
    cell = gemmi.UnitCell(20, 21, 22, 90, 90, 90)
    header = "CRYST1   20.000   21.000   22.000  90.00  90.00  90.00 P 1\n"

    def residue(n, name, x):
        return (f"ATOM  {n:5} {name:4}  DT A  12    {x:8.3f}{0.:8.3f}{0.:8.3f}"
                f"{1.:6.2f}{23.:6.2f}          {name.strip()[0]:>2}  \n")

    a, b, c = residue(1, " C5 ", 0), residue(2, " C6 ", 1.4), residue(3, " N1 ", 2.6)
    model = run/'AutoRefine/round_001/refined_001.pdb'
    parent = run/'PostMR/Model/parent.pdb'
    model.write_text(header+a+b+c+"END\n")
    parent.write_text(header+c+b+residue(1, " C5 ", .1)+"END\n")

    def row(left, right, observed):
        return (f'bond pdb="{left[12:27]}"\n     pdb="{right[12:27]}"\n'
                '  ideal model delta sigma weight residual\n'
                f'  {observed:.3f} {observed:.3f} 0.000 2.00e-02 2.50e+03 0.0\n')

    geo = model.with_suffix('.geo')
    geo.write_text("Bond | covalent geometry | restraints: 2\n"+row(a, b, 1.4)+row(b, c, 1.2)
                   +"Bond | User supplied | restraints: 1\n"+row(a, c, 2.6))
    mtz = gemmi.Mtz(with_base=True)
    mtz.spacegroup = gemmi.SpaceGroup('P 1')
    mtz.set_cell_for_all(cell)
    mtz.add_dataset('mapped')
    for amp, ph in [('2FOFCWT_no_fill', 'PH2FOFCWT_no_fill'), ('FOFCWT', 'PHFOFCWT')]:
        mtz.add_column(amp, 'F')
        mtz.add_column(ph, 'P')
    mtz.set_data(np.array([[0, 1, 1, 8, 50, 1, 0], [1, 1, 1, 9, 60, 2, 90]], dtype='f'))
    mtz.update_reso()
    path = model.with_suffix('.mtz')
    mtz.write_to_file(str(path))
    root = dict(id='postmr', kind='postmr', status='READY', usable=True, parent=None,
                model=_file_reference(parent, run), restraints=[])
    child.update(parent='postmr', status='SUCCESS', usable=True, model=_file_reference(model, run),
                 restraints=[], outputs=dict(map_coefficients=_file_reference(path, run),
                                             final_geometry=_file_reference(geo, run)))
    registry.write_text(json.dumps(dict(schema_version=2, current='postmr', checkpoints=[root, child])))
    return run


def show(run, out, *sites, checkpoint='refine-001'):
    return cli.main(['show', str(run), '--checkpoint', checkpoint,
                     '--density-html', str(out), '--site', *(sites or ['A:12'])])


def test_request_cannot_fall_through_to_coot(tmp_path, monkeypatch, capsys):
    def forbidden(*args, **kwargs):
        pytest.fail("No call to Coot or settings on a density request")

    run = make_view_run(tmp_path)
    monkeypatch.setattr(cli, "discover_coot", forbidden)
    monkeypatch.setattr(cli, "save_config", forbidden)
    for extra in (['--density-html', 'out.html'], ['--site', 'A:12'],
                  ['--site', 'A:12', '--density-html', 'out.html', '--stage', 'postmr']):
        assert cli.main(['show', str(run), *extra]) == 2
        assert '--checkpoint' in capsys.readouterr().err


def fake_layers(*args, **kwargs):
    return dict(layers=meshes(), samples={'mFo-DFc': [-1.7, .1, .4], '2mFo-DFc': [1., 2., 3.]},
                headers=[dict(labels=labels, reflection_count=2, space_group={"operators_xyz": ["x,y,z"]})
                         for labels in (["2FOFCWT_no_fill", "PH2FOFCWT_no_fill"], ["FOFCWT", "PHFOFCWT"])])


def test_actual_cli_before_and_after_move(tmp_path, monkeypatch):
    from nasolve import checkpoint_density as view
    monkeypatch.setattr(view, '_contours', fake_layers)
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))
    run = packet(tmp_path)
    out = tmp_path/'inspect.html'
    before = {p.relative_to(run): p.read_bytes() for p in run.rglob('*') if p.is_file()}
    assert show(run, out) == 0
    data = unpack(out.read_text())
    assert data['display_labels'] == {'native': 'refine-001', 'full': 'postmr'}
    assert data['atoms'][0]['movement_A'] == pytest.approx(.1)
    assert data['atoms'][0]['key'] == ['A:12', 'DT', 'C5']
    assert len(data['bonds']) == 2  # exclude the noncovalent proposal
    assert len(data['layers']['native']) == 31 and data['layers']['full'] == []
    assert '2FOFCWT_no_fill' in out.read_text()
    assert 'Lowest' in out.read_text()
    assert str(tmp_path) not in out.read_text()
    assert show(run, out) == 2
    assert show(run, run/'change.html') == 2
    assert show(run, tmp_path/'no.html', 'A:13') == 2
    assert show(run, tmp_path/'no.html', 'A:12', 'A:12') == 2
    assert show(run, tmp_path/'no.html', checkpoint='postmr') == 2
    assert not (tmp_path/'no.html').exists()
    (tmp_path/'first').rename(tmp_path/'moved folder')
    moved = tmp_path/'moved folder/dataset/AutoMR/run_001'
    assert not run.exists() and show(moved, tmp_path/'again.html') == 0
    assert (tmp_path/'again.html').read_bytes() == out.read_bytes()
    assert before == {p.relative_to(moved): p.read_bytes() for p in moved.rglob('*') if p.is_file()}


@pytest.mark.parametrize('fault', ['parent', 'model', 'map', 'geo', 'late', 'frame',
                                   'identity', 'labels', 'support', 'manual', 'inherited'])
def test_refuse_before_publication(tmp_path, monkeypatch, fault):
    from nasolve import checkpoint_density as view
    run = packet(tmp_path)
    registry = run/'AutoRefine/checkpoints.json'
    payload = json.loads(registry.read_text())
    root, child = payload['checkpoints']
    files = dict(parent=root['model'], model=child['model'], map=child['outputs']['map_coefficients'],
                 geo=child['outputs']['final_geometry'])
    if fault in files:
        with (run/files[fault]['relative_path']).open('ab') as f:
            f.write(b'other')
    elif fault in ('frame', 'identity'):
        path = run/files['parent']['relative_path']
        old, new = ('20.000', '24.000') if fault == 'frame' else (' DT ', ' DC ')
        path.write_text(path.read_text().replace(old, new))
        root['model'] = _file_reference(path, run)
    elif fault in ('labels', 'support'):
        path = run/files['map']['relative_path']
        data = gemmi.read_mtz_file(str(path))
        if fault == 'labels':
            data.columns[3].label = '2FOFCWT'
        else:
            data.array[0, -2:] = np.nan
        data.write_to_file(str(path))
        child['outputs']['map_coefficients'] = _file_reference(path, run)
    elif fault == 'inherited':
        del child['outputs']['map_coefficients']
    elif fault == 'manual':
        child['kind'] = 'manual'
    registry.write_text(json.dumps(payload))

    def native(*args, **kwargs):
        assert fault == 'late'
        (run/files['map']['relative_path']).write_bytes(b'other')
        return fake_layers()
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))
    monkeypatch.setattr(view, '_contours', native)
    assert show(run, tmp_path/'no.html') == 2
    assert not (tmp_path/'no.html').exists()


def test_repeat_site_flags_and_conflicting_modes(tmp_path):
    args = cli.build_parser().parse_args(
        ["show", "RUN", "--checkpoint", "refine-001", "--site", "A:12",
         "--site", "B:4", "--density-html", str(tmp_path/"out.html")])
    assert args.site == ["A:12", "B:4"]


@pytest.mark.parametrize("stopped", [True, False])
def test_worker_timeout_is_an_actionable_refusal(tmp_path, monkeypatch, capsys, stopped):
    from nasolve import checkpoint_density as view
    import subprocess

    def timeout(*args, **kwargs):
        exc = subprocess.TimeoutExpired(args[0], kwargs["timeout_seconds"])
        exc.stopped_verified = stopped
        raise exc
    monkeypatch.setattr(view, "run_owned_command", timeout)
    installation = SimpleNamespace(executables={"phenix.python": "unused"}, environment={})
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: installation)
    out = tmp_path/'no.html'
    assert show(packet(tmp_path), out) == 2
    message = capsys.readouterr().err
    assert '120' in message and ('stopped' if stopped else 'unverified') in message
    assert not out.exists()


def test_different_native_symmetry_stops_before_saving(tmp_path, monkeypatch):
    from nasolve import checkpoint_density as view
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))

    def wrong_header(*args, **kwargs):
        data = fake_layers()
        data['headers'][1]['space_group']['operators_xyz'] = ['x,y,z', '-x,-y,-z']
        return data
    monkeypatch.setattr(view, "_contours", wrong_header)
    out = tmp_path/'image.html'
    assert show(packet(tmp_path), out) == 2
    assert not out.exists()


def test_usable_review_is_visible_and_stays_unselected(tmp_path, monkeypatch):
    from nasolve import checkpoint_density as view

    run = packet(tmp_path)
    registry = run/'AutoRefine/checkpoints.json'
    payload = json.loads(registry.read_text())
    payload['checkpoints'][1]['status'] = 'REVIEW'
    registry.write_text(json.dumps(payload))
    monkeypatch.setattr(view, '_contours', fake_layers)
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))
    out = tmp_path/'review.html'
    assert show(run, out) == 0
    assert 'REVIEW' in out.read_text()
    assert json.loads(registry.read_text()) == payload


@pytest.mark.parametrize("fault", ["datasets", "type", "phase"])
def test_require_complete_map_pairs_from_one_dataset(tmp_path, monkeypatch, capsys, fault):
    from nasolve import checkpoint_density as view

    run = packet(tmp_path)
    registry = run/'AutoRefine/checkpoints.json'
    state = json.loads(registry.read_text())
    child = state["checkpoints"][1]
    path = run/child["outputs"]["map_coefficients"]["relative_path"]
    mtz = gemmi.read_mtz_file(str(path))
    if fault == "datasets":
        other = mtz.add_dataset("unrelated")
        for label in ("FOFCWT", "PHFOFCWT"):
            mtz.column_with_label(label).dataset_id = other.id
    elif fault == "type":
        mtz.column_with_label("FOFCWT").type = "Q"
    else:
        mtz.array[0, -1] = np.nan
    mtz.write_to_file(str(path))
    child["outputs"]["map_coefficients"] = _file_reference(path, run)
    registry.write_text(json.dumps(state))
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))
    monkeypatch.setattr(view, '_contours', lambda *a: pytest.fail("must stop before Phenix"))
    out = tmp_path/'wrong.html'
    assert show(run, out) == 2
    message = capsys.readouterr().err
    assert "--dataset-id" not in message and "Density view error" in message
    assert not out.exists()


def test_refuse_unknown_and_duplicate_sites_before_sampling(tmp_path, monkeypatch):
    from nasolve import checkpoint_density as view

    run = packet(tmp_path)
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))
    monkeypatch.setattr(view, '_contours', lambda *a: pytest.fail("must stop before Phenix"))
    for sites in (["A:12", "A:12"], ["A:12", "B:4"]):
        out = tmp_path/'unknown.html'
        assert show(run, out, *sites) == 2
        assert not out.exists()


def test_inspection_keeps_provisional_campaign_warning(tmp_path, monkeypatch, capsys):
    from nasolve import checkpoint_density as view

    run = packet(tmp_path)
    report = run/'report.json'
    data = json.loads(report.read_text())
    data["campaign_automation"] = {"user_approved": False, "warnings": ["MR REVIEW at placement"]}
    report.write_text(json.dumps(data))
    monkeypatch.setattr(view, '_contours', fake_layers)
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))
    out = tmp_path/'review.html'
    assert show(run, out) == 0
    message = capsys.readouterr().out
    assert 'PROVISIONAL FULL-AUTO' in message and 'MR REVIEW at placement' in message
    assert 'PROVISIONAL FULL-AUTO' in out.read_text()


def test_ruler_carries_only_the_childs_same_site_terms(tmp_path, monkeypatch):
    from nasolve import checkpoint_density as view
    from nasolve.refinement_residue_geometry import inspect_residue_geometry

    run = packet(tmp_path)
    monkeypatch.setattr(view, '_contours', fake_layers)
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))
    out = tmp_path/'measure.html'
    assert show(run, out) == 0
    data = unpack(out.read_text())
    rows = data['checkpoint_geometry']
    report = inspect_residue_geometry(run/'AutoRefine/round_001/refined_001.pdb',
                                      ['A:12'], geometry=run/'AutoRefine/round_001/refined_001.geo')
    assert rows['sites']['A:12'] == {'bonds': 'OBSERVED', 'angles': 'NOT_RECORDED'}
    assert len(rows['rows']) == 3
    for item, original in zip(rows['rows'], report['sites'][0]['bonds']['rows'], strict=True):
        names = [data['atoms'][i]['key'][2] for i in item.pop('indices')]
        assert dict(item, atoms=names) == original
    assert {item['origin'] for item in rows['rows']} == {'User supplied', 'covalent geometry'}
    assert 'Measure' in out.read_text()
    assert str(tmp_path) not in out.read_text()


def test_refuse_misbound_ruler_terms_before_sampling(tmp_path, monkeypatch):
    from nasolve import checkpoint_density as view

    run = packet(tmp_path)
    monkeypatch.setattr(cli, 'discover_phenix', lambda *a, **k: SimpleNamespace(version='test'))
    monkeypatch.setattr(view, '_contours', lambda *a: pytest.fail("must stop before Phenix"))
    monkeypatch.setattr(view, 'inspect_residue_geometry', lambda *a, **k: {'model_sha256': 'other'})
    out = tmp_path/'wrong.html'
    assert show(run, out) == 2 and not out.exists()


def test_keep_competing_angle_origins_and_report_unusable_rows(tmp_path):
    from nasolve import checkpoint_density as view
    from nasolve.model_assessment import file_sha256
    from .test_refinement_residue_geometry import with_angle

    model, geo = with_angle(tmp_path)
    text = geo.read_text()
    angle = text[text.index("Bond angle |"):]
    geo.write_text(text + angle.replace("covalent geometry", "User supplied")
                   .replace("2.50e-01 81.0", "0.00e+00 0.0"))
    labels = view._model_labels(model)[1]
    atoms = [dict(key=k) for k, _ in reversed(list(labels.values())) if k[0] == 'B:4']

    def read():
        paths = dict(model=model, geometry=geo)
        refs = {k: dict(sha256=file_sha256(v)) for k, v in paths.items()}
        return view._ruler_terms(paths, ['B:4'], refs, atoms)

    terms = [t for t in read()['rows'] if len(t['indices']) == 3]
    assert len(terms) == 2 and terms[0]['indices'] == terms[1]['indices']
    assert {t['origin']: t['weight'] for t in terms} == {'User supplied': 0., 'covalent geometry': .25}
    geo.write_text(geo.read_text().replace('108.00 90.00', '108.00 91.00', 1))
    table = read()
    assert table['sites']['B:4']['angles'] == 'UNASSESSED'
    assert all(len(t['indices']) == 2 for t in table['rows'])
