"""Inspect a refinement and its immediate parent on the child's saved maps."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from .campaign_process import run_owned_command
from .checkpoints import _ref_path, read_registry, resolve_checkpoint
from .density_inspection import density_inspection_html
from .model_inspection import inspect_model_map
from .nick_catcher import _difference_coefficients
from .pre_mr_pose import write_new_outputs
from .refinement_link_geometry import _model_labels, _printed_rows
from .refinement_residue_geometry import inspect_residue_geometry


_COLUMNS = (("2mFo-DFc", "2FOFCWT_no_fill", "PH2FOFCWT_no_fill"),
            ("mFo-DFc", "FOFCWT", "PHFOFCWT"))


def _inputs(run, checkpoint):
    """Require the producer's checksum as well as a fresh inspection snapshot."""
    _, registry = read_registry(run)
    child = resolve_checkpoint(registry, checkpoint)
    if (child.get("kind") != "refinement" or child.get("usable") is not True or
            not child.get("parent") or child.get("status") not in ("SUCCESS", "REVIEW")):
        raise ValueError("Choose a usable refinement with a parent from nasolve checkpoints list RUN.")
    name = child["id"]
    parent = resolve_checkpoint(registry, child["parent"])
    if parent["id"] != child["parent"] or parent["id"] == name:
        raise ValueError("The immediate parent is ambiguous.")
    view = inspect_model_map(run, checkpoint=name)
    if view["map_origin"] != dict(stage="autorefine", checkpoint_id=name, inherited_through=[]):
        raise ValueError("Use a refinement with its own saved coefficients.")
    outputs = child.get("outputs")
    if not isinstance(outputs, dict):
        raise ValueError("Missing refinement outputs.")
    refs = dict(model=child.get("model"), parent=parent.get("model"),
                map=outputs.get("map_coefficients"), geometry=outputs.get("final_geometry"))
    paths = {}
    for role, ref in refs.items():
        if not isinstance(ref, dict) or ref.get("anchor") != "run" or not ref.get("sha256"):
            raise ValueError(f"Require a registered {role} inside this run with a checksum.")
        paths[role] = _ref_path(ref, role, run)
        if role in ("model", "map") and ref["sha256"] != view["artifacts"][role]["sha256"]:
            raise ValueError("The displayed files differ from the refinement record.")
    return name, parent["id"], paths, refs, view, child["status"]


def _coordinates(path, sites):
    import gemmi

    raw, labels = _model_labels(path)
    structure = gemmi.read_pdb_string(raw.decode("ascii"))
    if len(structure) != 1 or not structure.cell.is_crystal() or not structure.find_spacegroup():
        raise ValueError("Both PDBs need one model and explicit crystal frames.")
    if structure.cell.explicit_matrices:
        raise ValueError("Cannot display a nonstandard coordinate transform.")
    elements = {row[12:27]: row[76:78].strip().upper() for row in raw.decode("ascii").splitlines()
                if row[:6] in ("ATOM  ", "HETATM")}
    atoms = {key: (elements[label], xyz) for label, (key, xyz) in labels.items() if key[0] in sites}
    missing = set(sites) - {k[0] for k in atoms}
    if missing:
        raise ValueError("No written coordinates at " + ", ".join(sorted(missing)))
    return structure, labels, atoms


def _local_scene(paths, sites):
    """Use the child's printed covalent topology on both untransformed coordinate sets."""
    import numpy as np

    if not sites or len(sites) != len(set(sites)):
        raise ValueError("Give each CHAIN:NUMBER once.")
    model, labels, selected = _coordinates(paths["model"], sites)
    parent, _, before = _coordinates(paths["parent"], sites)
    if selected.keys() != before.keys() or any(a[0] != before[k][0] for k, a in selected.items()):
        raise ValueError("Selected atom identities differ between the refinement and its parent.")
    if (model.find_spacegroup().operations() != parent.find_spacegroup().operations() or
            not model.cell.is_similar(parent.cell, 0.0001, 0.02)):
        raise ValueError("The refinement and parent crystal frames differ.")
    atoms = [dict(key=k, label=" ".join(k), element=e, native=xyz, full=before[k][1])
             for k, (e, xyz) in selected.items()]
    index = {a["key"]: i for i, a in enumerate(atoms)}
    _, rows = _printed_rows(paths["geometry"].read_text(encoding="utf-8"), labels,
                            intra_components={k[1] for k in selected})
    bonds = [dict(indices=[index[a], index[b]]) for (a, b), origin, _, op in rows
             if origin == "covalent geometry" and op is None and a in index and b in index]
    if not bonds:
        raise ValueError("No printed identity covalent bonds at these sites.")
    positions = np.asarray([a[state] for a in atoms for state in ("native", "full")])
    lo, hi = positions.min(axis=0), positions.max(axis=0)
    # Include 2 Å of density on each side. Do not wrap or superpose distant sites.
    extent = np.ceil(hi - lo) + 4
    if len(atoms) > 500 or np.linalg.norm(extent) > 60 or np.prod(extent) > 18000:
        raise ValueError("Select a smaller local group of sites in one asymmetric unit.")
    scene = dict(kind="local-backbone-density-display", schema_version=1, atoms=atoms, bonds=bonds,
                 center=((hi + lo) / 2).tolist(), extent=extent.tolist())
    return model, scene


def _ruler_terms(paths, sites, refs, atoms):
    """Index the child's printed intramonomer terms by displayed atom identity."""
    report = inspect_residue_geometry(paths["model"], sites, geometry=paths["geometry"])
    if any(report[role + "_sha256"] != refs[role]["sha256"] for role in ("model", "geometry")):
        raise ValueError("The printed geometry or model changed during inspection.")
    indices = {atom["key"]: i for i, atom in enumerate(atoms)}
    coverage, rows = {}, []
    for residue in report["sites"]:
        site, component = residue["site"], residue["component"]
        coverage[site] = {}
        for kind in ("bonds", "angles"):
            section = residue[kind]
            coverage[site][kind] = section["status"]
            for entry in section["rows"] or ():
                row = entry.copy()
                row["indices"] = [indices[site, component, atom] for atom in row.pop("atoms")]
                rows.append(row)
    return dict(sites=coverage, rows=rows)


def _selection(model, path):
    """Check the stored columns and bind their common finite signed HKL membership."""
    import gemmi
    import numpy as np

    mtz = gemmi.read_mtz_file(str(path))
    keys = []
    datasets = set()
    for _, amp, phase in _COLUMNS:
        columns = []
        for name, kind in ((amp, "F"), (phase, "P")):
            matches = [c for c in mtz.columns if c.label == name]
            if len(matches) != 1 or matches[0].type != kind:
                raise ValueError(f"Require exactly one {name} column of type {kind} in the refinement map.")
            datasets.add(matches[0].dataset_id)
            columns.append(matches[0].idx)
        if len(datasets) != 1:
            raise ValueError("The four saved map columns must share one MTZ dataset.")
        table, header = _difference_coefficients(model, mtz, amp, phase, None, gemmi, np)
        values = mtz.array[:, columns]
        if np.any(np.isfinite(values[:, 0]) != np.isfinite(values[:, 1])):
            raise ValueError("Incomplete amplitude and phase pair.")
        if not np.any(table.array[:, 3] != 0):
            raise ValueError(f"No nonzero coefficients in {amp}.")
        keys.append(table.array[:, :3].astype("<i4"))
    if not np.array_equal(*keys):
        raise ValueError("The two saved maps have different reflection membership.")
    hkl = keys[0]
    return dict(columns=_COLUMNS, count=len(hkl), cell=header["cell"],
                indices_sha256=hashlib.sha256(hkl[np.lexsort(hkl.T[::-1])].tobytes()).hexdigest())


def _contours(installation, path, digest, request):
    """Run the native reader on a private copy. Do not run refinement or calculate factors."""
    python = installation.executables.get("phenix.python")
    if not python:
        raise ValueError("The configured Phenix installation needs phenix.python for density.")
    here = Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix="nasolve-density-") as name:
        tmp = Path(name)
        for source in ("checkpoint_contours.py", "map_coefficients.py"):
            shutil.copyfile(here/source, tmp/source)
        shutil.copyfile(path, tmp/"coefficients.mtz")
        if hashlib.sha256((tmp/"coefficients.mtz").read_bytes()).hexdigest() != digest:
            raise ValueError("The registered map changed before sampling.")
        (tmp/"sites.json").write_text(json.dumps(request, allow_nan=False), encoding="utf-8")
        log = tmp/"native.log"
        try:
            rc = run_owned_command([str(python), "-B", str(tmp/"checkpoint_contours.py")],
                                   cwd=tmp, environment=installation.environment,
                                   timeout_seconds=120, log_path=log)
        except subprocess.TimeoutExpired as exc:
            state = "worker stopped" if getattr(exc, "stopped_verified", False) else "worker stop unverified"
            raise ValueError(f"Density calculation exceeded {exc.timeout} seconds, {state}.") from exc
        if rc:
            reason = log.read_text(errors="replace").strip().splitlines()
            raise ValueError("Could not contour the saved maps. " +
                             (reason[-1][:300] if reason else f"phenix.python exited {rc}"))
        return json.loads((tmp/"contours.json").read_bytes())


def _check_headers(model, result, count):
    import gemmi

    def operation_key(op):
        return tuple(map(tuple, op.rot)), tuple(x % op.DEN for x in op.tran)

    expected = {operation_key(op) for op in model.find_spacegroup().operations()}
    for header, (kind, amp, phase) in zip(result["headers"], _COLUMNS, strict=True):
        ops = [operation_key(gemmi.Op(s)) for s in header["space_group"]["operators_xyz"]]
        if (len(ops) != len(expected) or set(ops) != expected or header["labels"] != [amp, phase]
                or header["reflection_count"] != count):
            raise ValueError(f"Native {kind} labels, symmetry or count differ from the registered map.")


def save_comparison(run, checkpoint, sites, out, installation, *, provisional=False):
    run = run.resolve()
    out = out.expanduser()
    out = out.parent.resolve() / out.name
    if out.is_relative_to(run) or out.exists() or out.is_symlink() or not out.parent.is_dir():
        raise ValueError("Choose a new file outside the numbered run in an existing directory.")
    start = _inputs(run, checkpoint)
    name, parent, paths, refs, _, status = start
    model, scene = _local_scene(paths, sites)
    geometry = _ruler_terms(paths, sites, refs, scene["atoms"])
    source = _selection(model, paths["map"])
    request = dict(selection=source, center=scene["center"], extent=scene["extent"],
                   positions=[a["native"] for a in scene["atoms"]])
    result = _contours(installation, paths["map"], refs["map"]["sha256"], request)
    _check_headers(model, result, source["count"])
    scene.update(layers=dict(native=result["layers"], full=[]), atom_samples=dict(native=result["samples"]),
                 map_headers=result["headers"], indices_sha256=source["indices_sha256"],
                 source_hashes={k: v["sha256"] for k, v in refs.items()})
    title = " · ".join(dict.fromkeys(" ".join(a["key"][:2]) for a in scene["atoms"]))
    warning = "PROVISIONAL FULL-AUTO. " if provisional else ""
    page = density_inspection_html(
        scene, checkpoint_geometry=geometry, title=title, subtitle=f"{warning}Compare {name} ({status}) with {parent} on the fixed {name} map. "
        "Inspection only. These coefficients may include Free reflections.",
        model_labels=(name, parent), map_labels=(name, "Hide density"),
        source_note=f"Phenix {installation.version} reads {source['count']:,} common reflections from "
        "2FOFCWT_no_fill / PH2FOFCWT_no_fill and FOFCWT / PHFOFCWT. Whole-cell sigma scaling, "
        "fourfold FFT sampling. Atom values use trilinear interpolation on the FFT grid. "
        "Contours use a local 0.5 Å grid. "
        "Lowest atom Δρ finds the smallest interpolated value at a displayed refined atom, "
        "even if all values are positive. It does not search for peaks around the atom. "
        "No new structure factors. Map SHA-256 " + refs["map"]["sha256"] + ".",
        frame_note="Direct coordinates in the written asymmetric unit. The registered parent and child "
        "are assumed to share an origin. The cells and space-group operations agree. "
        "Only identity covalent bonds from the final geometry table are drawn, on both models. "
        "No symmetry mates, neighbouring sites or inferred ends are added.")
    if _inputs(run, checkpoint) != start:
        raise ValueError("Checkpoint files changed during inspection.")
    write_new_outputs([(out, page.encode("utf-8"))])
