"""The new shell representation preserves the complete native exclusion graph."""

from copy import deepcopy
import hashlib
import json

import pytest

from tests.test_cif_live_nonbonded_policy import Map, Operation, Shell, case


def test_compact_snapshot_retains_empty_rows_order_and_exact_operators(case):
    from nasolve import cif_live_nonbonded_compact_policy as compact

    legacy, geometry, options = case
    repeated = Operation((2, -1, 0), 3)
    geometry.shell_sym_tables[0][0] = Map({2: [repeated, repeated], 1: []})
    legacy_record = legacy.snapshot_live_nonbonded_policy(geometry, **options)
    compact_record = compact.snapshot_live_nonbonded_policy(geometry, **options)
    packed = compact_record["policy"]["shells"]
    assert list(compact.decoded_shells(packed, 3)) == [
        row for shell in legacy_record["policy"]["shells"] for row in shell
    ]
    assert {key: value for key, value in compact_record["policy"].items() if key != "shells"} == {
        key: value for key, value in legacy_record["policy"].items() if key != "shells"
    }
    assert compact.require_live_nonbonded_policy(
        geometry, json.loads(json.dumps(compact_record)), **options
    ) == compact_record
    with pytest.raises(ValueError, match="Invalid live nonbonded policy baseline"):
        legacy.require_live_nonbonded_policy(geometry, compact_record, **options)
    with pytest.raises(ValueError, match="Unsupported compact snapshot"):
        compact.require_live_nonbonded_policy(geometry, legacy_record, **options)


def test_compact_snapshot_can_receive_large_exact_shells(case):
    from nasolve import cif_live_nonbonded_compact_policy as compact

    legacy, geometry, options = case
    image = Operation((-2, 3, 0), 3)
    # Legacy counts both the operation collection and each occurrence.
    geometry.shell_sym_tables = [Shell([Map({1: [image] * 60_000}), Map(), Map()])]
    with pytest.raises(ValueError, match="Native (policy item|symmetry operation) bound"):
        legacy.snapshot_live_nonbonded_policy(geometry, **options)
    record = compact.snapshot_live_nonbonded_policy(geometry, **options)
    assert len(record["policy"]["shells"]["operators"]) == 1
    assert len(record["policy"]["shells"]["shells"][0]["images"]) == 60_000
    assert len(list(compact.decoded_shells(record["policy"]["shells"], 3))[0][0][1]) == 60_000


@pytest.mark.parametrize(
    "alter,message",
    [
        (lambda rows, ops: rows["row_offsets"].pop(), "offsets do not cover"),
        (lambda rows, ops: rows["image_offsets"].__setitem__(-1, 0), "offsets do not cover"),
        (lambda rows, ops: rows["images"].__setitem__(0, len(ops)), "integer/index"),
        (lambda rows, ops: ops[0].__setitem__(-1, 0), "integer/index"),
        (lambda rows, ops: ops.append(ops[0]), "Duplicate compact operator"),
        (lambda rows, ops: ops.append(ops[0][:9] + [21, 0, 0, 1, 1]), "Unused compact operator"),
    ],
)
def test_rehashed_malformed_shells_refuse(case, alter, message):
    from nasolve import cif_live_nonbonded_compact_policy as compact

    legacy, geometry, options = case
    record = compact.snapshot_live_nonbonded_policy(geometry, **options)
    changed = deepcopy(record)
    shells = changed["policy"]["shells"]
    alter(shells["shells"][0], shells["operators"])
    changed["policy_sha256"] = hashlib.sha256(legacy._encoded(changed["policy"])).hexdigest()
    with pytest.raises(ValueError, match=message):
        compact.require_live_nonbonded_policy(geometry, changed, **options)


def test_rehashed_valid_operator_change_does_not_match_live_geometry(case):
    from nasolve import cif_live_nonbonded_compact_policy as compact

    legacy, geometry, options = case
    frozen = compact.snapshot_live_nonbonded_policy(geometry, **options)
    frozen["policy"]["shells"]["operators"][0][9] += 1
    frozen["policy_sha256"] = hashlib.sha256(legacy._encoded(frozen["policy"])).hexdigest()
    with pytest.raises(ValueError, match="Live compact nonbonded policy changed"):
        compact.require_live_nonbonded_policy(geometry, frozen, **options)


def test_compact_occurrence_limit_still_refuses(case, monkeypatch):
    from nasolve import cif_live_nonbonded_compact_policy as compact

    _, geometry, options = case
    base = compact.snapshot_live_nonbonded_policy(geometry, **options)
    monkeypatch.setattr(compact, "MAX_OCCURRENCES", 0)
    with pytest.raises(ValueError, match="image allowance exceeded"):
        compact.snapshot_live_nonbonded_policy(geometry, **options)
    with pytest.raises(ValueError, match="Compact shell allowance exceeded"):
        compact.require_live_nonbonded_policy(geometry, base, **options)
