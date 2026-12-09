"""Atom ordering is a source-table permutation, never a chemistry repair."""
from copy import deepcopy
from itertools import permutations

import pytest

from nasolve.cif_linked_preparation import component_values, _render
from nasolve.ligand_profiles import _emit, _blocks
from tests.test_cif_stereochemistry_audit import tetrahedron, write


def prepare(source, output, code="Q17"):
    from nasolve.cif_connected_atom_order import prepare_connected_atom_order
    return prepare_connected_atom_order(source, code, output)


@pytest.mark.parametrize("defect", ["none", "source bond", "missing bond", "extra bond",
                                    "duplicate", "wrong order", "ambiguous", "unknown atom",
                                    "rejected candidate", "wrong exception", "bad width"])
def test_reordering_requires_one_extra_heavy_bond_identified_by_the_native_failure(defect):
    from nasolve.cif_connected_atom_order import unlisted_builder_bond
    from nasolve.cif_stereochemistry_audit import _graph
    values, _ = tetrahedron()
    elements, bonds, _, _ = _graph(values)
    terminal = sorted(n for n in elements if elements[n] not in {"H", "D"}
                      and sum(n in edge for edge in bonds) == 1)
    extra = tuple(terminal[:2])
    rows = [["Q17", *edge, order.lower(), "1.430", "0.020"] for edge, order in bonds.items()]
    rows.append(["Q17", *extra, "single", "5.061", "0.040"])
    diagnostic = {"blocking_stage": "NATIVE_BUILDER", "candidate_state": "ABSENT", "builder_started": True,
                  "native_exception": {"exception_type": "Sorry", "message": "Bond length too long : 5.06"}}
    if defect == "source bond":
        rows.pop()
        rows[0][-2] = "5.061"
    elif defect == "missing bond": rows.pop(0)
    elif defect == "extra bond": rows.append(["Q17", terminal[0], terminal[2], "single", "1.500", "0.030"])
    elif defect == "duplicate": rows.append(rows[0])
    elif defect == "wrong order": rows[0][3] = "triple"
    elif defect == "ambiguous": rows[0][-2] = "5.062"
    elif defect == "unknown atom": rows[-1][1] = "QQ"
    elif defect == "rejected candidate": diagnostic["candidate_state"] = "RETAINED_REJECTED"
    elif defect == "wrong exception": diagnostic["native_exception"]["message"] = "coordinates unavailable"
    elif defect == "bad width": rows[-1][-1] = "nan"
    log = "\n".join(" ".join(row) for row in rows)
    value = unlisted_builder_bond(values, "Q17", diagnostic, log)
    if defect == "none":
        assert value == {"atoms": list(extra), "native_length_angstrom": 5.061,
                         "source_bonds_matched": len(bonds)}
    else:
        assert value is None


@pytest.mark.parametrize("defect", ["none", "unreported", "partial print", "outside ring", "unapproved system"])
def test_extra_bond_after_a_whole_authorized_aromatic_conversion(tmp_path, defect):
    from nasolve.cif_connected_atom_order import unlisted_builder_bond
    from nasolve.cif_source_representation import generation_representation_contract
    from nasolve.cif_stereochemistry_audit import _graph
    from tests.test_cif_purine_representation import POLICY, pair

    source, _ = pair()
    path = write(tmp_path / "purine.cif", source)
    contract = generation_representation_contract(path, "Q17", POLICY)
    systems = contract["allowed_systems"]
    ring = {tuple(edge) for edge in systems[0]}
    bonds = _graph(source)[1]
    rows = {edge: ("aromatic" if edge in ring else order.lower()) for edge, order in bonds.items()}
    if defect == "partial print":
        edge = sorted(ring)[0]
        rows[edge] = bonds[edge].lower()
    if defect == "outside ring":
        rows[("C6", "N6")] = "aromatic"
    observed = [] if defect == "unreported" else systems
    if defect == "unapproved system":
        observed = [systems[0][:-1]]
    text = "\n".join(f"Q17 {a} {b} {order} 1.400 0.020" for (a, b), order in rows.items())
    text += "\nQ17 C2 R single 5.779 0.040"
    diagnostic = {"blocking_stage": "NATIVE_BUILDER", "candidate_state": "ABSENT", "builder_started": True,
                  "native_exception": {"exception_type": "Sorry", "message": "Bond length too long : 5.78"}}
    proof = unlisted_builder_bond(source, "Q17", diagnostic, text,
        allowed_systems=systems, converted_systems=observed)
    if defect == "none":
        assert proof == {"atoms": ["C2", "R"], "native_length_angstrom": 5.779,
                         "source_bonds_matched": len(bonds), "converted_systems": systems}
    else:
        assert proof is None


@pytest.mark.parametrize("defect", ["none", "missing edge", "extra edge", "duplicate", "legacy with conversion"])
def test_relocated_ring_conversion_proof_is_checked_against_the_original_source(tmp_path, defect):
    from hashlib import sha256
    from nasolve import cif_acquisition_recovery as recovery
    from nasolve.cif_source_representation import generation_representation_contract
    from nasolve.cif_stereochemistry_audit import _graph
    from tests.test_cif_purine_representation import POLICY, pair

    values, _ = pair()
    source = write(tmp_path / "original.cif", values)
    recipe = {"bond_representation_policy": POLICY, "source_input_policy": recovery.CONNECTED_INPUT_POLICY}
    request = {"component": "Q17", "recipe": recipe, "source_sha256": sha256(source.read_bytes()).hexdigest()}
    previous = dict(request, recipe=dict(recipe, source_input_policy=recovery.SOURCE_INPUT_POLICY))
    systems = generation_representation_contract(source, "Q17", POLICY)["allowed_systems"]
    pins = ("acquisition_request", "acquisition_attempt", "acquisition_completion",
            "generation_attempt", "generation_completion", "generation_receipt")
    consumer = {"version": "fixture"}
    proof = {"policy_id": recovery.REPRESENTATION_POLICY, "component": "Q17", "attempt": 1,
        "consumer": recovery._fingerprint(consumer), "previous_dictionary_request": recovery._fingerprint(previous),
        "records": dict.fromkeys(pins, "a" * 64), "bond": {"atoms": ["C2", "R"],
        "native_length_angstrom": 5.779, "source_bonds_matched": len(_graph(values)[1]), "converted_systems": systems}}
    if defect == "missing edge":
        systems[0].pop()
    elif defect == "extra edge":
        systems[0].append(["C6", "N6"])
    elif defect == "duplicate":
        systems.append(deepcopy(systems[0]))
    elif defect == "legacy with conversion":
        proof["policy_id"] = recovery.POLICY_ID
    if defect == "none":
        recovery.validate_connected_order_failure(proof, source, request, consumer)
    else:
        with pytest.raises(ValueError, match="(ring conversion|extra bond)"):
            recovery.validate_connected_order_failure(proof, source, request, consumer)


def permute(values, indices):
    return {k: [v[i] for i in indices] if k.lower().startswith("_chem_comp_atom.") else deepcopy(v)
            for k, v in values.items()}


def rows(values):
    names = values["_chem_comp_atom.atom_id"]
    return {n: {k: v[i] for k, v in values.items() if k.startswith("_chem_comp_atom.")}
            for i, n in enumerate(names)}


@pytest.mark.parametrize("legacy", [False, True])
def test_permutation_preserves_every_atom_field_and_nonatom_declaration(tmp_path, legacy):
    _, v = tetrahedron()
    v["_chem_comp_atom.custom_note"] = ["centre", "oxygen", "nitrogen", "carbon", "hydrogen"]
    v["_chem_comp_atom.charge"][2] = "1"
    v["_chem_comp_atom.pdbx_ordinal"] = ["17", "5", "42", "8", "1"]
    v["_chem_comp_bond.pdbx_stereo_config"] = ["N"] * 4
    source = tmp_path / "source.cif"
    source.write_text(_render(v, "Q17") if legacy else _emit(v))
    before = source.read_bytes(), source.stat().st_mtime_ns
    output = tmp_path / "output.cif"
    report = prepare(source, output)
    after = component_values(output, "Q17")
    assert rows(after) == rows(v)
    assert {k: x for k, x in after.items() if not k.startswith("_chem_comp_atom.")} == {
        k: x for k, x in component_values(source, "Q17").items() if not k.startswith("_chem_comp_atom.")}
    assert report["output_atom_order"] == ["C", "CTR", "N", "O", "H"]
    assert report["changed"] is True
    assert report["chemical_declarations"] == "PRESERVED"
    assert report["native_qualification"] == "NOT_RUN" and not report["automatic_adoption"]
    assert (source.read_bytes(), source.stat().st_mtime_ns) == before
    if legacy:
        assert _blocks(source)[0].text == _blocks(output)[0].text
    second = tmp_path / "second.cif"
    assert prepare(output, second)["changed"] is False
    assert second.read_bytes() == output.read_bytes()


def test_all_input_permutations_have_same_heavy_traversal_and_exact_hydrogen_rows(tmp_path):
    v, _ = tetrahedron()
    v["_chem_comp_atom.type_symbol"][-1] = "D"
    expected = None
    for i, order in enumerate(permutations(range(5))):
        source = write(tmp_path / f"source-{i}.cif", permute(v, order))
        output = tmp_path / f"output-{i}.cif"
        report = prepare(source, output)
        result = component_values(output, "Q17")
        assert rows(result) == rows(v)
        assert expected is None or result == expected
        expected = result
        assert report["output_atom_order"][-1] == "H"


@pytest.mark.parametrize("defect", ["duplicate_atom", "ragged_atom", "duplicate_edge", "self_edge",
    "unknown_endpoint", "disconnected_heavy", "hydrogen_bridge", "hydrogen_pair", "case_alias",
    "second_component", "hidden_block", "wrong_code", "unknown_order"])
def test_ambiguous_or_unsupported_inputs_fail_before_creating_output(tmp_path, defect):
    v, _ = tetrahedron()
    a, b = "_chem_comp_atom.", "_chem_comp_bond."
    if defect == "duplicate_atom": v[a + "atom_id"][1] = "CTR"
    if defect == "ragged_atom": v[a + "custom"] = ["x"]
    if defect == "duplicate_edge": v[b + "atom_id_2"][1] = "O"
    if defect == "self_edge": v[b + "atom_id_2"][1] = "CTR"
    if defect == "unknown_endpoint": v[b + "atom_id_2"][1] = "MISSING"
    if defect == "disconnected_heavy":
        for k in list(v):
            if k.startswith(b): v[k] = v[k][1:]
    if defect == "hydrogen_bridge": v[a + "type_symbol"][0] = "H"
    if defect == "hydrogen_pair": v[a + "type_symbol"] = ["H"] * 5
    if defect == "case_alias": v[a + "ATOM_ID"] = list(v[a + "atom_id"])
    if defect == "unknown_order": v[b + "value_order"][0] = "?"
    source = tmp_path / "source.cif"
    # Render a ragged atom loop as a separate scalar field, which parsers retain.
    custom = v.pop(a + "custom", None)
    text = _emit(v)
    if custom: text += a + "custom x\n"
    if defect == "second_component": text += _emit(tetrahedron("ZZ9")[0])
    if defect == "hidden_block": text += "data_hidden\n_private.value opaque\n"
    source.write_text(text)
    output = tmp_path / "out.cif"
    with pytest.raises(ValueError): prepare(source, output, "BAD" if defect == "wrong_code" else "Q17")
    assert not output.exists()


@pytest.mark.parametrize("kind", ["existing", "source", "symlink", "symlink_parent"])
def test_output_ownership_prevents_overwrite_and_path_aliases(tmp_path, kind):
    source = write(tmp_path / "source.cif", tetrahedron()[0])
    output = tmp_path / "output.cif"
    if kind == "existing": output.write_text("owned by someone else")
    if kind == "source": output = source
    if kind == "symlink": output.symlink_to(source)
    if kind == "symlink_parent":
        (tmp_path / "real").mkdir(); (tmp_path / "alias").symlink_to(tmp_path / "real", target_is_directory=True)
        output = tmp_path / "alias/output.cif"
    before = source.read_bytes()
    with pytest.raises((ValueError, FileExistsError)): prepare(source, output)
    assert source.read_bytes() == before
    if kind == "existing": assert output.read_text() == "owned by someone else"


def test_seed_is_only_a_permutation_not_a_claim_of_native_graph_invariance(tmp_path):
    # Ring entered through R3, rather than its first lexical atom R1.
    a, b = "_chem_comp_atom.", "_chem_comp_bond."
    names = ["C", "R1", "R2", "R3", "LINK", "H"]
    v = {"data_": "Q17", "_chem_comp.id": ["Q17"], a + "comp_id": ["Q17"] * 6,
         a + "atom_id": names, a + "type_symbol": ["C"] * 5 + ["H"], a + "charge": ["0"] * 6,
         b + "comp_id": ["Q17"] * 6, b + "atom_id_1": ["C", "LINK", "R1", "R2", "R3", "C"],
         b + "atom_id_2": ["LINK", "R3", "R2", "R3", "R1", "H"], b + "value_order": ["SING"] * 6}
    source = write(tmp_path / "source.cif", v); out = tmp_path / "out.cif"
    result = prepare(source, out)
    assert result["output_atom_order"] == ["C", "LINK", "R3", "R1", "R2", "H"]
    assert rows(component_values(out, "Q17")) == rows(v)
    assert result["native_qualification"] == "NOT_RUN"


@pytest.mark.parametrize('printed,error,ambiguous,accepted',[
    ('5.775','5.77',False,True),('4.015','4.02',False,True),
    ('5.776','5.77',False,False),('5.774','5.77',True,False),
    ('5.775','5.77',True,False)])
def test_two_and_three_decimal_native_lengths_use_overlapping_rounding_intervals(printed,error,ambiguous,accepted):
    from nasolve.cif_connected_atom_order import unlisted_builder_bond
    from nasolve.cif_stereochemistry_audit import _graph
    values,_=tetrahedron();elements,bonds,_,_=_graph(values)
    terminal=sorted(n for n in elements if elements[n] not in {'H','D'} and sum(n in e for e in bonds)==1)
    extra=tuple(terminal[:2])
    rows=[['Q17',*edge,order.lower(),'1.430','0.020'] for edge,order in bonds.items()]
    rows.append(['Q17',*extra,'single',printed,'0.040'])
    if ambiguous:rows[0][-2]=printed
    diagnostic=dict(blocking_stage='NATIVE_BUILDER',candidate_state='ABSENT',builder_started=True,
        native_exception=dict(exception_type='Sorry',message='Bond length too long : '+error))
    result=unlisted_builder_bond(values,'Q17',diagnostic,'\n'.join(' '.join(r) for r in rows))
    assert (result is not None)==accepted
