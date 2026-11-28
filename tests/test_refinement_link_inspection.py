"""An applied CIF is authority for its named links only, on the chosen round."""
import json
from pathlib import Path
import subprocess

import pytest

from nasolve.cli import main
from nasolve.refinement_link_geometry import read_refined_links
from .test_refinement_link_geometry import geometry


def declared_link_files(root):
    model, geo, _, intent = geometry(root)
    geo.write_text(geo.read_text().replace("covalent geometry", "User cif_link").replace("1.607", "1.610"))
    cif = root / "junction.cif"
    cif.write_text("""data_link_list
loop_
_chem_link.id
_chem_link.comp_id_1
_chem_link.mod_id_1
_chem_link.group_comp_1
_chem_link.comp_id_2
_chem_link.mod_id_2
_chem_link.group_comp_2
_chem_link.name
JOIN DG . . DC . . 'test backbone'

data_link_JOIN
loop_
_chem_link_bond.link_id
_chem_link_bond.atom_1_comp_id
_chem_link_bond.atom_id_1
_chem_link_bond.atom_2_comp_id
_chem_link_bond.atom_id_2
_chem_link_bond.type
_chem_link_bond.value_dist
_chem_link_bond.value_dist_esd
JOIN 1 O3' 2 P single 1.610 0.012
""")
    phil = root / "apply.phil"
    phil.write_text("""refinement {
  pdb_interpretation.apply_cif_link {
    data_link = JOIN
    residue_selection_1 = chain A and resseq 1 and resname DG
    residue_selection_2 = chain A and resseq 2 and resname DC
  }
}
""")
    return model, geo, cif, phil, intent


def test_inspect_named_inputs_without_changing_files(tmp_path, capsys):
    model, geo, cif, phil, _ = declared_link_files(tmp_path)
    args = ["cif-doctor", "link-restraints", str(model), "--geometry", str(geo),
            "--link", str(cif), str(phil), "--json"]
    snapshots = {p: p.read_bytes() for p in (model, geo, cif, phil)}
    assert main(args) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["status"] == "MATCH"
    assert report["stages"]["refined"]["matched_counts"]["bond"] == 1
    assert all(p.read_bytes() == raw for p, raw in snapshots.items())
    cif.write_text(cif.read_text().replace("1.610 0.012", "1.720 0.012"))
    assert main(args) == 2
    assert json.loads(capsys.readouterr().out)["status"] == "REVIEW"


def test_cif_backbone_ownership_needs_complete_match_and_named_backbone(tmp_path):
    model, geo, cif, phil, intent = declared_link_files(tmp_path)
    original = read_refined_links(model, geo, **intent)
    assert original["status"] == "REVIEW"
    assert "cif_link_restraints" not in original
    report = read_refined_links(model, geo, **intent, link_inputs=[(cif, phil)])
    assert report["status"] == "MATCH"
    assert report["matched_backbone"] == report["matched_supplied"] == 1
    assert report["links"][0]["classification"] == "DECLARED_CIF_BACKBONE"
    # A correctly printed link cannot invent a new chemical connection.
    unknown = dict(intent, backbone_links=[])
    assert read_refined_links(model, geo, **unknown, link_inputs=[(cif, phil)])["status"] == "REVIEW"
    # A native value which disagrees with the dictionary must never take ownership.
    cif.write_text(cif.read_text().replace("0.012", "0.025"))
    report = read_refined_links(model, geo, **intent, link_inputs=[(cif, phil)])
    assert report["status"] == "REVIEW"
    assert report["matched_backbone"] == 0 and report["missing_backbone"]


def test_named_round_reopens_exact_link_inputs_after_relocation(tmp_path, monkeypatch, capsys):
    from . import test_refinement_parallelity as harness

    originals = tmp_path / "original"
    originals.mkdir()
    model, geo, cif, phil, _ = declared_link_files(originals)
    fixtures = harness.inputs

    def inputs(root):
        run, policy, refine, dump = fixtures(root)
        trace = run / "report.json"
        record = json.loads(trace.read_bytes())
        postmr = record["postmr"]
        Path(postmr["prepared_model"]).write_bytes(model.read_bytes())
        postmr["anomalous"]["candidates"] = []
        postmr["mutation_actions"] = []
        for source in (cif, phil):
            copied = run / "PostMR/Restraints" / source.name
            copied.write_bytes(source.read_bytes())
            if source == cif:
                postmr["readyset"]["generated_ligand_cif"] = str(copied)
            else:
                postmr["restraints"].append(str(copied))
        trace.write_text(json.dumps(record))
        return run, policy, refine, dump

    invoke = subprocess.run
    def run_with_geo(command, *args, **kwargs):
        result = invoke(command, *args, **kwargs)
        if Path(command[0]).name == "phenix.refine":
            target = ("parallelity_runtime/preflight/native_001.geo" if "--dry_run" in command
                      else "refined_001_final.geo")
            (Path(kwargs["cwd"]) / target).write_bytes(geo.read_bytes())
        return result

    monkeypatch.setattr(harness, "inputs", inputs)
    monkeypatch.setattr(subprocess, "run", run_with_geo)
    run, _, _, child, _, _ = harness.completed(originals, monkeypatch)
    moved = tmp_path / "relocated"
    originals.rename(moved)
    assert not originals.exists()
    run = moved / run.relative_to(originals)
    args = ["cif-doctor", "link-restraints", str(run), "--checkpoint", child["id"], "--json", "--link"]
    pair = ["PostMR/Restraints/junction.cif", "PostMR/Restraints/apply.phil"]
    registry = run / "AutoRefine/checkpoints.json"
    saved = registry.read_bytes()
    assert main(args + pair) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["checkpoint"]["id"] == child["id"]
    assert all(report["stages"][s]["matched_counts"]["bond"] == 1 for s in ("preflight", "refined"))
    assert report["checkpoint"]["link_inputs"][0]["cif"]["relative_path"] == pair[0]
    assert main(args + [str(moved / cif.name), pair[1]]) == 1
    assert "outside the numbered run" in capsys.readouterr().err
    impostor = run / "junction.cif"
    impostor.write_bytes((run / pair[0]).read_bytes())
    assert main(args + [str(impostor), pair[1]]) == 1
    assert "frozen refinement input" in capsys.readouterr().err
    assert registry.read_bytes() == saved

@pytest.mark.parametrize("native_inputs", ["complete", "missing", "ambiguous", "no-execution"])
def test_checked_preparation_requires_its_actual_native_link_inputs(tmp_path, monkeypatch, native_inputs):
    from hashlib import sha256
    from nasolve import refinement_link_geometry as reader
    from nasolve.checkpoints import _file_reference

    run = tmp_path / "dataset" / "AutoMR" / "run_001"
    directory = run / "prepared"
    directory.mkdir(parents=True)
    model, geo, cif, phil, intent = declared_link_files(directory)
    restraints = Path(intent["restraint_phils"][0])
    pins = [{"path": path.name, "sha256": sha256(path.read_bytes()).hexdigest()}
            for path in (model, cif, phil, restraints)]
    frozen = {"model": model, "link_inputs": [(cif, phil)], "report": {
        "files": pins, "supplementary_phils": [restraints.name], "expected_links": intent["backbone_links"]}}
    context = ({"bundle": frozen, "bundle_directory": directory}, "prep-001", None)
    supplied = run / "round-inputs"
    supplied.mkdir()
    copied = []
    for index, path in enumerate((model, cif, phil)):
        target = supplied / f"input-{index}{path.suffix}"
        target.write_bytes(path.read_bytes())
        copied.append(target)
    copied_model, copied_cif, copied_phil = copied
    recorded = [_file_reference(path, run) for path in (restraints, copied_model, copied_cif, copied_phil)]
    if native_inputs == "missing":
        recorded.pop()
    if native_inputs == "ambiguous":
        duplicate = supplied / "other.cif"
        duplicate.write_bytes(cif.read_bytes())
        recorded.append(_file_reference(duplicate, run))
    execution = None if native_inputs == "no-execution" else ({}, {"inputs": recorded})
    monkeypatch.setattr(reader, "checked_round_execution", lambda *_: execution)
    options = reader.recorded_link_options(run, {}, context)
    report = reader.read_prepared_link_geometry(context, model, geo, **options)
    if native_inputs == "complete":
        assert options["link_inputs"] == [(copied_cif, copied_phil)]
        assert report["status"] == "MATCH" and report["matched_backbone"] == 1
    else:
        assert report["status"] == "REVIEW" and report["matched_backbone"] == 0
        assert reader._stage_summary(report)["first_issue"]["classification"] == "CIF_LINK_INPUT_REVIEW"
