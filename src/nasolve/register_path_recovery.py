"""Bounded, chemistry-only recovery of a replayed terminal-path seed."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path
import shutil
import subprocess

from .campaign_process import CampaignProcessError, run_owned_command
from .cif_phosphate_restraints import _PATHS
from .model_assessment import file_sha256
from .register_path_seed import build_path_seed
from .register_recovery import HOLD, PASS, UNTESTED, _save
from .register_triage import _verified_file
from .topostitch_inspect import _unique_object


def _load(path):
    record = json.loads(path.read_bytes(), object_pairs_hook=_unique_object)
    if not isinstance(record, dict):
        raise ValueError(f"Expected a JSON object in {path.name}")
    return record


def selections(changed, keys):
    """Freeze both masks in target numbering; clip neighbours to actual atom keys."""
    first, zone = set(), set()
    for a, b in changed:
        first.add((*a, "O3'"))
        first.update((*b, name) for name in ("P", "OP1", "OP2", "O5'"))
        for strand, pos in (a, b):
            zone.update((strand, i) for i in range(pos - 1, pos + 2))
    if not first or not first.issubset(keys):
        raise ValueError("A changed join needs both oxygens and all three named phosphate atoms")
    second = {key for key in keys if key[:2] in zone and ("'" in key[2] or key[2] in {"P", "OP1", "OP2"})}
    return sorted(first), sorted(second)


def _prepare(path, out, release):
    from .register_recovery_geometry import molecule

    supplied = out / "input-path-seed.json"
    shutil.copyfile(path, supplied)
    seed = _load(supplied)
    if seed.get("schema") != "nasolve.terminal-path-seed/1":
        raise ValueError("Supply path-seed.json from nasolve-register-doctor path-seed")
    doctor = _verified_file(path.parent, seed["assessment"])
    _verified_file(path.parent, seed["written_model"])
    source = out / "source"
    build_path_seed(doctor, seed["candidate"]["id"], source)
    if _load(source / "path-seed.json") != seed:
        raise ValueError("Terminal-path evidence differs on replay; regenerate path-seed from its original assessment")
    seq = {}
    for row in seed["sites"]:
        chain, index = row["target_linear"]
        if index != len(seq.get(chain, "")) + 1:
            raise ValueError("Nonconsecutive target sites")
        seq[chain] = seq.get(chain, "") + row["target_base"]
    model = _verified_file(source, seed["written_model"])
    _, keys, _, _ = molecule(model, seq)
    joins = seed["written_joins"]
    changed = [j["target_edge"] for j in joins if not j["conserved"]]
    masks = selections(changed, keys)
    return {"schema": "nasolve.terminal-path-recovery-request/1",
            "input_path_seed": {"path": supplied.name, "sha256": file_sha256(supplied)},
            "source": {"path": "source/path-seed.json", "sha256": file_sha256(source / "path-seed.json")},
            "seed": {"path": model.relative_to(out).as_posix(), "sha256": file_sha256(model)},
            "sites": seq, "joins": [j["target_edge"] for j in joins], "changed": changed,
            "crossovers": [j["target_edge"] for j in joins if j["crossover"]],
            "named_order": [{"edge": j["target_edge"], "sign": j["named_order"]} for j in joins],
            "forces": [], "pair_conflicts": seed["noncomplementary_target_pairs"],
            "selections": masks, "conditional_sugar_release": release, "iteration_limits": [300, 400]}


def geometry_holds(evidence):
    holds = []
    for kind in ("bond", "angle"):
        row = evidence["covalent"][kind]
        if row["rows"] <= 0 or len(row["outliers"]) != row["abs_z_gt4"]:
            raise ValueError(f"Incomplete native {kind} readback")
        if row["outliers"]:
            holds.append(f"Native {kind} residual above 4 sigma")
    geometry = evidence["physical_geometry"]
    if geometry["phosphate_issues"] or geometry["sugar_issues"]:
        holds.append("Phosphate enclosure, named order or sugar stereochemistry")
    if evidence["internal_nonbonded_below_2_2_A"] or evidence["directed_image_contacts_below_2_2_A"]:
        holds.append("Nonbonded contact below 2.2 Å")
    if evidence["pair_conflicts"]:
        holds.append("Noncomplementary pairs in the supplied design")
    return holds


def _receive(out, request_sha, job):
    record = _load(out / "native-return.json")
    if record["request_sha256"] != request_sha or not record.get("runtime"):
        raise ValueError("Missing native request binding or runtime")
    stages = record["stages"]
    if not isinstance(stages, list) or len(stages) not in (1, 2):
        raise ValueError("Missing native stage evidence")
    previous = None
    for stage, ref in enumerate(stages, 1):
        evidence = _load(_verified_file(out, ref))
        model = evidence["written_model"]
        _verified_file(out, model)
        _verified_file(out, evidence["geometry_phil"])
        admission = _load(_verified_file(out, evidence["admission"]))
        if (admission["request_sha256"] != request_sha or admission["seed"] != job["seed"]
                or admission["seed_graph"] != evidence["seed_graph"]
                or admission["movers"] != job["selections"][stage - 1]
                or admission["geometry_phil"] != evidence["geometry_phil"]
                or admission["held_atoms"] != evidence["held_atoms"] or evidence["held_atoms"] <= 0):
            raise ValueError("Missing or inconsistent pre-minimization admission")
        for key in ("seed_graph", "written_graph"):
            graph = evidence[key]
            count = len(job["joins"])
            expected = tuple(count * len(_PATHS[k]) for k in ("bond_simple", "angle", "dihedral"))
            if ((graph["links"], graph["link_angles"], graph["link_torsions"]) != expected
                    or graph["crossovers"] != job["crossovers"] or graph["matched_edits"]):
                raise ValueError("Incomplete native covalent graph or unexpected edited restraints")
        if (evidence["pair_conflicts"] != job["pair_conflicts"] or evidence["holds"] != geometry_holds(evidence)
                or (len(evidence["physical_geometry"]["joins"]) != count and not evidence["holds"])):
            raise ValueError("Incomplete or inconsistent written geometry disposition")
        if (model["path"] != f"stage-{stage}/returned.cif" or evidence["stage"] != stage
                or evidence["request_sha256"] != request_sha or evidence["seed"] != job["seed"]
                or evidence["movers"] != job["selections"][stage - 1]
                or evidence["held_max_A"] != 0 or not evidence["fresh_graph_verified"]):
            raise ValueError("Stage evidence differs from the declared seed, mask or written endpoint")
        if stage == 2 and not (previous["attachment_outliers"] and job["conditional_sugar_release"]):
            raise ValueError("Unrequested local sugar release")
        previous = evidence
    if len(stages) == 1 and previous["attachment_outliers"] and job["conditional_sugar_release"]:
        raise ValueError("Missing conditional local-sugar stage")
    return {"status": HOLD if previous["holds"] else PASS, "written_model": previous["written_model"],
            "reason": ", ".join(previous["holds"]) or "Written geometry passed the declared checks",
            "native_return": {"path": "native-return.json", "sha256": file_sha256(out / "native-return.json")}}


def recover_path(seed, *, phenix_python, out, release_local_sugars=False, timeout=360):
    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError("Require a positive finite native deadline in seconds")
    path, out = Path(seed).resolve(), Path(out).resolve()
    if path.is_dir():
        path = path / "path-seed.json"
    out.mkdir(parents=True, exist_ok=False)
    result = {"schema": "nasolve.terminal-path-recovery/1", "status": UNTESTED, "stage": "intake",
              "adopted": False, "experimental_observations_used": False, "written_model": None}
    _save(out / "recovery.json", result)
    try:
        job = _prepare(path, out, release_local_sugars)
        worker = Path(__file__).with_name("register_path_recovery_native.py")
        binary = shutil.which(str(phenix_python))
        if not binary:
            raise ValueError("Declared phenix.python executable is unavailable")
        job.update(worker_sha256=file_sha256(worker), dispatcher_sha256=file_sha256(Path(binary)), timeout_s=timeout)
        _save(out / "request.json", job)
        digest = file_sha256(out / "request.json")
        result.update(stage="native", request_sha256=digest)
        _save(out / "recovery.json", result)
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1",
                   VECLIB_MAXIMUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        code = run_owned_command([os.path.abspath(binary), "-B", str(worker), str(out), digest],
                                 log_path=out / "native.log", cwd=out, environment=env, timeout_seconds=timeout,
                                 on_process=lambda info: _save(out / "process.json", info))
        result.update(exit_code=code, owned_group_stopped=True)
        if code:
            raise ValueError(f"Native worker exited {code}; see native.log")
        if file_sha256(out / "request.json") != digest:
            raise ValueError("Recovery request changed during execution")
        for key in ("input_path_seed", "source", "seed"):
            _verified_file(out, job[key])
        result.update(_receive(out, digest, _load(out / "request.json")), stage="written_geometry")
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        result.update(status="TIMED_OUT" if isinstance(exc, subprocess.TimeoutExpired) else "INTERRUPTED",
                      reason="Native deadline reached" if isinstance(exc, subprocess.TimeoutExpired) else "Interrupted",
                      owned_group_stopped=getattr(exc, "stopped_verified", False))
    except (RuntimeError, OSError, KeyError, IndexError, ImportError, ValueError, TypeError) as exc:
        result["reason"] = str(exc)
        if isinstance(exc, CampaignProcessError):
            result["owned_group_stopped"] = exc.stopped_verified
    _save(out / "recovery.json", result)
    return result
