"""Versioned native nonbonded snapshot with lossless ordered exclusion shells.

Only the representation of covalent exclusions changes. Empty shell rows,
partner identity and every rational image occurrence retain their exact order.
The counted owner still authenticates the native types, force source and limits.
"""

from hashlib import sha256

from . import cif_live_nonbonded_policy as legacy


POLICY_ID = 'cif-live-nonbonded-compact-v2'
SHELL_CODEC = 'ordered-indexed-exclusion-shells-v1'
MAX_SHELLS = 32
MAX_PARTNERS = 90_000
MAX_OCCURRENCES = 90_000
MAX_OPERATORS = 4_096


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _internal_operator(operation):
    rotation, translation = operation.r(), operation.t()
    r, t = tuple(rotation.num()), tuple(translation.num())
    _need(len(r) == 9 and len(t) == 3, 'Incomplete native rational operator')
    return tuple(legacy._integer(n) for n in r + t) + (
        legacy._integer(rotation.den(), minimum=1), legacy._integer(translation.den(), minimum=1))


class CompactReader(legacy._Reader):
    """Read assignments and symmetry with the unchanged native profile."""
    def shells(self, shells, count):
        _need(1 <= len(shells) <= MAX_SHELLS, 'Compact shell count outside bounds')
        operators, seen, packed = [], {}, []
        edge_total = image_total = 0
        for shell in shells:
            self.exact(shell, 'shell')
            _need(len(shell) == count, 'Compact shell/atom count differs')
            row_offsets, partners, operation_offsets, operation_indices = [0], [], [0], []
            for row in shell:
                self.exact(row, 'pair_map')
                edge_total += len(row)
                _need(edge_total <= MAX_PARTNERS, 'Compact shell partner allowance exceeded')
                for partner, operations in sorted(row.items()):
                    partners.append(legacy._integer(partner, minimum=0, maximum=count-1))
                    image_total += len(operations)
                    _need(image_total <= MAX_OCCURRENCES, 'Compact shell image allowance exceeded')
                    for i in range(len(operations)):
                        operation = operations[i]
                        self.exact(operation, 'operation')
                        key = _internal_operator(operation)
                        if key not in seen:
                            _need(len(operators) < MAX_OPERATORS, 'Compact operator allowance exceeded')
                            seen[key] = len(operators)
                            operators.append(list(key))
                        operation_indices.append(seen[key])
                    operation_offsets.append(len(operation_indices))
                row_offsets.append(len(partners))
            packed.append(dict(row_offsets=row_offsets, partners=partners,
                               image_offsets=operation_offsets, images=operation_indices))
        return dict(codec=SHELL_CODEC, atom_count=count, operators=operators, shells=packed)


def decoded_shells(record, count):
    """Validate each index and yield the legacy per-atom rows, including empty rows."""
    _need(type(record) is dict and set(record) == {'codec', 'atom_count', 'operators', 'shells'}
          and record['codec'] == SHELL_CODEC and type(record['atom_count']) is int
          and record['atom_count'] == count and 1 <= count <= legacy.MAX_ATOMS,
          'Malformed compact shell header')
    operators, shells = record['operators'], record['shells']
    _need(type(operators) is list and len(operators) <= MAX_OPERATORS
          and type(shells) is list and 1 <= len(shells) <= MAX_SHELLS, 'Invalid compact shell collections')
    decoded, seen = [], set()
    for operator in operators:
        _need(type(operator) is list and len(operator) == 14, 'Invalid compact rational operator')
        for value in operator[:12]:
            legacy._integer(value)
        for value in operator[12:]:
            legacy._integer(value, minimum=1)
        key = tuple(operator)
        _need(key not in seen, 'Duplicate compact operator')
        seen.add(key)
        decoded.append(dict(rotation=[operator[:9], operator[12]], translation=[operator[9:12], operator[13]]))
    next_operator = edge_total = image_total = 0
    for shell in shells:
        _need(type(shell) is dict and set(shell) == {'row_offsets', 'partners', 'image_offsets', 'images'}
              and all(type(v) is list for v in shell.values()), 'Invalid compact shell fields')
        rows, partners, offsets, images = (shell[k] for k in ('row_offsets', 'partners', 'image_offsets', 'images'))
        edge_total += len(partners)
        image_total += len(images)
        _need(edge_total <= MAX_PARTNERS and image_total <= MAX_OCCURRENCES, 'Compact shell allowance exceeded')
        _offsets(rows, count, len(partners))
        _offsets(offsets, len(partners), len(images))
        for index in images:
            legacy._integer(index, minimum=0, maximum=len(operators)-1)
            _need(index <= next_operator, 'Compact operator first-use order differs')
            if index == next_operator:
                next_operator += 1
        for i in range(count):
            row = []
            last = -1
            for k in range(rows[i], rows[i+1]):
                p = legacy._integer(partners[k], minimum=last+1, maximum=count-1)
                row.append([p, [decoded[index] for index in images[offsets[k]:offsets[k+1]]]])
                last = p
            yield row
    _need(next_operator == len(operators), 'Unused compact operator')


def _offsets(offsets, span, items):
    _need(len(offsets) == span+1 and offsets[0] == 0 and offsets[-1] == items,
          'Compact shell offsets do not cover their inventory')
    last = 0
    for value in offsets:
        last = legacy._integer(value, minimum=last, maximum=items)


def snapshot_live_nonbonded_policy(geo, *, flags, normalization,
        compute_gradients=False, disable_asu_cache=False, gradients=None,
        custom_nonbonded_function=None, external_energy_function=None, extension_objects=()):
    """Observe a complete compact baseline without evaluating native forces."""
    try:
        return _snapshot(geo, flags=flags, normalization=normalization,
                         compute_gradients=compute_gradients, disable_asu_cache=disable_asu_cache,
                         gradients=gradients, custom_nonbonded_function=custom_nonbonded_function,
                         external_energy_function=external_energy_function, extension_objects=extension_objects)
    except (AttributeError, TypeError, OverflowError, IndexError) as exc:
        raise ValueError('Incomplete or malformed live compact nonbonded policy') from exc


def _snapshot(geo, *, flags, normalization, compute_gradients, disable_asu_cache,
              gradients, custom_nonbonded_function, external_energy_function, extension_objects):
    reader = CompactReader(legacy._native_types())
    reader.exact(geo, 'manager')
    reader.exact(flags, 'flags')
    _need(gradients is None and custom_nonbonded_function is None and external_energy_function is None
          and geo.external_energy_function is None and type(extension_objects) in (tuple, list)
          and not extension_objects, 'Unsupported custom live nonbonded evaluation settings')
    _need(not any(name in vars(geo) for name in ('pair_proxies', 'energies_sites')),
          'Overridden native manager evaluation is unsupported')
    fixed = reader.fixed_inputs(geo)
    fixed['invocation'] = dict(flags={name: legacy._boolean(getattr(flags, name)) for name in legacy.FLAG_FIELDS},
        normalization=legacy._boolean(normalization), compute_gradients=legacy._boolean(compute_gradients),
        disable_asu_cache=legacy._boolean(disable_asu_cache), gradients=None,
        custom_nonbonded_function=None, external_energy_function=None, extension_objects=[])
    record = dict(schema_version=2, policy_id=POLICY_ID, native_profile_id=legacy.PROFILE_ID,
                  policy=fixed, policy_sha256=sha256(legacy._encoded(fixed)).hexdigest(),
                  cache_observations=legacy._cache_observations(geo))
    legacy._json_bytes(record)
    return record


def _validated_shell_rows(record):
    # Consume the complete generator at admission; a partial decode does not
    # validate trailing operators or the last shell's inventory.
    legacy._encoded(record)
    fields = {'schema_version', 'policy_id', 'native_profile_id', 'policy', 'policy_sha256', 'cache_observations'}
    _need(type(record) is dict and set(record) == fields and type(record['schema_version']) is int
          and record['schema_version'] == 2 and record['policy_id'] == POLICY_ID
          and record['native_profile_id'] == legacy.PROFILE_ID, 'Unsupported compact snapshot')
    fixed, cache = record['policy'], record['cache_observations']
    _need(type(fixed) is dict and sha256(legacy._json_bytes(fixed)).hexdigest() == record['policy_sha256'],
          'Changed compact snapshot policy digest')
    _need(type(cache) is dict and set(cache) == set(legacy.CACHE_FIELDS), 'Invalid native cache observations')
    legacy._number(cache['adjusted_nonbonded_distance_cutoff'])
    legacy._number(cache['effective_nonbonded_buffer'])
    legacy._integer(cache['n_updates_pair_proxies'], minimum=0)
    legacy._boolean(cache['nonbonded_distance_cutoff_was_determined_automatically'])
    _need(set(fixed) == {'parameters', 'assignments', 'function', 'shells', 'symmetry', 'search', 'invocation'},
          'Invalid compact snapshot fields')
    assignments = fixed['assignments']
    _need(type(assignments) is dict and type(assignments.get('nonbonded_types')) is list,
          'Invalid compact snapshot atom assignments')
    return decoded_shells(fixed['shells'], len(assignments['nonbonded_types']))


def require_live_nonbonded_policy(geo, expected, **options):
    """Validate the expected encoding and require the complete actual live inputs."""
    for _ in _validated_shell_rows(expected):
        pass
    current = snapshot_live_nonbonded_policy(geo, **options)
    _need(current['policy'] == expected['policy'] and current['policy_sha256'] == expected['policy_sha256'],
          'Live compact nonbonded policy changed')
    return current
