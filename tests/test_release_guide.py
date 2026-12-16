"""Keep the public workflow examples usable as the CLI evolves."""
import argparse
from importlib import import_module
import json
from pathlib import Path
import re
import sys

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib

import pytest

from nasolve import __version__
from nasolve.cli import build_parser

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["scripts"]
GUIDE = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))


def _entry_point(name):
    module, function = SCRIPTS[name].split(":")
    return getattr(import_module(module), function)


def test_guide_covers_every_console_script():
    listed = GUIDE["install"]["entry_points"]
    assert sorted(listed) == sorted(SCRIPTS)
    assert {w["argv"][0] for w in GUIDE["workflows"].values()} == set(SCRIPTS)


@pytest.mark.parametrize("entry", SCRIPTS)
def test_console_script_help(entry, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [entry, "--help"])
    with pytest.raises(SystemExit) as exit_info:
        _entry_point(entry)()
    assert exit_info.value.code == 0
    assert "usage:" in capsys.readouterr().out.lower()


def test_released_commands_and_guide_paths(monkeypatch):
    assert GUIDE["nasolve_version"] == __version__
    build_parser().parse_args(GUIDE["install"]["check_argv"][1:])

    # The standalone commands construct their parsers inside main(). Let the
    # actual parser validate the example, then stop before opening any input.
    class Parsed(Exception):
        pass

    parse = argparse.ArgumentParser.parse_args

    def parse_only(parser, *args, **kwargs):
        parse(parser, *args, **kwargs)
        raise Parsed

    monkeypatch.setattr(argparse.ArgumentParser, "parse_args", parse_only)
    for key, workflow in GUIDE["workflows"].items():
        path, _, anchor = workflow["guide"].partition("#")
        document = ROOT / path
        assert document.is_file(), key
        if anchor:
            headings = re.findall(r"^#{1,6} (.+)$", document.read_text(encoding="utf-8"), re.M)
            assert anchor in {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}, key
        for field in ("argv", "reopen_argv"):
            if field in workflow:
                entry, *arguments = workflow[field]
                assert entry in GUIDE["install"]["entry_points"], key
                with pytest.raises(Parsed):
                    _entry_point(entry)(arguments)


def test_guide_sends_the_reviewed_arm_to_search_preparation():
    workflows = GUIDE["workflows"]
    parser = build_parser()
    bend = workflows["pre_mr_bend_body"]
    made = parser.parse_args(bend["argv"][1:])
    checked = parser.parse_args(bend["reopen_argv"][1:])
    submitted = parser.parse_args(workflows["pre_mr_bent_search"]["argv"][1:])
    assert made.parts == checked.parts == submitted.parts
    assert made.out == checked.bend
    assert submitted.bent_body == [[made.body, str(checked.bend)]]


def test_measured_bend_guide_keeps_a_complete_design_repeat():
    parser = build_parser()
    workflows = GUIDE["workflows"]
    shape = workflows["pre_mr_borrow_bend"]
    made = parser.parse_args(shape["argv"][1:])
    checked = parser.parse_args(shape["reopen_argv"][1:])
    trial = parser.parse_args(workflows["pre_mr_borrow_repeat"]["argv"][1:])
    assert made.parts == checked.parts == trial.parts
    assert made.target_span == [12, 18] and made.source_start == 12
    assert made.out == checked.bend
    assert trial.asu_repeat and not trial.paired_core
    assert trial.bent_body == [[made.body, str(made.out)]]
    pair = workflows["pre_mr_repeat_comparison"]
    compare, check = (parser.parse_args(pair[key][1:]) for key in ("argv", "reopen_argv"))
    assert compare.bent == check.bent == trial.out
    assert compare.straight == check.straight
    assert compare.straight_run == check.straight_run == 1
    assert compare.bent_run == check.bent_run == 1
    assert compare.out == check.check


def test_repeat_review_guide_follows_the_export_and_keeps_each_trial():
    workflows = GUIDE["workflows"]
    parser = build_parser()
    source = parser.parse_args(workflows["pre_mr_expand_repeat"]["argv"][1:])
    review = workflows["pre_mr_repeat_review"]
    made, check = (parser.parse_args(review[k][1:]) for k in ("argv", "reopen_argv"))
    assert made.packet == check.packet == source.packet
    assert made.expansion == check.expansion == source.out
    assert made.out == check.check
    assert made.trial == check.trial == [["Edited", "EDITED.cif"]]
    guide = (ROOT / "docs/pre-mr-models.md").read_text()
    assert "python -m pip install '.[topology-fit]'" in guide
    assert "nasolve premr review-repeat --help" in guide


def test_repeat_reach_example_keeps_its_radius_and_frozen_trial_on_reopen():
    parser = build_parser()
    workflows = GUIDE["workflows"]
    example = workflows["pre_mr_repeat_reach"]
    ordinary = parser.parse_args(workflows["pre_mr_repeat_review"]["argv"][1:])
    made, replay = (parser.parse_args(example[key][1:]) for key in ("argv", "reopen_argv"))
    assert ordinary.repair_radius is None
    assert made.repair_radius == replay.repair_radius == 2
    assert made.trial == replay.trial == ordinary.trial
    assert made.expansion == replay.expansion == ordinary.expansion
    assert made.packet == replay.packet == ordinary.packet
    assert made.out == replay.check and made.out != ordinary.out
    guide = (ROOT / example["guide"].split("#")[0]).read_text(encoding="utf-8")
    assert all(" ".join(example[key]) in guide for key in ("argv", "reopen_argv"))


def test_guide_reopens_the_paired_preparation_it_created():
    workflows = GUIDE["workflows"]
    request = workflows["paired_end_request"]["argv"]
    root = request[request.index("--out") + 1]
    prepare = workflows["paired_end_preparation"]
    command = prepare["argv"]
    assert command[command.index("--request") + 1] == f"{root}/request.json"
    assert command[command.index("--anchor") + 1] == f"INPUT={root}"
    assert prepare["reopen_argv"] == [command[0], "inspect", command[command.index("--out") + 1]]


def test_documented_sticky_end_inspection(tmp_path, capsys):
    pytest.importorskip("gemmi")
    from nasolve.topostitch_inspect import main
    from .test_topostitch_inspect import inputs

    guide = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))
    entry, *arguments = guide["workflows"]["sticky_end_candidates"]["argv"]
    assert entry == "nasolve-topostitch-inspect"
    model, manifest, _ = inputs(tmp_path)
    paths = {"MODEL.pdb": str(model), "ENDS.json": str(manifest)}
    assert main([paths.get(arg, arg) for arg in arguments]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["periodic_screening"]["candidates"]
    assert result["changes"] == []


def test_documented_sulfur_link_inspection(tmp_path, capsys):
    pytest.importorskip("gemmi")
    from nasolve.cli import main
    from .test_cif_sulfur_links import inputs

    guide = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))
    workflow = guide["workflows"]["sulfur_link_measurement"]
    model, source = inputs(tmp_path)
    arguments = {"MODEL.cif": str(model), "SOURCE_COMPONENT.cif": str(source), "CODE": "PDU"}
    assert main([arguments.get(word, word) for word in workflow["argv"][1:]]) == 0
    site, = json.loads(capsys.readouterr().out)["sites"]
    assert site["status"] == "MEASURED"
    assert len(site["angles_deg"]) == 6


def test_native_link_reviews_have_distinct_receivers():
    workflows = GUIDE["workflows"]
    checkpoint = workflows["refined_checkpoint_links"]
    assert checkpoint["argv"][:3] == ["nasolve", "cif-doctor", "assess"]
    assert {"--run", "--checkpoint", "--refined-links"} <= set(checkpoint["argv"])
    parsed = build_parser().parse_args(checkpoint["argv"][1:])
    assert parsed.run and parsed.checkpoint and parsed.refined_links
    standalone = workflows["drawn_bond_verification"]["argv"]
    assert standalone[:2] == ["nasolve-register-doctor", "verify-bonds"]
    assert "--run" not in standalone
    assert any(path.endswith(".geo") for path in standalone)


def test_drawing_walkthrough_accounts_for_each_installed_tool():
    guide = (ROOT / GUIDE["workflows"]["drawing_campaign_to_coot"]["guide"]).read_text(encoding="utf-8")
    section = guide.split("## Find the next command\n", 1)[-1].split("\n## ", 1)[0]
    assert set(re.findall(r"`(nasolve(?:-[a-z-]+)?)`", section)) == set(SCRIPTS)


def test_drawing_guide_checks_triangle_export_before_starting_a_campaign():
    guide = (ROOT / GUIDE["workflows"]["drawing_campaign_to_coot"]["guide"]).read_text(encoding="utf-8")
    preflight, export = guide.split("naprep pairs PROJECT DESIGN DRAWING.pptx", 1)
    assert "naprep pairs --help" in preflight and "--triangle" in preflight
    assert "v0.3.0" in preflight and "scaffold-pairs" in preflight
    assert "naprep.pair-register/2" in preflight and "tensegrity_triangle" in preflight
    assert "drawing.triangle_register" in preflight and "equivalent_starts" in preflight
    assert re.search(r"NAPrep\.git@[0-9a-f]{40}\b", preflight)
    assert export.startswith(" --triangle --out pairs.json")


def test_drawing_rank_handoff_keeps_the_prepared_inputs_and_review_outcomes_visible():
    guide = (ROOT / GUIDE["workflows"]["drawing_campaign_to_coot"]["guide"]).read_text(encoding="utf-8")
    export = re.search(r"^naprep pairs .* --out (\S+)$", guide, re.M)
    assert export
    section = guide.split("## Carry a complete rank into refinement\n", 1)[1].split("\n## ", 1)[0]
    for text in ("nasolve.txt", "mode = nonstandard", "Data_1*.cif", "summary.html",
                 "CONFIRMED_WRITTEN_BACKBONE", "REVIEW_NATIVE_GRAPH",
                 "REVIEW_UNREGISTERED_GRAPH", "REVIEW_NATIVE_PROVENANCE"):
        assert text in section
    assert re.findall(r"^nasolve-register-doctor assess \S+ (\S+) ", section, re.M) == [export[1]] * 2


def test_cyclic_review_is_discoverable_from_campaign_and_standalone():
    routes = GUIDE["workflows"]
    example = routes["fixed_site_cyclic_review"]
    assert example["argv"][0] == "nasolve-register-preview"
    assert {"--cyclic", "--centre-start", "--json"} <= set(example["argv"])
    assert example["mode"] == "inspection"
    assert example["argv"][-3:] == ["--json", "--out", "comparison.json"]
    assert example["reopen_argv"] == [*example["argv"][:-3], "--html", "--out", "arms.html"]
    chapter, section = example["guide"].split("#")
    assert "## " + section.replace("-", " ").capitalize() in (ROOT / chapter).read_text()
    assert "cyclic" in routes["drawing_campaign_to_coot"]["result"]


def test_preserve_the_comparison_when_constructing_a_cyclic_seed():
    routes = GUIDE["workflows"]
    preview = routes["fixed_site_cyclic_review"]["argv"]
    choice = routes["fixed_site_checked_seed"]
    command = choice["argv"]
    assert command[:4] == ["nasolve-register-seed", *preview[1:4]]
    assert command[command.index("--centre-start") + 1] == preview[preview.index("--centre-start") + 1]
    assert {"--comparison", "--rod-shift", "--out"} <= set(command)
    assert choice["reopen_argv"] == [*command[:-2], "--inspect", command[-1], "--json"]
    chapter, section = choice["guide"].split("#")
    text = (ROOT / chapter).read_text().split("## " + section.replace("-", " ").capitalize() + "\n", 1)[1]
    assert "--comparison" in text and "comparison-link.json" in text
    assert "--comparison" not in routes["fixed_track_register_seed"]["argv"]


def test_drawing_campaign_and_replay_are_discoverable_from_the_user_guide():
    guide = json.loads((ROOT / "docs/current-behavior.json").read_text())
    route = guide["workflows"]["drawing_campaign_to_coot"]
    parser = build_parser()
    first = parser.parse_args(route["argv"][1:])
    replay = parser.parse_args(route["reopen_argv"][1:])
    assert first.build_whole_on_fallback and first.review_ranks and first.max_new_searches == 0
    assert replay.review_ranks and replay.max_new_searches == 0
    assert route["guide"] in (ROOT / "README.md").read_text()
    assert Path(route["guide"]).name in (ROOT / "docs/README.md").read_text()


def test_campaign_has_a_preparation_only_fork_before_search():
    parser = build_parser()
    stage, repeat = GUIDE["routes"]["campaign"]["examples"][:2]
    assert stage == "drawing_campaign_to_coot"
    example = GUIDE["workflows"][repeat]
    one = parser.parse_args(example["argv"][1:])
    assert one.pre_mr_action == "prepare-repeat" and one.centre == "G"
    assert one.packet == Path("CAMPAIGN/placements/cases/CASE/duplexes")
    assert one.observed_mtz is None
    verify = parser.parse_args(example["reopen_argv"][1:])
    assert verify.pre_mr_action == "verify" and verify.packet == one.out
    assert "independent" in example["result"] and "three" in example["result"]


def test_donor_arm_comparison_and_privacy_are_available_in_command_guide():
    workflows = json.loads((ROOT / "docs/current-behavior.json").read_text())["workflows"]
    parser = build_parser()
    compare = workflows["compare_birch_arms"]
    read = parser.parse_args(compare["argv"][1:])
    view = parser.parse_args(compare["reopen_argv"][1:])
    assert read.compare_arms == view.compare_arms == ["3T17", "3T18"]
    assert read.json and view.html
    assert compare["reopen_argv"][-3:] == ["--html", "--out", "donor-arms.html"]
    review = workflows["campaign_donor_review"]
    before = parser.parse_args(review["argv"][1:])
    paused = parser.parse_args(review["reopen_argv"][1:])
    assert before.max_new_searches == paused.max_new_searches == 0
    assert before.birch_donor == [["TEMPLATE_COLLECTION", "3T17"]]
    assert paused.private_donors is False
    assert compare["guide"] in (ROOT / "README.md").read_text()


def test_stitch_limit_guide_never_sets_a_movement_allowance_or_refinement():
    entry = GUIDE["workflows"]["pre_mr_stitch_window"]
    parser = build_parser()
    first, second = (parser.parse_args(entry[k][1:]) for k in ("argv", "reopen_argv"))
    assert entry["mode"] == "inspection"
    assert first.pre_mr_action == second.pre_mr_action == "review-repeat"
    assert first.out == second.check and first.trial == second.trial
    assert first.stitch_max == second.stitch_max == 6.0
    assert first.repair_radius is second.repair_radius is None


def test_triangle_route_uses_the_reviewed_order_and_all_three_axes():
    parser = build_parser()
    cards = GUIDE["workflows"]

    def parse(key):
        return parser.parse_args(cards[key]["argv"][1:])

    layout = parse("pre_mr_layout")
    assert layout.axis == ["B", "D", "F"]
    parts, whole = parse("pre_mr_parts"), parse("whole_triangle_pre_mr")
    assert parts.layout == whole.design == layout.out / "layout.json"
    assert parts.target_sequences == whole.target_sequences == layout.out / "target.txt"
    assert parts.out == parse("pre_mr_design_repeat").parts
    assert "each premr command" in cards["pre_mr_repeat_readback"]["result"]


def test_birch_route_keeps_the_straight_control_and_both_search_budgets():
    keys = GUIDE["routes"]["birch"]["examples"]
    parser = build_parser()

    def commands(key):
        assert key in keys
        card = GUIDE["workflows"][key]
        return [parser.parse_args(card[field][1:]) for field in ("argv", "reopen_argv")]

    straight, verify = commands("pre_mr_straight_repeat")
    curved, _ = commands("pre_mr_borrow_repeat")
    a, b = commands("pre_mr_matched_runs")
    compare, _ = commands("pre_mr_repeat_comparison")
    assert straight.parts == curved.parts
    assert straight.asu_repeat == curved.asu_repeat
    assert straight.work_mtz == curved.work_mtz
    assert straight.keep_placements == curved.keep_placements
    assert not straight.bent_body and curved.bent_body
    assert straight.out == verify.packet == a.packet == compare.straight
    assert curved.out == b.packet == compare.bent
    assert a.timeout == b.timeout and a.timeout > 0
    assert a.fixed_space_group == b.fixed_space_group
