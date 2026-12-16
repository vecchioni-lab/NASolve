"""Expand a measured, finite three-arm image onto the physical strands of a canonical DNA design."""
from __future__ import annotations

from hashlib import sha256
import math
from pathlib import Path

from .automr_input import read_sequence_file
from .model_assessment import file_sha256
from .pre_mr_parts import _P, _required_atoms
from .pre_mr_pose import check_pose_destination, read_pose, report_bytes, write_new_outputs
from .pre_mr_repeat_images import measured_repeat_arm
from .run_context import RUN_ANCHOR, resolve_artifact_path
from .topostitch_transport import crystallographic_image


def _selected_images(orbits, generator):
    import gemmi

    op = gemmi.Op(generator)
    name = op.triplet()
    for choice in orbits["by_operation"]:
        if name == choice["generator"] or name in choice["tied_generators"]:
            square = op.combine(op)
            if op.rot_type() != 3 or square.combine(op) != gemmi.Op("x,y,z"):
                raise ValueError("The chosen operator has no finite, three-copy molecular orbit.")
            return ["x,y,z", name, square.triplet()], choice
    raise ValueError("Choose a generator printed by pose --repeat-orbits for this exact rank, including its lattice shift.")


def _source_residues(model, expected_hash):
    import gemmi

    raw = model.read_bytes()
    if sha256(raw).hexdigest() != expected_hash:
        raise ValueError("The placed or projected arm changed after its crystal images were measured.")
    structure = gemmi.read_pdb_string(raw)
    if len(structure) != 1:
        raise ValueError("A repeat expansion requires one coordinate model.")
    sites = {}
    for chain in structure[0]:
        for residue in chain:
            key = chain.name, residue.seqid.num
            if residue.seqid.icode.strip() or key in sites:
                raise ValueError(f"Ambiguous residue in the representative arm at {key}.")
            sites[key] = residue.clone()
    return sites


def _image_residue(source, base, strand, pos, image):
    import gemmi

    if source.name != "D" + base:
        raise ValueError(f"The representative base differs from the design at {strand}:{pos}.")
    residue = source.clone()
    residue.seqid = gemmi.SeqId(pos, " ")
    residue.label_seq = pos
    residue.subchain = strand
    residue.entity_type = gemmi.EntityType.Polymer
    removed = []
    for i in range(len(residue) - 1, -1, -1):
        atom = residue[i]
        if atom.element.is_hydrogen:
            raise ValueError("The repeat exporter requires the canonical heavy-atom search representation.")
        if (atom.altloc != "\x00" or atom.element.name != atom.name[:1] or not 0 < atom.occ <= 1
                or not math.isfinite(atom.b_iso)):
            raise ValueError(f"Ambiguous atom identity, occupancy or displacement at {strand}:{pos} {atom.name}.")
        if pos == 1 and atom.name in _P:
            removed.append(atom.name)
            del residue[i]
            continue
        atom.pos = gemmi.Position(*image.apply(list(atom.pos)))
        if atom.aniso.nonzero():
            atom.aniso = gemmi.SMat33f(*image.rotate_tensor(atom.aniso.elements_pdb()))
    expected = _required_atoms(base, pos)
    if {atom.name for atom in residue} != expected or len(residue) != len(expected):
        raise ValueError(f"Incomplete or unexpected atoms for {strand}:{pos}. "
                         "An internal phosphate missing from the representative requires a different arm or explicit chemical construction.")
    if removed and set(removed) != _P:
        raise ValueError(f"Incomplete terminal phosphate in the representative for {strand}:{pos}.")
    return residue, sorted(removed)


def _build_molecule(strands, repeat, pose, sources, images):
    import gemmi

    frame = pose["map_frame"]
    transforms = [crystallographic_image(frame["cell"], frame["space_group"], op) for op in images]
    chain_ids = pose["bodies"][0]["chain_ids"]
    assignments = {}
    for site in repeat["sites"]:
        chain, pos = site["physical_sites"][0]
        source = sources[chain_ids[chain], pos]
        for image, physical in enumerate(site["physical_sites"]):
            assignments[tuple(physical)] = (site["base"], source, transforms[image])
    molecule = gemmi.Structure()
    molecule.name = "premr_finite_molecule"
    model = gemmi.Model("1")
    removed, entities = [], {}
    for strand, sequence in strands.items():
        if sequence not in entities:
            entity = gemmi.Entity(str(len(entities) + 1))
            entity.entity_type = gemmi.EntityType.Polymer
            entity.polymer_type = gemmi.PolymerType.Dna
            entity.full_sequence = ["D" + base for base in sequence]
            entities[sequence] = entity
        entity = entities[sequence]
        entity.subchains = [*entity.subchains, strand]
        chain = gemmi.Chain(strand)
        for pos, base in enumerate(sequence, 1):
            mapped, source, transform = assignments[strand, pos]
            if mapped != base:
                raise ValueError(f"The repeat assigns a different nucleotide at {strand}:{pos}.")
            residue, cap = _image_residue(source, base, strand, pos, transform)
            residue.entity_id = entity.name
            chain.add_residue(residue)
            if cap:
                removed.append({"strand": strand, "position": pos, "atoms": cap})
        model.add_chain(chain)
    for entity in entities.values():
        molecule.entities.append(entity)
    molecule.add_model(model)
    # One finite molecule in the written Cartesian axes. Lattice metadata
    # belongs to the source rank, which contains only its representative.
    fields = gemmi.MmcifOutputGroups(True)
    fields.cell = fields.symmetry = fields.scale = fields.origx = False
    raw = molecule.make_mmcif_document(fields).as_string().encode("utf-8")
    # Measure the actual serialized coordinates that the user will open.
    written = gemmi.make_structure_from_block(gemmi.cif.read_string(raw).sole_block())
    rounding = max(start.atom.pos.dist(end.atom.pos)
                   for start, end in zip(model.all(), written[0].all(), strict=True))
    links = []
    for chain in written[0]:
        for index in range(1, len(chain)):
            donor, acceptor = chain[index - 1], chain[index]
            distance = donor["O3'"][0].pos.dist(acceptor["P"][0].pos)
            links.append({"strand": chain.name, "after": donor.seqid.num, "distance_A": distance})
    return raw, links, removed, rounding


def physical_strands(packet, pose):
    target = resolve_artifact_path(pose["target"], packet)
    if target is None:
        raise ValueError("The physical target sequences must match the search packet.")
    strands = read_sequence_file(target)
    if file_sha256(target) != pose["target"]["sha256"]:
        raise ValueError("The physical strand sequences changed while the placement was being read.")
    return strands


def assemble_image(strands, pose, repeat, sources, orbits, generator):
    """Measure one complete finite assignment on the same written bytes used by expand-repeat."""
    images, choice = _selected_images(orbits, generator)
    raw, links, removed, rounding = _build_molecule(strands, repeat, pose, sources, images)
    by_site = {(link["strand"], link["after"]): link for link in links}
    crossings = [{**edge, "distance_A": by_site[edge["strand"], edge["after"]]["distance_A"]}
                 for edge in orbits["edges"]]
    distances = [edge["distance_A"] for edge in crossings]
    # Both serialized endpoints can move by the observed maximum rounding.
    # The orbit owner groups ties in the longest distance within 1e-7 Å.
    tolerance = 2 * rounding + 1e-7
    if abs(max(distances) - choice["maximum_A"]) > tolerance:
        raise ValueError("The expanded crossovers disagree with the measured three-arm crystal orbit.")
    if images[1] == choice["generator"] and any(
        abs(actual - expected) > tolerance for actual, expected in zip(distances, choice["distances_A"], strict=True)
    ):
        raise ValueError("A crossover has a different distance in the expanded physical strands.")
    report = {
        "schema": "nasolve.pre-mr-finite-assembly/1", "role": "inspection", "strands": strands,
        "run": pose["run"], "rank": pose["rank"], "images": images, "body_cycle": repeat["bodies"],
        "representative_chain_ids": pose["bodies"][0]["chain_ids"],
        "anchor_contexts": {"model": "directory_containing_assembly_json",
                            "source_packet": "supplied_premr_search_packet"},
        "source_packet": {name: pose[name] for name in ("setup", "result", "model", "map", "target", "sources")},
        "source_frame": pose["map_frame"], "coordinate_basis": orbits["coordinate_basis"],
        "arm_sha256": orbits["measured_model_sha256"], "max_coordinate_rounding_A": rounding,
        "centre": repeat["centre"], "centre_ends": repeat["centre_ends"],
        "physical_five_prime": "hydroxyl", "terminal_phosphates_removed": removed,
        "backbone_links": links, "crossovers": crossings,
        "model": {"anchor": RUN_ANCHOR, "relative_path": "molecule.cif", "sha256": sha256(raw).hexdigest()},
    }
    if "projection" in orbits:
        report["projection"] = orbits["projection"]
    return report, raw


def measured_expansion(packet, number, rank, generator, *, observed_mtz=None):
    """Regenerate the exact expansion from its numbered placement, including core projection."""
    pose = read_pose(packet, number, rank, observed_mtz=observed_mtz)
    strands = physical_strands(packet, pose)
    with measured_repeat_arm(packet, pose) as (model, repeat, orbits):
        sources = _source_residues(model, orbits["measured_model_sha256"])
        report, raw = assemble_image(strands, pose, repeat, sources, orbits, generator)
    return report, raw, repeat, orbits["template_breaks"]


def expand_repeat(packet, number, rank, generator, destination, *, observed_mtz=None):
    """Write a canonical physical molecule and every linear O3′–P distance, retaining the numbered run."""
    packet = Path(packet).resolve(strict=True)
    destination = Path(destination)
    check_pose_destination(destination, packet)
    report, raw, _, _ = measured_expansion(packet, number, rank, generator, observed_mtz=observed_mtz)
    outputs = [(destination / "molecule.cif", raw), (destination / "assembly.json", report_bytes(report))]
    destination.mkdir()
    try:
        write_new_outputs(outputs)
    except BaseException:
        if not any(destination.iterdir()):
            destination.rmdir()
        raise
    return report
