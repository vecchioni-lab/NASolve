"""Measure a named ordinary checkpoint in the physical register of its placed drawing."""
from hashlib import sha256
import json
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


def _phosphate_angles(row, points, image):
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
    return angles


def _crossover_phosphates(links, models, gemmi):
    from .cif_phosphate_oxygen_order import read_named_oxygen_order

    copies = {}
    for row in links:
        if row["design_crossover"]:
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


def measure_checkpoint(run: Path, checkpoint: str, output: Path, *, phosphate_enclosure=False):
    """Keep the original crystal operators and measure all declared links in the named model."""
    run, registry = read_registry(run)
    if output.resolve().is_relative_to(run):
        raise ValueError("Choose a new geometry report outside the numbered run.")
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
            if row["design_crossover"]:
                row["angles_degrees"] = _phosphate_angles(row, points, images[row["image_step"]])
        structures.append(measured)
    placed, current = structures
    for old, row in zip(placed, current, strict=True):
        row["placed_distance_A"] = old["distance_A"]
        if row["design_crossover"]:
            row["placed_angles_degrees"] = old["angles_degrees"]
    result = {"schema": "nasolve.pre-mr-checkpoint-geometry/1", "ranked_search": junctions["ranked_search"],
              "handoff_sha256": phaser["imported_placement"]["sha256"], "placed_model_sha256": junctions["measured_model_sha256"],
              "slice_sha256": junctions["slice_sha256"], "work_selection": receipt["work_selection"],
              "checkpoint": {"id": item["id"], "parent": item["parent"], "status": item["status"],
                             "model_sha256": item["model"]["sha256"], "reported_metrics": item.get("metrics", {})},
              "operators": operators, "physical_ends": design["ends"], "links": current}
    if phosphate_enclosure:
        result["schema"] = "nasolve.pre-mr-checkpoint-geometry/2"
        result["crossover_phosphates"] = _crossover_phosphates(current, models, gemmi)
    write_new_report(output, result)
    return result
