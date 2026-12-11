"""Fresh base seeds should share their own host's displacement scale."""
from statistics import median

import pytest

from nasolve.cif_stereochemistry_audit import _values
from nasolve.ligand_profiles import _emit
from nasolve.postmr import MutationAction, construct_postmr_model
from tests.test_postmr_ribose_parent import SOURCE, frame


@pytest.mark.parametrize("defect", [None, "nonuniform_seed", "partial_host", "occupancy", "zero_b", "anisou"])
def test_verified_fresh_base_uses_host_scale_preserving_scaffold(tmp_path, monkeypatch, defect):
    original = frame().decode().splitlines(keepends=True)
    for i, line in enumerate(original):
        if line.startswith("ATOM") and line[21] == "A":
            original[i] = line[:54] + f"  1.00{200 + i:6.2f}" + line[66:]
    if defect == "partial_host":
        original = [l for l in original if l[12:16].strip() != "N2"]
    elif defect in {"occupancy", "zero_b"}:
        i = next(i for i,l in enumerate(original) if l[12:16].strip() == "N2")
        l = original[i]
        original[i] = l[:54] + "  0.50" + l[60:] if defect == "occupancy" else l[:60] + "  0.00" + l[66:]
    elif defect == "anisou":
        original.insert(2, "ANISOU" + original[1][6:])
    host = tmp_path / "host.pdb"
    host.write_text("".join(original))
    values = _values(SOURCE, "DG")
    for key in values:
        if key == "_chem_comp.id" or key.endswith(".comp_id"):
            values[key] = ["ZDG"] * len(values[key])
    dictionary = tmp_path / "target.cif"
    dictionary.write_text(_emit(values))
    action = MutationAction("A:1", "DG", "ZDG", "coot-parent-overlap", parent_code="DG")

    def coot(seed, raw, actions, executable, directory, environment, dictionaries, parents, **options):
        # Coot supplies the complete canonical parent and a fresh uniform monomer.
        complete = frame().decode().splitlines(keepends=True)
        complete = [l[:54]+"  1.00"+l[60:] if l.startswith("ATOM") else l for l in complete]
        parents["A:1"].write_text("".join(complete))
        rows = []
        for line in complete:
            if line.startswith("ATOM") and line[21] == "A":
                line = line[:17]+"ZDG"+line[20:60]+" 20.00"+line[66:]
                if defect == "nonuniform_seed" and line[12:16].strip() == "N2":
                    line = line[:60]+" 37.50"+line[66:]
            rows.append(line)
        raw.write_text("".join(rows))
        return raw, directory / "coot.log"

    monkeypatch.setattr("nasolve.postmr._run_coot", coot)
    def build(label, enable):
        folder = tmp_path / label
        folder.mkdir()
        return construct_postmr_model(host, (action,), {"ZDG":dictionary}, folder/"model.pdb",
            coot_executable=tmp_path/"coot", coot_directory=folder/"Coot", inherit_scaffold_b=True,
            initialize_replacement_base_b=enable)
    old = build("control", False)
    new = build("trial", True)
    a, b = old["model"].read_text().splitlines(), new["model"].read_text().splitlines()
    geometry = new["coordinate_restoration"]["A:1"]
    proof = geometry["replacement_base_displacement"]
    assert host.read_text() == "".join(original)
    assert all(x[:60]+x[66:] == y[:60]+y[66:] for x,y in zip(a,b,strict=True))
    if defect:
        assert proof["status"] == "RETAINED_SEED" and proof["reason"]
        assert a == b
        return
    expected = median(float(l[60:66]) for l in original if l.startswith("ATOM") and l[21] == "A")
    assert proof["status"] == "HOST_RESIDUE_MEDIAN", proof
    assert proof["starting_b"] == expected
    changed = set()
    for x,y in zip(a,b,strict=True):
        if x != y:
            assert y[21] == "A" and float(x[60:66]) == 20
            assert float(y[60:66]) == expected
            changed.add(y[12:16].strip())
    assert changed == set(geometry["fragment_atoms"])
    assert geometry["host_displacement"]["status"] == "TRANSFERRED"
    assert len(changed) == 11
