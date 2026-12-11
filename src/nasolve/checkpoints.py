"""Immutable, user-visible refinement checkpoints.

The checkpoint registry is deliberately independent of Phenix.  It records the
model lineage and the frozen crystallographic inputs needed to reproduce or
branch a refinement, including work performed manually outside NASolve.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Mapping

from .phosphate import PhosphateError
from .ligand_profiles import checkpoint_phosphorothioates, validate_model_phosphate_policy
from .run_context import DATASET_ANCHOR, artifact_reference, resolve_artifact_path


class CheckpointError(RuntimeError):
    """Raised when checkpoint provenance cannot be established safely."""


@dataclass(frozen=True)
class CheckpointRecord:
    checkpoint_id: str
    parent: str | None
    status: str
    model: Path | None
    usable: bool
    recipe: str
    label: str | None
    metrics: dict[str, float | None]


SCHEMA_VERSION = 2
READABLE_SCHEMA_VERSIONS = {1, SCHEMA_VERSION, 3, 4, 5}
AUTOMATIC_STATUSES = {"READY", "SUCCESS", "USER_APPROVED"}
REUSABLE_STATUSES = AUTOMATIC_STATUSES | {"REVIEW"}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_json(path: Path, payload: object) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    temporary.replace(path)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _required_file(value: object, description: str, run: Path) -> Path:
    if not isinstance(value, str) or not value:
        raise CheckpointError(f"Run report has no {description}")
    path = resolve_artifact_path(value, run)
    if path is None:
        raise CheckpointError(f"Required {description} is missing: {value}")
    return path


def _run_and_report(run_directory: Path) -> tuple[Path, dict[str, object]]:
    selected = run_directory.expanduser().resolve()
    report_path = selected if selected.name == "report.json" else selected / "report.json"
    run = report_path.parent
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CheckpointError(f"Could not read NASolve report {report_path}: {exc}") from exc
    if not isinstance(report, dict):
        raise CheckpointError(f"NASolve report is not a JSON object: {report_path}")
    if report.get("workflow") != "automr":
        raise CheckpointError("Checkpoints require a NASolve AutoMR run")
    postmr = report.get("postmr")
    if not isinstance(postmr, Mapping) or postmr.get("status") != "POSTMR_READY":
        raise CheckpointError("Checkpoints require a completed POSTMR_READY model")
    return run, report


def registry_path(run_directory: Path) -> Path:
    run = run_directory.expanduser().resolve()
    if run.name == "report.json":
        run = run.parent
    return run / "AutoRefine" / "checkpoints.json"


def _file_reference(
    path: Path, run: Path, *, sha256: str | None = None
) -> dict[str, object]:
    resolved = path.expanduser().resolve()
    if not resolved.is_file():
        raise CheckpointError(f"Checkpoint input is missing: {resolved}")
    return {
        **artifact_reference(resolved, run),
        "sha256": sha256 or _sha256(resolved),
        "size": resolved.stat().st_size,
    }


def _is_portable_reference(value: Mapping[str, object]) -> bool:
    return isinstance(value.get("anchor"), str) and (
        isinstance(value.get("relative_path"), str)
        or isinstance(value.get("absolute_path"), str)
    )


def _require_portable_checksum(value: Mapping[str, object], description: str) -> None:
    expected = value.get("sha256")
    if (
        not isinstance(expected, str)
        or re.fullmatch(r"[0-9a-fA-F]{64}", expected) is None
    ):
        raise CheckpointError(f"Checkpoint {description} has a malformed checksum")


def _legacy_provenance(value: object) -> dict[str, object] | None:
    if isinstance(value, str):
        return {"provenance_path": value, "available": False}
    if not isinstance(value, Mapping):
        return None
    migrated = dict(value)
    legacy_path = migrated.pop("path", None)
    if isinstance(legacy_path, str):
        migrated.setdefault("provenance_path", legacy_path)
    migrated["available"] = False
    return migrated


def _ref_path(
    value: object,
    description: str,
    run: Path | None,
    *,
    required: bool = True,
    verify_checksum: bool = True,
) -> Path | None:
    path_value = (
        value.get("relative_path", value.get("absolute_path", value.get("path")))
        if isinstance(value, Mapping)
        else None
    )
    if not isinstance(path_value, str):
        if required:
            raise CheckpointError(f"Checkpoint has no {description}")
        return None
    portable = isinstance(value, Mapping) and _is_portable_reference(value)
    expected = value.get("sha256") if isinstance(value, Mapping) else None
    if portable:
        assert isinstance(value, Mapping)
        _require_portable_checksum(value, description)
    if run is not None:
        path = resolve_artifact_path(value, run, verify_checksum=False)
    elif isinstance(value, Mapping) and isinstance(value.get("anchor"), str):
        path = None
    else:
        path = Path(path_value).expanduser().resolve()
    if path is None or not path.is_file():
        if required:
            raise CheckpointError(f"Checkpoint {description} is missing: {path_value}")
        return None
    if (
        verify_checksum
        and isinstance(expected, str)
        and _sha256(path) != expected.casefold()
    ):
        raise CheckpointError(
            f"Checkpoint {description} changed after it was frozen: {path}"
        )
    return path


def _initial_restraints(postmr: Mapping[str, object], run: Path) -> list[Path]:
    if "refinement_restraints" in postmr:
        references = postmr["refinement_restraints"]
        if not isinstance(references, list) or not references:
            raise CheckpointError("Malformed frozen refinement restraint list")
        return [_ref_path(ref, "PostMR restraint", run) for ref in references]
    values = postmr.get("restraints")
    reported = (
        [value for value in values if isinstance(value, str)]
        if isinstance(values, list)
        else []
    )
    non_cif_values = [
        value for value in reported if not value.casefold().endswith(".cif")
    ]
    cif_values = [value for value in reported if value.casefold().endswith(".cif")]
    retained: list[Path] = []
    for value in non_cif_values:
        resolved = resolve_artifact_path(value, run)
        if resolved is None:
            raise CheckpointError(f"PostMR restraint input is missing: {value}")
        retained.append(resolved)
    readyset = postmr.get("readyset")
    generated = readyset.get("generated_ligand_cif") if isinstance(readyset, Mapping) else None
    generated_path = resolve_artifact_path(generated, run)
    # ReadySet's combined ligand dictionary supersedes the individual input CIFs.
    if generated_path is not None:
        retained.append(generated_path)
    else:
        for value in cif_values:
            resolved = resolve_artifact_path(value, run)
            if resolved is None:
                raise CheckpointError(f"PostMR restraint input is missing: {value}")
            retained.append(resolved)
    return list(dict.fromkeys(retained))


def _phase_reference(report: Mapping[str, object], run: Path) -> dict[str, object] | None:
    autosol = report.get("autosol")
    if not isinstance(autosol, Mapping) or autosol.get("use_for_refinement") is not True:
        return None
    from .autosol_reference import validate_result_reference
    try:
        validate_result_reference(run, report)
    except (OSError, ValueError, RuntimeError) as exc:
        raise CheckpointError(str(exc)) from exc
    outputs = autosol.get("outputs")
    if not isinstance(outputs, Mapping):
        raise CheckpointError("Approved AutoSol result has no output references")
    path = _required_file(outputs.get("refinement_data"), "AutoSol refinement data", run)
    actual_sha256 = _sha256(path)
    expected = outputs.get("refinement_data_sha256")
    if expected is not None and (
        not isinstance(expected, str)
        or re.fullmatch(r"[0-9a-fA-F]{64}", expected) is None
    ):
        raise CheckpointError("Approved AutoSol refinement-data checksum is malformed")
    if isinstance(expected, str) and actual_sha256 != expected.casefold():
        raise CheckpointError(
            "Approved AutoSol refinement data failed checksum validation"
        )
    labels = outputs.get("refinement_data_phase_labels")
    return {
        **_file_reference(path, run, sha256=actual_sha256),
        "labels": list(labels) if isinstance(labels, list) else [],
        "source": "validated-autosol",
    }


def _declared_dataset_relative_path(value: object, original_dataset: object) -> str | None:
    """Read a recorded absolute path relative to its recorded dataset, using the producer's path syntax."""
    if not isinstance(value, str) or not isinstance(original_dataset, str):
        return None
    flavor = PureWindowsPath if PureWindowsPath(original_dataset).is_absolute() else PurePosixPath
    file, root = flavor(value), flavor(original_dataset)
    if not root.is_absolute() or not file.is_absolute() or '..' in root.parts or '..' in file.parts:
        return None
    try:
        return file.relative_to(root).as_posix()
    except ValueError:
        return None


def _required_observations(report: Mapping[str, object], run: Path) -> Path:
    """Resolve pinned observations from the checked receipt or the dataset declared at MR."""
    inputs = report.get("inputs")
    if not isinstance(inputs, Mapping):
        raise CheckpointError("Run report has no frozen AutoMR inputs")
    postmr = report.get("postmr")
    if isinstance(postmr, Mapping) and "checked_preparation" in postmr:
        meta = postmr["checked_preparation"]
        reference = meta.get("observations") if isinstance(meta, Mapping) else None
        if not isinstance(reference, Mapping) or reference.get("anchor") not in ("run", "dataset", "repository"):
            raise CheckpointError("Checked preparation requires declared observation anchors")
        expected = inputs.get("reflections_sha256")
        actual = reference.get("sha256")
        if not isinstance(expected,str) or not isinstance(actual,str) or expected.casefold() != actual.casefold():
            raise CheckpointError("Checked observation reference differs from frozen input checksum")
        path = _ref_path(reference, "authoritative reflections", run, verify_checksum=False)
        assert path is not None
        return path
    expected = inputs.get("reflections_sha256")
    if expected is not None:
        relative = _declared_dataset_relative_path(inputs.get("reflections"), report.get("dataset"))
        if relative is not None:
            reference = {"anchor": DATASET_ANCHOR, "relative_path": relative, "sha256": expected}
            _require_portable_checksum(reference, "authoritative reflections")
            path = resolve_artifact_path(reference, run)
            if path is None:
                raise CheckpointError(f"Declared dataset reflections are missing or differ from their frozen checksum: {relative}")
            return path
    return _required_file(inputs.get("reflections"), "authoritative reflections", run)


def _root_payload(report: Mapping[str, object], run: Path) -> dict[str, object]:
    postmr = report["postmr"]
    assert isinstance(postmr, Mapping)
    inputs = report.get("inputs")
    if not isinstance(inputs, Mapping):
        raise CheckpointError("Run report has no frozen AutoMR inputs")
    model = _required_file(postmr.get("prepared_model"), "PostMR prepared model", run)
    try:
        model_audit = validate_model_phosphate_policy(model, report, run=run)
    except PhosphateError as exc:
        raise CheckpointError(str(exc)) from exc
    model_sha256 = _sha256(model)
    if model_sha256 != model_audit["input_sha256"]:
        raise CheckpointError("PostMR coordinates changed during phosphate validation")
    expected_model_sha256 = postmr.get("prepared_sha256")
    if expected_model_sha256 is not None and not isinstance(
        expected_model_sha256, str
    ):
        raise CheckpointError("PostMR prepared-model checksum is malformed")
    model_verified = isinstance(expected_model_sha256, str)
    if (
        isinstance(expected_model_sha256, str)
        and model_sha256 != expected_model_sha256.casefold()
    ):
        raise CheckpointError(
            "Rebased PostMR prepared model does not match its frozen checksum"
        )
    reflections = _required_observations(report, run)
    reflections_sha256 = _sha256(reflections)
    expected_reflections_sha256 = inputs.get("reflections_sha256")
    if expected_reflections_sha256 is not None and not isinstance(
        expected_reflections_sha256, str
    ):
        raise CheckpointError("Authoritative reflections checksum is malformed")
    observations_verified = isinstance(expected_reflections_sha256, str)
    if (
        observations_verified
        and reflections_sha256 != expected_reflections_sha256.casefold()
    ):
        raise CheckpointError(
            "Rebased authoritative reflections do not match their frozen checksum"
        )
    restraint_refs = [
        _file_reference(path, run) for path in _initial_restraints(postmr, run)
    ]
    return {
        "id": "postmr",
        "parent": None,
        "kind": "postmr",
        "status": "REVIEW" if "checked_preparation" in postmr else "READY",
        "usable": True,
        "created_utc": str(postmr.get("created_utc") or _now()),
        "recipe": "PostMR/checked-preparation" if "checked_preparation" in postmr else "PostMR/ReadySet",
        "label": str(postmr["message"]) if "checked_preparation" in postmr else "ReadySet model",
        **({"checked_preparation": _file_reference(run / "PostMR/report.json", run)}
           if "checked_preparation" in postmr else {}),
        "model": _file_reference(model, run, sha256=model_sha256),
        "observations": _file_reference(
            reflections, run, sha256=reflections_sha256
        ),
        "phases": _phase_reference(report, run),
        "restraints": restraint_refs,
        "metrics": {},
        "compatibility": {
            "validated": True,
            "source": "CHECKED_PREPARATION" if "checked_preparation" in postmr else "POSTMR_READY",
            **({"review_required": True, "refinement_validation": "NOT_RUN"}
               if "checked_preparation" in postmr else {}),
            "model_checksum": (
                "verified" if model_verified else "legacy-unverified"
            ),
            "observations_checksum": (
                "verified" if observations_verified else "legacy-unverified"
            ),
        },
    }


def _validate_preparation(run, report, registry=None):
    from .cif_postmr_publication import validate_published_preparation
    try:
        return validate_published_preparation(run, report, registry)
    except (OSError, ValueError, RuntimeError) as exc:
        raise CheckpointError(str(exc)) from exc


def _read_registry_with_preparations(run_directory: Path):
    """Keep call-local preparation results from the same validated registry read."""
    run, report = _run_and_report(run_directory)
    path = registry_path(run)
    if path.is_file():
        try:
            registry = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise CheckpointError(f"Could not read checkpoint registry {path}: {exc}") from exc
        if not isinstance(registry, dict):
            raise CheckpointError(f"Checkpoint registry is not a JSON object: {path}")
        schema_version = registry.get("schema_version")
        if (
            type(schema_version) is not int
            or schema_version not in READABLE_SCHEMA_VERSIONS
        ):
            raise CheckpointError(f"Unsupported checkpoint schema in {path}")
        checkpoints = registry.get("checkpoints")
        if not isinstance(checkpoints, list) or not any(
            isinstance(item, Mapping) and item.get("id") == "postmr" for item in checkpoints
        ):
            raise CheckpointError("Checkpoint registry has no PostMR root")
        verified = _validate_preparation(run, report, registry)
        from .cif_model_context import validate_prepared_model_topology
        from .refinement_inputs import validate_checkpoint_refinement_inputs
        from .refinement_parallelity import validate_checkpoint_execution
        try:
            phosphorothioates = checkpoint_phosphorothioates(report, run)
            for item in checkpoints:
                if isinstance(item, dict):
                    validate_checkpoint_refinement_inputs(run, item)
                    validate_checkpoint_execution(run, item, registry)
                    if (phosphorothioates and item.get("usable") is True
                            and not (verified and item.get("kind") in {"postmr", "preparation"})):
                        # Published preparations were remeasured above. Imported and
                        # refined coordinates have their own bytes and phosphorus hand.
                        model = _ref_path(item.get("model"), "model", run)
                        validate_prepared_model_topology(model, report["postmr"]["checked_model_topology"],
                                                         phosphorothioates=phosphorothioates)
        except (OSError, ValueError, RuntimeError) as exc:
            raise CheckpointError(str(exc)) from exc
        return run, registry, verified
    registry = {
        "schema_version": SCHEMA_VERSION,
        "run_directory": ".",
        "created_utc": _now(),
        "updated_utc": _now(),
        "current": "postmr",
        "bookmarks": {},
        "checkpoints": [_root_payload(report, run)],
    }
    verified = _validate_preparation(run, report, registry)
    return run, registry, verified


def read_registry(run_directory: Path) -> tuple[Path, dict[str, object]]:
    """Read a registry or derive its validated PostMR root without writing files."""
    run, registry, _ = _read_registry_with_preparations(run_directory)
    return run, registry


def initialize_registry(run_directory: Path) -> tuple[Path, dict[str, object]]:
    """Persist the root PostMR checkpoint when a modifying operation needs it."""
    run, registry, _ = _initialize_registry_with_preparations(run_directory)
    return run, registry


def _initialize_registry_with_preparations(run_directory):
    run, registry, verified = _read_registry_with_preparations(run_directory)
    path = registry_path(run)
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        _write_json(path, registry)
    return run, registry, verified


def save_registry(run: Path, registry: dict[str, object]) -> Path:
    checked = registry.get("schema_version") in {3, 4, 5} or any("checked_preparation" in i for i in _items(registry))
    registry["schema_version"] = (registry["schema_version"] if registry.get("schema_version") in {4, 5} else 3) if checked else SCHEMA_VERSION
    registry["run_directory"] = "."
    for item in _items(registry):
        for key in ("model", "observations", "phases"):
            value = item.get(key)
            if not isinstance(value, dict):
                continue
            if _is_portable_reference(value):
                _require_portable_checksum(value, key)
                continue
            path = _ref_path(value, key, run, required=False)
            if path is not None:
                portable = artifact_reference(path, run)
                if portable.get("anchor") != "absolute":
                    legacy_path = value.pop("path", None)
                    if isinstance(legacy_path, str):
                        value.setdefault("provenance_path", legacy_path)
                    value.update(portable)
                    continue
            provenance = _legacy_provenance(value)
            if provenance is not None:
                item[key] = provenance
        restraints = item.get("restraints")
        if isinstance(restraints, list):
            for value in restraints:
                if not isinstance(value, dict):
                    continue
                if _is_portable_reference(value):
                    _require_portable_checksum(value, "restraint")
                    continue
                path = _ref_path(value, "restraint", run, required=False)
                if path is not None:
                    portable = artifact_reference(path, run)
                    if portable.get("anchor") != "absolute":
                        legacy_path = value.pop("path", None)
                        if isinstance(legacy_path, str):
                            value.setdefault("provenance_path", legacy_path)
                        value.update(portable)
                        continue
                provenance = _legacy_provenance(value)
                if provenance is not None:
                    value.clear()
                    value.update(provenance)
        outputs = item.get("outputs")
        if isinstance(outputs, dict):
            for key, value in tuple(outputs.items()):
                if isinstance(value, Mapping) and _is_portable_reference(value):
                    _require_portable_checksum(value, f"output {key}")
                    continue
                path = resolve_artifact_path(value, run)
                if path is not None:
                    reference = _file_reference(path, run)
                    if reference.get("anchor") != "absolute":
                        outputs[key] = reference
                        continue
                provenance = _legacy_provenance(value)
                if provenance is not None:
                    outputs[key] = provenance
    registry["updated_utc"] = _now()
    path = registry_path(run)
    path.parent.mkdir(parents=True, exist_ok=True)
    if checked:
        from .campaign_records import read_record, write_record
        from .campaign_process import exclusive_lock
        from .campaigns import CampaignError
        from .cif_dictionary_sites import _read
        try:
            expected = registry.get("record_sha256")
            if not isinstance(expected, str) or not re.fullmatch("[0-9a-f]{64}", expected):
                raise CheckpointError("Checked registry save requires its original record checksum")
            # Validate parent traversal before opening the persistent lock inode.
            _read(path)
            with exclusive_lock(path.with_name("checkpoints.lock")):
                _read(path)
                saved = read_record(path)
                if saved["record_sha256"] != expected:
                    raise CheckpointError(
                        "Checkpoint registry changed since it was read; preserve completed "
                        "outputs, reread the registry and reconcile the pending edit"
                    )
                if saved.get("schema_version", 0) > registry["schema_version"]:
                    raise CheckpointError("Cannot downgrade a checked checkpoint registry")
                record = write_record(path, registry, replace=True)
            # Some callers intentionally save the same live object twice (for
            # example manual import followed by its bookmark). Advance that
            # object's identity only after the atomic save succeeds.
            registry["record_sha256"] = record["record_sha256"]
        except (OSError, ValueError, CampaignError) as exc:
            raise CheckpointError(str(exc)) from exc
    else:
        _write_json(path, registry)
    return path


def _items(registry: Mapping[str, object]) -> list[dict[str, object]]:
    values = registry.get("checkpoints")
    if not isinstance(values, list) or not all(isinstance(item, dict) for item in values):
        raise CheckpointError("Malformed checkpoint registry")
    return values  # type: ignore[return-value]


def resolve_checkpoint(
    registry: Mapping[str, object], checkpoint: str | None = None
) -> dict[str, object]:
    requested = checkpoint or registry.get("current")
    if not isinstance(requested, str) or not requested:
        raise CheckpointError("No current checkpoint is selected")
    bookmarks = registry.get("bookmarks")
    if isinstance(bookmarks, Mapping) and isinstance(bookmarks.get(requested), str):
        requested = bookmarks[requested]
    for item in _items(registry):
        if item.get("id") == requested:
            from .cif_postmr_publication import validate_preparation_lineage
            try:
                validate_preparation_lineage(registry, item)
            except ValueError as exc:
                raise CheckpointError(str(exc)) from exc
            return item
    raise CheckpointError(f"Unknown checkpoint or bookmark: {requested}")


def checkpoint_record(
    item: Mapping[str, object], run: Path | None = None
) -> CheckpointRecord:
    metrics = item.get("metrics")
    normalized_metrics = {
        str(key): float(value) if isinstance(value, (int, float)) else None
        for key, value in metrics.items()
    } if isinstance(metrics, Mapping) else {}
    return CheckpointRecord(
        checkpoint_id=str(item.get("id")),
        parent=str(item["parent"]) if isinstance(item.get("parent"), str) else None,
        status=str(item.get("status", "UNKNOWN")),
        model=_ref_path(item.get("model"), "model", run, required=False),
        usable=item.get("usable") is True,
        recipe=str(item.get("recipe", "unknown")),
        label=str(item["label"]) if isinstance(item.get("label"), str) else None,
        metrics=normalized_metrics,
    )


def list_checkpoints(run_directory: Path) -> tuple[list[CheckpointRecord], str, dict[str, str]]:
    run, registry = read_registry(run_directory)
    current = str(registry.get("current", "postmr"))
    bookmarks = registry.get("bookmarks")
    aliases = {
        str(name): str(target)
        for name, target in bookmarks.items()
        if isinstance(bookmarks, Mapping) and isinstance(name, str) and isinstance(target, str)
    } if isinstance(bookmarks, Mapping) else {}
    return [checkpoint_record(item, run) for item in _items(registry)], current, aliases


def next_checkpoint_id(registry: Mapping[str, object], prefix: str) -> str:
    expression = re.compile(rf"^{re.escape(prefix)}-(\d+)$")
    numbers = [
        int(match.group(1))
        for item in _items(registry)
        if isinstance(item.get("id"), str)
        and (match := expression.match(str(item["id"]))) is not None
    ]
    return f"{prefix}-{max(numbers, default=0) + 1:03d}"


def append_checkpoint(
    run: Path,
    registry: dict[str, object],
    payload: dict[str, object],
    *,
    select: bool = False,
) -> Path:
    checkpoint_id = payload.get("id")
    if not isinstance(checkpoint_id, str) or not checkpoint_id:
        raise CheckpointError("New checkpoint has no ID")
    if any(item.get("id") == checkpoint_id for item in _items(registry)):
        raise CheckpointError(f"Checkpoint already exists: {checkpoint_id}")
    payload.setdefault("created_utc", _now())
    _items(registry).append(payload)
    if select:
        registry["current"] = checkpoint_id
    return save_registry(run, registry)


def select_checkpoint(run_directory: Path, checkpoint: str) -> CheckpointRecord:
    run, registry = initialize_registry(run_directory)
    item = resolve_checkpoint(registry, checkpoint)
    if item.get("usable") is not True or item.get("status") not in REUSABLE_STATUSES:
        raise CheckpointError(f"Checkpoint {item.get('id')} is not reusable")
    _starting_model_path(item, run)
    registry["current"] = item["id"]
    save_registry(run, registry)
    return checkpoint_record(item, run)


def _valid_bookmark(name: str) -> str:
    normalized = name.strip()
    if not normalized or len(normalized) > 80:
        raise CheckpointError("Checkpoint name must contain 1-80 characters")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_. -]*", normalized):
        raise CheckpointError(
            "Checkpoint name may contain letters, numbers, spaces, '.', '_' and '-'"
        )
    return normalized


def _manual_pdb_bytes(path: Path, reference=None) -> bytes:
    """Verify the file that the ordinary, fixed-column checkpoint readers consume."""
    from .phosphate import _atoms

    data = path.read_bytes()
    expected = reference.get("sha256") if isinstance(reference, Mapping) else None
    if isinstance(expected, str) and hashlib.sha256(data).hexdigest() != expected.casefold():
        raise CheckpointError(f"Checkpoint model changed after it was frozen: {path}")
    try:
        lines = data.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise CheckpointError("Manual model must contain fixed-column PDB coordinates") from exc
    first = next((line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")), "")
    if first.lstrip("\ufeff").casefold().startswith("data_"):
        raise CheckpointError(
            "The ordinary manual checkpoint requires PDB coordinates. The supplied file is CIF. "
            "Keep coordinate mmCIF with long residue IDs and its restraint dictionaries separately."
        )
    atoms = _atoms(lines)
    if not atoms:
        raise CheckpointError("Manual model contains no PDB ATOM or HETATM coordinate records")
    for atom in atoms:
        if len(atom.line) < 54 or not atom.name or not atom.resid or not atom.line[17:20].strip():
            raise CheckpointError(f"Incomplete PDB atom record on line {atom.index + 1}")
        try:
            # Use the same fixed columns and finite-coordinate check as the phosphate audit.
            _ = atom.xyz
        except PhosphateError as exc:
            raise CheckpointError(f"Invalid PDB coordinates on line {atom.index + 1}: {exc}") from exc
    return data


def _starting_model_path(item: Mapping[str, object], run: Path | None) -> Path:
    """Keep old history readable and verify a saved manual model before reuse."""
    reference = item.get("model")
    manual = item.get("kind") == "manual"
    path = _ref_path(reference, "model", run, verify_checksum=not manual)
    if manual:
        _manual_pdb_bytes(path, reference)
    return path


def add_checkpoint(
    run_directory: Path,
    *,
    name: str,
    model: Path | None = None,
    reflections: Path | None = None,
    parent: str | None = None,
) -> CheckpointRecord:
    """Bookmark the current node, or import a manual model as a new child."""
    run, registry = initialize_registry(run_directory)
    label = _valid_bookmark(name)
    bookmarks = registry.setdefault("bookmarks", {})
    if not isinstance(bookmarks, dict):
        raise CheckpointError("Malformed checkpoint bookmarks")
    if label in bookmarks:
        raise CheckpointError(f"Checkpoint name already exists: {label}")
    base = resolve_checkpoint(registry, parent)
    if model is None:
        if reflections is not None:
            raise CheckpointError("--mtz may be used only when importing --model")
        bookmarks[label] = base["id"]
        save_registry(run, registry)
        return checkpoint_record(base, run)

    source_model = model.expanduser().resolve()
    if not source_model.is_file():
        raise CheckpointError(f"Manual checkpoint model does not exist: {source_model}")
    model_data = _manual_pdb_bytes(source_model)
    try:
        _, frozen_report = _run_and_report(run)
        model_audit = validate_model_phosphate_policy(source_model, frozen_report, run=run)
    except PhosphateError as exc:
        raise CheckpointError(f"Manual model phosphate validation failed: {exc}") from exc
    source_reflections: Path | None = None
    if reflections is not None:
        source_reflections = reflections.expanduser().resolve()
        if not source_reflections.is_file():
            raise CheckpointError(
                f"Manual checkpoint reflections do not exist: {source_reflections}"
            )
    if hashlib.sha256(model_data).hexdigest() != model_audit["input_sha256"]:
        raise CheckpointError("Manual model changed during phosphate validation or import")
    checkpoint_id = next_checkpoint_id(registry, "manual")
    destination_dir = run / "AutoRefine" / "Checkpoints" / checkpoint_id
    destination_dir.mkdir(parents=True)
    model_directory = destination_dir
    if source_reflections is not None:
        model_directory = destination_dir / "coordinates"
        model_directory.mkdir()
    destination_model = model_directory / source_model.name
    destination_model.write_bytes(model_data)
    observations = base.get("observations")
    if source_reflections is not None:
        destination_reflections = destination_dir / "observations" / source_reflections.name
        destination_reflections.parent.mkdir()
        shutil.copyfile(source_reflections, destination_reflections)
        observations = _file_reference(destination_reflections, run)
    payload = {
        "id": checkpoint_id,
        "parent": base["id"],
        "kind": "manual",
        "status": "REVIEW",
        "usable": True,
        "recipe": "manual-import",
        "label": label,
        "model": _file_reference(destination_model, run, sha256=model_audit["input_sha256"]),
        "observations": observations,
        "phases": base.get("phases"),
        "restraints": base.get("restraints", []),
        **(
            {
                "terminal_geometry_protection":
                    base["terminal_geometry_protection"]
            }
            if "terminal_geometry_protection" in base
            else {}
        ),
        "metrics": {},
        "compatibility": {
            "validated": False,
            "source": str(source_model),
            "review_required": True,
        },
    }
    append_checkpoint(run, registry, payload, select=False)
    bookmarks = registry.setdefault("bookmarks", {})
    assert isinstance(bookmarks, dict)
    bookmarks[label] = checkpoint_id
    save_registry(run, registry)
    return checkpoint_record(payload, run)


def _inherited_paths(
    item: Mapping[str, object],
    run_directory: Path | None = None,
    *,
    verify_phase_checksum: bool,
) -> dict[str, object]:
    run = run_directory.expanduser().resolve() if run_directory is not None else None
    model = _starting_model_path(item, run)
    observations = _ref_path(item.get("observations"), "observations", run)
    phase = _ref_path(
        item.get("phases"),
        "phase data",
        run,
        required=False,
        verify_checksum=verify_phase_checksum,
    )
    restraint_values = item.get("restraints")
    if restraint_values is None:
        restraint_values = []
    if not isinstance(restraint_values, list) or not all(isinstance(value, Mapping) for value in restraint_values):
        raise CheckpointError("Malformed checkpoint restraint list")
    restraints = [_ref_path(value, "restraint", run) for value in restraint_values]
    return {
        "model": model,
        "observations": observations,
        "phases": phase,
        "phase_metadata": item.get("phases"),
        "restraints": [path for path in restraints if path is not None],
    }


def inherited_paths(
    item: Mapping[str, object], run_directory: Path | None = None
) -> dict[str, object]:
    """Resolve and verify the frozen files inherited by a refinement child."""
    return _inherited_paths(
        item,
        run_directory,
        verify_phase_checksum=True,
    )


def _inherited_paths_for_autorefine(
    item: Mapping[str, object], run_directory: Path
) -> dict[str, object]:
    """Resolve inputs while deferring phase hashing to AutoRefine's stable check."""
    return _inherited_paths(
        item,
        run_directory,
        verify_phase_checksum=False,
    )


__all__ = [
    "AUTOMATIC_STATUSES",
    "CheckpointError",
    "CheckpointRecord",
    "add_checkpoint",
    "append_checkpoint",
    "checkpoint_record",
    "inherited_paths",
    "initialize_registry",
    "list_checkpoints",
    "next_checkpoint_id",
    "read_registry",
    "registry_path",
    "resolve_checkpoint",
    "save_registry",
    "select_checkpoint",
]
