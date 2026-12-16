"""Text and script-free offline comparison of two ordered triangle designs."""
from __future__ import annotations

from hashlib import sha256
from html import escape
from pathlib import Path
import os
import tempfile

from .campaign_records import path_in
from .stitch_window import gap_class, stitch_window


_SCOPE = {
    "DIRECTED_DESIGNS": "Directed strand paths",
    "COUNTS_ONLY": "Counts only · strand mapping unknown",
    "NO_DIRECTED_CORRESPONDENCE": "No matching directed path",
    "LAYOUT_UNAVAILABLE": "Incomplete arm information",
}
_CUT = {
    "SAME_DESIGN_SITE": "Same centre opening in the drawings",
    "REVIEW_REGISTER": "Check the centre opening against the junctions",
    "DIFFERENT_ARM": "The centre opening changes arms",
    "DIFFERENT_POSITION": "The centre opening moves along this arm",
    None: "Centre opening unknown",
}


def _value(n):
    return "?" if n is None else str(n)


def _parts(row):
    return " / ".join(map(str, row["partition_bp"])) if row.get("partition_bp") else "unknown"


def _name(report, role):
    ctx = report.get(role + "_context", {})
    p = report[role] or {}
    label = ctx.get("label") or p.get("label") or p.get("key") or role.title()
    entry = p.get("entry") or p.get("measurement", {}).get("entry")
    if p.get("label") and entry == label:
        label = p["label"]
    return f"{label} · {entry}" if entry and label != entry else label


def _summary(report, role):
    p = report[role] or {}
    m = p.get("measurement", {})
    ctx = report.get(role + "_context", {})
    lines = []
    if space := m.get("space_group") or ctx.get("space_group"):
        lines.append(space)
    asu = m.get("asu_sugars", ctx.get("asu_sugars"))
    if asu is not None:
        lines.append(f"{asu} sugars in ASU")
    elif ctx.get("target_copies") is not None:
        copies = ctx["target_copies"]
        lines.append(f"{copies} {'copy' if copies == 1 else 'copies'} in search")
    if size := p.get("design_nt", ctx.get("design_nt")):
        lines.append(f"{size} nt in design")
    if p.get("repeat") is not None:
        lines.append("threefold sequence and pairing" if p["repeat"] else "threefold repeat unconfirmed")
    elif symmetry := p.get("molecular_symmetry"):
        lines.append(f"{symmetry} design")
    return " · ".join(lines) or "No crystal assignment"


def _delta(row):
    nt = row["delta_nt"]
    left = ["Length unknown" if nt is None else f"{nt:+d} nt" if nt else "Same length"]
    parts = row["delta_partition_bp"]
    if parts is None:
        left.append("tracts unknown")
    else:
        left.extend(f"{name} {n:+d} bp" for name, n in zip(("first", "middle", "last"), parts) if n)
    overhang = row["delta_overhang_nt"]
    if overhang is None:
        left.append("overhang unknown")
    elif overhang:
        left.append(f"overhang {overhang:+d} nt")
    if any(row.get("delta_" + key + "_nt") for key in ("return_5prime", "return_3prime")):
        left.append("return end changes")
    return " · ".join(left)


def _cut_text(p):
    end = p.get("centre_5prime")
    if not end:
        return "Centre opening unknown from this record"
    def facing(site):
        return (f'{site["axis"]}{site["axis_position"]}' if site["axis_position"] is not None
                else f'{site["axis"]} slot {site["slot"]}')
    tail = p["centre_3prime"]
    return (f'Drawn 5′ {p["centre"]}1 faces {facing(end)} · '
            f'3′ {p["centre"]}{tail["position"]} faces {facing(tail)}')


def _notes(p):
    m = p.get("measurement", {})
    yield from p.get("notes", m.get("notes", []))
    if end := m.get("centre_5prime_image"):
        source = end["source_site"]
        group = end.get("deposited_occupancies", {})
        if "P" in group and p.get("five_prime") == "hydroxyl":
            yield (f'Drawn 5′ OH · deposited {source[0]}{source[2]} contains P. '
                   'This shared site also occurs inside the strand. Check the intended end chemistry.')
    outer = [chain + "1" for chain, site in m.get("start_images", {}).items()
             if chain != p.get("centre") and "P" in site.get("deposited_occupancies", {})]
    if outer and p.get("five_prime") == "hydroxyl":
        yield "Additional drawn 5′ OH sites with a deposited P · " + ", ".join(sorted(outer))
    if not p.get("arms"):
        yield "No complete layout available. Recheck the original drawing or contribute the verified source again."
    elif len(p["arms"]) != 3:
        yield "Partial arm inventory. Missing arms remain unknown."
    if m.get("observed_matches_drawing") is False:
        yield "Observed " + " / ".join(map(str, m["observed_partition_bp"])) + " bp differs from the drawing."
    if m.get("unmeasured_links"):
        yield f'{m["unmeasured_links"]} mapped O3′–P distances unavailable.'
    if m.get("assembly") and not m.get("molecular_images"):
        yield "Only a measured duplex is available. Check the complete assembly separately."


def _span_notes(report, role):
    """Render measured spans separately from geometry and sequence warnings."""
    links = (report[role] or {}).get("measurement", {}).get("long_links")
    if not links:
        return
    limits = report.get("stitch", {}).get("limits") or stitch_window(None)
    groups = {"ROUTINE": ("span-routine", "Routine"), "CAUTION": ("warn", "Caution"),
              "OVER_LIMIT": ("span-over", "Outside the starting range")}
    for category, (style, title) in groups.items():
        rows = [r for r in links if gap_class(r["O3_P_A"], limits) == category]
        if rows:
            count = len(rows)
            high = max(r["O3_P_A"] for r in rows)
            yield style, (f"{title} · {count} mapped O3′–P {'spans' if count != 1 else 'span'} above 2.2 Å "
                          f"({sum(r['crossover'] for r in rows)} at junctions). Longest {high:.3f} Å.")
    yield "span-note", (f"Starting gaps only · caution above {limits['routine_through_A']:g} Å, "
                        f"maximum {limits['maximum_A']:g} Å. Bond recognition and geometry still need checking.")


def arm_text(report):
    lines = [_SCOPE[report["scope"]]]
    for key, title in (("source", "Donor"), ("recipient", "Recipient")):
        p = report[key] or {}
        lines.append(f"{title} {_name(report, key)} · {_summary(report, key)}")
        for row in p.get("arms", []):
            lines.append(f'  {row["axis"]}   {_value(row["rail_nt"])} nt   {_parts(row)} bp'
                         f'   overhang {_value(row["overhang_nt"])} nt')
        lines.append("  " + _cut_text(p))
        if angles := p.get("measurement", {}).get("angle_deg"):
            lines.append("  End angles · " + " · ".join(f"{k} pairs {v:.1f}°" for k, v in angles.items()))
        lines.extend("  " + warning for warning in _notes(p))
        lines.extend("  " + text for _, text in _span_notes(report, key))
    for m in report["mappings"]:
        axes = "  ".join(f'{r["source_axis"]}→{r["recipient_axis"]}' for r in m["arms"])
        lines.append(f'  {axes}   {_CUT[m["centre_cut"]]}')
    lines.append("Review only. No mapping selected or transfer authorized.")
    return "\n".join(lines)


def _bar(row, scale, label, centre=None):
    count = row.get("rail_nt")
    partition = row.get("partition_bp")
    five = row.get("axis_5prime_nt")
    overhang = row.get("overhang_nt")
    if partition and count and five is not None:
        segments = [five, *partition, row["axis_3prime_nt"]]
    elif partition and count:
        # A summary with unspecified polarity must not silently place the overhang at 5′.
        segments = [0, *partition, 0]
    else:
        segments = []
    chart = "".join(f'<span class="s{i}" style="width:{100 * n / scale:.6f}%">{n}</span>'
                    for i, n in enumerate(segments) if n)
    if not chart:
        chart = '<small>Tracts unknown</small>'
    ends = (f'5′ {five} · 3′ {row["axis_3prime_nt"]} nt' if five is not None
            else "no overhang on this strand" if overhang == 0 else f'{_value(overhang)} nt overhang · end unknown')
    if centre and centre["axis"] == row["axis"] and centre["axis_position"] is not None:
        x = (centre["axis_position"] - .5) * 100 / scale
        chart += (f'<i class="nick" style="left:{x:.5f}%" aria-hidden="true" '
                  'title="Faces the drawn centre 5′ end"></i>')
        ends += f' · centre 5′ opposite {escape(row["axis"])}{centre["axis_position"]}'
    return (f'<div class="track"><b>{label} {escape(row["axis"])}</b>'
            f'<div class="bar">{chart}</div><strong>{_value(count)} nt</strong>'
            f'<small>{_parts(row)} bp · {ends}</small></div>')


def _details(p):
    m = p.get("measurement", {})
    lines = []
    if angles := m.get("angle_deg"):
        spans = m["paired_sites"]
        for n, angle in angles.items():
            k = int(n)
            window = f'{spans[0]["slot"]}–{spans[k-1]["slot"]} and {spans[-k]["slot"]}–{spans[-1]["slot"]}'
            lines.append(f"{k} pairs · slots {window} · {angle:.1f}°")
    if ops := m.get("molecular_images"):
        lines.append("Molecular images · " + " / ".join(ops))
    if end := m.get("centre_5prime_image"):
        site = end["source_site"]
        operation, shift = end["source_image"]
        lines.append(f'Drawn centre start maps to author {site[0]}{site[2]} through '
                     f'{operation} + {shift} then {end["molecular_image"]}.')
        if group := end.get("deposited_occupancies"):
            lines.append("Deposited atoms and occupancy · " + " · ".join(
                atom + " " + "/".join(_value(v) for v in occupancies)
                for atom, occupancies in sorted(group.items())))
    if m.get("long_links"):
        lines.append("Long spans · " + ", ".join(f'{r["strand"]}{r["donor"]}→{r["acceptor"]} {r["O3_P_A"]:.3f} Å'
                                                for r in m["long_links"]))
    lines += m.get("assembly_limits", [])
    if p.get("key"):
        lines.append("Record · " + p["key"])
    if evidence := p.get("evidence", m.get("evidence")):
        lines.append("Basis · " + evidence)
    if not lines:
        return ""
    body = "".join(f"<li>{escape(line)}</li>" for line in lines)
    return f"<details><summary>Evidence and limits</summary><ul>{body}</ul></details>"


def _panel(report, key, title):
    p = report[key] or {}
    warnings = "".join(f'<p class="warn">{escape(note)}</p>' for note in _notes(p))
    warnings += "".join(f'<p class="{style}">{escape(note)}</p>' for style, note in _span_notes(report, key))
    return (f'<section><small>{title}</small><h2>{escape(_name(report, key))}</h2>'
            f'<p>{escape(_summary(report, key))}</p><p>{escape(_cut_text(p))}</p>{warnings}'
            f'{_details(p)}</section>')


def _mapping(report, mapping, scale):
    left = {a["axis"]: a for a in report["source"]["arms"]}
    right = {b["axis"]: b for b in report["recipient"]["arms"]}
    html = [f'<p class="cut">{_CUT[mapping["centre_cut"]]}</p>']
    for row in mapping["arms"]:
        a, b = left[row["source_axis"]], right[row["recipient_axis"]]
        html.append('<section class="pair"><div>')
        html.append(_bar(a, scale, "From", report["source"].get("centre_5prime"))
                    + _bar(b, scale, "To", report["recipient"].get("centre_5prime")))
        html.append(f'</div><div class="difference">{_delta(row)}</div></section>')
    if paths := mapping["strands"]:
        text = " · ".join(f"{s}→{t}" for s, t in paths.items())
        html.append(f'<p>Drawing paths &nbsp; {escape(text)}</p>')
    return "".join(html)


def _comparison(report, index):
    profiles = [report[role] or {} for role in ("source", "recipient")]
    scale = max([r["rail_nt"] or 0 for p in profiles for r in p.get("arms", [])] + [1])
    columns = _panel(report, "source", "Donor") + _panel(report, "recipient", "Recipient")
    result = [f'<article id="comparison-{index}"><div class="cards">{columns}</div>',
              f'<h3>{_SCOPE[report["scope"]]}</h3>']
    if report["mappings"]:
        result.append('<p>5′ → 3′ along the helical strand. Choose a cyclic comparison. '
                      'Changes are recipient minus donor.</p>')
        if report["scope"] == "COUNTS_ONLY":
            result.append('<p>Only paired tracts are drawn for records with unspecified ends. '
                          'These rows compare lengths without assigning physical strands.</p>')
        result.append('<div class="choices">')
        for m in report["mappings"]:
            uid = f'pair-{index}-{m["shift"]}'
            pairs = " · ".join(f'{r["source_axis"]}→{r["recipient_axis"]}' for r in m["arms"])
            checked = " checked" if m is report["mappings"][0] else ""
            result.append(f'<input type="radio" id="{uid}" name="arms-{index}"{checked}>'
                          f'<label for="{uid}">{escape(pairs)}</label>'
                          f'<div class="mapping">{_mapping(report, m, scale)}</div>')
        result.append('</div>')
    else:
        for p, label in zip(profiles, ("From", "To")):
            result.extend(_bar(row, scale, label, p.get("centre_5prime")) for row in p.get("arms", []))
    result.append("</article>")
    return "".join(result)


_CSS = """
*{box-sizing:border-box}body{margin:0;background:#f1f6f5;color:#173246;font:16px/1.45 system-ui,sans-serif}
main{width:min(1080px,94%);margin:38px auto}h1,h2,h3,p{margin:8px 0}h1{font-size:clamp(27px,4vw,42px);
letter-spacing:-.045em;line-height:1.15}h2{font-size:23px;line-height:1.2}h3{margin-top:26px;font-size:20px}
header small,.cards small{color:#08645f;font-size:12px;letter-spacing:.15em;text-transform:uppercase;font-weight:750}
p,li,small{color:#435f6c}article{margin:25px 0;border-top:2px solid #abc6c7;padding-top:22px}
.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
section{border:1px solid #c3d8d7;border-radius:12px;background:white;padding:18px 21px;overflow-wrap:anywhere}
.warn{border-left:4px solid #d88627;background:#fff3db;padding:9px 13px;color:#7d4110;font-size:15px;text-wrap:pretty}
.span-routine,.span-over{border-left:4px solid #3d7894;background:#eef6f9;padding:9px 13px;font-size:15px;color:#194660}
.span-over{border-color:#97234d;color:#872246;background:#fff0f4}.span-note{font-size:14px}
details{margin-top:14px}summary{cursor:pointer;color:#056b64;font-weight:650}ul{padding-left:1.3em;font-size:14px}
.choices{display:flex;gap:8px;flex-wrap:wrap;margin-top:15px}.choices input{position:absolute;opacity:0;width:1px;height:1px}
label{background:white;border:1px solid #9cbabc;border-radius:8px;cursor:pointer;padding:9px 15px;font-weight:600;font-size:15px}
input:checked+label{color:white;background:#183c53;border-color:#183c53}label:hover,input:focus-visible+label{outline:3px solid #e49432;outline-offset:2px}
.mapping{display:none;order:1;width:100%;min-width:0}input:checked+label+.mapping{display:block}.cut{font-weight:650}
.pair{display:grid;grid-template-columns:1fr 185px;align-items:center;gap:22px;margin:10px 0;padding:14px 18px}
.difference{font-size:15px;color:#215568;font-weight:650}.track{display:grid;align-items:center;
grid-template-columns:76px minmax(0,1fr) 57px;gap:3px 10px;font-size:14px;margin:15px 0 7px}
.track small{grid-column:2/-1;font-size:13px}.track b{overflow-wrap:anywhere}.track strong{text-align:right}
.bar{position:relative;display:flex;width:100%;border-radius:5px;background:#edf2f4;line-height:26px;min-height:26px}
.bar span:first-child{border-radius:5px 0 0 5px}.bar span:last-of-type{border-radius:0 5px 5px 0}
.nick{position:absolute;top:-8px;width:10px;height:10px;background:#ffda33;border:2px solid #142635;
outline:1px solid white;transform:translateX(-50%) rotate(45deg)}
.bar span{display:block;border-right:2px solid white;text-align:center;font-weight:700;color:white;font-variant-numeric:tabular-nums;overflow:hidden}
.s0,.s4{background:repeating-linear-gradient(130deg,#f5d487,#f5d487 4px,#ffedb6 4px,#ffedb6 8px)}
.bar .s0,.bar .s4{color:#643508}.s1{background:#306599}.s2{background:#08786f}.s3{background:#71569b}
footer{margin:32px 0;border-top:1px solid #a5bcc0;padding-top:12px;font-size:14px}
@media(max-width:760px){main{margin:22px auto}.cards,.pair{grid-template-columns:1fr}.pair{gap:6px}.choices label{font-size:13px;
padding:7px 9px}.track{grid-template-columns:57px minmax(0,1fr) 44px;gap:4px;font-size:13px}section,.pair{padding:12px}
.bar span{font-size:0}.track small{grid-column:1/-1}.difference{font-size:14px}h2{font-size:20px}}
@media print{body{background:white}main{width:98%}.mapping{display:block;order:0}.pair{break-inside:avoid}label{width:100%}}
"""


def arm_page(reports):
    body = "".join(_comparison(r, i) for i, r in enumerate(reports, 1))
    navigation = ""
    if len(reports) > 1:
        links = [f'<a href="#comparison-{i}">{escape(_name(r, "source"))} → {escape(_name(r, "recipient"))}</a>'
                 for i, r in enumerate(reports, 1)]
        navigation = '<nav>' + ' &nbsp; · &nbsp; '.join(links) + '</nav>'
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Compare the arms · Birch</title><style>{_CSS}</style>
<main><header><small>NASolve &nbsp; / &nbsp; Birch</small><h1>Compare the arms</h1>
<p>Read the first flank, middle and last flank in order. Stripes mark overhangs.
A yellow diamond marks the base facing the centre 5′ end. Each comparison uses one scale.</p>{navigation}</header>{body}
<footer><strong>Review before transfer</strong>
<p>No mapping has been selected. The 5′ assignments describe the design.
Check the measured termini, actual crystal images and every join before borrowing a shape.
End angles describe one observed duplex over the stated windows. They leave bend direction and position open.</p>
</footer></main></html>"""


def save_arm_page(root: Path, reports):
    """Publish one immutable companion per distinct view, under the existing campaign lock."""
    content = arm_page(reports).encode("utf-8")
    digest = sha256(content).hexdigest()
    relative = f"donor-advice/{digest}.html"
    path = path_in(root, relative)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            staged = Path(tmp) / "arms.html"
            staged.write_bytes(content)
            os.link(staged, path)
    if path.read_bytes() != content:
        raise ValueError("Earlier donor arm display has changed.")
    return {"relative_path": relative, "sha256": digest}
