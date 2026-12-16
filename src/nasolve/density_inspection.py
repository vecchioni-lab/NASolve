"""Offline two-state density presentation, extracted from the W143 study.

The caller owns source verification, map/model correspondence and mesh production.
This module validates display data and embeds it; it never resolves scientific
inputs, reads coefficients, launches tools, calculates density or selects a model.
The legacy scene slots ``native``/``full`` are presentation slots, not claims about
refinement or scientific quality. Human labels are supplied separately.
"""
from __future__ import annotations

import base64
import gzip
import html
from importlib.resources import files
import json
import math
from pathlib import Path
import re


_STATES = ('native', 'full')
_LEVELS = {('2mFo-DFc', i / 2) for i in range(2, 13)} | {
    ('mFo-DFc', sign * i / 2) for i in range(3, 13) for sign in (-1, 1)
}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _finite(value):
    return type(value) in (int, float) and abs(value) <= 1e8 and math.isfinite(value)


def _vector(value):
    return isinstance(value, list) and len(value) == 3 and all(_finite(x) for x in value)


def _inside_window(point, center, extent):
    # The unchanged shader clips at ±50 Å. A 40 Å point radius leaves at least
    # 9.77 Å for its largest drawn atom (0.23 Å); bonds have radius 0.075 Å.
    # The quarter-Å crop margin preserves W143's half-voxel box rounding only;
    # it is not a crystallographic frame/origin tolerance.
    return math.dist(point, center) <= 40 and all(
        abs(x - c) <= span / 2 + .25 for x, c, span in zip(point, center, extent)
    )


def _text(value, name, limit=8000):
    _require(isinstance(value, str) and bool(value.strip()) and len(value) <= limit,
             f'{name} must be nonempty bounded text')
    return value


def _validate_strands(display, atom_count):
    _require(isinstance(display, dict), 'Invalid strand display')
    chains = display.get('chains')
    _require(isinstance(chains, dict) and 0 < len(chains) <= atom_count, 'Invalid strand palette')
    for key, entry in chains.items():
        _text(key, 'Strand ID', 80)
        _require(isinstance(entry, dict), 'Invalid strand entry')
        _text(entry.get('label'), 'Strand label', 80)
        colour = entry.get('colour')
        _require(isinstance(colour, str) and re.fullmatch(r'#[0-9a-fA-F]{6}', colour),
                 'Strand colour must be a six-digit hex colour')
    ids = display.get('atom_chains')
    _require(isinstance(ids, list) and len(ids) == atom_count and
             all(isinstance(key, str) and key in chains for key in ids) and set(ids) == set(chains),
             'Supply one known strand per atom and only the visible strands')
    ends = display.get('ends')
    _require(isinstance(ends, dict) and set(ends) == set(_STATES), 'Supply strand ends for both states')
    for marks in ends.values():
        _require(isinstance(marks, list) and len(marks) <= atom_count, 'Invalid strand ends')
        seen = set()
        for mark in marks:
            _require(isinstance(mark, dict) and mark.get('end') in ('5', '3'), 'Invalid strand end')
            index = mark.get('atom')
            _require(type(index) is int and 0 <= index < atom_count and index not in seen,
                     'Strand end must reference a unique display atom in its state')
            _text(mark.get('site'), 'Strand end site', 80)
            seen.add(index)


def _validate_terms(table, atoms):
    """Check display bindings. The checkpoint reader owns the GEO measurements."""
    _require(isinstance(table, dict) and isinstance(table.get('rows'), list)
             and isinstance(table.get('sites'), dict), 'Invalid checkpoint term table')
    for atom in atoms:
        key = atom['key']
        _require(isinstance(key, list) and len(key) == 3 and isinstance(key[0], str),
                 'Checkpoint terms need residue and atom identities')
        status = table['sites'].get(key[0])
        _require(isinstance(status, dict) and all(isinstance(status.get(kind), str)
                 for kind in ('bonds', 'angles')), 'Missing checkpoint term coverage')
    for row in table['rows']:
        ids = row.get('indices') if isinstance(row, dict) else None
        _require(isinstance(ids, list) and len(ids) in (2, 3)
                 and all(type(i) is int and 0 <= i < len(atoms) for i in ids)
                 and len(set(ids)) == len(ids), 'Invalid atom indices for checkpoint term')
        site = atoms[ids[0]]['key'][0]
        kind = 'bonds' if len(ids) == 2 else 'angles'
        _require(all(atoms[i]['key'][0] == site for i in ids) and table['sites'][site][kind] == 'OBSERVED',
                 'Checkpoint term must be observed within one residue')
        fields = ('target', 'sigma', 'measured', 'printed_model', 'signed_widths', 'weight')
        _require(isinstance(row.get('origin'), str) and all(_finite(row.get(k)) for k in fields)
                 and row['sigma'] > 0 and _finite(row.get('slack', 0)), 'Invalid checkpoint term values')


def _display_scene(scene, *, checkpoint_geometry=None):
    """Copy JSON data and reject unsafe or incomplete display geometry."""
    if isinstance(scene, dict):
        scene = scene.copy()
        scene.pop('checkpoint_geometry', None)
        if checkpoint_geometry is not None:
            scene['checkpoint_geometry'] = checkpoint_geometry
    try:
        raw = json.dumps(scene, allow_nan=False, separators=(',', ':'))
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError('Display scene must contain finite JSON data') from exc
    _require(len(raw) <= 64_000_000, 'Display scene exceeds the 64 MB bound')
    data = json.loads(raw)
    _require(isinstance(data, dict) and data.get('kind') == 'local-backbone-density-display'
             and type(data.get('schema_version')) is int and data['schema_version'] == 1,
             'Unsupported density display scene')
    _require(_vector(data.get('center')) and all(abs(x) <= 10_000 for x in data['center']),
             'Display center must be finite and within the 10,000 Å coordinate bound')
    _require(_vector(data.get('extent')) and all(.1 <= x <= 80 for x in data['extent']),
             'Display extent must be positive and bounded')
    atoms = data.get('atoms')
    _require(isinstance(atoms, list) and 1 <= len(atoms) <= 500,
             'Display requires 1–500 atoms')
    if 'strand_display' in data:
        _validate_strands(data['strand_display'], len(atoms))
    identities = set()
    for atom in atoms:
        _require(isinstance(atom, dict), 'Invalid display atom')
        _text(atom.get('label'), 'Atom label', 300)
        _text(atom.get('element'), 'Element', 3)
        identity = json.dumps(atom.get('key'), sort_keys=True)
        _require(atom.get('key') is not None and identity not in identities,
                 'Display atom identities must be present and unique')
        identities.add(identity)
        _require(all(_vector(atom.get(state)) for state in _STATES),
                 'Each atom requires both finite coordinate states')
        _require(all(_inside_window(atom[state], data['center'], data['extent']) for state in _STATES),
                 'Atom exceeds the local display window')
        # Report actual supplied-coordinate movement, never a caller's stale value.
        atom['movement_A'] = math.dist(atom['native'], atom['full'])
    if 'checkpoint_geometry' in data:
        _validate_terms(data['checkpoint_geometry'], atoms)
    bonds = data.get('bonds')
    _require(isinstance(bonds, list) and len(bonds) <= 2000, 'Invalid display bonds')
    seen = set()
    for bond in bonds:
        pair = bond.get('indices') if isinstance(bond, dict) else None
        _require(isinstance(pair, list) and len(pair) == 2 and
                 all(type(i) is int and 0 <= i < len(atoms) for i in pair) and pair[0] != pair[1],
                 'Bond endpoints must be two distinct display atom indices')
        key = tuple(sorted(pair))
        _require(key not in seen, 'Duplicate display bond')
        seen.add(key)
        _require(all(math.dist(atoms[pair[0]][s], atoms[pair[1]][s]) > 1e-8 for s in _STATES),
                 'A displayed bond has coincident endpoints')
    layers = data.get('layers')
    _require(isinstance(layers, dict) and set(layers) == set(_STATES),
             'Both display map slots must be explicit')
    total_vertices = total_triangles = band_planes = 0
    for state in _STATES:
        meshes = layers[state]
        _require(isinstance(meshes, list) and len(meshes) in (0, 31),
                 'A map slot must be unavailable or contain all 31 contour meshes')
        choices = set()
        for mesh in meshes:
            _require(isinstance(mesh, dict) and isinstance(mesh.get('type'), str) and
                     _finite(mesh.get('level')), 'Invalid contour description')
            choice = (mesh['type'], mesh['level'])
            _require(choice in _LEVELS and choice not in choices, 'Duplicate or unsupported contour level')
            choices.add(choice)
            vertices, triangles = mesh.get('vertices'), mesh.get('triangles')
            _require(isinstance(vertices, list) and len(vertices) % 3 == 0 and
                     all(_finite(v) for v in vertices), 'Invalid contour vertices')
            _require(all(_inside_window(vertices[i:i+3], data['center'], data['extent'])
                         for i in range(0, len(vertices), 3)), 'Contour exceeds the local display window')
            count = len(vertices) // 3
            _require(isinstance(triangles, list) and len(triangles) % 3 == 0 and
                     all(type(i) is int and 0 <= i < count for i in triangles),
                     'Invalid contour triangle indices')
            # Match makeLayer's ceil(min(x)/1.1)..floor(max(x)/1.1) loop.
            for i in range(0, len(triangles), 3):
                xs = [vertices[3 * index] for index in triangles[i:i+3]]
                band_planes += max(0, math.floor(max(xs) / 1.1) - math.ceil(min(xs) / 1.1) + 1)
                _require(band_planes <= 1_000_000, 'Generated contour-band work budget exceeded')
            total_vertices += count
            total_triangles += len(triangles) // 3
        _require(not meshes or choices == _LEVELS, 'Incomplete saved contour choices')
    _require(total_vertices <= 250_000 and total_triangles <= 500_000,
             'Display mesh budget exceeded')
    samples = data.get('atom_samples', {})
    _require(isinstance(samples, dict) and set(samples) <= set(_STATES), 'Invalid sample states')
    for state, maps in samples.items():
        _require(isinstance(maps, dict) and set(maps) <= {'2mFo-DFc', 'mFo-DFc'},
                 'Unsupported sampled map type')
        for values in maps.values():
            _require(bool(layers[state]) and isinstance(values, list) and len(values) == len(atoms)
                     and all(_finite(v) for v in values), 'Samples require a saved map and one finite value per atom')
    data['atom_samples'] = samples
    return data


def density_inspection_html(scene, *, title, subtitle, source_note, frame_note,
                            model_labels=('Reference', 'Comparison'), map_labels=None, checkpoint_geometry=None):
    """Render supplied two-state display data as a self-contained offline page.

    Notes are escaped plain text supplied by the calling workflow, not evidence
    authenticated by this renderer. Empty map slots remain explicitly unavailable.
    Map labels may name density sources independently of the coordinate states;
    omitted map labels preserve the model-label default. Labels do not certify
    map provenance or correspondence. Numeric meshes and coordinates are preserved; movement is measured directly
    from the supplied coordinates. Optional checkpoint_geometry contains the
    checked child's site coverage and indexed printed rows from CIF Doctor.
    No alignment or scientific acceptance occurs.
    """
    # Only the checkpoint reader supplies printed terms. A generic display scene
    # supplies coordinates for measurement, never a restraint table by itself.
    data = _display_scene(scene, checkpoint_geometry=checkpoint_geometry)
    for name, value in (('title', title), ('subtitle', subtitle),
                        ('source_note', source_note), ('frame_note', frame_note)):
        _text(value, name)
    _require(isinstance(model_labels, (list, tuple)) and len(model_labels) == 2,
             'Supply two model labels')
    labels = dict(zip(_STATES, [_text(v, 'Model label', 120) for v in model_labels]))
    data['display_labels'] = labels
    if map_labels is None:
        map_labels = model_labels
    _require(isinstance(map_labels, (list, tuple)) and len(map_labels) == 2,
             'Supply two map labels')
    density_labels = dict(zip(_STATES, [_text(v, 'Map label', 120) for v in map_labels]))
    data['display_map_labels'] = density_labels
    payload = json.dumps(data, allow_nan=False, separators=(',', ':')).encode('utf-8')
    replacements = {
        '__PACKED_SCENE__': base64.b64encode(gzip.compress(payload, mtime=0)).decode('ascii'),
        '__TITLE__': html.escape(title), '__SUBTITLE__': html.escape(subtitle),
        '__SOURCE_NOTE__': html.escape(source_note), '__FRAME_NOTE__': html.escape(frame_note),
        '__NATIVE_LABEL__': html.escape(labels['native']), '__FULL_LABEL__': html.escape(labels['full']),
        '__NATIVE_MAP_LABEL__': html.escape(density_labels['native']),
        '__FULL_MAP_LABEL__': html.escape(density_labels['full']),
    }
    template = files('nasolve').joinpath('data/density-inspection.html').read_text(encoding='utf-8')
    _require(all(token in template for token in replacements), 'Incomplete installed density template')
    # One substitution pass: a caller's text cannot become another template token.
    return re.sub('|'.join(re.escape(k) for k in replacements),
                  lambda match: replacements[match.group()], template)


def write_density_inspection(scene, output_path, **presentation):
    """Write a new offline view, refusing replacement and validating before I/O."""
    page = density_inspection_html(scene, **presentation)
    with Path(output_path).open('x', encoding='utf-8') as stream:
        stream.write(page)


__all__ = ['density_inspection_html', 'write_density_inspection']
