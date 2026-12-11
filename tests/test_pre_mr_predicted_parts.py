"""A sequence-correct prediction can still associate identical copies with the wrong arm."""
import json
from hashlib import sha256
import pytest

from nasolve.cli import main
from nasolve.pre_mr_parts import _required_atoms
from .test_pre_mr import work_mtz
from .test_pre_mr_parts import layout


def fixture(root, *, tie=False):
    label = {"A": "AA", "B": "AA", "C": "TTTT"}
    target = root / "physical.txt"
    target.write_text("".join(f"{c} = {s}\n" for c, s in label.items()))
    runs = [[["A", 1, 2], ["C", 2, 1]], [["B", 1, 2], ["C", 4, 3]]]
    card = root / "layout.json"
    card.write_text(json.dumps(layout(target.read_bytes(), ["A", "B"], runs)))
    # The continuous C strand fixes the register. The returned A and B labels are exchanged.
    lines = []
    for chain, seq in label.items():
        for pos, base in enumerate(seq, 1):
            if chain == "C":
                x, y = (pos - 1) * 3.0, 0.0
            else:
                x, y = (2 - pos + (2 if chain == "A" and not tie else 0)) * 3.0, 2.8
            for atom in sorted(_required_atoms(base, pos)):
                ax = x
                if atom in {"P", "O3'"}:
                    ax = 3.0 * pos + (1.4 if atom == "O3'" else 0)
                # Pairing donors and acceptors in this generated control are 2.8 Å apart.
                lines.append(f"ATOM  {len(lines)+1:5d} {atom:>4}  D{base} {chain}{pos:4d}    "
                             f"{ax:8.3f}{y:8.3f}{0.:8.3f}{1.:6.2f}{87.:6.2f}          {atom[0]:>2}")
    pdb = root / "prediction.pdb"
    pdb.write_text("\n".join([*lines, "TER", "END", ""]))
    return target, card, pdb


def build(root, out, *, parent=None, pins=()):
    target, card = root / "physical.txt", root / "layout.json"
    src = ["--parent-pdb", str(root / "prediction.pdb")] if parent is None else ["--naprep-handoff", str(parent)]
    return main(["premr", "parts", "--target-sequences", str(target), "--layout", str(card),
                 *src, *(v for m in pins for v in ("--strand-copy", m)), "--out", str(out)])


def test_prediction_projected_by_drawn_partners_then_verified_after_move(tmp_path):
    fixture(tmp_path)
    library = tmp_path / "library"
    assert build(tmp_path, library) == 0
    r = json.loads((library / "parts.json").read_bytes())
    q = r["coordinate_source"]["assignment"]
    assert q["mapping"] == {"A": "B", "B": "A", "C": "C"}
    assert (q["considered"], q["supported_contacts"], q["literal_supported_contacts"]) == (2, 8, 0)
    text = (library / "body_001.pdb").read_text()
    assert all(float(l[60:66]) == 20 for l in text.splitlines() if l.startswith("ATOM"))
    assert "OP3" not in text and r["strand_crossings"][0]["after"] == 2
    packet = tmp_path / "trial"
    assert main(["premr", "prepare", "--parts", str(library), "--body", "body_001", "--work-mtz",
                 str(work_mtz(tmp_path / "work.mtz")), "--out", str(packet)]) == 0
    (tmp_path / "prediction.pdb").unlink()
    library.rename(tmp_path / "moved-parts")
    packet.rename(tmp_path / "moved-search")
    packet = tmp_path / "moved-search"
    assert main(["premr", "verify", str(packet)]) == 0
    # The exported search body is bound to its saved coordinates.
    part = packet / "inputs/body_001.pdb"
    raw = part.read_text().replace("   2.800", "   2.600", 1)
    assert raw != part.read_text()
    part.write_text(raw)
    assert main(["premr", "verify", str(packet)]) == 2


def test_rehashing_a_changed_body_does_not_make_it_a_projection(tmp_path):
    from nasolve.pre_mr_parts import select_parts

    fixture(tmp_path)
    lib = tmp_path / "lib"
    assert build(tmp_path, lib) == 0
    body = lib / "body_001.pdb"
    text = body.read_text()
    altered = text.replace("   2.800", "   2.600", 1)
    assert altered != text
    body.write_text(altered)
    record = lib / "parts.json"
    v = json.loads(record.read_bytes())
    v["bodies"][0]["model"]["sha256"] = sha256(body.read_bytes()).hexdigest()
    record.write_text(json.dumps(v))
    with pytest.raises(ValueError, match="differ from the frozen whole model"):
        select_parts(lib, ["body_001"])


def test_many_identical_strands_require_copy_information_before_enumeration():
    from nasolve.pre_mr_parent import _assignment

    strands = {c: "ACTG" for c in "ABCDEFGH"}
    with pytest.raises(ValueError, match="40320 assignments"):
        _assignment(strands, [], {}, {}, {})


def test_indistinguishable_copies_require_a_reviewed_assignment(tmp_path):
    fixture(tmp_path, tie=True)
    out = tmp_path / "ambiguous"
    assert build(tmp_path, out) == 2 and not (out / "parts.json").exists()
    report = json.loads((out / "copy-assignment.json").read_bytes())
    assert report["status"] == "ambiguous" and report["tied_best"] == 2
    assert build(tmp_path, tmp_path / "explicit", pins=["A=B"]) == 0
    v = json.loads((tmp_path / "explicit/parts.json").read_bytes())["coordinate_source"]["assignment"]
    assert v["pins"] == {"A": "B"} and v["mapping"]["B"] == "A"
    assert build(tmp_path, tmp_path / "wrong-sequence", pins=["A=C"]) == 2
    assert build(tmp_path, tmp_path / "reuse-copy", pins=["A=B", "B=B"]) == 2


def test_parent_with_unexpected_phosphate_refused(tmp_path):
    target, card, src = fixture(tmp_path)
    lines = src.read_text().splitlines()
    row = next(l for l in lines if l.startswith("ATOM") and l[12:16].strip() == "P")
    src.write_text("\n".join([row[:22] + "   1" + row[26:], *lines, ""]))
    assert build(tmp_path, tmp_path / "phosphorylated") == 2


def test_checked_naprep_parent_with_separate_sequence_metadata(tmp_path):
    from .test_pre_mr_prediction import make_handoff
    target, card, src = fixture(tmp_path)
    handoff = tmp_path / "handoff"
    handoff.mkdir()
    receipt, record = make_handoff(handoff)
    pdb = handoff / record["model"]["file"]
    pdb.write_bytes(src.read_bytes())
    sequence = handoff / record["sequence"]["file"]
    sequence.write_text("# Provider metadata\n" + target.read_text())
    for k,p in (("sequence",sequence),("model",pdb)):
        record[k]["sha256"] = sha256(p.read_bytes()).hexdigest()
    receipt.write_text(json.dumps(record))
    lib = tmp_path / "imported"
    assert build(tmp_path, lib, parent=handoff) == 0
    parsed = json.loads((lib / "parts.json").read_bytes())
    assert parsed["coordinate_source"]["provider"]["engine"] == "AlphaFold Server"
    assert parsed["coordinate_source"]["provider"]["target_sha256"] != parsed["target_sha256"]
    packet = tmp_path / "from-handoff"
    assert main(["premr", "prepare", "--parts", str(lib), "--work-mtz", str(work_mtz(tmp_path / "work.mtz")),
                 "--out", str(packet)]) == 0
    assert main(["premr", "verify", str(packet)]) == 0
    source_file = packet / "origin/parent-target.txt"
    source_file.write_text(source_file.read_text() + "# changed\n")
    assert main(["premr", "verify", str(packet)]) == 2
    (handoff / "naprep/returned.cif").write_text("replaced")
    assert build(tmp_path, tmp_path / "stale-source", parent=handoff) == 2
