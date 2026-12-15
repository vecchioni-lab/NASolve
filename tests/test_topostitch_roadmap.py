"""Human progress IDs must remain distinct from code provenance and gate status."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import pytest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('willow_roadmap_audit',ROOT/'scripts/audit_topostitch_roadmap.py')
audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)


def ledger():return json.loads((ROOT/'docs/topostitch-roadmap.json').read_text())


def test_repeat_repair_separates_geometry_reach_and_native_recognition():
    data = ledger()
    jobs = {row["id"]: row for row in data["milestones"]}
    for milestone, number, key, measurements in (
        ("S08", 570, "E_3T18_FLANKS_AND_TIPS", ("3T18", "150", "48", "158")),
        ("S05", 571, "E_3T18_FIXED_C1_REACH", ("O5′", "2.046", "6.624")),
        ("S05", 572, "E_3T18_NATIVE_RECOGNITION", ("346", "358", "6.39")),
        ("S05", 573, "E_3T18_NATIVE_COVALENT", ("8,500", "13,094", "186")),
    ):
        assert key in jobs[milestone]["evidence"]
        item = data["evidence"][key]
        assert item["human_update"] == number
        assert all(term in item["result"] for term in measurements)
        assert item["artifacts"] and item["limitation"]
        guide = (ROOT / item["reference"].split("#")[0]).read_text(encoding="utf-8")
        assert "review-repeat" in guide and "--repair-radius" in guide
    assert "identity" in data["evidence"]["E_3T18_NATIVE_COVALENT"]["limitation"].lower()


def test_repeat_transfer_keeps_the_held_donor_and_the_unfinished_search_separate():
    data = ledger()
    task = next(row for row in data["milestones"] if row["id"] == "S08")
    key = "E_3T18_BORROWED_ARM_REPEAT"
    assert key in task["evidence"]
    item = data["evidence"][key]
    assert item["human_update"] == 569
    assert all(s in item["result"] for s in ("3T16", "3T17", "3T18", "1.131", "1,909", "141"))
    assert "refinement" in item["limitation"].lower()
    guide = (ROOT / item["reference"].split("#")[0]).read_text(encoding="utf-8")
    assert "nasolve premr compare-repeats" in guide and "nasolve premr borrow-bend" in guide
    assert "W569" in (ROOT / "docs" / "topostitch-roadmap.md").read_text(encoding="utf-8")


def test_arm_comparison_is_evidence_for_review_without_automatic_transfer():
    data = ledger()
    key = "E_BIRCH_ARM_ADVICE"
    task = next(row for row in data["milestones"] if row["id"] == "S08")
    assert key in task["evidence"]
    item = data["evidence"][key]
    assert {"3T17", "3T18", "7U3O", "9ZYW"} <= set(re.findall(r"\b[A-Z0-9]{4}\b", item["result"]))
    assert "advisory" in item["limitation"].lower()
    assert "private" in item["limitation"].lower()
    guide = ROOT / item["reference"].split("#")[0]
    assert "--compare-arms 3T17 3T18" in guide.read_text(encoding="utf-8")


def test_a2t7_outcome_tracks_physical_phosphates_without_closing_blind_control():
    data = ledger()
    example = next(row for row in data["benchmarks"] if row["id"] == "B08")
    key = "E_A2T7_CENTRE_REGISTER"
    assert key in data["evidence"]
    study = data["evidence"][key]
    assert key in next(row["evidence"] for row in data["milestones"] if row["id"] == "S02")
    assert example["fixed_site_cyclic_repartition"]["rigid_body_rotation"] is False
    assert "M115" in study["result"] and "7U3O" in study["result"]
    assert "independent" in study["limitation"].lower()
    guide = ROOT / study["reference"].split("#")[0]
    text = guide.read_text(encoding="utf-8")
    for shift, first in enumerate((101, 115, 108)):
        # A 7-residue phase on a 21-residue cycle. The writer always starts at M1.
        names = [f"M{1 + (site - first) % 21}" for site in (101, 108, 115)]
        assert "| " + " | ".join([f"{120*shift}°", f"M{first}", *names]) + " |" in text
    assert guide.name in (ROOT / "docs/p1-register-walkthrough.md").read_text(encoding="utf-8")
    assert guide.name in (ROOT / "docs/campaign-model-roadmap.md").read_text(encoding="utf-8")


def test_evidence_points_to_existing_sections_in_a_public_checkout():
    sections = {}
    for item in ledger()["evidence"].values():
        name, _, fragment = item["reference"].partition("#")
        if not fragment:
            continue
        if name not in sections:
            text = (ROOT / name).read_text(encoding="utf-8")
            headings = re.findall(r"^#{1,6} (.+)$", text, re.M)
            sections[name] = {re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                              for title in headings}
            sections[name].update(re.findall(r'<a (?:id|name)="([^"]+)"', text))
        assert fragment in sections[name], item["reference"]


def test_private_reviews_are_labels_in_the_public_guide():
    text = (ROOT / "docs/topostitch-periodic.md").read_text(encoding="utf-8")
    assert not re.findall(r"\]\((?:\.\./)+ScienceCheckouts/[^)]+\)", text)


def test_end_reconstruction_keeps_the_observed_control_and_automation_separate():
    roadmap = ledger()
    plan = roadmap["sticky_end_router_plan"]["oblique_anti_pair"]
    assert plan["status"] == "QUEUED_NOT_IMPLEMENTED"
    assert plan["enabled_by_default"] is False
    assert plan["jobs"] and set(plan["jobs"]) <= {r["id"] for r in roadmap["milestones"]}
    assert plan["reference"].split("#")[1] == "rebuild-an-oblique-sticky-end-with-both-bases-anti-queued"
    assert {"parent", "planes_and_distances", "half_turn"} <= set(plan["controls"])
    for key in plan["evidence"]:
        assert roadmap["evidence"][key]["limitation"]
    assert {"repair", "retain_parent", "abstain"} == set(plan["qualification_cases"])


def test_cyclic_comparison_does_not_imply_repartition_or_adoption():
    data = ledger()
    item = next(row for row in data["benchmarks"] if row["id"] == "B08")
    plan = item["fixed_site_cyclic_repartition"]
    assert plan["status"] == "FIXED_SLOTS_IMPLEMENTED_REPARTITION_OPEN"
    assert plan["assignments"] == [0, 120, 240]
    assert not plan["rigid_body_rotation"] and not plan["opposite_face"]
    assert plan["rank_review"] and not plan["automatic_seed"]
    assert not plan["automatic_adoption"] and not plan["unequal_rail_recovery"]
    assert data["evidence"][plan["evidence"]]["limitation"]
    assert (ROOT / plan["reference"].split("#")[0]).is_file()


def test_human_view_leads_with_number_and_links_exact_provenance():
    value=ledger();audit.validate(value);rendered=audit.render(value)
    assert f"Current update: W{value['human_updates']['current']}" in rendered
    assert f"Next: W{value['human_updates']['next']}" in rendered
    assert 'at code `' not in rendered
    item=dict(code_commit='a'*40,human_update=value['human_updates']['current'])
    assert audit.human_audit(item)==f"[W{item['human_update']}](https://github.com/vecchioni-lab/NASolve/commit/{'a'*40})"
    assert 'earlier history is not renumbered' in rendered


@pytest.mark.parametrize('fault',['duplicate','gap','next','boolean','unknown_reference','unfinished_history','unbound_record'])
def test_invalid_or_ambiguous_progress_numbers_are_rejected(fault):
    value=ledger();updates=value['human_updates'];entries=updates['entries']
    if fault=='duplicate':entries.append(deepcopy(entries[-1]))
    elif fault=='gap':entries[-1]['number']+=1
    elif fault=='next':updates['next']+=1
    elif fault=='boolean':entries[-1]['number']=True
    elif fault=='unknown_reference':value['milestones'][0]['last_audit']['human_update']=updates['next']
    elif fault=='unbound_record':entries[-1].update(state='RECORDED',code_commit=None)
    else:
        entries[0].update(state='IN_PROGRESS',code_commit=None)
        entries.append(dict(number=updates['next'],title='Later update',state='RECORDED',code_commit='b'*40))
        updates['current']+=1;updates['next']+=1
    with pytest.raises(ValueError):audit.validate(value)


def test_roadmap_check_detects_stale_figure_without_overwriting_it(tmp_path, monkeypatch, capsys):
    figure = tmp_path / 'willow-pine-timeline.svg'
    figure.write_text('<svg>older review</svg>')
    monkeypatch.setattr(audit, 'FIGURE', figure, raising=False)
    monkeypatch.setattr(sys, 'argv', ['audit_topostitch_roadmap.py', '--check'])
    with pytest.raises(SystemExit) as exc:
        audit.main()
    assert exc.value.code == 2
    assert figure.name in capsys.readouterr().err
    assert figure.read_text() == '<svg>older review</svg>'


def test_roadmap_write_keeps_editable_figure_in_step(tmp_path, monkeypatch):
    human = tmp_path / 'topostitch-roadmap.md'
    figure = tmp_path / 'willow-pine-timeline.svg'
    monkeypatch.setattr(audit, 'HUMAN', human)
    monkeypatch.setattr(audit, 'FIGURE', figure, raising=False)
    monkeypatch.setattr(sys, 'argv', ['audit_topostitch_roadmap.py', '--write'])
    audit.main()
    assert figure.read_bytes() == (ROOT / 'docs/figures' / figure.name).read_bytes()
    data = ledger()
    updates = data['human_updates']
    # Simulate the next audit even if the checkout already has an open entry.
    if updates['entries'][-1]['state'] == 'IN_PROGRESS':
        updates['entries'][-1].update(state='RECORDED', code_commit='a' * 40)
    updates['entries'].append(dict(number=updates['next'], state='IN_PROGRESS',
                                   title='Future audit', code_commit=None))
    updates['current'] += 1
    updates['next'] += 1
    next(row for row in data['milestones'] if row['id'] == 'S06')['status'] = 'DEFERRED'
    source = tmp_path / 'topostitch-roadmap.json'
    source.write_text(json.dumps(data))
    monkeypatch.setattr(audit, 'SOURCE', source)
    audit.main()
    label = f"W{updates['current']}"
    assert label in human.read_text()
    root = ET.parse(figure).getroot()
    assert label in ''.join(root.itertext())
    stage = root.find(".//{*}g[@id='S06']")
    assert stage is not None
    assert 'S06 · deferred' in [node.text for node in stage.findall('.//{*}text')]
