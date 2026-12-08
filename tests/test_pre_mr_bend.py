"""Exercise drawing-slot bending in the same coordinate path used for molecular replacement."""
import json
from hashlib import sha256
from math import dist

import pytest

from nasolve.cli import main
from nasolve.pre_mr_parts import _layout, build_parts
from nasolve.pre_mr_pose import heavy_atoms_from_pdb
from .test_pre_mr_slice import library, command


@pytest.fixture
def duplex(library, tmp_path):
    manifest = json.loads((library / "parts.json").read_bytes())
    layout = library / "layout.json"
    _, plans = _layout(library / "target.txt", layout, json.loads(layout.read_bytes()))
    rows = []
    for i, (body, plan) in enumerate(zip(manifest["bodies"], plans, strict=True)):
        identities = {(body["chain_ids"][s["strand"]], s["position"]): s for s in plan["sites"]}
        for line in (library / body["model"]["relative_path"]).read_text().splitlines():
            if line.startswith("ATOM"):
                site = identities[line[21], int(line[22:26])]
                if line[12:16].strip() in {"O3'", "P"}:
                    # The source library checks chain continuity before testing a search shape.
                    x, y, z = 1.6 * site["position"], ord(site["strand"]) - 65, 0.
                else:
                    x, y, z = 3.4 * site["slot"], 4. if site["side"] == "A" else -4., 4.*i
                rows.append(line[:21] + site["strand"] + line[22:30] + f"{x:8.3f}{y:8.3f}{z:8.3f}" + line[54:])
    parent = tmp_path / "seed.pdb"
    parent.write_text("\n".join(sorted(rows, key=lambda r: (r[21], int(r[22:26])))) + "\nEND\n")
    parts = tmp_path / "registered"
    build_parts(library / "target.txt", layout, parts, parent=parent, strand_copies=[f"{c}={c}" for c in "ABCDEFG"])
    cut = tmp_path / "intact"
    assert command(parts, cut) == 0
    return parts, cut


def bend(parts, cut, out, *options):
    return main(["premr", "bend", "--parts", str(parts), "--slice", str(cut), "--out", str(out),
                 "--turn", "24", "--azimuth", "0", "--max-shift", "12", *options])


def test_paired_drawing_slots_move_rigidly_and_replay_as_a_slice(duplex, tmp_path):
    from nasolve.pre_mr_junctions import _replay_slice
    parts, cut = duplex
    out = tmp_path / "window"
    assert bend(parts, cut, out, "--window", "2", "4") == 0
    original = json.loads((cut / "slice.json").read_bytes())
    record = json.loads((out / "slice.json").read_bytes())
    assert record["schema"] == "nasolve.pre-mr-slice/2"
    assert record["bend"]["source_slice_sha256"] == sha256((cut / "slice.json").read_bytes()).hexdigest()
    assert record["representatives"] == original["representatives"]
    assert record["ends"] == original["ends"]
    assert record["design_crossovers"] == original["design_crossovers"]
    assert (out / "nasolve.txt").read_bytes() == (cut / "nasolve.txt").read_bytes()
    raw = (out / "model.pdb").read_bytes()
    before = (cut / "model.pdb").read_bytes()
    assert before != raw
    rows = lambda x: [r[:30] + r[54:] for r in x.splitlines()]
    assert rows(raw) == rows(before)
    old, new = heavy_atoms_from_pdb(before), heavy_atoms_from_pdb(raw)
    slots = {r["model_site"]: r["slot"] for r in original["representatives"]}
    group = lambda k: slots[f"{k[0]}:{k[1]}"]
    assert any(old[k] != new[k] for k in old)
    for k in old:
        assert dist(old[k], new[k]) <= 12
        if group(k) == record["bend"]["anchor_slot"]:
            assert old[k] == new[k]
        for other in old:
            if group(k) == group(other):
                assert abs(dist(old[k], old[other]) - dist(new[k], new[other])) < 0.002
    moved = parts.rename(tmp_path / "moved-parts")
    cut.rename(tmp_path / "original-path-gone")
    assert _replay_slice(out, moved, None) == (record, raw)
    # A matching model checksum alone does not authenticate the claimed motion.
    record["bend"]["turn_degrees"] = -24.0
    (out / "slice.json").write_text(json.dumps(record, indent=2) + "\n")
    with pytest.raises(ValueError):
        _replay_slice(out, moved, None)


def test_zero_and_signed_controls_preserve_the_anchor(duplex, tmp_path):
    parts, cut = duplex
    for number, turn in enumerate((0, 24, -24)):
        assert bend(parts, cut, tmp_path / f"bend{number}", "--turn", str(turn), "--anchor-slot", "3") == 0
    control, positive, negative = [(tmp_path / f"bend{i}" / "model.pdb").read_bytes() for i in range(3)]
    assert control == (cut / "model.pdb").read_bytes()
    assert len({control, positive, negative}) == 3
    a, b = heavy_atoms_from_pdb(positive), heavy_atoms_from_pdb(negative)
    assert any(abs(a[k][2]-b[k][2]) > 0.1 for k in a)
    assert bend(parts, cut, tmp_path / "bend1") == 2
    assert (tmp_path / "bend1/model.pdb").read_bytes() == positive


@pytest.mark.parametrize("options", [
    ("--max-shift", "0.001"), ("--azimuth", "nan"), ("--turn", "inf"),
    ("--window", "1", "3", "--window", "2", "4"), ("--window", "1", "7"),
    ("--window", "3", "3"), ("--anchor-slot", "0"),
])
def test_unrepresentable_motion_leaves_no_search_body(duplex, tmp_path, options):
    parts, cut = duplex
    out = tmp_path / "invalid"
    assert bend(parts, cut, out, *options) == 2
    assert not out.exists()


def test_a_recut_is_a_different_input(duplex, tmp_path):
    parts, _ = duplex
    cut = tmp_path / "x"
    assert command(parts, cut, "--junction", "A:2", "--after-slot", "3") == 0
    assert bend(parts, cut, tmp_path / "invalid") == 2
    assert not (tmp_path / "invalid").exists()


def test_numbered_search_accepts_the_written_bent_slice(duplex, tmp_path, monkeypatch):
    from .test_pre_mr_junctions import make_ranked_slice

    parts, straight = duplex
    curved = tmp_path / "curved"
    assert bend(parts, straight, curved, "--window", "2", "4") == 0
    _, packet = make_ranked_slice(tmp_path, monkeypatch, parts, cut=curved)
    straight.rename(tmp_path / "former-source")
    review = tmp_path / "review"
    assert main(["premr", "junctions", "--parts", str(parts), "--slice", str(curved),
                 "--packet", str(packet), "--run", "1", "--all-ranks", "--out", str(review)]) == 0
    result = json.loads((review / "all-ranks.json").read_bytes())
    assert result["slice_sha256"] == sha256((curved / "slice.json").read_bytes()).hexdigest()
    for placed in result["placements"]:
        assert placed["source_sha256"] == sha256((curved / "model.pdb").read_bytes()).hexdigest()
        assert placed["physical_ends"] == json.loads((curved / "slice.json").read_bytes())["ends"]
