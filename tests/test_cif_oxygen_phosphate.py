"""Retain source phosphate identities before considering an internal product."""
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from nasolve.cif_linked_preparation import _render
from nasolve.cli import main
from .test_cif_catalogue import row, snapshot, source, workbook

FIXTURE = Path(__file__).parent / 'fixtures' / 'oxygen_phosphate_graphs.json'


def graph_values(code, atom_fields, bond_fields, atoms, bonds, component_type='DNA linking'):
    values = {'_chem_comp.id': [code], '_chem_comp.type': [component_type]}
    for category, fields, rows in [('atom', atom_fields, atoms), ('bond', bond_fields, bonds)]:
        prefix = '_chem_comp_' + category + '.'
        values[prefix + 'comp_id'] = [code] * len(rows)
        values.update({prefix + field: list(column) for field, column in zip(fields, zip(*rows))})
    return values


def fixed_graphs():
    data = json.loads(FIXTURE.read_text())
    return {code: graph_values(code, data['atom_fields'], data['bond_fields'], case['atoms'], case['bonds'], case['type'])
            for code, case in data['components'].items()}


def write_graph(root, code, values):
    path = root / code[0].lower() / f'data_{code}.cif'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_render(values, code))
    return path


def test_catalogue_reads_pinned_public_oxygen_graphs_without_changing_legacy_reports(tmp_path, capsys):
    ccd = tmp_path / 'ccd'
    graphs = fixed_graphs()
    for code, values in graphs.items():
        write_graph(ccd, code, values)
    source(ccd, 'PDU')
    book = workbook(tmp_path, [('unique', row(code)) for code in [*graphs, 'PDU']])
    cmd = ['cif-doctor', 'catalogue', '--workbook', str(book), '--ccd-root', str(ccd), '--json']
    original = snapshot(tmp_path)

    def run(*extra):
        assert main([*cmd, *extra]) == 2
        return capsys.readouterr().out

    with patch('nasolve.cli.discover_phenix', side_effect=AssertionError('read source only')), \
         patch('subprocess.Popen', side_effect=AssertionError('read source only')):
        plain, sulfur = run(), run('--sulfur-phosphates')
        report = json.loads(run('--oxygen-phosphates', '--sulfur-phosphates'))
        oxygen = json.loads(run('--oxygen-phosphates'))
    assert main([*cmd[:-1], '--oxygen-phosphates']) == 2
    assert 'Source oxygen roles identified at 4 of 4 phosphorus centres.' in capsys.readouterr().out
    assert snapshot(tmp_path) == original
    rows = {}
    for component in oxygen['components']:
        finding, = component['source']['declarations']['oxygen_phosphates']
        rows[component['component']] = finding
        assert finding['status'] == 'SOURCE_ROLES_IDENTIFIED'
        assert component['linkage_profile'] == 'NOT_ASSIGNED' and not component['automatic_adoption']
    assert oxygen['summary']['oxygen_phosphate_centers'] == {'SOURCE_ROLES_IDENTIFIED': 4}
    for name, leaving, hydrogen, retained, hydroxyl in [
        ('SJO', 'O1P', 'H2', ['O1', 'O2P'], ('O2P', 'H3')),
        ('LCC', 'OP2', 'HOP2', ['OP1', 'OP3'], ('OP3', 'HOP3')),
        ('5OC', 'OP2', 'HOP2', ['OP1', 'OP3'], ('OP1', 'HOP1')),
    ]:
        f = rows[name]
        assert f['roles'] == dict(carbon_linked_oxygen="O5'", linked_carbon="C5'", leaving_oxygen=leaving,
                                  leaving_hydrogen=hydrogen, retained_oxygens=retained)
        assert f['protected_leaving_spelling'] is True
        assert f['atoms'][hydrogen]['formal_charge'] == 0
        bonds = {frozenset(b['atoms']): b['order'] for b in f['bonds']}
        assert bonds[frozenset(hydroxyl)] == 'SINGLE'
        assert bonds[frozenset(('P', hydroxyl[0]))] == 'SINGLE'
        other, = set(retained) - {hydroxyl[0]}
        assert bonds[frozenset(('P', other))] == 'DOUBLE'
    assert rows['PDU']['roles']['leaving_oxygen'] == 'OP3'
    assert rows['PDU']['protected_leaving_spelling'] is False
    assert rows['SJO']['alternate_primary_collisions']['O1P'] == 'O1'
    assert rows['SJO']['alternate_primary_collisions']['H31'] == 'H3'  # an outside atom aliases a port atom
    assert rows['SJO']['atoms']['O1']['alternate_id'] == 'O8'
    assert rows['SJO']['atoms']['H2']['leaving_flag'] == 'N'
    assert rows['5OC']['atoms']['HOP2']['leaving_flag'] == 'Y'

    # Strip only the opt-in fields and compare the exact JSON text.
    for actual, previous in [(oxygen, plain), (report, sulfur)]:
        del actual['summary']['oxygen_phosphate_centers']
        for component in actual['components']:
            del component['source']['declarations']['oxygen_phosphates']
        assert json.dumps(actual, indent=2, sort_keys=True, allow_nan=False) + '\n' == previous


def test_same_code_different_source_flags_remain_bound_to_each_selected_file(tmp_path):
    from nasolve.cif_catalogue import audit_catalogue
    from nasolve.cif_whole_furanose import _source_phosphate_leaving_atom

    code = 'LCC'
    values = fixed_graphs()[code]
    original = tmp_path / 'original'
    original.mkdir()
    book = workbook(original, [('unique', row(code))])
    first, second = original / 'first', original / 'second'
    write_graph(first, code, values)
    ids = values['_chem_comp_atom.atom_id']
    flags = values['_chem_comp_atom.pdbx_leaving_atom_flag']
    revision = json.loads(FIXTURE.read_text())['LCC_2026_09_10_update']
    for atom, flag in revision['pdbx_leaving_atom_flag'].items():
        flags[ids.index(atom)] = flag
    write_graph(second, code, values)

    def reading(root):
        component, = audit_catalogue(book, root, oxygen_phosphates=True)['components']
        finding, = component['source']['declarations']['oxygen_phosphates']
        return component['source']['reference']['sha256'], finding

    digest, installed = reading(first)
    other_digest, alternative = reading(second)
    assert digest != other_digest and reading(first) == (digest, installed)
    assert (installed['roles']['leaving_oxygen'], alternative['roles']['leaving_oxygen']) == ('OP2', 'OP3')
    assert installed['protected_leaving_spelling'] and not alternative['protected_leaving_spelling']
    before = audit_catalogue(book, first, oxygen_phosphates=True)
    moved = tmp_path / 'moved'
    original.rename(moved)
    assert not original.exists()
    assert audit_catalogue(moved / book.name, moved / first.name, oxygen_phosphates=True) == before
    # The existing constructor independently retains its source-name protection.
    with pytest.raises(ValueError, match='retained phosphate oxygen'):
        _source_phosphate_leaving_atom(fixed_graphs()['SJO'], {'phosphate': 'P', 'five_o': "O5'"})


def charged_graph():
    atoms = [['PC', 'P', '0', 'N'], ['arm', 'O', '0', 'N'], ['carbon', 'C', '0', 'N'],
             ['off', 'O', '0', 'Y'], ['deuteron', 'D', '0', 'N'],
             ['one', 'O', '-1', 'N'], ['two', 'O', '0', 'N']]
    bonds = [['PC', 'arm', 'SING'], ['arm', 'carbon', 'SING'], ['PC', 'off', 'SING'],
             ['off', 'deuteron', 'SING'], ['PC', 'one', 'SING'], ['PC', 'two', 'DOUB']]
    return graph_values('X', ['atom_id', 'type_symbol', 'charge', 'pdbx_leaving_atom_flag'],
                        ['atom_id_1', 'atom_id_2', 'value_order'], atoms, bonds)


def test_charge_and_explicit_isotope_are_independent_of_spelling():
    from nasolve.cif_oxygen_phosphate import source_oxygen_phosphates

    result, = source_oxygen_phosphates(charged_graph(), ['PC'])
    assert result['status'] == 'SOURCE_ROLES_IDENTIFIED'
    assert result['roles'] == dict(carbon_linked_oxygen='arm', linked_carbon='carbon', leaving_oxygen='off',
                                   leaving_hydrogen='deuteron', retained_oxygens=['one', 'two'])
    assert result['atoms']['one']['formal_charge'] == -1 and result['atoms']['deuteron']['element'] == 'D'
    assert result['alternate_primary_collisions'] == {}


@pytest.mark.parametrize(('damage', 'offending', 'issue'), [
    ('multiple leavers', 'one', 'REQUIRE_ONE_MARKED_TERMINAL_OXYGEN'),
    ('missing charge', 'one', 'MISSING_OR_NONINTEGRAL_FORMAL_CHARGE'),
    ('missing flag', 'off', 'MISSING_OR_UNRECOGNIZED_LEAVING_FLAG'),
    ('missing hydrogen', 'off', 'REQUIRE_EXPLICIT_NEUTRAL_LEAVING_HYDROXYL'),
    ('invalid hydrogen bond', 'deuteron', 'REQUIRE_EXPLICIT_NEUTRAL_LEAVING_HYDROXYL'),
    ('unaccounted retained proton', 'one', 'UNSUPPORTED_RETAINED_OXYGEN_STATE'),
    ('sulfur', 'two', 'PHOSPHORUS_SULFUR_BOND'),
    ('P-O-P', 'carbon', 'PHOSPHORUS_OXYGEN_PHOSPHORUS_BRIDGE'),
    ('second bridge', 'one', 'REQUIRE_ONE_CARBON_LINKED_OXYGEN'),
    ('duplicate primary', 'one', 'AMBIGUOUS_PRIMARY_ATOM_IDS'),
    ('duplicate bond', 'PC', 'AMBIGUOUS_BOND_ENDPOINTS'),
    ('unbalanced phosphorus', 'PC', 'UNSUPPORTED_PHOSPHORUS_CHARGE_AND_ORDERS'),
    ('retained H flagged', 'HOP3', 'RETAINED_OXYGEN_HYDROGEN_MARKED_LEAVING'),
    ('aromatic bond', 'PC', 'AROMATIC_BOND_IN_PHOSPHATE')])
def test_ambiguous_or_unsupported_sources_keep_primary_evidence_under_review(damage, offending, issue):
    from nasolve.cif_oxygen_phosphate import source_oxygen_phosphates

    values = charged_graph()
    atom = '_chem_comp_atom.'
    bond = '_chem_comp_bond.'
    names = values[atom+'atom_id']
    if damage == 'multiple leavers':
        values[atom+'pdbx_leaving_atom_flag'][names.index('one')] = 'Y'
    elif damage == 'missing charge':
        values[atom+'charge'][names.index('one')] = '?'
    elif damage == 'missing flag':
        values[atom+'pdbx_leaving_atom_flag'][names.index('off')] = '?'
    elif damage == 'missing hydrogen':
        missing_atom, missing_bond = names.index('deuteron'), values[bond+'atom_id_2'].index('deuteron')
        for key, column in values.items():
            if key.startswith(atom):
                column.pop(missing_atom)
            if key.startswith(bond):
                column.pop(missing_bond)
    elif damage == 'invalid hydrogen bond':
        values[bond+'value_order'][values[bond+'atom_id_2'].index('deuteron')] = 'DOUB'
    elif damage == 'unaccounted retained proton':
        values[atom+'charge'][names.index('one')] = '0'
    elif damage == 'sulfur':
        values[atom+'type_symbol'][names.index('two')] = 'S'
    elif damage == 'P-O-P':
        values[atom+'type_symbol'][names.index('carbon')] = 'P'
    elif damage == 'second bridge':
        for k, v in [('atom_id_1', 'one'), ('atom_id_2', 'carbon'), ('value_order', 'SING'), ('comp_id', 'X')]:
            values[bond+k].append(v)
    elif damage == 'duplicate primary':
        names[names.index('two')] = 'one'
    elif damage == 'duplicate bond':
        for key, column in values.items():
            if key.startswith(bond):
                column.append(column[0])
    elif damage == 'unbalanced phosphorus':
        values[atom+'charge'][names.index('PC')] = '1'
    elif damage == 'aromatic bond':
        values[bond+'pdbx_aromatic_flag'] = ['Y'] + ['N'] * (len(values[bond+'atom_id_1']) - 1)
    elif damage == 'retained H flagged':
        values = fixed_graphs()['LCC']
        values[atom+'pdbx_leaving_atom_flag'][values[atom+'atom_id'].index('HOP3')] = 'Y'
    centers = sorted(set(n for n,e in zip(values[atom+'atom_id'],values[atom+'type_symbol']) if e=='P'))
    findings = source_oxygen_phosphates(values, centers)
    assert len(findings) == len(centers)
    assert all(item['status'] != 'SOURCE_ROLES_IDENTIFIED' and 'roles' not in item for item in findings)
    assert all(item['issue'] == issue for item in findings)
    assert offending in set().union(*(item['offending_atoms'] for item in findings))


def test_incomplete_inventory_cannot_hide_another_phosphorus():
    from nasolve.cif_oxygen_phosphate import source_oxygen_phosphates

    values = charged_graph()
    for supplied in ([], ['PC', 'PC']):
        finding, = source_oxygen_phosphates(values, supplied)
        assert finding['issue'] == 'PHOSPHORUS_INVENTORY_DIFFERS' and 'roles' not in finding


def test_separate_phosphorus_and_charge_separated_representation():
    from nasolve.cif_oxygen_phosphate import source_oxygen_phosphates

    values = charged_graph()
    atom, bond = '_chem_comp_atom.', '_chem_comp_bond.'
    ids = values[atom+'atom_id']
    values[atom+'charge'][ids.index('PC')] = '1'
    values[atom+'charge'][ids.index('two')] = '-1'
    values[bond+'value_order'][-1] = 'SING'
    finding, = source_oxygen_phosphates(values, ['PC'])
    assert finding['status'] == 'SOURCE_ROLES_IDENTIFIED' and finding['atoms']['PC']['formal_charge'] == 1
    for field, value in [('atom_id', 'P2'), ('comp_id', 'X'), ('type_symbol', 'P'), ('charge', '0'),
                         ('pdbx_leaving_atom_flag', 'N')]:
        values[atom+field].append(value)
    findings = source_oxygen_phosphates(values, ['PC', 'P2'])
    assert len(findings) == 2
    assert all(f['issue'] == 'MULTIPLE_PHOSPHORUS_CENTERS' and 'roles' not in f for f in findings)
