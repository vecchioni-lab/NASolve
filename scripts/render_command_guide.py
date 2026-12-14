"""Write an offline finder for the examples verified by tests/test_release_guide.py."""
import argparse
from html import escape
import json
import os
from pathlib import Path
import shlex
from string import Template
from urllib.parse import quote


HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]


def title(key):
    names = {"mr": "MR", "pre": "Pre", "cif": "CIF", "asu": "ASU",
             "coot": "Coot", "topostitch": "TopoStitch", "chi": "χ", "dna": "DNA"}
    label = " ".join(names.get(w, w) for w in key.split("_")).replace("Pre MR", "PreMR")
    return label[:1].upper() + label[1:]


def reference(guide, out):
    """Link to local documentation within a checkout. A detached page keeps the path."""
    name, _, heading = guide.partition("#")
    path = (ROOT / name).resolve(strict=True)
    if not path.is_relative_to(ROOT):
        raise ValueError(f"Guide outside checkout: {name}")
    if not out.is_relative_to(ROOT):
        return escape(guide)
    href = quote(os.path.relpath(path, out.parent))
    if heading:
        href += "#" + quote(heading)
    return f'<a href="{href}">{escape(guide)}</a>'


def example(key, row, out):
    tool = row["argv"][0]
    mode = row["mode"].replace("_", " ")
    scope = " · ".join(filter(None, (mode, row.get("availability"))))
    commands = []
    for field, label in (("argv", "Command"), ("reopen_argv", "Reopen")):
        if field in row:
            cmd = escape(shlex.join(row[field]))
            commands.append(f'<div class="cmd"><small>{label}</small><code>{cmd}</code></div>')
    return (
        f'<article id="{escape(key)}" data-tool="{escape(tool)}" data-mode="{escape(mode)}">'
        f'<small>{escape(scope)}</small><h2>{escape(title(key))}</h2>'
        f'<p>{escape(row["result"])}</p>{"".join(commands)}'
        f'<footer>{reference(row["guide"], out)}</footer></article>'
    )


def render(out):
    data = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))
    rows = data["workflows"]

    def options(values):
        return "".join(f"<option>{escape(v)}</option>" for v in sorted(set(values)))

    return Template(HERE.with_suffix(".html").read_text(encoding="utf-8")).substitute(
        count=len(rows),
        tools=options(data["install"]["entry_points"]),
        modes=options(row["mode"].replace("_", " ") for row in rows.values()),
        cards="\n".join(example(key, row, out) for key, row in rows.items()),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="Fresh HTML file")
    requested = parser.parse_args().out
    path = requested.parent.resolve() / requested.name
    html = render(path)
    try:
        with path.open("x", encoding="utf-8") as output:
            output.write(html)
    except FileExistsError:
        parser.error("Choose a new file. The existing page has been preserved.")


if __name__ == "__main__":
    main()
