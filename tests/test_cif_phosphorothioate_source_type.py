"""Keep the chemical source's linking type in new ordinary sulfur dictionaries."""
from hashlib import sha256
import json
import shutil

import pytest

from nasolve.cif_dictionary_sites import read_dictionary_sites
from nasolve.cif_internal_phosphorothioate import prepare_internal_phosphorothioate
from nasolve.cif_linked_preparation import _render, component_values
from nasolve.cif_postmr_request import initialize_postmr_dictionary_request
from tests.test_cif_complete_request import case
from tests.test_cif_phosphorothioate_preparation import prepare, public_inputs
from tests.test_cif_phosphorothioate_sites import CODE, case as sulfur_case
from tests.test_phosphorothioate_audit import model_case


POLICY = "cif-phosphorothioate-source-linking-type-v1"
HISTORICAL = "2a2312dd3b281deda200f4571851d3c2bf70671dbcd81bdd6d696a094c0e68c3"


def test_new_ordinary_request_selects_source_type_and_reopens(case, tmp_path):
    owner, args, output, sdk, _, generation, _ = case
    inputs = tmp_path / "sulfur"
    inputs.mkdir()
    model, authority = model_case(inputs)
    shutil.copyfile(authority[CODE]["source"], tmp_path / "data" / "ligands" / (CODE + ".cif"))
    report = {"post_mr_plan": {"allow_op3_sites": ["A:1"], "phosphorothioate_recipe": {
        "anchor": "run", "relative_path": "Model/phosphorothioate/manifest.json",
        "sha256": "a" * 64, "size": 100}}}
    request = initialize_postmr_dictionary_request(
        model, report, [{"code": CODE, "generation": next(iter(generation.values()))}],
        tmp_path / "ordinary-sources", output, consumer=args["consumer"],
        data_root=tmp_path / "data", ready_set_executable=sdk.executables["phenix.ready_set"],
        supplementary_phils=[], phosphorothioates=authority)
    reaction = request["configuration"]["controls"]["sites"][CODE]["phosphorothioate_reaction"]
    assert reaction["component_type_policy"] == POLICY
    reference = output / "inputs" / reaction["reference"]
    assert reference.read_bytes() == authority[CODE]["reference"].read_bytes()
    moved = tmp_path / "relocated-request"
    output.rename(moved)
    shutil.rmtree(inputs)
    assert owner.inspect_dictionary_request(moved)["availability"] == "AVAILABLE"


def test_projected_dictionary_replays_its_frozen_representation(tmp_path):
    inputs = tmp_path / "inputs"
    component, common = public_inputs(inputs)
    for label in ("historic", "current"):
        if label == "current":
            component["phosphorothioate_reaction"]["component_type_policy"] = POLICY
        prepare("site", component, common, tmp_path / label)
    shutil.rmtree(inputs)
    histories = {}
    for name in ("historic", "current"):
        root = tmp_path / (name + "-moved")
        (tmp_path / name).rename(root)
        result = read_dictionary_sites(root)
        cif, code = result["projections"]["D:4"]
        assert code == CODE
        assert cif.read_bytes() == (root / "prepared" / "base_dictionary.cif").read_bytes()
        histories[name] = cif
    old, new = histories["historic"], histories["current"]
    assert sha256(old.read_bytes()).hexdigest() == HISTORICAL
    assert old.read_bytes().split(b"data_comp_XPS\n", 1)[1] == new.read_bytes().split(b"data_comp_XPS\n", 1)[1]
    expected = component_values(old, CODE)
    assert "_chem_comp.type" not in expected and expected["_chem_comp.group"] == ["NON-POLYMER"]
    assert component_values(new, CODE) == {**expected, "_chem_comp.type": ["DNA LINKING"]}
    receipt_path = tmp_path / "current-moved" / "site_receipt.json"
    receipt = json.loads(receipt_path.read_bytes())
    del receipt["phosphorothioate_reaction"]["component_type_policy"]
    receipt_path.write_text(json.dumps(receipt))
    with pytest.raises(ValueError, match="replay"):
        read_dictionary_sites(receipt_path.parent)


@pytest.mark.parametrize("n_type,accepted", [("DNA linking", True), ("RNA LINKING", False)])
def test_source_type_cannot_hide_an_incompatible_numerical_class(tmp_path, n_type, accepted):
    (source, reference, _, _), _ = sulfur_case(tmp_path)
    values = component_values(reference, CODE)
    values["_chem_comp.type"] = [n_type]
    reference.write_text(_render(values, CODE))
    destination = tmp_path / "internal.cif"
    result = prepare_internal_phosphorothioate(source, reference, CODE, output=destination,
                                               component_type_policy=POLICY)
    if accepted:
        assert result["status"] == "PREPARED"
        assert component_values(destination, CODE)["_chem_comp.type"] == ["DNA LINKING"]
    else:
        assert result["status"] == "REVIEW" and not destination.exists()
        assert any("classification" in reason for reason in result["review_reasons"])


def test_second_component_table_cannot_conceal_a_contradictory_linking_type(tmp_path):
    (source, reference, _, _), _ = sulfur_case(tmp_path)
    values = component_values(reference, CODE)
    values["_chem_comp.type"] = ["DNA LINKING"]
    text = _render(values, CODE)
    block = "data_comp_" + CODE + "\n"
    assert text.count(block) == 1
    reference.write_text(text.replace(block, block + "_chem_comp.type 'RNA LINKING'\n"))
    result = prepare_internal_phosphorothioate(source, reference, CODE, component_type_policy=POLICY)
    assert result["status"] == "REVIEW" and "cif_text" not in result
    assert any("unambiguous" in reason for reason in result["review_reasons"])
