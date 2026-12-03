import json
from hashlib import sha256

import pytest

from nasolve.cli import main


def drawing():
    seq = {"A": "AACC", "B": "GGTC", "C": "CTTC"}
    return {
        "schema": "naprep.pair-register/1", "numbering": "drawing", "slide": 4, "design": "s04-d01",
        "deck": {"file": "deck.pptx", "sha256": "a" * 64},
        "designs": {"file": "designs.json", "sha256": "b" * 64},
        "strands": [{"chain": c, "strand": i, "sequence": v, "closed_loop_in_drawing": c == "C"}
                    for i, (c, v) in enumerate(seq.items(), 1)],
        "groups": [
            {"boxes": ["top", "left"], "runs": [[["A", 1, 2], ["C", 3, 2]]]},
            {"boxes": ["bottom", "right"], "runs": [[["B", 1, 1], ["C", 1, 1]],
                                                      [["B", 2, 2], ["C", 4, 4]]]},
        ],
        "held_groups": [], "counts": {"pairs": 4, "unassigned_nt": 4}, "open_issues": [],
    }


def write_inputs(root, record=None, target=None):
    original = root / "from-drawing.json"
    original.write_text(json.dumps(record or drawing()))
    seq = root / "sequence.txt"
    seq.write_text(target or "A = AACC\nB = GGTC\nC = TTCC\n")
    return original, seq


def args(draw, seq, out, axes=("A", "B")):
    return ["premr", "layout", "--drawing", str(draw), "--target-sequences", str(seq),
            "--five-prime", "hydroxyl", "--out", str(out),
            *[word for axis in axes for word in ("--axis", axis)]]


def test_as_used_physical_start_reindexes_ranges_and_preserves_the_crossing(tmp_path):
    from nasolve.pre_mr_parts import _layout, _body_layout
    draw, seq = write_inputs(tmp_path)
    dest = tmp_path / "reviewed"
    assert main(args(draw, seq, dest)) == 0
    card = json.loads((dest / "layout.json").read_bytes())
    assert card["drawing"]["starts"] == {"C": 2}
    assert card["drawing"]["sha256"] == sha256(draw.read_bytes()).hexdigest()
    assert card["pair_runs"] == [[["A", 1, 2], ["C", 2, 1]], [["B", 1, 2], ["C", 4, 3]]]
    draw.unlink()
    seq.unlink()
    relocated = tmp_path / "relocated"
    dest.rename(relocated)
    strands, plans = _layout(relocated / "target.txt", relocated / "layout.json")
    _, crossings = _body_layout(strands, plans)
    assert [(row["strand"], row["after"]) for row in crossings] == [("C", 2)]
    card["drawing"]["starts"]["C"] = 1
    (relocated / "layout.json").write_text(json.dumps(card))
    with pytest.raises(ValueError, match="start|drawing"):
        _layout(relocated / "target.txt", relocated / "layout.json")


def test_repeated_closed_sequence_needs_an_explicit_physical_origin(tmp_path, capsys):
    r = drawing()
    for row in r["strands"]:
        row["sequence"] = {"A": "ATAC", "B": "ATGC", "C": "ATAT"}[row["chain"]]
    r["groups"][0]["runs"] = [[["A", 1, 2], ["C", 2, 1]]]
    r["groups"][1]["runs"] = [[["B", 1, 2], ["C", 4, 3]]]
    draw, seq = write_inputs(tmp_path, r, "A = ATAC\nB = ATGC\nC = ATAT\n")
    dest = tmp_path / "out"
    command = args(draw, seq, dest)
    assert main(command) == 2 and "--strand-start" in capsys.readouterr().err
    assert not dest.exists()
    assert main([*command, "--strand-start", "C=1"]) == 0


@pytest.mark.parametrize(("alter", "error"), [
    (lambda r: r["held_groups"].append({"reason": "repeated_register"}), "unresolved"),
    (lambda r: r["counts"].update(pairs=3), "count"),
    (lambda r: r["strands"][0].update(sequence="ACCA"), "physical strand A"),
    (lambda r: r["strands"][1].update(chain="A"), "strand"),
    (lambda r: r["groups"][0]["runs"][0][1].__setitem__(1, 5), "range"),
    (lambda r: r.update(numbering="as_used"), "drawing"),
])
def test_wrong_evidence_is_held_before_output(tmp_path, capsys, alter, error):
    r = drawing()
    alter(r)
    draw, seq = write_inputs(tmp_path, r)
    out = tmp_path / "out"
    assert main(args(draw, seq, out)) == 2
    assert error in capsys.readouterr().err and not out.exists()


def test_open_drawing_issue_can_be_acknowledged_by_its_exact_code(tmp_path, capsys):
    r = drawing()
    r["open_issues"] = ["duplicate-label"]
    draw, seq = write_inputs(tmp_path, r)
    out = tmp_path / "out"
    command = args(draw, seq, out)
    assert main(command) == 2 and "duplicate-label" in capsys.readouterr().err
    assert main([*command, "--accept-issue", "different-label"]) == 2
    assert main([*command, "--accept-issue", "duplicate-label"]) == 0
    assert json.loads((out / "layout.json").read_bytes())["drawing"]["accepted_issues"] == ["duplicate-label"]


def test_relocated_search_retains_and_replays_the_original_drawing(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from nasolve import pre_mr_parts as parts
    from .test_pre_mr import work_mtz
    from .test_pre_mr_parts import coot_templates

    src = tmp_path / "inputs"
    src.mkdir()
    draw, seq = write_inputs(src)
    layout, lib, packet = src / "layout", src / "library", src / "packet"
    assert main(args(draw, seq, layout)) == 0
    monkeypatch.setattr(parts, "_templates", coot_templates)
    monkeypatch.setattr(parts, "installation_from_candidate",
                        lambda _: SimpleNamespace(version="test", executable=draw))
    assert main(["premr", "parts", "--target-sequences", str(seq), "--layout", str(layout / "layout.json"),
                 "--coot", str(draw), "--out", str(lib)]) == 0
    assert main(["premr", "prepare", "--parts", str(lib), "--body", "body_002", "--work-mtz",
                 str(work_mtz(src / "work.mtz")), "--out", str(packet)]) == 0
    assert (packet / "origin/drawing.json").read_bytes() == draw.read_bytes()
    delivered = tmp_path / "delivered"
    packet.rename(delivered)
    src.rename(tmp_path / "original-path-gone")
    assert main(["premr", "verify", str(delivered)]) == 0

    # Even with updated file hashes, a coherent provenance chain must reconstruct
    # the original body assignment from the selected physical axes.
    origin = delivered / "origin"
    card = json.loads((origin / "layout.json").read_bytes())
    card["axes"].reverse()
    (origin / "layout.json").write_text(json.dumps(card))
    layout_hash = sha256((origin / "layout.json").read_bytes()).hexdigest()
    manifest = json.loads((origin / "parts.json").read_bytes())
    manifest["layout_sha256"] = layout_hash
    (origin / "parts.json").write_text(json.dumps(manifest))
    parts_hash = sha256((origin / "parts.json").read_bytes()).hexdigest()
    setup = json.loads((delivered / "setup.json").read_bytes())
    setup["sources"]["parts.json"]["sha256"] = setup["parts_source"]["manifest_sha256"] = parts_hash
    setup["sources"]["layout.json"]["sha256"] = setup["parts_source"]["layout_sha256"] = layout_hash
    (delivered / "setup.json").write_text(json.dumps(setup))
    assert main(["premr", "verify", str(delivered)]) == 2

def triangle_draw():
    r = drawing()
    r.update(schema="naprep.pair-register/2", motif="tensegrity_triangle")
    sequences = dict(A="CT", B="AGAG", C="CT", D="AGAG", E="CT", F="AGAG", G="CTCTCT")
    r["strands"] = [{"chain": c, "strand": i, "sequence": seq, "closed_loop_in_drawing": c == "G"}
                    for i, (c, seq) in enumerate(sequences.items(), 1)]
    r["groups"] = []
    for offset, (axis, outer) in enumerate(zip("BDF", "ACE")):
        r["groups"].append({"boxes": [axis, outer], "runs": [
            [[axis, 1, 2], ["G", 2*offset+2, 2*offset+1]], [[axis, 3, 4], [outer, 2, 1]]]})
    r["counts"] = {"pairs": 12, "unassigned_nt": 0}
    return r, "".join(f"{c} = {seq}\n" for c, seq in sequences.items())


def test_design_equivalent_centre_starts_need_no_arbitrary_physical_nick(tmp_path):
    r, target = triangle_draw()
    draw, seq = write_inputs(tmp_path, r, target)
    dest = tmp_path / "review"
    assert main(args(draw, seq, dest, "BDF")) == 0
    card = json.loads((dest / "layout.json").read_bytes())
    assert card["drawing"]["triangle_register"]["equivalent_starts"] == {"G": [1, 3, 5]}
    assert card["drawing"]["triangle_register"]["numbering_only"] == ["G"]
    assert card["drawing"]["declared_starts"] == {}
    from nasolve.pre_mr_parts import _layout
    _layout(dest / "target.txt", dest / "layout.json")
    card["drawing"]["triangle_register"]["equivalent_starts"]["G"].pop()
    (dest / "layout.json").write_text(json.dumps(card))
    with pytest.raises(ValueError, match="drawing"):
        _layout(dest / "target.txt", dest / "layout.json")


@pytest.mark.parametrize("alter", ["sequence", "pair", "unknown motif"])
def test_triangle_mode_respects_inequivalent_open_arms_and_drawn_pairs(tmp_path, alter):
    r, target = triangle_draw()
    if alter == "sequence":
        r["strands"][0]["sequence"] = "GT"
        target = target.replace("A = CT", "A = GT")
    if alter == "pair":
        r["groups"][0]["runs"].pop()
        r["counts"] = {"pairs": 10, "unassigned_nt": 4}
    if alter == "unknown motif":
        r["motif"] = "unverified"
    draw, seq = write_inputs(tmp_path, r, target)
    dest = tmp_path / "held"
    assert main(args(draw, seq, dest, "BDF")) == 2
    assert not dest.exists()


def test_triangle_explicit_origin_is_retained_and_shifted_target_is_valid(tmp_path):
    r, target = triangle_draw()
    draw, seq = write_inputs(tmp_path, r, target.replace("G = CTCTCT", "G = TCTCTC"))
    dest = tmp_path / "review"
    assert main([*args(draw, seq, dest, "BDF"), "--strand-start", "G=4"]) == 0
    val = json.loads((dest / "layout.json").read_bytes())["drawing"]
    assert val["triangle_register"] == {"equivalent_starts": {"G": [2, 4, 6]}, "numbering_only": []}
    assert val["starts"] == {"G": 4} and val["declared_starts"] == {"G": 4}

