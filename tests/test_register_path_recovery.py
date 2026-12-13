import pytest

from nasolve.register_doctor import main


def test_path_recovery_missing_seed_is_untested(tmp_path):
    out = tmp_path / "trial"
    assert main(["path-recover", str(tmp_path / "absent"), "--out", str(out),
                 "--phenix-python", str(tmp_path / "missing")]) == 2
    assert not (out / "process.json").exists()


def test_local_selections_handle_multiple_strands_and_termini():
    from nasolve.register_path_recovery import selections
    edges = [[("XY", 1), ("XY", 2)], [("Z", 3), ("Z", 4)]]
    keys = [(s, i, atom) for s in ("XY", "Z") for i in range(1, 6)
            for atom in ("C1'", "O3'", "O5'", "P", "OP1", "OP2", "N1")]
    first, second = selections(edges, keys)
    assert len(first) == 10
    assert ("XY", 1, "O3'") in first and ("Z", 4, "OP2") in first
    assert ("XY", 1, "C1'") in second and ("XY", 4, "C1'") not in second
    assert ("Z", 5, "C1'") in second and ("Z", 1, "O3'") not in second
    assert all(key[2] != "N1" for key in second)


def test_distal_defects_or_sequence_conflicts_independently_hold():
    from nasolve.register_path_recovery import geometry_holds
    evidence = {"covalent": {k: {"rows": 7, "abs_z_gt4": 0, "outliers": []} for k in ("bond", "angle")},
                "physical_geometry": {"phosphate_issues": [], "sugar_issues": []},
                "internal_nonbonded_below_2_2_A": [], "directed_image_contacts_below_2_2_A": [],
                "pair_conflicts": []}
    assert not geometry_holds(evidence)
    for key in ("internal_nonbonded_below_2_2_A", "directed_image_contacts_below_2_2_A", "pair_conflicts"):
        assert geometry_holds({**evidence, key: [{"touches_mover": False}]})
    evidence["covalent"]["angle"]["abs_z_gt4"] = 1
    with pytest.raises(ValueError, match="Incomplete native angle"):
        geometry_holds(evidence)


def test_timeout_and_failed_native_never_return_a_model(tmp_path, monkeypatch):
    import json
    import subprocess
    from nasolve import register_path_recovery as mod
    monkeypatch.setattr(mod, "_prepare", lambda *_: {})
    def interrupted(*args, **kwargs):
        exc = subprocess.TimeoutExpired(args, 1)
        exc.stopped_verified = True
        raise exc
    monkeypatch.setattr(mod, "run_owned_command", interrupted)
    import sys
    result = mod.recover_path(tmp_path / "input", phenix_python=sys.executable, out=tmp_path / "trial")
    assert result["status"] == "TIMED_OUT" and result["owned_group_stopped"]
    assert not result["adopted"] and result["written_model"] is None
    assert json.loads((tmp_path / "trial" / "recovery.json").read_text()) == result
    with pytest.raises(FileExistsError):
        mod.recover_path(tmp_path / "input", phenix_python=sys.executable, out=tmp_path / "trial")
