"""Bend an individually registered, intact search duplex in its own physical numbering."""
from __future__ import annotations

from hashlib import sha256
import json
import math
from pathlib import Path

from .pre_mr_bend import bend_pairs
from .pre_mr_parts import _layout, _xyz, select_parts
from .pre_mr_pose import report_bytes, write_new_outputs


def _positions(raw):
    return {(chr(r[21]), int(r[22:26]), r[12:16].strip().decode("ascii")): _xyz(r)
            for r in raw.splitlines() if r.startswith((b"ATOM  ", b"HETATM"))}


def plan_physical_bend(parts, body, **motion):
    parts = Path(parts).resolve(strict=True)
    target, paths, manifest = select_parts(parts, [body])
    chosen, = manifest["selected"]
    strands, plans = _layout(target, parts / "layout.json")
    plan, = (r for r in plans if r["axis"] == chosen["axis"])
    source = paths[0].read_bytes()
    if sha256(source).hexdigest() != chosen["model_sha256"]:
        raise ValueError("The registered source body changed during intake")
    if any(line[:6].strip() not in {b"ATOM", b"HETATM", b"TER", b"END"} for line in source.splitlines()):
        raise ValueError("Use the ordinary parts writer with explicit atoms and strand breaks")
    sites, by_slot, physical = [], {}, {}
    for site in plan["sites"]:
        strand, number = site["strand"], site["position"]
        chain = chosen["chain_ids"][strand]
        label = f"{chain}:{number}"
        physical[strand, number] = chain, number
        sites.append(dict(site, physical_site=f"{strand}:{number}", model_site=label))
        by_slot.setdefault(site["slot"], {})[site["side"]] = label
    pairs = [[s["A"], s["B"]] for _, s in sorted(by_slot.items()) if set(s) == {"A", "B"}]
    if len(physical) != chosen["nucleotides"] or len(pairs) != chosen["paired_sites"] or len(pairs) < 2:
        raise ValueError("The body needs an unambiguous site mapping and at least two drawn pairs")
    params, model = bend_pairs(sites, pairs, source, **motion)
    before, after = _positions(source), _positions(model)
    links, ends = [], []
    for (strand, n), (chain, number) in sorted(physical.items()):
        if n == 1 or n == len(strands[strand]):
            ends.append({"physical": [strand, n], "model": [chain, number], "five_prime_OH": n == 1,
                         "three_prime_OH": n == len(strands[strand])})
        if (strand, n + 1) not in physical:
            continue
        donor, acceptor = (chain, number, "O3'"), (*physical[strand, n + 1], "P")
        links.append({"from": [strand, n], "to": [strand, n + 1],
                      "before_A": math.dist(before[donor], before[acceptor]),
                      "after_A": math.dist(after[donor], after[acceptor])})
    crossings = [r for r in manifest["strand_crossings"] if body in (r["donor"][0], r["acceptor"][0])]
    displacement = {k: math.dist(point, after[k]) for k, point in before.items()}
    c1 = [value for (_, _, name), value in displacement.items() if name == "C1'"]
    report = {"schema": "nasolve.pre-mr-physical-duplex-bend/1", "status": "UNPLACED_SEARCH_BODY",
              "parts_sha256": manifest["manifest_sha256"], "layout_sha256": manifest["layout_sha256"],
              "target_sha256": manifest["target_sha256"], "source_model_sha256": chosen["model_sha256"],
              "model_sha256": sha256(model).hexdigest(), "body": chosen, "sites": sites, "model_pairs": pairs,
              "physical_ends": ends, "inter_body_crossovers": crossings, "internal_links": links, "motion": params,
              "heavy_atoms": len(after), "C1_RMS_shift_A": math.sqrt(sum(v*v for v in c1) / len(c1)),
              "maximum_written_shift_A": max(displacement.values())}
    return report, model


def build_physical_bend(parts, body, out, **motion):
    from .pre_mr_junctions import _fresh_output
    _fresh_output(out, parts)
    report, model = plan_physical_bend(parts, body, **motion)
    out.mkdir()
    try:
        write_new_outputs([(out / "model.pdb", model), (out / "body-bend.json", report_bytes(report))])
    except BaseException:
        if not any(out.iterdir()):
            out.rmdir()
        raise
    return report


def inspect_physical_bend(parts, folder):
    raw = (folder / "body-bend.json").read_bytes()
    saved = json.loads(raw)
    if not isinstance(saved, dict) or saved.get("schema") != "nasolve.pre-mr-physical-duplex-bend/1":
        raise ValueError("Supply a physical-duplex bend record")
    motion = saved.get("motion")
    if not isinstance(motion, dict) or set(motion) != {"turn_degrees", "azimuth_degrees", "windows", "anchor_slot", "max_shift_A"}:
        raise ValueError("The physical body lacks its registered motion")
    body = saved.get("body")
    if not isinstance(body, dict) or not isinstance(body.get("id"), str):
        raise ValueError("The physical body lacks its source ID")
    expected, coordinates = plan_physical_bend(parts, body["id"], **motion)
    if raw != report_bytes(expected) or (folder / "model.pdb").read_bytes() != coordinates:
        raise ValueError("The recorded bend, physical register or written coordinates changed")
    return expected
