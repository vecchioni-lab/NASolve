"""Exercise the documented input-authoring CLI with the real constructor."""
from hashlib import sha256
from importlib.resources import files
import json
from pathlib import Path
import shutil

import pytest

from nasolve.topostitch_paired_prepare import main


def invoke(capsys, argv, expected=0):
    assert main(argv) == expected
    output = capsys.readouterr()
    return json.loads(output.out) if output.out else output.err


def example(tmp_path, capsys):
    root = tmp_path / 'example with spaces'
    invoke(capsys, ['example', '--out', str(root)])
    return root


def request(root, output, capsys):
    return invoke(capsys, ['request', '--source', str(root / 'source.pdb'),
                          '--template', str(root / 'template.pdb'),
                          '--review', str(root / 'review.json'), '--out', str(output)])


def test_shipped_guide_contains_the_complete_exported_review():
    text = (Path(__file__).resolve().parents[1] / 'docs/topostitch-paired-inputs.md').read_text()
    block = text.split('```json\n', 1)[1].split('\n```', 1)[0]
    example_data = json.loads(files('nasolve').joinpath('data/topostitch-paired-example.json').read_bytes())
    assert json.loads(block) == json.loads(example_data['files']['review.json'])


def test_documented_cli_journey_replays_without_original_inputs(tmp_path, capsys):
    original = example(tmp_path, capsys)
    original_bytes = {p.name: p.read_bytes() for p in original.iterdir() if p.is_file()}
    bound = tmp_path / 'bound'
    binding = request(original, bound, capsys)
    assert binding['status'] == 'INPUTS_BOUND_REVIEW_REQUIRED'
    assert binding['native_jobs'] == 0
    assert (bound / 'inputs/review.json').read_bytes() == original_bytes['review.json']
    declaration = json.loads((bound / 'request.json').read_bytes())
    authority = json.loads((bound / 'authority.json').read_bytes())
    for ref in [declaration['source'], declaration['template'], declaration['authority'],
                *authority['provenance']]:
        assert ref['anchor'] == 'INPUT'
        assert sha256((bound / ref['path']).read_bytes()).hexdigest() == ref['sha256']
    shutil.rmtree(original)
    moved_inputs = tmp_path / 'moved inputs'
    bound.rename(moved_inputs)
    out = tmp_path / 'prepared'
    prepared = invoke(capsys, ['paired', '--request', str(moved_inputs / 'request.json'),
                               '--anchor', f'INPUT={moved_inputs}', '--out', str(out)])
    assert prepared['status'] == 'PREPARED_REVIEW_REQUIRED'
    assert not prepared['chemical_admission']
    assert prepared['result']['changed_atoms'] > 0
    assert len(prepared['result']['removed_temporary_atoms']) == 6
    assert (out / prepared['unchanged_parent']['relative_path']).read_bytes() == original_bytes['source.pdb']
    shutil.rmtree(moved_inputs)
    relocated = tmp_path / 'relocated preparation'
    out.rename(relocated)
    before = {p.relative_to(relocated): p.read_bytes() for p in relocated.rglob('*') if p.is_file()}
    assert invoke(capsys, ['inspect', str(relocated)]) == prepared
    assert before == {p.relative_to(relocated): p.read_bytes() for p in relocated.rglob('*') if p.is_file()}


@pytest.mark.parametrize('change, message', [
    ('missing', 'missing: windows'), ('extra', 'extra: infer_partners'),
    ('nonfinite', 'finite JSON'), ('note', 'nonempty review note')])
def test_review_errors_are_actionable_and_create_no_output(tmp_path, capsys, change, message):
    root = example(tmp_path, capsys)
    path = root / 'review.json'
    review = json.loads(path.read_bytes())
    if change == 'missing':
        del review['windows']
    elif change == 'extra':
        review['infer_partners'] = True
    elif change == 'nonfinite':
        review['cell'][0] = float('nan')
    else:
        review['note'] = ''
    path.write_text(json.dumps(review))
    out = tmp_path / 'refused'
    assert main(['request', '--source', str(root / 'source.pdb'), '--template', str(root / 'template.pdb'),
                 '--review', str(path), '--out', str(out)]) == 2
    assert message in capsys.readouterr().err
    assert not out.exists()


@pytest.mark.parametrize('change', ['wrong_image', 'held_write_alias'])
def test_complete_public_inputs_retain_semantic_refusals(tmp_path, capsys, change):
    root = example(tmp_path, capsys)
    path = root / 'review.json'
    review = json.loads(path.read_bytes())
    row = review['windows'][0]['mapping'][0]
    if change == 'wrong_image':
        row['image'] = 'x+1/2,y,z'
    else:
        row['source_site'] = ['A', 2]
    path.write_text(json.dumps(review))
    bound = tmp_path / 'bound'
    request(root, bound, capsys)
    out = tmp_path / 'refused'
    result = invoke(capsys, ['paired', '--request', str(bound / 'request.json'),
                             '--anchor', f'INPUT={bound}', '--out', str(out)], expected=2)
    assert result['status'] == 'REFUSED'
    assert result['candidate'] is None
    assert not (out / 'candidate.pdb').exists()
    assert invoke(capsys, ['inspect', str(out)], expected=2) == result


def test_input_commands_never_overwrite_existing_output(tmp_path, capsys):
    root = example(tmp_path, capsys)
    before = {p.name: p.read_bytes() for p in root.iterdir()}
    assert main(['example', '--out', str(root)]) == 2
    capsys.readouterr()
    assert before == {p.name: p.read_bytes() for p in root.iterdir()}
    assert main(['request', '--source', str(root / 'source.pdb'), '--template', str(root / 'template.pdb'),
                 '--review', str(root / 'review.json'), '--out', str(root)]) == 2
    capsys.readouterr()
    assert before == {p.name: p.read_bytes() for p in root.iterdir()}
