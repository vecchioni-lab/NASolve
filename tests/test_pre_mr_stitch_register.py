import json
from hashlib import sha256

import pytest

from nasolve.cli import main
from nasolve.pre_mr_parts import _layout


def drawing(folder, x="ACGTAC", y="ACGTAC", cut=3):
    complement = str.maketrans("ACGT", "TGCA")
    n = len(x)

    def reverse(seq):
        return seq[::-1].translate(complement)

    strands = {"X": x, "Y": y, "A": reverse(x[n-cut:]) + reverse(y[:n-cut]),
              "C": reverse(y[n-cut:]) + reverse(x[:n-cut])}
    target = folder / "target.txt"
    target.write_text("".join(f"{key} = {value}\n" for key, value in strands.items()))
    runs = [[[a, n-cut+1, n], [b, cut, 1]] for a, b in (("X", "A"), ("Y", "C"))]
    runs += [[[a, 1, n-cut], [b, n, cut+1]] for a, b in (("X", "C"), ("Y", "A"))]
    spec = {"schema": "nasolve.duplex-layout/1", "physical_five_prime": "hydroxyl",
            "target_sha256": sha256(target.read_bytes()).hexdigest(), "axes": ["X", "Y"], "pair_runs": runs}
    layout = folder / "layout.json"
    layout.write_text(json.dumps(spec))
    return ["premr", "stitch-register", "--target-sequences", str(target), "--layout", str(layout)]


def test_adjacent_stitches_preserve_complete_physical_sequences_and_count_both_arms(tmp_path):
    cmd = drawing(tmp_path)
    out = tmp_path / "trial"
    assert main(cmd + ["--after", "A:3", "--out", str(out)]) == 0
    report = json.loads((out / "register.json").read_bytes())
    assert report["physical_links"] == 20 and report["paired_sites"] == 24
    assert report["physical_ends"]["C"] == ["C:1", "C:6"]
    trials = report["alternatives"]
    assert [t["offset"] for t in trials] == [-1, 0, 1]
    for trial in trials:
        offset = trial["offset"]
        assert trial["status"] == "CANONICAL_LAYOUT" and trial["noncanonical_pairs"] == []
        assert trial["crossovers_after"] == [f"A:{3+offset}", f"C:{3+offset}"]
        assert len(trial["changed_pairs"]) == (2 if offset else 0)
        strands, plans = _layout(out / "target.txt", out / trial["layout"])
        assert len(strands) == 4 and sum(p["paired_count"] for p in plans) == 12
    assert (out / "target.txt").read_bytes() == (tmp_path / "target.txt").read_bytes()
    assert (out / trials[1]["layout"]).read_bytes() == (tmp_path / "layout.json").read_bytes()
    old = (out / "register.json").read_bytes()
    assert main(cmd + ["--after", "A:3", "--out", str(out)]) == 2
    assert (out / "register.json").read_bytes() == old


def test_report_names_mispairs_and_preserves_every_base(tmp_path):
    cmd = drawing(tmp_path, y="ACACAC")
    out = tmp_path / "trial"
    assert main(cmd + ["--after", "A:3", "--out", str(out)]) == 0
    trials = json.loads((out / "register.json").read_bytes())["alternatives"]
    assert [t["status"] for t in trials] == ["NONCANONICAL_PAIRS", "CANONICAL_LAYOUT", "NONCANONICAL_PAIRS"]
    assert all(len(t["noncanonical_pairs"]) == 2 and "layout" not in t for t in (trials[0], trials[2]))
    assert {(r["axis_site"], r["partner_site"]) for r in trials[2]["noncanonical_pairs"]} == {
        ("Y:3", "C:4"), ("X:3", "A:4")}
    assert {r["bases"] for r in trials[2]["noncanonical_pairs"]} == {"AC", "GT"}


def test_a_stitch_cannot_cross_a_real_end(tmp_path):
    cmd = drawing(tmp_path, cut=1)
    out = tmp_path / "result"
    assert main(cmd + ["--after", "A:1", "--out", str(out)]) == 0
    trials = json.loads((out / "register.json").read_bytes())["alternatives"]
    assert trials[0]["status"] == "UNAVAILABLE" and "end" in trials[0]["reason"]
    assert trials[2]["status"] == "CANONICAL_LAYOUT"


@pytest.mark.parametrize("sites", [["A:2"], ["A:6"], ["X:3"], ["A:3", "C:3"], ["A:03"]])
def test_only_unique_reciprocal_physical_crossovers_define_a_trial(tmp_path, sites):
    cmd = drawing(tmp_path)
    out = tmp_path / "bad"
    args = [part for site in sites for part in ("--after", site)]
    assert main(cmd + args + ["--out", str(out)]) == 2
    assert not out.exists()


def test_rejects_changed_target_without_output(tmp_path):
    cmd = drawing(tmp_path)
    with (tmp_path / "target.txt").open("a") as stream:
        stream.write("\n")
    out = tmp_path / "out"
    assert main(cmd + ["--after", "A:3", "--out", str(out)]) == 2
    assert not out.exists()
