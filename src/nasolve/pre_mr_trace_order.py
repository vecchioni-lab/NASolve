"""Optional order for attempting repair of complete, resequenced cut trials."""

from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .model_assessment import file_sha256
from .pre_mr_placed_phases import placed_work_phases
from .pre_mr_reflections import OriginalFlags


def _correlations(table):
    """Mean of within-shell Pearson correlations, with deterministic signed indices at ties."""
    import numpy as np

    if table.nreflections < 60:
        raise ValueError("Need at least ten working amplitudes in each of six resolution shells.")
    h, k, l, observed, _, calculated, _ = table.array.astype(float).T
    d = table.make_d_array()
    if not (np.isfinite(observed).all() and np.isfinite(calculated).all() and np.isfinite(d).all()):
        raise ValueError("Working or calculated amplitudes or spacings are not finite.")
    order = np.lexsort((l, k, h, -d))
    values = []
    for shell in np.array_split(order, 6):
        x, y = observed[shell], calculated[shell]
        x, y = x - x.mean(), y - y.mean()
        divisor = np.linalg.norm(x) * np.linalg.norm(y)
        if not divisor > 0:
            raise ValueError("Working or calculated amplitudes lack variation in a resolution shell.")
        values.append(float(np.clip((x @ y) / divisor, -1., 1.)))
    if not np.isfinite(values).all():
        raise ValueError("Undefined working amplitude correlation.")
    return values


def _checked_model(stage, cut):
    record = stage / cut["path"]
    if file_sha256(record) != cut["sha256"]:
        raise ValueError("The construction record changed during scoring.")
    model = record.parent / "unrepaired.cif"
    expected = json.loads(record.read_bytes())["model"]
    if model.name != expected["path"] or file_sha256(model) != expected["sha256"]:
        raise ValueError("The cut model changed during scoring.")
    return model, expected


def _score(stage, cut, observations, proof, flags):
    import gemmi

    model, expected = _checked_model(stage, cut)
    with TemporaryDirectory(dir=stage.parent) as name:
        folder = Path(name) / "trial"
        try:
            result = placed_work_phases(model, observations, flags, folder)
        except ValueError as exc:
            # An unsuitable trial must remain available for geometry repair.
            return {"reason": str(exc)}
        if result["work_selection"] != proof or result["model_sha256"] != expected["sha256"]:
            raise ValueError("The measured selection or the model changed during scoring.")
        coeff = result["coefficients"]
        if coeff["systematic_absences"]:
            return {"reason": "Working indices include systematic absences in this setting."}
        path = folder / coeff["file"]
        if file_sha256(path) != coeff["sha256"]:
            raise ValueError("The working coefficients changed during scoring.")
        try:
            cc = _correlations(gemmi.read_mtz_file(str(path)))
        except ValueError as exc:
            return {"reason": str(exc)}
        return {"model_sha256": expected["sha256"], "shell_cc": cc, "mean_shell_cc": sum(cc) / 6}


def work_order(stage, cuts, observations, proof, *, deferred=()):
    """Only called on a fresh internal staging folder. No coordinates or flags are changed."""
    import gemmi

    if not proof or file_sha256(observations) != proof["source_sha256"]:
        raise ValueError("Require the original observations and verified working selection.")
    flags = OriginalFlags(*(proof[k] for k in ("amplitude", "sigma", "flag_label", "test_value")))
    scored, missing = [], []
    for cut in cuts:
        choice = {k: cut[k] for k in ("minimum", "rotation_degrees", "step")}
        if cut["status"] == "NO_SEED":
            value = {"reason": cut["reason"]}
        elif (cut["minimum"], cut["rotation_degrees"], cut["step"]) in deferred:
            _checked_model(stage, cut)
            value = {"reason": "Working CC deferred by --reach-first.", "deferred": True}
        else:
            value = _score(stage, cut, observations, proof, flags)
        row = dict(choice, rank=None, **value)
        (missing if "reason" in value else scored).append(row)
    scored.sort(key=lambda e: -e["mean_shell_cc"])
    rank, best = 0, None
    for index, row in enumerate(scored, 1):
        if best is None or best - row["mean_shell_cc"] > 1e-7:
            rank = index
            best = row["mean_shell_cc"]
        row["rank"] = rank
    if file_sha256(observations) != proof["source_sha256"]:
        raise ValueError("The original observations changed during scoring.")
    status = "MEASURED"
    if missing:
        status = "PARTIAL" if scored else "UNASSESSED"
    return {
        "status": status,
        "method": "Unweighted mean of Pearson Fobs vs fixed IT92 Fcalc in six equal-count work shells, low to high resolution",
        "gemmi_version": gemmi.__version__, "tie_tolerance": 1e-7,
        "work": proof["work"], "withheld": proof["withheld"], "work_sha256": proof["work_sha256"],
        "trials": scored + missing,
    }
