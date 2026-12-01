"""Reproduce an internal phosphate substitution from the original host and chemistry card."""
from pathlib import Path
from tempfile import TemporaryDirectory

from .cif_dictionary_sites import _need, _read
from .cif_phosphorothioate_seed import construct_phosphorothioate_seed

PARENT_PATH = 'PostMR/Model/before_phosphorothioate.pdb'


def construct_substitutions(parent, output, authorities):
    """Apply each declared component to a fresh file; retain only the final model."""
    _need(authorities, 'Require the declared phosphorothioate chemistry')
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    receipts = {}
    codes = sorted(authorities)
    with TemporaryDirectory(prefix='postmr-phosphorothioate-') as directory:
        stage = Path(directory).resolve(strict=True)
        for code in codes:
            entry = authorities[code]
            target = output if code == codes[-1] else stage / f'{code}.pdb'
            receipts[code] = construct_phosphorothioate_seed(parent, target, code=code,
                source=entry['source'], numerical_reference=entry['reference'], contexts=entry['contexts'],
                hands=entry['hands'], link_inputs=entry['links'])
            parent = target
    return receipts


def read_substitutions(run, record, *, coot, original, prepared, sugar_model=None):
    """Check the pre-sulfur parent and reproduce every returned atom from declared inputs."""
    from .phosphorothioate_recipe import bound_phosphorothioate_closure, phosphorothioate_manifest_path
    from .postmr import SULFUR_METHOD
    from .postmr_lineage import _resolve

    saved = record['phosphorothioate_substitution']
    _need(isinstance(saved, dict) and set(saved) == {'parent', 'recipe', 'products'},
          'Invalid phosphorothioate construction record')
    parent = _resolve(saved['parent'], run)
    _need(parent == run/PARENT_PATH, 'Wrong parent model for phosphorothioate construction')
    ref = saved['recipe']
    directory = (run/phosphorothioate_manifest_path(ref)).parent
    authority, members = bound_phosphorothioate_closure(directory, ref['sha256'])
    _need(len(members['manifest.json']) == ref['size'], 'Phosphorothioate recipe size differs')
    controls = record['controls']
    actions = {a['site']: a['after'] for a in controls['actions'] if a['method'] == SULFUR_METHOD}
    _need(actions == {site: code for code, row in authority.items() for site in row['hands']}
          and not (set(actions) & (set(controls['allow_op3_sites']) | set(controls['passthrough_sites']))),
          'Phosphorothioate sites differ from construction actions or backbone intent')
    for code, row in authority.items():
        dictionary = _resolve(record['inputs']['dictionaries'][code], run)
        _need(_read(dictionary) == _read(row['source']), 'Phosphorothioate construction dictionary differs')
    with TemporaryDirectory(prefix='postmr-phosphorothioate-replay-') as temporary:
        temp = Path(temporary).resolve(strict=True)
        if sugar_model is None:
            from .postmr_lineage import _prepared_phosphate_frame
            sugar_model = _prepared_phosphate_frame(coot, original, controls, temp)
        _need(_read(sugar_model) == _read(parent), 'Host differs before phosphorothioate placement')
        result = construct_substitutions(parent, temp/'replay.pdb', authority)
        _need(result == saved['products'] and _read(temp/'replay.pdb') == _read(prepared),
              'Phosphorothioate model or chemical placement differs from replay')
    files = {PARENT_PATH: _read(parent),
             **{(directory/name).relative_to(run).as_posix(): data for name, data in members.items()}}
    return authority, files
