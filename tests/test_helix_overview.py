"""The whole view is a display of the saved maps, never a source of new links."""
import base64
import json
import re

import gemmi
import numpy as np

from nasolve import cli
from .test_paired_motion import example


def test_helix_report_includes_periodic_controls_without_altering_records(tmp_path):
    _, pdb, mtz = example(tmp_path)
    out = tmp_path / 'fresh report'
    args = ['refine-doctor', '--helix-files', str(pdb), str(mtz), '--helix-check', str(out)]
    assert cli.main(args) == 0
    html = (out / 'index.html').read_text()
    assert 'id="overview"' in html
    assert html.index('id="overview"') < html.index('id="trace"')
    for control in ('mapRange', 'mateRange'):
        assert re.search(f'id="{control}"[^>]*step="0.2"', html)
    for control in ('atSite', 'atModel', 'atomLight', 'offFade'):
        assert f'id="{control}"' in html
    for view in ('whole', 'trace'):
        assert html.count(f'data-png="{view}"') == 1
        assert html.count(f'data-labels="{view}"') == 1
    assert 'aria-label="Phosphate labels"' in html
    assert "params.get('labels')!=='0'" in html
    assert "q.set('labels',+showLabels)" in html
    assert 'hitLabel(' in html and 'labelBoxes' in html
    assert 'image/png' in html and 'toBlob(' in html
    assert 'createObjectURL(' in html and 'revokeObjectURL(' in html
    assert '<script src=' not in html and '__OVERVIEW' not in html
    assert 'nasolve-ap7' not in html and 'Coot.app' not in html
    data = json.loads((out / 'helix.json').read_text())
    assert not any(k in data for k in ('paired', '_overview', 'overview'))
    assert data['breaks'] == [['A:3', 'A:4']]
    assert not data['selection_applied']


def test_screw_operation_carries_both_rotation_and_axial_shift():
    from nasolve.helix_overview import image_matrices

    cell = gemmi.UnitCell(71, 71, 106, 90, 90, 120)
    ops = list(gemmi.find_spacegroup_by_name('P 65').operations())
    xyz = np.array([9., 3., -2.])
    frac = cell.fractionalize(gemmi.Position(*xyz)).tolist()
    images = image_matrices(cell, ops)
    assert len(images) == 6
    for op, transform in zip(ops, images):
        expected = cell.orthogonalize(gemmi.Fractional(*op.apply_to_xyz(frac))).tolist()
        actual = np.array(transform['rotation']) @ xyz + transform['offset']
        np.testing.assert_allclose(actual, expected, atol=1e-8)
        assert transform['operator'] == op.triplet()


def test_distance_fade_uses_model_atoms_and_caps_the_field():
    from nasolve.helix_overview import distance_field

    field = distance_field(np.array([[0., 0., 0.], [6., 0., 0.]]))
    grid = np.frombuffer(base64.b64decode(field['dist']), dtype=np.uint8).reshape(field['shape'])
    xyz = np.indices(grid.shape).reshape(3, -1).T * field['pitch'] + field['lo']
    expected = np.minimum(np.linalg.norm(xyz, axis=1), np.linalg.norm(xyz - (6, 0, 0), axis=1))
    np.testing.assert_allclose(grid.ravel() / 16, np.minimum(expected, 255 / 16), atol=.032)
    assert distance_field(np.array([[0., 0., 0.], [1e6, 1e6, 1e6]])) is None


def test_large_display_budget_keeps_the_normal_local_review(tmp_path, monkeypatch):
    from nasolve import helix_overview

    _, pdb, mtz = example(tmp_path)
    monkeypatch.setattr(helix_overview, 'distance_field', lambda atoms: None)
    out = tmp_path / 'large'
    assert cli.main(['refine-doctor', '--helix-files', str(pdb), str(mtz),
                     '--helix-check', str(out)]) == 0
    page = (out / 'index.html').read_text()
    assert 'const clouds=null;' in page
    assert len(json.loads((out / 'helix.json').read_text())['contours']['patches']) == 6


def test_large_coarse_cell_retains_periodic_overview_within_budget(tmp_path):
    from nasolve.helix_overview import overview

    _, pdb, _ = example(tmp_path)
    st = gemmi.read_structure(str(pdb))
    st.spacegroup_hm = 'C 1 2 1'
    st.cell = gemmi.UnitCell(200, 160, 110, 90, 118, 90)
    grid = gemmi.FloatGrid(24, 20, 16)
    grid.set_unit_cell(st.cell)
    grid.array[:] = np.sin(np.arange(grid.nu)[:, None, None] * (2 * np.pi / grid.nu))
    rows = [{'xyz': [6., 0., 0.]}]

    def scene(second_limit):
        columns = [{'resolution_high_A': res} for res in (12., second_limit)]
        return overview(st, st[0], [grid, grid], columns, rows)

    coarse = scene(11.)
    assert coarse is not None
    assert np.prod(coarse['dims']) <= 1_000_000
    assert 1.45 < max(np.linalg.norm(coarse['basis'], axis=1)) <= 1.60 + 1.e-9
    assert len(coarse['operations']) == 4
    nodes = np.array([[2, 3, 5], [109, 86, 48], [0, 9, 1]])
    values = np.frombuffer(base64.b64decode(coarse['maps'][0]), dtype='<i2')
    decoded = values.reshape(coarse['dims'])[tuple(nodes.T)] * coarse['quantum']
    wrapped = nodes + coarse['dims']
    xyz = coarse['origin'] + wrapped @ np.array(coarse['basis'])
    reference = grid.interpolate_position_array(xyz, order=3)
    np.testing.assert_allclose(decoded, reference, atol=coarse['quantum'] * .501)
    assert scene(5.) is None


def test_periodic_map_decodes_in_the_same_cartesian_frame(tmp_path):
    from nasolve.refinement_paired_motion import _read_maps, scan

    _, pdb, mtz = example(tmp_path)
    result = scan(pdb, mtz, for_report=True)
    scene = result.pop('_overview')
    assert result == scan(pdb, mtz)
    assert scene['unit'] == 20
    grids, _, _ = _read_maps(gemmi.read_structure(str(pdb)), mtz)
    basis = np.array(scene['basis'])
    for idx, g in enumerate(grids):
        decoded = np.frombuffer(base64.b64decode(scene['maps'][idx]), dtype='<i2')
        sample = np.indices(scene['dims']).reshape(3, -1).T
        for shift in np.eye(3):
            points = scene['origin'] + (sample + shift * scene['dims']) @ basis
            expected = g.interpolate_position_array(np.ascontiguousarray(points), order=3)
            np.testing.assert_allclose(decoded * scene['quantum'], expected,
                                       atol=scene['quantum'] * .501)
