import json
from hashlib import sha256

import pytest

pytest.importorskip("gemmi")

from nasolve.fixed_track_ledger import build_ledger, main
from nasolve.fixed_track_register import preview_register
from nasolve.pre_mr_drawing import write_layout
from .test_fixed_track_register import triangle


def registered_fixture(root, *, centre_start=3, as_cif=True, terminal_phosphate=False):
    """Make an independently numbered author model and its reviewed three-rod layout."""
    model, manual, target = triangle(root, source_centre_start=centre_start, centre_start=centre_start,
                                     as_cif=as_cif, terminal_phosphate=terminal_phosphate)
    ledger = json.loads(manual.read_bytes())
    drawn = ledger["drawing_sequences"]
    slots = {tuple(s["track"]): s["drawing"] for s in ledger["sites"]}
    groups = []
    for rod in ledger["rods"]:
        runs = []
        for slot in range(1, len(drawn[rod]) + 1):
            partner, n = slots[rod, "B", slot]
            runs.append([[rod, slot, slot], [partner, n, n]])
        groups.append({"boxes": [rod], "runs": runs})
    raw = {"schema": "naprep.pair-register/2", "motif": "tensegrity_triangle", "numbering": "drawing",
           "design": "s02-d01", "slide": 2, "deck": {"file": "deck.pptx", "sha256": "a" * 64},
           "designs": {"file": "designs.json", "sha256": "b" * 64},
           "strands": [{"strand": n, "chain": chain, "sequence": seq, "closed_loop_in_drawing": chain == "G"}
                       for n, (chain, seq) in enumerate(sorted(drawn.items()), 1)],
           "groups": groups, "counts": {"pairs": 12, "unassigned_nt": 0}, "open_issues": [], "held_groups": []}
    drawing = root / "original.json"
    drawing.write_text(json.dumps(raw))
    packet = root / "layout"
    write_layout(target, drawing, packet, ["B", "D", "F"], "hydroxyl", {"G": centre_start}, [])
    return model, packet / "layout.json", dict(zip("ABCDEFG", "PQRSTUV")), manual


def args(model, layout, assignments, out):
    return [str(model), str(layout), "--output", str(out),
            *[s for chain, author in assignments.items() for s in ("--chain", f"{chain}={author}")]]


@pytest.mark.parametrize("as_cif", [False, True])
def test_derived_ledger_matches_manual_and_replays_after_relocation(tmp_path, as_cif):
    inp = tmp_path / "input"
    inp.mkdir()
    model, layout, assignments, manual = registered_fixture(inp, as_cif=as_cif)
    out = tmp_path / "output"
    assert main(args(model, layout, assignments, out)) == 0
    built = json.loads((out / "ledger.json").read_bytes())
    expected = json.loads(manual.read_bytes())
    sort_key = lambda site: site["drawing"]
    assert sorted(built.pop("sites"), key=sort_key) == sorted(expected.pop("sites"), key=sort_key)
    assert built == expected
    inp.rename(tmp_path / "old-path-gone")
    dst = tmp_path / "elsewhere"
    out.rename(dst)
    receipt = json.loads((dst / "manifest.json").read_bytes())
    refs = receipt["artifacts"]
    assert not any(str(tmp_path) in json.dumps(v) for v in refs.values())
    for ref in refs.values():
        assert sha256((dst / ref["path"]).read_bytes()).hexdigest() == ref["sha256"]
    replay = preview_register(*(dst / refs[k]["path"] for k in ("model", "ledger", "target")),
                              rod_shift=0, centre_start=3)
    assert replay["same_material_on_fixed_sites"] and replay["conserved_edges"] == 17
    assert replay["centre_cut"]["source_drawing"] == [["G", 2], ["G", 3]]
    assert replay["five_prime_sites"]["G"]["model"] == ["V", 100, ""]


@pytest.mark.parametrize("mutation,reason", [
    ("missing", "assignment"), ("unknown", "assignment"), ("reuse", "distinct"),
    ("duplicate", "more than once"), ("capped", "phosphate"), ("damaged-target", "target"),
    ("damaged-drawing", "drawing"), ("wrong-origin", "drawing"), ("missing-nucleotide", "count"),
    ("zero-occupancy-cap", "phosphate"), ("changed-base", "sequence mismatch"), ("missing-oxygen", "OP1"), ("short-circuit", "already exists")
])
def test_refusals_preserve_sources_and_publish_nothing(tmp_path, capsys, mutation, reason):
    import gemmi
    model, layout, assignments, _ = registered_fixture(tmp_path, terminal_phosphate=(mutation in {"capped", "zero-occupancy-cap"}))
    out = tmp_path / "out"
    extras = []
    if mutation == "missing":
        del assignments["G"]
    elif mutation == "unknown":
        assignments["X"] = assignments.pop("G")
    elif mutation == "reuse":
        assignments["G"] = assignments["A"]
    elif mutation == "duplicate":
        extras = ["--chain", "G=V"]
    elif mutation == "damaged-target":
        (layout.parent / "target.txt").write_text(">A\nTT\n")
    elif mutation == "damaged-drawing":
        with (layout.parent / "drawing.json").open("a") as stream:
            stream.write(" ")
    elif mutation == "wrong-origin":
        card = json.loads(layout.read_bytes())
        card["drawing"]["starts"]["G"] = 1
        layout.write_text(json.dumps(card))
    elif mutation in {"missing-nucleotide", "changed-base", "missing-oxygen", "zero-occupancy-cap"}:
        struct = gemmi.read_structure(str(model))
        if mutation == "missing-nucleotide":
            del struct[0][0][-1]
        elif mutation == "changed-base":
            residue = struct[0][0][0]
            residue.name = "DT" if residue.name != "DT" else "DG"
        elif mutation == "zero-occupancy-cap":
            for atom in struct[0][0][0]:
                if atom.name in {"P", "OP1", "OP2"}:
                    atom.occ = 0.0
        else:
            struct[0][1][1].remove_atom("OP1", '*')
        struct.make_mmcif_document().write_file(str(model))
    elif mutation == "short-circuit":
        out.mkdir()
        (out / "mine").write_text("preserve")
    assert main(args(model, layout, assignments, out) + extras) == 2
    assert reason.casefold() in capsys.readouterr().err.casefold()
    if mutation == "short-circuit":
        assert list(out.iterdir()) == [out / "mine"]
    else:
        assert not out.exists()


def test_mmcif_multiletter_authors_and_unordered_numbers_are_preserved(tmp_path):
    import gemmi
    model, layout, mapping, _ = registered_fixture(tmp_path)
    structure = gemmi.read_structure(str(model))
    author = "middle:arm"
    centre = structure[0].find_chain(mapping["G"])
    centre.name = author
    # These two sites share the same author number and file order reverses alphabetic insertion order.
    centre[0].seqid, centre[1].seqid = gemmi.SeqId(202, "Z"), gemmi.SeqId(202, "A")
    mapping["G"] = author
    structure.make_mmcif_document().write_file(str(model))
    out = tmp_path / "bundle"
    receipt = build_ledger(model, layout, mapping, out)
    assert receipt["strand_ends"]["G"]["five_prime"]["author"] == [author, 202, "Z"]
    preview = json.loads((out / "identity-preview.json").read_bytes())
    assert next(s for s in preview["sites"] if s["target_linear"] == ["G", 2])["model"] == [author, 202, "A"]


def test_multimodel_requires_and_records_explicit_source_model(tmp_path):
    import gemmi
    model, layout, mapping, _ = registered_fixture(tmp_path)
    structure = gemmi.read_structure(str(model))
    other = structure[0].clone()
    other.num = 2
    structure.add_model(other)
    structure.make_mmcif_document().write_file(str(model))
    out = tmp_path / "bundle"
    with pytest.raises(ValueError, match="model-number"):
        build_ledger(model, layout, mapping, out)
    assert not out.exists()
    assert build_ledger(model, layout, mapping, out, model_number=2)["model_number"] == 2


def test_source_changed_during_read_leaves_destination_unpublished(tmp_path, monkeypatch):
    import nasolve.fixed_track_ledger as module
    model, layout, mapping, _ = registered_fixture(tmp_path)
    original = module.preview_register

    def finish_then_alter_model(*args, **kwargs):
        result = original(*args, **kwargs)
        with model.open("a") as stream:
            stream.write("\n")
        return result

    monkeypatch.setattr(module, "preview_register", finish_then_alter_model)
    with pytest.raises(ValueError, match="changed while"):
        build_ledger(model, layout, mapping, tmp_path / "bundle")
    assert not (tmp_path / "bundle").exists()


def test_physical_strand_break_even_when_author_chain_name_and_all_sites_match(tmp_path):
    model, layout, mapping, _ = registered_fixture(tmp_path, as_cif=False)
    lines = model.read_text().splitlines(keepends=True)
    for i, line in enumerate(lines):
        if line.startswith("ATOM") and line[21] == "V" and int(line[22:26]) == 102:
            lines.insert(i, "TER\n")
            break
    else:
        pytest.fail("fixture has no centre residue at 102")
    model.write_text("".join(lines))
    with pytest.raises(ValueError, match="strand boundary"):
        build_ledger(model, layout, mapping, tmp_path / "bundle")
    assert not (tmp_path / "bundle").exists()


def test_redirected_attachment_is_rejected_before_copying_its_bytes(tmp_path):
    model, layout, mapping, _ = registered_fixture(tmp_path)
    drawing = layout.parent / "drawing.json"
    other = tmp_path / "elsewhere.json"
    drawing.rename(other)
    drawing.symlink_to(other)
    with pytest.raises(ValueError, match="regular local"):
        build_ledger(model, layout, mapping, tmp_path / "bundle")


def test_simultaneous_publish_keeps_one_complete_packet(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    model, layout, mapping, _ = registered_fixture(tmp_path)
    dst = tmp_path / "published"

    def attempt():
        try:
            return build_ledger(model, layout, mapping, dst)
        except (OSError, ValueError):
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = [t.result() for t in [pool.submit(attempt), pool.submit(attempt)]]
    success, = [r for r in results if r]
    assert success["sites"] == 24
    assert json.loads((dst / "manifest.json").read_bytes()) == success
    for ref in success["artifacts"].values():
        assert sha256((dst / ref["path"]).read_bytes()).hexdigest() == ref["sha256"]


def test_packet_checksums_are_independent_of_chain_option_order(tmp_path):
    model, layout, mapping, _ = registered_fixture(tmp_path)
    left, right = tmp_path / "left", tmp_path / "right"
    build_ledger(model, layout, mapping, left)
    build_ledger(model, layout, dict(reversed(list(mapping.items()))), right)
    assert (left / "manifest.json").read_bytes() == (right / "manifest.json").read_bytes()
