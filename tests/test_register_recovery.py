import json
from pathlib import Path

import pytest

pytest.importorskip("gemmi")
pytest.importorskip("numpy")

from nasolve.drawn_register_constructor import construct_register
from nasolve.register_recovery import prepare, recover
from .test_drawn_register_constructor import inputs


def construction(root, shift=0, target=3):
    model, drawing, order, _, _ = inputs(root, target=target)
    out = root / "constructed"
    construct_register(model, drawing, order, axes=list("BDF"), rod_shift=shift, out=out)
    return out / "construction.json"


def test_mobile_window_is_derived_and_drawing_ids_survive_relocation(tmp_path):
    original = construction(tmp_path)
    moved = tmp_path / "moved"
    original.parent.rename(moved)
    job = prepare(moved / original.name)
    assert len(job["joins"]) == 17
    assert sum(map(len, job["sites"].values())) == 24
    assert len(job["new_edge"]) == 2
    assert job["new_edge"] == [["G", 4], ["G", 5]]
    assert job["sites"]["G"] == "ACATGT"
    assert job["input_model"].is_file()


def test_ineligible_identity_never_becomes_a_measured_failure(tmp_path):
    original = construction(tmp_path, target=1)
    out = tmp_path / "attempt"
    result = recover(original, geometry_phil=tmp_path / "input.phil", force_policy=tmp_path / "policy.json",
                     phenix_python="/missing/phenix.python", out=out)
    assert result["status"] == "UNTESTED"
    assert result["written_model"] is None
    assert json.loads((out / "recovery.json").read_text()) == result
    with pytest.raises(FileExistsError):
        recover(original, geometry_phil=original, force_policy=original, phenix_python="missing", out=out)


def _force(c, i, base, atom):
    name = f"{c}.{i}.{atom}"
    return {"label": name, "atom_id": atom, "element": atom[0],
            "identity": {"chain_id": c, "resseq": str(i), "resname": "D" + base, "altloc": "", "icode": ""}}


def test_explicit_omissions_use_drawing_coordinates_and_require_actual_force_identities(tmp_path):
    from nasolve.register_recovery import _policy
    job = prepare(construction(tmp_path))
    mapping = {tuple(s["target_drawing"]): s for s in job["mapping"]}
    assert mapping["G", 3]["target_linear"] == ["G", 1]
    atoms = [_force("G", 3, mapping["G", 3]["target_base"], "N1"),
             _force("A", 1, mapping["A", 1]["target_base"], "N1"),
             _force("G", 4, mapping["G", 4]["target_base"], "N1")]
    def bond(a, b):
        return dict(kind="bond", action="add", atoms=[atoms[a]["label"], atoms[b]["label"]],
                    distance_ideal=2.8, weight=25.)
    policy = {"atom_identities": atoms, "compiled_requests": [bond(0, 1), bond(0, 2)]}
    retained, omitted = _policy(policy, job, [("A:1", "G:3")])
    assert len(retained) == 1 and retained[0]["atoms"] == [("G", 1, "N1"), ("G", 2, "N1")]
    assert omitted[0]["removed_force_count"] == 1
    with pytest.raises(ValueError, match="declared omitted pair"):
        _policy(policy, job, [("C:1", "F:1")])
    atoms[0]["identity"]["resname"] = "DX"
    with pytest.raises(ValueError, match="chemical identity"):
        _policy(policy, job, [])


@pytest.mark.parametrize("bad", ["include file anything.phil", "file_name = other.pdb",
                                  "minimization.macro_cycles = 99", "site_file = a.mtz"])
def test_data_or_unreviewed_phil_parameters_are_refused(bad):
    from nasolve.register_recovery import _check_phil
    with pytest.raises(ValueError):
        _check_phil(bad)
    defaults = _check_phil("fix_rotamer_outliers=False")
    assert "fix_rotamer_outliers" not in defaults
    assert "pdb_interpretation.secondary_structure.enabled = false" in defaults


def test_movers_and_stereocentres_derive_from_the_actual_small_case(tmp_path):
    from nasolve.register_recovery_geometry import geometry_groups, measure_bridges, molecule
    job = prepare(construction(tmp_path))
    _, keys, _, sites = molecule(job["input_model"], job["sites"])
    cages, sugars, move = geometry_groups(job, keys)
    assert len(cages) == 5 * 17 and len(sugars) == 3 * 24
    assert {keys[i][:2] for i in move} == {("G", n) for n in (3, 4, 5, 6)}
    assert all(keys[i][2] != "C1'" for i in move)
    measured = measure_bridges(sites, job)
    assert len(measured["joins"]) == 17 and not measured["sugar_issues"] and not measured["phosphate_issues"]
    edge = job["new_edge"][1]
    site = sites[tuple(edge)]
    site["OP1"], site["OP2"] = site["OP2"], site["OP1"]
    assert measure_bridges(sites, job)["phosphate_issues"][0]["edge"][1] == tuple(edge)


def test_changed_member_is_untested_and_cannot_issue_a_writer(tmp_path):
    original = construction(tmp_path)
    model = original.parent / "seed/seed.pdb"
    if not model.exists():
        model = original.parent / "seed/seed.cif"
    model.write_bytes(model.read_bytes() + b"\n")
    result = recover(original, geometry_phil=original, force_policy=original, phenix_python="unused",
                     out=tmp_path / "attempt")
    assert result["status"] == "UNTESTED" and result["written_model"] is None
    assert "Construction member changed" in result["reason"]


def test_hidden_covalent_nick_link_and_policy_drift_cannot_pass(monkeypatch):
    import sys
    from types import SimpleNamespace
    from nasolve.cif_phosphate_restraints import _DONOR, _PATHS
    from nasolve.register_recovery_graph import check_graph
    from nasolve.register_recovery_geometry import GeometryHold

    origin = SimpleNamespace(linking_class=lambda: SimpleNamespace(get_origin_id=lambda name: 2))
    monkeypatch.setitem(sys.modules, "cctbx", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "cctbx.geometry_restraints", SimpleNamespace())
    monkeypatch.setitem(sys.modules, "cctbx.geometry_restraints.linking_class", origin)
    keys, proxies = [], {name: [] for name in _PATHS}
    for kind, paths in _PATHS.items():
        for path in paths:
            indices = []
            for name in path.split():
                key = "X", 7 if name in _DONOR else 8, name
                if key not in keys:
                    keys.append(key)
                indices.append(keys.index(key))
            proxies[kind].append(SimpleNamespace(i_seqs=indices, origin_id=0, weight=20.))
    bonds = SimpleNamespace(simple=proxies["bond_simple"], asu=[])
    pairs = SimpleNamespace(bond_proxies=bonds, nonbonded_proxies=SimpleNamespace(asu=[]))
    geo = SimpleNamespace(pair_proxies=lambda sites_cart: pairs, angle_proxies=proxies["angle"],
                          dihedral_proxies=proxies["dihedral"], parallelity_proxies=(),
                          planarity_proxies=(), chirality_proxies=())
    job = dict(joins=[[["X", 7], ["X", 8]]], forces=[], crossovers=[])
    graph, _, _ = check_graph(geo, None, keys, job)
    assert (graph["links"], graph["link_angles"], graph["link_torsions"]) == (1, 4, 3)
    # A spurious bond on another pair of named sites must be detected even
    # though all requested joins, angles and torsions are present.
    keys.append(("X", 1, "P"))
    bonds.simple.append(SimpleNamespace(i_seqs=(0, len(keys)-1), origin_id=0, weight=20.))
    with pytest.raises(GeometryHold, match="extra"):
        check_graph(geo, None, keys, job)
    bonds.simple.pop()
    bonds.simple.append(SimpleNamespace(i_seqs=(0, 1), origin_id=2, weight=9.,
                                        distance_ideal=2.8, slack=0, top_out=False))
    with pytest.raises(ValueError, match="force membership differs"):
        check_graph(geo, None, keys, job)


def test_campaign_join_is_one_explicit_local_cut_of_the_bound_seed():
    from nasolve.register_campaign import require_local_cut

    row = dict(action="COMPARE_ORDERED_CENTRE_CUT", added_joins=1, removed_joins=1, rod_shift=0,
               changed_bases=0, new_crossovers=0, target_centre_start=2, seed_sha256s=["a"])
    decision = {"parent": {"sha256": "b"}, "next": {"action": row["action"], "trial_index": 0},
                "trials": [row]}
    prepared = dict(seed_model_sha256="a", source_model_sha256="b")
    assert require_local_cut(decision, prepared, 2) == row
    for edit in [dict(added_joins=2), dict(removed_joins=0), dict(changed_bases=1), dict(rod_shift=1),
                 dict(new_crossovers=1), dict(seed_sha256s=["c"]), dict(target_centre_start=3)]:
        with pytest.raises(ValueError):
            require_local_cut(dict(decision, trials=[dict(row, **edit)]), prepared, 2)
    for edit in [dict(action="ALTERNATIVE_ARM_ASSIGNMENT"), dict(action="KEEP_PARENT", trial_index=None)]:
        with pytest.raises(ValueError):
            require_local_cut(dict(decision, next=edit), prepared, 2)
    with pytest.raises(ValueError):
        require_local_cut(decision, dict(prepared, source_model_sha256="other"), 2)


def test_campaign_does_not_guess_the_cut_or_modify_the_campaign(tmp_path, capsys):
    from nasolve.register_doctor import main
    args = ["campaign", str(tmp_path), "first", "drawing.json", "--out", str(tmp_path / "output")]
    assert main(args + ["--try-join", "phenix"]) == 2
    assert "--compare-order" in capsys.readouterr().err
    assert main(args) == 2
    assert "outside" in capsys.readouterr().err
    assert not list(tmp_path.iterdir())
