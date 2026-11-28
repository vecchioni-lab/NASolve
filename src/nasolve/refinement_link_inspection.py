"""Inspect explicitly applied chemical links in a Phenix file pair or a saved round."""
from collections import defaultdict
from pathlib import Path

from .checkpoints import CheckpointError, _ref_path, registry_path, resolve_checkpoint
from .cif_doctor_run import _checked_registry, _final_geometry, _require_registry_unchanged, _require_unchanged
from .refinement_inputs import _bound_path
from .refinement_link_geometry import (_preflight_models, _stage_summary, checked_round_execution,
                                       read_prepared_link_geometry)


def _round_link_inputs(run, request, links):
    """Bind the named files to their positions in the native command's verified input list."""
    recorded = defaultdict(list)
    for index, ref in enumerate(request["inputs"]):
        if ref.get("anchor") == "run":
            recorded[ref["relative_path"]].append((index, ref))
    inputs, paths = [], []
    for pair in links:
        entry, resolved = {}, []
        for role, value in zip(("cif", "phil"), pair, strict=True):
            path = Path(value).expanduser()
            if path.is_absolute():
                if not path.is_relative_to(run):
                    raise CheckpointError("The selected link file is outside the numbered run")
                path = path.relative_to(run)
            matches = recorded.get(path.as_posix(), [])
            if len(matches) != 1 or ".." in path.parts:
                raise CheckpointError(f"Expected one frozen refinement input for {path}")
            index, ref = matches[0]
            resolved.append(_bound_path(ref, "applied link " + role, run))
            entry[role] = dict(request_index=index, anchor="run", relative_path=path.as_posix(), sha256=ref["sha256"])
        inputs.append(entry)
        paths.append(tuple(resolved))
    return inputs, paths


def inspect_link_restraints(source, links, *, geometry=None, checkpoint=None, preparation_model=None):
    """Compare link definitions, atom selections and native output at their written precision."""
    from .refinement_cif_links import read_refined_cif_links

    source = Path(source).expanduser()
    if not links:
        raise ValueError("At least one link dictionary and its atom-selection PHIL are required")
    report = dict(schema_version=1, policy_id="phenix-applied-link-inspection-v1", stages={},
                  review_reasons=[], automatic_adoption=False)
    stages = report["stages"]
    if checkpoint is None:
        if source.is_dir() or source.name == "report.json":
            raise ValueError("A numbered run requires its exact --checkpoint")
        if geometry is None:
            raise ValueError("Supply the matching --geometry for a written PDB")
        stages["refined"] = read_refined_cif_links(source, geometry, links, preparation_model=preparation_model)
    else:
        if geometry is not None or preparation_model is not None:
            raise ValueError("The named checkpoint supplies its own geometry and entrance model")
        run, registry, verified, report_ref, registry_ref = _checked_registry(source, preparations=True)
        record = resolve_checkpoint(registry, checkpoint)
        execution = checked_round_execution(run, record)
        if execution is None:
            raise CheckpointError("This checkpoint has no recorded native refinement input list")
        native, request = execution
        sources, paths = _round_link_inputs(run, request, links)
        report["checkpoint"] = dict(id=record["id"], parent=record["parent"], link_inputs=sources)
        if len(request["inputs"]) < 2:
            raise CheckpointError("The recorded native refinement has no entrance model")
        entrance_ref = request["inputs"][1]
        entrance = _bound_path(entrance_ref, "refinement entrance model", run)
        initial = _preflight_models(run, record["id"], native, request)
        final_geo = _final_geometry(run, record)
        final = None
        if final_geo is not None and record.get("model"):
            final = ((_ref_path(record["model"], "refined model", run), record["model"]), final_geo)

        from .refinement_chemistry import _preparation_context
        context = _preparation_context(run, registry, verified, record)
        for stage, files in (("preflight", initial), ("refined", final)):
            if files is None:
                stages[stage] = None
                report["review_reasons"].append(f"No recorded {stage} geometry")
                continue
            (model, model_ref), (geo, geo_ref) = files
            if context is None:
                forces = read_refined_cif_links(model, geo, paths, preparation_model=entrance)
            else:
                backbone = read_prepared_link_geometry(context, model, geo, link_inputs=paths, link_model=entrance,
                                                       allow_unassessed=True)
                forces = backbone["cif_link_restraints"]
                forces["prepared_backbone"] = dict(_stage_summary(backbone), checkpoint=context[1])
                if backbone["status"] != "MATCH":
                    report["review_reasons"].append(f"The {stage} backbone needs review against its preparation")
            stages[stage] = forces
            if (forces["model_sha256"] != model_ref["sha256"] or forces["geometry_sha256"] != geo_ref["sha256"]
                    or forces["preparation_model_sha256"] != entrance_ref["sha256"]):
                raise CheckpointError(f"{stage.capitalize()} link evidence differs from the recorded inputs")
            for observed, expected in zip(forces["inputs"], sources, strict=True):
                if any(observed[k + "_sha256"] != expected[k]["sha256"] for k in ("cif", "phil")):
                    raise CheckpointError("Applied link inputs differ from the recorded refinement")
            _require_unchanged(model, model_ref)
            _require_unchanged(geo, geo_ref)
        _require_unchanged(entrance, entrance_ref)
        for pair, descriptors in zip(paths, sources, strict=True):
            for path, role in zip(pair, ("cif", "phil"), strict=True):
                _require_unchanged(path, descriptors[role])
        _require_unchanged(run / "report.json", report_ref)
        _require_registry_unchanged(registry_path(run), registry_ref)
    for stage, forces in stages.items():
        if forces is not None and forces["status"] != "MATCH":
            report["review_reasons"].append(f"The {stage} link assignment or its measured restraints need review")
    report["status"] = "REVIEW" if report["review_reasons"] else "MATCH"
    return report
