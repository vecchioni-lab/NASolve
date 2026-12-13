"""A physical search arm need not be an equivalent representative of two other arms."""
from hashlib import sha256
import json
from types import SimpleNamespace

import pytest

from nasolve.cli import main
from nasolve import pre_mr_parts as parts
from .test_pre_mr_parts import coot_templates, layout


@pytest.fixture
def unequal(tmp_path, monkeypatch):
    target = tmp_path / "target.txt"
    target.write_text("A = AAAA\nB = CCCCC\nC = TTGGG\n")
    card = tmp_path / "physical.json"
    runs = [[["A", 1, 2], ["C", 2, 1]], [["B", 1, 3], ["C", 5, 3]]]
    card.write_text(json.dumps(layout(target.read_bytes(), ["A", "B"], runs)))
    def coordinates(work, plans, owner):
        coot_templates(work, plans, owner)
        for index, plan in enumerate(plans, 1):
            path = work / f"template-{index}.pdb"
            lines = []
            for row in path.read_text().splitlines():
                if row.startswith("ATOM"):
                    n = int(row[22:26])
                    slot = n if row[21] == "A" else len(plan["template"]) + 1 - n
                    x = slot * 3.3
                    if row[12:16].strip() == "O3'":
                        x += 1.7 if row[21] == "A" else -1.7
                    row = row[:30] + f"{x:8.3f}{(4 if row[21]=='A' else -4):8.3f}" + row[46:]
                lines.append(row)
            path.write_text("\n".join(lines)+"\n")
    monkeypatch.setattr(parts, "_templates", coordinates)
    monkeypatch.setattr(parts, "installation_from_candidate", lambda _: SimpleNamespace(version="fixture", executable=card))
    lib = tmp_path / "parts"
    parts.build_parts(target, card, lib, coot=card)
    return lib


def test_unequal_body_preserves_atoms_and_replays_after_original_move(unequal, tmp_path):
    out = tmp_path / "proposal"
    args = ["premr", "bend-body", "--parts", str(unequal), "--body", "body_002",
            "--turn", "21", "--azimuth", "90", "--max-shift", "12", "--out", str(out)]
    assert main(args) == 0
    report = json.loads((out/"body-bend.json").read_text())
    before = (unequal/"body_002.pdb").read_bytes()
    after = (out/"model.pdb").read_bytes()
    assert before != after
    fields = lambda data: [row[:30] + row[54:] for row in data.splitlines()]
    assert fields(before) == fields(after)
    assert report["body"]["axis"] == "B" and len(report["sites"]) == 8
    assert len(report["model_pairs"]) == 3 and len(report["internal_links"]) == 6
    assert sum(row["five_prime_OH"] for row in report["physical_ends"]) == 1
    assert len(report["inter_body_crossovers"]) == 1
    assert report["source_model_sha256"] == sha256(before).hexdigest()
    moved = unequal.rename(tmp_path / "relocated library")
    assert main(["premr","inspect-bend-body","--parts",str(moved),"--bend",str(out)]) == 0
    report["motion"]["turn_degrees"] = -21
    (out/"body-bend.json").write_text(json.dumps(report,indent=2)+"\n")
    assert main(["premr","inspect-bend-body","--parts",str(moved),"--bend",str(out)]) == 2


def test_changed_source_and_tight_motion_limit_leave_no_body(unequal, tmp_path):
    from nasolve.pre_mr_physical_arm import build_physical_bend
    output = tmp_path / "unwritten"
    options = dict(turn_degrees=75, azimuth_degrees=10, anchor_slot=None, windows=[], max_shift_A=.001)
    with pytest.raises(ValueError):
        build_physical_bend(unequal, "body_002", output, **options)
    assert not output.exists()
    body = unequal / "body_002.pdb"
    body.write_bytes(body.read_bytes().replace(b" O5'", b" OP3", 1))
    with pytest.raises(ValueError, match="differ from the checked construction"):
        build_physical_bend(unequal, "body_002", output, **options)
    assert not output.exists()


def test_zero_is_the_exact_body_and_unknown_id_is_refused(unequal, tmp_path):
    args = ["premr","bend-body","--parts",str(unequal),"--turn","0","--azimuth","0","--max-shift","4"]
    out = tmp_path/"zero"
    assert main([*args,"--body","body_001","--out",str(out)]) == 0
    assert (out/"model.pdb").read_bytes() == (unequal/"body_001.pdb").read_bytes()
    with pytest.raises(ValueError, match="distinct existing body"):
        from nasolve.pre_mr_physical_arm import plan_physical_bend
        plan_physical_bend(unequal,"unknown",turn_degrees=0,azimuth_degrees=0,max_shift_A=2,windows=[],anchor_slot=None)
