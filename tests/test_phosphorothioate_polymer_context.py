"""A checked sulfur model retains heavy-atom identity throughout its polymer."""
from hashlib import sha256

import pytest

from nasolve.cif_dictionary_store import _bytes
from nasolve.cif_model_context import (derive_prepared_model_context, prepared_model_topology,
                                      validate_prepared_model_context, validate_prepared_model_topology)
from tests.test_cif_model_context import model as ordinary_model, report
from tests.test_phosphate import atom
from tests.test_phosphorothioate_audit import CODE, model_case


@pytest.fixture
def prepared(tmp_path):
    parent, sources = model_case(tmp_path)
    # Include a separate ordinary residue outside the selected chemical context.
    extra = [atom(i, name, 'DG', 'D', 6, (48, 50+i/100, 49), record='ATOM')
             for i, name in enumerate(("O3'", "C3'", "O5'", "C5'", 'N7', 'C8'), 800)]
    extra.insert(0, atom(799, 'N9', 'DA', 'B', 1, (55, 54, 50)))
    parent.write_text(parent.read_text().removesuffix('END\n') + 'TER\n' + ''.join(extra) + 'END\n')
    declaration = report('A:1')
    declaration['post_mr_plan']['phosphorothioate_recipe'] = {
        'anchor': 'run', 'relative_path': 'Model/phosphorothioate/manifest.json', 'sha256': 'a'*64, 'size': 100,
    }
    context = derive_prepared_model_context(parent, declaration, [CODE], phosphorothioates=sources)
    topology = prepared_model_topology(context, model=parent)
    return parent, sources, context, topology


@pytest.mark.parametrize('damage', ['component', 'missing_atom', 'atom_name', 'element', 'whole_base', 'missing_site', 'extra_site'])
def test_names_the_changed_polymer_site(prepared, tmp_path, damage):
    parent, sources, _, topology = prepared
    written = []
    for line in parent.read_text().splitlines(keepends=True):
        if line[21:26] == 'D   6':
            name = line[12:16].strip()
            if damage == 'component':
                line = line[:17] + ' DA' + line[20:]
            if damage == 'element' and name == 'N7':
                line = line[:76] + ' C' + line[78:]
            if damage == 'atom_name' and name == 'N7':
                line = line[:12] + '  N4' + line[16:]
            if damage == 'missing_site' or damage == 'missing_atom' and name == 'N7':
                continue
            if damage == 'whole_base' and name in {'N7', 'C8'}:
                continue
        if damage == 'extra_site' and line.startswith('END'):
            written.append(atom(850, 'N7', 'DG', 'E', 1, (51, 50, 49), record='ATOM'))
        written.append(line)
    child = tmp_path/'child.pdb'
    child.write_text(''.join(written))
    changed = 'E:1' if damage == 'extra_site' else 'D:6'
    with pytest.raises(ValueError, match=changed):
        validate_prepared_model_topology(child, topology, phosphorothioates=sources)


def test_freezes_only_the_polymer_component_and_its_heavy_atom_elements(prepared, tmp_path):
    parent, sources, context, topology = prepared
    assert 'polymer_sites' not in context
    assert validate_prepared_model_context(parent, context, phosphorothioates=sources) == context
    with pytest.raises(ValueError, match='original model'):
        prepared_model_topology(context)
    assert set(topology['polymer_sites']) == {'A:1', 'B:1', 'D:3', 'D:4', 'D:5', 'D:6'}
    assert topology['polymer_sites']['D:6'] == {
        'component': 'DG', 'heavy_atoms_sha256': sha256(_bytes(
            {"O3'": 'O', "C3'": 'C', "O5'": 'O', "C5'": 'C', 'N7': 'N', 'C8': 'C'})).hexdigest(),
    }
    records = []
    for line in parent.read_text().splitlines(keepends=True):
        if line[21:26] == 'D   6':
            line = line[:6] + f'{int(line[6:11])+100:5}' + line[11:30] + '  49.021' + line[38:54] + '  0.70 30.50' + line[66:]
        if line.startswith('END'):
            metal = atom(844, 'MG', 'MG', 'M', 1, (54, 50, 50))
            records += [atom(840, 'H8', 'DG', 'D', 6, (50, 50, 50), record='ATOM'),
                        atom(841, 'D8', 'DG', 'D', 6, (51, 50, 50), record='ATOM'),
                        atom(842, 'O', 'HOH', 'W', 1, (52, 50, 50), record='ATOM'),
                        atom(843, 'O', 'DOD', 'W', 2, (53, 50, 50)),
                        metal[:76] + 'MG' + metal[78:]]
        records.append(line)
    child = tmp_path/'child.pdb'
    child.write_text(''.join(records))
    assert validate_prepared_model_topology(child, topology, phosphorothioates=sources)['checked']
    with pytest.raises(ValueError, match='checksum|original model'):
        prepared_model_topology(context, model=child)
    for key in ('polymer_sites', 'phosphorothioate_sites'):
        stripped = {k: v for k, v in topology.items() if k != key}
        with pytest.raises(ValueError):
            validate_prepared_model_topology(child, stripped, phosphorothioates=sources)
    malformed = {**topology, 'polymer_sites': {**topology['polymer_sites'], 'D:99': None}}
    with pytest.raises(ValueError, match='D:99'):
        validate_prepared_model_topology(child, malformed, phosphorothioates=sources)


def test_v1_projection_keeps_its_existing_shape(tmp_path):
    parent = ordinary_model(tmp_path/'ordinary.pdb')
    context = derive_prepared_model_context(parent, report('A:1'), ['ZZZ'])
    original_fields = ('schema_version', 'policy_id', 'components', 'intent', 'contexts', 'expected_links')
    assert 'polymer_sites' not in context
    assert prepared_model_topology(context, model=parent) == {k: context[k] for k in original_fields}
    assert prepared_model_topology(context) == prepared_model_topology(context, model=parent)
