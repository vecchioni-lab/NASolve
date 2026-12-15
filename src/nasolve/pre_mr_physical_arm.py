"""Bend an individually registered, intact search duplex in its own physical numbering."""
from __future__ import annotations

from hashlib import sha256
import json
import math
from pathlib import Path
import re

from .model_assessment import file_sha256
from .pre_mr_bend import bend_pairs
from .pre_mr_parts import _layout, _xyz, select_parts, within_body_link
from .pre_mr_pose import report_bytes, write_new_outputs


def _positions(raw):
    return {(chr(r[21]), int(r[22:26]), r[12:16].strip().decode("ascii")): _xyz(r)
            for r in raw.splitlines() if r.startswith((b"ATOM  ", b"HETATM"))}


def plan_physical_bend(parts, body, **motion):
    parts = Path(parts).resolve(strict=True)
    target, paths, manifest = select_parts(parts, [body])
    chosen, = manifest["selected"]
    return _plan_from_source(target, parts / "layout.json", manifest, chosen, paths[0], motion)


def _plan_from_source(target, layout, manifest, chosen, parent, motion):
    """Replay one physical arm using the same registered source before or after packet relocation."""
    strands, plans = _layout(target, layout)
    plan, = (r for r in plans if r["axis"] == chosen["axis"])
    source = parent.read_bytes()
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
    if set(motion) == {"borrow"}:
        from .pre_mr_borrow import transfer
        params, model = transfer(sites, pairs, source, motion["borrow"])
        schema = "nasolve.pre-mr-physical-duplex-bend/2"
    else:
        params, model = bend_pairs(sites, pairs, source, **motion)
        schema = "nasolve.pre-mr-physical-duplex-bend/1"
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
    crossings = [r for r in manifest["strand_crossings"] if chosen["id"] in (r["donor"][0], r["acceptor"][0])]
    displacement = {k: math.dist(point, after[k]) for k, point in before.items()}
    c1 = [value for (_, _, name), value in displacement.items() if name == "C1'"]
    report = {"schema": schema, "status": "UNPLACED_SEARCH_BODY",
              "parts_sha256": manifest["manifest_sha256"], "layout_sha256": manifest["layout_sha256"],
              "target_sha256": manifest["target_sha256"], "source_model_sha256": chosen["model_sha256"],
              "model_sha256": sha256(model).hexdigest(), "body": chosen, "sites": sites, "model_pairs": pairs,
              "physical_ends": ends, "inter_body_crossovers": crossings, "internal_links": links, "motion": params,
              "heavy_atoms": len(after), "C1_RMS_shift_A": math.sqrt(sum(v*v for v in c1) / len(c1)),
              "maximum_written_shift_A": max(displacement.values())}
    if "borrow" in motion:
        if any(not within_body_link(row["before_A"]) for row in links):
            raise ValueError("The parent duplex already contains a broken internal O3′–P link.")
        report["out_of_range_links"] = [row for row in links if not within_body_link(row["after_A"])]
        if report["out_of_range_links"]:
            report["status"] = "REVIEW_BACKBONE"
    return report, model


def require_searchable(report, receipt, *, one_repeat=False):
    """Keep a distorted transfer reproducible for inspection, outside a search."""
    if one_repeat or report["status"] == "REVIEW_BACKBONE":
        bad = [row for row in report["internal_links"] if not within_body_link(row["after_A"])]
        if not bad:
            return
        first = bad[0]
        strand, pos = first["from"]
        noun = "distance" if len(bad) == 1 else "distances"
        raise ValueError(f"REVIEW_BACKBONE at {strand}{pos}→{strand}{first['to'][1]} "
                         f"({first['after_A']:.3f} Å). {len(bad)} internal O3′–P "
                         f"{noun} outside 1.25–2.10 Å. Inspect {receipt} before any search.")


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


def _read_bend(raw):
    saved = json.loads(raw)
    if not isinstance(saved, dict) or saved.get("schema") not in (
            "nasolve.pre-mr-physical-duplex-bend/1", "nasolve.pre-mr-physical-duplex-bend/2"):
        raise ValueError("Supply a physical-duplex bend record")
    motion = saved.get("motion")
    body = saved.get("body")
    if not isinstance(body, dict) or not isinstance(body.get("id"), str):
        raise ValueError("The physical body lacks its source ID")
    if saved["schema"] == "nasolve.pre-mr-physical-duplex-bend/2":
        if not isinstance(motion, dict) or not isinstance(motion.get("recipe"), dict):
            raise ValueError("The physical body lacks its measured-arm recipe")
        return body["id"], {"borrow": motion["recipe"]}
    if not isinstance(motion, dict) or set(motion) != {"turn_degrees", "azimuth_degrees", "windows", "anchor_slot", "max_shift_A"}:
        raise ValueError("The physical body lacks its registered motion")
    return body["id"], motion


def verify_bend_files(target, layout, manifest, chosen, parent, receipt, model):
    """Recompute the saved motion and compare the complete coordinate and correspondence files."""
    raw = receipt.read_bytes()
    name, motion = _read_bend(raw)
    if name != chosen["id"]:
        raise ValueError("The bend receipt belongs to a different physical arm.")
    expected, coordinates = _plan_from_source(target, layout, manifest, chosen, parent, motion)
    if raw != report_bytes(expected) or model.read_bytes() != coordinates:
        raise ValueError("The recorded bend, physical register or written coordinates changed")
    return expected


def inspect_physical_bend(parts, folder):
    receipt = folder / "body-bend.json"
    name, _ = _read_bend(receipt.read_bytes())
    target, paths, manifest = select_parts(parts, [name])
    return verify_bend_files(target, parts / "layout.json", manifest, manifest["selected"][0],
                             paths[0], receipt, folder / "model.pdb")


def search_inputs(replacements, target, layout, models, parts, *, one_repeat=False):
    """Replace named, selected arms in their submitted order after replaying each original bend."""
    selected = {body["id"]: (index, body) for index, body in enumerate(parts["selected"])}
    submitted, bends, files = list(models), {}, {}
    for name, directory in replacements:
        if name in bends or name not in selected:
            raise ValueError("Name each bent arm once using a selected physical library body ID.")
        index, body = selected[name]
        folder = Path(directory)
        model, receipt = folder / "model.pdb", folder / "body-bend.json"
        expected = verify_bend_files(target, layout, parts, body, models[index], receipt, model)
        require_searchable(expected, receipt, one_repeat=one_repeat)
        bends[name] = {"model_sha256": expected["model_sha256"], "receipt_sha256": file_sha256(receipt)}
        files[f"parent-{name}.pdb"] = (models[index], body["model_sha256"])
        files[f"bend-{name}.json"] = (receipt, bends[name]["receipt_sha256"])
        submitted[index] = model
    return submitted, bends, files


def checked_bend_sources(bends, parts, bodies):
    """Compute the permitted origin filenames and hashes from the registered complete arms."""
    if not isinstance(bends, dict) or not bends or not isinstance(parts, dict):
        raise ValueError("Bent bodies require a nonempty selection of registered physical arms.")
    expected = {}
    for body, submitted in zip(parts["selected"], bodies, strict=True):
        name = body["id"]
        if name not in bends:
            continue
        row = bends[name]
        if (not re.fullmatch(r"body_[0-9]{3,}", name) or not isinstance(row, dict)
                or row.keys() != {"model_sha256", "receipt_sha256"}
                or row["model_sha256"] != submitted["model"]["sha256"]):
            raise ValueError("The named bend and submitted physical model disagree.")
        expected[f"parent-{name}.pdb"] = body["model_sha256"]
        expected[f"bend-{name}.json"] = row["receipt_sha256"]
    if len(expected) != 2 * len(bends):
        raise ValueError("The bend references a body outside the selected parts.")
    return expected


def replay_search_bends(origin, target, parts, models, bends, *, one_repeat=False):
    """Verify each submitted bend and return the original models for ordinary strand checks."""
    parents = []
    for body, model in zip(parts["selected"], models, strict=True):
        name = body["id"]
        parent = model
        if name in bends:
            parent = origin / f"parent-{name}.pdb"
            receipt = origin / f"bend-{name}.json"
            expected = verify_bend_files(target, origin / "layout.json", parts, body, parent, receipt, model)
            require_searchable(expected, receipt, one_repeat=one_repeat)
        parents.append(parent)
    return parents
