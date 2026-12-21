"""Synthetic triangles and displaced attachments. No native jobs."""
import pytest

np = pytest.importorskip("numpy")
pytest.importorskip("scipy")
gm = pytest.importorskip("gemmi")

from nasolve import training_geometry as tg
from .test_phosphate_duplex import FRAMES


def drawing():
    # Three continuous rails, three short strands, centre split within Z.
    seq = dict(X="AAAA", Y="AAAA", Z="AAAA", L="TT", M="TT", N="TT", Q="TTTTTT")
    partners = dict(L="XY", M="YZ", N="ZX", Q="ZYYXXZ")
    remaining = {c: 4 for c in "XYZ"}
    pairs = []
    for chain, tracks in partners.items():
        for i, axis in enumerate(tracks, 1):
            pairs.append(((axis, remaining[axis]), (chain, i)))
            remaining[axis] -= 1
    return seq, pairs


def test_drawing_separates_ends_and_both_passages_without_label_conventions():
    seq, pairs = drawing()
    seq["L"] = "G" + seq["L"]
    pairs = [(a, (c, n+1 if c == "L" else n)) for a, (c,n) in pairs]
    joins, cross, stacks = tg._paths(seq, pairs)
    assert len(joins) == 18 and len(cross) == 6 and len(stacks) == 12
    assert (("L", 1), ("L", 2)) in stacks
    assert (("Q", 6), ("Q", 1)) not in joins
    assert (("L", 2), ("L", 3)) in cross
    assert (("Q", 3), ("Q", 4)) in cross
    with pytest.raises(ValueError):
        tg._paths(seq, pairs + pairs[:1])
    with pytest.raises(ValueError):
        tg._paths(dict(seq, L="GCT"), pairs)
    with pytest.raises(ValueError):
        tg._paths(seq, [pair[::-1] for pair in pairs])


def test_fresh_destination_required(tmp_path):
    marker = tmp_path / "receipt.json"
    marker.write_text("earlier attempt")
    with pytest.raises(FileExistsError):
        tg.repair(marker, [], tmp_path, phenix_root=None, timeout=60)
    assert marker.read_text() == "earlier attempt"


def test_rebuild_torn_attachments_even_when_bridge_itself_is_intact(tmp_path):
    chain = gm.read_structure(str(FRAMES / "C_G.pdb"))[0][0]
    keys, xyz, codes = [], [], []
    for i, res in enumerate(list(chain)[2:10], 1):
        codes.append(res.name[-1])
        for atom in res:
            if atom.name in tg._required_atoms(codes[-1], i):
                keys.append(("K", i, atom.name))
                xyz.append(atom.pos.tolist())
    xyz = np.array(xyz)
    joins = [(("K", n), ("K", n+1)) for n in range(1, 8)]
    # A register change inside a rod. Move the upper half but leave
    # the O3′–P–O5′ bridge in one piece near its original midpoint.
    xyz[[i for i,(_, n, _) in enumerate(keys) if n > 4]] += [7., -5., 1.]
    for name in ("P", "OP1", "OP2", "O5'"):
        xyz[keys.index(("K", 5, name))] -= [3.5, -2.5, .5]
    xyz[keys.index(("K", 4, "O3'"))] += [3.5, -2.5, .5]
    job = dict(sites={"K": "".join(codes)}, joins=joins, crossovers=[], pairs=[])
    y, info = tg._seed(keys, xyz, job)
    assert info["reattached"] == [joins[3]]
    tg._inspect(keys, np.round(y, 3), job)
    bad = y.copy()
    a, b = (keys.index(("K", 5, n)) for n in ("OP1", "OP2"))
    bad[[a,b]] = bad[[b,a]]
    with pytest.raises(ValueError, match="phosphate"):
        tg._inspect(keys, bad, job)


def _cut(tmp_path):
    from .test_fixed_track_seed import complete_triangle
    source, ledger, _ = complete_triangle(tmp_path, source_centre_start=2, symmetric=True)
    data = tg._read(ledger)
    rows = [s for s in source.read_bytes().splitlines(keepends=True) if s.startswith(b"CRYST1")]
    current = None
    for s in source.read_bytes().splitlines(keepends=True):
        if not s.startswith(b"ATOM  "):
            continue
        c = chr(ord("A")+s[21]-ord("P"))
        if current and current != c:
            rows.append(b"TER\n")
        current = c
        rows.append(s[:21] + f"{c}{int(s[22:26])-99:4} ".encode() + s[27:])
    model = tmp_path/"cut.pdb"
    model.write_bytes(b"".join(rows) + b"TER\nEND\n")
    pairs = []
    for site in data["sites"]:
        r, side, n = site["track"]
        if side == "B":
            c, i = site["drawing"]
            if c == "G":
                # Traverse the three equivalent rods in the opposite order
                # to the short strands. Nick within B, between its two rungs.
                r, i = {"B": "B", "D": "F", "F": "D"}[r], (i-2)%6+1
            pairs.append(((r, n), (c, i)))
    return model, pairs


def test_full_seed_native_request_and_literal_frame(tmp_path):
    model, pairs = _cut(tmp_path)
    original = model.read_bytes()
    out = tmp_path/"out"
    out.mkdir()
    job = tg._prepare(model, pairs, out)
    assert len(job["joins"]) == 17 and len(job["crossovers"]) == 6
    assert job["counts"]["parallelity"] == 12+11
    assert len(job["stacks"]) == 11
    assert (out/"source.pdb").read_bytes() == original
    assert (out/"seed.pdb").read_bytes().splitlines()[0] != original.splitlines()[0]
    shifted = tg._write(original, tg._xyz(original)+[1., -2., 3.])
    assert tg._write(shifted, tg._xyz(original)) == original
    assert b"  0.90 20.00" in shifted
    tg._verify(job, out)
    (out/"geometry.phil").write_text("edited")
    with pytest.raises(ValueError, match="input changed"):
        tg._verify(job, out)


def test_job_hold_preserves_input_and_original_timeout(tmp_path, monkeypatch):
    from subprocess import TimeoutExpired
    import nasolve.phenix_runtime as runtime
    import nasolve.campaign_process as process
    from types import SimpleNamespace

    def stop(command, *, timeout_seconds, **kwargs):
        assert timeout_seconds == 7 and len(command) == 2
        raise TimeoutExpired(command, 7)

    model, pairs = _cut(tmp_path)
    original = model.read_bytes()
    monkeypatch.setattr(runtime, "discover_phenix", lambda *a, **k:
                        SimpleNamespace(version="fake", executables={"phenix.python": "fake"}))
    monkeypatch.setattr(process, "run_owned_command", stop)
    out = tmp_path/"new"
    with pytest.raises(ValueError, match="TIMEOUT"):
        tg.repair(model, pairs, out, phenix_root=None, timeout=7)
    result = tg._read(out/"receipt.json")
    assert result["output"] is None and not result["stopped"]
    assert not (out/"repaired.pdb").exists()
    assert model.read_bytes() == original


def test_reject_undeclared_covalent_edit_and_missing_phosphate(tmp_path):
    model, _ = _cut(tmp_path)
    rows = model.read_bytes().splitlines(keepends=True)
    edited = tmp_path/"edited.pdb"
    edited.write_bytes(b"LINK  \n"+b"".join(rows))
    with pytest.raises(ValueError, match="LINK"):
        tg._inventory(edited)
    p = next(i for i, row in enumerate(rows) if row[12:16].strip() == b"P")
    edited.write_bytes(b"".join(rows[:p]+rows[p+1:]))
    with pytest.raises(ValueError, match="inventory"):
        tg._inventory(edited)


def test_reject_same_direction_and_unpaired_internal_base():
    seq, pairs = drawing()
    wrong = [(a, ("Q", 7-n) if c == "Q" else (c, n)) for a, (c, n) in pairs]
    with pytest.raises(ValueError, match="directed"):
        tg._paths(seq, wrong)
    with pytest.raises(ValueError, match="Unpaired"):
        tg._paths(seq, pairs[:-1])


def test_changed_output_digest_cannot_become_a_model(tmp_path):
    model, pairs = _cut(tmp_path)
    out = tmp_path/"case"
    out.mkdir()
    job = tg._prepare(model, pairs, out)
    receipt = dict(intent=tg._pin(out/"intent.json"))
    (out/"written-box.pdb").write_bytes((out/"seed.pdb").read_bytes())
    tg._save(out/"native.json", dict(intent_sha256=receipt["intent"]["sha256"], rounded_sha256="bad"))
    with pytest.raises(ValueError, match="readback"):
        tg._finish(out, model, job, receipt)
    assert not (out/"repaired.pdb").exists()


def test_compressed_drawn_pair_reported_separately_from_normal_covalent_links():
    keys = [("V", 3, "O2"), ("H", 2, "N2"), ("V", 3, "C2"), ("V", 4, "O3'")]
    xyz = np.array([[0., 0., 0.], [1.88, 0., 0.], [-1.3, 0., 0.], [0., 2., 0.]])
    force = dict(kind="bond", atoms=keys[:2], weight=25., distance_ideal=2.8)
    review = tg._contact_review(keys, xyz, [force])
    assert review["distances"] == 1 and review["nonadjacent_lt_2_2_A"] == 1
    assert review["beyond_four_widths"][0]["widths"] == pytest.approx(-4.6)
    assert review["closest"]["atoms"] == keys[:2]
    xyz[1, 0] = 2.8
    assert not tg._contact_review(keys, xyz, [force])["beyond_four_widths"]
