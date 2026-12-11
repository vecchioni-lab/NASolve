"""Read an explicitly selected AlphaFold handoff already prepared by NAPrep."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re

from .automr_input import read_intent, read_sequence_file
from .model_assessment import inspect_pdb, literal_polymer_identity_inventory
from .run_context import resolve_artifact_path


def prediction_inputs(directory: Path):
    root = directory.resolve(strict=True)
    receipt = resolve_artifact_path(
        {"anchor": "run", "relative_path": "naprep/naprep-provenance.json"}, root
    )
    if receipt is None:
        raise ValueError("The selected directory has no local NAPrep handoff record.")
    raw = receipt.read_bytes()
    r = json.loads(raw)
    if not isinstance(r, dict) or r.get("schema") != "naprep.handoff/1":
        raise ValueError("Expected a NAPrep AlphaFold handoff.")

    def checked(section, field="file"):
        info = r.get(section)
        if not isinstance(info, dict) or not isinstance(info.get(field), str):
            raise ValueError(f"Missing {section} file in the NAPrep handoff.")
        digest = info.get("sha256")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError(f"Missing {section} fingerprint in the NAPrep handoff.")
        path = resolve_artifact_path(
            {"anchor": "run", "relative_path": info[field], "sha256": digest}, root
        )
        if path is None:
            raise ValueError(f"The {section} file differs from the NAPrep receipt or is missing.")
        return path

    card_path = checked("nasolve", "input")
    target, model = checked("sequence"), checked("model")
    checked("source_model")
    card = read_intent(card_path)
    if (
        card.mode != "nonstandard"
        or card.model != r["model"]["file"]
        or card.sequence_file != r["sequence"]["file"]
        or card.mirror
        or card.mutations
    ):
        raise ValueError(
            "The AlphaFold handoff and NASolve intent must identify the same unmodified search inputs."
        )
    strands = read_sequence_file(target)
    expected = {
        f"{chain}:{i}": "D" + base for chain, seq in strands.items() for i, base in enumerate(seq, 1)
    }
    actual = literal_polymer_identity_inventory(inspect_pdb(model, polymer_ligand_codes=()))
    if expected != actual:
        raise ValueError(
            "The AlphaFold model has a different sequence, register or physical chain count."
        )
    return target, model, prediction_source(r, raw)


def prediction_source(r, raw):
    if not isinstance(r, dict) or r.get("schema") != "naprep.handoff/1":
        raise ValueError("Expected a NAPrep AlphaFold handoff.")
    provider, design = r.get("provider"), r.get("design")
    if (
        not isinstance(provider, dict)
        or provider.get("engine") not in {"AlphaFold Server", "AlphaFold 3 (local)"}
        or not isinstance(design, dict)
        or not isinstance(design.get("id"), str)
    ):
        raise ValueError("Missing AlphaFold provider or design identity in the selected handoff.")
    try:
        return {
            "role": "naprep_alphafold",
            "receipt_sha256": sha256(raw).hexdigest(),
            "design": design["id"],
            "engine": provider["engine"],
            "selection": provider.get("selection"),
            "prediction_sha256": r["source_model"]["sha256"],
            "target_sha256": r["sequence"]["sha256"],
            "model_sha256": r["model"]["sha256"],
        }
    except (KeyError, TypeError) as exc:
        raise ValueError("Incomplete AlphaFold source record.") from exc
