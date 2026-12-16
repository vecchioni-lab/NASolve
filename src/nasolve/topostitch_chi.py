"""Review sticky DNA pair faces and test a base half-turn against both parent maps."""
from __future__ import annotations

import argparse
from contextlib import nullcontext
import json
import math
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from .campaign_process import exclusive_lock
from .fixed_track_ledger import _write_json
from .fixed_track_register import _model_residues
from .model_assessment import file_sha256
from .nick_catcher import _read_model
from .nick_register import _snapshot
from .topostitch_chi_density import ParentMaps, density_holds, sugar_alerts
from .topostitch_chi_geometry import base_shorts, directed_track, geometry, half_turn, label
from .topostitch_inspect import _unique_object
from .topostitch_periodic import _crystal, _image_record


def _sites(spec):
    chain, _, sequence = spec.partition(":")
    items = [re.fullmatch(r"(-?\d+)([A-Za-z]?)", token) for token in sequence.split(",")]
    if not chain or not all(items):
        raise ValueError("Use CHAIN:NUMBER,NUMBER in paired order, e.g. A:1,2")
    return [(chain, int(m[1]), m[2]) for m in items]


def _contact_edges(path, digest):
    """Use a measured TopoStitch register only for the proposed atom addresses and image."""
    raw = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique_object)
    try:
        report = raw["contact_assessment"]
        if (report["kind"] != "topostitch-contact-observations" or report["schema_version"] != 1
                or report.get("authoritative_model_sha256", report["source_model_sha256"]) != digest):
            raise ValueError("Expected TopoStitch contacts for the exact source model")
        for edge in report["candidates"]:
            sides = [[(s["chain"], s["residue_number"], s.get("insertion_code", ""))
                      for s in (p["sites"][i] for p in edge["residue_pairs"])] for i in (0, 1)]
            yield (*sides, edge["target_image"]["operator_xyz"])
    except (KeyError, TypeError, IndexError) as exc:
        raise ValueError("Expected a complete periodic TopoStitch contact report") from exc


def _write_preview(st, path, gemmi):
    # This file represents a coordinate hypothesis. Do not copy reported R, restraints or TLS history.
    fields = gemmi.MmcifOutputGroups(False, atoms=True, cell=True, symmetry=True, group_pdb=True,
                                      struct_asym=True, entity=True, auth_all=True)
    st.make_mmcif_document(fields).write_file(str(path))
    saved = gemmi.read_structure(str(path), merge_chain_parts=False)
    if (not saved.cell.is_similar(st.cell, .00001, .001)
            or saved.find_spacegroup() != st.find_spacegroup()):
        raise ValueError("Preview lost the source crystal frame")
    for a, b in zip(st[0].all(), saved[0].all(), strict=True):
        if (str(a) != str(b) or a.atom.pos.dist(b.atom.pos) > .0001
                or a.atom.element != b.atom.element or abs(a.atom.occ-b.atom.occ) > .00001
                or abs(a.atom.b_iso-b.atom.b_iso) > .001
                or any(abs(x-y) > .00001 for x, y in zip(a.atom.aniso.elements_voigt(),
                                                        b.atom.aniso.elements_voigt()))):
            raise ValueError("Preview changed atom inventory, coordinates or displacement parameters")
    return {"path": path.name, "sha256": file_sha256(path)}


def _alerts(g):
    flags = []
    if g["base_shorts"]:
        flags.append("short_contact")
    if any(d < 2.4 or d > 3.6 for d in g["wc_A"].values()):
        flags.append("pair_distances")
    if any(d <= 3.0 for d in g["competing_A"].values()):
        flags.append("close_competing_face")
    if any(d <= 3.0 for d in g.get("donor_donor_A", {}).values()):
        flags.append("donor_donor")
    if ("N6-O4" in g["wc_A"]
            and any(g[side]["base"] == "DA" and g[side]["chi_class"] == "syn" for side in ("left", "right"))
            and 2.4 <= g["wc_A"]["N6-O4"] <= 3.6 and 2.4 <= g["competing_A"]["N7-N3"] <= 3.6):
        flags.append("possible_hoogsteen")
    if g["planes"]["issues"] or g["planes"]["normal_angle_degrees"] > 25:
        flags.append("base_planes")
    return flags


_DRAWN_MAX_A = 5.5


def _drawn_advice(edge):
    """Describe trial scope from the input only. Never change a turn, hold or preview."""
    pairs = edge["pairs"]
    if edge["polarity"] != "antiparallel":
        return [None] * len(pairs)

    # A declared track follows contiguous sites in paired order under one operator.
    # No support from a suggested repair, a different image or the end of a list.
    anchors = {}
    for i, row in enumerate(pairs):
        site = row["before"]
        sides = (site["left"], site["right"])
        alerts = set(row["input_alerts"]) - {"maps_absent"}
        opposed = any(atom["difference"] <= -3 for region in site.get("density", {}).values()
                      for atom in region["atoms"].values())
        if (site["wc_A"] and not alerts and not opposed
                and all(s["chi_class"] == "anti" and not s["near_boundary"] for s in sides)):
            anchors[i] = " / ".join(s["site"] for s in sides)

    advice = []
    for i, row in enumerate(pairs):
        contacts = row["before"]["wc_A"]
        if not contacts:
            advice.append(None)
            continue
        longest = max(contacts.values())
        support = [anchors[j] for j in (i - 1, i + 1) if j in anchors]
        if longest <= _DRAWN_MAX_A:
            message = f"within {_DRAWN_MAX_A} Å by distance"
        elif support:
            message = "consider a longer trial beside " + ", ".join(support)
        else:
            message = "check the wider register and mate before local repair"
        advice.append(f"Longest contact {longest:.3f} Å · {message}")
    return advice


def _evaluate(st, keys, op, polarity, probes, maps, output, gemmi):
    sides = dict(zip(("left", "right"), keys))

    def measure(body):
        g = geometry(body, *keys, op, gemmi)
        g["base_shorts"] = base_shorts(body, keys, gemmi)
        if maps:
            inventory = _model_residues(body[0], gemmi)
            g["density"] = {side: maps.measure(inventory[k][0]) for side, k in sides.items()}
        return g

    before = measure(st)
    row = {"before": before, "holds": [], "input_alerts": _alerts(before)}
    row["input_alerts"].extend(sugar_alerts(before.get("density")))
    if polarity == "parallel":
        return dict(row, status="PARALLEL_EXCLUDED")
    if not before["wc_A"]:
        return dict(row, status="NONCANONICAL_REVIEW")
    explicit = [side for side, k in sides.items() if label(k) in probes]
    if not explicit and any(before[side]["near_boundary"] for side in sides):
        return dict(row, status="CHI_BOUNDARY_REVIEW")
    moving = explicit or [side for side in sides if before[side]["chi_class"] == "syn"]
    if probes and moving and not explicit:
        return dict(row, status="MEASURED_ONLY")
    if not moving:
        return dict(row, status="ANTI_ANTI_REVIEW")
    trial = st.clone()
    inventory = _model_residues(trial[0], gemmi)
    for side in moving:
        half_turn(inventory[sides[side]][0], gemmi)
    after = measure(trial)
    row.update(after=after, half_turn_sites=[label(sides[side]) for side in moving])
    holds = row["holds"]
    if explicit:
        holds.append("explicit_comparison_only")
    if any(after[side]["chi_class"] != "anti" or after[side]["near_boundary"] for side in sides):
        holds.append("not_clear_anti_anti")
    if "possible_hoogsteen" in row["input_alerts"]:
        holds.append("possible_hoogsteen")
    holds.extend(_alerts(after))

    def mismatch(state):
        return sum((d-2.9)**2 for d in state["wc_A"].values())

    if mismatch(after) >= mismatch(before):
        holds.append("no_contact_improvement")
    holds.extend(density_holds(before.get("density"), after.get("density"), moving))
    if holds:
        return dict(row, status="HOLD")
    return dict(row, status="ANTI_PREVIEW_REVIEW", preview=_write_preview(trial, output, gemmi))


def _check(args, stage):
    import gemmi

    sources = {}

    def take(role, path):
        sources[role] = _snapshot(stage, role, path)
        return stage/sources[role]["path"]

    st, model = _read_model(take("model", args.model), None, gemmi)
    _, _, group = _crystal(list(st.cell.parameters), st.spacegroup_hm)
    if not st.cell.is_crystal() or st.ncs:
        raise ValueError("Provide a complete asymmetric unit with a real crystal cell and no implicit NCS")
    if any(not all(map(math.isfinite, [*cra.atom.pos.tolist(), cra.atom.occ, cra.atom.b_iso,
                                        *cra.atom.aniso.elements_voigt()])) for cra in model.all()):
        raise ValueError("Non-finite model coordinates")
    if args.contacts:
        edges = list(_contact_edges(take("contacts", args.contacts), sources["model"]["sha256"]))
    else:
        edges = [(_sites(a), _sites(b), op.removeprefix("op=")) for a, b, op in args.edge]
    if not edges:
        raise ValueError("No paired sticky tracks to assess")
    sites = [key for a, b, _ in edges for key in a+b]
    if any(type(n) is not int or not isinstance(c, str) or not isinstance(i, str) for c, n, i in sites):
        raise ValueError("Invalid author residue address")
    if len(sites) != len(set(sites)):
        raise ValueError("Competing or repeated sites need separate reviewed --edge assignments")
    if not set(args.probe) <= set(map(label, sites)):
        raise ValueError("A requested comparison site is outside the sticky tracks")
    maps = None
    if args.mtz or args.main or args.difference or args.dataset_id is not None:
        if not (args.mtz and args.main and args.difference):
            raise ValueError("Use --mtz with both --main F PHI and --difference F PHI")
        maps = ParentMaps(st, take("coefficients", args.mtz), args.main, args.difference, args.dataset_id, gemmi)
    result = {"schema": "nasolve.topostitch-chi/1", "sources": sources, "edges": [],
              "maps": maps.metadata if maps else None, "inspection_required": True,
              "automatic_adoption": False, "gemmi": gemmi.__version__,
              "limitations": ["Declared terminal tracks. No identification of hydrogen bonds or Hoogsteen pairs.",
                              "Local heavy-atom contacts only. Verify hydrogen clashes and surrounding packing.",
                              "Parent maps only. No refit, omit calculation or independent validation.",
                              "Separate single-pair previews keep input Q and ADPs. No stacking or sugar repair."]}
    for index, (a, b, xyz) in enumerate(edges, 1):
        if len(a) != len(b):
            raise ValueError("Pair all selected sites one to one")
        if not isinstance(xyz, str) or not xyz:
            raise ValueError("Supply a complete crystallographic image on the right")
        op = gemmi.Op(xyz)
        if gemmi.Op(xyz).wrap() not in group.operations():
            raise ValueError("The supplied mate does not belong to the source space group")
        tracks = [directed_track(model, side, gemmi) for side in (a, b)]
        polarity = "parallel" if tracks[0]["direction"] == tracks[1]["direction"] else "antiparallel"
        pairs = [_evaluate(st, keys, op, polarity, args.probe, maps, stage/f"edge-{index}-pair-{n}.cif", gemmi)
                 for n, keys in enumerate(zip(a, b), 1)]
        result["edges"].append({"mate": _image_record(op, gemmi), "tracks": tracks,
                                "polarity": polarity, "pairs": pairs})
    _write_json(stage/"review.json", result)
    return result


def _edge_options(argv):
    """Keep the original --drawn-edge LEFT RIGHT OP spelling alongside the on/off switch."""
    words = list(sys.argv[1:] if argv is None else argv)
    for i, word in enumerate(words[:-1]):
        if word == "--":
            break
        # A site always includes its chain separator, unlike either switch value.
        if word == "--drawn-edge" and ":" in words[i + 1]:
            words[i] = "--edge"
    return words


def main(argv=None):
    parser = argparse.ArgumentParser(prog="nasolve-topostitch-chi", description=__doc__)
    parser.add_argument("model", type=Path, help="Single PDB or mmCIF asymmetric unit")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--edge", "-edge", nargs=3, action="append", metavar=("LEFT", "RIGHT", "OP"),
                        help="Paired order and right image, e.g. A:1,2 B:2,1 x,y,z. Repeat per interface. "
                             "For intended partners, see trial advice through 5.5 Å or beside a sound neighbour.")
    source.add_argument("--contacts", type=Path, help="Same-model periodic TopoStitch contacts.json")
    parser.add_argument("--drawn-edge", choices=("on", "off"), action="append", default=[],
                        help="Print repair advice for all explicit edges (default on). Use off for the original "
                             "readout. --drawn-edge LEFT RIGHT OP still means --edge LEFT RIGHT OP.")
    parser.add_argument("--mtz", type=Path, help="Matching parent coefficient MTZ, required for coordinate previews")
    parser.add_argument("--main", nargs=2, metavar=("F", "PHI"))
    parser.add_argument("--difference", nargs=2, metavar=("F", "PHI"))
    parser.add_argument("--dataset-id", type=int)
    parser.add_argument("--probe", action="append", default=[], metavar="CHAIN:NUMBER",
                        help="Explicit half-turn comparison only, even at an anti site. Never overrides parallelism.")
    parser.add_argument("--out", type=Path, required=True, help="New private directory for the review and input copies")
    args = parser.parse_args(_edge_options(argv))
    if len(set(args.drawn_edge)) > 1:
        parser.error("Choose one --drawn-edge setting for all interfaces")
    if args.contacts and "on" in args.drawn_edge:
        parser.error("Use --edge with intended partners for repair advice. --contacts only supplies candidates.")
    show_advice = args.edge is not None and "off" not in args.drawn_edge
    out = args.out
    try:
        out.parent.mkdir(parents=True, exist_ok=True)
        lock = exclusive_lock(out.parent/("."+out.name+".chi.lock")) if os.name == "posix" else nullcontext()
        with lock, TemporaryDirectory(dir=out.parent, prefix=".chi-") as tmp:
            if out.exists() or out.is_symlink():
                raise ValueError("Choose a new output directory")
            stage = Path(tmp)/"review"
            result = _check(args, stage)
            if out.exists() or out.is_symlink():
                raise ValueError("Output directory appeared during review")
            stage.rename(out)
    except (ImportError, OSError, ValueError, RuntimeError) as exc:
        print(f"Sticky-end review stopped: {exc}", file=sys.stderr)
        return 2
    if show_advice and any(edge["polarity"] == "antiparallel" for edge in result["edges"]):
        print(f"If the drawing specifies these partners, use {_DRAWN_MAX_A} Å as a trial window. "
              "Check χ, flags and density before repair.")
    for edge in result["edges"]:
        print(edge["mate"]["operator_xyz"], edge["polarity"])
        advice = _drawn_advice(edge) if show_advice else None
        for i, row in enumerate(edge["pairs"]):
            for site in (row["before"]["left"], row["before"]["right"]):
                print(f"{site['site']} {site['base']} {site['chi_deg']:+.1f}° {site['chi_class']}", end="  ")
            print(row["status"], *row["holds"])
            if advice and advice[i]:
                print("  ", advice[i])
            if row["input_alerts"]:
                print("   Source flags", ", ".join(row["input_alerts"]))
            if "preview" in row:
                print("   Separate coordinate hypothesis", out/row["preview"]["path"])
    print("Inspect", out/"review.json", "before any model change.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
