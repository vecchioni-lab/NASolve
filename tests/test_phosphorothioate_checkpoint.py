"""Coordinate checkpoints remeasure the phosphorus hand using the signed, run-local recipe."""
from hashlib import sha256
import json
from pathlib import Path
import shutil

import pytest

from nasolve.autorefine import AutoRefineError, validate_refined_model
from nasolve.checkpoints import (
    CheckpointError, add_checkpoint, initialize_registry, registry_path, save_registry, select_checkpoint,
)
from nasolve.cif_model_context import derive_prepared_model_context, prepared_model_topology
from nasolve.phosphorothioate_recipe import frozen_phosphorothioate_inputs, resolve_phosphorothioate_recipe

from .test_checkpoints import make_checkpoint_run
from .test_phosphorothioate_audit import CODE, find, model_case, moved, xyz


def sulfur_run(tmp_path):
    run = make_checkpoint_run(tmp_path)
    dataset = run.parent.parent
    chemistry = dataset / "chemistry"
    chemistry.mkdir()
    candidate, sources = model_case(chemistry)
    sulfur = sources[CODE]
    selector = "chemistry/recipe.json"
    recipe = {
        "schema_version": 1,
        "components": {CODE: {
            "source": sulfur["source"].name,
            "reference": sulfur["reference"].name,
            "links": [[cif.name, phil.name] for cif, phil in sulfur["links"]],
            "sites": {"D:4": {"hand": sulfur["hands"]["D:4"], "incoming_site": "D:3", "outgoing_site": "D:5"}},
        }},
    }
    (dataset / selector).write_text(json.dumps(recipe))
    (run / "nasolve.input.txt").write_text(
        "[automr]\nmode = nonstandard\nallow_op3_sites = A:1\n"
        f"phosphorothioate_recipe = {selector}\n[mutations]\nD:4 = {CODE}\n"
    )
    closure = resolve_phosphorothioate_recipe(dataset, selector, {"D:4": CODE}, ("A:1",), {})
    (run / "Model").mkdir()
    report = json.loads((run / "report.json").read_bytes())
    report["post_mr_plan"] = {
        "allow_op3_sites": ["A:1"],
        "phosphorothioate_recipe": closure.freeze(run),
        "mutations": {"D:4": {"requested": CODE, "ligand_code": CODE}},
    }
    model = Path(report["postmr"]["prepared_model"])
    shutil.copyfile(candidate, model)
    report["postmr"]["prepared_sha256"] = sha256(model.read_bytes()).hexdigest()
    context = derive_prepared_model_context(
        model, report, [CODE], phosphorothioates=frozen_phosphorothioate_inputs(run, report),
    )
    report["postmr"]["checked_model_topology"] = prepared_model_topology(context, model=model)
    (run / "report.json").write_text(json.dumps(report))
    return run, model, report


def translate(source, destination):
    lines = source.read_text().splitlines(keepends=True)
    for index, line in enumerate(lines):
        if line.startswith(("ATOM  ", "HETATM")):
            lines[index] = line[:30] + f"{float(line[30:38]) + 0.2:8.3f}" + line[38:]
    destination.write_text("".join(lines))


def reverse_sulfur(model):
    lines = model.read_text().splitlines(keepends=True)
    oxygen, sulfur = [find(lines, 4, name) for name in ("OP1", "S2P")]
    lines[sulfur], lines[oxygen] = moved(lines[sulfur], xyz(lines[oxygen])), moved(lines[oxygen], xyz(lines[sulfur]))
    model.write_text("".join(lines))


def test_both_run_keywords_reopen_the_same_frozen_phosphorus(tmp_path):
    from nasolve.ligand_profiles import validate_model_phosphate_policy
    from nasolve.phosphate import PhosphateError

    run, model, report = sulfur_run(tmp_path)
    by_run = validate_model_phosphate_policy(model, report, run=run)
    by_directory = validate_model_phosphate_policy(model, report, run_directory=run)
    assert by_directory == by_run
    assert validate_model_phosphate_policy(model, report, run=run, run_directory=run) == by_run
    with pytest.raises(PhosphateError, match="two different host runs"):
        validate_model_phosphate_policy(model, report, run=run, run_directory=tmp_path)


def test_relocated_root_and_manual_and_refined_coordinates_reuse_frozen_sources(tmp_path):
    run, model, report = sulfur_run(tmp_path)
    dataset = run.parent.parent
    relative = model.relative_to(run)
    destination = tmp_path / "moved" / "dataset"
    destination.parent.mkdir()
    dataset.rename(destination)
    assert not dataset.exists()
    run = destination / "AutoMR/run_001"
    shutil.rmtree(destination / "chemistry")

    _, registry = initialize_registry(run)
    assert registry["current"] == "postmr"
    edited = tmp_path / "editor.pdb"
    translate(run / relative, edited)
    readback = validate_refined_model(edited, report, run=run)["phosphate_policy"]
    assert readback["input_sha256"] == sha256(edited.read_bytes()).hexdigest()
    site, = [row for row in readback["checked"] if row["site"] == "D:4"]
    assert (site["incoming_site"], site["outgoing_site"]) == ("D:3", "D:5")
    assert site["chemistry"] == report["postmr"]["checked_model_topology"]["phosphorothioate_sites"]["D:4"]
    manual = add_checkpoint(run, name="shifted", model=edited)
    assert select_checkpoint(run, manual.checkpoint_id).model.read_bytes() == edited.read_bytes()
    reverse_sulfur(edited)
    with pytest.raises(AutoRefineError, match="phosphate"):
        validate_refined_model(edited, report, run=run)
    with pytest.raises(CheckpointError, match="phosphate"):
        add_checkpoint(run, name="wrong hand", model=edited)
    assert not (run / "AutoRefine/Checkpoints/manual-002").exists()


@pytest.mark.parametrize(("fault", "reason"), [
    ("no_run", "host run"),
    ("drop_plan_and_topology", "run-local phosphorothioate reference"),
    ("no_topology", "schema 2 checked model topology"),
    ("v1_topology", "schema 2 checked model topology"),
    ("changed_source", "checksum"),
    ("changed_topology_request", "frozen run intent"),
    ("changed_request_number_type", "frozen run intent"),
])
def test_dropped_or_changed_authority_cannot_reopen_even_with_identical_coordinates(tmp_path, fault, reason):
    run, model, report = sulfur_run(tmp_path)
    topology = report["postmr"]["checked_model_topology"]
    if fault == "drop_plan_and_topology":
        report["post_mr_plan"].pop("phosphorothioate_recipe")
        report["postmr"].pop("checked_model_topology")
    elif fault == "no_topology":
        report["postmr"].pop("checked_model_topology")
    elif fault == "v1_topology":
        topology["schema_version"] = 1
    elif fault == "changed_source":
        path = frozen_phosphorothioate_inputs(run, report)[CODE]["source"]
        path.write_bytes(path.read_bytes() + b"\n")
    elif fault == "changed_topology_request":
        topology["intent"]["post_mr_plan"]["phosphorothioate_recipe"]["sha256"] = "8" * 64
    elif fault == "changed_request_number_type":
        pin = topology["intent"]["post_mr_plan"]["phosphorothioate_recipe"]
        pin["size"] = float(pin["size"])
    with pytest.raises(AutoRefineError, match=reason):
        validate_refined_model(model, report, run=None if fault == "no_run" else run)


@pytest.mark.parametrize("kind", ["manual", "refinement"])
def test_reusable_child_requires_its_own_chemistry_remeasurement(tmp_path, kind):
    run, model, _ = sulfur_run(tmp_path)
    child = add_checkpoint(run, name="candidate", model=model)
    _, registry = initialize_registry(run)
    node = next(row for row in registry["checkpoints"] if row["id"] == child.checkpoint_id)
    reverse_sulfur(child.model)
    node["kind"] = kind
    node["model"]["sha256"] = sha256(child.model.read_bytes()).hexdigest()
    if kind == "refinement":
        node["id"] = "refine-001"
        node["status"] = "SUCCESS"
        registry["bookmarks"]["candidate"] = node["id"]
    save_registry(run, registry)
    before = registry_path(run).read_bytes()
    with pytest.raises(CheckpointError, match="occupied coordinates disagree with the supplied chiral"):
        select_checkpoint(run, "candidate")
    assert registry_path(run).read_bytes() == before
