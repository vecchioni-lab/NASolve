"""Prepare and inspect an explicit paired-template alternative without native work.

The pure construction owner supplies arithmetic and chemical-identity checks.
This receiver freezes its caller-declared inputs, retains the unchanged parent,
and replays the written result after relocation. It does not choose partners,
interpret a native graph, refine, or select a checkpoint.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import sys

from .run_context import artifact_reference, resolve_artifact_path
from .topostitch_inspect import _keys
from .topostitch_preview import _json

KIND = 'topostitch-paired-template-preparation'
STRATEGY = 'tapered-paired-template-v1'


def _reference(value):
    _keys(value, {'anchor', 'path', 'sha256'})
    if (not isinstance(value['anchor'], str)
            or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]*', value['anchor'])
            or not isinstance(value['path'], str)
            or not value['path'] or '\\' in value['path']
            or PurePosixPath(value['path']).is_absolute()
            or any(p in ('', '.', '..') for p in value['path'].split('/'))
            or not isinstance(value['sha256'], str)
            or re.fullmatch(r'[0-9a-f]{64}', value['sha256']) is None):
        raise ValueError('Require an anchored relative path and exact SHA-256')
    return (value['anchor'], value['path'], value['sha256'])


def _evaluate(request, read):
    """Collect a complete input closure before attempting construction."""
    from .topostitch_paired_template import construct_paired_template

    if not isinstance(request, dict) or not {'source', 'template', 'authority'} <= request.keys():
        raise ValueError('Require explicit source, template and reviewed intent')
    source = read(request['source'])
    template = read(request['template'])
    authority = _json(read(request['authority']))
    if not isinstance(authority, dict) or not isinstance(authority.get('provenance'), list):
        raise ValueError('Require explicit reviewed-input provenance')
    for ref in authority['provenance']:
        read(ref)
    try:
        payload, result = construct_paired_template(source, template, request, authority)
    except ValueError as exc:
        # A finite construction refusal is evidence. Missing/unreadable inputs
        # above cannot produce a self-contained receiving artifact.
        return None, {'status': 'REFUSED', 'scientific_acceptance': False,
                      'native_jobs': 0, 'diffraction': False,
                      'error': {'type': 'ValueError', 'message': str(exc)}}
    return payload, result


def _report(result):
    return {'schema_version': 1, 'kind': KIND, 'strategy': STRATEGY,
            'status': result['status'], 'result': result,
            'workflow': {'review_state': 'REVIEW_REQUIRED',
                         'native_execution': 'NOT_ATTEMPTED',
                         'checkpoint_selection': 'UNCHANGED'},
            'chemical_admission': False, 'scientific_acceptance': False,
            'limitations': [
                'Explicit reviewed partners, images and template; no routing or template inference',
                'Preparation only; complete native topology, packing and recovery remain separate',
                'Unchanged source and all construction refusals retained; no automatic adoption']}


def build_paired_preparation(request_path, *, anchors, output_directory):
    """Write one immutable alternative from explicit anchor roots and request.

    Construction failures produce a REFUSED receipt with frozen inputs and the
    unchanged source. Input-binding failures raise before creating a folder.
    No existing output directory is overwritten, including a partial attempt.
    """
    root = Path(output_directory)
    if root.exists():
        raise FileExistsError(f'Preparation output already exists: {root}')
    if not isinstance(anchors, dict) or not anchors:
        raise ValueError('Require explicit input anchor roots')
    roots = {}
    for name, path in anchors.items():
        if not isinstance(name, str) or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_.-]*', name):
            raise ValueError('Invalid input anchor name')
        roots[name] = Path(path).expanduser().resolve(strict=True)
        if not roots[name].is_dir():
            raise ValueError('Input anchor must be a directory')
    request_path = Path(request_path)
    request_bytes = request_path.read_bytes()
    request = _json(request_bytes)
    snapshots, paths = {}, {}

    def read(ref):
        key = _reference(ref)
        if key[0] not in roots:
            raise ValueError('Unknown input anchor: ' + key[0])
        path = (roots[key[0]] / key[1]).resolve(strict=True)
        if not path.is_relative_to(roots[key[0]]) or not path.is_file():
            raise ValueError('Input path escapes its declared anchor')
        data = path.read_bytes()
        if sha256(data).hexdigest() != key[2]:
            raise ValueError('Input checksum mismatch: ' + key[1])
        if key in snapshots and snapshots[key] != data:
            raise ValueError('Input changed during construction')
        snapshots[key], paths[key] = data, path
        return data

    payload, result = _evaluate(request, read)
    if request_path.read_bytes() != request_bytes or any(paths[k].read_bytes() != v for k, v in snapshots.items()):
        raise ValueError('Inputs changed before preparation was frozen')
    root.mkdir()  # exclusive creation; partial attempts remain inspectable evidence
    (root / 'inputs').mkdir()
    report = _report(result)

    def write(name, data):
        path = root / name
        with path.open('xb') as stream:
            stream.write(data)
        return {**artifact_reference(path, root), 'sha256': sha256(data).hexdigest(),
                'size_bytes': len(data)}

    report['request'] = write('request.json', request_bytes)
    report['inputs'] = []
    saved = {}
    for key, data in snapshots.items():
        if key[2] not in saved:
            saved[key[2]] = write('inputs/' + key[2], data)
        report['inputs'].append({'reference': dict(zip(('anchor', 'path', 'sha256'), key)),
                                 'snapshot': saved[key[2]]})
    report['unchanged_parent'] = saved[request['source']['sha256']]
    report['template'] = saved[request['template']['sha256']]
    report['candidate'] = write('candidate.pdb', payload) if payload is not None else None
    with (root / 'preparation.json').open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n')
    return report


def load_paired_preparation(directory):
    """Recompute a saved preparation using only its local frozen inputs.

    Hashes detect changed bytes; construction replay additionally detects a
    rehashed candidate, changed inspection fields or an unjustified success.
    This reader never starts native work or updates a registry/selection.
    """
    root = Path(directory)
    receipt_path = root / 'preparation.json'
    receipt_bytes = receipt_path.read_bytes()
    report = _json(receipt_bytes)
    _keys(report, {'schema_version', 'kind', 'strategy', 'status', 'result',
                  'workflow', 'chemical_admission', 'scientific_acceptance',
                  'limitations', 'request', 'inputs', 'unchanged_parent', 'template', 'candidate'})
    if (type(report['schema_version']) is not int or report['schema_version'] != 1
            or report['kind'] != KIND or report['strategy'] != STRATEGY):
        raise ValueError('Unsupported paired-template preparation receipt')
    files = {}

    def frozen(ref, name):
        _keys(ref, {'anchor', 'relative_path', 'sha256', 'size_bytes'})
        if (ref['anchor'] != 'run' or ref['relative_path'] != name
                or not isinstance(ref['sha256'], str)
                or re.fullmatch(r'[0-9a-f]{64}', ref['sha256']) is None
                or type(ref['size_bytes']) is not int or ref['size_bytes'] < 0):
            raise ValueError('Malformed preparation snapshot reference')
        path = resolve_artifact_path(ref, root)
        if path is None:
            raise ValueError('Missing or changed preparation snapshot')
        data = path.read_bytes()
        if len(data) != ref['size_bytes'] or sha256(data).hexdigest() != ref['sha256']:
            raise ValueError('Preparation snapshot differs from its receipt')
        if path in files and files[path] != data:
            raise ValueError('Preparation changed during inspection')
        files[path] = data
        return data

    request = _json(frozen(report['request'], 'request.json'))
    if not isinstance(report['inputs'], list):
        raise ValueError('Require a frozen input inventory')
    snapshots, refs = {}, {}
    for row in report['inputs']:
        _keys(row, {'reference', 'snapshot'})
        key = _reference(row['reference'])
        if key in snapshots:
            raise ValueError('Duplicate frozen input reference')
        if not isinstance(row['snapshot'], dict) or row['snapshot'].get('sha256') != key[2]:
            raise ValueError('Frozen source reference and snapshot differ')
        snapshots[key] = frozen(row['snapshot'], 'inputs/' + key[2])
        refs[key] = row['snapshot']
    consumed = []

    def read(ref):
        key = _reference(ref)
        if key not in snapshots:
            raise ValueError('Missing frozen construction input')
        if key not in consumed:
            consumed.append(key)
        return snapshots[key]

    payload, result = _evaluate(request, read)
    if consumed != list(snapshots):
        raise ValueError('Frozen input closure differs from the request')
    expected = _report(result)
    expected['request'] = report['request']
    expected['inputs'] = report['inputs']
    expected['unchanged_parent'] = refs[_reference(request['source'])]
    expected['template'] = refs[_reference(request['template'])]
    expected['candidate'] = report['candidate']
    if payload is None:
        if report['candidate'] is not None:
            raise ValueError('Refused construction cannot contain a candidate')
    elif report['candidate'] is None or frozen(report['candidate'], 'candidate.pdb') != payload:
        raise ValueError('Written candidate does not replay from frozen inputs')
    if expected != report:
        raise ValueError('Preparation receipt does not replay from frozen inputs')
    if receipt_path.read_bytes() != receipt_bytes or any(p.read_bytes() != v for p, v in files.items()):
        raise ValueError('Preparation changed during inspection')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(prog='nasolve-topostitch-prepare',
        description='Prepare a reviewed paired-template alternative; no native refinement or selection.')
    commands = parser.add_subparsers(dest='command', required=True)
    example = commands.add_parser('example', help='Export the installed arithmetic-only input example')
    example.add_argument('--out', type=Path, required=True)
    request = commands.add_parser('request', help='Bind source/template files and explicit reviewed choices')
    request.add_argument('--source', type=Path, required=True)
    request.add_argument('--template', type=Path, required=True)
    request.add_argument('--review', type=Path, required=True)
    request.add_argument('--out', type=Path, required=True)
    prepare = commands.add_parser('paired', help='Freeze one explicit paired-template construction')
    prepare.add_argument('--request', type=Path, required=True)
    prepare.add_argument('--anchor', action='append', required=True, metavar='NAME=PATH')
    prepare.add_argument('--out', type=Path, required=True)
    inspect = commands.add_parser('inspect', help='Read and replay a frozen preparation without writing')
    inspect.add_argument('directory', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == 'example':
            from .topostitch_paired_input import export_paired_example
            report = export_paired_example(output_directory=args.out)
        elif args.command == 'request':
            from .topostitch_paired_input import bind_paired_inputs
            report = bind_paired_inputs(args.source, args.template, args.review, output_directory=args.out)
        elif args.command == 'inspect':
            report = load_paired_preparation(args.directory)
        else:
            anchors = {}
            for item in args.anchor:
                name, separator, path = item.partition('=')
                if not separator or not path or name in anchors:
                    raise ValueError('Each --anchor must supply a unique NAME=PATH')
                anchors[name] = Path(path)
            report = build_paired_preparation(args.request, anchors=anchors, output_directory=args.out)
    except (ValueError, OSError, ImportError, RuntimeError) as exc:
        print(f'Paired preparation refused: {exc}', file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    return 0 if report['status'] in {'PREPARED_REVIEW_REQUIRED', 'INPUTS_BOUND_REVIEW_REQUIRED', 'EXAMPLE_EXPORTED'} else 2


if __name__ == '__main__':
    raise SystemExit(main())
