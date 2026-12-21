"""The offline page must agree with the argument lists checked by the release guide."""
import html
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/render_command_guide.py"


def test_command_page_covers_every_example_and_reopen(tmp_path):
    source = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))
    path = tmp_path / "command guide.html"
    args = [sys.executable, str(SCRIPT), "--out", str(path)]
    subprocess.run(args, cwd=tmp_path, check=True)
    page = path.read_text(encoding="utf-8")
    assert str(ROOT) not in page and "fetch(" not in page
    assert page.count("<article ") == len(source["workflows"])
    for key, row in source["workflows"].items():
        start = page.index(f'<article id="{key}"')
        card = html.unescape(page[start:page.index("</article>", start)])
        assert row["result"] in card
        assert row["guide"] in card
        commands = re.findall(r"<code>(.+?)</code>", card)
        assert [shlex.split(c) for c in commands] == [
            row[k] for k in ("argv", "reopen_argv") if k in row
        ]
    assert subprocess.run(args, cwd=tmp_path).returncode != 0
    assert path.read_text(encoding="utf-8") == page


def test_moved_guide_has_local_references_and_escaped_examples(tmp_path):
    checkout = tmp_path / "original"
    (checkout / "scripts").mkdir(parents=True)
    (checkout / "docs").mkdir()
    # Both the checkout launcher and the installed CLI use one standard-library renderer.
    package = checkout / "src/nasolve"
    package.mkdir(parents=True)
    for name in ("__init__.py", "command_guide.py"):
        (package / name).write_bytes((ROOT / "src/nasolve" / name).read_bytes())
    for file in [SCRIPT, SCRIPT.with_suffix(".html")]:
        (checkout / "scripts" / file.name).write_bytes(file.read_bytes())
    example = {
        "argv": ["nasolve", "example", "A's model", "</code><script>bad()</script>"],
        "result": "Show A & B", "mode": "inspection",
        "guide": "docs/look here.md#sites",
    }
    (checkout / "docs/look here.md").write_text("# Sites")
    (checkout / "docs/current-behavior.json").write_text(json.dumps({
        "workflows": {"two_bases": example},
        "install": {"entry_points": ["nasolve"]},
    }))
    subprocess.run([sys.executable, "scripts/render_command_guide.py", "--out", "guide.html"],
                   cwd=checkout, check=True)
    moved = checkout.rename(tmp_path / "moved")
    page = (moved / "guide.html").read_text(encoding="utf-8")
    assert "bad()</script>" not in page and "Show A &amp; B" in page
    assert 'href="docs/look%20here.md#sites"' in page
    assert str(checkout) not in page and not checkout.exists()
    assert shlex.split(html.unescape(re.search(r"<code>(.+?)</code>", page)[1])) == example["argv"]


def test_installed_guide_routes_are_searchable_and_preserve_other_files(tmp_path, monkeypatch, capsys):
    from nasolve.cli import main
    monkeypatch.chdir(tmp_path)
    assert main(["guide"]) == 0
    tasks = capsys.readouterr().out
    assert "nasolve guide --route repeat" in tasks
    assert "nasolve guide --route bonds" in tasks
    assert main(["guide", "--route", "bonds"]) == 0
    bonds = capsys.readouterr().out
    assert "nasolve-register-doctor verify-bonds" in bonds
    assert "nasolve cif-doctor assess" in bonds
    assert "REVIEW_NATIVE_GRAPH" in bonds and "CONFIRMED_WRITTEN_BACKBONE" in bonds
    assert main(["guide", "verify-bonds"]) == 0
    assert "nasolve-register-doctor verify-bonds" in capsys.readouterr().out
    assert main(["guide", "no-such-task"]) == 2
    html_path = tmp_path / "page.html"
    assert main(["guide", "--route", "repeat", "--html", str(html_path)]) == 0
    before = html_path.read_bytes()
    assert str(ROOT).encode() not in before and b'fetch(' not in before
    assert b"CHECK_ASU_COVERAGE" in before and b"REVIEW_BACKBONE_PATHS" in before
    assert main(["guide", "--html", str(html_path)]) == 2
    assert html_path.read_bytes() == before
    assert list(tmp_path.iterdir()) == [html_path]


def test_every_route_uses_real_cards_including_optional_checks(capsys):
    from nasolve.cli import main
    data = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))
    for key, route in data["routes"].items():
        assert main(["guide", "--route", key]) == 0
        screen = capsys.readouterr().out
        assert route["title"] in screen
        for card in route["examples"]:
            row = data["workflows"][card]
            for field in ("argv", "reopen_argv"):
                if field in row:
                    assert shlex.join(row[field]) in screen


def test_rank_route_follows_only_the_inspected_file():
    from nasolve.command_guide import _catalogue
    cards = _catalogue()["workflows"]
    pose = cards["pre_mr_placement_pose"]["argv"]
    receive = cards["pre_mr_chosen_rank_handoff"]["argv"]
    assert pose[3] == receive[3]
    for option in ("--run", "--rank"):
        assert pose[pose.index(option) + 1] == receive[receive.index(option) + 1]
    method = "docs/register-doctor.md#check-what-refinement-actually-bonded"
    assert cards["drawn_bond_verification"]["guide"] == method
    assert cards["refined_checkpoint_links"]["guide"] == method


def test_register_route_uses_the_created_ledger_and_saved_comparison():
    from nasolve.command_guide import _catalogue
    cards = _catalogue()["workflows"]
    writer = cards["fixed_track_ledger"]["argv"]
    ledger = writer[writer.index("--output") + 1] + "/ledger.json"
    preview = cards["fixed_site_cyclic_review"]
    for key in ["fixed_site_cyclic_review", "fixed_site_checked_seed"]:
        for field in ("argv", "reopen_argv"):
            assert cards[key][field][1:3] == [writer[1], ledger]
    choice = cards["fixed_site_checked_seed"]["argv"]
    assert choice[choice.index("--comparison") + 1] in preview["result"]
    assert ledger in cards["nick_register_comparison"]["argv"]


def test_guide_distinguishes_policy_changes_and_html_from_reopening(capsys, tmp_path):
    from nasolve.cli import main
    path = tmp_path / "campaign.html"
    assert main(["guide", "--route", "campaign"]) == 0
    screen = capsys.readouterr().out
    assert main(["guide", "--route", "campaign", "--html", str(path)]) == 0
    page = html.unescape(path.read_text())
    for flag, action in [("--no-private-donors", "Turn off private donors"),
                         ("--cyclic --html", "Save the HTML view")]:
        # Read the action immediately above this command on both surfaces.
        assert action in screen.split(flag)[0].splitlines()[-2]
        assert action in page.split(flag)[0].rsplit("<small>", 1)[1]
    assert "Reopen\n  nasolve campaign premr CAMPAIGN --max-new-searches 0 --review-ranks" in screen


def test_dohu_keeps_one_run_and_child_through_both_inspections(tmp_path, monkeypatch, capsys):
    from nasolve.cli import main
    from nasolve.command_guide import _catalogue

    monkeypatch.chdir(tmp_path)
    assert main(["guide", "--route", "dohu"]) == 0
    text = capsys.readouterr().out
    assert "Free" in text and "OBSERVED" in text and "REVIEW" in text
    assert not list(tmp_path.iterdir())
    guide = _catalogue()
    keys = guide["routes"]["dohu"]["examples"]
    commands = [guide["workflows"][key]["argv"] for key in keys]
    assert commands == [
        ["nasolve", "automr", "examples/DOHU", "--frames-dir", "MR_frames", "--execute"],
        ["nasolve", "postmr", "RUN"],
        ["nasolve", "autorefine", "RUN"],
        ["nasolve", "checkpoints", "list", "RUN"],
        ["nasolve", "cif-doctor", "assess", "--run", "RUN", "--checkpoint", "ID", "--refined-links", "--json"],
        ["nasolve", "cif-doctor", "residue-geometry", "RUN", "--checkpoint", "ID", "--site", "A:12", "--site", "B:4"],
        ["nasolve", "show", "RUN", "--checkpoint", "ID", "--site", "A:12", "B:4", "--density-html", "pair.html"],
        ["nasolve", "show", "RUN", "--checkpoint", "ID"],
    ]
    for argv in commands:
        assert shlex.join(argv) in text


def test_full_auto_has_its_own_checked_stop_before_postmr(capsys):
    from nasolve.cli import main

    assert main(["guide", "--route", "full-auto"]) == 0
    text = capsys.readouterr().out
    assert "campaign plan ROOT --preset FULL_AUTO.toml --dataset CASE --frames-dir MR_frames" in text
    assert "campaign run ROOT --dataset CASE --through phaser --no-activate" in text
    assert "campaign status ROOT" in text
    assert "campaign run ROOT --dataset CASE --no-activate" in text
    assert "test reflections" in text
    assert "Data_1*.cif" in text and "summary.html" in text
    for terms in (["campaign", "status"], ["full-auto"], ["campaign", "plan"]):
        assert main(["guide", *terms]) == 0
        assert "campaign plan ROOT" in capsys.readouterr().out


def test_guides_distinguish_a_paused_placement_from_a_refined_rank(capsys):
    from nasolve.cli import main
    assert main(["guide", "--route", "full-auto"]) == 0
    auto = capsys.readouterr().out
    assert "nasolve-register-doctor campaign" in auto
    assert "Optional" in auto and "--try-join" in auto
    assert main(["guide", "--route", "bonds"]) == 0
    final = capsys.readouterr().out
    assert "--local-review" in final and "RANK_RUN" in final


def test_current_rotation_and_workspace_are_distinct_handoffs(capsys):
    from nasolve.cli import main
    for args in (["rotate"], ["--route", "register"]):
        assert main(["guide", *args]) == 0
        text = capsys.readouterr().out
        assert "nasolve-register-construct --current" in text
        assert "--rotate 120" in text and "240" in text and "sugar" in text
    assert main(["guide", "workspace"]) == 0
    display = capsys.readouterr().out
    for action in ("status", "use RUN", "clear"):
        assert "nasolve workspace " + action in display
    assert main(["guide", "Phaser", "minutes"]) == 0
    assert "20 minutes" in capsys.readouterr().out


def test_guide_explains_scoped_birch_discovery_and_new_campaign(capsys):
    from nasolve.cli import main

    assert main(["guide", "--route", "birch"]) == 0
    screen = capsys.readouterr().out
    assert "--audit-source 3T16" in screen
    assert "--source-audit REVIEW.json --original-only" in screen
    assert "--exclude-family 8D93 --exclude-family DXL" in screen
    assert "campaign premr PREPARED_BATCH --out LIMITED --max-new-searches 0" in screen
    assert "without donor" in screen


def test_guide_separates_taught_automatic_and_moved_review(capsys):
    from nasolve.cli import main
    for query in ("899", "899-9N", "899-8N"):
        assert main(["guide", query]) == 0
        result = capsys.readouterr().out
        assert "899" in result
    assert main(["guide", "--route", "899"]) == 0
    text = capsys.readouterr().out
    assert "nasolve solve 899 --through fit" in text
    assert "nasolve solve 899 --auto" in text and "nasolve solve 899 --check" in text
    assert "taught" in text.lower() and "136" in text
    assert main(["guide", "--route", "full-auto"]) == 0
    assert "nasolve campaign auto" in capsys.readouterr().out
    assert main(["guide", "--route", "bench"]) == 0
    text = capsys.readouterr().out
    assert "nasolve refine continue" in text and "nasolve sticky end force" in text
    assert main(["guide", "try-helix"]) == 0
    assert "Launch" in capsys.readouterr().out
    from nasolve.command_guide import _catalogue
    for card in _catalogue()["workflows"].values():
        if "OTHER_VIEW" in card.get("reopen_argv", ()):
            assert "Launch" not in card["reopen_label"]
