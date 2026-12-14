"""Exercise a portable comparison using the real fixed-site seed writer."""
import json

import pytest
from .test_nick_register import compare, comparison_inputs, digest, gemmi


def test_companion_shows_quiet_lowest_site_and_centre_positions(tmp_path):
    paths = comparison_inputs(tmp_path)
    out = tmp_path / "review"
    packet = compare(paths, out, threshold=1000, p_sampling="fourier")
    assert not packet["phosphorus_distribution"]["at_or_below_contour"]
    assert 'href="density.html"' in (out / packet["viewer"]).read_text()
    panel = json.loads((out / packet["density_review"]).read_text())
    assert panel["viewer"] == "density.html"
    assert panel["sampling"] == "fourier"
    assert len(panel["models"]) == 1
    first = panel["models"][0]
    assert first["sites"][0]["rank"] == 1
    assert panel["landmarks"][0]["address"] == first["sites"][0]["address"]
    assert first["sites"][0]["sigma"] < 0
    assert all(len(site["assignments"]) == 6 for site in panel["landmarks"])
    assert any(site["address"] == ["V", 102, ""] for site in panel["landmarks"])
    assert 'type="application/json"' in (out / panel["viewer"]).read_text()
    assert str(tmp_path) not in (out / panel["viewer"]).read_text()


def _second_map(path, destination):
    table = gemmi.read_mtz_file(str(path))
    table.array[:, 3] *= 0.5
    table.write_to_file(str(destination))
    return destination


def test_own_map_and_linear_addresses_relocate_with_the_packet(tmp_path):
    paths = comparison_inputs(tmp_path)
    base = tmp_path / "before"
    candidate = compare(paths, base)["candidates"][0]
    model = base / candidate["links"]["Seed coordinates"]
    mtz = _second_map(paths[1], base / "return.mtz")
    args = {"refined_difference": ("DELF", "PHDEL")}
    out = tmp_path / "with-fit"
    result = compare(paths, out, refined=[(1, 0, model, mtz)], **args)
    with pytest.raises(ValueError, match="map"):
        compare(paths, tmp_path / "stale", refined=[(1, 0, model, paths[1])], **args)
    with pytest.raises(ValueError, match="assignment|seed"):
        compare(paths, tmp_path / "other", refined=[(2, 0, model, mtz)], **args)
    assert not (tmp_path / "other").exists()
    with pytest.raises(ValueError, match="assignment"):
        compare(paths, tmp_path / "invalid", refined=[(99, 0, model, mtz)], **args)
    paths[0].parent.rename(tmp_path / "moved-a")
    base.rename(tmp_path / "moved-b")
    out.rename(tmp_path / "moved-review")
    moved = tmp_path / "moved-review"
    for item in result["files"]:
        assert digest(moved / item["path"]) == item["sha256"]
    panel = json.loads((moved / result["density_review"]).read_text())
    original, returned = panel["models"]
    spot = next(i for i, site in enumerate(panel["landmarks"]) if site["address"] == ["V", 102, ""])
    assert returned["probes"][spot]["address"] == ["G", 3, ""]
    assert original["probes"][spot]["address"] == ["V", 102, ""]
    assert original["probes"][spot]["motion_A"] == 0
    assert returned["probes"][spot]["motion_A"] < .002
    assert returned["probes"][spot]["site"]["B_A2"] == 40
    assert "Does the signal follow the atom?" in (moved / "density.html").read_text()
    assert returned["coefficients"]["sha256"] != original["coefficients"]["sha256"]
    assert returned["sites"][0]["rank"] == 1
    assert (moved / returned["scan"]).is_file()
    assert not returned["scan"].startswith("/")


def test_refuse_misplaced_seed_with_same_sequence_and_changed_end(tmp_path):
    from nasolve.nick_density_review import _validate_frame

    model, *_ = comparison_inputs(tmp_path)
    copy = gemmi.read_structure(str(model))
    dest = tmp_path / "return.cif"
    for cra in copy[0].all():
        cra.atom.pos.x += 15
    copy.make_mmcif_document().write_file(str(dest))
    with pytest.raises(ValueError, match="fixed assignment"):
        _validate_frame(model, dest)
    copy = gemmi.read_structure(str(model))
    r = copy[0][0][0]
    del r[next(i for i, a in enumerate(r) if a.name == "P")]
    copy.make_mmcif_document().write_file(str(dest))
    with pytest.raises(ValueError, match="end groups differ"):
        _validate_frame(model, dest)
