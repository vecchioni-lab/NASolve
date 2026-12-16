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
