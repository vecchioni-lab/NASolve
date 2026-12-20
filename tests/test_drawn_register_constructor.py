import json
from hashlib import sha256

import pytest

pytest.importorskip("numpy")
pytest.importorskip("gemmi")

from nasolve.fixed_track_seed import build_register_seed
from .test_fixed_track_ledger import registered_fixture
from .test_fixed_track_seed import complete_triangle


def inputs(root, *, source=1, target=3, symmetric=False, cap=False):
    draw_dir = root / "prep"
    draw_dir.mkdir()
    _, layout, assignments, _ = registered_fixture(draw_dir)
    model, ledger, order = complete_triangle(root, source_centre_start=source, centre_start=target,
                                              symmetric=symmetric, terminal_phosphate=cap, as_cif=True)
    drawing = layout.parent / "drawing.json"
    if symmetric:
        record = json.loads(drawing.read_bytes())
        sequences = json.loads(ledger.read_bytes())["drawing_sequences"]
        for strand in record["strands"]:
            strand["sequence"] = sequences[strand["chain"]]
        drawing.write_text(json.dumps(record))
    return model, drawing, order, ledger, assignments


@pytest.mark.parametrize("source,target,shift", [(1, 3, 0), (3, 1, 1), (1, 1, 0)])
def test_standard_inputs_reproduce_hand_registered_seed_after_move(tmp_path, source, target, shift):
    from nasolve.drawn_register_constructor import construct_register
    original = tmp_path / "original"
    original.mkdir()
    model, drawing, order, ledger, assignments = inputs(original, source=source, target=target)
    direct = build_register_seed(model, ledger, order, centre_start=target, rod_shift=shift,
                                 out=tmp_path / "direct")
    out = tmp_path / "result"
    result = construct_register(model, drawing, order, axes=list("BDF"), rod_shift=shift, out=out)
    assert result["drawing_to_author_chain"] == assignments
    assert result["source_centre_start"] == source
    assert result["target_centre_start"] == target
    assert result["supplied_chain_assignments"] == {}
    assert direct["written_model"]["sha256"] == result["artifacts"]["seed_model"]["sha256"]
    assert len(direct["written_joins"]) == 17 and direct["fixed_C1_count"] == 24
    original.rename(tmp_path / "inputs-moved")
    moved = tmp_path / "moved"
    out.rename(moved)
    assert json.loads((moved / "construction.json").read_bytes()) == result
    refs = result["artifacts"]
    for ref in refs.values():
        assert not ref["path"].startswith("/")
        assert sha256((moved / ref["path"]).read_bytes()).hexdigest() == ref["sha256"]
    replay = build_register_seed(*(moved / refs[k]["path"] for k in ("model", "ledger", "target")),
                                 centre_start=target, rod_shift=shift, out=tmp_path / "replay")
    assert replay["written_model"] == direct["written_model"]


def test_identical_sequences_need_resolved_author_assignments(tmp_path, capsys):
    from nasolve.drawn_register_constructor import main
    model, drawing, order, _, assignments = inputs(tmp_path, symmetric=True)
    out = tmp_path / "result"
    args = [str(model), str(drawing), str(order), "--axes", *"BDF", "--rod-shift", "0", "--out", str(out)]
    assert main(args) == 2
    assert "--strand-start" in capsys.readouterr().err and not out.exists()
    args += ["--source-strand-start", "G=1", "--strand-start", "G=3"]
    assert main(args) == 2
    assert "ambiguous" in capsys.readouterr().err.lower() and not out.exists()
    # Two specified members identify the remaining member of each threefold family.
    mappings = [item for c in "ABCD" for item in ("--chain", f"{c}={assignments[c]}")]
    assert main(args + mappings) == 0
    result = json.loads((out / "construction.json").read_bytes())
    assert result["drawing_to_author_chain"] == assignments
    assert result["supplied_chain_assignments"] == {c: assignments[c] for c in "ABCD"}


def test_wrong_chain_and_unexpected_terminal_inventory_leave_no_product(tmp_path):
    from nasolve.drawn_register_constructor import construct_register
    model, drawing, order, _, assignments = inputs(tmp_path, cap=True)
    out = tmp_path / "result"
    with pytest.raises(ValueError, match="sequence"):
        construct_register(model, drawing, order, axes=list("BDF"), rod_shift=0, out=out,
                           chain_map={"A": assignments["B"]})
    assert not out.exists()
    with pytest.raises(ValueError, match="phosphate"):
        construct_register(model, drawing, order, axes=list("BDF"), rod_shift=0, out=out)
    assert not out.exists()


@pytest.mark.parametrize("native_version", [1, 2])
def test_native_physical_and_reviewed_layouts_have_distinct_reference_numbering(tmp_path, native_version):
    from nasolve.drawn_register_constructor import construct_register
    model, drawing, ordered, manual, _ = inputs(tmp_path, source=1, target=1)
    layout = drawing.with_name("layout.json")
    reference_order = layout.with_name("target.txt")
    # The supplied review used drawing position 3 as its physical centre position 1.
    reference = json.loads(layout.read_bytes())
    if native_version == 1:
        reference["schema"] = "nasolve.duplex-layout/1"
        del reference["drawing"]
        layout.write_text(json.dumps(reference))
    out = tmp_path / "construction"
    result = construct_register(model, layout, ordered, centre="G", rod_shift=0, out=out,
                                layout_order=reference_order if native_version == 1 else None)
    assert result["source_centre_start"] == result["target_centre_start"] == (5 if native_version == 1 else 1)
    direct = build_register_seed(model, manual, ordered, centre_start=1, rod_shift=0, out=tmp_path / "direct")
    assert result["artifacts"]["seed_model"]["sha256"] == direct["written_model"]["sha256"]
    for name, fingerprint in result["files"].items():
        assert sha256((out / name).read_bytes()).hexdigest() == fingerprint
    # Relocate the entire packet, remove the old inputs, then rerun the whole constructor.
    drawing.parent.parent.rename(tmp_path / "removed-review")
    model.rename(tmp_path / "removed-model")
    ordered.rename(tmp_path / "removed-order")
    moved = tmp_path / "moved"
    out.rename(moved)
    refs = result["artifacts"]
    rerun = construct_register(*(moved / refs[k]["path"] for k in ("model", "design", "target")),
                               layout_order=moved / refs["layout_order"]["path"], centre="G",
                               rod_shift=0, out=tmp_path / "rerun")
    assert result["artifacts"]["seed_model"] == rerun["artifacts"]["seed_model"]
    from nasolve.drawn_register_constructor import main
    assert main(["--current", str(moved), "--rotate", "120"]) == 0
    replay = json.loads((tmp_path / "moved-120" / "construction.json").read_bytes())
    assert replay["source_centre_start"] == replay["target_centre_start"] == (5 if native_version == 1 else 1)
    turned = build_register_seed(moved / refs["model"]["path"], manual, moved / refs["target"]["path"],
                                 centre_start=1, rod_shift=1, out=tmp_path / "manual-turn")
    assert turned["written_model"]["sha256"] == replay["artifacts"]["seed_model"]["sha256"]


def test_physical_layout_requires_its_exact_reference_order(tmp_path):
    from nasolve.drawn_register_constructor import construct_register
    model, drawing, order, _, _ = inputs(tmp_path)
    layout = drawing.with_name("layout.json")
    reference = json.loads(layout.read_bytes())
    reference.pop("drawing")
    reference["schema"] = "nasolve.duplex-layout/1"
    layout.write_text(json.dumps(reference))
    other = tmp_path / "reformatted.fa"
    other.write_bytes(layout.with_name("target.txt").read_bytes() + b"\n")
    out = tmp_path / "result"
    with pytest.raises(ValueError, match="exact target sequence file"):
        construct_register(model, layout, order, centre="G", layout_order=other, rod_shift=0, out=out)
    assert not out.exists()


@pytest.mark.parametrize("source", ["doctor", "drawing", "layout"])
def test_short_rotations_replay_the_exact_moved_case(tmp_path, source, monkeypatch, capsys):
    from nasolve.drawn_register_constructor import construct_register, main
    from nasolve.register_doctor import assess

    original = tmp_path / "inputs"
    original.mkdir()
    model, drawing, order, _, _ = inputs(original)
    old = tmp_path / "old"
    design = drawing.with_name("layout.json") if source == "layout" else drawing
    if source == "doctor":
        assess(model, design, order, axes=list("BDF"), out=old)
    else:
        # A second choice is absolute from the saved model, even after a first turn.
        construct_register(model, design, order, axes=list("BDF"), rod_shift=1, out=old)
    reference = {degrees: construct_register(model, design, order, axes=list("BDF"),
                                             rod_shift=degrees // 120, out=tmp_path / str(degrees))
                 for degrees in (120, 240)}
    original.rename(tmp_path / "elsewhere")
    root = old.rename(tmp_path / "moved case")
    monkeypatch.chdir(root)
    assert main(["--current", "--rotate", "120"]) == 0
    assert "B D F" in capsys.readouterr().out
    first = root.with_name("moved case-120")
    other = tmp_path / "second"
    assert main(["--current", str(root), "--rotate", "240", "--out", str(other)]) == 0
    for angle, dest in [(120, first), (240, other)]:
        assert json.loads((dest / "construction.json").read_bytes()) == reference[angle]
    assert main(["--current", "--rotate", "120"]) == 2
    assert main(["--current", "--rotate", "240", "--out", "nested"]) == 2
    assert not (root / "nested").exists()
    folder = root / "construction" if source == "doctor" else root
    member = folder / "construction.json"
    data = json.loads(member.read_bytes())
    data["axes"].reverse()
    member.write_text(json.dumps(data))
    assert main(["--current", "--rotate", "240"]) == 2
    assert not root.with_name(root.name + "-240").exists()


def test_current_never_guesses_or_mixes_inputs(tmp_path, monkeypatch):
    from nasolve.drawn_register_constructor import construct_register, main
    model, drawing, order, _, _ = inputs(tmp_path)
    folder = tmp_path / "case"
    record = construct_register(model, drawing, order, axes=list("BDF"), rod_shift=0, out=folder)
    monkeypatch.chdir(tmp_path)
    assert main(["--current", "--rotate", "120"]) == 2
    with pytest.raises(SystemExit):
        main(["--current", "case", "--rotate", "120", "--strand-start", "G=2"])
    (folder / "doctor.json").write_text("{}")
    assert main(["--current", "case", "--rotate", "120"]) == 2
    (folder / "doctor.json").unlink()
    (folder / record["artifacts"]["seed_model"]["path"]).write_bytes(b"changed")
    assert main(["--current", "case", "--rotate", "120"]) == 2
    assert not (tmp_path / "case-120").exists()


@pytest.mark.parametrize("change", ["start", "axes", "parent", "layout_order", "shift"])
def test_current_checks_the_doctor_against_its_unchanged_child(tmp_path, change):
    from nasolve.drawn_register_constructor import main
    from nasolve.register_doctor import assess

    model, drawing, order, _, _ = inputs(tmp_path, source=1, target=1)
    root = tmp_path / "doctor"
    report = assess(model, drawing.with_name("layout.json"), order, out=root)
    assert main(["--current", str(root), "--rotate", "120"]) == 0
    if change == "start":
        report["target_centre_start"] = 2
    elif change == "axes":
        report["design"]["axes"].reverse()
    elif change == "parent":
        report["parent"] = report["inputs"]["target"]
    elif change == "layout_order":
        (root / report["inputs"]["layout_order"]["path"]).write_bytes(b"changed")
    else:
        assert main(["--current", str(root), "--rotate", "240", "--out", str(tmp_path / "turned")]) == 0
        (root / "construction").rename(tmp_path / "earlier")
        (tmp_path / "turned").rename(root / "construction")
        report["construction_sha256"] = sha256((root / report["construction"]).read_bytes()).hexdigest()
    (root / "doctor.json").write_text(json.dumps(report))
    assert main(["--current", str(root), "--rotate", "240"]) == 2
    assert not (tmp_path / "doctor-240").exists()
