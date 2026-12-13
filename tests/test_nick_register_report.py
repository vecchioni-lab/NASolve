import json
import re

from nasolve.nick_register_report import render_nick_register_report


def _payload(page):
    body = re.search(r'<script type="application/json" id="register-data">(.*?)</script>',
                     page, re.DOTALL).group(1)
    return json.loads(body)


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
