"""Keep the original search scattering and change only the registered shape for a new MR trial."""
import json
import shutil

import numpy as np
import pytest

from nasolve.cli import main
from nasolve.checkpoints import add_checkpoint, read_registry
from nasolve.model_assessment import file_sha256
from nasolve.pre_mr_handoff import handoff_placement
from nasolve.pre_mr_pose import heavy_atoms_from_pdb
from .test_pre_mr_handoff import experiment


@pytest.fixture
def shape_run(experiment, tmp_path):
    dataset, packet, _, _ = experiment
    run = handoff_placement(packet, 1, 2, dataset)
    prepared = run / "PostMR/Model/prepared.pdb"
    prepared.parent.mkdir(parents=True)
    shutil.copyfile(run / "Phaser/mr_solution.pdb", prepared)
    p = run / "report.json"
    record = json.loads(p.read_bytes())
    record.update(stage="postmr", postmr={"status": "POSTMR_READY", "prepared_model": str(prepared),
                  "prepared_sha256": file_sha256(prepared), "restraints": []})
    p.write_text(json.dumps(record))
    return dataset, packet, prepared


def test_unplace_a_changed_checkpoint_from_an_offline_rank(shape_run, tmp_path):
    dataset, packet, prepared = shape_run
    run = dataset / "AutoMR/run_001"
    rows = prepared.read_text().splitlines()
    indices = [i for i,r in enumerate(rows) if r.startswith("ATOM  ")]
    i = indices[1]
    rows[i] = rows[i][:30] + f"{float(rows[i][30:38])+.375:8.3f}" + rows[i][38:54] + "  0.75 91.00" + rows[i][66:]
    # The checkpoint order is not the search-template order.
    rows[indices[0]], rows[indices[1]] = rows[indices[1]], rows[indices[0]]
    moved = tmp_path/"changed.pdb"
    moved.write_text("\n".join(rows)+"\n")
    node = add_checkpoint(run, name="changed shape", parent="postmr", model=moved)
    packet.rename(tmp_path/"archived-packet")
    root = dataset.rename(tmp_path/"relocated-dataset")
    run = root/"AutoMR/run_001"
    out = tmp_path/"second-shape"
    call = ["premr", "search-shape", str(run), "--checkpoint", node.checkpoint_id, "--out", str(out)]
    assert main(call) == 0
    receipt = json.loads((out/"shape.json").read_bytes())
    raw = (out/"model.pdb").read_bytes()
    assert receipt["schema"] == "nasolve.pre-mr-search-shape/1"
    assert receipt["checkpoint"]["id"] == node.checkpoint_id and receipt["checkpoint"]["model_sha256"] == file_sha256(moved)
    assert receipt["model_sha256"] == file_sha256(out/"model.pdb")
    orig = (run/"Model/input_model.pdb").read_bytes()
    def inventory(raw):
        return [line[:30]+line[54:] for line in raw.splitlines() if line.startswith(b"ATOM  ")]
    assert inventory(raw) == inventory(orig)
    assert not any(line.startswith((b"CRYST1", b"SCALE", b"REMARK")) for line in raw.splitlines())
    assert [r for r in raw.splitlines() if r.startswith(b"TER")] == [r for r in orig.splitlines() if r.startswith(b"TER")]
    pose = json.loads((run/"Phaser/premr-placement.json").read_bytes())["pose"]["bodies"][0]
    model = heavy_atoms_from_pdb(raw)
    checkpoint = heavy_atoms_from_pdb(moved.read_bytes())
    assert all(np.linalg.norm(np.asarray(pose["rotation"]) @ point + pose["translation_A"] - checkpoint[key]) < .00087 for key,point in model.items())
    assert len(model) == receipt["heavy_atoms"] and read_registry(run)[1]["current"] == "postmr"
    assert main(call) == 2 and file_sha256(out/"model.pdb") == receipt["model_sha256"]


@pytest.mark.parametrize("which", ["missing-atom", "changed-template", "wrong-cell", "inside-run"])
def test_shape_refuses_incompatible_inputs_without_publishing(shape_run, tmp_path, which):
    dataset, _, prepared = shape_run
    run = dataset / "AutoMR/run_001"
    lines = prepared.read_text().splitlines()
    if which == "missing-atom":
        i = next(i for i,r in enumerate(lines) if r.startswith("ATOM") and r[12:16].strip()=="C2")
        lines.pop(i)
    if which == "wrong-cell":
        i = next(i for i,r in enumerate(lines) if r.startswith("CRYST1"))
        lines[i] = lines[i][:6]+"   33.000"+lines[i][15:]
    p = tmp_path/"user.pdb"
    p.write_text("\n".join(lines)+"\n")
    node = add_checkpoint(run, name="candidate", parent="postmr", model=p)
    if which == "changed-template":
        with (run/"Model/input_model.pdb").open("ab") as f:
            f.write(b"REMARK changed source\n")
    out = (run if which == "inside-run" else tmp_path)/"new-shape"
    assert main(["premr","search-shape",str(run),"--checkpoint",node.checkpoint_id,"--out",str(out)]) == 2
    assert not out.exists()

