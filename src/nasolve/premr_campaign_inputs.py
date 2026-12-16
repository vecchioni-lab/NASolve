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
from .pre_mr_batch import _request, physical_centre
from .pre_mr_handoff import _whole_model
from .pre_mr_placements import _parameters, _run_folder, read_numbered_search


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
    source = "layout" if "layout" in spec else "drawing"
    if source == "layout":
        centre = physical_centre(path_in(case, setup["target"]["relative_path"]),
                                 path_in(case, setup["sources"]["layout.json"]["relative_path"]),
                                 axes=spec["axes"])
        if centre != spec["centre"] or prepared.get("design_repeat", {}).get("centre") != centre:
            raise ValueError(f"The physical centre of {key} differs from its prepared layout.")
    expected = {
        source: setup["parts_source"].get(source + "_sha256"), "target": setup["target"]["sha256"],
        "observations": observed["source_sha256"],
    }
    if (not expected[source] or prepared["packet"] != f"datasets/{key}/search"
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
    if not left.get("work_selection") or not right.get("work_selection"):
        # Equal work arrays can coexist with an unknown set of excluded measurements.
        same_rows = _signed_rows(first / "inputs/work.mtz") == _signed_rows(second / "inputs/work.mtz")
        detail = "match" if same_rows else "differ"
        raise ValueError(f"The signed working rows {detail}. A packet lacks the original Free R selection. "
                         "Keep it for separate inspection. Reuse requires two verified original selections.")
    if (left["work_selection"] != right["work_selection"]
            or left["observations"] != right["observations"]
            or left["target_copies"] != right["target_copies"]
            or list(read_sequence_file(first / "inputs/target.txt").items()) !=
               list(read_sequence_file(second / "inputs/target.txt").items())
            or _signed_rows(first / "inputs/work.mtz") != _signed_rows(second / "inputs/work.mtz")):
        raise ValueError("The ordered targets, original measurement/flag identity or signed working observations differ.")
    return left, right


def match_prior(target, source):
    """Require the current physical hypothesis, observations and native search recipe."""
    left, right = same_experiment(target, source)
    if (left["bodies"] != right["bodies"] or left["parameters"] != right["parameters"]
            or left.get("parts_source") != right.get("parts_source")
            or left.get("bent_bodies") != right.get("bent_bodies")
            or left.get("asu_repeat") != right.get("asu_repeat")
            or left.get("paired_core") != right.get("paired_core")):
        raise ValueError("The submitted models, body order, physical register, composition or Phaser parameters differ.")


def stage_prior(target, source, number, *, deferred=False):
    """Retain the foreign writer as-is. Deferred geometry must match before its result can be used."""
    source = Path(source).resolve(strict=True)
    if deferred:
        same_experiment(target, source)
    else:
        match_prior(target, source)
    _, native = read_numbered_search(source, number)
    if native.get("fixed_space_group") is not None:
        raise ValueError("This campaign uses the default hand search; the proposed numbered run fixed the space group.")
    if native["status"] == "OUTPUT_REVIEW":
        raise ValueError("An unqualified native writer cannot supply an imported result.")
    folder = _run_folder(source, number)
    # A standalone numbered run can have its own space-group policy. This
    # campaign requests the ordinary stock policy for each independent row.
    parameters = path_in(source, native["parameters"]["relative_path"])
    if parameters.read_text(encoding="utf-8") != _parameters(verify_search(source)):
        raise ValueError("The numbered run used different effective Phaser parameters from this campaign.")
    refs = [native["request"], native["log"], native["parameters"]]
    for rank in native["placements"]:
        refs.extend(r for r in (rank["model"], rank["map"]) if r)
    destination = target.parent / "recorded-whole" if deferred else target / "prior"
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
        original.rename(destination)
    if deferred:
        proof["case_directory"] = destination.name
    return proof


def stage_sibling(case_root, source, *, keep_in_place=False):
    """The complete alternative must originate from this prepared drawing and parts parent."""
    from .pre_mr_whole import verify_whole

    source = Path(source).resolve(strict=True)
    primary = case_root / "duplexes"
    whole = case_root / "whole"
    construction = source if keep_in_place else case_root / "construction"
    receipt = verify_whole(source)
    left = verify_search(primary)
    # Only the constructor's declared evidence travels with the execution.
    if source != construction.resolve():
        construction.mkdir()
        for name in [*receipt["files"], "whole.json"]:
            member = path_in(construction, name)
            member.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path_in(source, name), member)
        if verify_whole(construction) != receipt:
            raise ValueError("The whole-model construction did not verify after relocation.")
    evidence = {"construction_sha256": file_sha256(construction / "whole.json"),
                "construction_directory": str(construction.relative_to(case_root)),
                "construction_status": receipt["status"]}
    if receipt["status"] != "UNPLACED_SEARCH_PRIOR":
        native = receipt.get("native", {})
        reason = receipt.get("reason") or native.get("reason")
        status = "CONSTRUCTION_REVIEW"
        if keep_in_place and native and native.get("exit_code") != 0:
            status = "BUILD_INTERRUPTED" if native.get("process_stopped") is True else "VERIFY_NATIVE_OWNER"
        return {**evidence, "status": status,
                "reason": f"The whole constructor reported {receipt['status']}. "
                          + (reason or f"Inspect {evidence['construction_directory']}/whole.json.")}
    if left.get("bent_bodies"):
        return {**evidence, "status": "CONSTRUCTION_REVIEW",
                "reason": "This whole constructor uses the original arm coordinates. The primary search used "
                          "registered bent arms."}
    if left["target_copies"] != 1 or receipt["parts_proof"] != left["parts_source"]:
        return {**evidence, "status": "CONSTRUCTION_REVIEW",
                "reason": "The released geometry requires the same original parts, physical order and one target copy."}
    model = path_in(construction, receipt["search_model"]["relative_path"])
    target = primary / "inputs/target.txt"
    _whole_model(model, read_sequence_file(target))
    if not whole.is_dir():
        with TemporaryDirectory(dir=case_root, prefix=".whole-search-") as stage:
            packet = Path(stage) / "packet"
            prepare_search(target, 1, [model], None, packet, work_parent=primary,
                           keep_placements=left.get("keep_placements"), search_order=left.get("search_order"))
            packet.rename(whole)
    same_experiment(primary, whole)
    if verify_search(whole)["bodies"][0]["model"]["sha256"] != receipt["search_model"]["sha256"]:
        raise ValueError("The whole search packet contains a different released model.")
    return {**evidence, "setup_sha256": file_sha256(whole / "setup.json")}


def repeat_options(root, datasets, requested):
    """Regenerate any saved design advice from the verified duplex inputs.

    A campaign can be relocated without its original parts folder. Do not run
    saved argv or turn missing evidence in an older campaign into a negative.
    """
    from .pre_mr_batch import add_repeat_commands
    from .pre_mr_repeat import design_repeat_from_inputs

    for spec, row in read_batch(root):
        case = spec["id"]
        if case not in datasets or (requested and case not in requested) or "duplexes" not in datasets[case]:
            continue
        saved = row.get("design_repeat")
        current = None
        if saved:
            packet = path_in(root, f"cases/{case}/duplexes")
            setup = path_in(packet, "setup.json")
            if file_sha256(setup) != row["setup_sha256"]:
                raise ValueError(f"Changed duplex input for {case}.")
            source = json.loads(setup.read_bytes())
            target = source["target"]
            layout = source["sources"]["layout.json"]
            paths = [path_in(packet, ref["relative_path"]) for ref in (target, layout)]
            if any(file_sha256(p) != ref["sha256"] for p, ref in zip(paths, (target, layout))):
                raise ValueError(f"Changed design for {case}.")
            checked = design_repeat_from_inputs(*paths, source["parts_source"], centre=spec.get("centre"))
            add_repeat_commands(checked, spec)
            if saved == checked:
                current = checked
        yield {**row, "design_repeat": current}
