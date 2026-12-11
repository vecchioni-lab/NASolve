"""A compact snapshot is an explicit counted worker, with immutable older payloads."""

from copy import deepcopy
from hashlib import sha256
import json

import pytest

from nasolve import cif_live_nonbonded_compact_policy as compact
from nasolve import refinement_counted as counted
from nasolve import refinement_parallelity as execution
from tests.test_cif_live_nonbonded_policy import case
from tests.test_refinement_counted import observed_case


# Independently captured from 94625036 before changing any counted helpers.
_HISTORICAL_PAYLOADS = {
    "round-local-counted-execution-v5": "41f94489be909338bc5f393ba62379595e16d66df5100ee16489a2f7cf033ccf",
    "round-local-counted-execution-v6": "d136bd407dc655c03b95892918df2bb17a5685470bfacda775868deca8d0b7fe",
    "round-local-counted-execution-v7": "be26e75096c8a15f37dbad03e64cdfec31a61c50c23c4c76c039d2514a4e2346",
    "round-local-counted-execution-v8": "52927dc4a5d2ca2e7cd1535ea34d17a92e3cf5662c16c602dd07c7345bdb6566",
}


@pytest.mark.parametrize("policy,expected", _HISTORICAL_PAYLOADS.items())
def test_historical_counted_worker_bytes_keep_their_digests(policy, expected):
    payload = execution._code(policy)
    assert counted._digest({name: sha256(raw).hexdigest() for name, raw in payload.items()}) == expected
    assert not any(name.endswith("cif_live_nonbonded_compact_policy.py") for name in payload)


def attach_compact_fixture(run, reference, root, prepared, case):
    _, model, options = case
    request = execution.read_execution_request(run, reference, checkpoint="refine-001")
    prepared["frozen_policy"] = compact.snapshot_live_nonbonded_policy(model, **options)
    observation = prepared["native_observation"]
    observation["policy_owner_sha256"] = request["code"][
        "code/_nasolve_refinement/cif_live_nonbonded_compact_policy.py"
    ]["sha256"]
    observation["context"]["native_exclusion_policy_sha256"] = prepared["frozen_policy"]["policy_sha256"]
    return request


def write_preparation(root, prepared):
    (root / "preflight/preparation-work/prepared.json").write_text(json.dumps(prepared))
    path = root / "preflight/counted.json"
    observed = json.loads(path.read_text())
    observed["prepared_sha256"] = counted._digest(prepared)
    path.write_text(json.dumps(observed))


def test_compact_preflight_seals_and_reads_after_original_run_moved(tmp_path, case, monkeypatch):
    run, reference, root, prepared = observed_case(tmp_path, policy=execution.V15_POLICY_ID)
    request = attach_compact_fixture(run, reference, root, prepared, case)
    write_preparation(root, prepared)
    admission = counted.seal_admission(run, reference, checkpoint="refine-001", preflight_returncode=0)
    assert admission["anchor"] == "run"
    assert request["policy_id"] == execution.V15_POLICY_ID and len(request["code"]) == 26
    assert counted.control_iteration_cap(counted.COMPACT_CONTROL_PROTOCOL) == 100
    renamed = run.rename(tmp_path / "relocated")
    assert not run.exists()
    def unexpected_process(*args, **kwargs):
        raise AssertionError("The cold saved reader must not launch a process")
    monkeypatch.setattr("subprocess.Popen", unexpected_process)
    reread = counted.read_admission(renamed, reference, admission, checkpoint="refine-001")
    assert reread["prepared_sha256"] == counted._digest(prepared) and reread["scope"]["iterations"] == 100


@pytest.mark.parametrize("defect", ["legacy", "owner", "context", "shell"])
def test_wrong_or_corrupt_nonbonded_policy_stops_admission(tmp_path, case, defect):
    run, reference, root, prepared = observed_case(tmp_path, policy=execution.V15_POLICY_ID)
    request = attach_compact_fixture(run, reference, root, prepared, case)
    if defect == "legacy":
        prepared["frozen_policy"]["policy_id"] = "cif-live-nonbonded-policy-v1"
    elif defect == "owner":
        prepared["native_observation"]["policy_owner_sha256"] = "a" * 64
    elif defect == "context":
        prepared["native_observation"]["context"]["native_exclusion_policy_sha256"] = "a" * 64
    else:
        record = prepared["frozen_policy"]
        record["policy"]["shells"]["shells"][0]["image_offsets"].pop()
        record["policy_sha256"] = counted._digest(record["policy"])
    write_preparation(root, prepared)
    with pytest.raises(ValueError, match="nonbonded snapshot|Compact shell offsets"):
        counted.seal_admission(run, reference, checkpoint="refine-001", preflight_returncode=0)
    assert not (root / "admission.json").exists()
    assert (root / "preflight/preparation-work/prepared.json").is_file()
    assert execution.read_execution_request(run, reference, checkpoint="refine-001") == request


def test_compact_model_never_relabels_an_earlier_counted_request(tmp_path, case):
    run, reference, root, prepared = observed_case(tmp_path, policy=execution.V15_POLICY_ID)
    request = attach_compact_fixture(run, reference, root, prepared, case)
    old_request = deepcopy(request)
    old_request["policy_id"] = execution.V8_POLICY_ID
    with pytest.raises(ValueError, match="differs from the requested worker policy"):
        counted._prepared(prepared, counted._digest(prepared), old_request)
    with pytest.raises(ValueError, match="longer-control scope"):
        counted._require_policy_continuation(request, execution.V8_POLICY_ID)
