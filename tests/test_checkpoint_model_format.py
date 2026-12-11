"""The manual model slot accepts real PDB coordinates and never a component dictionary."""
import json

import pytest

from nasolve import checkpoints
from .helpers import pdb_record
from .test_checkpoints import make_checkpoint_run


def xyz_record():
    return pdb_record("HETATM", 1, "P", "ATL", "B", 14)


def coordinate_cif():
    return """# coordinate file, ordinary mmCIF support is a separate feature
data_model
loop_
_atom_site.group_PDB
_atom_site.id
_atom_site.label_comp_id
_atom_site.Cartn_x
_atom_site.Cartn_y
_atom_site.Cartn_z
HETATM 1 A1C3T 1.23 2.34 3.45
"""


@pytest.mark.parametrize("contents", [
    "data_comp_ATL\n_chem_comp.id ATL\n_chem_comp.name\n;\n" + xyz_record() + ";\n",
    coordinate_cif(), "REMARK no model coordinates\nEND\n", xyz_record()[:30] + "     nan" + xyz_record()[38:],
    xyz_record() + xyz_record()[:30] + "broken  " + xyz_record()[38:],
], ids=["restraint-dictionary", "long-ID-coordinates", "empty-PDB", "nonfinite-site", "malformed-second-site"])
def test_invalid_model_file_does_not_create_an_import(tmp_path, contents):
    run = make_checkpoint_run(tmp_path)
    _, before = checkpoints.initialize_registry(run)
    path = tmp_path / "model.pdb"  # Content determines format even for a misleading filename.
    path.write_text(contents)
    with pytest.raises(checkpoints.CheckpointError, match="PDB"):
        checkpoints.add_checkpoint(run, name="manual", model=path)
    _, after = checkpoints.read_registry(run)
    assert after == before
    assert not (run / "AutoRefine/Checkpoints/manual-001").exists()


def test_valid_heteroatom_pdb_with_nonstandard_filename_keeps_identity(tmp_path):
    run = make_checkpoint_run(tmp_path)
    path = tmp_path / "model.ent"
    path.write_text("REMARK encodes a data_model in fixed-column PDB\n" + xyz_record() + "END\n")
    result = checkpoints.add_checkpoint(run, name="manual", model=path)
    assert result.usable and result.model.read_bytes() == path.read_bytes()
    assert checkpoints.select_checkpoint(run, "manual").checkpoint_id == result.checkpoint_id


def test_historical_dictionary_import_remains_listable_but_cannot_start_refinement(tmp_path):
    run = make_checkpoint_run(tmp_path)
    path = tmp_path / "manual.pdb"
    path.write_text(xyz_record())
    child = checkpoints.add_checkpoint(run, name="historical", model=path)
    registry_path = checkpoints.registry_path(run)
    registry = json.loads(registry_path.read_bytes())
    saved = next(row for row in registry["checkpoints"] if row["id"] == child.checkpoint_id)
    child.model.write_text("data_comp_ATL\n_chem_comp.id ATL\n")
    saved["model"] = checkpoints._file_reference(child.model, run)
    registry_path.write_text(json.dumps(registry))
    historical = registry_path.read_bytes()
    rows, current, _ = checkpoints.list_checkpoints(run)
    assert current == "postmr" and child.checkpoint_id in {row.checkpoint_id for row in rows}
    with pytest.raises(checkpoints.CheckpointError, match="PDB"):
        checkpoints.select_checkpoint(run, child.checkpoint_id)
    with pytest.raises(checkpoints.CheckpointError, match="PDB"):
        checkpoints.inherited_paths(saved, run)
    with pytest.raises(checkpoints.CheckpointError, match="PDB"):
        checkpoints._inherited_paths_for_autorefine(saved, run)
    assert registry_path.read_bytes() == historical
