"""Bind a scientist's explicit reviewed choices to the existing paired receiver.

This module only packages inputs. It does not infer partners, construct a model,
certify chemistry or start a native tool. The existing paired command performs
the scientific/coordinate checks and preserves a finite refusal when necessary.
"""
from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
from importlib.resources import files
import json
from pathlib import Path
import shlex

from .topostitch_preview import _json

REVIEW_KIND = 'topostitch-paired-review'
STRATEGY = 'tapered-paired-template-v1'
_CHOICES = {'windows', 'terminal_inventory', 'protected_sites', 'movement_screen'}
_REVIEW_FIELDS = _CHOICES | {'schema_version', 'kind', 'strategy', 'routing_scope',
                            'cell', 'space_group', 'note'}


def _encoded(value):
    try:
        return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode('utf-8')
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError('Require finite JSON review values') from exc


def _fields(value, expected, label):
    if not isinstance(value, dict):
        raise ValueError(f'{label} must be a JSON object')
    missing, extra = sorted(expected - value.keys()), sorted(value.keys() - expected)
    if missing or extra:
        details = [f'missing: {", ".join(missing)}'] if missing else []
        if extra:
            details.append(f'extra: {", ".join(extra)}')
        raise ValueError(f'{label} fields ({"; ".join(details)}); see the complete paired-input guide')


def _new_root(directory):
    root = Path(directory)
    if root.exists() or root.is_symlink():
        raise FileExistsError(f'Input output already exists: {root}; choose a new directory')
    return root


def _write(root, payloads):
    root.mkdir()  # Never overwrite an existing or interrupted input packet.
    for name, data in payloads.items():
        path = root / name
        path.parent.mkdir(exist_ok=True)
        with path.open('xb') as stream:
            stream.write(data)


def bind_paired_inputs(source_path, template_path, review_path, *, output_directory):
    """Freeze exact inputs and produce the existing schema-1 request/authority.

    The review file is caller-authored intent, not an independent certification.
    Scientific choices are copied exactly; hashes and paths are bookkeeping.
    Both the input packet and subsequent preparation can move independently of
    the original files. Semantic/geometry admission remains the paired command.
    """
    from .topostitch_paired_template import _contracts

    root = _new_root(output_directory)
    paths = [Path(p).expanduser().resolve(strict=True)
             for p in (source_path, template_path, review_path)]
    if any(not p.is_file() for p in paths):
        raise ValueError('Source, template and review must each be an explicit file')
    source, template, review_bytes = [p.read_bytes() for p in paths]
    review = _json(review_bytes)
    _fields(review, _REVIEW_FIELDS, 'Reviewed intent')
    _encoded(review)  # Reject NaN/Infinity even in choices assessed by paired later.
    if (type(review['schema_version']) is not int or review['schema_version'] != 1
            or review['kind'] != REVIEW_KIND or review['strategy'] != STRATEGY):
        raise ValueError('Unsupported reviewed-intent schema, kind or strategy')
    if not isinstance(review['note'], str) or not review['note'].strip():
        raise ValueError('Require a nonempty review note identifying the choices and their evidence')
    for field in ('windows', 'terminal_inventory', 'protected_sites'):
        if not isinstance(review[field], list):
            raise ValueError(f'Reviewed intent {field} must be an explicit list')
    if not review['windows']:
        raise ValueError('Review must declare at least one paired window')

    payloads = {'inputs/source.pdb': source, 'inputs/template.pdb': template,
                'inputs/review.json': review_bytes}

    def ref(name):
        return {'anchor': 'INPUT', 'path': name, 'sha256': sha256(payloads[name]).hexdigest()}

    common = {key: deepcopy(review[key]) for key in sorted(_CHOICES)}
    common.update(source=ref('inputs/source.pdb'), template=ref('inputs/template.pdb'))
    authority = {'schema_version': 1, 'kind': 'reviewed-paired-construction-input',
                 'strategy': STRATEGY, 'routing_scope': review['routing_scope'],
                 'cell': review['cell'], 'space_group': review['space_group'],
                 'provenance': [ref('inputs/review.json')], **deepcopy(common)}
    payloads['authority.json'] = _encoded(authority)
    request = {'schema_version': 1, 'kind': 'topostitch-paired-template-request',
               'strategy': STRATEGY, 'authority': ref('authority.json'), **common}
    _contracts(request, authority)
    payloads['request.json'] = _encoded(request)
    if any(path.read_bytes() != data for path, data in zip(paths, (source, template, review_bytes))):
        raise ValueError('Inputs changed while the reviewed request was being bound')
    _write(root, payloads)
    request_arg = shlex.quote(str(root / 'request.json'))
    anchor_arg = shlex.quote('INPUT=' + str(root))
    return {'schema_version': 1, 'kind': 'topostitch-paired-input-binding',
            'status': 'INPUTS_BOUND_REVIEW_REQUIRED', 'native_jobs': 0,
            'scientific_acceptance': False, 'chemical_admission': False,
            'files': {name: sha256(data).hexdigest() for name, data in payloads.items()},
            'next_command': f'nasolve-topostitch-prepare paired --request {request_arg} --anchor {anchor_arg} --out prepared-001',
            'limits': ['Caller-reviewed intent is not independent chemical certification',
                       'Binding checks input shape and hashes; paired still checks images, identity, geometry and movement',
                       'No partner inference, coordinate change, native refinement or checkpoint selection']}


def export_paired_example(*, output_directory):
    """Copy the installed arithmetic-only example; no coordinate generator runs."""
    root = _new_root(output_directory)
    data = _json(files('nasolve').joinpath('data/topostitch-paired-example.json').read_bytes())
    if (data.get('schema_version') != 1 or data.get('kind') != 'topostitch-paired-arithmetic-example'
            or set(data.get('files', {})) != {'source.pdb', 'template.pdb', 'review.json', 'README.txt'}
            or any(not isinstance(value, str) for value in data['files'].values())):
        raise ValueError('Malformed packaged paired-input example')
    payloads = {name: value.encode('utf-8') for name, value in data['files'].items()}
    _write(root, payloads)
    args = [shlex.quote(str(root / name)) for name in ('source.pdb', 'template.pdb', 'review.json')]
    return {'status': 'EXAMPLE_EXPORTED', 'native_jobs': 0, 'scientific_acceptance': False,
            'purpose': 'Synthetic arithmetic and input-format example; not a chemically validated DNA model',
            'files': {name: sha256(value).hexdigest() for name, value in payloads.items()},
            'next_command': f'nasolve-topostitch-prepare request --source {args[0]} --template {args[1]} --review {args[2]} --out input-001'}
