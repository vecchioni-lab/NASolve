"""Original signed merged intensities, native filtering and written R-factor readback."""
from __future__ import annotations

from collections import Counter
import math
from pathlib import Path
import re

from .model_assessment import file_sha256

_TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_()+/\-]*\Z")


def selection_phil(meta):
    """Select this experiment in the modern Phenix data manager."""
    names = (",".join(meta["labels"]), meta["free_label"])
    scopes = "".join('    labels {\n      name = "' + n + '"\n    }\n' for n in names)
    return ('data_manager {\n  miller_array {\n    file = "../../observations.mtz"\n' +
            scopes + '  }\n  fmodel.xray_data.r_free_flags.test_flag_value = ' +
            str(meta["test_value"]) + '\n}\n')


def verify_selection(eff, meta):
    """Read the native array identities, types and original test-bin semantics."""
    flat = re.sub(r"\\\n\s*", " ", eff)
    arrays = re.findall(r"^  miller_array \{\n(.*?)^  \}", flat, re.M | re.S)
    names = {",".join(meta["labels"]): "intensity", meta["free_label"]: "integer"}
    if len(arrays) != 1:
        raise ValueError("A single selected native X-ray data source was required")
    supplied = re.findall(r'^    user_selected_labels = "([^"]+)"$', arrays[0], re.M)
    typed = {}
    for scope in re.findall(r"^    labels \{\n(.*?)^    \}", arrays[0], re.M | re.S):
        name = re.search(r'^      name = "([^"]+)"$', scope, re.M)
        array_type = re.search(r"^      array_type = .*?\*(\w+)", scope, re.M)
        if name and array_type:
            typed[name[1]] = array_type[1]
    if sorted(supplied) != sorted(names) or typed != names:
        raise ValueError("Phenix selected different observation or flag arrays")
    data = re.search(r"^    xray_data \{\n(.*?)^    \}", flat, re.M | re.S)
    flags = re.search(r"^      r_free_flags \{\n(.*?)^      \}", data[1], re.M | re.S) if data else None
    required = {"required": "True", "ignore_r_free_flags": "False", "generate": "False",
                "test_flag_value": str(meta["test_value"])}
    actual = dict(re.findall(r"^        (\w+) = (\S+)$", flags[1], re.M)) if flags else {}
    if any(actual.get(k) != v for k, v in required.items()):
        raise ValueError("Phenix changed the declared original test value or flag policy")


def _columns(mtz, names, types):
    data = []
    for name, kind in zip(names, types, strict=True):
        if len([col for col in mtz.columns if col.label == name]) != 1:
            raise ValueError(f"Require one unambiguous MTZ column {name!r}")
        col = mtz.column_with_label(name)
        if col.type != kind:
            raise ValueError(f"MTZ column {name!r} must have type {kind}")
        data.append(col.array)
    return data


def _indices(mtz):
    import numpy as np
    hkl = mtz.array[:, :3]
    if not np.all(np.isfinite(hkl)) or not np.array_equal(hkl, hkl.astype(int)):
        raise ValueError("Noninteger Miller indices")
    result = [tuple(map(int, r)) for r in hkl]
    if len(result) != len(set(result)):
        raise ValueError("Expected merged observations with unique signed Miller indices")
    return result


def observations(path, labels, free_label, test, *, model=None):
    import gemmi
    import numpy as np
    from .nick_catcher import _read_model
    if len(labels) != 2 or len(set([*labels, free_label])) != 3 or any(
            not _TOKEN.fullmatch(n) for n in (*labels, free_label)):
        raise ValueError("Require three explicit, distinct MTZ intensity, sigma and flag labels")
    mtz = gemmi.read_mtz_file(str(path))
    if not mtz.spacegroup or not mtz.cell.is_crystal():
        raise ValueError("Merged intensity MTZ needs a crystal cell and space group")
    if model:
        structure, _ = _read_model(model, None, gemmi)
        if (not structure.find_spacegroup() or mtz.spacegroup.operations() != structure.find_spacegroup().operations()
                or not mtz.cell.is_similar(structure.cell, 1e-4, .02)):
            raise ValueError("The observations and starting model disagree in crystal cell or setting")
    indices = _indices(mtz)
    intensity, sigma, flags = _columns(mtz, [*labels, free_label], "JQI")
    if (not np.isfinite(np.column_stack((intensity, sigma, flags))).all() or np.any(sigma <= 0)
            or not np.array_equal(flags, flags.astype(int))):
        raise ValueError("Require finite signed I, positive SIGI and original integer flags on every input row")
    counts = Counter(map(int, flags))
    if test not in counts or len(counts) < 2:
        raise ValueError("The declared original test value must select a nonempty proper subset")
    operations = mtz.spacegroup.operations()
    if any(operations.is_systematically_absent(h) for h in indices):
        raise ValueError("Supply the measured input in the selected setting with systematic absences explicitly excluded")
    values = {h: (float(i), float(s), int(f)) for h, i, s, f in zip(indices, intensity, sigma, flags, strict=True)}
    meta = {"sha256": file_sha256(Path(path)), "labels": list(labels), "free_label": free_label,
            "test_value": test, "present_flags": {str(k): v for k, v in sorted(counts.items())},
            "working": len(indices) - counts[test], "test": counts[test], "negative_I": int(np.sum(intensity < 0)),
            "space_group": mtz.spacegroup.xhm(), "cell": list(mtz.cell.parameters)}
    return meta, values


def _r(rows):
    denom = math.fsum(obs for obs, model in rows)
    if denom <= 0:
        raise ValueError("Undefined native amplitude residual")
    return math.fsum(abs(obs - model) for obs, model in rows) / denom


def residuals(selected, keys, test_value):
    return {role: _r([(selected[h][0], selected[h][1]) for h in keys
                      if (selected[h][2] == test_value) == test])
            for role, test in (("work", False), ("free", True))}


def read_factors(folder, original, test, *, frame=None):
    """Match each signed row and original flag, replay R, and report native scale saturation."""
    import gemmi
    import numpy as np
    mtz = gemmi.read_mtz_file(str(folder / "refined_001.mtz"))
    labels = ["I-obs", "SIGI-obs", "R-free-flags", "F-obs-filtered", "SIGF-obs-filtered", "F-model", "PHIF-model"]
    cols = _columns(mtz, labels, "JQIFQFP")
    raw, selected = {}, {}
    for h, values in zip(_indices(mtz), zip(*cols, strict=True), strict=True):
        i, s, f, obs, sigf, calc, phi = map(float, values)
        measured = [math.isfinite(v) for v in (i, s, f)]
        fitted = [math.isfinite(v) for v in (obs, sigf, calc, phi)]
        if any(measured):
            if not all(measured) or not f.is_integer():
                raise ValueError(f"Incomplete native raw I/SIGI/flag row {h}")
            raw[h] = (i, s, int(f))
        if any(fitted):
            if not all(fitted) or h not in raw or obs < 0 or calc < 0 or sigf <= 0:
                raise ValueError(f"Incomplete native amplitude row {h}")
            selected[h] = (obs, calc, int(f), sigf)
    if original != raw:
        raise ValueError("Native writer changed signed measured I, SIGI or an original flag")
    fm = gemmi.read_mtz_file(str(folder / "refined_001_f_model.mtz"))
    if frame:
        cell = gemmi.UnitCell(*frame["cell"])
        group = gemmi.SpaceGroup(frame["space_group"]).operations()
        if any(not m.spacegroup or m.spacegroup.operations() != group or not cell.is_similar(m.cell, 1e-4, .02)
               for m in (mtz, fm)):
            raise ValueError("Native reflection writer changed the measured crystal frame")
    indices = _indices(fm)
    if set(indices) != set(selected):
        raise ValueError("Final F-model export and native selected amplitude membership differ")
    obs, sigf, flag, kaniso, kiso, fmodel = _columns(fm,
        ["FOBS", "SIGFOBS", "R_FREE_FLAGS", "K_ANISOTROPIC", "K_ISOTROPIC", "FMODEL"], "FQIFFF")
    if not np.isfinite(np.column_stack((obs, sigf, flag, kaniso, kiso, fmodel))).all():
        raise ValueError("Nonfinite saved scale, amplitude or flag")
    if any((float(a), float(s), float(f)) != (selected[h][0], selected[h][3], float(original[h][2] == test))
           for h, a, s, f in zip(indices, obs, sigf, flag, strict=True)):
        raise ValueError("F-model export changed selected native amplitudes or original test membership")
    scale = {"anisotropic": [float(kaniso.min()), float(kaniso.max())],
             "isotropic": [float(kiso.min()), float(kiso.max())],
             "exp40_cap": int(sum(kaniso >= math.exp(40) * (1.0 - 1e-6))),
             "nonpositive_scale_rows": int(sum((kaniso <= 0) | (kiso <= 0))),
             "zero_Fmodel": int(sum(fmodel == 0))}
    nr = residuals(selected, sorted(selected), test)
    text = (folder / "refined_001.log").read_text()
    end = re.findall(r"^Final R-work = ([\d.]+), R-free = ([\d.]+)\s*$", text, re.M)
    if len(end) != 1 or any(abs(nr[k] - float(v)) > .000051 for k, v in zip(("work", "free"), end[0])):
        raise ValueError("Saved native factors do not reproduce the written final Rwork and Rfree")
    stages = {tag: list(map(float, vals)) for tag, *vals in re.findall(
        r"^\s*(0|[1-4]_(?:bss|xyzrec|adp))\s*:\s*([\d.]+)\s+([\d.]+)\s+\d", text, re.M)}
    if not all(f"{i}_xyzrec" in stages for i in range(1, 5)):
        raise ValueError("Four native reciprocal XYZ stages were required")
    return {"native_R": nr, "native_R_printed": list(map(float, end[0])), "stages": stages,
            "working": sum(selected[h][2] != test for h in selected),
            "test": sum(selected[h][2] == test for h in selected),
            "omitted_original_rows": sorted(set(original) - set(selected)),
            "scale": scale, "numerical_scale_screen": "PASS" if not any(scale[k] for k in
                ("exp40_cap", "nonpositive_scale_rows", "zero_Fmodel")) else "REVIEW",
            "original_I_SIGI_and_integer_flags_preserved": True}, selected


def scale_warning(fit):
    """Summarize saved Phenix numbers without changing any refinement setting."""
    if fit["numerical_scale_screen"] == "PASS":
        return None
    scale = fit["scale"]
    return (f"Review Phenix scaling before interpreting R factors. "
            f"{scale['exp40_cap']}/{fit['working'] + fit['test']} rows at the exp(40) scale limit, "
            f"{scale['nonpositive_scale_rows']} nonpositive scales, {scale['zero_Fmodel']} zero model amplitudes. "
            "Check the log and model. Keep the original Free R flags.")
