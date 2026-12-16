import json
import re

from nasolve.nick_register_report import render_nick_register_report


def _payload(page):
    body = re.search(r'<script type="application/json" id="register-data">(.*?)</script>',
                     page, re.DOTALL).group(1)
    return json.loads(body)


def test_named_sticky_segments_group_only_coincident_directed_endpoints():
    # The first two straddle a six-decimal rounding boundary; the third is
    # close to the second but more than 1e-6 Å from the first.
    points = [(0.49e-6, 3), (1.39e-6, 3), (2.19e-6, 3),
              (3, 0.49e-6), (0.49e-6, 4), (10, 13)]
    gaps = []
    for i, (o3, o5) in enumerate(points):
        gaps.append({"end_pair": [str(i), "X"], "ends": {"O3": {"model": ["A", 4, ""]},
                     "O5": {"model": ["B", 1, ""]}}, "operator_on_O5": "x,y,z",
                     "points": {"O3": {"xyz_A": [o3, 0, 0]}, "O5": {"xyz_A": [o5, 0, 0]}},
                     "O3_O5_A": abs(o5 - o3)})
    # A v1 packet written before the additive summary can still be displayed.
    scan = {"threshold_sigma": 3, "sites": [], "unscored_sites": []}
    case = {"label": "test", "status": "measured", "opening_density": {"sticky_openings": gaps}}
    page = render_nick_register_report(scan, [case])
    shown = _payload(page)["candidates"][0]
    assert shown["stickyLocations"]["opening_indices"] == [[0, 1], [2], [3], [4], [5]]
    assert shown["stickyLocations"]["tolerance_A"] == 1e-6
    assert len(shown["openings"]) == 6
    assert [o["location"] for o in shown["openings"]] == [1, 1, 2, 3, 4, 5]
    assert 'id="sticky-location-count"' in page


def test_author_phosphate_and_proposed_end_share_a_physical_site():
    scan = {"threshold_sigma": 3, "sites": [
        {"chain": "X", "residue_number": 201, "insertion_code": "A", "altloc": "",
         "p_xyz_A": [3, 1, 2], "rank": 1, "p_sigma": -3.8, "negative_at_p": True}],
        "unscored_sites": [{"chain": "Y", "residue_number": 4, "insertion_code": "",
                            "altloc": "", "reason": "P_not_modeled"}]}
    sites = []
    for source, target, auth, group, xyz in (
            (["L", 8], ["C", 4], ["X", 201, "A"], False, [2, 1, 2]),
            (["R", 7], ["C", 5], ["Y", 4, ""], True, [7, 5, 6])):
        sites.append({"target_linear": ["C", len(sites) + 1], "target_drawing": target,
                      "source_drawing": source, "model": auth, "old_base": "C",
                      "target_base": "T", "target_phosphate": group, "C1_A": xyz,
                      "old_track": [source[0], "B", source[1]], "altloc": ""})
    link = {"model_sites": [s["model"] for s in sites], "conserved": False,
            "crossover": True, "raw_O3_O5_A": 7.1}
    preview = {"sites": sites, "directed_edges": [link], "removed_edges": [],
               "centre": "C", "centre_cut": dict(link, model_sites=list(reversed(link["model_sites"]))),
               "changed_bases": 2, "target_centre_start": 4, "five_prime_sites": {}}
    candidates = [{"label": "Ordered cut", "status": "SEED_FOR_GEOMETRY_REVIEW",
                   "preview": preview, "links": {"Seed coordinates": "candidates/rebuilt/seed.cif"}}]
    page = render_nick_register_report(scan, candidates)
    data = _payload(page)
    assert data["flags"][0]["xyz"] == [3, 1, 2]
    fields = data["candidates"][0]
    assert fields["sites"][0]["author"] == "X 201A"
    assert fields["sites"][0]["xyz"] == [2, 1, 2]
    assert fields["sites"][0]["end"] == "5′ OH"
    assert fields["sites"][1]["end"] is None
    assert fields["sites"][1]["readings"] == []
    assert fields["edges"] == [[0, 1, "new", 7.1]]
    assert fields["cut"] == [1, 0]
    assert 'id="register-canvas"' in page
    assert "Strand crossings" in page and "target crossovers retain" not in page
    assert "X 201A" in page and "candidates/rebuilt/seed.cif" in page


def test_refusal_and_file_names_render_as_inert_text():
    label = '</script><img src=x onerror=alert(1)>'
    cases = [{"label": label, "status": "INAPPLICABLE_TRACKS", "reason": "Two missing slots",
              "links": {"safe": "candidate/preview.json", "remote": "//x.invalid",
                        "escape": "../file", "encoded": "%2e%2e/unsafe",
                        "script": "javascript:alert(1)"}}]
    page = render_nick_register_report({"sites": [], "unscored_sites": [], "threshold_sigma": 3}, cases)
    case = _payload(page)["candidates"][0]
    assert case["sites"] == [] and case["reason"] == "Two missing slots"
    assert case["links"] == {"safe": "candidate/preview.json"}
    assert label not in page and case["label"] == label


def test_shared_and_alternative_phosphates_match_selected_conformer():
    scan = {"sites": [], "unscored_sites": [], "threshold_sigma": 3}
    for n, alt in enumerate(("", "A", "B"), 1):
        scan["sites"].append({"chain": "R", "residue_number": 5, "insertion_code": "",
                              "altloc": alt, "rank": n, "p_sigma": -4.0, "p_xyz_A": [n, 0, 0],
                              "negative_at_p": True})
    site = {"target_linear": ["M", 1], "target_drawing": ["M", 3], "source_drawing": ["K", 9],
            "model": ["R", 5, ""], "altloc": "B", "C1_A": [0, 0, 0], "old_base": "A",
            "target_base": "A", "target_phosphate": True, "old_track": ["K", "A", 9]}
    p = {"sites": [site], "directed_edges": [], "removed_edges": [], "centre": "M",
         "centre_cut": {"model_sites": [site["model"], site["model"]]}, "changed_bases": 0}
    data = _payload(render_nick_register_report(scan, [{"label": "P-capped", "status": "preview",
                                                        "preview": p, "links": {}}]))
    shown = data["candidates"][0]["sites"][0]
    assert shown["end"] == "5′ phosphate"
    assert [r["rank"] for r in shown["readings"]] == [1, 3]


def test_lowest_at_atom_is_navigable_without_a_contour_flag():
    site = {"target_linear": ["G", 2], "target_drawing": ["G", 2], "source_drawing": ["G", 2],
            "model": ["E", 20, ""], "altloc": "", "C1_A": [1, 2, 3], "old_base": "A",
            "target_base": "A", "target_phosphate": True, "old_track": ["A", "B", 4]}
    scan = {"threshold_sigma": 3, "unscored_sites": [], "sites": [
        {"chain": "E", "residue_number": 20, "insertion_code": "", "altloc": "",
         "p_xyz_A": [2, 2, 3], "rank": 1, "p_sigma": -1.70, "negative_at_p": False,
         "local_negative_peak": {"sigma": -3.1, "distance_from_P_A": 1.5}}]}
    page = render_nick_register_report(scan, [{"label": "input", "status": "preview",
                                               "preview": {"sites": [site]}}])
    data = _payload(page)
    assert data["flags"] == [] and data["threshold"] == 3
    reading, = data["candidates"][0]["sites"][0]["readings"]
    assert (reading["rank"], reading["sigma"], reading["flag"]) == (1, -1.70, False)
    assert (reading["trough"], reading["offset"]) == (-3.1, 1.5)
    assert 'id="p-rank"' in page and 'id="lowest-p"' in page
    assert "No modelled P crossed" in page
