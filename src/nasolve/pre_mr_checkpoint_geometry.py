"""Measure a named ordinary checkpoint in the physical register of its placed drawing."""
from hashlib import sha256
import json
import math
from pathlib import Path

from .checkpoints import inherited_paths, read_registry, resolve_checkpoint
from .cif_phosphate_six_angles import PHOSPHATE_TRIPLETS, SUGAR_TRIPLETS
from .pre_mr_handoff import _received_record, received_selection
from .pre_mr_junctions import _measure
from .pre_mr_pose import heavy_atoms_from_pdb, write_new_report
from .run_context import resolve_artifact_path
from .topostitch_contacts import _angle
from .topostitch_periodic import crystal_from_pdb_bytes
from .topostitch_transport import crystallographic_image


def _physical_links(design):
    """The drawing numbers each finite strand from its own 5′ end to its 3′ end."""
    by_site = {site: (row["model_site"], image) for row in design["representatives"]
               for image, site in enumerate(row["physical_sites_by_image"])}
    crosses = {(e["from"], e["to"]) for e in design["design_crossovers"]}
    links = []
    for strand, (first, last) in design["ends"].items():
        stop = int(last.split(":")[1])
        if first != f"{strand}:1" or last != f"{strand}:{stop}":
            raise ValueError("Drawing has inconsistent physical strand ends.")
        for number in range(1, stop):
            a, b = f"{strand}:{number}", f"{strand}:{number + 1}"
            left, i = by_site[a]
            right, j = by_site[b]
            links.append({"from": a, "to": b, "source_site": left, "target_site": right,
                          "source_image": i, "target_image": j, "image_step": (j-i) % 3,
                          "design_crossover": (a, b) in crosses})
    if len(links) != design["coverage"]["physical_links"] or len(by_site) != design["coverage"]["physical_sites"]:
        raise ValueError("Physical strand coverage disagrees with the replayed drawing.")
    return links


def _stitch_hypothesis(directory, offset, design, links):
    from .pre_mr_stitch import read_register, register_choice

    record, _, files = read_register(directory)
    if (record["source_layout_sha256"] != design["layout_sha256"]
            or record["target_sha256"] != design["target_sha256"]
            or record["physical_ends"] != design["ends"]
            or record["physical_links"] != len(links)):
        raise ValueError("The stitch register must use the original drawing, experimental strands and physical ends.")
    original = register_choice(record, 0)
    source_crossings = {row["from"] for row in links if row["design_crossover"]}
    if set(original["all_crossovers_after"]) != source_crossings:
        raise ValueError("The source stitch crossovers differ from the placed drawing.")
    choice = register_choice(record, offset)
    return {"register_sha256": sha256(files["register.json"]).hexdigest(),
            "source_layout_sha256": record["source_layout_sha256"], "target_sha256": record["target_sha256"],
            "offset": offset, "coordinate_role": "MEASURED_UNDER_DECLARED_REGISTER",
            "crossovers_after": choice["all_crossovers_after"], "changed_pairs": choice["changed_pairs"],
            "noncanonical_pairs": choice["noncanonical_pairs"]}


def _crossover_geometry(row, points, image, *, sugar_attachments):
    atoms = {}
    for name in ("O3'", "C3'"):
        atoms[name] = points.get((row["source_site"], name))
    for name in ("P", "OP1", "OP2", "O5'", "C5'"):
        point = points.get((row["target_site"], name))
        atoms[name] = None if point is None else image.apply(point)
    angles = {}
    for names in (*PHOSPHATE_TRIPLETS, *SUGAR_TRIPLETS):
        xyz = [atoms[k] for k in names]
        angles["-".join(names)] = _angle(xyz) if all(p is not None for p in xyz) else None
    measured = {"angles_degrees": angles}
    if sugar_attachments:
        lengths = {}
        for a, b in (("C3'", "O3'"), ("O5'", "C5'"), ("C3'", "C5'")):
            left, right = atoms[a], atoms[b]
            lengths[f"{a}-{b}"] = math.dist(left, right) if left is not None and right is not None else None
        measured["sugar_attachments_A"] = lengths
    return measured


def _crossover_phosphates(links, models, gemmi, *, crossover="design_crossover"):
    from .cif_phosphate_oxygen_order import read_named_oxygen_order

    copies = {}
    for row in links:
        if row[crossover]:
            key = (row["source_site"], row["target_site"], row["operator"])
            copies.setdefault(key, []).append([row["from"], row["to"]])
    measurements = []
    for (donor, acceptor, op), physical_links in copies.items():
        # The strand ledger moves P onto O3′. The phosphate reader holds P fixed.
        inverse = gemmi.Op(op).inverse().triplet()
        group = {"source_site": donor, "target_site": acceptor, "physical_links": physical_links,
                 "phosphate_image": op, "donor_image": inverse}
        for label, (path, digest) in zip(("placed", "checkpoint"), models, strict=True):
            group[label] = read_named_oxygen_order(path, digest, acceptor, donor, inverse)
        measurements.append(group)
    return measurements


def measure_checkpoint(run: Path, checkpoint: str, output: Path, *, phosphate_enclosure=False, sugar_attachments=False,
                       stitch_register: Path | None = None, offset: int | None = None):
    """Keep the original crystal operators and measure all declared links in the named model."""
    run, registry = read_registry(run)
    if output.resolve().is_relative_to(run):
        raise ValueError("Choose a new geometry report outside the numbered run.")
    if (stitch_register is None) != (offset is None):
        raise ValueError("Supply both --stitch-register and --offset to measure a traced hypothesis.")
    if stitch_register is not None and output.resolve().is_relative_to(stitch_register.resolve()):
        raise ValueError("Choose a new geometry report outside the stitch register.")
    item = resolve_checkpoint(registry, checkpoint)
    paths = inherited_paths(item, run)
    report = json.loads((run / "report.json").read_bytes())
    receipt = _received_record(report, run)
    if receipt["schema"] != "nasolve.pre-mr-handoff/2" or "operators" not in receipt["chemistry"]["junctions"]:
        raise ValueError("A drawing-slice handoff with a declared crystal-image generator is required.")
    received_selection(report, run, paths["observations"])
    design = receipt["chemistry"]["design"]
    junctions = receipt["chemistry"]["junctions"]
    phaser = report["execution"]["phaser"]
    parent = resolve_artifact_path(phaser["solution_pdb"], run)
    if parent is None:
        raise ValueError("The original placed coordinates are missing or changed.")
    operators = junctions["operators"]
    links = _physical_links(design)
    hypothesis = None
    if stitch_register is not None:
        hypothesis = _stitch_hypothesis(stitch_register, offset, design, links)
        crossings = set(hypothesis["crossovers_after"])
        for row in links:
            row["stitch_crossover"] = row["from"] in crossings
    source_keys = None
    frame = junctions["frame"]
    structures = []
    models = [(parent, junctions["measured_model_sha256"]), (paths["model"], item["model"]["sha256"])]
    for path, expected_sha in models:
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != expected_sha:
            raise ValueError("The coordinates differ from the recorded checkpoint or Phaser placement.")
        gemmi, cell, group = crystal_from_pdb_bytes(raw)
        source_group = gemmi.find_spacegroup_by_name(frame["space_group"])
        if list(cell.parameters) != frame["cell"] or gemmi.find_spacegroup_by_name(group).xhm() != source_group.xhm():
            raise ValueError("The checkpoint must use the cell and setting of the placed drawing.")
        atoms = heavy_atoms_from_pdb(raw)
        if source_keys is not None and atoms.keys() != source_keys:
            raise ValueError("The checkpoint must retain the complete labelled heavy-atom inventory of the placed drawing.")
        source_keys = atoms.keys()
        points = {(f"{chain}:{n}", name): xyz for (chain, n, _, _, name, _), xyz in atoms.items()}
        images = [crystallographic_image(cell.parameters, group, operator) for operator in operators]
        measured = _measure(links, points, operators, images)
        for row in measured:
            if row["design_crossover"] or row.get("stitch_crossover"):
                row.update(_crossover_geometry(row, points, images[row["image_step"]], sugar_attachments=sugar_attachments))
        structures.append(measured)
    placed, current = structures
    for old, row in zip(placed, current, strict=True):
        row["placed_distance_A"] = old["distance_A"]
        if row["design_crossover"] or row.get("stitch_crossover"):
            row["placed_angles_degrees"] = old["angles_degrees"]
            if sugar_attachments:
                row["placed_sugar_attachments_A"] = old["sugar_attachments_A"]
    result = {"schema": "nasolve.pre-mr-checkpoint-geometry/1", "ranked_search": junctions["ranked_search"],
              "handoff_sha256": phaser["imported_placement"]["sha256"], "placed_model_sha256": junctions["measured_model_sha256"],
              "slice_sha256": junctions["slice_sha256"], "work_selection": receipt["work_selection"],
              "checkpoint": {"id": item["id"], "parent": item["parent"], "status": item["status"],
                             "model_sha256": item["model"]["sha256"], "reported_metrics": item.get("metrics", {})},
              "operators": operators, "physical_ends": design["ends"], "links": current}
    if phosphate_enclosure:
        result["schema"] = "nasolve.pre-mr-checkpoint-geometry/2"
        result["crossover_phosphates"] = _crossover_phosphates(current, models, gemmi)
    if hypothesis is not None:
        result["schema"] = "nasolve.pre-mr-checkpoint-geometry/3"
        if phosphate_enclosure:
            hypothesis["crossover_phosphates"] = _crossover_phosphates(current, models, gemmi, crossover="stitch_crossover")
        result["stitch_hypothesis"] = hypothesis
    if sugar_attachments:
        result["schema"] = "nasolve.pre-mr-checkpoint-geometry/4"
    write_new_report(output, result)
    return result
