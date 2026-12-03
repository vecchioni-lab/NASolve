import json
from hashlib import sha256

import pytest


def layout(seq, axes, runs):
    return {
        "schema": "nasolve.duplex-layout/1",
        "target_sha256": sha256(seq).hexdigest(),
        "axes": axes,
        "pair_runs": runs,
        "physical_five_prime": "hydroxyl",
    }


def test_crossing_is_a_continuing_strand_and_requires_two_separate_arms():
    from nasolve.pre_mr_parts import plan_duplexes

    seq = {"A": "AAAA", "B": "CCCC", "C": "TTGG"}
    runs = [[["A", 1, 2], ["C", 2, 1]], [["B", 1, 2], ["C", 4, 3]]]
    arms = plan_duplexes(seq, ["A", "B"], runs)
    assert len(arms) == 2
    assert [a["paired_count"] for a in arms] == [2, 2]
    assert {s["position"] for s in arms[0]["sites"] if s["strand"] == "C"} == {1, 2}
    assert {s["position"] for s in arms[1]["sites"] if s["strand"] == "C"} == {3, 4}
    assert sum(len(a["sites"]) for a in arms) == 12


def test_wrong_register_conflicting_pairs_and_bad_axes_are_refused():
    from nasolve.pre_mr_parts import plan_duplexes

    seq = {"A": "ACGT", "B": "ACGT"}
    for axes, runs in [
        (["A"], [[["A", 1, 2], ["B", 3, 2]]]),
        (["A"], [[["A", 1, 2], ["B", 4, 3]], [["A", 2, 3], ["B", 3, 2]]]),
        (["A", "B"], [[["A", 1, 4], ["B", 4, 1]]]),
        (["A"], [[["A", 1, 2], ["B", 9, 8]]]),
        (["A"], [[["A", 1, 2], ["B", 3, 4]]]),
    ]:
        with pytest.raises(ValueError):
            plan_duplexes(seq, axes, runs)


def test_layout_is_bound_to_the_exact_linear_target_before_running_coot(tmp_path):
    from nasolve.cli import main

    target = tmp_path / "dna.txt"
    target.write_text("A = ACGT\nB = ACGT\n")
    card = tmp_path / "layout.json"
    card.write_text(json.dumps(layout(b"different", ["A"], [[["A", 1, 4], ["B", 4, 1]]])))
    assert (
        main(
            [
                "pre-mr",
                "parts",
                "--target-sequences",
                str(target),
                "--layout",
                str(card),
                "--coot",
                str(tmp_path / "missing"),
                "--out",
                str(tmp_path / "parts"),
            ]
        )
        == 2
    )
    assert not (tmp_path / "parts/parts.json").exists()


def coot_templates(work, plans, installation):
    from nasolve import pre_mr_parts as parts

    for index, plan in enumerate(plans, 1):
        seq = plan["template"]
        negative = "".join(parts._COMPLEMENT[b] for b in reversed(seq))
        rows = []
        for chain, strand in [("A", seq), ("B", negative)]:
            for pos, base in enumerate(strand, 1):
                for atom in sorted(parts._BACKBONE.union(parts._BASE_ATOMS[base].split())):
                    x = 3.0 * pos + (1.4 if atom == "O3'" else 0)
                    rows.append(
                        f"ATOM  {len(rows) + 1:5d} {atom:>4}  D{base} {chain}{pos:4d}    "
                        f"{x:8.3f}{0:8.3f}{0:8.3f}{1:6.2f}{20:6.2f}          {atom[0]:>2}"
                    )
        (work / f"template-{index}.pdb").write_text("\n".join(rows) + "\n")


def test_parts_library_survives_a_move_and_rechecks_end_chemistry(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from nasolve import pre_mr_parts as parts

    target = tmp_path / "target.txt"
    target.write_text("A = AAAA\nB = CCCC\nC = TTGG\n")
    card = tmp_path / "layout.json"
    runs = [[["A", 1, 2], ["C", 2, 1]], [["B", 1, 2], ["C", 4, 3]]]
    card.write_text(json.dumps(layout(target.read_bytes(), ["A", "B"], runs)))

    monkeypatch.setattr(parts, "_templates", coot_templates)
    monkeypatch.setattr(
        parts,
        "installation_from_candidate",
        lambda _: SimpleNamespace(version="synthetic", executable=card),
    )
    lib = tmp_path / "lib"
    out = parts.build_parts(target, card, lib, coot=card)
    assert len(out["strand_crossings"]) == 1
    (cross,) = out["strand_crossings"]
    assert cross["donor"][2:] == [2, "O3'"] and cross["acceptor"][2:] == [3, "P"]
    moved = tmp_path / "moved"
    lib.rename(moved)
    _, paths, record = parts.select_parts(moved, ["body_002", "body_001"])
    assert paths[0].name == "body_002.pdb"
    assert record["selected"][0]["axis"] == "B"
    assert all(" OP3" not in p.read_text() for p in paths)
    from nasolve.cli import main
    from .test_pre_mr import work_mtz

    packet = tmp_path / "trial"
    assert (
        main(
            [
                "pre-mr",
                "prepare",
                "--parts",
                str(moved),
                "--body",
                "body_002",
                "--work-mtz",
                str(work_mtz(tmp_path / "work.mtz")),
                "--out",
                str(packet),
            ]
        )
        == 0
    )
    assert main(["pre-mr", "verify", str(packet)]) == 0
    setup = packet / "setup.json"
    original = setup.read_bytes()
    altered = json.loads(original)
    altered["parts_source"]["selected"][0]["axis"] = "mislabelled"
    setup.write_text(json.dumps(altered))
    assert main(["pre-mr", "verify", str(packet)]) == 2
    setup.write_bytes(original)
    assert (packet / "origin/layout.json").read_bytes() == card.read_bytes()
    assert json.loads((packet / "setup.json").read_text())["parts_source"]["selected"][0]["axis"] == "B"

    # A refreshed checksum does not turn a lost crossover phosphate into a physical 5′ end.
    altered = [
        line
        for line in paths[0].read_text().splitlines()
        if not (
            line.startswith("ATOM  ")
            and line[21] == cross["acceptor"][1]
            and int(line[22:26]) == 3
            and line[12:16].strip() == "P"
        )
    ]
    paths[0].write_text("\n".join(altered) + "\n")
    manifest = moved / "parts.json"
    record = json.loads(manifest.read_text())
    record["bodies"][1]["model"]["sha256"] = sha256(paths[0].read_bytes()).hexdigest()
    manifest.write_text(json.dumps(record))
    with pytest.raises(ValueError, match="Incomplete physical atom inventory"):
        parts.select_parts(moved, ["body_002"])
