"""A declared ordinary phosphate can borrow only its own matched native link."""
from copy import deepcopy
from types import SimpleNamespace

import pytest


def inspection():
    from nasolve.topostitch_recipe import recipe_digest
    donors = {"C3'", "C4'", "O3'"}
    bond = ("O3' P", {"distance_ideal": 1.593, "weight": 2500., "symmetry_operation": None})
    terms = []
    for labels, parameters in (bond, *[(s, {"angle_ideal": 111., "weight": .09}) for s in
            ["C3' O3' P", "O3' P OP1", "O3' P OP2", "O3' P O5'"]], *[(s, {"angle_ideal": -124.,
             "weight": .008, "periodicity": 2, "alt_angle_ideals": None}) for s in
            ["C4' C3' O3' P", "C3' O3' P O5'", "O3' P O5' C5'"]]):
        atoms = [["o3-site" if n in donors else "phosphate-site", n] for n in labels.split()]
        terms.append(dict(kind={2:"bond_simple", 3:"angle", 4:"dihedral"}[len(atoms)], atoms=atoms, parameters=parameters))
    group = dict(terms=terms, terms_sha256=recipe_digest(terms), links=[["K:3","L:9"], ["A:11","B:2"]])
    return dict(policy_id="phosphate-image-observation-v1", model_sha256="a"*64,
        cell=[90,90,80,90,90,120], space_group="P 3",
        o3=["X:8","RX9","O3'"], phosphate=["Y:14","Q2","P"], o3_image="-x+y,-x,z+1",
        phosphate_atoms={s: (None if s == "OP3" else {"element": s[0], "occupancy": 1.})
                         for s in ["P","OP1","OP2","OP3","O5'"]},
        registered_continuation=dict(measurement_status="MEASURED",source={"coordinate_site":"X:8","atom":"O3'"},
            target={"coordinate_site":"Y:14","atom":"P"}, oxygen_operator_xyz="-x+y,-x,z+1"),
        native_reference_links=dict(status="AGREEING_REFERENCES", groups=[group], phenix_version="2.2.1-6174"))


def test_exact_oxygen_image_and_reference_numbers_in_the_emitted_bond():
    from nasolve.cif_phosphate_restraints import phosphate_bond_phil
    row = inspection()
    before = deepcopy(row)
    text = phosphate_bond_phil(row)
    assert "atom_selection_1 = chain Y and resseq 14 and resname Q2 and name P" in text
    assert "atom_selection_2 = chain X and resseq 8 and resname RX9 and name O3'" in text
    assert "symmetry_operation = -x+y,-x,z+1" in text
    assert "distance_ideal = 1.593" in text and "sigma = 0.02" in text
    assert text.count("action = add") == 1 and row == before


@pytest.mark.parametrize("change", ["nearest", "lost image", "zero", "OP3", "missing term", "changed bytes",
                                    "repeated source", "wrong torsion", "edited weight", "unsafe site"])
def test_an_incomplete_or_unbound_link_cannot_supply_a_bond(change):
    from nasolve.cif_phosphate_restraints import phosphate_bond_phil
    from nasolve.topostitch_recipe import recipe_digest
    r = inspection()
    g = r["native_reference_links"]["groups"][0]
    if change == "nearest":
        del r["registered_continuation"]
    elif change == "lost image":
        r["o3_image"] = "x,y,z"
    elif change == "zero":
        r["phosphate_atoms"]["OP2"]["occupancy"] = 0.
    elif change == "OP3":
        r["phosphate_atoms"]["OP3"] = {"element": "O", "occupancy": 1.}
    elif change == "missing term":
        g["terms"].pop()
    elif change == "changed bytes":
        g["terms_sha256"] = "b"*64
    elif change == "repeated source":
        g["links"][1] = g["links"][0]
    elif change == "wrong torsion":
        g["terms"][-1]["atoms"][-1][1] = "OP1"
    elif change == "edited weight":
        g["terms"][2]["parameters"]["weight"] = -1.
    else:
        r["phosphate"][0] = r["registered_continuation"]["target"]["coordinate_site"] = "Y:14 or all"
    if change != "changed bytes":
        g["terms_sha256"] = recipe_digest(g["terms"])
    with pytest.raises(ValueError):
        phosphate_bond_phil(r)


def test_live_reference_checks_fields_missing_from_the_standard_capture():
    from nasolve.cif_phosphate_restraints import ordinary_proxy_parameters
    term = inspection()["native_reference_links"]["groups"][0]["terms"][-1]
    value = dict(term["parameters"], origin_id=0, slack=0., limit=-1., top_out=False, sym_ops=None)
    assert ordinary_proxy_parameters(term, SimpleNamespace(**value))["limit"] == -1.
    for change in ({"slack": .2}, {"top_out": True}, {"limit": 15.}, {"alt_angle_ideals": [30.]},
                   {"angle_ideal": -123.}, {"periodicity": 1}, {"origin_id": 2},
                   {"sym_ops": [SimpleNamespace(is_unit_mx=lambda: False)]}):
        with pytest.raises(ValueError):
            ordinary_proxy_parameters(term, SimpleNamespace(**(value | change)))
    del value["slack"]
    with pytest.raises(ValueError):
        ordinary_proxy_parameters(term, SimpleNamespace(**value))


def test_cryst1_precision_accepts_the_mtz_floats_and_preserves_the_measured_cell():
    from nasolve.cif_phosphate_restraints import _cryst1_cell
    stored = [106.218,106.218,91.636,90.,90.,120.]
    native = [106.21800231933591,106.21800231933591,91.63600158691406,90.,90.,119.99999999999999]
    assert _cryst1_cell(native) == _cryst1_cell(stored)
    assert _cryst1_cell([106.2186, *native[1:]]) != _cryst1_cell(stored)
    assert _cryst1_cell([*native[:5], 119.994]) != _cryst1_cell(stored)


@pytest.mark.parametrize(("stored", "stored_charge", "prepared", "prepared_charge", "equal"), [
    ("Hg", "  ", "HG", "", True),
    ("CL", "1-", "Cl", "1-", True),
    ("Hg", "  ", "H", "", False),
    ("H", "", "D", "", False),
    ("Hg", "", "HG", "2+", False),
])
def test_phosphate_start_recognizes_element_spelling_and_preserves_charge(
        stored, stored_charge, prepared, prepared_charge, equal):
    from nasolve.cif_phosphate_restraints import _same_atomic_species

    before = SimpleNamespace(element=stored, charge=stored_charge)
    live = SimpleNamespace(element=prepared, charge=prepared_charge)
    assert _same_atomic_species(before, live) is equal


def test_phosphate_start_checks_anisou_and_its_independently_rounded_b():
    from math import pi
    from nasolve.cif_phosphate_restraints import _matching_displacement

    tensor = (0.5001, 0.6001, 0.7002, -0.0234, 0.0142, 0.0083)
    equivalent_b = sum(tensor[:3]) * 8 * pi**2 / 3
    source = SimpleNamespace(uij=tensor, b=47.39)
    live = SimpleNamespace(uij=tensor, b=equivalent_b)
    scatterer = SimpleNamespace(flags=SimpleNamespace(use_u_iso=lambda: False, use_u_aniso=lambda: True),
        u_iso_or_equiv=lambda cell: equivalent_b / (8*pi**2), u_cart_plus_u_iso=lambda cell: tensor)
    assert .005 < abs(source.b - equivalent_b) < .009
    assert _matching_displacement(source, live, scatterer, None)
    assert _matching_displacement(source, source, scatterer, None)
    assert not _matching_displacement(SimpleNamespace(uij=tensor,b=47.40), live, scatterer, None)

    # Exchanging principal components or changing a cross term preserves the trace.
    drift = (tensor[1], tensor[0], *tensor[2:])
    assert not _matching_displacement(source, SimpleNamespace(uij=drift,b=live.b), scatterer, None)
    off_diagonal = (*tensor[:5], tensor[5] + .0001)
    for change in (dict(u_cart_plus_u_iso=lambda cell: off_diagonal),
                   dict(flags=SimpleNamespace(use_u_iso=lambda: True, use_u_aniso=lambda: True)),
                   dict(u_iso_or_equiv=lambda cell: float("nan"))):
        assert not _matching_displacement(source, live, SimpleNamespace(**(vars(scatterer) | change)), None)


def test_phosphate_start_preserves_isotropic_b_and_its_scattering_mode():
    from math import pi
    from nasolve.cif_phosphate_restraints import _matching_displacement

    missing = (-1.,)*6
    source = SimpleNamespace(uij=missing, b=35.)
    scatterer = SimpleNamespace(flags=SimpleNamespace(use_u_iso=lambda: True, use_u_aniso=lambda: False),
                                u_iso_or_equiv=lambda cell: 35./(8*pi**2))
    assert _matching_displacement(source, source, scatterer, None)
    assert not _matching_displacement(source, SimpleNamespace(uij=missing,b=35.01), scatterer, None)
    assert not _matching_displacement(source, SimpleNamespace(uij=(1.,)*6,b=35.), scatterer, None)
    scatterer.u_iso_or_equiv = lambda cell: 35.01/(8*pi**2)
    assert not _matching_displacement(source, source, scatterer, None)


@pytest.mark.parametrize("records, accepted", [
    (["single"], True),
    (["forward", "reverse"], True),
    (["reverse", "forward"], True),
    (["forward"], False),
    (["reverse", "reverse"], False),
    (["single", "reverse"], False),
    (["single", "single"], False),
    (["forward", "reverse", "forward"], False),
    (["forward", "wrong-image"], False),
    (["forward", "wrong-weight"], False),
    (["forward", "wrong-origin"], False),
])
def test_one_physical_crystal_bond_includes_both_native_endpoint_gradients(monkeypatch, records, accepted):
    import sys
    import gemmi
    from nasolve import cif_phosphate_restraints as owner

    monkeypatch.setitem(sys.modules, "cctbx", SimpleNamespace(sgtbx=SimpleNamespace(rt_mx=gemmi.Op)))
    monkeypatch.setitem(sys.modules, "cctbx.geometry_restraints.linking_class", SimpleNamespace(
        linking_class=lambda: SimpleNamespace(get_origin_id=lambda name: 4)))
    obs = inspection()
    p, o = tuple(obs["phosphate"]), tuple(obs["o3"])
    labels = [p, o, (*o[:2], "C3'"), *((*p[:2], atom) for atom in ("OP1", "OP2", "O5'"))]
    monkeypatch.setattr(owner, "_labels", lambda hierarchy: labels)
    image = gemmi.Op(obs["o3_image"])
    shells = [[{} for _ in labels] for _ in range(2)]
    shells[0][0][1] = [image]
    for left, right in [(0, 2), (3, 1), (4, 1), (5, 1)]:
        shells[1][left][right] = [image]
    proxies = []
    for case in records:
        forward = case in ("forward", "single")
        proxies.append(SimpleNamespace(
            i_seq=0 if forward else 1, j_seq=1 if forward else 0,
            op=image if forward or case == "wrong-image" else image.inverse(),
            j_sym=0 if case == "single" else 1,
            distance_ideal=1.607, weight=2500. if case != "wrong-weight" else 1250.,
            origin_id=4 if case != "wrong-origin" else 0, top_out=False, slack=0., limit=-1.))
    mappings = SimpleNamespace(get_rt_mx_ji=lambda pair: pair.op)
    bonds = SimpleNamespace(simple=[], asu=proxies, asu_mappings=lambda: mappings)
    neighbors = SimpleNamespace(simple=[], asu=[])
    geometry = SimpleNamespace(shell_sym_tables=shells, pair_proxies=lambda sites_cart: SimpleNamespace(
        bond_proxies=bonds, nonbonded_proxies=neighbors))
    model = SimpleNamespace(get_hierarchy=lambda: None, restraints_manager=SimpleNamespace(geometry=geometry),
                            get_xray_structure=lambda: SimpleNamespace(sites_cart=lambda: ()))
    terms = [{"kind": "bond_simple", "parameters": {"distance_ideal": 1.607, "weight": 2500., "limit": -1.}}]
    if accepted:
        assert owner.verify_phosphate_bond(model, obs, terms) == {
            "bonds": 1, "second_shell_pairs": 4, "remaining_nonbonded": 0}
    else:
        with pytest.raises(ValueError):
            owner.verify_phosphate_bond(model, obs, terms)
