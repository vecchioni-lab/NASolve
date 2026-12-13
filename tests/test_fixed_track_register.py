import json
from hashlib import sha256

import pytest

gemmi = pytest.importorskip("gemmi")

from nasolve.fixed_track_register import main, preview_register


def triangle(tmp_path, *, as_cif=False, source_centre_start=1, centre_start=1,
             terminal_phosphate=False, symmetric=False):
    rods = list("BDF")
    outer = list("ACE")
    axes = ["AACT", "CGTG", "GATC"] if not symmetric else ["AACT"] * 3
    sequences = {**dict(zip(rods, axes)), **{s: [None] * 2 for s in outer}, "G": [None] * 6}
    slots = {}
    for i, rod in enumerate(rods):
        for k in range(1, 5):
            slots[rod, k] = [rod, "A", k]
        opposite = [(outer[i], 2), ("G", 2 * i + 2), ("G", 2 * i + 1), (outer[(i + 1) % 3], 1)]
        for k, (strand, position) in enumerate(opposite, 1):
            slots[strand, position] = [rod, "B", k]
            sequences[strand][position-1] = dict(zip("ACGT", "TGCA"))[axes[i][k-1]]
    sequences = {strand: "".join(seq) for strand, seq in sequences.items()}
    structure = gemmi.Structure()
    structure.cell, structure.spacegroup_hm = gemmi.UnitCell(200, 200, 200, 90, 90, 90), "P 1"
    model, sites = gemmi.Model("1"), []
    for chain_index, (strand, seq) in enumerate(sorted(sequences.items())):
        # The drawing and author IDs deliberately differ.
        chain = gemmi.Chain(chr(ord("P") + chain_index))
        start = source_centre_start if strand == "G" else 1
        for i in range(len(seq)):
            n = (i + start - 1) % len(seq) + 1
            coord = gemmi.Residue()
            num, ins = 100 + i, "B" if i == 1 else " "
            coord.name, coord.seqid = "D" + seq[n-1], gemmi.SeqId(num, ins)
            names = {"O3'": 2.4, "O5'": .8, "C1'": 1.3}
            if i or (terminal_phosphate and strand == "A"):
                names.update(P=0, OP1=-.4, OP2=.4)
            for name, dx in names.items():
                atom = gemmi.Atom()
                atom.name, atom.element, atom.occ = name, gemmi.Element(name[0]), 1.
                atom.pos = gemmi.Position(4 * i + dx, chain_index * 8, 0)
                coord.add_atom(atom)
            chain.add_residue(coord)
            sites.append({"drawing": [strand, n], "track": slots[strand, n],
                          "model": [chain.name, num, ins.strip()]})
        model.add_chain(chain)
    structure.add_model(model)
    path = tmp_path / ("source.cif" if as_cif else "source.pdb")
    if as_cif:
        structure.make_mmcif_document().write_file(str(path))
    else:
        structure.write_pdb(str(path))
    ledger = {"schema": "nasolve.fixed-track-ledger/1", "model_sha256": sha256(path.read_bytes()).hexdigest(),
              "rods": rods, "centre": "G", "source_centre_start": source_centre_start,
              "drawing_sequences": sequences, "five_prime": {s: "OH" for s in sequences},
              "sites": sites}
    if terminal_phosphate:
        ledger["five_prime"]["A"] = "P"
    ledger_path = tmp_path / "slots.json"
    ledger_path.write_text(json.dumps(ledger))
    target = tmp_path / "order.txt"
    ordered = dict(sequences)
    ordered["G"] = ordered["G"][centre_start-1:] + ordered["G"][:centre_start-1]
    target.write_text("".join(f">{chain}\n{sequence}\n" for chain, sequence in sorted(ordered.items())))
    return path, ledger_path, target


def preview(paths, *, shift=0, start=1):
    return preview_register(*paths, centre_start=start, rod_shift=shift)


def test_identity_retains_materials_and_all_directed_edges(tmp_path):
    paths = triangle(tmp_path)
    result = preview(paths)
    assert len(result["sites"]) == 24 and len(result["directed_edges"]) == 17
    assert result["changed_bases"] == 0 and result["new_edges"] == result["removed_edges"] == []
    assert result["removed_phosphate_sites"] == result["restored_phosphate_sites"] == []
    assert all(row["raw_O3_to_existing_P_A"] == pytest.approx(1.6) for row in result["directed_edges"])
    assert result["centre_cut"]["raw_O3_to_existing_P_A"] is None
    assert result["centre_cut"]["raw_O3_O5_A"] == pytest.approx(21.6)


def test_centre_only_recut_changes_one_link_and_one_phosphate(tmp_path):
    result = preview(triangle(tmp_path, centre_start=3, as_cif=True), start=3)
    addition, = result["new_edges"]
    removal, = result["removed_edges"]
    assert addition["model_sites"] == [["V", 105, ""], ["V", 100, ""]]
    assert addition["raw_O3_to_existing_P_A"] is None
    assert addition["raw_O3_O5_A"] == pytest.approx(21.6)
    assert removal["model_sites"] == [["V", 101, "B"], ["V", 102, ""]]
    assert result["five_prime_sites"]["G"]["model"] == ["V", 102, ""]
    assert result["restored_phosphate_sites"] == [["V", 100, ""]]
    assert result["removed_phosphate_sites"] == [["V", 102, ""]]
    assert result["changed_bases"] == 0


def test_nonzero_shift_preserves_each_face_and_slot_and_literal_direction(tmp_path):
    paths = triangle(tmp_path, source_centre_start=5, centre_start=3)
    result = preview(paths, shift=1, start=3)
    assert result["changed_bases"] > 0
    assert len({tuple(r["model"]) for r in result["sites"]}) == 24
    for row in result["sites"]:
        t, old = row["target_track"], row["old_track"]
        assert old[0] == {"B":"D", "D":"F", "F":"B"}[t[0]]
        assert t[1:] == old[1:]
    first = next(row for row in result["sites"] if row["target_linear"] == ["G", 1])
    assert first["target_drawing"] == ["G", 3] and first["source_drawing"] == ["G", 5]
    assert first["model"] == ["V", 100, ""]


def test_symmetric_cycle_can_be_indistinguishable(tmp_path):
    result = preview(triangle(tmp_path, symmetric=True, centre_start=5), shift=1, start=5)
    assert result["same_material_on_fixed_sites"] is True
    assert result["new_edges"] == result["removed_edges"] == []
    assert result["changed_bases"] == 0


def test_phosphorylated_true_end_remains_phosphorylated_on_other_rod(tmp_path):
    source, ledger, sequence = triangle(tmp_path, terminal_phosphate=True)
    same = preview((source, ledger, sequence))
    assert same["five_prime_sites"]["A"]["group"] == "P"
    assert same["five_prime_sites"]["A"]["old_phosphate_atoms"] == ["P", "OP1", "OP2"]
    shifted = preview((source, ledger, sequence), shift=1)
    first = shifted["five_prime_sites"]["A"]
    assert first["group"] == "P" and first["target_phosphate"] and not first["old_phosphate"]
    assert first["model"] in shifted["restored_phosphate_sites"]


@pytest.mark.parametrize("error, message", [
    ("model_sha", "SHA-256"), ("duplicate", "one-to-one"), ("incomplete", "coverage"),
    ("sequence", "open drawing"), ("source_sequence", "Source sequence mismatch"),
    ("order", "residue order"), ("polarity", "polarity"), ("source_5prime", "phosphate inventory"),
    ("shift_slot", "No matching fixed slot"), ("ambiguous_alternate", "altloc"),
])
def test_invalid_or_ambiguous_physical_assignment_fails_closed(tmp_path, error, message):
    paths = triangle(tmp_path)
    model, path, target = paths
    ledger = json.loads(path.read_text())
    sites = {(c, i): s for s in ledger["sites"] for c, i in [s["drawing"]]}
    if error == "model_sha":
        ledger["model_sha256"] = "0" * 64
    elif error == "duplicate":
        sites["B", 2]["model"] = sites["B", 3]["model"]
    elif error == "incomplete":
        ledger["sites"].pop()
    elif error == "sequence":
        target.write_text(target.read_text().replace(ledger["drawing_sequences"]["F"], "TTTT"))
    elif error == "source_sequence":
        ledger["drawing_sequences"]["F"] = "TTTT"
        target.write_text(target.read_text().replace("GATC", "TTTT"))
    elif error == "order":
        a, b = sites["B", 2], sites["B", 1]
        # Adjacent original bases are both A, so sequence alone cannot catch this.
        a["model"], b["model"] = b["model"], a["model"]
        ledger["five_prime"]["B"] = "P"
    elif error == "polarity":
        sites["B", 1]["track"][2], sites["B", 2]["track"][2] = 2, 1
    elif error == "source_5prime":
        ledger["five_prime"]["A"] = "P"
    elif error == "shift_slot":
        for site in sites.values():
            if site["track"][0] == "B":
                site["track"][2] += 5
    elif error == "ambiguous_alternate":
        structure = gemmi.read_pdb(str(model))
        residue = structure[0][0][1]
        atom = residue.find_atom("O3'", "*")
        second = atom.clone()
        atom.altloc, atom.occ = "A", .5
        second.altloc, second.occ = "B", .5
        second.pos.x += 1
        residue.add_atom(second)
        structure.write_pdb(str(model))
        ledger["model_sha256"] = sha256(model.read_bytes()).hexdigest()
    path.write_text(json.dumps(ledger))
    with pytest.raises(ValueError, match=message):
        preview(paths, shift=1)
    if error == "ambiguous_alternate":
        sites["A", 2]["altloc"] = "B"
        path.write_text(json.dumps(ledger))
        assert any(s["altloc"] == "B" for s in preview(paths)["sites"])


def test_preview_cli_reports_true_author_addresses_and_preserves_inputs(tmp_path, capsys):
    paths = triangle(tmp_path, as_cif=True, centre_start=3)
    args = [str(p) for p in paths] + ["--centre-start", "3", "--rod-shift", "0"]
    original = [p.read_bytes() for p in paths]
    assert main(args) == 0
    assert "G 5′ OH on V:102" in capsys.readouterr().out
    assert main(args + ["--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["sources"]["model"]["sha256"] == sha256(original[0]).hexdigest()
    assert report["conserved_edges"] == 16
    assert [p.read_bytes() for p in paths] == original
    assert main(args + ["--model-number", "4"]) == 2
    assert "exactly one model" in capsys.readouterr().err


def test_terminal_op3_and_legacy_o3p_are_accounted_for(tmp_path):
    paths = triangle(tmp_path, terminal_phosphate=True)
    model, ledger_path, _ = paths
    structure = gemmi.read_pdb(str(model))
    phosphate = structure[0][0][0].find_atom("OP1", "*").clone()
    phosphate.name = "O3P"
    structure[0][0][0].add_atom(phosphate)
    def refresh():
        structure.write_pdb(str(model))
        ledger = json.loads(ledger_path.read_text())
        ledger["model_sha256"] = sha256(model.read_bytes()).hexdigest()
        ledger_path.write_text(json.dumps(ledger))
    refresh()
    assert preview(paths)["five_prime_sites"]["A"]["old_phosphate_atoms"] == ["P", "OP1", "OP2", "OP3"]
    structure[0][0][1].add_atom(phosphate)
    refresh()
    with pytest.raises(ValueError, match="internal.*OP3"):
        preview(paths)


def test_odd_rod_permutation_keeps_polarity_and_identifies_long_raw_crossovers(tmp_path, capsys):
    paths = triangle(tmp_path)
    args = [str(p) for p in paths] + ["--centre-start", "1", "--rod-order", "D", "B", "F", "--json"]
    assert main(args) == 0
    odd = json.loads(capsys.readouterr().out)
    assert odd["rod_assignment"] == "reversed_cyclic_order" and odd["rod_shift"] is None
    assert odd["target_rod_to_source_rod"] == {"B": "D", "D": "B", "F": "F"}
    baseline = {tuple(r["source_drawing"]):r for r in preview(paths)["sites"]}
    assert len(odd["new_edges"]) > 0
    for row in odd["sites"]:
        assert row["C1_A"] == baseline[tuple(row["source_drawing"])]["C1_A"]
        assert row["target_track"][1:] == row["old_track"][1:]
    assert max(e["raw_O3_O5_A"] for e in odd["new_edges"] if e["crossover"]) > 10
    with pytest.raises(ValueError, match="permutation"):
        preview_register(*paths, centre_start=1, rod_order=["B", "B", "D"])
    with pytest.raises(ValueError, match="exactly one"):
        preview_register(*paths, centre_start=1, rod_order=["B", "F", "D"], rod_shift=1)
    even = preview_register(*paths, centre_start=1, rod_order=["D", "F", "B"])
    assert even == preview(paths, shift=1)
