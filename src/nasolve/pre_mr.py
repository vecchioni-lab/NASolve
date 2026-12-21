"""Prepare portable, unplaced search bodies against a separately declared DNA target."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import subprocess
from pathlib import Path

from .automr_input import read_sequence_file
from .model_assessment import file_sha256, inspect_pdb
from .phaser import SEARCH_ORDER_POLICIES, phaser_search_parameters
from .pre_mr_reflections import OriginalFlags, select_work, verify_work_selection
from .run_context import artifact_reference
from .stitch_window import add_stitch_option


def add_pre_mr_parser(subparsers):
    parser = subparsers.add_parser(
        "premr", aliases=["pre-mr"], help="prepare DNA search models and diffraction trials before AutoMR"
    )
    parser.set_defaults(command="premr")
    actions = parser.add_subparsers(dest="pre_mr_action", required=True)
    batch = actions.add_parser("batch-prepare", help="prepare independent drawing-based searches for named crystals")
    batch.add_argument("manifest", type=Path, help="JSON table of drawings, ordered strands and original flagged MTZs")
    batch.add_argument("--out", type=Path, required=True, help="new batch output directory")
    batch.add_argument("--coot", type=Path, help="explicit headless Coot executable for canonical duplexes")
    from .pre_mr_whole import add_arguments as add_whole_arguments
    add_whole_arguments(actions)
    from .pre_mr_templates import add_template_arguments

    templates = actions.add_parser("templates", help="list local design cards or find a measured neighbour from a drawing")
    add_template_arguments(templates)
    verify = actions.add_parser(
        "verify", help="recheck frozen search inputs and the portable Phaser parameters"
    )
    verify.add_argument("packet", type=Path)
    verify.add_argument("--run", type=int, help="also verify this numbered PreMR search and its returned ranks")
    verify.add_argument("--observed-mtz", type=Path, help="replay selection against the original flagged observations")
    run = actions.add_parser("run", help="run Phaser on a verified packet and retain each ranked model and map")
    run.add_argument("packet", type=Path)
    run.add_argument("--phenix-root", type=Path, default=argparse.SUPPRESS, help="use this Phenix installation")
    run.add_argument("--timeout", type=float, metavar="SECONDS", help="seconds per Phaser search, default and maximum 1200. Warnings at 1 and 10 minutes")
    run.add_argument("--fixed-space-group", action="store_true",
                     help="test only the verified work MTZ's space-group setting, with no alternative hands")
    from .pre_mr_cut_order import CURRENT, VERSIONS

    choices = actions.add_parser("shortlist", help="compare saved cut orders without another search or refinement")
    choices.add_argument("cuts", nargs="?", type=Path, help="scored premr trace cut directory")
    choices.add_argument("--versions", action="store_true", help="list available scoring rules and exit")
    choices.add_argument("--score-version", default=CURRENT, choices=tuple(VERSIONS), help="scoring rule (default %(default)s)")
    choices.add_argument("--limit", type=int, default=3, help="initial label budget, or repair offers for coverage, expanding ties (default 3)")
    choices.add_argument("--distinct", action="store_true", help="budget distinct registers instead of labels")
    choices.add_argument("--out", type=Path, help="new directory for the comparison and editable figure")

    trace = actions.add_parser("trace", help="locate three reciprocal junctions on placed duplexes and compare ±1 bp")
    trace.add_argument("packet", type=Path)
    trace.add_argument("--run", type=int, required=True, help="numbered native search")
    trace.add_argument("--rank", type=int, required=True, help="written Phaser rank to trace")
    trace.add_argument("--observed-mtz", type=Path, help="also verify the original observations and Free R assignments")
    trace.add_argument("--topology", choices=("closed", "explore"), default="closed",
                       help="require an exact three-arm return (default) or inspect other paths without writing cuts")
    trace.add_argument("--all-paths", action="store_true",
                       help="with --topology explore, view every path and its two shifts (up to 256 paths)")
    trace.add_argument("--project-reach", action="store_true",
                       help="with --topology explore, predict six C1′ spans for each view from placed P and straight guides")
    products = trace.add_mutually_exclusive_group()
    products.add_argument("--out", type=Path, help="new JSON file, or with --topology explore a new .html plus .json")
    products.add_argument("--check", type=Path, help="with --topology explore, verify a saved .json or .html and its .json")
    products.add_argument("--cuts", type=Path, metavar="NEW", help="write nine unrepaired coordinate trials per minimum")
    trace.add_argument("--score-work", action="store_true",
                       help="with --cuts and --observed-mtz, compare predicted spans and work CC, write an editable figure")
    trace.add_argument("--reach-first", type=int, metavar="N",
                       help="with --score-work, calculate CC only for the first N registers by span, including ties and alternate labels")
    trace.add_argument("--step-along", choices=("host", "drawing"), default="host",
                       help="count ±1 bp on each placed host (default) or in the target axis direction")
    trace.add_argument("--step-axis", action="append", metavar="AXIS",
                       help="with --topology explore, step both rails of this drawing axis only. "
                            "Repeat for another axis. All three step by default.")
    trace.add_argument("--minimum", type=int, help="with --cuts, write only this numbered minimum (starting at 1)")

    pose = actions.add_parser("pose", help="measure where each submitted body sits in a written Phaser placement")
    pose.add_argument("packet", type=Path)
    pose.add_argument("--run", type=int, required=True, help="numbered native search")
    pose.add_argument("--rank", type=int, required=True, help="written native model and map to inspect")
    pose.add_argument("--observed-mtz", type=Path, help="also replay the original work and Free R assignments")
    pose.add_argument("--out", type=Path, help="write the placement measurements to a new JSON file")
    pose.add_argument("--repeat-orbits", action="store_true",
                      help="measure every crossover in finite three-arm crystal images for a repeat search")
    pose.add_argument("--project-arm", type=Path, metavar="NEW.pdb",
                      help="write the complete source arm in the crystal frame of its scored duplex core")
    expand = actions.add_parser("expand-repeat", help="write the physical strands in one measured three-arm orbit")
    expand.add_argument("packet", type=Path)
    expand.add_argument("--run", type=int, required=True, help="numbered native search")
    expand.add_argument("--rank", type=int, required=True, help="written placement to expand")
    expand.add_argument("--generator", required=True, help="full crystal operator from pose --repeat-orbits")
    expand.add_argument("--observed-mtz", type=Path, help="also verify the original work and Free R assignments")
    expand.add_argument("--out", type=Path, required=True, help="new directory for the inspection mmCIF and report")
    review = actions.add_parser("review-repeat", help="check an expanded molecule and coordinate edits against the original placement")
    review.add_argument("packet", type=Path, help="the original numbered search packet")
    review.add_argument("expansion", type=Path, help="unchanged expand-repeat directory with assembly.json and molecule.cif")
    review.add_argument("--design-label", help="display name for the target, separate from any measured shape donor")
    add_stitch_option(review)
    review.add_argument("--repair-radius", type=float, metavar="ANGSTROMS",
                        help="check a per-atom allowance from each model with C1′ fixed, without moving atoms")
    review.add_argument("--trial", nargs=2, action="append", default=[], metavar=("NAME", "CIF"),
                        help="named copy of the physical mmCIF with coordinates edited in place in the original frame (repeatable)")
    review.add_argument("--observed-mtz", type=Path, help="also recheck original work and Free R assignments")
    destination = review.add_mutually_exclusive_group(required=True)
    destination.add_argument("--out", type=Path, help="new folder for review.json and the offline index.html")
    destination.add_argument("--check", type=Path, help="recheck a saved review using the same inputs and trial names")
    compare = actions.add_parser("compare-repeats", help="compare every recorded rank of an original and a bent repeat")
    compare.add_argument("straight", type=Path, help="original complete repeat packet")
    compare.add_argument("bent", type=Path, help="bent repeat packet from the same library arm")
    compare.add_argument("--straight-run", type=int, required=True, help="original numbered search")
    compare.add_argument("--bent-run", type=int, required=True, help="bent numbered search")
    compare.add_argument("--observed-mtz", type=Path, help="also replay both work selections from the original flags")
    output = compare.add_mutually_exclusive_group(required=True)
    output.add_argument("--out", type=Path, help="fresh directory for comparison.json and an offline index.html")
    output.add_argument("--check", type=Path, help="replay and check an existing comparison without writing")
    handoff = actions.add_parser("handoff", help="receive a chosen whole-model or drawing-slice rank into ordinary PostMR and refinement")
    handoff.add_argument("packet", type=Path)
    handoff.add_argument("--run", type=int, required=True, help="numbered PreMR search")
    handoff.add_argument("--rank", type=int, required=True, help="written native placement to use")
    handoff.add_argument("--dataset", type=Path, required=True, help="matching NASolve dataset with its original measured MTZ")
    handoff.add_argument("--slice", type=Path, help="drawing-derived ASU slice, including its model and physical register")
    handoff.add_argument("--parts", type=Path, help="original parts library used to construct the slice")
    handoff.add_argument("--mutation-card", type=Path, help="physical card used to protect sites when cutting")
    handoff.add_argument("--generator", help="also retain junction measurements for this exact printed threefold image")
    handoff.add_argument("--free-label", help="original integer flag column, required for a work-only packet")
    handoff.add_argument("--test-flag-value", type=int, help="original withheld value for that flag column")
    handoff.add_argument("--amplitudes", nargs=2, metavar=("F", "SIGF"), help="mean amplitudes and sigmas in the original data")
    layout = actions.add_parser("layout", help="map a drawing's base pairs to the physical strands")
    layout.add_argument("--drawing", required=True, type=Path, help="pair register from naprep pairs")
    layout.add_argument("--target-sequences", required=True, type=Path, help="as-used 5′→3′ strands")
    layout.add_argument("--axis", required=True, action="append", help="physical axis strand, once per duplex")
    layout.add_argument("--five-prime", required=True, choices=["hydroxyl"], help="physical end chemistry")
    layout.add_argument("--strand-start", action="append", default=[], metavar="CHAIN=POSITION",
                        help="which one-based position on a closed drawing is the physical 5′ end")
    layout.add_argument("--accept-issue", action="append", default=[], metavar="CODE",
                        help="acknowledge a specific drawing issue after review")
    layout.add_argument("--out", required=True, type=Path, help="new reviewed layout folder")
    build = actions.add_parser(
        "parts", help="build independent Coot B-DNA bodies from a reviewed physical pairing register"
    )
    build.add_argument("--target-sequences", type=Path, required=True)
    build.add_argument(
        "--layout",
        type=Path,
        required=True,
        help="reviewed antiparallel pair runs and physical end chemistry",
    )
    coordinates = build.add_mutually_exclusive_group()
    coordinates.add_argument("--coot", type=Path, help="explicit headless Coot executable")
    coordinates.add_argument("--naprep-handoff", type=Path, help="extract drawn arms from a checked NAPrep prediction")
    coordinates.add_argument("--parent-pdb", type=Path, help="extract the arms from a complete canonical DNA model with 5′ OH ends")
    build.add_argument("--strand-copy", action="append", default=[], metavar="PHYSICAL=PARENT",
                       help="assign an identical sequence copy explicitly when the drawing leaves a tie")
    build.add_argument("--out", type=Path, required=True, help="new reusable parts directory")
    sibling = actions.add_parser("prepare-repeat", help="prepare one repeat from a verified three-arm packet")
    sibling.add_argument("packet", type=Path, help="original three-duplex search folder with its Free R selection")
    sibling.add_argument("--centre", required=True, help="strand spanning all three arms, e.g. G")
    sibling.add_argument("--observed-mtz", type=Path,
                         help="also recheck the original flagged MTZ and signed work indices")
    sibling.add_argument("--keep-placements", type=int, metavar="N",
                         help="request up to N Phaser outputs (default retains the parent setting)")
    sibling.add_argument("--out", type=Path, required=True, help="new separate packet, only for one repeat per ASU")
    repeat = actions.add_parser("repeat", help="map a threefold triangle design to one representative duplex arm")
    repeat.add_argument("--parts", type=Path, required=True, help="checked physical duplex parts")
    repeat.add_argument("--centre", required=True, help="the one physical strand spanning all three arms")
    repeat.add_argument("--body", help="representative arm (default prefers an arm internal to the centre strand)")
    repeat.add_argument("--out", type=Path, required=True, help="new design-repeat JSON, independent of crystal setting")
    cut = actions.add_parser("slice", help="write one intact duplex or a protected crossover slice for AutoMR")
    cut.add_argument("--parts", type=Path, required=True, help="checked drawing-defined parts library")
    cut.add_argument("--centre", required=True, help="physical strand spanning the three arms")
    cut.add_argument("--body", help="representative duplex for the default search")
    cut.add_argument("--junction", metavar="AUTO_OR_CHAIN:POSITION",
                     help="try auto or retain the physical crossover after the named site")
    cut.add_argument("--after-slot", type=int, help="explicit cut after this one-based duplex template slot")
    cut.add_argument("--mutation-card", type=Path, help="NASolve input card in physical drawing numbering")
    cut.add_argument("--protect-site", action="append", default=[], metavar="CHAIN:POSITION")
    cut.add_argument("--keep-duplex", action="append", default=[], metavar="AXIS",
                     help="keep this whole physical duplex together, for example a metal-bearing helix")
    cut.add_argument("--out", type=Path, required=True, help="new folder for the model, AutoMR card and physical site map")
    stitch = actions.add_parser("stitch-register", help="trace a reciprocal crossover one nucleotide earlier or later")
    stitch.add_argument("--target-sequences", type=Path, required=True, help="physical strand sequences used for the drawing")
    stitch.add_argument("--layout", type=Path, required=True, help="source duplex layout with original physical numbering")
    stitch.add_argument("--after", required=True, action="append", metavar="CHAIN:POSITION",
                        help="donor before the crossover; repeat for distinct equivalent junctions")
    stitch.add_argument("--out", type=Path, required=True, help="new directory for the register counts and canonical layouts")
    stitch_model = actions.add_parser("stitch-model", help="rebuild the strand sequences on a shifted crossover")
    stitch_model.add_argument("--register", type=Path, required=True, help="checked stitch-register directory")
    stitch_model.add_argument("--physical-model", type=Path, required=True,
                              help="one complete molecule in physical strand numbering, with its declared 5′ OH ends")
    stitch_model.add_argument("--offset", type=int, choices=(-1, 0, 1), required=True, help="stitch to build")
    stitch_model.add_argument("--coot", type=Path, help="headless Coot executable for changed bases")
    stitch_model.add_argument("--out", type=Path, required=True, help="new coordinate construction directory")
    bend = actions.add_parser("bend", help="bend an unplaced drawing-defined duplex for a new MR search")
    bend.add_argument("--slice", type=Path, required=True, help="original intact duplex slice")
    bend.add_argument("--parts", type=Path, required=True, help="source drawing parts used to construct the slice")
    bend.add_argument("--mutation-card", type=Path, help="physical card supplied to the original slice")
    physical_bend = actions.add_parser("bend-body", help="bend one entire physical arm from a checked parts library")
    physical_bend.add_argument("--parts", required=True, type=Path, help="original physical duplex library")
    physical_bend.add_argument("--body", required=True, help="one explicit physical body ID from parts.json")
    borrow = actions.add_parser("borrow-bend", help="carry a matched Birch duplex shape onto a complete target arm")
    from .birch_sources import add_source_options
    add_source_options(borrow)
    borrow.add_argument("--exclude", action="append", default=[], metavar="NAME",
                        help="under --source-audit, withhold a source and all derivatives (repeatable)")
    borrow.add_argument("--parts", required=True, type=Path, help="the recipient duplex library")
    borrow.add_argument("--body", required=True, help="recipient body ID in parts.json")
    borrow.add_argument("--birch-donor", required=True, nargs=2, metavar=("COLLECTION", "NAME"),
                        help="explicit measured template in the local Birch library")
    borrow.add_argument("--source-arm", required=True, help="donor axis strand in the physical drawing")
    borrow.add_argument("--source-start", required=True, type=int, help="first paired donor axis nucleotide")
    borrow.add_argument("--target-span", required=True, nargs=2, type=int, metavar=("FIRST", "LAST"),
                        help="inclusive axis nucleotides on the target, in the 5′ to 3′ direction")
    borrow.add_argument("--max-shift", required=True, type=float, help="maximum movement of any atom in angstroms")
    borrow.add_argument("--out", required=True, type=Path, help="fresh search model and replay record directory")
    for choice in (bend, physical_bend):
        choice.add_argument("--turn", type=float, required=True, help="signed total rotation in degrees across the duplex")
        choice.add_argument("--azimuth", type=float, required=True,
                          help="bend-axis azimuth from the held pair's projected side A to side B direction")
        choice.add_argument("--max-shift", type=float, required=True, help="maximum movement of any atom in angstroms")
        choice.add_argument("--window", type=int, nargs=2, action="append", metavar=("FIRST", "LAST"), default=[],
                          help="paired drawing slots over which to apply a share of the turn (default entire duplex)")
        choice.add_argument("--anchor-slot", type=int, help="paired drawing slot to hold (default middle pair)")
        choice.add_argument("--out", type=Path, required=True, help="new slice folder with proposed coordinates and physical register")
    reopen_bend = actions.add_parser("inspect-bend-body", help="replay a physical-arm bend from its registered inputs")
    reopen_bend.add_argument("--parts", required=True, type=Path)
    reopen_bend.add_argument("--bend", required=True, type=Path, help="directory containing body-bend.json and model.pdb")
    phase = actions.add_parser("placed-phases", help="phase the measured working amplitudes with a model already in the crystal")
    phase.add_argument("--asu-model", required=True, type=Path, help="one placed asymmetric unit in PDB or coordinate mmCIF with its crystal frame")
    phase.add_argument("--observed-mtz", required=True, type=Path, help="merged mean X-ray amplitudes with original Free R flags")
    phase.add_argument("--amplitudes", nargs=2, default=("F", "SIGF"), metavar=("F", "SIGF"))
    phase.add_argument("--free-label", required=True, help="original integer flag column")
    phase.add_argument("--test-flag-value", required=True, type=int, help="original held-out flag value")
    phase.add_argument("--out", required=True, type=Path, help="new directory for the work-only model-phased MTZ and report")
    shape = actions.add_parser("search-shape", help="export a checkpoint in its original search-body frame for a new MR trial")
    shape.add_argument("run_directory", type=Path, help="ordinary run that received a single-body PreMR placement")
    shape.add_argument("--checkpoint", required=True, help="named checkpoint supplying the molecular coordinates")
    shape.add_argument("--out", type=Path, required=True, help="new folder for model.pdb and its shape record")
    geometry = actions.add_parser("checkpoint-geometry", help="measure drawn strand connections in a refinement checkpoint")
    geometry.add_argument("run_directory", type=Path, help="ordinary run that received the drawing slice")
    geometry.add_argument("--checkpoint", required=True, help="explicit checkpoint ID or bookmark to measure")
    geometry.add_argument("--phosphate-enclosure", action="store_true",
                          help="check whether the four named oxygens enclose each crossover phosphorus")
    geometry.add_argument("--sugar-attachments", action="store_true",
                          help="measure the two sugar attachment lengths and C3′–C5′ span at each crossover")
    geometry.add_argument("--stitch-register", type=Path, help="replayed stitch-register packet from the same drawing and sequences")
    geometry.add_argument("--offset", type=int, choices=(-1, 0, 1), help="measure the crossover sites in this register hypothesis")
    geometry.add_argument("--out", type=Path, required=True, help="new JSON report outside the numbered run")
    joints = actions.add_parser("junctions", help="trace drawn strand connections in one written Phaser placement")
    joints.add_argument("--slice", type=Path, required=True, help="original premr slice folder")
    joints.add_argument("--parts", type=Path, required=True, help="reviewed source parts used for that slice")
    joints.add_argument("--mutation-card", type=Path, help="original physical card if supplied to slice")
    placement = joints.add_mutually_exclusive_group(required=True)
    placement.add_argument("--automr-run", type=Path, help="numbered ordinary AutoMR run for this slice")
    placement.add_argument("--packet", type=Path, help="verified PreMR search packet containing a numbered run")
    joints.add_argument("--run", type=int, help="numbered PreMR search in the packet")
    ranks = joints.add_mutually_exclusive_group()
    ranks.add_argument("--rank", type=int, help="written Phaser rank in that numbered search")
    ranks.add_argument("--all-ranks", action="store_true", help="compare the image alternatives at every written rank")
    joints.add_argument("--work-mtz", type=Path, help="original working MTZ (required for ordinary AutoMR, optional cross-check for a packet)")
    joints.add_argument("--observed-mtz", type=Path, help="recheck a packet's measured source and original Free R selection")
    joints.add_argument("--generator", help="one full operator from the measured finite images, including its lattice shift")
    joints.add_argument("--out", type=Path, required=True, help="new directory for measurements and any declared Pine continuations")
    scaffold = actions.add_parser("scaffold", help="trim and resequence one measured DNA span per physical strand")
    scaffold.add_argument("--target-sequences", type=Path, required=True)
    scaffold.add_argument("--template", type=Path, required=True, help="coordinate mmCIF, optionally gzip-compressed")
    scaffold.add_argument("--span", action="append", required=True, metavar="TARGET=LABEL:FIRST-LAST",
                          help="one forward template span per target, in mmCIF label numbering")
    scaffold.add_argument("--five-prime", choices=["hydroxyl"], required=True, help="physical target end chemistry")
    scaffold.add_argument("--coot", type=Path, help="Coot executable for changed bases")
    scaffold.add_argument("--out", type=Path, required=True, help="new measured-scaffold directory")
    prepare = actions.add_parser(
        "prepare", help="prepare an unplaced whole model or ordered search parts for Phaser"
    )
    prepare.add_argument(
        "--target-sequences",
        type=Path,
        help="chain-labelled physical DNA strands in one complete target molecule",
    )
    prepare.add_argument(
        "--target-copies",
        type=int,
        default=1,
        help="complete target molecules in the asymmetric unit (default 1)",
    )
    source = prepare.add_mutually_exclusive_group(required=True)
    source.add_argument(
        "--naprep-handoff", type=Path, help="verified AlphaFold handoff from NAPrep import or stage"
    )
    source.add_argument("--parts", type=Path, help="a NASolve duplex-parts directory")
    source.add_argument("--scaffold", type=Path, help="a verified measured-scaffold directory")
    prepare.add_argument(
        "--body", action="append", help="choose a built body by ID in search order (default all)"
    )
    prepare.add_argument("--asu-repeat", type=Path,
                         help="use one checked triangle repeat as the assumed contents of the asymmetric unit")
    prepare.add_argument("--paired-core", nargs=2, metavar=("FIRST", "LAST"), type=int,
                         help="search just these paired positions on the selected physical axis and their partners")
    prepare.add_argument("--bent-body", nargs=2, action="append", metavar=("BODY_ID", "BEND_DIRECTORY"),
                         help="replace a selected full --parts arm with its checked bend-body output (repeat per arm)")
    source.add_argument(
        "--model",
        type=Path,
        action="append",
        help="PDB search body, once per placement in the submitted order",
    )
    reflections = prepare.add_mutually_exclusive_group(required=True)
    reflections.add_argument("--work-mtz", type=Path, help="reviewed work-only amplitudes with one F/SIGF pair")
    reflections.add_argument("--observed-mtz", type=Path, help="merged measured amplitudes with original Free R flags")
    prepare.add_argument("--free-label", help="original integer Free R flag column in the observed MTZ")
    prepare.add_argument("--test-flag-value", type=int, help="original flag value denoting a withheld reflection")
    prepare.add_argument("--amplitudes", nargs=2, metavar=("F", "SIGF"),
                         help="mean amplitude and sigma labels in the observed MTZ (default F SIGF)")
    prepare.add_argument("--keep-placements", type=int, metavar="N",
                         help="request up to N ranked Phaser outputs; retain alternative orientations when N exceeds one")
    prepare.add_argument("--search-order", choices=SEARCH_ORDER_POLICIES,
                         help="record Phaser's search stages; use automatic ordering or start in the submitted order "
                              "and retain any later permutations")
    prepare.add_argument("--out", type=Path, required=True, help="new search packet directory")


def _work_observations(path: Path, selection=None, original=None) -> dict:
    try:
        import gemmi
    except ImportError as exc:
        raise ValueError("Install NASolve's topology extra to inspect the work MTZ.") from exc
    mtz = gemmi.read_mtz_file(str(path))
    if mtz.batches or [c.type for c in mtz.columns] != ["H", "H", "H", "F", "Q"]:
        raise ValueError("Supply a merged, work-only MTZ with just H K L, one amplitude and its sigma.")
    if mtz.columns[3].dataset_id != mtz.columns[4].dataset_id:
        raise ValueError("The amplitudes and sigmas belong to different MTZ datasets.")
    if not mtz.nreflections or not mtz.spacegroup or not mtz.cell.is_crystal():
        raise ValueError("The work MTZ needs observations, a unit cell and a space group.")
    if selection is not None:
        verify_work_selection(selection, mtz, original)
    elif original is not None:
        raise ValueError("This search received a work-only MTZ without a recorded original Free R selection.")
    return {
        "labels": mtz.column_labels(),
        "count": mtz.nreflections,
        "space_group": mtz.spacegroup.xhm(),
        "cell": list(mtz.cell.parameters),
        "free_set_exclusion": "original_flags" if selection is not None else "declared_by_operator",
    }


def _body_count(path: Path) -> int:
    m = inspect_pdb(path, polymer_ligand_codes=())
    if (
        m.duplicate_atom_identities
        or m.malformed_coordinate_records
        or m.heteroatom_count
        or m.zero_occupancies
        or m.missing_occupancies
        or any(
            names not in (["DA"], ["DC"], ["DG"], ["DT"])
            for names in m.polymer_residue_names_by_site.values()
        )
    ):
        raise ValueError("This pre-MR route requires one unambiguous canonical DNA body per PDB.")
    models = 0
    for row in path.read_text().splitlines():
        if row.startswith("MODEL "):
            models += 1
        if row.startswith("ATOM  "):
            xyz = [float(row[i : i + 8]) for i in (30, 38, 46)]
            if (
                not all(math.isfinite(v) for v in xyz)
                or not 0 < float(row[54:60]) <= 1
                or row[16] != " "
            ):
                raise ValueError("Choose one occupied conformer with finite search-body coordinates.")
    if models > 1:
        raise ValueError("Supply one coordinate model per search body.")
    return m.polymer_residue_count


def _reference(path: Path, packet: Path) -> dict:
    return {**artifact_reference(path, packet), "sha256": file_sha256(path)}


def composition_nucleotides(record):
    """Phaser composition count per copy under the explicitly selected ASU hypothesis."""
    if "asu_repeat" in record:
        return record["asu_repeat"]["nucleotides"]
    return record["target_nucleotides"]


def _search_schema(paired_core, asu_repeat, search_order=None, *, bent_bodies=False):
    if bent_bodies:
        return "nasolve.pre-mr-search/6" if asu_repeat else "nasolve.pre-mr-search/5"
    if search_order is not None:
        return "nasolve.pre-mr-search/4"
    if paired_core:
        return "nasolve.pre-mr-search/3"
    if asu_repeat:
        return "nasolve.pre-mr-search/2"
    return "nasolve.pre-mr-search/1"


def prepare_search(
    target: Path,
    copies: int,
    models: list[Path],
    work_mtz: Path | None,
    out: Path,
    *,
    parts_record: dict | None = None,
    prediction: dict | None = None,
    scaffold: dict | None = None,
    keep_placements: int | None = None,
    search_order: str | None = None,
    observed_mtz: Path | None = None,
    free_flags: OriginalFlags | None = None,
    source_files: dict[str, tuple[Path, str]] | None = None,
    paired_range: list[int] | None = None,
    work_parent: Path | None = None,
    bent_bodies: dict | None = None,
) -> dict:
    if copies < 1 or not models:
        raise ValueError("Supply positive target copies and at least one search body.")
    if sum(source is not None for source in (parts_record, prediction, scaffold)) > 1:
        raise ValueError("Choose one construction or prediction source for a search packet.")
    one_repeat = bool(source_files and "repeat.json" in source_files)
    if bent_bodies is not None and (not parts_record or not source_files or paired_range is not None):
        raise ValueError("Named bends require complete physical --parts arms and their construction source.")
    if one_repeat and (copies != 1 or parts_record is None or len(models) != 1 or "layout.json" not in source_files):
        raise ValueError("A one-repeat ASU needs one representative from the checked parts library.")
    if paired_range is not None:
        if not parts_record or len(models) != 1 or not source_files or "layout.json" not in source_files:
            raise ValueError("A paired core requires a single selected body from a duplex parts library.")
        source_files = {**source_files, "complete-body.pdb": (models[0], parts_record["selected"][0]["model_sha256"])}
    if out.exists() or out.is_symlink():
        raise ValueError(f"Search packet already exists: {out}")
    selection = None
    if work_parent is not None:
        if any(value is not None for value in (work_mtz, observed_mtz, free_flags)):
            raise ValueError("A matched sibling takes its working observations from one verified search.")
        parent = verify_search(work_parent)
        selection = parent.get("work_selection")
        if not selection:
            raise ValueError("The working parent must retain its original Free R selection.")
        work_mtz = work_parent / parent["work_mtz"]["relative_path"]
    if (work_mtz is None) == (observed_mtz is None) or (observed_mtz is None) != (free_flags is None):
        raise ValueError("Supply either a reviewed work MTZ or a measured MTZ with its original Free R convention.")
    reflections = work_mtz if work_mtz is not None else observed_mtz
    if not target.is_file() or not reflections.is_file() or any(not p.is_file() for p in models):
        raise ValueError("Each explicitly named target, reflection MTZ and search PDB must exist.")
    if any(p.suffix.lower() != ".pdb" for p in models):
        raise ValueError("Supply each unplaced search body as a PDB.")
    # Each invocation owns a fresh folder. setup.json appears only after reading
    # the frozen copies. A power interruption leaves the incomplete folder intact.
    out.mkdir(parents=False, exist_ok=False)
    inputs = out / "inputs"
    inputs.mkdir()
    target_file = Path(shutil.copyfile(target, inputs / "target.txt"))
    work_file = inputs / "work.mtz"
    if free_flags is None:
        shutil.copyfile(work_mtz, work_file)
    else:
        selection = select_work(observed_mtz, free_flags, destination=work_file)
    frozen_sources = {}
    origin = out / "origin"
    if source_files:
        origin.mkdir()
        for name, (source, expected) in source_files.items():
            local = Path(shutil.copyfile(source, origin / name))
            ref = _reference(local, out)
            if ref["sha256"] != expected:
                raise ValueError("A preparation source changed while freezing the packet.")
            frozen_sources[name] = ref
    strands = read_sequence_file(target_file)
    if any(set(s) - set("ACGT") for s in strands.values()):
        raise ValueError("This composition estimate supports canonical DNA strands.")
    target_nt = sum(map(len, strands.values()))
    composition = target_nt
    observations = _work_observations(work_file, selection)
    if one_repeat:
        from .pre_mr_repeat import checked_asu_repeat, read_repeat
        from .pre_mr_repeat_images import require_finite_triangle_setting

        repeat_summary = checked_asu_repeat(read_repeat(origin / "repeat.json"), target_file,
                                            origin / "layout.json", parts_record)
        composition = repeat_summary["nucleotides"]
        require_finite_triangle_setting(observations["space_group"])
    bodies, search = [], []
    core = None
    for i, source in enumerate(models, 1):
        name = f"body_{i:03d}"
        pdb = inputs / f"{name}.pdb"
        if paired_range is None:
            shutil.copyfile(source, pdb)
        else:
            from .pre_mr_core import paired_core

            coordinates, core = paired_core(origin / "complete-body.pdb", target_file, origin / "layout.json",
                                            parts_record, paired_range)
            pdb.write_bytes(coordinates)
        bodies.append({"id": name, "nucleotides": _body_count(pdb), "model": _reference(pdb, out)})
        search.append((name, pdb.relative_to(out), 1))
    if sum(body["nucleotides"] for body in bodies) > composition * copies:
        raise ValueError("The ordered search requests more nucleotides than the complete ASU target.")
    if one_repeat and core is None and bodies[0]["nucleotides"] != composition:
        raise ValueError("The frozen search model has the wrong number of sites for this design repeat.")
    eff = out / "phaser.eff"
    eff.write_text(
        phaser_search_parameters(
            work_file.relative_to(out), Path("."), composition, copies, search,
            single_cpu=True, keep_placements=keep_placements, search_order=search_order
        ),
        encoding="utf-8",
    )
    record = {
        "schema": _search_schema(core is not None, one_repeat, search_order, bent_bodies=bent_bodies is not None),
        "status": "UNPLACED",
        "target_nucleotides": target_nt,
        "target_copies": copies,
        "target": _reference(target_file, out),
        "strand_lengths": {c: len(s) for c, s in strands.items()},
        "bodies": bodies,
        "work_mtz": _reference(work_file, out),
        "observations": observations,
        "parameters": _reference(eff, out),
    }
    if selection is not None:
        record["work_selection"] = selection
    if one_repeat:
        record["asu_repeat"] = repeat_summary
    if core is not None:
        record["paired_core"] = core
    if parts_record is not None:
        parent_hashes = [core["parent_sha256"]] if core is not None else [b["model"]["sha256"] for b in bodies]
        if bent_bodies is not None:
            from .pre_mr_physical_arm import checked_bend_sources, replay_search_bends

            for name, digest in checked_bend_sources(bent_bodies, parts_record, bodies).items():
                if frozen_sources.get(name, {}).get("sha256") != digest:
                    raise ValueError("The bend source changed during search preparation.")
            submitted = [out / body["model"]["relative_path"] for body in bodies]
            parents = replay_search_bends(origin, target_file, parts_record, submitted, bent_bodies,
                                          one_repeat=one_repeat)
            parent_hashes = [file_sha256(parent) for parent in parents]
            record["bent_bodies"] = bent_bodies
        if (record["target"]["sha256"] != parts_record["target_sha256"]
                or parent_hashes != [b["model_sha256"] for b in parts_record["selected"]]):
            raise ValueError(
                "The selected parts or target changed while the search packet was being prepared."
            )
        record["parts_source"] = parts_record
    if keep_placements is not None:
        record["keep_placements"] = keep_placements
    if search_order is not None:
        record["search_order"] = search_order
    if prediction is not None:
        if (
            len(bodies) != 1 or record["target"]["sha256"] != prediction["target_sha256"]
            or bodies[0]["model"]["sha256"] != prediction["model_sha256"]
        ):
            raise ValueError("The AlphaFold handoff changed while the search was being prepared.")
        record["prediction_source"] = prediction
    if scaffold is not None:
        if (len(bodies) != 1 or record["target"]["sha256"] != scaffold["target_sha256"]
                or bodies[0]["model"]["sha256"] != scaffold["model_sha256"]):
            raise ValueError("The measured scaffold changed during search preparation.")
        record["scaffold_source"] = scaffold
    if frozen_sources:
        record["sources"] = frozen_sources
    pending = out / ".setup.json.tmp"
    pending.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    pending.rename(out / "setup.json")
    return record


def verify_search(packet: Path, *, observed_mtz: Path | None = None) -> dict:
    """Verify the completed packet from its current directory, including its executable recipe."""
    root = packet.resolve(strict=True)
    manifest = root / "setup.json"
    if manifest.is_symlink():
        raise ValueError("The search record must be local to the packet.")
    record = json.loads(manifest.read_bytes())
    if (
        not isinstance(record, dict)
        or ("search_order" in record and record["search_order"] not in SEARCH_ORDER_POLICIES)
        or record.get("schema") != _search_schema("paired_core" in record, "asu_repeat" in record,
                                                 record.get("search_order"), bent_bodies="bent_bodies" in record)
        or record.get("status") != "UNPLACED"
    ):
        raise ValueError("Expected a completed unplaced NASolve search packet.")

    def checked(ref, name):
        path = root / name
        if (
            not path.is_file()
            or not path.resolve().is_relative_to(root)
            or path.is_symlink()
            or not isinstance(ref, dict)
            or ref != _reference(path, root)
        ):
            raise ValueError(f"Missing or changed search input: {name}")
        return path

    target = checked(record.get("target"), "inputs/target.txt")
    mtz = checked(record.get("work_mtz"), "inputs/work.mtz")
    eff = checked(record.get("parameters"), "phaser.eff")
    sequences = read_sequence_file(target)
    counts = {c: len(s) for c, s in sequences.items()}
    target_nt = sum(counts.values())
    copies = record.get("target_copies")
    if (
        any(set(s) - set("ACGT") for s in sequences.values())
        or type(copies) is not int
        or copies < 1
        or record.get("strand_lengths") != counts
        or record.get("target_nucleotides") != target_nt
        or record.get("observations") != _work_observations(mtz, record.get("work_selection"), observed_mtz)
    ):
        raise ValueError("The complete target or reflection inventory disagrees with the search record.")
    bodies = record.get("bodies")
    if not isinstance(bodies, list) or not bodies:
        raise ValueError("The search record has no ordered body list.")
    core = record.get("paired_core")
    bends = record.get("bent_bodies", {})
    if "bent_bodies" in record and (not isinstance(bends, dict) or not bends or
                                    "parts_source" not in record or "paired_core" in record):
        raise ValueError("Bent bodies require registered complete physical arms.")
    if "paired_core" in record and (not isinstance(core, dict) or "parts_source" not in record or len(bodies) != 1):
        raise ValueError("A paired core needs one frozen body and its complete construction source.")
    search = []
    size = 0
    for i, body in enumerate(bodies, 1):
        name = f"body_{i:03d}"
        if not isinstance(body, dict) or body.get("id") != name:
            raise ValueError("Unexpected search body ID or search order.")
        model = checked(body.get("model"), f"inputs/{name}.pdb")
        count = _body_count(model)
        if body.get("nucleotides") != count:
            raise ValueError(f"The recorded size of {name} disagrees with its coordinates.")
        size += count
        search.append((name, model.relative_to(root), 1))
    if "asu_repeat" in record:
        from .pre_mr_repeat_images import require_finite_triangle_setting

        repeat_summary = record["asu_repeat"]
        if (not isinstance(repeat_summary, dict) or type(repeat_summary.get("nucleotides")) is not int
                or repeat_summary["nucleotides"] * 3 != target_nt or copies != 1
                or len(bodies) != 1 or (core is None and size != repeat_summary["nucleotides"])
                or "parts_source" not in record):
            raise ValueError("The one-repeat ASU disagrees with the complete target or chosen body.")
        require_finite_triangle_setting(record["observations"]["space_group"])
    composition = composition_nucleotides(record)
    expected = phaser_search_parameters(
        mtz.relative_to(root), Path("."), composition, copies, search,
        single_cpu=True, keep_placements=record.get("keep_placements"), search_order=record.get("search_order")
    )
    if size > composition * copies or eff.read_text(encoding="utf-8") != expected:
        raise ValueError(
            "The search parameters do not reproduce the complete target and ordered bodies."
        )
    expected_sources = {}
    if "parts_source" in record:
        proof = record["parts_source"]
        if not isinstance(proof, dict) or not isinstance(proof.get("selected"), list):
            raise ValueError("The parts provenance is malformed.")
        selected = proof["selected"]
        if (
            proof.get("target_sha256") != record["target"]["sha256"]
            or len(selected) != len(bodies)
            or any(
                not isinstance(row, dict) or (row.get("id") not in bends and row.get("model_sha256") != (
                    core.get("parent_sha256") if core is not None else body["model"]["sha256"]))
                for row, body in zip(selected, bodies)
            )
        ):
            raise ValueError("The parts provenance disagrees with the frozen search inputs.")
        expected_sources = {
            "parts.json": proof.get("manifest_sha256"),
            "layout.json": proof.get("layout_sha256"),
        }
        if "drawing_sha256" in proof:
            expected_sources["drawing.json"] = proof["drawing_sha256"]
        if "coordinate_inputs" in proof:
            from .pre_mr_parent import checked_source_files
            expected_sources.update(checked_source_files(proof["coordinate_inputs"]))
        if core is not None:
            expected_sources["complete-body.pdb"] = core.get("parent_sha256")
        if bends:
            from .pre_mr_physical_arm import checked_bend_sources

            expected_sources.update(checked_bend_sources(bends, proof, bodies))
    if "prediction_source" in record:
        proof = record["prediction_source"]
        if (
            expected_sources
            or not isinstance(proof, dict)
            or len(bodies) != 1
            or proof.get("model_sha256") != bodies[0]["model"]["sha256"]
            or proof.get("target_sha256") != record["target"]["sha256"]
        ):
            raise ValueError("The prediction provenance disagrees with the frozen search inputs.")
        expected_sources = {"naprep-provenance.json": proof.get("receipt_sha256")}
    if "scaffold_source" in record:
        proof = record["scaffold_source"]
        if (expected_sources or not isinstance(proof, dict) or len(bodies) != 1
                or proof.get("model_sha256") != bodies[0]["model"]["sha256"]
                or proof.get("target_sha256") != record["target"]["sha256"]):
            raise ValueError("The measured-scaffold source disagrees with the search model or target.")
        expected_sources = {"scaffold.json": proof.get("manifest_sha256"),
                            "template.cif.gz": proof.get("compressed_sha256")}
    sources = record.get("sources", {})
    if "asu_repeat" in record:
        repeat_ref = sources.get("repeat.json") if isinstance(sources, dict) else None
        if not isinstance(repeat_ref, dict):
            raise ValueError("The original triangle repeat report is missing.")
        expected_sources["repeat.json"] = repeat_ref.get("sha256")
    if not isinstance(sources, dict) or sources.keys() != expected_sources.keys():
        raise ValueError("The source receipts are incomplete.")
    for name, digest in expected_sources.items():
        checked(sources[name], f"origin/{name}")
        if sources[name]["sha256"] != digest:
            raise ValueError(f"The source receipt for {name} differs from the prepared search.")
    origin = root / "origin"
    if origin.exists() and {p.name for p in origin.iterdir()} != set(expected_sources):
        raise ValueError("The original source records disagree with the declared search route.")
    if "parts_source" in record:
        from .pre_mr_parts import verify_parts_source

        models = [root / path for _, path, _ in search]
        parents = [origin / "complete-body.pdb"] if core is not None else models
        if bends:
            from .pre_mr_physical_arm import replay_search_bends

            parents = replay_search_bends(origin, target, record["parts_source"], models, bends,
                                          one_repeat="asu_repeat" in record)
        verify_parts_source(record["parts_source"], (origin / "parts.json").read_bytes(),
                            target=target, layout=origin / "layout.json", models=parents)
        if core is not None:
            from .pre_mr_core import paired_core

            coords, expected_core = paired_core(parents[0], target, origin / "layout.json",
                                                record["parts_source"], core.get("axis_range"))
            if (json.dumps(expected_core, sort_keys=True) != json.dumps(core, sort_keys=True)
                    or models[0].read_bytes() != coords):
                raise ValueError("The frozen paired core differs from the selected sites in its parent arm.")
        if "asu_repeat" in record:
            from .pre_mr_repeat import checked_asu_repeat, read_repeat

            repeat = checked_asu_repeat(read_repeat(origin / "repeat.json"), target, origin / "layout.json",
                                        record["parts_source"])
            if repeat != record["asu_repeat"]:
                raise ValueError("The recorded ASU content differs from the design repeat.")
    elif "prediction_source" in record:
        from .pre_mr_prediction import prediction_source

        raw = (origin / "naprep-provenance.json").read_bytes()
        if record["prediction_source"] != prediction_source(json.loads(raw), raw):
            raise ValueError("The selected prediction disagrees with its original NAPrep record.")
    elif "scaffold_source" in record:
        from .pre_mr_scaffold import verify_scaffold

        if record["scaffold_source"] != verify_scaffold(
                origin / "scaffold.json", target, origin / "template.cif.gz", root / "inputs/body_001.pdb"):
            raise ValueError("The measured scaffold disagrees with its original construction record.")
    return record


def _search_body_label(search):
    count = len(search["bodies"])
    return "1 search body" if count == 1 else f"{count} search bodies"


def _show_repeat_composition(search):
    if "asu_repeat" in search:
        print(f"ASU assumption · {composition_nucleotides(search)} nt per repeat · "
              f"{search['target_nucleotides']} nt in the design.")


def pre_mr_command(args) -> int:
    try:
        if args.pre_mr_action == "batch-prepare":
            from .pre_mr_batch import prepare_batch, show_repeat_option

            report = prepare_batch(args.manifest, args.out, args.coot)
            for row in report["datasets"]:
                print(f"{row['id']}: {row['status']} · {row.get('reason') or row['packet']}")
                if row["status"] == "READY_FOR_PHASER":
                    show_repeat_option(row, args.out / row["packet"])
            print(args.out / "batch.json")
            return 0 if report["status"] == "PREPARED" else 2
        if args.pre_mr_action in ("whole", "verify-whole"):
            from .pre_mr_whole import run
            return run(args)
        if args.pre_mr_action == "templates":
            from .pre_mr_templates import report_templates

            return report_templates(args)
        if args.pre_mr_action == "placed-phases":
            from .pre_mr_placed_phases import placed_work_phases
            flags = OriginalFlags(*args.amplitudes, args.free_label, args.test_flag_value)
            result = placed_work_phases(args.asu_model, args.observed_mtz, flags, args.out)
            print(f"Assigned model phases to {result['coefficients']['phased']} working reflections. {args.out / 'working-phases.mtz'}")
            return 0
        if args.pre_mr_action == "stitch-register":
            from .pre_mr_stitch import stitch_register
            results = stitch_register(args.target_sequences, args.layout, args.after, args.out)
            for trial in results["alternatives"]:
                print(f"{trial['offset']:+d} {trial['status']}")
            print(args.out / "register.json")
            return 0
        if args.pre_mr_action == "stitch-model":
            from .pre_mr_stitch_model import build_stitch_model
            result = build_stitch_model(args.register, args.physical_model, args.offset, args.out, coot=args.coot)
            print(f"Rebuilt {len(result['base_substitutions'])} bases and measured {result['physical_links']} "
                  f"physical strand links. {args.out / 'model.pdb'}")
            return 0
        if args.pre_mr_action == "borrow-bend":
            from .pre_mr_borrow import borrow_bend
            from .pre_mr_physical_arm import require_searchable
            from .birch_sources import source_policy
            policy = source_policy(args, args.birch_donor[0], args.exclude)
            if args.exclude and policy is None:
                raise ValueError("Use --source-audit FILE to withhold named sources when borrowing.")
            report = borrow_bend(args.parts, args.body, args.out, *args.birch_donor,
                                 args.source_arm, args.source_start, args.target_span, args.max_shift, policy=policy)
            motion = report["motion"]
            print(f"Applied {motion['donor']} ({motion['entry']}) over {len(motion['pairs'])} paired positions. "
                  f"Held slot {motion['anchor_slot']}. Maximum movement {report['maximum_written_shift_A']:.3f} Å.")
            require_searchable(report, args.out / "body-bend.json")
            print(f"Unplaced target arm for search only. Check the links in {args.out / 'body-bend.json'}.")
            return 0
        if args.pre_mr_action in ("bend", "bend-body"):
            motion = dict(turn_degrees=args.turn, azimuth_degrees=args.azimuth, max_shift_A=args.max_shift,
                          windows=args.window, anchor_slot=args.anchor_slot)
            if args.pre_mr_action == "bend":
                from .pre_mr_bend import bend_slice
                bend_slice(args.slice, args.parts, args.out, mutation_card=args.mutation_card, **motion)
            else:
                from .pre_mr_physical_arm import build_physical_bend
                build_physical_bend(args.parts, args.body, args.out, **motion)
            print(f"Prepared a duplex search body with a {args.turn:g}° turn. {args.out / 'model.pdb'}")
            return 0
        if args.pre_mr_action == "inspect-bend-body":
            from .pre_mr_physical_arm import inspect_physical_bend, require_searchable
            report = inspect_physical_bend(args.parts, args.bend)
            print(f"Reproduced {report['heavy_atoms']} physical duplex atoms at {args.bend}")
            require_searchable(report, args.bend / "body-bend.json")
            return 0
        if args.pre_mr_action == "search-shape":
            from .pre_mr_search_shape import export_search_shape
            shape = export_search_shape(args.run_directory, args.checkpoint, args.out)
            print(f"Exported the shape of {shape['checkpoint']['id']} with {shape['heavy_atoms']} heavy atoms. {args.out / 'model.pdb'}")
            return 0
        if args.pre_mr_action == "checkpoint-geometry":
            from .pre_mr_checkpoint_geometry import measure_checkpoint
            result = measure_checkpoint(args.run_directory, args.checkpoint, args.out,
                                        phosphate_enclosure=args.phosphate_enclosure,
                                        sugar_attachments=args.sugar_attachments,
                                        stitch_register=args.stitch_register, offset=args.offset)
            measured = sum(row["distance_A"] is not None for row in result["links"])
            print(f"Measured {measured} of {len(result['links'])} drawn phosphodiesters in {result['checkpoint']['id']}. {args.out}")
            return 0
        if args.pre_mr_action == "junctions":
            from .pre_mr_junctions import inspect_all_ranks, inspect_junctions, inspect_ranked_junctions

            if args.all_ranks:
                if args.packet is None or args.run is None or args.generator is not None:
                    raise ValueError("--all-ranks needs a numbered PreMR packet and compares all finite images.")
                result = inspect_all_ranks(args.slice, args.parts, args.packet, args.run, args.out,
                                           work=args.work_mtz, observed_mtz=args.observed_mtz,
                                           mutation_card=args.mutation_card)
                print(f"Measured the drawing at {len(result['placements'])} written ranks. {args.out / 'all-ranks.json'}")
                return 0
            options = {"mutation_card": args.mutation_card, "generator": args.generator}
            if args.packet is None:
                if args.work_mtz is None or any(x is not None for x in (args.run, args.rank, args.observed_mtz)):
                    raise ValueError("Ordinary AutoMR inspection needs --automr-run and --work-mtz. Numbered ranks belong to --packet.")
                result = inspect_junctions(args.slice, args.parts, args.automr_run, args.work_mtz, args.out, **options)
            else:
                if args.run is None or args.rank is None:
                    raise ValueError("Choose the numbered --run and written --rank from the PreMR packet.")
                result = inspect_ranked_junctions(args.slice, args.parts, args.packet, args.run, args.rank, args.out,
                                                  work=args.work_mtz, observed_mtz=args.observed_mtz, **options)
            print(f"Measured {len(result['images']['by_operation'])} finite crystal-image alternatives. {args.out / 'junctions.json'}")
            for adjacency in result["mixed_template_adjacencies"]:
                print(f"Template step {adjacency['model_from']} to {adjacency['model_to']} represents "
                      "different physical strand connections across the three copies.")
            if args.generator:
                print(f"Registered {len(result['complete_continuations'])} repeating phosphodiesters for review.")
                distances = [edge["distance_A"] for edge in result["physical_seams"] if edge["distance_A"] is not None]
                if distances:
                    print(f"Measured O3′–P distances across the chosen seams span {min(distances):.2f}–{max(distances):.2f} Å.")
                if (result["complete_continuations"] and not result["incomplete_continuations"]
                        and not result["unmeasurable_seams"] and not result["cut_protection"]["boundary_conflicts"]):
                    print("To fit these links on the measured parent, see nasolve guide junctions.")
                else:
                    print("Inspect the physical ends and incomplete or protected seams before fitting.")
            return 0
        if args.pre_mr_action == "slice":
            from .pre_mr_slice import build_slice

            result = build_slice(args.parts, args.centre, args.out, body=args.body,
                                 junction=args.junction, after_slot=args.after_slot, mutation_card=args.mutation_card,
                                 protect_sites=args.protect_site, keep_duplexes=args.keep_duplex)
            print(f"{result['decision']} AutoMR model: {args.out / 'model.pdb'}")
            if result["cut_conflicts"]:
                print("Protected sites at the existing search boundary: " + ", ".join(result["cut_conflicts"]))
            return 0
        if args.pre_mr_action == "prepare-repeat":
            import shlex
            from .pre_mr_repeat import prepare_repeat

            result = prepare_repeat(args.packet, args.centre, args.out, observed_mtz=args.observed_mtz,
                                    keep_placements=args.keep_placements)
            _show_repeat_composition(result)
            arm = result["parts_source"]["selected"][0]
            work = result["work_selection"]
            print(f"UNPLACED · arm {arm['axis']} ({arm['id']}) · {work['work']} work · {work['withheld']} withheld.")
            check = ["nasolve", "premr", "verify", str(args.out)]
            if args.observed_mtz is None:
                print("Copied verified work and the recorded Free R selection. Original MTZ not reopened.")
            else:
                print("Original MTZ rechecked against the flags and signed working rows.")
                check.extend(["--observed-mtz", str(args.observed_mtz)])
            print("Separate preparation only. A campaign resume still uses all three arms.")
            print("  " + shlex.join(check))
            return 0
        if args.pre_mr_action == "repeat":
            from .pre_mr_repeat import library_repeat
            from .pre_mr_pose import write_new_report

            repeat = library_repeat(args.parts, args.centre, args.body)
            write_new_report(args.out, repeat)
            print(f"Selected {repeat['selected_body']} with {repeat['repeat_nucleotides']} of "
                  f"{repeat['design_nucleotides']} physical design sites. Three-arm mapping: {args.out}")
            return 0
        if args.pre_mr_action == "handoff":
            from .pre_mr_handoff import handoff_placement
            from .phaser import phaser_exit_code

            flags = None
            if args.free_label is not None or args.test_flag_value is not None or args.amplitudes is not None:
                flags = OriginalFlags(*(args.amplitudes or ("F", "SIGF")), args.free_label, args.test_flag_value)
            run = handoff_placement(args.packet, args.run, args.rank, args.dataset, original_flags=flags,
                                    slice_folder=args.slice, parts=args.parts, mutation_card=args.mutation_card,
                                    generator=args.generator)
            report = json.loads((run / "report.json").read_bytes())
            print(f"{report['message']} {report['status']}. Ordinary run: {run}")
            return phaser_exit_code(report["status"])
        if args.pre_mr_action in {"compare-repeats", "review-repeat"}:
            try:
                import gemmi  # noqa: F401
                import scipy.spatial  # noqa: F401
            except ImportError as exc:
                raise ValueError("Repeat contact checks need Gemmi and SciPy. Install NASolve with the topology-fit extra.") from exc
        if args.pre_mr_action == "review-repeat":
            from .pre_mr_repeat_review import review_repeat

            report = review_repeat(args.packet, args.expansion, args.trial, args.out or args.check,
                                   check=args.check is not None, observed_mtz=args.observed_mtz,
                                   design_label=args.design_label, repair_radius=args.repair_radius,
                                   stitch_max=args.stitch_max)
            for row in report["models"]:
                print(f"{row['name']} · {row['links_in_range']}/{len(row['steps'])} O3′–P steps in 1.25–2.10 Å, "
                      f"{row['steps_outside']} steps outside DNA reference intervals, "
                      f"{row['in_molecule']['below_2_2']} internal short contacts. "
                      f"Cell check {row['packing']['status']}. {', '.join(row['review'])}")
                if "stitch" in row:
                    summary = row["stitch"]
                    counts = summary["counts"]
                    window = report["limits"]["stitch"]
                    print(f"  Stitch starts · {counts['ROUTINE']} routine, {counts['CAUTION']} caution, "
                          f"{counts['OVER_LIMIT']} above {window['maximum_A']:g} Å. "
                          f"{summary['above_ordinary_recognition']} above {window['ordinary_recognition_A']:g} Å. "
                          f"AutoRefine {summary['autorefine']}. Geometry and native recognition still required.")
                if args.repair_radius is not None:
                    checks = [s["fixed_C1"] for s in row["steps"]]
                    print(f"  Fixed C1′ · {args.repair_radius:g} Å from this model. Steps excluded by DNA reach "
                          f"with P retained {sum(s['retained_P_excluded'] for s in checks)}, "
                          f"with P free {sum(s['new_P_excluded'] for s in checks)}. Other steps are unproven.")
            print(f"{'Verified' if args.check else 'Wrote'} {(args.out or args.check) / 'index.html'}")
            from .pre_mr_pose_guidance import show_review_replay
            show_review_replay(args)
            return 0
        if args.pre_mr_action == "compare-repeats":
            from .pre_mr_repeat_comparison import compare_repeats

            report = compare_repeats(args.straight, args.bent, args.straight_run, args.bent_run,
                                     args.out or args.check, check=args.check is not None,
                                     observed_mtz=args.observed_mtz)
            for role in ("straight", "bent"):
                ranks = report[role]["ranks"]
                closest = ranks[0]["assemblies"][ranks[0]["closest_index"]]
                print(f"{role.capitalize()} arm has {len(ranks)} written {'rank' if len(ranks) == 1 else 'ranks'}. "
                      f"At rank {ranks[0]['rank']}, the shortest maximum O3′–P gap is {closest['maximum_A']:.2f} Å. "
                      f"This assignment has {closest['in_range_crossings']} of {len(closest['crossovers'])} "
                      f"crossings in range and {closest['interarm']['below_2_2']} short contacts between arms "
                      f"({closest['interarm_overhang']['below_2_2']} involving overhangs). {closest['status']}.")
            print(f"{'Verified' if args.check else 'Wrote'} {(args.out or args.check) / 'index.html'}")
            return 0
        if args.pre_mr_action == "expand-repeat":
            from .pre_mr_assembly import expand_repeat

            assembly = expand_repeat(args.packet, args.run, args.rank, args.generator, args.out,
                                     observed_mtz=args.observed_mtz)
            gaps = [link["distance_A"] for link in assembly["crossovers"]]
            print(f"Expanded {len(assembly['strands'])} physical strands for inspection. "
                  f"{len(gaps)} crossover O3′–P distances span {min(gaps):.2f}–{max(gaps):.2f} Å. "
                  f"Coordinates and report: {args.out}")
            from .pre_mr_pose_guidance import show_expansion_review
            try:
                show_expansion_review(args, assembly)
            except (OSError, ImportError, ValueError, KeyError) as exc:
                print(f"Additional strand guidance unavailable. {exc}", file=sys.stderr)
            return 0
        if args.pre_mr_action == "shortlist":
            from .pre_mr_shortlist import command

            return command(args)
        if args.pre_mr_action == "trace":
            from .pre_mr_trace import command

            return command(args)
        if args.pre_mr_action == "pose":
            from .pre_mr_pose import check_pose_destination, read_pose, report_bytes, write_new_outputs

            destinations = [path for path in (args.out, args.project_arm) if path is not None]
            if len({p.resolve() for p in destinations}) != len(destinations):
                raise ValueError("Use different files for the pose report and the projected arm.")
            for path in destinations:
                check_pose_destination(path, args.packet)
            outputs = []
            result = read_pose(args.packet, args.run, args.rank, observed_mtz=args.observed_mtz)
            if args.repeat_orbits:
                from .pre_mr_repeat_images import measure_repeat_orbits

                result["repeat_orbits"] = measure_repeat_orbits(args.packet, result)
            if args.project_arm is not None:
                from .pre_mr_core import project_complete_arm

                if args.project_arm.suffix.lower() != ".pdb":
                    raise ValueError("Give the new projected arm a .pdb filename.")
                coordinates, result["projection"] = project_complete_arm(args.packet, result)
                if args.repeat_orbits and result["projection"] != result["repeat_orbits"]["projection"]:
                    raise ValueError("The projected coordinates changed while measuring the crossover geometry.")
                outputs.append((args.project_arm, coordinates))
            if args.out is not None:
                outputs.append((args.out, report_bytes(result)))
            write_new_outputs(outputs)
            print(f"PreMR run {args.run}, rank {args.rank}, {result['map_frame']['space_group']}.")
            for body in result["bodies"]:
                print(f"  {body['id']}: matched {body['matched_heavy_atoms']} heavy atoms, "
                      f"maximum rigid-placement difference {body['max_error_A']:.4f} Å.")
                renamed = [f"{source} → {written}" for source, written in body.get("written_chain_ids", {}).items()
                           if source != written]
                if renamed:
                    print("    Source to written PDB chains: " + ", ".join(renamed) + ".")
            if result["unplaced_bodies"]:
                print("Unplaced search bodies: " + ", ".join(result["unplaced_bodies"]))
            if "bent_bodies" in result:
                from .pre_mr_pose_guidance import show_bent_placement

                try:
                    show_bent_placement(args.packet, result)
                except OSError as exc:
                    print(f"Additional arm guidance unavailable. {exc}", file=sys.stderr)
            if "asu_repeat" in result:
                from .pre_mr_pose_guidance import show_repeat_images
                show_repeat_images(args, result)
            if args.project_arm is not None:
                print(f"  Projected {result['projection']['parent_nucleotides']} nucleotides from "
                      f"{result['projection']['scored_core_nucleotides']} scored core sites: {args.project_arm}")
            if args.out is not None:
                print(f"Placement measurements: {args.out}")
            return 0
        if args.pre_mr_action == "run":
            from .pre_mr_placements import run_search, print_result

            result = run_search(args.packet, args.phenix_root, args.timeout,
                                fixed_space_group=args.fixed_space_group)
            print_result(result, args.packet)
            if result["status"] == "OUTPUT_REVIEW":
                from .pre_mr_pose_guidance import show_repeated_body
                show_repeated_body(args.packet, result)
            if result["status"] == "PLACEMENTS_RECORDED":
                from .pre_mr_pose_guidance import _suggest
                print("Reopen this run to inspect its written ranks.")
                _suggest("verify", args.packet, "--run", result["run"])
            return 0 if result["status"] == "PLACEMENTS_RECORDED" else 3
        if args.pre_mr_action == "scaffold":
            from .pre_mr_scaffold import build_scaffold

            result = build_scaffold(args.target_sequences, args.template, args.span, args.five_prime, args.out, args.coot)
            flagged = sum(site["outside_reference"] for site in result["checks"]["substituted_base_attachments"])
            print(f"Retained {result['checks']['retained_heavy_atoms']} measured atoms and changed "
                  f"{len(result['substitutions'])} bases. Search model: {args.out / 'model.pdb'}")
            if flagged:
                print(f"{flagged} new sugar–base bond(s) fall outside the population reference. "
                      f"See the measured lengths in {args.out / 'scaffold.json'}.")
            return 0
        if args.pre_mr_action == "layout":
            from .pre_mr_drawing import parse_starts, write_layout

            result = write_layout(args.target_sequences, args.drawing, args.out, args.axis,
                                  args.five_prime, parse_starts(args.strand_start), args.accept_issue)
            print(f"Mapped the drawn pairs to {len(result['axes'])} duplexes. Layout: {args.out / 'layout.json'}")
            triangle = result["drawing"].get("triangle_register", {})
            for chain, positions in triangle.get("equivalent_starts", {}).items():
                print(f"{chain}: equivalent starts in the canonical triangle drawing: {positions}. "
                      f"Numbering starts at {result['drawing']['starts'][chain]}.")
            return 0
        if args.pre_mr_action == "verify":
            if args.run is not None:
                from .pre_mr_placements import read_numbered_search, print_result
                from .pre_mr_pose_guidance import show_verified_poses

                search, result = read_numbered_search(args.packet, args.run, observed_mtz=args.observed_mtz)
                print_result(result, args.packet)
                _show_repeat_composition(search)
                show_verified_poses(args.packet, result, search, args.observed_mtz)
                if args.observed_mtz is not None:
                    print("Verified the original measured amplitudes and Free R assignments.")
                return 0
            result = verify_search(args.packet, observed_mtz=args.observed_mtz)
            _show_repeat_composition(result)
            size = (f"{composition_nucleotides(result)} nt in the assumed ASU" if "asu_repeat" in result
                    else f"{result['target_nucleotides']} nt per target")
            print(f"Verified {args.packet}: {_search_body_label(result)}, {size}.")
            if args.observed_mtz is not None:
                print("Verified the original measured amplitudes and Free R assignments.")
            return 0
        if args.pre_mr_action == "parts":
            from .pre_mr_parts import build_parts

            parts = build_parts(args.target_sequences, args.layout, args.out, args.coot,
                                parent=args.parent_pdb, handoff=args.naprep_handoff, strand_copies=args.strand_copy)
            verb = "Built"
            if "coordinate_source" in parts:
                assignment = parts["coordinate_source"]["assignment"]
                verb = "Extracted"
                print(f"Physical to parent strand assignment: {assignment['mapping']}. "
                      f"{assignment['supported_contacts']}/{assignment['contacts']} drawn contacts within 2.2–4 Å.")
            print(
                f"{verb} {len(parts['bodies'])} independent duplexes. "
                f"Reviewed strand crossings: {len(parts['strand_crossings'])}. "
                f"Parts: {args.out / 'parts.json'}"
            )
            return 0
        target, models, provenance, prediction, scaffold = args.target_sequences, args.model, None, None, None
        sources = {}
        asu_repeat = None
        bends = None
        if args.bent_body and (args.parts is None or args.paired_core is not None):
            raise ValueError("Use --bent-body with --parts and complete physical arms.")
        if args.asu_repeat is not None:
            from .pre_mr_repeat import read_repeat

            if args.parts is None or args.body or args.target_copies != 1:
                raise ValueError("Use --asu-repeat with --parts, one ASU repeat, and the body already named in its report.")
            asu_repeat = read_repeat(args.asu_repeat)
        if args.parts is not None:
            from .pre_mr_parts import parts_search_inputs

            choice = [asu_repeat["selected_body"]] if asu_repeat is not None else args.body
            target, models, provenance, sources = parts_search_inputs(args.parts, choice, target)
            if args.bent_body:
                from .pre_mr_physical_arm import search_inputs

                models, bends, extra_sources = search_inputs(args.bent_body, target, args.parts / "layout.json",
                                                             models, provenance, one_repeat=asu_repeat is not None)
                sources.update(extra_sources)
            if asu_repeat is not None:
                sources["repeat.json"] = (args.asu_repeat, file_sha256(args.asu_repeat))
        elif args.scaffold is not None:
            from .pre_mr_scaffold import verify_scaffold

            if target is not None or args.body:
                raise ValueError("Use the complete model and target frozen in the measured scaffold.")
            folder = args.scaffold
            target, models = folder / "target.txt", [folder / "model.pdb"]
            manifest, template = folder / "scaffold.json", folder / "template.cif.gz"
            scaffold = verify_scaffold(manifest, target, template, models[0])
            sources = {"scaffold.json": (manifest, scaffold["manifest_sha256"]),
                       "template.cif.gz": (template, scaffold["compressed_sha256"])}
        elif args.naprep_handoff is not None:
            from .pre_mr_prediction import prediction_inputs

            if target is not None or args.body:
                raise ValueError(
                    "Use the complete model and physical strand list frozen in the AlphaFold handoff."
                )
            target, model, prediction = prediction_inputs(args.naprep_handoff)
            models = [model]
            sources = {
                "naprep-provenance.json": (
                    args.naprep_handoff / "naprep/naprep-provenance.json",
                    prediction["receipt_sha256"],
                )
            }
        elif target is None or args.body:
            raise ValueError(
                "Explicit PDB inputs need --target-sequences. Use --body only with --parts."
            )
        free_flags = None
        if args.observed_mtz is not None:
            free_flags = OriginalFlags(*(args.amplitudes or ("F", "SIGF")), args.free_label, args.test_flag_value)
        elif any(value is not None for value in (args.amplitudes, args.free_label, args.test_flag_value)):
            raise ValueError("Use amplitude labels and Free R selections with --observed-mtz.")
        result = prepare_search(
            target,
            args.target_copies,
            models,
            args.work_mtz,
            args.out,
            observed_mtz=args.observed_mtz,
            free_flags=free_flags,
            parts_record=provenance,
            prediction=prediction,
            scaffold=scaffold,
            keep_placements=args.keep_placements,
            search_order=args.search_order,
            source_files=sources,
            paired_range=args.paired_core,
            bent_bodies=bends,
        )
    except (RuntimeError, OSError, ValueError, subprocess.SubprocessError) as exc:
        action = ("review the repeat" if args.pre_mr_action == "review-repeat" else
                  "compare cut orders" if args.pre_mr_action == "shortlist" else
                  "trace the duplex junctions" if args.pre_mr_action == "trace" else
                  "compare the repeats" if args.pre_mr_action == "compare-repeats" else "prepare the PreMR search")
        print(f"Could not {action}: {exc}", file=sys.stderr)
        return 2
    _show_repeat_composition(result)
    print(
        f"Prepared {_search_body_label(result)} for "
        f"{result['target_copies']} × {composition_nucleotides(result)} nt in the ASU. "
        f"Phaser inputs: {args.out / 'phaser.eff'}"
    )
    if "work_selection" in result:
        selection = result["work_selection"]
        print(f"Selected {selection['work']} work reflections. Withheld {selection['withheld']} for Free R.")
    return 0
