"""Render a self-contained review of phosphate density and fixed-track strand assignments."""
from __future__ import annotations

from collections import defaultdict
from html import escape
from importlib.resources import files
import json
from pathlib import PurePosixPath
import re
from urllib.parse import unquote, urlsplit

from .fixed_track_gap_density import sticky_opening_locations


def _address(site):
    return f"{site[0]} {site[1]}{site[2] if len(site) > 2 else ''}"


def _local_links(links):
    result = {}
    for label, path in links.items():
        if not isinstance(path, str) or not path:
            continue
        decoded = unquote(path)
        if any(ord(c) < 32 for c in decoded) or "\\" in decoded:
            continue
        url = urlsplit(decoded)
        parts = PurePosixPath(url.path).parts
        if not url.scheme and not url.netloc and parts and parts[0] != "/" and ".." not in parts:
            result[label] = path
    return result


def _candidate(candidate, by_author):
    preview = candidate.get("preview") or {}
    sites = []
    index = {}
    for row in preview.get("sites", []):
        key = tuple(row["model"])
        index[key] = len(sites)
        alt = row["altloc"]
        readings = [p for p in by_author[key] if not p["alt"] or p["alt"] == alt]
        end = None
        if row["target_linear"][1] == 1:
            end = "5′ phosphate" if row["target_phosphate"] else "5′ OH"
        sites.append(dict(author=_address(key), source=_address(row["source_drawing"]),
                          target=_address(row["target_drawing"]), linear=_address(row["target_linear"]),
                          strand=row["target_linear"][0], rod=row["old_track"][0],
                          old=row["old_base"], base=row["target_base"], alt=alt,
                          end=end, readings=readings, xyz=row["C1_A"]))
    edges = []
    for edge in preview.get("directed_edges", []):
        a, b = (index[tuple(site)] for site in edge["model_sites"])
        kind = "retained" if edge["crossover"] else "strand"
        if not edge["conserved"]:
            kind = "new" if edge["crossover"] else "rejoined"
        edges.append([a, b, kind, edge["raw_O3_O5_A"]])
    removed = [[index[tuple(site)] for site in edge["model_sites"]]
               for edge in preview.get("removed_edges", [])]
    cut = [index[tuple(site)] for site in preview.get("centre_cut", {}).get("model_sites", [])]
    junctions = candidate.get("junctions") or {}
    sticky = junctions.get("sticky_ends") or {}
    density = candidate.get("opening_density") or {}
    sticky_gaps = density.get("sticky_openings", [])
    locations = sticky_opening_locations(sticky_gaps)
    location_by_row = {i: number for number, group in enumerate(locations["opening_indices"], 1) for i in group}
    openings = []
    for label, gap, location in [("Proposed centre opening", density.get("target_centre_opening"), None),
                                 ("Original centre opening", density.get("source_centre_opening"), None),
                                 *(("Sticky " + " → ".join(g["end_pair"]), g, location_by_row[i])
                                   for i, g in enumerate(sticky_gaps))]:
        if gap:
            openings.append(dict(label=label, up=_address(gap["ends"]["O3"]["model"]),
                                 down=_address(gap["ends"]["O5"]["model"]), op=gap["operator_on_O5"],
                                 length=gap["O3_O5_A"], points=gap["points"], location=location))
    return dict(label=candidate["label"], status=candidate["status"], reason=candidate.get("reason"),
                links=_local_links(candidate.get("links", {})), sites=sites, edges=edges, removed=removed,
                cut=cut, openings=openings, stickyLocations=locations,
                changed=preview.get("changed_bases"), centre=preview.get("centre"),
                start=preview.get("target_centre_start"), sticky={key: sticky[key] for key in
                    ("status", "reason", "end_count", "candidate_count", "ambiguous_end_count") if key in sticky})


def _decision_links(decision, candidates):
    if decision is None:
        return ""
    labels = {"TEST_LOCAL_CENTRE_CUT": "Inspect the proposed centre cut",
              "COMPARE_ORDERED_CENTRE_CUT": "Inspect the ordered centre cut",
              "REBUILD_COUPLED_REGISTER": "Inspect the new crossover partners"}
    next_trial = decision["next"]
    label = labels.get(next_trial["action"])
    button = ""
    if label and next_trial["trial_index"] is not None:
        trial = decision["trials"][next_trial["trial_index"]]
        index = next(i for i, row in enumerate(candidates) if row["label"] in trial["labels"])
        button = f'<button id="inspect-proposed" type="button" data-case="{index}">{label}</button> '
    return f'<p>{button}<a href="repair-decision.json">Strand assessment and alternative cuts</a></p>'


def render_nick_register_report(scan: dict, candidates: list[dict], decision=None) -> str:
    """Show original physical map readings alongside each proposed 5′→3′ path."""
    by_author = defaultdict(list)
    flags = []
    for row in scan["sites"]:
        key = (row["chain"], row["residue_number"], row["insertion_code"])
        trough = row.get("local_negative_peak") or {}
        reading = dict(rank=row["rank"], sigma=row["p_sigma"], flag=row["negative_at_p"],
                       alt=row["altloc"], xyz=row["p_xyz_A"], author=_address(key),
                       trough=trough.get("sigma"), offset=trough.get("distance_from_P_A"),
                       shell=(row.get("nearby_positive_peak") or {}).get("sigma"))
        if "p_sigma_grid" in row:
            reading["gridSigma"] = row["p_sigma_grid"]
        by_author[key].append(reading)
        if reading["flag"]:
            flags.append(reading)
    cases = [_candidate(c, by_author) for c in candidates]
    data = dict(candidates=cases, flags=flags, threshold=scan["threshold_sigma"],
                occupied=len(scan["sites"]), unscored=len(scan["unscored_sites"]))
    encoded = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    encoded = encoded.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    template = files("nasolve").joinpath("data", "nick-register-view.html").read_text(encoding="utf-8")
    rows = "".join(f"<tr><td>{f['rank']}</td><td><button data-rank=\"{int(f['rank'])}\" type=\"button\">"
                   f"{escape(f['author'])} {escape(f['alt'])}</button></td><td>{f['sigma']:+.2f}</td></tr>"
                   for f in flags)
    if not rows:
        rows = '<tr><td colspan="3">No modelled P crossed the selected contour.</td></tr>'
    sampling_note = ""
    sampling = scan.get("sampling", {})
    if sampling.get("p_sampling") == "fourier":
        sampling_note = (f'<p id="p-sampling">Phosphate ranks use direct Fourier sums at occupied P atoms. '
                         f'{len(flags)} cross the negative contour, compared with '
                         f'{int(sampling["grid_at_or_below_contour"])} on the fourfold map grid. '
                         'Shell, sugar and opening probes use periodic trilinear interpolation.</p>')
    grid_reading = '" (grid "+r.gridSigma.toFixed(2)+"σ)"+' if sampling_note else ""
    inserts = {"__FLAG_ROWS__": rows, "__REGISTER_DATA__": encoded, "__P_SAMPLING__": sampling_note,
               "__GRID_READING__": grid_reading, "__DECISION__": _decision_links(decision, candidates)}
    return re.sub("|".join(inserts), lambda m: inserts[m.group()], template)
