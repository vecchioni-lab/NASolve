"""Write an offline finder for the examples verified by tests/test_release_guide.py."""
import argparse
from html import escape
import json
import os
from pathlib import Path
import shlex
from string import Template
import sys
from urllib.parse import quote


HERE = Path(__file__).resolve()


def _asset(relative):
    """Read the bundled copy or the same source in a development checkout."""
    installed = HERE.parent / "data" / Path(relative).name
    if installed.is_file():
        return installed.read_text(encoding="utf-8")
    if HERE.parents[1].name == "src":
        return (HERE.parents[2] / relative).read_text(encoding="utf-8")
    raise ValueError(f"Missing packaged guide file {installed.name}. Reinstall NASolve.")


def title(key, row):
    if row.get("title"):
        return row["title"]
    names = {"mr": "MR", "pre": "Pre", "cif": "CIF", "asu": "ASU",
             "coot": "Coot", "topostitch": "TopoStitch", "chi": "χ", "dna": "DNA"}
    label = " ".join(names.get(w, w) for w in key.split("_")).replace("Pre MR", "PreMR")
    return label[:1].upper() + label[1:]


def reference(guide, out, root):
    """Link to local documentation within a checkout. A detached page keeps the path."""
    if root is None:
        return escape(guide)
    name, _, heading = guide.partition("#")
    path = (root / name).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError(f"Guide outside checkout: {name}")
    if not out.is_relative_to(root):
        return escape(guide)
    href = quote(os.path.relpath(path, out.parent))
    if heading:
        href += "#" + quote(heading)
    return f'<a href="{href}">{escape(guide)}</a>'


def example(key, row, out, root):
    tool = row["argv"][0]
    mode = row["mode"].replace("_", " ")
    commands = []
    follow_up = row.get("reopen_label", "Reopen")
    for field, label in (("argv", "Command"), ("reopen_argv", follow_up)):
        if field in row:
            cmd = escape(shlex.join(row[field]))
            commands.append(f'<div class="cmd"><small>{escape(label)}</small><code>{cmd}</code></div>')
    return (
        f'<article id="{escape(key)}" data-tool="{escape(tool)}" data-mode="{escape(mode)}">'
        f'<small>{escape(mode)}</small><h2>{escape(title(key, row))}</h2>'
        f'<p>{escape(row["result"])}</p>{"".join(commands)}'
        f'<footer>{reference(row["guide"], out, root)}</footer></article>'
    )


def render(data, out, *, root=None, route=None, query=""):
    rows = data["workflows"]
    routes = data.get("routes", {})

    def options(values):
        return "".join(f"<option>{escape(v)}</option>" for v in sorted(set(values)))

    choices = "".join(
        f'<option value="{escape(key)}" data-cards="{escape(" ".join(item["examples"]))}" '
        f'data-note="{escape(item["decision"])}">{escape(item["title"])}</option>'
        for key, item in routes.items()
    )
    return Template(_asset("scripts/render_command_guide.html")).substitute(
        count=len(rows), routes=choices, route=escape(route or ""), query=escape(query),
        tools=options(data["install"]["entry_points"]),
        modes=options(row["mode"].replace("_", " ") for row in rows.values()),
        cards="\n".join(example(key, row, out, root) for key, row in rows.items()),
    )


def _catalogue():
    return json.loads(_asset("docs/current-behavior.json"))


def _write(requested, data, **filters):
    path = requested.parent.resolve() / requested.name
    page = render(data, path, **filters)
    try:
        with path.open("x", encoding="utf-8") as output:
            output.write(page)
    except FileExistsError as exc:
        raise ValueError("Choose a new file. The existing page has been preserved.") from exc


def _words(text):
    return text.lower().replace("χ", "chi").replace("_", " ").split()


def _matches(key, row, words):
    text = " ".join([key, title(key, row), row["mode"],
                     row["result"], row["guide"], row.get("reopen_label", ""), shlex.join(row["argv"]),
                     shlex.join(row.get("reopen_argv", []))])
    terms = " ".join(_words(text))
    return all(word in terms for word in words)


def command(args):
    """Use the same checked cards with no dataset, configuration or external tools."""
    try:
        data = _catalogue()
        routes, rows = data["routes"], data["workflows"]
        if args.route is not None and args.route not in routes:
            raise ValueError("Choose a route from " + ", ".join(routes) + ".")
        route = routes.get(args.route)
        query = " ".join(args.words)
        keys = route["examples"] if route else rows
        matches = [k for k in keys if _matches(k, rows[k], _words(query))]
        if not matches:
            raise ValueError("No matching examples. Try fewer words or list tasks with nasolve guide.")
        if args.html:
            _write(args.html, data, route=args.route, query=query)
            print(f"Offline guide · {args.html} · {len(rows)} examples. No jobs started.")
        elif not route and not args.words:
            print("Choose a task. These commands show examples without running them.")
            for key, item in routes.items():
                print(f"  nasolve guide --route {key:<10}  {item['title']}")
            print("Search with nasolve guide phosphate or save the full page with nasolve guide --html commands.html")
        else:
            if route:
                print(route["title"])
                print(route["decision"])
            print("Examples only. Replace filenames, labels and flag values with your own.")
            for key in matches:
                row = rows[key]
                print(f"\n{title(key, row)} · {row['mode'].replace('_', ' ')}")
                print(row["result"])
                print("  " + shlex.join(row["argv"]))
                if "reopen_argv" in row:
                    print(row.get("reopen_label", "Reopen"))
                    print("  " + shlex.join(row["reopen_argv"]))
                print("Method · " + row["guide"])
        return 0
    except (OSError, ValueError) as exc:
        print(f"Command guide · {exc}", file=sys.stderr)
        return 2


def main(root):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="Fresh HTML file")
    requested = parser.parse_args().out
    try:
        _write(requested, _catalogue(), root=root)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
