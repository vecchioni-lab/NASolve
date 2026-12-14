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
