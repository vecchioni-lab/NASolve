"""Ordinary mutation planning and replay for a declared internal sulfur linkage."""
from copy import deepcopy

import pytest

from nasolve.cif_model_context import (derive_prepared_model_context, prepared_model_topology,
                                      validate_prepared_model_context, validate_prepared_model_topology)
from nasolve.postmr import PostMRPreparationError, build_mutation_plan
from tests.test_cif_model_context import model, report


def test_sulfur_recipe_cannot_disappear_from_whole_model_context(tmp_path):
    host = model(tmp_path / 'host.pdb', chains=(('A', 'DA'),))
    request = report('A:1')
    request['post_mr_plan']['phosphorothioate_recipe'] = {
        'anchor': 'run', 'relative_path': 'Model/phosphorothioate/manifest.json', 'sha256': '1' * 64, 'size': 100,
    }
    with pytest.raises(ValueError, match='[Ss]ulfur|[Pp]hosphorothioate'):
        derive_prepared_model_context(host, request, ['DA'])


def test_source_placed_sulfur_has_its_own_mutation_action(tmp_path):
    host = model(tmp_path / 'host.pdb', chains=(('A', 'DA'),))
    request = {'post_mr_plan': {'mutations': {'A:9': {'requested': 'AS', 'ligand_code': 'AS'}}}}
    action, = build_mutation_plan(request, host, sulfur_targets={'A:9': 'AS'})
    assert (action.site, action.before, action.after) == ('A:9', 'DA', 'AS')
    assert action.method == 'source-placed-phosphorothioate'
    assert action.parent_code is None
    for conflict in ({'sulfur_targets': {'A:8': 'AS'}},
                     {'sulfur_targets': {'A:9': 'AS'}, 'furanose_target': ('A:9', 'AS')}):
        with pytest.raises(PostMRPreparationError, match='[Ss]ulfur|[Pp]hosphorothioate'):
            build_mutation_plan(request, host, **conflict)


def test_source_bound_topology_reopens_after_coordinates_move(tmp_path):
    from tests.test_phosphorothioate_audit import CODE, model_case

    host, authorities = model_case(tmp_path)
    request = report('A:1')
    request['post_mr_plan']['phosphorothioate_recipe'] = {
        'anchor': 'run', 'relative_path': 'Model/phosphorothioate/manifest.json', 'sha256': 'a' * 64, 'size': 100,
    }
    context = derive_prepared_model_context(host, request, [CODE], phosphorothioates=authorities)
    assert context['schema_version'] == 2
    assert context['expected_links'] == [['D:3', 'D:4'], ['D:4', 'D:5']]
    assert validate_prepared_model_context(host, context, phosphorothioates=authorities) == context
    topology = prepared_model_topology(context, model=host)
    assert set(topology['phosphorothioate_sites']) == {'D:4'}
    moved = tmp_path / 'translated.pdb'
    lines = host.read_text().splitlines(keepends=True)
    moved.write_text(''.join(line[:30] + f'{float(line[30:38]) + 1:8.3f}' + line[38:]
                             if line.startswith(('ATOM  ', 'HETATM')) else line for line in lines))
    assert validate_prepared_model_topology(moved, topology, phosphorothioates=authorities)['input_sha256'] != context['model_sha256']
    with pytest.raises(ValueError, match='differs from its frozen derivation'):
        validate_prepared_model_context(moved, context, phosphorothioates=authorities)
    altered = deepcopy(topology)
    altered['phosphorothioate_sites']['D:4']['source_sha256'] = 'b' * 64
    with pytest.raises(ValueError, match='identities or phosphate links'):
        validate_prepared_model_topology(host, altered, phosphorothioates=authorities)
    with pytest.raises(ValueError, match='bound sources'):
        validate_prepared_model_topology(host, topology)


def test_local_sugar_fit_keeps_the_independently_constructed_sulfur(tmp_path):
    from math import dist
    from nasolve.cif_furanose_bridge import prepare_furanose_bridge_seed, read_fitted_furanose_model
    from nasolve.cif_whole_furanose import prepare_base_anchored_furanose_from_model
    from nasolve.postmr_phosphorothioate import construct_substitutions
    from tests.test_cif_furanose_fit_return import _atom, _shift
    from tests.test_cif_pyrimidine_placement import inputs
    from tests.test_phosphorothioate_audit import CODE, model_case

    sugar, chemistry = tmp_path/'sugar', tmp_path/'chemistry'
    sugar.mkdir()
    chemistry.mkdir()
    source, numerical, canonical, workbook, frame = inputs(sugar)
    fragment, authority = model_case(chemistry)
    added = [line for line in fragment.read_bytes().splitlines(keepends=True)
             if _atom(line) and line[21:22] == b'D']
    center, = [line for line in added if line[17:20] == CODE.encode() and line[12:16].strip() == b'P']
    phosphorus = tuple(float(center[i:i+8]) for i in (30, 38, 46))
    for i, line in enumerate(added):
        if line[17:20] == CODE.encode():
            line = line[:17] + b' DG' + line[20:]
            if line[12:16].strip() == b'S2P':
                tip = tuple(float(line[j:j+8]) for j in (30, 38, 46))
                oxygen = (p + 1.50*(t-p)/dist(phosphorus, tip) for p, t in zip(phosphorus, tip))
                line = line[:12] + b' OP2' + line[16:30] + b''.join(f'{v:8.3f}'.encode() for v in oxygen) + line[54:76] + b' O' + line[78:]
        line = line[:6] + f'{i+2000:5d}'.encode() + line[11:]
        added[i] = _shift(line, 1, 40)
    crystal = b'CRYST1   90.000   90.000   90.000  90.00  90.00  90.00 P 1           1\n'
    frame.write_bytes(crystal + b''.join(line for line in frame.read_bytes().splitlines(keepends=True)
                                            if line[:3] != b'END') + b'TER\n' + b''.join(added) + b'END\n')
    placement, seed = sugar/'placement', sugar/'seed'
    prepare_base_anchored_furanose_from_model(source, numerical, canonical, workbook, frame, placement,
                                              code='UY1', site='A:2', postmr_report=report())
    prepare_furanose_bridge_seed(placement, seed, endpoint_weight=1000., max_base_displacement=2.)
    mixed = tmp_path/'constructed.pdb'
    construct_substitutions(seed/'model.pdb', mixed, authority)
    native = tmp_path/'native.pdb'
    rows = mixed.read_bytes().splitlines(keepends=True)
    native.write_bytes(b''.join(_shift(line, 0, .02) if _atom(line) and line[21:26] == b'A   2' else line
                                for line in rows))
    clean, proof = read_fitted_furanose_model(seed, native, phosphorothioates=authority)
    assert clean == native.read_bytes() and proof['max_selected_displacement_A'] == pytest.approx(.02)
    with pytest.raises(ValueError, match='inventory'):
        read_fitted_furanose_model(seed, native)
    native.write_bytes(b''.join(_shift(line, 2, .01) if _atom(line) and line[12:16].strip() == b'S2P' else line
                                for line in rows))
    with pytest.raises(ValueError, match='outside the selected residue'):
        read_fitted_furanose_model(seed, native, phosphorothioates=authority)
