"""Coordinate construction from a canonical duplex, using independent link declarations."""
from hashlib import sha256
from math import dist

import pytest

from nasolve.cif_linked_preparation import _render, component_values
from .test_cif_internal_phosphorothioate import CODE
from .test_cif_phosphorothioate_sites import case, linkage


def construct(model, output, opts):
    from nasolve.cif_phosphorothioate_seed import construct_phosphorothioate_seed
    return construct_phosphorothioate_seed(model, output, **opts)


def atom_field(name):
    return (" " + name).ljust(4)


def fixture(tmp_path, *, sulfur="S2P", leave="OP3"):
    (source, reference, model, _), opts = case(tmp_path, sulfur=sulfur, leave=leave)
    lines = model.read_bytes().decode("ascii").splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line[17:20] != CODE:
            continue
        atom = line[12:16].strip()
        line = line[:17] + " DG" + line[20:]
        if atom in ("OP1", sulfur):
            name = "OP1" if atom == "OP1" else "OP2"
            line = line[:12] + atom_field(name) + line[16:76] + " O" + line[78:]
        lines[i] = line
    model.write_bytes("".join(lines).encode("ascii"))
    return model, dict(source=source, numerical_reference=reference, **opts)


def xyz(line):
    return [float(line[i:i+8]) for i in (30, 38, 46)]


def indices(lines, number):
    return {line[12:16].strip(): i for i, line in enumerate(lines)
            if line[:6] in ("ATOM  ", "HETATM") and int(line[22:26]) == number}


@pytest.mark.parametrize("sulfur,leave", [("S2P", "OP3"), ("SP", "OP2")])
def test_requested_volume_selects_the_ray_and_preserves_the_complete_model(tmp_path, sulfur, leave):
    parent, opts = fixture(tmp_path, sulfur=sulfur, leave=leave)
    original = parent.read_bytes()
    old = original.decode("ascii").splitlines(keepends=True)
    positions = indices(old, 4)
    out = tmp_path / "candidate.pdb"
    receipt = construct(parent, out, opts)
    assert parent.read_bytes() == original
    built = out.read_bytes().decode("ascii").splitlines(keepends=True)
    assert len(built) == len(old)
    result, = receipt["sites"]
    assert result["site"] == "D:4" and result["host_component"] == "DG"
    assert receipt["parent_sha256"] == sha256(original).hexdigest()
    assert receipt["output_sha256"] == sha256(out.read_bytes()).hexdigest()
    assert result["action"] == "CONSTRUCTED"
    assert result["site_geometry"]["phosphorus"]["declared_hand"] == opts["hands"]["D:4"]
    assert set(result["site_geometry"]["sugar_hands"]) == {"C1'", "C3'", "C4'"}
    assert [result["site_geometry"][r]["observed_O3_P_A"] for r in ("incoming","outgoing")] == pytest.approx([1.61,1.61],abs=.001)
    replaced = result["host_oxygen_replaced"]
    assert replaced == "OP2"
    for i, (before, after) in enumerate(zip(old, built)):
        if i not in positions.values():
            assert before == after
        else:
            assert before[:12] == after[:12] and before[54:76] == after[54:76]
            assert after[17:20] == CODE
            if i != positions[replaced]:
                assert xyz(before) == xyz(after)
    target = built[positions[replaced]]
    assert target[12:16].strip() == sulfur and target[76:78] == " S"
    assert dist(xyz(target), xyz(built[positions["P"]])) == pytest.approx(1.949, abs=.001)

    for name, other in (("OP1", "OP2"), ("OP2", "OP1")):
        i = positions[name]
        old[i] = old[i][:12] + atom_field(other) + old[i][16:]
    swapped = tmp_path / "different-names.pdb"
    swapped.write_bytes("".join(old).encode("ascii"))
    after_swap = tmp_path / "swapped-seed.pdb"
    assert construct(swapped, after_swap, opts)["sites"][0]["host_oxygen_replaced"] == "OP1"
    assert out.read_bytes() == after_swap.read_bytes()

    opposite = "negative" if opts["hands"]["D:4"] == "positive" else "positive"
    opts["hands"]["D:4"] = opposite
    other = tmp_path / "opposite-hand.pdb"
    with pytest.raises(ValueError, match="hand|chiral"):
        construct(parent, other, opts)
    assert not other.exists()
    opts["link_inputs"][0] = linkage(tmp_path, 3, "DG", CODE, "OTHER", retained="OP1",
                                     sulfur=sulfur, sign=1 if opposite == "positive" else -1)
    assert construct(parent, other, opts)["sites"][0]["host_oxygen_replaced"] == "OP1"
    assert other.read_bytes() != out.read_bytes()
    with pytest.raises(FileExistsError):
        construct(parent, out, opts)
    assert out.read_bytes() == after_swap.read_bytes()


def test_two_sites_with_independent_hands_and_an_already_occupied_site(tmp_path):
    parent, opts = fixture(tmp_path)
    original = parent.read_text().splitlines()
    rows = [line for line in original if line[:6] in ("ATOM  ", "HETATM")]
    second = []
    for i, line in enumerate(rows, len(rows)+1):
        second.append(line[:6] + f"{i:5d}" + line[11:22] + f"{int(line[22:26])+10:4d}"
                      + line[26:30] + f"{float(line[30:38])+25:8.3f}" + line[38:])
    first, opposite = opts["hands"]["D:4"], "negative" if opts["hands"]["D:4"] == "positive" else "positive"
    opts["hands"]["D:14"] = opposite
    opts["contexts"].append(dict(site="D:14", five_prime_state="linked", three_prime_state="linked",
                                 incoming_site="D:13", outgoing_site="D:15"))
    opts["link_inputs"].extend([linkage(tmp_path, 13, "DG", CODE, "NEXT_IN", retained="OP1", sulfur="S2P",
                                        sign=1 if opposite == "positive" else -1),
                                linkage(tmp_path, 14, CODE, "DT", "NEXT_OUT")])
    parent.write_text("\n".join([*rows, *second, "END", ""]))
    out = tmp_path / "both.pdb"
    receipt = construct(parent, out, opts)
    report = {r["site"]: r for r in receipt["sites"]}
    assert {site: r["site_geometry"]["phosphorus"]["declared_hand"] for site, r in report.items()} == {
        "D:4": first, "D:14": opposite}
    assert report["D:4"]["host_oxygen_replaced"] != report["D:14"]["host_oxygen_replaced"]
    assert len(receipt["link_inputs"]) == 4
    mixed = tmp_path / "mixed.pdb"
    completed = out.read_text().splitlines()
    mixed.write_text("\n".join([*rows, *completed[len(rows):], ""]))
    replay = tmp_path / "mixed-seed.pdb"
    actions = {r["site"]: r["action"] for r in construct(mixed, replay, opts)["sites"]}
    assert actions == {"D:4": "CONSTRUCTED", "D:14": "VALIDATED_EXISTING"}
    assert replay.read_bytes() == out.read_bytes()
    opts["contexts"].pop()
    opts["hands"].pop("D:14")
    with pytest.raises(ValueError, match="every instance"):
        construct(mixed, tmp_path/"undeclared.pdb", opts)
    assert not (tmp_path/"undeclared.pdb").exists()


@pytest.mark.parametrize("defect", ["host_identity", "host_element", "missing_base", "charged_oxygen",
                                   "anisou", "link", "chain_break", "degenerate_rays", "short_ray",
                                   "remote_flank", "flat_sugar", "collision", "base_name_in_source",
                                   "base_bond_orders_in_both_sources", "declared_parent", "missing_link"])
def test_declines_an_ambiguous_or_incompatible_parent_before_publication(tmp_path, defect):
    model, opts = fixture(tmp_path)
    lines = model.read_text().splitlines(keepends=True)
    loc = indices(lines, 4)
    if defect in ("anisou", "link"):
        lines.insert(0, "ANISOU    1\n" if defect == "anisou" else "LINK         O3'  DG D   3                 P    DG D   4\n")
    elif defect == "chain_break":
        lines.insert(min(loc.values()), "TER\n")
    elif defect == "host_identity":
        for i in loc.values():
            lines[i] = lines[i][:17] + " DA" + lines[i][20:]
    elif defect == "host_element":
        i = loc["N9"]
        lines[i] = lines[i][:76]+" C"+lines[i][78:]
    elif defect == "missing_base":
        lines.pop(loc["O6"])
    elif defect == "charged_oxygen":
        i = loc["OP2"]
        lines[i] = lines[i][:78]+"1-"+lines[i][78:]
    elif defect in ("degenerate_rays", "short_ray", "remote_flank", "flat_sugar"):
        i, j = {"degenerate_rays": (loc["OP1"], loc["OP2"]),
                "short_ray": (loc["OP1"], loc["P"]),
                "remote_flank": (indices(lines,5)["P"], loc["P"]),
                "flat_sugar": (loc["C1'"], loc["O4'"])}[defect]
        lines[i] = lines[i][:30] + lines[j][30:54] + lines[i][54:]
    elif defect == "collision":
        p, tip = xyz(lines[loc["P"]]), xyz(lines[loc["OP2"]])
        point = [a + (b-a)*1.949/dist(p, tip) for a, b in zip(p, tip)]
        lines.insert(-1, "HETATM  500  O   HOH W   1    " + "".join(f"{v:8.3f}" for v in point)
                     + "  1.00 20.00           O\n")
    elif defect == "missing_link":
        opts["link_inputs"].pop()
    elif defect == "declared_parent":
        source = opts["source"]
        values = component_values(source, CODE)
        values["_chem_comp.mon_nstd_parent_comp_id"] = ["DA"]
        source.write_text(_render(values, CODE))
    else:
        # Two matching dictionaries can describe the same noncanonical base.
        for path in (opts["source"], opts["numerical_reference"]):
            val = component_values(path, CODE)
            if defect == "base_name_in_source":
                for key, col in val.items():
                    if "atom_id" in key:
                        val[key] = ["NX" if n == "N2" else n for n in col]
            else:
                endpoints = zip(val["_chem_comp_bond.atom_id_1"], val["_chem_comp_bond.atom_id_2"])
                i = next(i for i,pair in enumerate(endpoints) if set(pair) == {"C6","O6"})
                val["_chem_comp_bond.value_order"][i] = "SING"
            path.write_text(_render(val, CODE))
    model.write_bytes("".join(lines).encode("ascii"))
    snapshot = model.read_bytes()
    out = tmp_path / "refused.pdb"
    with pytest.raises(ValueError):
        construct(model, out, opts)
    assert not out.exists() and model.read_bytes() == snapshot


def test_receipt_and_coordinates_survive_move_and_dangling_output_is_protected(tmp_path):
    old = tmp_path / "old"
    old.mkdir()
    parent, opts = fixture(old)
    out = old/"one.pdb"
    report = construct(parent, out, opts)
    moved = tmp_path/"moved"
    old.rename(moved)
    assert not old.exists()
    opts["source"] = moved/opts["source"].name
    opts["numerical_reference"] = moved/opts["numerical_reference"].name
    opts["link_inputs"] = [(moved/c.name, moved/p.name) for c, p in opts["link_inputs"]]
    assert construct(moved/parent.name, moved/"two.pdb", opts) == report
    assert (moved/"one.pdb").read_bytes() == (moved/"two.pdb").read_bytes()
    occupied = moved/"in-process.pdb"
    occupied.symlink_to(moved/"not-created.pdb")
    with pytest.raises(FileExistsError):
        construct(moved/parent.name, occupied, opts)
    assert occupied.is_symlink() and not occupied.exists()


@pytest.mark.parametrize("defect", [
    "competing_donor", "competing_phosphorus", "disconnected_reference", "unbonded_parent_oxygen",
])
def test_rejects_an_additional_covalent_partner_or_unbonded_target(tmp_path, defect):
    parent, opts = fixture(tmp_path)
    lines = parent.read_text().splitlines(keepends=True)
    if defect == "disconnected_reference":
        reference = opts["numerical_reference"]
        text = reference.read_text()
        assert text.count("1.949 ") == 1
        reference.write_text(text.replace("1.949 ", "2.450 "))
    elif defect == "unbonded_parent_oxygen":
        loc = indices(lines, 4)
        line = lines[loc["OP2"]]
        p, tip = xyz(lines[loc["P"]]), xyz(line)
        point = [x + (y - x) * 2.16 / dist(p, tip) for x, y in zip(p, tip)]
        lines[loc["OP2"]] = line[:30] + "".join(f"{v:8.3f}" for v in point) + line[54:]
        parent.write_text("".join(lines))
    else:
        loc = indices(lines, 4)
        if defect == "competing_donor":
            atom = lines[indices(lines, 3)["O3'"]]
            point = xyz(atom)
            point[0] += 0.1
        else:
            atom = lines[loc["P"]]
            p, tip = xyz(atom), xyz(lines[loc["OP2"]])
            # The extra P lies 1.9 A beyond the sulfur along its own ray.
            point = [x + (y - x) * (1.949 + 1.9) / dist(p, tip) for x, y in zip(p, tip)]
        lines.insert(-1, atom[:6] + "  500" + atom[11:21] + "W  50" + atom[26:30]
                     + "".join(f"{v:8.3f}" for v in point) + atom[54:])
        parent.write_text("".join(lines))
    output = tmp_path / "no-seed.pdb"
    with pytest.raises(ValueError, match="(?i)contact|bond|phosphorus"):
        construct(parent, output, opts)
    assert not output.exists()
