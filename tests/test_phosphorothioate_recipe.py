"""Ordinary mutation cards retain both signed strand links after moving a numbered run."""
import json
import re
import shutil
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest

from nasolve.automr import AutoMRInputError, _post_mr_plan, prepare_automr
from nasolve.automr_input import format_intent, read_intent, resolve_automr_input
from .helpers import make_dataset, pdb_record
from .test_cif_phosphorothioate_sites import CODE, case


def recipe_card(tmp_path):
    dataset = make_dataset(tmp_path / "original")
    chemistry = dataset / "chemistry"
    chemistry.mkdir()
    (source, reference, _, _), options = case(chemistry)
    (dataset / "search.pdb").write_text("".join(
        pdb_record("ATOM", i, "P", code, "D", i) for i, code in [(3, "DG"), (4, "DA"), (5, "DT")]
    ) + "END\n")
    body = {"schema_version": 1, "components": {CODE: {
        "source": source.name, "reference": reference.name,
        "sites": {"D:4": {"hand": options["hands"]["D:4"], "incoming_site": "D:3", "outgoing_site": "D:5"}},
        "links": [[cif.name, phil.name] for cif, phil in options["link_inputs"]],
    }}}
    recipe = chemistry / "recipe.json"
    recipe.write_bytes(b"  " + json.dumps(body, indent=1).encode() + b"\r\n")
    card = dataset / "nasolve.txt"
    card.write_text(f"[automr]\nmode = nonstandard\nphosphorothioate_recipe = chemistry/recipe.json\n"
                    f"[mutations]\nD:4 = {CODE}\n")
    return dataset, recipe, body


def prepare(dataset, **kwargs):
    return prepare_automr(dataset, valid_ligand_codes={CODE, "DA", "DG", "DT"}, **kwargs)


def test_numbered_run_owns_the_original_declaration_and_reopens_after_relocation(tmp_path):
    dataset, original, body = recipe_card(tmp_path)
    original_bytes = original.read_bytes()
    result = prepare(dataset)
    from nasolve.phosphorothioate_recipe import (
        bound_phosphorothioate_closure, frozen_phosphorothioate_inputs, phosphorothioate_manifest_path,
    )
    report = json.loads(result.report_path.read_text())
    ref = report["post_mr_plan"]["phosphorothioate_recipe"]
    assert ref["anchor"] == "run" and phosphorothioate_manifest_path(ref) == "Model/phosphorothioate/manifest.json"
    moved = tmp_path / "relocated" / "run_001"
    moved.parent.mkdir()
    result.run_directory.rename(moved)
    shutil.rmtree(dataset)
    assert not result.run_directory.exists() and not original.exists()
    manifest = moved / ref["relative_path"]
    assert sha256(manifest.read_bytes()).hexdigest() == ref["sha256"]
    assert (manifest.parent / "recipe.json").read_bytes() == original_bytes
    inputs = frozen_phosphorothioate_inputs(moved, report)
    reopened, files = bound_phosphorothioate_closure(manifest.parent, ref["sha256"])
    assert reopened == inputs and files["recipe.json"] == original_bytes
    component = inputs[CODE]
    assert component["hands"] == {"D:4": body["components"][CODE]["sites"]["D:4"]["hand"]}
    assert component["contexts"] == [dict(site="D:4", five_prime_state="linked", three_prime_state="linked",
                                          incoming_site="D:3", outgoing_site="D:5")]
    assert all(path.is_relative_to(moved) for path in (component["source"], component["reference"]))
    assert [pair[1].read_text().split("data_link = ")[1].splitlines()[0] for pair in component["links"]] == ["IN", "OUT"]
    component["source"].write_bytes(component["source"].read_bytes() + b" ")
    with pytest.raises(ValueError, match="digest|checksum|changed"):
        frozen_phosphorothioate_inputs(moved, report)


def test_resolving_a_card_writes_nothing_and_binds_every_file_before_run_allocation(tmp_path):
    dataset, recipe, _ = recipe_card(tmp_path)
    before = sorted(dataset.rglob("*"))
    intent = read_intent(dataset / "nasolve.txt")
    resolved = resolve_automr_input(dataset, intent, valid_ligand_codes={CODE})
    assert "phosphorothioate_recipe = chemistry/recipe.json" in format_intent(resolved)
    assert _post_mr_plan(resolved)["phosphorothioate_recipe"]["anchor"] == "run"
    assert sorted(dataset.rglob("*")) == before
    (recipe.parent / "IN.cif").write_bytes((recipe.parent / "IN.cif").read_bytes() + b"# changed\n")
    with pytest.raises(AutoMRInputError, match="changed"):
        _post_mr_plan(resolved)
    with pytest.raises(AutoMRInputError, match="changed"):
        prepare(dataset, resolved_input=resolved)
    assert not (dataset / "AutoMR").exists()


@pytest.mark.parametrize("defect", ["wrong_target", "omitted_instance", "no_incoming", "reversed_sign", "wrong_edge",
                                    "repeated_link", "duplicate_site", "duplicate_donor", "duplicate_acceptor",
                                    "terminal", "passthrough", "source_escape", "symlink_escape", "wrong_source",
                                    "empty_selector", "different_chain", "selected_neighbour", "path_case"])
def test_refuses_conflicting_or_incomplete_declarations_before_allocating_a_run(tmp_path, defect):
    dataset, recipe, body = recipe_card(tmp_path)
    entry = body["components"][CODE]
    site = entry["sites"]["D:4"]
    card = dataset / "nasolve.txt"
    if defect == "wrong_target":
        card.write_text(card.read_text().replace(f"D:4 = {CODE}", "D:4 = A"))
    elif defect == "omitted_instance":
        card.write_text(card.read_text() + f"D:5 = {CODE}\n")
    elif defect == "no_incoming":
        entry["links"].pop(0)
    elif defect == "reversed_sign":
        site["hand"] = "negative" if site["hand"] == "positive" else "positive"
    elif defect == "wrong_edge":
        site["outgoing_site"] = "D:6"
    elif defect == "repeated_link":
        entry["links"] = entry["links"][:1] * 2
    elif defect == "duplicate_site":
        recipe.write_text(json.dumps(body).replace('"D:4":', '"D:4": {}, "D:4":'))
    elif defect in ("duplicate_donor", "duplicate_acceptor"):
        entry["sites"]["D:8"] = {**site, (
            "outgoing_site" if defect == "duplicate_donor" else "incoming_site"
        ): "D:9"}
        card.write_text(card.read_text() + f"D:8 = {CODE}\n")
    elif defect == "terminal":
        card.write_text(card.read_text().replace("[mutations]", "allow_op3_sites = D:5\n[mutations]"))
    elif defect == "passthrough":
        card.write_text(card.read_text() + "[backbones]\nD:3 = experimental_passthrough\n")
    elif defect == "source_escape":
        entry["source"] = "../outside.cif"
    elif defect == "symlink_escape":
        source = recipe.parent / entry["source"]
        outside = tmp_path / "outside.cif"
        source.rename(outside)
        source.symlink_to(outside)
    elif defect == "wrong_source":
        entry["source"] = entry["reference"]
    elif defect == "empty_selector":
        card.write_text(card.read_text().replace("chemistry/recipe.json", ""))
    elif defect == "different_chain":
        site["incoming_site"] = "A:3"
    elif defect == "selected_neighbour":
        card.write_text(card.read_text() + "D:3 = A\n")
    elif defect == "path_case":
        card.write_text(card.read_text().replace("chemistry/recipe", "Chemistry/recipe"))
    if defect != "duplicate_site":
        recipe.write_text(json.dumps(body))
    with pytest.raises(AutoMRInputError):
        prepare(dataset)
    assert not (dataset / "AutoMR").exists()


@pytest.mark.parametrize("defect", ["plan", "snapshot", "target", "flank_policy", "snapshot_terminal", "alternate_selection"])
def test_missing_or_conflicting_independent_request_is_detected(tmp_path, defect):
    dataset, _, _ = recipe_card(tmp_path)
    if defect == "alternate_selection":
        resolved = resolve_automr_input(dataset, read_intent(dataset / "nasolve.txt"), valid_ligand_codes={CODE})
        dropped = replace(resolved, phosphorothioate_recipe=None)
        with pytest.raises(AutoMRInputError, match="dropped"):
            _post_mr_plan(dropped)
        with pytest.raises(AutoMRInputError):
            prepare(dataset, resolved_input=dropped)
        assert not (dataset / "AutoMR").exists()
        return
    result = prepare(dataset)
    from nasolve.phosphorothioate_recipe import frozen_phosphorothioate_inputs
    report = json.loads(result.report_path.read_text())
    plan = report["post_mr_plan"]
    if defect == "plan":
        del plan["phosphorothioate_recipe"]
    elif defect == "snapshot":
        (result.run_directory / "nasolve.input.txt").write_text("[automr]\n[mutations]\nD:4 = XPS\n")
    elif defect == "target":
        plan["mutations"]["D:4"]["ligand_code"] = "DG"
    elif defect == "flank_policy":
        plan["allow_op3_sites"] = ["D:4"]
    elif defect == "snapshot_terminal":
        snapshot = result.run_directory / "nasolve.input.txt"
        snapshot.write_text(snapshot.read_text().replace("allow_op3_sites = \n", "allow_op3_sites = D:3\n"))
    with pytest.raises(ValueError):
        frozen_phosphorothioate_inputs(result.run_directory, report)


def test_campaign_holds_compound_input_at_planning(tmp_path):
    from nasolve.campaign_stages import CampaignStageError, _frozen_selection
    from nasolve.campaigns import plan_campaign
    dataset, _, _ = recipe_card(tmp_path)
    plan = plan_campaign(dataset.parent)
    record, = plan["datasets"]
    assert record["status"] == "BLOCKED"
    assert "phosphorothioate" in record["diagnostic"] and "individual" in record["diagnostic"]
    assert not (dataset / "AutoMR").exists()
    # A hand-crafted selection cannot strip the hold from its effective or original card.
    record["status"] = "DISCOVERED"
    for omit in (False, True):
        if omit:
            del record["effective_config"]["phosphorothioate_recipe"]
        with pytest.raises(CampaignStageError, match="individual"):
            _frozen_selection(dataset.parent, record, tmp_path / "unused")
    assert not (tmp_path / "unused").exists()


def test_identical_link_definitions_shared_at_two_sites_are_frozen_once(tmp_path):
    from nasolve.phosphorothioate_recipe import frozen_phosphorothioate_inputs, phosphorothioate_closure_files
    dataset, recipe, body = recipe_card(tmp_path)
    entry = body["components"][CODE]
    entry["sites"]["D:14"] = dict(hand=entry["sites"]["D:4"]["hand"], incoming_site="D:13", outgoing_site="D:15")
    for cif, phil in entry["links"].copy():
        same_cif = "second-" + cif
        second_phil = "second-" + phil
        shutil.copyfile(recipe.parent / cif, recipe.parent / same_cif)
        text = (recipe.parent / phil).read_text()
        (recipe.parent / second_phil).write_text(re.sub(r"resseq (\d+)", lambda m: f"resseq {int(m[1])+10}", text))
        entry["links"].append([same_cif, second_phil])
    recipe.write_text(json.dumps(body))
    card = dataset / "nasolve.txt"
    card.write_text(card.read_text().replace("[mutations]", "allow_op3_sites = D:3\n[mutations]") + f"D:14 = {CODE}\n")
    model = dataset / "search.pdb"
    model.write_text(model.read_text().replace("END", "".join(
        pdb_record("ATOM", i, "P", code, "D", i) for i, code in [(13, "DG"), (14, "DA"), (15, "DT")]
    ) + "END"))
    result = prepare(dataset)
    report = json.loads(result.report_path.read_text())
    inputs = frozen_phosphorothioate_inputs(result.run_directory, report)[CODE]
    assert set(inputs["hands"]) == {"D:4", "D:14"}
    assert [pair[0] for pair in inputs["links"][:2]] == [pair[0] for pair in inputs["links"][2:]]
    ref = report["post_mr_plan"]["phosphorothioate_recipe"]
    root = (result.run_directory / ref["relative_path"]).parent
    assert len(phosphorothioate_closure_files(root, ref["sha256"])) == 10


def test_documented_card_layout_and_six_file_names_resolve_for_a_synthetic_component(tmp_path):
    from nasolve.phosphorothioate_recipe import frozen_phosphorothioate_inputs
    dataset, recipe, original = recipe_card(tmp_path)
    guide = (Path(__file__).parents[1] / "README.md").read_text()
    example = guide.split("### Declare an internal phosphorothioate\n", 1)[1].split("\n## ", 1)[0]
    card = re.search(r"```ini\n(.*?)```", example, re.DOTALL)[1]
    body = re.search(r"```json\n(.*?)```", example, re.DOTALL)[1]
    document = json.loads(body)
    declared = document["components"].pop("AS")
    document["components"][CODE] = declared
    fixture = original["components"][CODE]
    ingredients = [(fixture[key], declared[key]) for key in ("source", "reference")]
    for old_link, link in zip(fixture["links"], declared["links"], strict=True):
        ingredients.extend(zip(old_link, link, strict=True))
    for old, new in ingredients:
        shutil.copyfile(recipe.parent / old, recipe.parent / new)
    card_path = dataset / "nasolve.txt"
    card_path.write_text(card)
    assert read_intent(card_path).mutations == {"D:4": "AS"}
    card_path.write_text(card.replace("D:4 = AS", f"D:4 = {CODE}"))
    recipe.write_text(json.dumps(document))
    result = prepare(dataset)
    report = json.loads(result.report_path.read_text())
    loaded = frozen_phosphorothioate_inputs(result.run_directory, report)
    assert loaded[CODE]["hands"] == {"D:4": "positive"} and len(loaded[CODE]["links"]) == 2


def test_oxygen_only_legacy_run_requires_no_new_chemical_files(tmp_path):
    from nasolve.phosphorothioate_recipe import frozen_phosphorothioate_inputs
    dataset = make_dataset(tmp_path / "ordinary")
    preflight = prepare_automr(dataset, valid_ligand_codes={"DA", "DC"})
    report = json.loads(preflight.report_path.read_text())
    assert not (preflight.run_directory / "Model" / "phosphorothioate").exists()
    assert "phosphorothioate_recipe" not in report["post_mr_plan"]
    assert "phosphorothioate" not in (preflight.run_directory / "nasolve.input.txt").read_text()
    assert frozen_phosphorothioate_inputs(preflight.run_directory, report) == {}


@pytest.mark.parametrize("change", [{"size": True}, {"size": 0}, {"sha256": "A" * 64}, {"sha256": "a" * 63},
                                    {"anchor": "dataset"}, {"relative_path": "../manifest.json"}, {"extra": 1}])
def test_manifest_reference_has_one_run_location_and_a_precise_pin(change):
    from nasolve.phosphorothioate_recipe import phosphorothioate_manifest_path
    ref = {"anchor": "run", "relative_path": "Model/phosphorothioate/manifest.json", "size": 32, "sha256": "a" * 64}
    with pytest.raises(ValueError):
        phosphorothioate_manifest_path({**ref, **change})
