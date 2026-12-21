"""A scored trace can be scheduled again locally without repeating Phaser or Phenix."""
from __future__ import annotations

import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .fixed_track_ledger import _write_json
from .model_assessment import file_sha256
from .pre_mr_cut_order import CURRENT, VERSIONS, digest, normalized, opposite, physical, schedule
from .pre_mr_pose import _heavy_atoms
from .pre_mr_slice import _label
from .pre_mr_trace import _input


def _trial(row):
    return row["minimum"], row["rotation_degrees"], row["step"]


def _template(packet, pose, design):
    """A placed, bent or donor-derived track must not become its own ideal guide."""
    if pose.get("bent_bodies") or "parts.json" not in pose["sources"]:
        return None
    src = json.loads(_input(packet, pose["sources"]["parts.json"]).read_bytes())
    if src.get("schema") != "nasolve.duplex-parts/1":
        return None
    out = {}
    for body in pose["bodies"]:
        atoms = _heavy_atoms(packet, body["model"])
        lookup = {v: k for k, v in body["chain_ids"].items()}
        for (chain, i, _, _, atom, _), xyz in atoms.items():
            axis, side, pos = design.slots[lookup[chain], i]
            if axis != body["axis"]:
                raise ValueError("Unplaced body contains a site on the wrong arm.")
            if atom == ("P" if side == "A" else "C1'"):
                out[axis, side, pos] = xyz
    return out


def _tracks(design):
    by_slot = {v: _label(k) for k, v in design.slots.items()}
    tracks = []
    for a in design.axes:
        path = [(by_slot[a, "A", i], by_slot[a, "B", i]) for i in range(3, design.length + 1)
                if by_slot[a, "B", i].split(":")[0] == design.centre]
        if len(path) != design.intervals[a][1] - design.intervals[a][0]:
            raise ValueError("Central paired positions do not span the two junctions.")
        tracks.append(path)
    return tracks


def _reach(design, guide, positions, hosts, crystal):
    import gemmi
    import numpy as np

    if guide is None:
        raise ValueError("A straight Coot duplex guide was not available for this placement.")
    sugar, counts = {}, {}
    for axis in design.axes:
        slots = range(3, design.length + 1)
        if not all((axis, side, i) in guide for i in slots for side in ("A", "B")):
            raise ValueError(f"Missing template P or paired C1′ on axis {axis}.")
        p, c = [[guide[axis, side, i] for i in slots] for side in ("A", "B")]
        measured = []
        for i in slots:
            label, image = hosts[_label((axis, i))]
            atom = positions[label].get("P")
            measured.append([np.nan]*3 if atom is None else crystal.apply(atom, gemmi.Op(image)))
        q, counts[axis] = opposite(p, c, measured)
        for i, xyz in zip(slots, q, strict=True):
            sugar[axis, "B", i] = xyz
    spans = []
    for s, i in design.donors:
        a, b = design.slots[s, i], design.slots[s, i+1]
        if a not in sugar or b not in sugar:
            raise ValueError("Both sides of a turn must be on paired positions.")
        spans.append(math.dist(sugar[a], sugar[b]))
    return spans, counts


def passage_pairs(design):
    """Pair the two exchanges by directed arms, independently of chain order."""
    axes = [(design.slots[s, i][0], design.slots[s, i+1][0]) for s, i in design.donors]
    where = {edge: i for i, edge in enumerate(axes)}
    if len(where) != 6 or any(a == b or (b, a) not in where for a, b in axes):
        raise ValueError("Expected three reciprocal pairs of directed crossings.")
    return [(i, where[b, a]) for i, (a, b) in enumerate(axes) if i < where[b, a]]


def backbone_checks(groups, view, hosts, xyz, crystal):
    """Measure placed atoms on both passages before the phosphate writer runs."""
    import gemmi

    def coord(index, atom):
        written, image = hosts[view["linear"][index]]
        pt = xyz[written].get(atom)
        return None if pt is None else crystal.apply(pt, gemmi.Op(image))

    checks = []
    for a, b in groups:
        left, right = view["turns"][a], view["turns"][b]
        oxygen = {i: coord(i, "O5'") for i in left + right}
        if any(v is None for v in oxygen.values()):
            raise ValueError("A crossing lacks a placed O5′.")
        close, x, y = min((math.dist(oxygen[i], oxygen[j]), i, j) for i in left for j in right)
        lengths = []
        for i in left + right:
            carbon = coord(i, "C5'")
            lengths.append(None if carbon is None else math.dist(oxygen[i], carbon))
        checks.append({"turns": [a, b], "closest_sites": [x, y], "closest_A": close,
                       "O5_C5_A": lengths})
    return checks


def followup(result):
    """Single-score alternatives are inspection leads and never change the shortlist."""
    from .pre_mr_coverage import comparison, expansion

    measured = result["scores"]

    def leaders(group):
        best_span = min((r["rms"] for r in group if r["rms"] is not None), default=None)
        reach = [r["id"] for r in group if r["rms"] is not None
                 and r["rms"]-best_span <= result["reach_tie_A"]]
        best_cc = max((r["cc"] for r in group if r["cc"] is not None), default=None)
        work = [r["id"] for r in group if r["cc"] is not None
                and best_cc-r["cc"] <= result["cc_tie"]]
        return {"reach": reach, "work": work, "omit_band": omissions(group, result["cc_tie"])}

    overall = leaders(measured)
    groups = {}
    for row in measured:
        if "minimum" in row:
            groups.setdefault(str(row["minimum"]), []).append(row)
    by_minimum = {k: leaders(v) for k, v in groups.items()}
    offered = {}
    for group in [overall, *by_minimum.values()]:
        for names in [group["reach"], group["work"], *group["omit_band"]]:
            for name in names:
                offered[name] = None
    return {**overall, **expansion(result), "by_minimum": by_minimum, "comparison": comparison(result, overall["omit_band"]),
            "unproposed": [k for k in offered if k not in result["proposals"]]}


def omissions(measured, tolerance):
    sets = []
    for band in range(6):
        cc = {row["id"]: (sum(v)-v[band])/5 for row in measured
              if (v := row["shell_cc"]) is not None}
        best = max(cc.values(), default=None)
        sets.append([k for k, value in cc.items() if best-value <= tolerance])
    return sets


def _view(design):
    sites = sorted(design.slots)
    indices = {value: i for i, value in enumerate(sites)}
    slots = {value: indices[key] for key, value in design.slots.items()}
    return {
        "drawing": [_label(design.drawing(site)) for site in sites],
        "linear": [_label(site) for site in sites],
        "bases": [design.strands[s][i-1] for s, i in sites],
        "pairs": [[slots[a, "A", i], slots[a, "B", i]] for a in design.axes
                  for i in range(3, design.length + 1)],
        "chains": [[indices[s, i] for i in range(1, len(design.strands[s])+1)]
                   for s in sorted(design.strands)],
        "turns": [[indices[s, i], indices[s, i+1]] for s, i in design.donors],
        "models": {},
    }


def _add_model(view, name, framed, positions, crystal, trial):
    import gemmi

    # Normalize one image of the complete cut, never fit an individual arm.
    xyz, links = [], []
    for site in view["linear"]:
        label, op = framed[site]
        xyz.append([round(float(z), 5) for z in crystal.apply(positions[label]["C1'"], gemmi.Op(op))])
    for x in trial["crossings"]:
        links.append([x["O3_O5_A"], x["O3_P_A"]])
    view["models"][name] = {"xyz": xyz, "distances": links, "changes": trial["changed_letters"]}


def geometry(packet, pose, design, labels, points, crystal, trace, cuts):
    """Predict sugar spans from the placed phosphorus before replacing bridges."""
    templates = _template(packet, pose, design)
    tracks = _tracks(design)
    edges = [(_label((s, i)), _label((s, i+1))) for s, i in design.donors]
    positions = {_label(labels[k]): points[v] for k, v in design.slots.items()}
    view = _view(design)
    groups = passage_pairs(design)
    rows = []
    for cut in cuts:
        key = _trial(cut)
        n, turn, shift = key
        trial, = (z for z in trace["trials"][n-1] if (z["rotation_degrees"], z["step"]) == key[1:])
        hosts = {s["physical"]: (s["written"], s["operator"]) for s in trial["sites"]}
        if {v[0] for v in hosts.values()} != set(positions) or len(hosts) != len(positions):
            raise ValueError("Incomplete or repeated placed positions.")
        reg, links = physical(hosts, edges, tracks)
        framed = normalized(hosts)
        chemical = digest(sorted((r["physical"], *framed[r["physical"]], r["target_base"],
                                  r["target_phosphate"]) for r in trial["sites"]))
        reason = None
        try:
            spans, counts = _reach(design, templates, positions, hosts, crystal)
        except ValueError as exc:
            spans, counts = None, {}
            reason = str(exc)
        o = [e["O3_O5_A"] for e in trial["crossings"]]
        name = f"M{n} {turn}° {shift:+d}"
        _add_model(view, name, framed, positions, crystal, trial)
        view["models"][name]["junctions"] = backbone_checks(groups, view, framed, positions, crystal)
        rows.append(dict(id=name, minimum=n, turn=turn, shift=shift,
                         hosts=trial["hosts"], register=reg, chemical=chemical, links=links,
                         counts=counts, spans=spans, oxygen_rms=math.hypot(*(v-2.5 for v in o))/math.sqrt(6),
                         reason=reason))
    return {
        "schema": "nasolve.premr-cut-scores/1", "rank": trace["rank"], "run": trace["run"],
        "scope": "Local ±1 bp trials at the requested oxygen minima",
        "arm_order": list(design.axes), "paired_counts": list(map(len, tracks)),
        "source_sha256": pose["model"]["sha256"], "rows": rows, "view": view,
    }


def reach_screen(rows, cuts, limit):
    """Spend the diffraction budget on complete register groups before looking at work."""
    from .pre_mr_cut_order import ANGSTROM_TIE, _ranks, _score

    if type(limit) is not int or limit < 1:
        raise ValueError("--reach-first needs a positive number of registers.")
    ready = {}
    scores = []
    for row, cut in zip(rows, cuts, strict=True):
        key = (row["minimum"], row["turn"], row["shift"])
        if key != _trial(cut):
            raise ValueError("The reach screen and cut identities differ.")
        scores.append(_score({**row, "shell_cc": None, "key": key}))
        if cut["status"] == "REQUIRES_REPAIR":
            ready[key] = row["register"]
    # Keep the same anchored ranks as schedule(), even beside an absent seed.
    ranks = {}
    for row in _ranks(scores, "rms", ANGSTROM_TIE, 1):
        if row["key"] in ready:
            ranks.setdefault(row["register"], row["rms_rank"])
    boundary = list(ranks.values())[min(limit, len(ranks))-1] if ranks else 0
    included = {p for p, rank in ranks.items() if rank <= boundary}
    return {"version": "reach-first-0.1.0", "register_limit": limit, "reach_tie_A": ANGSTROM_TIE,
            "eligible_registers": len(ranks), "registers": len(included),
            "measure": [list(k) for k, p in ready.items() if p in included],
            "deferred": [list(k) for k, p in ready.items() if p not in included]}


def attach_work(data, work):
    cc = {_trial(r): r for r in work["trials"]}
    for row in data["rows"]:
        value = cc[row["minimum"], row["turn"], row["shift"]]
        row.update(shell_cc=value.get("shell_cc"), model_sha256=value.get("model_sha256"),
                   reason=" ".join(filter(None, [value.get("reason"), row["reason"]])) or None)
    data.update(working_sha256=work["work_sha256"], work=work["work"], withheld=work["withheld"])


def evidence(packet, pose, design, labels, points, crystal, trace, cuts):
    """Keep the original full-score entry point available to existing local replays."""
    data = geometry(packet, pose, design, labels, points, crystal, trace, cuts)
    attach_work(data, trace["work_order"])
    return data


def screen_complete(rows, screen):
    """Only deliberate omissions may be absent on a successful limited request."""
    if not screen or not screen["measure"]:
        return False
    measured = {(r["minimum"], r["turn"], r["shift"]) for r in rows if r["shell_cc"] is not None}
    return (all(r["spans"] is not None for r in rows)
            and len(screen["measure"]) + len(screen["deferred"]) == len(rows)
            and measured == set(map(tuple, screen["measure"])))


def write_decision(folder, data, version=CURRENT, limit=3, distinct=False):
    from .pre_mr_cut_figure import figure

    result = schedule(data["rows"], version=version, limit=limit, distinct=distinct)
    result["evidence"] = {k: v for k, v in data.items() if k not in ("rows", "view")}
    if "reach_screen" in data:
        result["screen_complete"] = screen_complete(data["rows"], data["reach_screen"])
    result["review"] = followup(result)
    result["evidence_digest"] = digest(data)
    svg = folder / "figure.svg"
    svg.write_text(figure(result), encoding="utf-8")
    result["figure"] = {"path": svg.name, "sha256": file_sha256(svg)}
    if "view" in data:
        from .report_brand import report_template
        page = report_template("premr-cut-view.html")
        payload = json.dumps({"report": result, "view": data["view"]}, allow_nan=False).replace("<", "\\u003c")
        view = folder / "index.html"
        view.write_text(page.replace("__CUTS__", payload, 1), encoding="utf-8")
        result["view"] = {"path": view.name, "sha256": file_sha256(view)}
    _write_json(folder / "shortlist.json", result)
    return result


def _file(folder, name, expected=None):
    p = folder / name
    if not p.resolve().is_relative_to(folder.resolve()) or not p.is_file() or p.is_symlink():
        raise ValueError(f"Missing or invalid {name}. Use a complete scored cut folder.")
    if expected is not None and file_sha256(p) != expected:
        raise ValueError(f"Changed file in scored cuts: {name}.")
    return p


def read_scores(folder):
    trace = json.loads(_file(folder, "trace.json").read_bytes())
    binding = trace.get("cut_scores")
    if trace.get("schema") != "nasolve.premr-junction-trace/1" or not binding:
        raise ValueError("Run premr trace with --cuts and --score-work in a new folder first.")
    if binding["path"] != "cut-scores.json":
        raise ValueError("Invalid cut score path.")
    data = json.loads(_file(folder, binding["path"], binding["sha256"]).read_bytes())
    if (data["schema"] != "nasolve.premr-cut-scores/1" or data["source_sha256"] != trace["source"]["model"]["sha256"]
            or data["working_sha256"] != trace["work_order"]["work_sha256"]
            or any(data[k] != trace["work_order"][k] for k in ("work", "withheld"))
            or any(data[k] != trace[k] for k in ("run", "rank"))
            or len(data["rows"]) != len(trace["cuts"])):
        raise ValueError("Inconsistent score and trace records.")
    cc = {_trial(r): r for r in trace["work_order"]["trials"]}
    if (len(cc) != len(trace["work_order"]["trials"]) or len(cc) != len(trace["cuts"])
            or set(cc) != {_trial(c) for c in trace["cuts"]}):
        raise ValueError("Repeated or missing trial in the scored cuts.")
    screen = data.get("reach_screen")
    if screen != trace.get("reach_screen") or (screen is not None and (
            not isinstance(screen, dict) or screen != reach_screen(
                data["rows"], trace["cuts"], screen.get("register_limit")))):
        raise ValueError("The recorded reach screen does not match the scored cuts.")
    deferred = set(map(tuple, screen["deferred"])) if screen else set()
    for row, cut in zip(data["rows"], trace["cuts"], strict=True):
        key = _trial(cut)
        if (row["minimum"], row["turn"], row["shift"]) != key or row["shell_cc"] != cc[key].get("shell_cc"):
            raise ValueError("Trial or working amplitudes have changed.")
        if (cc[key].get("deferred", False) != (key in deferred)
                or (key in deferred and row["shell_cc"] is not None)):
            raise ValueError("Inconsistent deferred correlation in the reach screen.")
        if cut["status"] == "NO_SEED":
            if row["shell_cc"] is not None:
                raise ValueError("A missing trial cannot have a working score.")
            continue
        n, turn, step = key
        subdir = f"minimum-{n}_turn-{turn:03d}_step{step:+d}"
        if (cut["status"] != "REQUIRES_REPAIR" or cut["path"] != f"{subdir}/construction.json"
                or (folder / subdir).is_symlink()):
            raise ValueError("Invalid cut folder.")
        record = _file(folder, cut["path"], cut["sha256"])
        trial = json.loads(record.read_bytes())
        model = trial["model"]
        if (trial["schema"] != "nasolve.premr-cut/1" or model["path"] != "unrepaired.cif"
                or trial["rotation_degrees"] != turn or trial["step"] != step
                or row["model_sha256"] != cc[key].get("model_sha256")):
            raise ValueError("Inconsistent trial model or assignment.")
        if row["model_sha256"] is not None and model["sha256"] != row["model_sha256"]:
            raise ValueError("The scored coordinates have changed.")
        _file(folder, f"{subdir}/unrepaired.cif", model["sha256"])
    return data


def display(result, output):
    if screen := result["evidence"].get("reach_screen"):
        print(f"{screen['version']} · {screen['registers']}/{screen['eligible_registers']} "
              f"eligible registers requested. CC deferred on {len(screen['deferred'])} cuts. "
              "CC ranks and omissions cover measured cuts only.")
    print(f"{result['version']} · {result['ranked']}/{len(result['scores'])} scored, "
          f"{result['registers']} distinct registers. Proposed for repair · "
          f"{', '.join(result['proposals']) or 'none'}.")
    review = result["review"]
    print(f"{len(result['proposals'])} repair offers cover "
          f"{review['registers_offered']} of {result['registers']} scored registers.")
    if next_group := review["next_register"]:
        cost = next_group["extra_models"]
        print(f"Next register in this order · {', '.join(next_group['offers'])} "
              f"· {cost} additional {'model' if cost == 1 else 'models'} including ties.")
    extra = result["review"]["unproposed"]
    if extra:
        print("Other leaders by minimum and resolution-band omission · " + ", ".join(extra) + ".")
    for labels in result["label_alternatives"].values():
        print("Different assignments share a proposed register. Compare " + ", ".join(labels) + ".")
    if "view" in result:
        print(f"Rotate and compare cuts in {output / 'index.html'}.")
    print(f"See {output / 'figure.svg'} and {output / 'shortlist.json'}. No refinement or selection.")


def command(args):
    if args.versions:
        for key, desc in VERSIONS.items():
            print(f"{key}   {desc}")
        return 0
    if not args.cuts or not args.out:
        raise ValueError("Give a scored cut directory and --out NEW, or --versions.")
    from .pre_mr_trace_cuts import destination

    root, out = args.cuts.resolve(), args.out.resolve()
    destination(args.out, root)
    try:
        rows = read_scores(root)
        with TemporaryDirectory(dir=out.parent) as name:
            stage = Path(name) / "shortlist"
            stage.mkdir()
            result = write_decision(stage, rows, args.score_version, args.limit, args.distinct)
            destination(args.out, root)
            stage.rename(out)
    except (KeyError, TypeError, IndexError, AttributeError) as exc:
        raise ValueError("Incomplete saved trace or cut record.") from exc
    display(result, out)
    return 0 if result.get("screen_complete", result["status"] == "MEASURED") else 2
