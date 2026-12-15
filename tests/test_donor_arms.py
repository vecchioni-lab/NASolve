"""Drawing counts, source identity and recipient authority in a private shortlist."""
from hashlib import sha256
import json

import pytest

from nasolve.cli import main
from nasolve.private_mr_donors import design


def triangle(directory, tracts=(6, 17, 6), *, nick_offset=2, axes="BDF", tip=2):
    """Synthetic complementary strands. Split one centre interval across the linear opening."""
    directory.mkdir()
    left, middle, right = tracts
    n = left + middle + right
    seq = {a: "C" * (n + tip) for a in axes}
    seq.update({s: "G" * (left + right + tip) for s in "ACE"})
    seq["G"] = "G" * (3 * middle)
    runs = []
    for i, (a, u, v) in enumerate(zip(axes, "ACE", "CEA", strict=True)):
        runs.append([[a, tip + 1, tip + left], [u, len(seq[u]), tip + right + 1]])
        # Runs follow the axial 5' direction. The return rail is antiparallel.
        start = tip + left + 1
        pos = (nick_offset - i * middle - 1) % (3 * middle) + 1
        first = min(pos, middle)
        runs.append([[a, start, start + first - 1], ["G", pos, pos - first + 1]])
        if first < middle:
            runs.append([[a, start + first, start + middle - 1], ["G", 3 * middle, 2 * middle + first + 1]])
        runs.append([[a, start + middle, tip + n], [v, tip + right, tip + 1]])
    target = directory / "target.txt"
    target.write_text("".join(f"{k} = {v}\n" for k, v in seq.items()))
    layout = directory / "layout.json"
    layout.write_text(json.dumps(dict(schema="nasolve.duplex-layout/1", axes=list(axes),
                                      target_sha256=sha256(target.read_bytes()).hexdigest(),
                                      physical_five_prime="hydroxyl", pair_runs=runs)))
    return design(target, layout)


def test_same_paths_retain_length_position_and_centre_opening(tmp_path):
    source = triangle(tmp_path / "long")
    shifted = triangle(tmp_path / "equal", (5, 18, 6), axes="XYZ", nick_offset=12)
    short = triangle(tmp_path / "short", (6, 7, 6))
    assert source["path_sha256"] == shifted["path_sha256"] == short["path_sha256"]
    assert source["arm_profile"]["arms"][0]["partition_bp"] == [6, 17, 6]
    from nasolve.donor_arms import compare_arms
    a = compare_arms(source["arm_profile"], shifted["arm_profile"])
    b = compare_arms(source["arm_profile"], short["arm_profile"])
    assert a["scope"] == "DIRECTED_DESIGNS" and a["selected"] is None
    assert [m["shift"] for m in a["mappings"]] == [0, 1, 2]
    assert [m["strands"]["B"] for m in a["mappings"]] == list("XYZ")
    assert a["source"]["centre_5prime"]["axis"] == "B"
    assert a["recipient"]["centre_5prime"]["axis_position"] == 19
    assert a["source"]["repeat"] is True
    assert a["mappings"][0]["arms"][0]["delta_partition_bp"] == [-1, 1, 0]
    assert a["mappings"][0]["arms"][0]["delta_nt"] == 0
    assert b["mappings"][0]["arms"][0]["delta_nt"] == -10
    assert all(m["strands"]["G"] == "G" for m in b["mappings"])
    assert all(m["centre_cut"] != "SAME_DESIGN_SITE" for m in a["mappings"])


def test_directed_mapping_checks_order_and_tip_polarity(tmp_path):
    d = triangle(tmp_path / "d")
    profile = d["arm_profile"]
    from nasolve.donor_arms import compare_arms
    assert profile["arms"][0]["overhang_nt"] == 2
    assert profile["arms"][0]["return_5prime_nt"] == 2
    same = compare_arms(profile, profile)
    assert [m["centre_cut"] for m in same["mappings"]].count("SAME_DESIGN_SITE") == 1
    changed = triangle(tmp_path / "tip", tip=1)["arm_profile"]
    assert compare_arms(profile, changed)["mappings"][0]["arms"][0]["delta_overhang_nt"] == -1
    # A reversed axis list alone cannot authorize an end-for-end exchange.
    layout = tmp_path / "d/layout.json"
    raw = json.loads(layout.read_bytes())
    raw["axes"].reverse()
    layout.write_text(json.dumps(raw))
    reversed_design = design(tmp_path / "d/target.txt", layout)["arm_profile"]
    assert compare_arms(profile, reversed_design)["mappings"] == []


def test_single_recipient_keeps_its_marker_even_without_a_compatible_donor(tmp_path):
    from nasolve.donor_arms import compare_arms
    from nasolve.donor_arm_report import arm_page
    view = compare_arms(None, triangle(tmp_path / "drawing")["arm_profile"])
    view["recipient_context"] = {"target_copies":1}
    html = arm_page([view])
    assert 'class="nick"' in html and "1 copy in search" in html
    assert '<b>To B</b>' in html and 'aria-hidden="true"' in html
    assert not view["mappings"] and not view["selected"]
    view["recipient_context"]["target_copies"] = 2
    assert "2 copies in search" in arm_page([view])


def test_registry_key_and_old_receipt_survive_enrichment(tmp_path):
    from nasolve.private_mr_donors import read_library, store_donor
    d = triangle(tmp_path / "drawing")
    profile = d.pop("arm_profile")
    model = tmp_path / "model.pdb"
    model.write_text("REMARK synthetic checksum fixture\n")
    base = dict(design=d, model_sha256=sha256(model.read_bytes()).hexdigest(), review_sha256="a"*64)
    key = store_donor(tmp_path, model, base)
    original = tmp_path / "reviewed-mr-donors-v1" / key / "donor.json"
    before = original.read_bytes()
    assert "arm_profile" not in read_library(tmp_path)[0]["design"]
    expanded = {**base, "design": {**d, "arm_profile": profile}}
    assert store_donor(tmp_path, model, expanded) == key
    assert store_donor(tmp_path, model, expanded) == key
    assert original.read_bytes() == before
    assert read_library(tmp_path) == [{"key":key, **expanded}]
    file = tmp_path / "reviewed-mr-arms-v1" / key / "design.json"
    changed = json.loads(file.read_bytes())
    changed["profile"]["arms"][0]["rail_nt"] += 1
    file.write_text(json.dumps(changed))
    from nasolve.campaigns import CampaignError
    with pytest.raises(CampaignError):
        read_library(tmp_path)


def test_campaign_surfaces_unknown_instead_of_guessing(tmp_path, monkeypatch, capsys):
    from .test_premr_campaign import launch, prepared
    from .test_pre_mr_placements import install_test_launcher
    from .test_premr_private_donors import write_review_fixture
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    out = tmp_path / "campaign"
    assert launch(batch, out, "--max-new-searches", "0") == 0
    write_review_fixture(out, "first crystal")
    capsys.readouterr()
    assert main(["campaign", "premr", str(out), "--json"]) == 0
    advice = json.loads(capsys.readouterr().out)["private_donors"]
    candidate, = advice["targets"]["second"]["candidates"]
    assert candidate["relation"] == "SAME_REGISTERED_DESIGN"
    assert candidate["arm_comparison"]["scope"] == "LAYOUT_UNAVAILABLE"
    assert candidate["arm_comparison"]["mappings"] == []
    assert advice["searches_started"] == 0
    page = out / advice["arm_report"]["relative_path"]
    saved = page.read_bytes()
    assert sha256(saved).hexdigest() == advice["arm_report"]["sha256"]
    assert main(["campaign", "premr", str(out), "--max-new-searches", "0", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["private_donors"] == advice
    page.write_bytes(saved + b" ")
    assert main(["campaign", "premr", str(out), "--max-new-searches", "0"]) == 2
    assert "display has changed" in capsys.readouterr().err
    assert main(["campaign", "premr", str(out), "--no-private-donors", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["private_donors"] == {"enabled":False}
    assert page.read_bytes() == saved + b" "
