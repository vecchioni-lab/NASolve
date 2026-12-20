"""Review packed junctions before changing a cut or forcing a new pair."""
from types import SimpleNamespace

import pytest

pytest.importorskip("gemmi")
from nasolve import pre_mr_cut_order as policy
from nasolve import pre_mr_shortlist as panel


def test_reciprocal_strands_follow_images_and_missing_atoms_stay_unknown():
    # The reciprocal steps are interlaced in the supplied order. One host is a cell away.
    edges = [("A", "B"), ("B", "C"), ("C", "A"), ("B", "A"), ("C", "B"), ("A", "C")]
    donors = [(s, 1) for s in "abcdef"]
    slots = {(s, n): (axis, "B", 9) for (s, _), e in zip(donors, edges)
             for n, axis in enumerate(e, 1)}
    design = SimpleNamespace(slots=slots, donors=donors)
    groups = panel.passage_pairs(design)
    assert groups == [(0, 3), (1, 4), (2, 5)]
    xyz = {}
    hosts = {}
    for j in range(12):
        p = "site" + str(j)
        hosts[p] = p, ("x-1,y,z" if j == 6 else "x,y,z")
        x = 102.1 if j == 6 else j * 10.0
        xyz[p] = {"O5'": (x, 0, 0), "C5'": (x, 1.64 if j == 0 else 1.43, 0)}
    del xyz["site3"]["C5'"]
    crystal = SimpleNamespace(apply=lambda pt, op: (pt[0] + 100*op.tran[0]/op.DEN, *pt[1:]))
    view = {"linear": list(xyz), "turns": [[i, i+1] for i in range(0, 12, 2)]}
    checks = panel.backbone_checks(groups, view, hosts, xyz, crystal)
    assert checks[0]["turns"] == [0, 3]
    assert checks[0]["closest_sites"] == [0, 6]
    assert checks[0]["closest_A"] == pytest.approx(2.10)
    assert checks[0]["O5_C5_A"] == pytest.approx([1.64, 1.43, 1.43, 1.43])
    assert checks[1]["O5_C5_A"][1] is None
    slots["d", 1] = ("C", "B", 10)
    with pytest.raises(ValueError, match="reciprocal"):
        panel.passage_pairs(design)


def test_review_keeps_alternatives_without_selecting_or_reranking():
    def candidate(label, spans, bands):
        return {"id": label, "register": label, "chemical": label, "spans": spans, "shell_cc": bands}

    samples = [candidate("A", [9.]*6, [.4]*6), candidate("B", [11.]*6, [.5]*6),
               candidate("C", [12.]*6, [.1]+[.57]*5), candidate("X", None, None)]
    decision = policy.schedule(samples, limit=1)
    review = panel.followup(decision)
    assert review["reach"] == ["A"]
    assert review["work"] == ["B"]
    assert review["omit_band"] == [["C"]] + [["B"]]*5
    assert review["unproposed"] == ["B", "C"]
    assert decision["proposals"] == ["A"] and decision["selected"] is None
    assert panel.followup(policy.schedule(samples[3:]))["unproposed"] == []
    assert panel.followup(policy.schedule(samples[:1]))["unproposed"] == []
    # Pooling disjoint oxygen minima can hide an entire competing register family.
    samples.append(candidate("D", [14.]*6, [.27]*6))
    for i, row in enumerate(samples):
        row["minimum"] = 2 if i > 2 else 1
    separate = panel.followup(policy.schedule(samples, limit=1))
    assert separate["by_minimum"]["2"]["omit_band"] == [["D"]]*6
    assert separate["unproposed"] == ["B", "C", "D"]
