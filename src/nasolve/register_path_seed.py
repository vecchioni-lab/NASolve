"""Write a rethreaded coordinate trial from a reproducible terminal transfer decision."""
from __future__ import annotations

import json
import math
import os
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory

from .automr_input import read_sequence_file
from .campaign_process import exclusive_lock
from .fixed_track_ledger import _author_inventory, _write_json
from .fixed_track_seed import (_build_sites, _new_bridges, _source_coordinates, _write_model,
                               _written_geometry)
from .model_assessment import file_sha256
from .nick_catcher import _name, _read_model
from .register_paths import _hypotheses
from .register_triage import _verified_file
from .topostitch_inspect import _unique_object


def _replay(doctor_path, stage):
    from .register_doctor import assess

    report = json.loads(doctor_path.read_bytes(), object_pairs_hook=_unique_object)
    if report.get("schema") != "nasolve.register-doctor/1" or report.get("action") != "REVIEW_TERMINAL_TRANSFERS":
        raise ValueError("Use a strand assessment that reports terminal transfer candidates")
    root = doctor_path.parent
    reference = report["path_review"]
    expected = _verified_file(root, reference)
    inputs = report["inputs"]
    model, design, order = (_verified_file(root, inputs[k]) for k in ("model", "design", "target"))
    layout_order = _verified_file(root, inputs["layout_order"]) if "layout_order" in inputs else None
    options = reference.get("assessment_options")
    if not isinstance(options, dict) or set(options) != {
            "axes","centre","chain_map","source_starts","target_starts","accepted","model_number","max_path_comparisons"}:
        raise ValueError("This path packet needs its original assessment options")
    actual = assess(model, design, order, out=stage, layout_order=layout_order, **options)
    path_ref = actual.get("path_review", {})
    if path_ref.get("sha256") != file_sha256(expected) or actual["parent"]["sha256"] != report["parent"]["sha256"]:
        raise ValueError("Replaying the drawing and source geometry changed the terminal transfer evidence")
    return actual, json.loads(_verified_file(stage, path_ref).read_bytes())


def _choose_route(paths, candidate):
    if candidate is None:
        if paths["leading_metrics_tied"] != 1:
            raise ValueError("Several leading routes have identical measurements; choose a candidate explicitly")
        candidate = paths["leading_route"]["id"]
    chosen = next((c for c in paths["candidates"] if c["id"] == candidate), None)
    if chosen is None:
        raise ValueError("Choose a candidate ID present in this parent assessment")
    parents = {s: [tuple(k) for k in route] for s, route in paths["source_paths"].items()}
    donor = chosen["transfer"]["from"][0]
    recipient = chosen["transfer"]["to"][0]
    trials = _hypotheses(parents, donor, recipient, paths["length_excess"][donor])
    for i, (transfer, companion, routes, moves) in enumerate(trials, 1):
        if i == candidate:
            if transfer != chosen["transfer"] or companion != chosen["companion"]:
                raise ValueError("The chosen route differs from the measured candidate")
            images = {site: seam["image"] for (moving, _), seam in zip(moves, chosen["new_joins"], strict=True)
                      for site in moving}
            return chosen, parents, routes, images
    raise ValueError("The candidate could not be reconstructed")


def _source(model, model_number, parents, centre, gemmi, np):
    structure, selected = _read_model(model, model_number, gemmi)
    residues, _ = _author_inventory(model, model_number)
    addresses = {key: (s, i) for s, path in parents.items() for i, key in enumerate(path, 1)}
    seq = {s: "".join(residues[k][0].name[1] for k in path) for s, path in parents.items()}
    ends = {s: "P" if any(_name(a) == "P" and a.occ > 0 for a in residues[path[0]][0]) else "OH"
            for s, path in parents.items()}
    ledger = {"drawing_sequences": seq, "centre": centre, "source_centre_start": 1, "five_prime": ends}
    rows = [{"source_drawing": address, "model": key, "old_base": residues[key][0].name[1]}
            for key, address in addresses.items()]
    original_paths, model_ids, coords, inventory = _source_coordinates(selected, {"sites":rows}, ledger, gemmi, np)
    return structure, addresses, original_paths, model_ids, coords, seq, ends, inventory


def _image_points(points, operator, cell, gemmi, np):
    if operator == "x,y,z":
        return points
    transform = cell.op_as_transform(gemmi.Op(operator))
    return {name: np.array(list(transform.apply(gemmi.Position(*xyz)))) for name, xyz in points.items()}


def _drawn_axes(paths, target, axes):
    assignments = {}
    for a, b in paths["target_pairs"]:
        axis = a[0] if a[0] in axes else b[0]
        assignments[tuple(a)] = assignments[tuple(b)] = axis
    for strand, seq in target.items():
        paired = [i for i in range(1, len(seq)+1) if (strand, i) in assignments]
        if not paired:
            continue
        for i in range(1, paired[0]):
            assignments[strand, i] = assignments[strand, paired[0]]
        for i in range(paired[-1]+1, len(seq)+1):
            assignments[strand, i] = assignments[strand, paired[-1]]
    return assignments


def _write_seed(stage, evidence, assessment, paths, candidate):
    import gemmi
    import numpy as np

    chosen, parents, routes, images = _choose_route(paths, candidate)
    model = _verified_file(evidence, assessment["parent"])
    target = read_sequence_file(_verified_file(evidence, assessment["inputs"]["target"]))
    centre = assessment["design"]["centre"]
    structure, addresses, original_paths, model_ids, original, seq, ends, inventory = _source(
        model, paths["model_number"], parents, centre, gemmi, np)
    posed = {d: _image_points(original[d], images.get(k, "x,y,z"), structure.cell, gemmi, np)
             for k, d in addresses.items()}
    templates = {}
    for strand, bases in seq.items():
        for i, base in enumerate(bases, 1):
            templates.setdefault(base, []).append((strand, i))
    sites, edges = [], []
    axes = _drawn_axes(paths, target, assessment["design"]["axes"])
    for s, source_sites in sorted(routes.items()):
        for i, (key, base) in enumerate(zip(source_sites, target[s], strict=True), 1):
            host = addresses[key]
            prev_base = seq[host[0]][host[1]-1]
            donor = host
            if prev_base != base:
                if base not in templates:
                    raise ValueError(f"The measured parent has no complete {base} base template")
                # Prefer an observed base on the host's original strand, then
                # the nearest ordinal. Resolve remaining ties by source address.
                donor = min(templates[base], key=lambda d: (d[0] != host[0], abs(d[1]-host[1]), d))
            sites.append({"target_linear": (s, i), "source_drawing": host, "target_drawing": donor,
                          "old_base": prev_base, "target_base": base})
            if i == 1:
                continue
            up_key = source_sites[i-2]
            prev = addresses[up_key]
            conserved = (prev[0] == host[0] and prev[1]+1 == host[1] and
                         images.get(up_key, "x,y,z") == images.get(key, "x,y,z"))
            left, right = posed[prev], posed[host]
            a, b = axes.get((s,i-1)), axes.get((s,i))
            edges.append({"target_linear": [(s,i-1), (s,i)], "source_drawing": [prev,host], "conserved": conserved,
                          "crossover": (a != b) if a is not None and b is not None else None,
                          "raw_O3_O5_A": float(np.linalg.norm(left["O3'"]-right["O5'"])),
                          "raw_O3_to_existing_P_A": float(np.linalg.norm(left["O3'"]-right["P"])) if "P" in right else None})
    register = {"sites":sites, "directed_edges":edges, "target_sequences":target,
                "five_prime_sites": {s: {"group":"OH"} for s in target}}
    product, records = _build_sites(register, posed, model_ids, original_paths, np)
    for row in records:
        key = tuple(row["source_model"])
        row["image"] = images.get(key, "x,y,z")
        if row["base_transfer"]:
            donor = tuple(row["base_transfer"]["source_model"])
            row["base_transfer"]["source_image"] = images.get(donor, "x,y,z")
        row.pop("target_drawing")  # This private bridge adapter slot held the measured base donor.
    order_refs, bridges = _new_bridges(register, product, original, model_ids, original_paths, np)
    output = stage / "rethreaded.cif"
    _write_model(output, structure, target, product, gemmi)
    joins, sugar_issues = _written_geometry(output, structure, register, posed, product, order_refs,
                                          dict.fromkeys(target, ()), gemmi)
    # Use the measured parent attachment lengths as same-model controls.
    # Native bond/angle uncertainty and packing are checked on the rebuilt writer.
    controls = {}
    for label, carbon, oxygen in (("C3_O3_A", "C3'", "O3'"), ("C5_O5_A", "C5'", "O5'")):
        lengths = [math.dist(atoms[carbon], atoms[oxygen]) for atoms in original.values()]
        controls[label] = [min(lengths), max(lengths)]
    attachments = []
    for join in joins:
        if join["conserved"]:
            continue
        row = {k: join[k] for k in ("target_edge", "C3_O3_A", "C5_O5_A", "O3_P_A")}
        row["outside_parent_range"] = [k for k, (low, high) in controls.items()
                                       if not low - .001 <= row[k] <= high + .001]
        attachments.append(row)
    return {"schema":"nasolve.terminal-path-seed/1", "status":"COORDINATE_SEED_FOR_LOCAL_REBUILD",
            "parent_sha256":assessment["parent"]["sha256"], "assessment":{"path":"evidence/doctor.json",
                "sha256":file_sha256(evidence/"doctor.json")}, "candidate":chosen, "source_five_prime":ends,
            "target_five_prime": dict.fromkeys(target, "OH"), "source_inventory":inventory,
            "noncomplementary_target_pairs":paths["noncomplementary_target_pairs"], "sites":records,
            "restored_bridges":bridges, "written_joins":joins, "sugar_issues":sugar_issues,
            "parent_attachment_ranges_A": controls, "new_junction_attachments": attachments,
            "fixed_C1_count": len(records), "scattering": {"occupancy": 1., "isotropic_B_A2": 40.},
            "written_model":{"path":output.name,"sha256":file_sha256(output)}, "adopted":False}


def build_path_seed(doctor_path, candidate, out):
    out, doctor_path = Path(out), Path(doctor_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    lock = exclusive_lock(out.parent / ("." + out.name + ".path-seed.lock")) if os.name == "posix" else nullcontext()
    with lock, TemporaryDirectory(dir=out.parent) as temp:
        if out.exists() or out.is_symlink():
            raise ValueError("Choose a new path-seed output directory")
        stage = Path(temp)/"trial"
        stage.mkdir()
        evidence = stage/"evidence"
        assessment, paths = _replay(doctor_path, evidence)
        result = _write_seed(stage, evidence, assessment, paths, candidate)
        _write_json(stage/"path-seed.json", result)
        if out.exists() or out.is_symlink():
            raise ValueError("Destination appeared during path construction")
        stage.rename(out)
    return result
