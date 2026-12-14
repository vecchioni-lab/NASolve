#!/usr/bin/env python3
"""Render the editable Willow/Pine figure from the same ledger as the roadmap."""

import argparse
from collections import Counter
from html import escape
import json
from pathlib import Path
import posixpath
import subprocess

HERE = Path(__file__).resolve().parent
INK, MUTED, TEAL = "#18384a", "#405d69", "#006c64"
# Each example is a bounded result. The status belongs to the entire linked job.
STEPS = [
    ("S01", "Read the strand ends", "E_END_MOTION_NETWORK_LIBRARY",
     ("The inspector locates the bases", "and atoms at each declared end."),
     ("Check strand order and 5′ chemistry.", "A 5′ hydroxyl has no P to score.")),
    ("S03", "Match crystal mates", "E_END_MOTION_NETWORK_LIBRARY",
     ("W491 compared complete pairings", "and reciprocal crystal images."),
     ("Account for every required end.", "Count each physical partner once.")),
    ("S04", "Move the duplex", "E_PAIRED_INPUT_CLI",
     ("A paired window can move while", "the declared anchors stay fixed."),
     ("Measure all six crossover spans,", "even after a strong placement.")),
    ("S05", "Rebuild the backbone", "E_899_SECOND_RECOVERY",
     ("In W535 a 5.23 Å displacement", "exceeded the 3.58 Å limit."),
     ("Recheck each attachment, sugar,", "phosphate and neighbouring copy.")),
    ("S06", "Compare diffraction", "E_899_FIXED_ANISOU_XYZ",
     ("W554 compared two fixed ADP", "models at identical starting sites."),
     ("Match observations and scale policy.", "Check local density and geometry.")),
    ("S07", "Reopen the result", "E_PREPARED_SOURCE_WRITTEN_CHILD",
     ("W543 wrote a REVIEW child from", "a separate prepared source."),
     ("Retain the parent and failed trials.", "Model adoption needs its own review.")),
]


def label(x, y, value, size=19, *, bold=False, fill=INK, end=False):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'font-weight="{"bold" if bold else "normal"}" '
            f'text-anchor="{"end" if end else "start"}">{escape(value)}</text>')


def render(ledger):
    rows = {m["id"]: m for m in ledger["milestones"]}
    counts = Counter(row["status"] for row in rows.values())
    labels = {"SCOPED_COMPLETE": "complete in scope", "COMPLETE": "complete",
              "PARTIAL": "partial", "OPEN": "open", "DEFERRED": "deferred"}
    summary = "   /   ".join(f"{counts[key]} {name}" for key, name in labels.items() if counts[key])
    updates = ledger["human_updates"]
    stamp = f"Roadmap {updates['prefix']}{updates['current']}   ·   {ledger['updated']}"

    def source(job, key):
        if key not in rows[job]["evidence"]:
            raise ValueError(f"Review the figure evidence for {job} ({key})")
        ref = ledger["evidence"][key]["reference"]
        return escape(posixpath.relpath(ref, "docs/figures"))

    def stage(job, title, y, color):
        status = labels[rows[job]["status"]]
        return [f'<a xlink:href="../topostitch-roadmap.md#{job.lower()}">',
                label(80, y, title, 21, bold=True, fill=color),
                label(80, y + 29, f"{job} · {status}", 17, fill=MUTED), "</a>"]

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="1200" height="896" viewBox="0 0 1200 896" font-family="Arial, Helvetica, sans-serif" '
        'role="img" aria-labelledby="title description">',
        '<title id="title">Willow and Pine • From placement to review</title>',
        '<desc id="description">Six checks for repairing a placed DNA model. '
        'Pine can display a different crystal copy while preserving physical connectivity.</desc>',
        '<rect width="1200" height="896" fill="#fbfaf6"/>',
        '<g id="overview">',
        label(40, 43, "NASolve    /    Willow + Pine", 19, bold=True, fill=TEAL),
        '<a xlink:href="../topostitch-roadmap.md">',
        label(1160, 43, stamp, 18, fill=MUTED, end=True), "</a>",
        label(40, 97, "From placement to a repair proposal", 40, bold=True),
        label(40, 137, f"{len(rows)} roadmap jobs    ·    {summary}", 19, fill=MUTED),
        '<path d="M40 165H1160" stroke="#91aba9" stroke-width="1.5"/>',
        label(80, 200, "Willow step", 18, bold=True, fill=MUTED),
        label(362, 200, "What the evidence shows", 18, bold=True, fill=MUTED),
        label(765, 200, "What to check", 18, bold=True, fill=MUTED),
        '<path d="M50 251V701" stroke="#9abeba" stroke-width="3"/>',
        "</g>",
    ]
    for index, (job, title, key, result, check) in enumerate(STEPS):
        y = 258 + 90 * index
        svg.extend([
            f'<g id="{job}">',
            f'<circle cx="50" cy="{y - 7}" r="8" fill="{TEAL}" stroke="#fbfaf6" stroke-width="3"/>',
            *stage(job, title, y, TEAL),
            f'<a xlink:href="{source(job, key)}">',
            label(362, y, result[0]), label(362, y + 28, result[1]), "</a>",
            label(765, y, check[0]), label(765, y + 28, check[1]),
            f'<path d="M80 {y + 51}H1160" stroke="#d2dfdd"/>',
            "</g>",
        ])
    svg.extend([
        '<g id="P01">',
        '<rect x="40" y="780" width="1120" height="94" rx="8" fill="#e6eef4"/>',
        *stage("P01", "Pine · recut the view", 817, "#284f79"),
        f'<a xlink:href="{source("P01", "E_SINGLE_PLACEMENT_ALTERNATE_CUT")}">',
        label(362, 817, "W414 shows two ways to display one unchanged crystal placement."),
        label(362, 845, "Changing the display seam leaves the physical nick and every gap intact."),
        "</a></g>", "</svg>",
    ])
    return "\n".join(svg) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", type=Path, default=HERE / "willow-pine-timeline.svg")
    parser.add_argument("--png", type=Path, help="Optional local preview using rsvg-convert")
    args = parser.parse_args()
    if args.png and args.png.resolve() == args.svg.resolve():
        parser.error("Give the PNG and SVG different output paths")
    svg = render(json.loads((HERE.parent / "topostitch-roadmap.json").read_text(encoding="utf-8")))
    if args.png:
        try:
            png = subprocess.run(["rsvg-convert"], input=svg.encode(), stdout=subprocess.PIPE, check=True)
        except FileNotFoundError:
            parser.error("Install rsvg-convert for --png or omit --png to write just the SVG")
        args.png.parent.mkdir(parents=True, exist_ok=True)
        args.png.write_bytes(png.stdout)
    args.svg.parent.mkdir(parents=True, exist_ok=True)
    args.svg.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
