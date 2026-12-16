"""Trace directed covalent crossovers and actual candidate sticky mates on fixed sugar tracks."""
from hashlib import sha256
import json

import pytest

gemmi = pytest.importorskip("gemmi")
pytest.importorskip("numpy")

from nasolve.fixed_track_junctions import inspect_register_junctions
from nasolve.fixed_track_register import preview_register
from nasolve.fixed_track_seed import build_register_seed
from . import test_fixed_track_seed as seed_fixtures
from .test_fixed_track_register import triangle


def preview(paths, *, start=1, shift=0, order=None):
    rotation = {"rod_order": order} if order else {"rod_shift": shift}
    return preview_register(*paths, centre_start=start, **rotation)


def test_directed_physical_crossover_and_separate_centre_opening(tmp_path):
    paths = triangle(tmp_path, symmetric=True, centre_start=5)
    cyclic = preview(paths, start=5, shift=1)
    a = inspect_register_junctions(paths[0], cyclic)
    assert a["summary"]["retained_physical_crossovers"] == len(a["crossovers"]) == 5
    assert a["seed"] is None and a["sticky_ends"]["status"] == "unassessed"
    for row in a["crossovers"]:
        assert row["retained_physical_crossover"]
        assert row["old_downstream_predecessor"] == row["upstream"]
        assert row["old_upstream_successor"] == row["downstream"]
        assert row["source_geometry"]["O3_P_A"] == pytest.approx(1.6)
    odd = preview(paths, start=5, order=["D", "B", "F"])
    b = inspect_register_junctions(paths[0], odd)
    assert b["source_model"] == a["source_model"]
    assert b["summary"]["retained_physical_crossovers"] < len(b["crossovers"])
    changed = [r for r in b["crossovers"] if not r["retained_physical_crossover"]]
    assert all(r["old_downstream_predecessor"] != r["upstream"] for r in changed)
    assert all(r["downstream_predecessor_changed"] and r["upstream_successor_changed"] for r in changed)
    assert all(r["upstream"]["old_track"][0] != r["downstream"]["old_track"][0] for r in changed)
    assert b["centre_opening"]["downstream"]["target_drawing"] == ["G", 5]
    assert b["centre_opening"]["is_target_bond"] is False
    assert any(s["model"][2] == "B" for r in b["crossovers"] for s in [r["upstream"], r["downstream"]])
    assert json.loads(json.dumps(b, allow_nan=False)) == b


def test_written_seed_retains_true_terminal_phosphate_and_exposes_attachment_strain(tmp_path):
    paths = seed_fixtures.complete_triangle(tmp_path, terminal_phosphate=True)
    out = tmp_path / "seed"
    rec = build_register_seed(*paths, centre_start=1, rod_shift=1, out=out)
    pr = preview(paths, shift=1)
    result = inspect_register_junctions(paths[0], pr, out)
    assert result["seed"]["written_model"] == rec["written_model"]
    terminal = result["seed"]["terminal_inventory"]["A"]
    assert terminal["five_prime"]["phosphate_atoms"] == ["P", "OP1", "OP2", "OP3"]
    assert result["seed"]["max_new_attachment_change_A"] == pytest.approx(rec["max_new_attachment_change_A"])
    assert rec["max_new_attachment_change_A"] > 1
    assert result["crossovers"] and all(r["written_geometry"]["O3_P_A"] for r in result["crossovers"])
    assert result["centre_opening"]["written_geometry"]["O3_P_A"] is None
    assert result["sticky_ends"]["status"] == "unassessed"  # This fixture has no unpaired tails.
    with pytest.raises(ValueError, match="seed|Seed"):
        inspect_register_junctions(paths[0], preview(paths), out)
    with (out/rec["written_model"]["file_name"]).open("ab") as f:
        f.write(b"\n")
    with pytest.raises(ValueError, match="SHA-256|digest|checksum"):
        inspect_register_junctions(paths[0], pr, out)


def _with_sticky_tips(tmp_path, *, unequal=False, split_return=False, **kwargs):
    """Generate three arms, each with two 5′ overhangs and a reciprocal crossing."""
    rods, outer, centre = "BDF", "ACE", "G"
    lengths = (3 if unequal else 2, 2, 2)
    complement = str.maketrans("ACGT", "TGCA")
    last = 5 if split_return else 6
    sequences = {c: list("AT" + "." * (last - 2)) for c in outer}
    sequences[centre] = [None] * (sum(lengths) + 3 * split_return)
    slots = {}
    cursor = 0
    for j, rod in enumerate(rods):
        m = lengths[j]
        before, after = outer[j], outer[(j + 1) % 3]
        core = ("ACGTACG"[:m + 4])
        sequences[rod] = list("AT" + core)
        span = m + int(split_return)
        paired = [(before, last)] if split_return else [(before, last), (before, last - 1)]
        paired.extend((centre, cursor + k) for k in range(span, 0, -1))
        paired.extend([(after, 4), (after, 3)])
        for i in range(1, m + 7):
            slots[rod, i] = [rod, "A", i]
        for i, (c, n) in enumerate(paired + [(after, 2), (after, 1)], 3):
            slots[c, n] = [rod, "B", i]
            if i <= m + 6:
                sequences[c][n - 1] = sequences[rod][i - 1].translate(complement)
        cursor += span
    sequences = {c: "".join(s) for c, s in sequences.items()}
    st, m = gemmi.Structure(), gemmi.Model("1")
    st.cell, st.spacegroup_hm = gemmi.UnitCell(31.1234, 38.3456, 49.7654, 82.547, 96.983, 107.574), "P 1"
    sites = []
    for j, (strand, sequence) in enumerate(sorted(sequences.items())):
        chain = gemmi.Chain(chr(ord("P") + j))
        for i, base in enumerate(sequence, 1):
            residue = gemmi.Residue()
            residue.name, residue.seqid = "D" + base, gemmi.SeqId(i + 99, "B" if i == 2 else " ")
            residue.het_flag = "A"
            for name in (["C1'"] if i == 1 else ["C1'", "P"]):
                a = gemmi.Atom()
                a.name, a.element = name, gemmi.Element(name[0])
                residue.add_atom(a)
            chain.add_residue(residue)
            sites.append({"drawing": [strand, i], "track": slots[strand, i],
                          "model": [chain.name, residue.seqid.num, residue.seqid.icode.strip()]})
        m.add_chain(chain)
    st.add_model(m)
    st.setup_entities()
    model, ledger, order = (tmp_path / n for n in ("source.cif", "ledger.json", "order.fa"))
    st.make_mmcif_document().write_file(str(model))
    ledger.write_text(json.dumps({"schema": "nasolve.fixed-track-ledger/1", "rods": list(rods), "centre": centre,
                                 "drawing_sequences": sequences, "source_centre_start": 1, "sites": sites,
                                 "five_prime": {c: "OH" for c in sequences},
                                 "model_sha256": sha256(model.read_bytes()).hexdigest()}))
    order.write_text("".join(f">{c}\n{s}\n" for c, s in sequences.items()))
    return model, ledger, order


@pytest.mark.parametrize("unequal", [False, True])
def test_mmcif_carrier_and_single_periodic_operator_for_both_bases(tmp_path, monkeypatch, unequal):
    monkeypatch.setattr(seed_fixtures, "triangle", lambda folder, **kw: _with_sticky_tips(folder, unequal=unequal, **kw))
    paths = seed_fixtures.complete_triangle(tmp_path, as_cif=True)
    out = tmp_path / "seed"
    rec = build_register_seed(*paths, centre_start=1, rod_shift=0, out=out)
    original = {f.name: f.read_bytes() for f in out.iterdir()}
    result = inspect_register_junctions(paths[0], preview(paths), out, sticky_radius=35.)
    field = result["sticky_ends"]
    assert field["status"] == "measured", field.get("reason")
    assert field["end_count"] == 6 and field["candidate_count"] > 0
    assert field["ambiguous_end_count"] > 0  # six self-complementary AT tails
    carrier = field["carrier"]
    assert carrier["source_sha256"] == rec["written_model"]["sha256"]
    assert 0. < carrier["max_site_component_error_A"] < .00051
    assert 0. < carrier["max_cell_angle_error_deg"] < .00501
    seed = gemmi.read_structure(str(out/"seed.cif"))
    named = lambda site, name: seed[0][site["chain"]][str(site["residue_number"])][0].find_atom(name, "*").pos
    seen_image = False
    for edge in field["topostitch"]["contact_assessment"]["candidates"]:
        op = gemmi.Op(edge["target_image"]["operator_xyz"])
        seen_image |= op.triplet() != "x,y,z"
        assert [p["overhang_indices"] for p in edge["residue_pairs"]] == [[0, 1], [1, 0]]
        for pair in edge["residue_pairs"]:
            for bond in pair["bonds"]:
                xyz = []
                for atom in bond["atoms"]:
                    pos = named(atom["site"], atom["atom_name"])
                    if atom["image"] == "target":
                        pos = seed.cell.orthogonalize(gemmi.Fractional(*op.apply_to_xyz(list(seed.cell.fractionalize(pos)))))
                    xyz.append(pos)
                assert bond["authoritative_observed"] == pytest.approx(xyz[0].dist(xyz[1]))
                assert abs(bond["observed"] - bond["authoritative_observed"]) < .03
    assert seen_image
    # If the carrier places a candidate across the requested radius from the
    # precise source-cell measurement, retain the junctions and refuse this search.
    edge = next(e for e in field["topostitch"]["periodic_screening"]["candidates"]
                if abs(e["authoritative_distance_angstrom"] - e["distance_angstrom"]) > .00001)
    radius = (edge["authoritative_distance_angstrom"] + edge["distance_angstrom"]) / 2
    limited = inspect_register_junctions(paths[0], preview(paths), out, sticky_radius=radius)
    assert limited["sticky_ends"]["status"] == "unassessed"
    assert "radius" in limited["sticky_ends"]["reason"]
    assert limited["crossovers"] == result["crossovers"]
    assert {f.name: f.read_bytes() for f in out.iterdir()} == original
    assert str(tmp_path) not in json.dumps(result)


def test_nonstandard_frame_refuses_only_periodic_geometry(tmp_path, monkeypatch):
    monkeypatch.setattr(seed_fixtures, "triangle", _with_sticky_tips)
    cif, ledger, order = seed_fixtures.complete_triangle(tmp_path, as_cif=True)
    st = gemmi.read_structure(str(cif))
    model = tmp_path / "tilted.pdb"
    st.write_pdb(str(model))
    rows = model.read_text().splitlines(keepends=True)
    idx = next(i for i, row in enumerate(rows) if row.startswith("CRYST1")) + 1
    scale = []
    for i, row in enumerate(st.cell.frac.mat.tolist(), 1):
        offset = .2 if i == 2 else 0.
        scale.append(f"SCALE{i}    {row[0]:10.6f}{row[1]:10.6f}{row[2]:10.6f}     {offset:10.5f}\n")
    model.write_text("".join(rows[:idx] + scale + [line for line in rows[idx:] if not line.startswith("SCALE")]))
    data = json.loads(ledger.read_text())
    data["model_sha256"] = sha256(model.read_bytes()).hexdigest()
    ledger.write_text(json.dumps(data))
    paths = model, ledger, order
    out = tmp_path / "shifted"
    build_register_seed(*paths, rod_shift=0, centre_start=1, out=out)
    result = inspect_register_junctions(model, preview(paths), out)
    assert result["seed"]["terminal_inventory"] and result["crossovers"]
    assert all(r["written_geometry"]["O3_P_A"] for r in result["crossovers"])
    assert result["sticky_ends"]["status"] == "unassessed" and "SCALE" in result["sticky_ends"]["reason"]


def test_source_binding_and_unavailable_donor_reference(tmp_path):
    paths = seed_fixtures.complete_triangle(tmp_path)
    p = preview(paths)
    out = tmp_path / "old-packet"
    record = build_register_seed(*paths, centre_start=1, rod_shift=0, out=out)
    del record["max_new_attachment_change_A"]  # early schema-1 receipt
    (out / "seed.json").write_text(json.dumps(record))
    assert inspect_register_junctions(paths[0], p, out)["seed"]["max_new_attachment_change_A"] == 0.
    p["sources"]["model"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="SHA-256"):
        inspect_register_junctions(paths[0], p, out)


def test_adjacent_inward_pairs_across_registered_return_break(tmp_path, monkeypatch):
    monkeypatch.setattr(seed_fixtures, "triangle",
                        lambda folder, **kw: _with_sticky_tips(folder, split_return=True, **kw))
    paths = seed_fixtures.complete_triangle(tmp_path, as_cif=True)
    folder = tmp_path / "seed"
    build_register_seed(*paths, centre_start=1, rod_shift=0, out=folder)
    ends = inspect_register_junctions(paths[0], preview(paths), folder)["sticky_ends"]
    assert ends["complete_end_coverage"] and ends["end_count"] == 6
    evidence = ends["assignment_evidence"]
    assert {c for c, e in evidence.items() if not e["opposite_backbone_consecutive"]} == set("BDF")
    for e in evidence.values():
        outer, inner = (e[k][1] for k in ("terminal_pair", "inner_pair"))
        assert outer["old_track"][:2] == inner["old_track"][:2]
        assert abs(outer["old_track"][2] - inner["old_track"][2]) == 1
        assert outer["author"]["chain"] and inner["author"]["chain"]
