import copy
import math

import pytest

gemmi = pytest.importorskip("gemmi")
np = pytest.importorskip("numpy")
from nasolve.fixed_track_gap_density import FixedTrackGapMap
from nasolve.nick_catcher import scan_nicks
from tests.test_fixed_track_register import preview, triangle


def inputs(tmp_path, start=1, capped=False):
    paths = triangle(tmp_path, centre_start=start, terminal_phosphate=capped)
    mtz = gemmi.Mtz(with_base=True)
    mtz.spacegroup = gemmi.find_spacegroup_by_name("P 1")
    mtz.set_cell_for_all(gemmi.UnitCell(200, 200, 200, 90, 90, 90))
    mtz.add_dataset("test")
    mtz.add_column("DIFF", "F")
    mtz.add_column("PHI", "P")
    mtz.set_data(np.array([[0, 0, 7, 9, -63], [3, 0, 1, 21, 42], [0, 6, 1, 8, 4],
                           [9, 1, 0, 7, 25]], dtype=np.float32))
    mtz.update_reso()
    path = tmp_path / "diff.mtz"
    mtz.write_to_file(str(path))
    scan = scan_nicks(paths[0], path, amplitude="DIFF", phase="PHI")
    return paths[0], path, scan, preview(paths, start=start)


def test_registered_oh_gap_samples_each_oxygen_and_preserves_old_nick(tmp_path):
    model, mtz, scan, p = inputs(tmp_path, start=3)
    result = FixedTrackGapMap(model, mtz, scan).measure(p, None)
    new, old = result["target_centre_opening"], result["source_centre_opening"]
    assert new["O3_O5_A"] == pytest.approx(p["centre_cut"]["raw_O3_O5_A"])
    assert new["ends"]["O3"]["model"] == ["V", 101, "B"]
    assert new["ends"]["O5"]["model"] == ["V", 102, ""]
    assert old["ends"]["O5"]["model"] == ["V", 100, ""]
    assert old["points"]["source_P"] is None
    actual = next(r for r in scan["sites"] if (r["chain"], r["residue_number"]) == ("V", 102))
    assert new["points"]["source_P"]["sigma"] == pytest.approx(actual["p_sigma"], abs=1e-10)
    oxy = np.asarray([new["points"][name]["xyz_A"] for name in ("O3", "O5")])
    assert new["points"]["midpoint"]["xyz_A"] == pytest.approx(oxy.mean(axis=0))
    assert result["sticky_openings"] == [] and result["sticky_status"] == "unassessed"
    assert result["sticky_locations"]["opening_indices"] == []


def test_periodic_opening_uses_whole_target_image_and_inverse(tmp_path):
    model, mtz, scan, p = inputs(tmp_path, capped=True)
    def site(c, n):
        return {"chain": c, "residue_number": n, "insertion_code": ""}
    assignments = [{"end_id": c, "overhang_sites": [site(c, 1), site(c, 2)],
                    "terminal_pair": [site(c, 2), site(opp, 4)]}
                   for c, opp in (("A", "B"), ("C", "D"))]
    candidate = {"candidate_index": 0, "ends": ["A", "C"],
                 "target_image": {"operator_xyz": "x+1,y,z"}, "reciprocal_image": {"operator_xyz": "x-1,y,z"}}
    j = {"source_model": {"sha256": p["sources"]["model"]["sha256"]}, "target_centre_start": 1,
         "target_rod_to_source_rod": p["target_rod_to_source_rod"], "sticky_ends": {"status": "measured",
             "topostitch": {"source_model_sha256": p["sources"]["model"]["sha256"],
                            "coordinate_assessment": {"assignments": assignments},
                            "periodic_screening": {"candidates": [candidate]}}}}
    mapper = FixedTrackGapMap(model, mtz, scan)
    measured = mapper.measure(p, j)
    a, b = measured["sticky_openings"]
    assert measured["sticky_locations"]["opening_indices"] == [[0], [1]]
    assert a["end_pair"] == ["A", "C"] and b["end_pair"] == ["C", "A"]
    assert a["operator_on_O5"] == "x+1,y,z" and b["operator_on_O5"] == "x-1,y,z"
    assert a["points"]["O5"]["xyz_A"][0] - b["points"]["O5"]["xyz_A"][0] > 350
    assert a["points"]["source_P"] is None
    old_p = next(r for r in scan["sites"] if r["chain"] == "P" and r["residue_number"] == 100)
    assert b["points"]["source_P"]["sigma"] == pytest.approx(old_p["p_sigma"], abs=1e-9)
    for gap in (a, b):
        for key in ("lateral_plus_2A","lateral_minus_2A"):
            assert math.dist(gap["points"][key]["xyz_A"],gap["points"]["midpoint"]["xyz_A"]) == pytest.approx(2)
    shorter = copy.deepcopy(j)
    shorter["sticky_ends"]["topostitch"]["coordinate_assessment"]["assignments"][0]["terminal_pair"][1]["residue_number"] = 3
    result = mapper.measure(p, shorter)
    assert len(result["sticky_openings"]) == 1 and len(result["unmeasured_directions"]) == 1
    altered = copy.deepcopy(p)
    altered["sources"]["model"]["sha256"] = "0"*64
    with pytest.raises(ValueError, match="model"):
        mapper.measure(altered, j)
    mismatched = copy.deepcopy(j)
    mismatched["sticky_ends"]["topostitch"]["source_model_sha256"] = "0"*64
    with pytest.raises(ValueError, match="mate observations"):
        mapper.measure(p, mismatched)


def test_scan_binding_precedes_gap_read(tmp_path):
    model, path, scan, _ = inputs(tmp_path)
    scan["sources"]["coefficients"]["sha256"] = "0"*64
    with pytest.raises(ValueError, match="coefficients"):
        FixedTrackGapMap(model, path, scan)
