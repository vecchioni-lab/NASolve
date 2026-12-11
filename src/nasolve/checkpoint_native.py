"""Capture the linked Phenix interpretation of a named checkpoint's inherited inputs."""

import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from .campaign_records import write_record
from .checkpoints import CheckpointError, inherited_paths, read_registry, resolve_checkpoint
from .cif_dictionary_sites import _bind_capture_input_pins
from .refinement_inputs import refinement_input_bytes


def capture_checkpoint_native(run_directory: Path, checkpoint: str, output_directory: Path, installation) -> dict:
    """Read the checkpoint and produce independent native evidence without starting a round."""
    from .cif_native_validation import inspect_native_bundle

    if not isinstance(checkpoint, str) or not checkpoint.strip():
        raise CheckpointError("Give the checkpoint name or ID to interpret")
    run, registry = read_registry(run_directory)
    parent = resolve_checkpoint(registry, checkpoint)
    if not parent.get("usable"):
        raise CheckpointError("The named checkpoint has no usable starting coordinates")
    paths = inherited_paths(parent, run)
    output = Path(output_directory).expanduser().resolve()
    if output.is_relative_to(run):
        raise CheckpointError("Choose a new capture directory outside the numbered run")
    executable = installation.executables.get("phenix.python")
    if executable is None:
        raise CheckpointError("Capturing checkpoint chemistry requires phenix.python")

    ordered = [("model", paths["model"], parent["model"])]
    parameters = []
    for path, ref in zip(paths["restraints"], parent.get("restraints") or [], strict=True):
        if path.suffix.casefold() == ".cif":
            ordered.append(("dictionary", path, ref))
        else:
            parameters.append(("phil", path, ref))
    # The native reader consumes the model, ordered dictionaries, then ordered PHIL.
    ordered.extend(parameters)
    output.mkdir(parents=True, exist_ok=False)
    sources = []
    with TemporaryDirectory(prefix="nasolve-checkpoint-inputs-") as stage:
        staged = {"model": [], "dictionary": [], "phil": []}
        for index, (role, path, ref) in enumerate(ordered):
            raw = path.read_bytes()
            digest = sha256(raw).hexdigest()
            if ref.get("sha256") and digest != ref["sha256"].casefold():
                raise CheckpointError(f"Checkpoint {role} changed before native capture")
            content = refinement_input_bytes(raw) if role == "phil" else raw
            snapshot = Path(stage) / f"{index:03d}_{role}{path.suffix}"
            snapshot.write_bytes(content)
            staged[role].append(snapshot)
            sources.append({
                "role": role,
                "source_sha256": digest,
                "execution_sha256": sha256(content).hexdigest(),
                "execution_bytes": len(content),
            })
        reading = inspect_native_bundle(
            staged["model"][0], staged["dictionary"], output / "native", executable,
            environment=installation.environment, phenix_version=installation.version,
            phil_files=staged["phil"], phil_namespace_policy="refinement-root-to-interpreter-v1",
            inventory_detail="linked", policy_inventory=True, installed_library_only=not staged["dictionary"],
        )
    receipt = Path(reading["native_directory"]) / "native_receipt.json"
    relative = receipt.relative_to(output).as_posix()
    raw_receipt = receipt.read_bytes()
    record = json.loads(raw_receipt)
    pins = [(row["role"], row["execution_sha256"], row["execution_bytes"]) for row in sources]
    _bind_capture_input_pins(record, pins)
    # A concurrent selection or a new sibling is harmless. Bind this same immutable checkpoint again.
    _, current_registry = read_registry(run)
    same_parent = resolve_checkpoint(current_registry, parent["id"])
    if same_parent["model"] != parent["model"] or same_parent.get("restraints") != parent.get("restraints"):
        raise CheckpointError("Checkpoint inputs changed during native capture")
    for (_, path, _), source in zip(ordered, sources, strict=True):
        if sha256(path.read_bytes()).hexdigest() != source["source_sha256"]:
            raise CheckpointError("Checkpoint inputs changed during native capture")
    return write_record(output / "capture.json", {
        "schema_version": 1, "kind": "checkpoint-native-reading", "checkpoint": parent["id"],
        "model_sha256": sources[0]["source_sha256"], "sources": sources, "native_status": record["status"],
        "receipt": {"relative_path": relative, "sha256": sha256(raw_receipt).hexdigest()},
    })
