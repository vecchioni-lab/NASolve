"""Freeze explicit work-only search packets and previously recorded native runs."""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

from .automr_input import read_sequence_file
from .campaign_records import path_in
from .model_assessment import file_sha256
from .pre_mr import prepare_search, verify_search
from .pre_mr_batch import _request
from .pre_mr_handoff import _whole_model
from .pre_mr_placements import _run_folder, read_numbered_search


def read_batch(root):
    request = path_in(root, "request.json")
    result = json.loads(path_in(root, "batch.json").read_bytes())
    if (result.get("schema") != "nasolve.premr-drawing-batch-result/1"
            or result.get("status") not in ("PREPARED", "REVIEW") or result.get("request") != {
                "path": "request.json", "sha256": file_sha256(request)}):
        raise ValueError("A finished drawing batch with its original request is required.")
    specs = _request(request.read_bytes())
    rows = result["datasets"]
    if [r["id"] for r in rows] != [spec["id"] for spec in specs]:
        raise ValueError("The batch rows differ from the declared drawing experiments.")
    return list(zip(specs, rows, strict=True))


def copy_packet(source, dest):
    """Copy only the input files proven by the ordinary PreMR reader."""
    source = Path(source).resolve(strict=True)
    setup = verify_search(source)
    if not setup.get("work_selection"):
        raise ValueError("The source packet must retain the original integer Free R selection.")
    dest.mkdir(parents=True)
    refs = [setup["target"], setup["work_mtz"], setup["parameters"],
            *(body["model"] for body in setup["bodies"]), *setup.get("sources", {}).values()]
    for ref in refs:
        name = ref["relative_path"]
        output = path_in(dest, name)
        output.parent.mkdir(exist_ok=True)
        shutil.copyfile(path_in(source, name), output)
    shutil.copyfile(path_in(source, "setup.json"), dest / "setup.json")
    if verify_search(dest) != setup:
        raise ValueError("The copied packet changed during staging.")
    return setup


def check_base(case, spec, prepared, setup):
    key = spec["id"]
    observed = setup["work_selection"]
    expected = {
        "drawing": setup["parts_source"]["drawing_sha256"], "target": setup["target"]["sha256"],
        "observations": observed["source_sha256"],
    }
    if (prepared["packet"] != f"datasets/{key}/search"
            or prepared["setup_sha256"] != file_sha256(case / "setup.json")
            or prepared.get("input_sha256") != expected
            or (prepared["work"], prepared["withheld"], prepared["bodies"]) !=
               (observed["work"], observed["withheld"], len(setup["bodies"]))
            or any(spec[k] != observed[k] for k in ("amplitude", "sigma", "test_value"))
            or spec["free_label"] != observed["flag_label"]
            or spec.get("target_copies", 1) != setup["target_copies"]):
        raise ValueError(f"The prepared row and ordinary search inputs disagree for {key}.")


def _signed_rows(file):
    import gemmi
    table = gemmi.read_mtz_file(str(file))
    return {tuple(row) for row in table.array}


def same_experiment(first, second):
    left, right = verify_search(first), verify_search(second)
    if (not left.get("work_selection") or left["work_selection"] != right.get("work_selection")
            or left["observations"] != right["observations"]
            or left["target_copies"] != right["target_copies"]
            or list(read_sequence_file(first / "inputs/target.txt").items()) !=
               list(read_sequence_file(second / "inputs/target.txt").items())
            or _signed_rows(first / "inputs/work.mtz") != _signed_rows(second / "inputs/work.mtz")):
        raise ValueError("The ordered targets, original measurement/flag identity or signed working observations differ.")
    return left, right


def stage_prior(target, source, number):
    """Retain and reproduce the foreign writer as-is; never rewrite its input receipt."""
    source = Path(source).resolve(strict=True)
    left, right = same_experiment(target, source)
    if (left["bodies"] != right["bodies"] or left["parameters"] != right["parameters"]
            or left.get("parts_source") != right.get("parts_source")
            or left.get("asu_repeat") != right.get("asu_repeat")
            or left.get("paired_core") != right.get("paired_core")):
        raise ValueError("The submitted models, body order, physical register, composition or Phaser parameters differ.")
    _, native = read_numbered_search(source, number)
    if native.get("fixed_space_group") is not None:
        raise ValueError("This campaign uses the default hand search; the proposed numbered run fixed the space group.")
    if native["status"] == "OUTPUT_REVIEW":
        raise ValueError("An unqualified native writer cannot supply an imported result.")
    folder = _run_folder(source, number)
    refs = [native["request"], native["log"], native["parameters"]]
    for rank in native["placements"]:
        refs.extend(r for r in (rank["model"], rank["map"]) if r)
    with TemporaryDirectory(dir=target, prefix=".import-") as stage:
        original = Path(stage) / "prior"
        copy_packet(source, original)
        copied = _run_folder(original, number)
        copied.mkdir(parents=True)
        for ref in refs:
            file = path_in(source, ref["relative_path"])
            if file.parent != folder or file_sha256(file) != ref["sha256"]:
                raise ValueError("The named native artifact changed or is outside its numbered search.")
            shutil.copyfile(file, copied / file.name)
        shutil.copyfile(folder / "result.json", copied / "result.json")
        if read_numbered_search(original, number)[1] != native:
            raise ValueError("The imported native results did not replay after relocation.")
        proof = {"run": number, "setup_sha256": file_sha256(original / "setup.json"),
                 "result_sha256": file_sha256(copied / "result.json"),
                 "phenix_version": native["phenix_version"], "phaser_version": native["phaser_version"]}
        original.rename(target / "prior")
    return proof


def stage_sibling(case_root, source):
    """The complete alternative must originate from this prepared drawing and parts parent."""
    from .pre_mr_whole import verify_whole

    source = Path(source).resolve(strict=True)
    primary = case_root / "duplexes"
    whole = case_root / "whole"
    construction = case_root / "construction"
    receipt = verify_whole(source)
    left = verify_search(primary)
    # Only the constructor's declared evidence travels with the execution.
    construction.mkdir()
    for name in [*receipt["files"], "whole.json"]:
        member = path_in(construction, name)
        member.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path_in(source, name), member)
    if verify_whole(construction) != receipt:
        raise ValueError("The whole-model construction did not verify after relocation.")
    evidence = {"construction_sha256": file_sha256(construction / "whole.json"),
                "construction_status": receipt["status"]}
    if receipt["status"] != "UNPLACED_SEARCH_PRIOR":
        return {**evidence, "status": "CONSTRUCTION_REVIEW",
                "reason": f"The whole constructor reported {receipt['status']}. Inspect construction/whole.json."}
    if left["target_copies"] != 1 or receipt["parts_proof"] != left["parts_source"]:
        return {**evidence, "status": "CONSTRUCTION_REVIEW",
                "reason": "The released geometry requires the same original parts, physical order and one target copy."}
    model = path_in(construction, receipt["search_model"]["relative_path"])
    target = primary / "inputs/target.txt"
    _whole_model(model, read_sequence_file(target))
    prepare_search(target, 1, [model], None, whole, work_parent=primary,
                   keep_placements=left.get("keep_placements"), search_order=left.get("search_order"))
    same_experiment(primary, whole)
    return {**evidence, "setup_sha256": file_sha256(whole / "setup.json")}
