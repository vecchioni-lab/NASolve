"""Editable, offline comparisons of measured trials. No calculated or guessed endpoints."""
from __future__ import annotations

from collections import Counter
from html import escape
from itertools import combinations
import math

from .pre_mr_cut_order import shared
from .report_brand import report_mark

INK = "#12353d"
MID = "#436169"
RULE = "#cddcda"
GREEN = "#007461"
COLORS = ("#2f6a91", "#6c5894", "#ba481e")
DENSITY = ("#abd4cf", "#80bdb4", "#39a397", "#147b73", "#0c5054", "#092f3a")
COUNTS = (1, 3, 10, 30, 100, 300)


def heatmap(spans, correlations):
    """Half-open bins with a fixed origin. Sparse storage also covers extreme scores."""
    counts = Counter()
    for x, y in zip(spans, correlations, strict=True):
        if not (math.isfinite(x) and x >= 0 and -1 <= y <= 1):
            raise ValueError("Invalid measured point on the cut figure.")
        counts[math.floor(x*2), math.floor(y*2000)] += 1
    return dict(widths=[.5, .0005], counts=[[x, y, n] for (x, y), n in sorted(counts.items())])


def _axis(vs, minimum):
    low, high = min(vs), max(vs)+1
    width = max(high-low, minimum)
    unit = 10**math.floor(math.log10(width / 5))
    step = next(k*unit for k in (1, 2, 5, 10) if 5*k*unit >= width)
    start = math.floor((low-width*.03)/step)
    end = max(start+4, math.ceil((high+width*.03)/step))
    return [i*step for i in range(start, end+1)]


def figure(report, *, grid=None, caption=None):
    """Show actual data coverage, the first three labelled cuts and their common links."""
    data = {r["id"]: r for r in report["scores"]}
    shown = [data[k] for k in report["order"][:3]]
    if grid is None:
        good = [r for r in data.values() if r["rms"] is not None and r["cc"] is not None]
        grid = heatmap((r["rms"] for r in good), (r["cc"] for r in good))
    bins = grid["counts"]
    n = sum(t[2] for t in bins)
    e = report.get("evidence", {})
    page = ['<svg xmlns="http://www.w3.org/2000/svg" width="1440" height="962" viewBox="0 0 1440 962" '
            'role="img" aria-labelledby="title desc" font-family="Arial,Helvetica,sans-serif">',
            '<title id="title">Which junction registers should we repair?</title>',
            f'<desc id="desc">{n} paired measurements. Shorter spans and higher working '
            'correlation are favourable. Dots count common directed connections.</desc>',
            '<rect width="1440" height="962" fill="white"/>']

    def text(x, y, word, size=18, fill=INK, weight=400, align="start", extra=""):
        page.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" '
                    f'font-weight="{weight}" text-anchor="{align}" {extra}>{escape(str(word))}</text>')

    def line(x, y, end, bottom, stroke=RULE):
        page.append(f'<path d="M{x:g},{y:g}L{end:g},{bottom:g}" stroke="{stroke}" stroke-width="1.25"/>')

    def mark(i, x, y):
        s = (f'<circle cx="{x:g}" cy="{y:g}" r="9"' if i == 0 else
             f'<rect x="{x-9:g}" y="{y-9:g}" width="18" height="18"' if i == 1 else
             f'<path d="M{x:g},{y-13:g}l11,21h-22Z"')
        page.append(f'{s} fill="{COLORS[i]}" stroke="white" stroke-width="2"/>')

    def section(x, y, letter, label):
        text(x, y, letter, 24, GREEN, 700)
        text(x+36, y, label, 23, INK, 700)

    page.append('<g transform="translate(47 25)">'+report_mark()+'</g>')
    text(83, 46, "NASolve", 20, GREEN, 700)
    text(189, 46, report["version"], 18, MID)
    text(46, 104, "Which junction registers should we repair?", 43, INK, 700, extra='font-family="Georgia,serif"')
    scope = e.get("scope", "Measured cuts")
    if screen := e.get("reach_screen"):
        scope = f"CC screen on {screen['registers']} of {screen['eligible_registers']} eligible registers"
    text(48, 144, f"{scope}   ·   {n:,} with both measurements", 20, MID)
    if "work" in e:
        text(1390, 144, f"{e['work']:,} work   /   {e['withheld']:,} withheld", 18, MID, 400, "end")
    line(48, 166, 1390, 166)
    page.append('<g id="distribution">')
    section(48, 214, "A", "Two scores on the same assignments")
    left, right, top, bottom = 151, 742, 254, 574
    if bins:
        xt, yt = _axis([b[0] for b in bins], 12), _axis([b[1] for b in bins], 12)
        dx, dy = (right-left)/(xt[-1]-xt[0]), (bottom-top)/(yt[-1]-yt[0])

        def X(v):
            return left + (v-xt[0])*dx

        def Y(v):
            return bottom - (v-yt[0])*dy

        page.append(f'<rect x="{left}" y="{top}" width="{right-left}" height="{bottom-top}" fill="#fafbf9"/>')
        for v in xt:
            line(X(v), top, X(v), bottom, "#e5ecea")
            text(X(v), bottom+26, f"{v/2:g}", 16, MID, 400, "middle")
        for v in yt:
            line(left, Y(v), right, Y(v), "#e5ecea")
            text(left-11, Y(v)+5, f"{v/2000:.4f}", 16, MID, 400, "end")
        for i, color in enumerate(DENSITY):
            parts = [f"M{X(x):.2f},{Y(y+1):.2f}h{dx:.3f}v{dy:.3f}h-{dx:.3f}Z"
                     for x, y, count in bins if count >= COUNTS[i] and (i == 5 or count < COUNTS[i+1])]
            if parts:
                page.append(f'<path fill="{color}" d="{" ".join(parts)}"/>')
        line(left, top, left, bottom, MID)
        line(left, bottom, right, bottom, MID)
        text(49, 414, "Early working CC", 19, INK, 700, "middle", 'transform="rotate(-90 49 414)"')
        text(446, 637, "RMS of six predicted C1′ spans (Å)", 20, INK, 700, "middle")
        for j, lab in enumerate(("1–2", "3–9", "10–29", "30–99", "100–299", "≥300")):
            x = [139, 219, 298, 402, 509, 638][j]
            page.append(f'<rect x="{x}" y="660" width="16" height="16" fill="{DENSITY[j]}"/>')
            text(x+23, 674, lab, 16, MID)
        for i, row in enumerate(shown):
            if row["rms"] is not None:
                mark(i, X(row["rms"]*2), Y(row["cc"]*2000))
    else:
        text(62, 365, "No paired sugar and diffraction measurements.", 20, MID)
        text(62, 404, "See the recorded reasons for each unavailable trial.", 18, MID)
    page.append('</g><g id="candidates">')
    section(806, 214, "B", "First three labelled assignments")
    for x, t in [(815, "Cut"), (1175, "Span (Å)"), (1280, "CC"), (1385, "CC rank")]:
        text(x, 263, t, 16, MID, 700, "start" if x == 815 else "end")
    for i, row in enumerate(shown):
        y = 306+i*67
        line(811, y-24, 1388, y-24)
        mark(i, 825, y)
        text(851, y+6, f"{i+1}   {row['id']}", 17, COLORS[i], 700)
        text(1175, y+6, "—" if row["rms"] is None else f"{row['rms']:.3f}", 18, INK, 400, "end")
        text(1280, y+6, f"{row['cc']:.5f}", 18, INK, 400, "end")
        text(1385, y+6, f"{row['cc_rank']:,}", 18, INK, 400, "end")
        text(852, y+30, "Propose for repair" if row["id"] in report["proposals"] else "Keep for review", 15, MID)
    if not shown:
        text(811, 311, "No eligible cuts.", 20, MID)
    line(811, 504, 1388, 504)
    text(812, 549, f"{len(report['first'])} labels in budget including ties", 21, INK, 600)
    text(812, 587, f"{len(report['proposals'])} proposed for repair", 21, GREEN, 700)
    warning = "Different assignments share a proposed path." if report["label_alternatives"] else (
        "Check both rails before selecting a model.")
    text(812, 637, warning, 18, MID)
    text(812, 670, f"Status  ·  {report['status'].lower()}   /   No model selected", 18, MID)
    page.append('</g><g id="connections">')
    line(48, 707, 1390, 707)
    section(48, 752, "C", "How many of the six directed crossover links are shared?")
    for j, (a, b) in enumerate(combinations(range(len(shown)), 2)):
        common = shared(shown[a]["links"], shown[b]["links"])
        x = 54 + j*454
        text(x, 813, f"Cuts {a+1} vs {b+1}", 19, INK, 600)
        for k in range(6):
            fill, stroke = (GREEN, GREEN) if k < common else ("white", "#9fb5b2")
            page.append(f'<circle cx="{x+135+k*28}" cy="807" r="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        text(x+309, 813, f"{common} / 6", 19, INK, 600)
    if len(shown) < 2:
        text(51, 812, "A comparison needs at least two measured cuts.", 18, MID)
    line(48, 852, 1390, 852)
    text(49, 889, "Bins span 0.5 Å × 0.0005 CC. Higher working CC and shorter spans are favourable. Markers can overlap.", 18, MID)
    text(49, 923, caption or "Dots count shared directed links in one image. They do not identify sites. Each register also includes both ordered rails.", 18, MID)
    page.append("</g></svg>")
    return "\n".join(page) + "\n"
