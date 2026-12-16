"""Resolve an explicit junction review into the existing checked phosphate request."""
from dataclasses import replace
from hashlib import sha256
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

from . import refinement_phosphate as phosphate
from .cif_geometry_report_replay import _exact
from .cif_phosphate_continuation import RegisteredContinuation, inspect_registered_backbone
from .cif_phosphate_runtime import RegisteredPhosphateRuntime
from .topostitch_preview import _json


def _pine_group(root, stage, source_hash):
    from .pre_mr_pose import report_bytes
    from .topostitch_recut_bundle import load_relabel_preview

    preview = load_relabel_preview(root)

    if preview["source_model_sha256"] != source_hash:
        raise ValueError("Pine preview must describe the named starting checkpoint")
    def verified(name):
        raw = (root / (name + ".json")).read_bytes()
        if sha256(raw).hexdigest() != preview["artifacts"][name]["sha256"]:
            raise ValueError("Pine registration changed during replay")
        return raw

    proposal = _json(verified("proposal"))
    declarations = proposal.get("backbone_continuations")
    if not declarations or proposal["extra_edges"]:
        raise ValueError("Require explicit backbone continuations and no extra edges in the Pine preview")
    for name in ("registration", "discovery"):
        (stage / (name + ".json")).write_bytes(verified(name))
    (stage / "continuations.json").write_bytes(report_bytes(declarations))
    return declarations


def _check_boundaries(stage, declarations):
    routes = _json((stage / "discovery.json").read_bytes())["strands"]
    for boundary, index, role in (("three_prime_boundary", -1, "source_site"),
                                  ("five_prime_boundary", 0, "target_site")):
        endpoints = {r["sites"][index] for r in routes if r[boundary] == "representation"}
        if endpoints != {row[role] for row in declarations}:
            raise ValueError("Every representation end must have a declared partner. Review the cut before refinement")


def _check_seams(review):
    """Require three measured physical copies of each nonterminal strand step."""
    from .pre_mr_assembly import _selected_images
    from .pre_mr_junctions import _continuation_groups

    ops = review.get("operators")
    if not isinstance(ops, list) or len(ops) != 3:
        raise ValueError("Choose a complete threefold image with premr junctions --generator first")
    if (review["role"] != "placement_review" or review["native_refinement_run"] is not False
            or review["cut_protection"]["boundary_conflicts"]
            or ops != _selected_images(review["images"], ops[1])[0]):
        raise ValueError("Require a reviewed junction placement with unchanged images and no cut conflicts")
    seams = review["physical_seams"]
    complete, incomplete, declarations = _continuation_groups(seams)
    if (not complete or incomplete or review["incomplete_continuations"] or review["unmeasurable_seams"]
            or not _exact(complete, review["complete_continuations"])):
        raise ValueError("Need complete measured junctions in all three copies. Inspect partial or mixed ends separately")
    used = set()
    for edge in seams:
        strand, position = edge["from"].split(":")
        number = int(position)
        start, end = review["physical_ends"][strand]
        last = int(end.split(":")[1])
        i, j, step = (edge[k] for k in ("source_image", "target_image", "image_step"))
        if (start != f"{strand}:1" or end != f"{strand}:{last}" or not 1 <= number < last
                or edge["from"] != f"{strand}:{number}" or edge["from"] in used
                or edge["to"] != f"{strand}:{number+1}" or edge["status"] != "measured"
                or any(type(v) is not int or v not in range(3) for v in (i, j, step))
                or not step or (i+step) % 3 != j or edge["operator"] != ops[step]):
            raise ValueError("The physical seam must be a unique consecutive link in the chosen image, never a nick")
        used.add(edge["from"])
    return declarations


def _handoff(path, run, parent, source, stage):
    """Recover the registration held in a ranked slice transfer, which has no loose trio."""
    from .checkpoints import inherited_paths
    from .pre_mr_checkpoint_geometry import _physical_links
    from .pre_mr_handoff import _received_record, received_selection
    from .pre_mr_junctions import _registered_inputs
    from .run_context import resolve_artifact_path

    report = _json((run / "report.json").read_bytes())
    record = _received_record(report, run)
    phaser = report["execution"]["phaser"]
    if (record["schema"] != "nasolve.pre-mr-handoff/2"
            or resolve_artifact_path(phaser["imported_placement"], run) != path.resolve()
            or resolve_artifact_path(phaser["solution_pdb"], run) is None
            or resolve_artifact_path(phaser["solution_mtz"], run) is None
            or not _exact(record, _json(path.read_bytes()))):
        raise ValueError("Use the original drawing-slice handoff of this run")
    received_selection(report, run, inherited_paths(parent, run)["observations"])
    design, review = (record["chemistry"][key] for key in ("design", "junctions"))
    _check_seams(review)
    links = [e for e in _physical_links(design) if e["image_step"]]
    seams = review["physical_seams"]
    keys = ("from", "to", "source_site", "target_site", "source_image", "target_image", "image_step")
    if (not _exact(design["ends"], review["physical_ends"])
            or sorted(tuple(e[k] for k in keys) for e in links) != sorted(tuple(e[k] for k in keys) for e in seams)):
        raise ValueError("The declared junctions disagree with the physical drawing")
    _registered_inputs(source, review["measured_model_sha256"], design, seams, stage)
    return review


def _birch_group(review, source, stage):
    declarations = _check_seams(review)
    if not _exact(_json((stage / "continuations.json").read_bytes()), declarations):
        raise ValueError("The continuation list differs from the complete physical junctions")
    observations = inspect_registered_backbone(source, *(stage / (n + ".json") for n in phosphate._SOURCE_NAMES))
    for row in observations:
        edge = row["registered_continuation"]
        if (row["model_sha256"] != review["measured_model_sha256"]
                or edge["registered_graph_sha256"] != review["registered_graph_sha256"]
                or edge["measurement_status"] != "MEASURED"):
            raise ValueError("Junctions need the exact measured model, registered graph and resolved endpoints")
        group = review["complete_continuations"][edge["continuation_id"] - 1]
        for item in review["physical_seams"]:
            if [item["from"], item["to"]] in group["represented_edges"]:
                if not isclose(row["distance_A"], item["distance_A"], abs_tol=1e-7, rel_tol=0):
                    raise ValueError("The source-image distance differs from the measured junction")
    return declarations


def prepare_junctions(run, registry, parent, choice, **native):
    """Keep the ordinary ancestry, source snapshots, force and native-receipt gates."""
    from .topostitch_recut_bundle import bind_recut_phosphates

    path = choice.junctions.expanduser()
    raw = path.read_bytes()
    source = phosphate._bound_path(parent["model"], "junction starting model", run)
    inherited = phosphate._prior_intent(run, registry, parent)
    plain = replace(choice, junctions=None)
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        pine = path.name == "preview.json"
        if pine:
            definitions = _pine_group(path.parent, stage, parent["model"]["sha256"])
        elif path.name in ("junctions.json", "premr-placement.json"):
            if inherited is not None:
                raise ValueError("This branch already has registered phosphates. Continue with --native-receipt alone")
            if path.name == "premr-placement.json":
                review = _handoff(path, run, parent, source, stage)
            else:
                review = _json(raw)
                for name in phosphate._SOURCE_NAMES:
                    filename = name + ".json"
                    (stage / filename).write_bytes((path.parent / filename).read_bytes())
            if review.get("schema") not in ("nasolve.pre-mr-junctions/1", "nasolve.pre-mr-junctions/2"):
                raise ValueError("Require the original premr junctions review")
            definitions = _birch_group(review, source, stage)
        else:
            raise ValueError("Give junctions.json, this run's premr-placement.json or a Pine preview.json")
        _check_boundaries(stage, definitions)
        if inherited is None:
            ids = phosphate._ordered_ids([row["continuation_id"] for row in definitions])
            group = RegisteredContinuation(ids[0], *(stage / (n + ".json") for n in phosphate._SOURCE_NAMES))
            plain = replace(plain, registered=group, additional_ids=ids[1:])
        intent = phosphate.prepare_intent(run, registry, parent, plain, **native)
        if pine:
            bind_recut_phosphates(path.parent, phosphate._inspections(intent),
                                  expected_receipt_sha256=sha256(raw).hexdigest(),
                                  group_checker=RegisteredPhosphateRuntime.check_group)
        if path.read_bytes() != raw:
            raise ValueError("The junction review changed during registration")
        return intent
