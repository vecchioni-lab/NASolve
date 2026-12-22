"""NASolve command-line interface."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import os
import shlex
import sys
from pathlib import Path
from typing import Mapping

from .autorefine import AutoRefineError, execute_autorefine
from .autosol import AutoSolPreparationError, execute_autosol
from .automr import AutoMRInputError, ModelAssessmentError, prepare_automr
from .checkpoints import (
    CheckpointError,
    add_checkpoint,
    list_checkpoints,
    select_checkpoint,
)
from .cif_doctor_repair import RECIPE_IDS
from .config import AppConfig, ConfigError, default_config_path, load_config, save_config
from .coot_runtime import (
    CootDiscoveryError,
    discover_coot,
    installation_from_candidate as coot_from_candidate,
    remember_coot,
)
from .coot_view import (
    CootViewError, launch_coot_view, resolve_run, resolve_view_profile,
)
from .backbone import BackboneError, requested_backbone_policy, write_backbone_review
from .phenix_runtime import (
    PhenixDiscoveryError,
    discover_phenix,
    installation_from_candidate,
    remember_phenix,
)
from .phaser import PhaserExecutionError, execute_phaser
from .postmr import PostMRPreparationError, prepare_postmr
from .refine_doctor import RefineDoctorError, execute_refine_doctor


class _SingleContinuation(argparse.Action):
    """A command carrying one crystal edge must retain the user's complete choice."""

    def __call__(self, parser, namespace, values, option_string=None):
        previous = getattr(namespace, self.dest, None)
        if previous is not None and previous != values:
            raise argparse.ArgumentError(self, f"cannot combine continuation IDs {previous} and {values} in one request")
        setattr(namespace, self.dest, values)


def _phosphate_topology_arguments(parser, *, checkpoint=True):
    parser.add_argument("--registration", type=Path, help="construct registration for the written source coordinates")
    if checkpoint:
        parser.add_argument("--registration-checkpoint", metavar="ID",
                            help="follow a registered ancestor’s phosphate into the named descendant checkpoint")
    parser.add_argument("--discovery-input", type=Path, help="registered strand-end discovery input")
    parser.add_argument("--backbone-continuations", type=Path, help="explicit directed backbone connections and crystal images")


def build_parser() -> argparse.ArgumentParser:
    from .cif_generation_input import ORDINARY_INPUT_POLICY, SOURCE_SELECTED_INPUT_POLICY
    parser = argparse.ArgumentParser(prog="nasolve", description="Guarded nucleic-acid structure solution")
    parser.add_argument("--phenix-root", help="one-run Phenix root, phenix_env.sh, or executable override")
    subparsers = parser.add_subparsers(dest="command", required=True)
    from .pre_mr import add_pre_mr_parser
    add_pre_mr_parser(subparsers)
    from .training_session import add_parser as add_training_parser
    add_training_parser(subparsers)
    guide = subparsers.add_parser("guide", help="find a task, checked command example or offline guide")
    guide.add_argument("words", nargs="*", help="search examples by task, command or file")
    guide.add_argument("--route", help="task name from nasolve guide, e.g. repeat or bonds")
    guide.add_argument("--html", type=Path, help="write the offline guide to a fresh HTML file")
    configure = subparsers.add_parser("configure", help="set tool locations and personal privacy preferences")
    configure_sub = configure.add_subparsers(dest="configure_target", required=True)
    phenix = configure_sub.add_parser("phenix", help="discover, validate, and remember Phenix")
    phenix.add_argument("path", nargs="?", help="Phenix root, phenix_env.sh, or phenix executable")
    coot = configure_sub.add_parser("coot", help="discover, validate, and remember Coot")
    coot.add_argument("path", nargs="?", help="Coot executable or installation directory")
    donors = configure_sub.add_parser("private-donors", help="allow or pause private neighbour discovery")
    donors.add_argument("choice", choices=("status", "on", "off"), nargs="?", default="status")
    workspace = subparsers.add_parser(
        "workspace", help="remember or inspect the active dataset/run on this computer"
    )
    workspace_sub = workspace.add_subparsers(dest="workspace_action", required=True)
    workspace_use = workspace_sub.add_parser(
        "use", help="make a dataset or completed run the active target"
    )
    workspace_use.add_argument("target", type=Path)
    workspace_sub.add_parser("status", help="show the active dataset and run")
    workspace_sub.add_parser("clear", help="forget the active dataset and run")
    preset = subparsers.add_parser("preset", help="validate a versioned project preset")
    preset_sub = preset.add_subparsers(dest="preset_action", required=True)
    preset_check = preset_sub.add_parser("check", help="check a preset and its resource checksums")
    preset_check.add_argument("source", nargs="?", default="5w6w", help="5w6w or a preset TOML file")
    preset_check.add_argument("--json", action="store_true", help="print the structured preset record")
    campaign = subparsers.add_parser("campaign", help="plan, run, and inspect a frozen dataset campaign")
    campaign_sub = campaign.add_subparsers(dest="campaign_action", required=True)
    from .premr_campaign import add_arguments as add_drawing_search_arguments
    add_drawing_search_arguments(campaign_sub)
    campaign_plan = campaign_sub.add_parser("plan", help="freeze input and model selection without running stages")
    campaign_plan.add_argument("root", nargs="?", type=Path, default=Path("."), help="parent directory containing datasets")
    campaign_plan.add_argument("--preset", default="5w6w", help="5w6w or a preset TOML file")
    campaign_plan.add_argument("--dataset", action="append", help="exact dataset subdirectory; repeat to select several")
    campaign_plan.add_argument("--frames-dir", type=Path, help="explicit approved MR_frames catalogue root")
    campaign_plan.add_argument("--json", action="store_true", help="print the complete structured plan")
    campaign_status = campaign_sub.add_parser("status", help="verify the existing plan and its frozen inputs")
    campaign_status.add_argument("root", nargs="?", type=Path, default=Path("."), help="campaign parent directory")
    campaign_status.add_argument("--json", action="store_true", help="print structured status and integrity issues")
    campaign_run = campaign_sub.add_parser("run", help="execute or resume selected datasets sequentially")
    campaign_run.add_argument("root", nargs="?", type=Path, default=Path("."), help="campaign parent directory")
    campaign_run.add_argument("--dataset", action="append", help="exact planned dataset name; repeat to select several")
    campaign_run.add_argument(
        "--through",
        choices=("preflight", "phaser", "postmr", "autosol", "autorefine", "refine-doctor"),
        default=None,
        help=(
            "stop after this stage (default: frozen recipe endpoint; guarded recipes use autorefine); refine-doctor is an "
            "explicit continuation for AUTOREFINE_REVIEW datasets. "
            "Phaser warns at 1 and 10 minutes. Limit 20 minutes per search"
        ),
    )
    campaign_run.add_argument("--private-donors", action=argparse.BooleanOptionalAction, default=None,
                              help="list provisional donor checkpoints inside this campaign after completion "
                                   "(default on; an explicit choice persists on resume)")
    campaign_run.add_argument("--json", action="store_true", help="print structured final status without progress messages")
    campaign_run.add_argument(
        "--no-activate", action="store_true",
        help="do not make an unambiguous single-dataset result the local active Coot view",
    )
    campaign_auto = campaign_sub.add_parser(
        "auto", parents=[campaign_run], add_help=False,
        help="plan and run a new campaign with starting models and a full-auto recipe",
        description="Plan then run a fresh campaign. Requires a full-auto recipe, processed "
                    "data and an eligible model. Specify --dataset to limit the run. "
                    "The current workspace is unchanged. Use campaign run to resume.")
    campaign_auto.add_argument("--preset", required=True, help="explicit full-auto preset file")
    campaign_auto.add_argument("--frames-dir", type=Path, help="approved standard frame catalogue")
    campaign_pause = campaign_sub.add_parser("pause", help="request a pause after the active stage finishes")
    campaign_pause.add_argument("root", nargs="?", type=Path, default=Path("."), help="campaign parent directory")
    campaign_pause.add_argument("--json", action="store_true", help="print structured status")
    campaign_retry = campaign_sub.add_parser("retry", help="schedule a fresh attempt while preserving previous runs")
    campaign_retry.add_argument("root", nargs="?", type=Path, default=Path("."), help="campaign parent directory")
    campaign_retry.add_argument("--dataset", required=True, action="append", help="one exact planned dataset name")
    campaign_retry.add_argument("--json", action="store_true", help="print structured status")
    check = subparsers.add_parser("check", help="validate NASolve's runtime without solving a structure")
    check.add_argument("--offline", action="store_true", help="check the installed tools without contacting GitHub")
    automr = subparsers.add_parser(
        "automr", help="validate and freeze molecular-replacement inputs"
    )
    automr.add_argument(
        "dataset", nargs="?", type=Path,
        help="dataset directory (default: active workspace, then current directory)",
    )
    frames = automr.add_mutually_exclusive_group()
    frames.add_argument(
        "-W", "--w-frame", dest="frame", action="store_const", const="W",
        help="use the standard 5W6W/W frame",
    )
    frames.add_argument(
        "-3GBI", dest="frame", action="store_const", const="3GBI",
        help="use the standard 3GBI frame",
    )
    frames.add_argument("--frame", help="standard frame name (W, 5W6W, or 3GBI)")
    automr.add_argument("--pair", help="ordered standard-site pair, for example D:T")
    automr.add_argument(
        "--model",
        help=(
            "explicit MR model selector; in standard mode search the dataset and "
            "selected frame catalogue, otherwise use a dataset-relative model"
        ),
    )
    automr.add_argument(
        "--allow-p1-standard", action="store_true",
        help="strongly discouraged: allow a standard frame in P1 using three MR copies",
    )
    automr.add_argument(
        "--config", type=Path,
        help="input file (default: DATASET/nasolve.txt; generated there when absent)",
    )
    automr.add_argument(
        "--frames-dir", type=Path,
        help="approved MR frame directory (normally discovered from the repository/package)",
    )
    automr.add_argument(
        "--execute", action="store_true",
        help="run Phenix Phaser after the guarded preflight. Warnings at 1 and 10 minutes. Limit 20 minutes",
    )
    automr.add_argument(
        "--mirror", action="store_true",
        help="mirror the selected D/L nucleic-acid model with NARestraints before MR",
    )
    postmr = subparsers.add_parser(
        "postmr", help="prepare an accepted Phaser solution for refinement"
    )
    postmr.add_argument(
        "run", nargs="?", type=Path,
        help="completed AutoMR run directory (default: active workspace run)",
    )
    postmr.add_argument("--coot", help="one-run Coot executable override")
    postmr.add_argument("--checked-preparation", action="store_true",
                        help="check/repair dictionaries and save the exact model/restraints as a review checkpoint; retain independently checked fallbacks")
    sugar_help = "build this internal locked sugar from its card, source chemistry and workbook; repeat in construction order"
    resource_help = "NASolve resource root for this preparation, including ligands/CODE.cif and any required restraint templates"
    postmr.add_argument("--locked-sugar-site", action="append", metavar="CHAIN:RESIDUE",
                        help=sugar_help+" (requires --checked-preparation)")
    postmr.add_argument("--data-root", type=Path, metavar="DIRECTORY", help=resource_help)
    postmr.add_argument("--dictionary-input-policy", choices=(ORDINARY_INPUT_POLICY, SOURCE_SELECTED_INPUT_POLICY),
                        help="choose the Phenix input recipe (v1 uses one fixed representation, v2 selects a representation for each source)")
    postmr.add_argument("--automatic-plane-support", action="store_true",
                        help="request bounded source-checked support for missing planes; requires --checked-preparation")
    secondary_site_help = "omit pairs and stacks touching this written model site in the full-model recipe; repeat for further sites"
    postmr.add_argument("--exclude-secondary-site", action="append", metavar="CHAIN:RESIDUE",
                        help=secondary_site_help)
    postmr.add_argument("--restraint-scope", choices=("all",),
                        help="use NARestraints for model-derived pairs and all chain-order stacks")
    postmr.add_argument(
        "--allow-mr-review", action="store_true",
        help="explicitly continue from a TFZ 7.0-7.99 MR_REVIEW result",
    )
    postmr.add_argument(
        "--modified-pairs-only",
        action="store_true",
        help="guess base pairs and restrain only pairs containing a modified nucleotide",
    )
    postmr.add_argument(
        "--allow-unreviewed-backbone", action="store_true",
        help=("experimental: continue at explicitly marked non-standard backbone "
              "sites without validating their linkage chemistry"),
    )
    backbone_review = subparsers.add_parser(
        "backbone-review",
        help="inspect experimental backbone sites in Coot and record human review",
    )
    backbone_review.add_argument(
        "run", nargs="?", type=Path,
        help="NASolve run (default: active workspace run)",
    )
    backbone_review.add_argument("--coot", help="one-run Coot executable override")
    autosol = subparsers.add_parser(
        "autosol", help="run guarded MR-SAD phasing when PostMR finds a heavy atom"
    )
    autosol.add_argument(
        "run", nargs="?", type=Path,
        help="completed POSTMR_READY run directory (default: active workspace run)",
    )
    autosol.add_argument(
        "--complete-publication", action="store_true",
        help="finish a sealed checked AutoSol result save after the original process group stops; do not rerun Phenix",
    )
    autorefine = subparsers.add_parser(
        "autorefine", help="run one quiet, checkpointed Phenix refinement round"
    )
    autorefine.add_argument(
        "run", nargs="?", type=Path,
        help="completed PostMR/AutoSol run directory (default: active workspace run)",
    )
    autorefine.add_argument(
        "--from", dest="from_checkpoint",
        help="checkpoint ID or bookmark to branch from (default: current)",
    )
    autorefine.add_argument(
        "--recipe", default="AutoRefine/default",
        help="refinement recipe label recorded in provenance",
    )
    autorefine.add_argument(
        "--cycles", type=int, default=5,
        help="number of refinement macrocycles (default: 5)",
    )
    autorefine.add_argument(
        "--no-weight-search", action="store_true",
        help="disable Phenix's XYZ and ADP weight searches for this round, including when comparing starting models",
    )
    autorefine.add_argument(
        "--checked-plane-forces", action="store_true",
        help="explicit native plane-force correction for this round (qualified Phenix build required)",
    )
    phosphate_choice = autorefine.add_mutually_exclusive_group()
    phosphate_choice.add_argument("--registered-continuation", type=int, action=_SingleContinuation, metavar="ID",
        help="carry one declared crystal phosphate through ordinary refinement using checked plane forces and one worker")
    phosphate_choice.add_argument("--registered-continuations", type=int, nargs="+", action="extend", metavar="ID",
        help="fit these distinct crystal phosphates together from the same registration and carry the complete set into restarts")
    phosphate_choice.add_argument("--junctions", action="append", type=Path, metavar="FILE",
        help="fit all declared image phosphates from junctions.json, the run's premr-placement.json or a Pine "
             "preview.json. Requires --from and --native-receipt for that exact checkpoint")
    _phosphate_topology_arguments(autorefine)
    autorefine.add_argument("--helix-check", type=Path, metavar="NEW_FOLDER",
        help="also plot signed backbone residuals on the written checkpoint (inspection only)")
    autorefine.add_argument("--prepared-backbone-source", type=Path, metavar="RUN",
        help="fit a reviewed Coot/ReadySet candidate with the original Free-R flags. With --from postmr in the same run, use its recorded Coot construction. For an imported candidate give --registration-checkpoint")
    autorefine.add_argument(
        "--long-junction-fit", action="store_true",
        help="continue inherited crystal links for five cycles with up to 200 iterations, no weight search "
             "and no selection (give --from ID and --native-receipt)",
    )
    autorefine.add_argument("--native-receipt", type=Path,
        help="exact native chemistry receipt for this parent and its restraints; alone continues all inherited crystal phosphates")
    doctor = subparsers.add_parser(
        "refine-doctor",
        aliases=["refine_doctor"],
        help="audit and triage a refinement with bounded checkpoint branches",
    )
    doctor.add_argument(
        "run", nargs="?", type=Path,
        help="completed PostMR/AutoRefine run directory (default: active workspace run)",
    )
    doctor.add_argument(
        "--from", dest="from_checkpoint",
        help="checkpoint ID or bookmark to diagnose (default: current)",
    )
    doctor.add_argument("--helix-check", type=Path, metavar="NEW_FOLDER",
                        help="plot signed backbone residuals for this refinement without changing it")
    doctor.add_argument("--helix-files", type=Path, nargs=2, metavar=("MODEL", "MAP_FILE"),
                        help="inspect a model and unfilled Phenix MTZ, or matching deposited model and reflection CIFs (inspection only)")
    doctor.add_argument("--helix-work", type=Path, nargs=2, metavar=("F_SIGF", "F_MODEL"),
                        help="verify a separated P1 working set and write an unsigned trial plan with --helix-check")
    doctor.add_argument("--try-helix", type=Path, metavar="PLAN",
                        help="also run a separate matched, work-only paired-motion comparison")
    doctor.add_argument(
        "--regularize-junctions", type=Path, metavar="NEW_FOLDER",
        help="compare two five-cycle fits of all inherited crystal links from --from ID, without selection. "
             "Write the native reading and review outside the run",
    )
    doctor.add_argument(
        "--cycles", type=int,
        help="macrocycles per bounded diagnostic branch (default: 3)",
    )
    doctor.add_argument(
        "--max-trials", type=int,
        help="maximum eligible Doctor trials, 1-10 (default: 5)",
    )
    doctor.add_argument(
        "--checked-plane-forces", action="store_true",
        help="retain explicit checked plane forces in every trial (qualified Phenix build required)",
    )
    cif_doctor = subparsers.add_parser(
        "cif-doctor", help="assess component restraints or create explicit review candidates",
    )
    cif_sub = cif_doctor.add_subparsers(dest="cif_action", required=True)
    checked = cif_sub.add_parser("prepare-run", help="build and check modified-residue preparation; does not start refinement")
    checked.add_argument("run", type=Path, help="accepted AutoMR run; requires a fresh PostMR directory")
    checked.add_argument("--store", type=Path, help="optional dictionary-cache location; otherwise use the normal local cache")
    checked.add_argument("--locked-sugar-site", action="append", metavar="CHAIN:RESIDUE", help=sugar_help)
    checked.add_argument("--data-root", type=Path, metavar="DIRECTORY", help=resource_help)
    checked.add_argument("--coot", help="one-run Coot executable override")
    checked.add_argument("--allow-mr-review", action="store_true", help="explicitly allow a recorded MR_REVIEW result")
    checked.add_argument("--modified-pairs-only", action="store_true", help="restrain only pairs containing a modified nucleotide")
    checked.add_argument("--exclude-secondary-site", action="append", metavar="CHAIN:RESIDUE",
                         help=secondary_site_help)
    checked.add_argument("--restraint-scope", choices=("all",), help="restrain all model-derived pairs and chain-order stacks")
    checked.add_argument("--allow-unreviewed-backbone", action="store_true", help="allow the declared experimental backbone passthrough")
    checked.add_argument("--dictionary-input-policy", choices=(ORDINARY_INPUT_POLICY, SOURCE_SELECTED_INPUT_POLICY),
                        help="choose the Phenix input recipe (v1 uses one fixed representation, v2 selects a representation for each source)")
    checked.add_argument("--automatic-plane-support", action="store_true",
        help="obtain missing source-supported plane evidence through owned generation; repair/ReadySet qualification still applies")
    continued = cif_sub.add_parser("continue-preparation", help="start one fresh attempt from saved preparation after earlier work has stopped")
    continued.add_argument("run", type=Path)
    continued.add_argument("--after-attempt", required=True, type=int, help="exact last attempt number; use 0 if no attempt has started")
    continued.add_argument("--store", type=Path, help="optional dictionary-cache location")
    prepared = cif_sub.add_parser("prepared-result", help="read one exact checked preparation without running Coot or Phenix")
    prepared.add_argument("run", type=Path)
    prepared.add_argument("--attempt", required=True, type=int, help="exact completed preparation attempt number")
    sugar_fit = cif_sub.add_parser("fit-sugar", help="fit one checked sugar locally with Phenix and keep the result for review")
    sugar_fit.add_argument("run", type=Path, help="AutoMR run with a completed checked preparation")
    sugar_fit.add_argument("--attempt", type=int, required=True, help="exact checked preparation attempt")
    fit_action = sugar_fit.add_mutually_exclusive_group()
    fit_action.add_argument("--read-fit", type=int, metavar="N", help="read a saved local fit without running Phenix")
    fit_action.add_argument("--after-fit", type=int, metavar="N", help="start a fresh fit after this stopped unsuccessful fit")
    publish = cif_sub.add_parser("publish-preparation", help="save one exact checked preparation as the run's review checkpoint; no refinement is run")
    publish.add_argument("run", type=Path)
    publish.add_argument("--attempt", required=True, type=int, help="exact completed preparation attempt; also resumes an interrupted save of that same choice")
    publish.add_argument("--sugar-fit", type=int, metavar="M", help="publish this preparation’s numbered, locally fitted sugar")
    proof_source = publish.add_mutually_exclusive_group()
    proof_source.add_argument("--native-receipt", type=Path, help="reuse this Phenix reading of the fitted model and its exact preparation restraints")
    proof_source.add_argument("--after-native-read", type=int, metavar="N", help="retry a failed fitted-model interpretation once its named worker has stopped")
    publish.add_argument("--as-alternative", action="store_true", help="save a later attempt as a separate REVIEW checkpoint from the same frozen construction; preserve the current selection")
    preparation_status = cif_sub.add_parser("preparation-status", help="read saved preparation attempts and whether work is still running")
    preparation_status.add_argument("run", type=Path)
    backbone_review = cif_sub.add_parser("prepared-backbone", help="review local bonds, terminal phosphates and crystal partners on the recorded Coot construction")
    backbone_review.add_argument("run", type=Path, help="ordinary AutoMR run with a recorded PostMR construction")
    _phosphate_topology_arguments(backbone_review, checkpoint=False)
    backbone_review.add_argument("--candidate-model", type=Path, help="compare this unselected model with the Coot construction, using the complete crystal registration and its native receipt")
    backbone_review.add_argument("--native-receipt", type=Path, help="preserved Phenix interpretation of the candidate model and its ordered dictionaries and restraint files")
    backbone_review.add_argument("--json", action="store_true", help="include model and dictionary identities, local bonds and measured image geometry")
    cif_catalogue = cif_sub.add_parser("catalogue", help="read-only NARestraints catalogue/source coverage census")
    cif_catalogue.add_argument("--workbook", required=True, type=Path, help="explicit NARestraints Ligands.xlsx")
    cif_catalogue.add_argument("--ccd-root", required=True, type=Path,
                               help="explicit CCD directory containing a/data_CODE.cif etc.; no discovery")
    cif_catalogue.add_argument("--sulfur-phosphates", action="store_true",
                               help="read the source bond orders, leaving atoms and roles at phosphorus bonded to sulfur")
    cif_catalogue.add_argument("--oxygen-phosphates", action="store_true",
                               help="read source phosphate oxygen roles, explicit hydrogens and atom-name collisions")
    cif_catalogue.add_argument("--json", action="store_true", help="print the complete coverage census")
    sulfur_links = cif_sub.add_parser("sulfur-links", help="measure a declared phosphorothioate backbone link and its sulfur side")
    sulfur_links.add_argument("model", type=Path, help="coordinate mmCIF with an explicit covalent O3′–phosphorus connection")
    sulfur_links.add_argument("dictionary", type=Path, help="source CCD containing the exact component and its leaving-atom declarations")
    sulfur_links.add_argument("--code", required=True, help="exact component ID to measure")
    sulfur_links.add_argument("--max-step", type=float, default=2.2, metavar="ANGSTROMS",
                             help="longest incoming O3′–P bond for measuring the hand (default 2.2 Å)")
    sulfur_links.add_argument("--json", action="store_true", help="include atom roles, crystal images, four lengths and six angles")
    sulfur_component = cif_sub.add_parser("prepare-phosphorothioate",
        help="write a candidate internal deoxy phosphorothioate dictionary from two explicit chemical sources")
    sulfur_component.add_argument("source", type=Path, help="CCD definition with declared leaving atoms")
    sulfur_component.add_argument("reference", type=Path, help="numerical dictionary for the same component's dianionic free monomer")
    sulfur_component.add_argument("--code", required=True, help="exact component ID shared by both dictionaries")
    sulfur_component.add_argument("--output", type=Path, required=True, help="new component CIF for the internal monoanion")
    sulfur_component.add_argument("--json", action="store_true", help="include charge, sugar chirality, retained phosphate targets and checksums")
    link_forces = cif_sub.add_parser("link-restraints", help="check which restraints Phenix applied between two linked residues")
    link_forces.add_argument("model", type=Path, metavar="PDB_OR_RUN", help="written PDB or numbered refinement run")
    location = link_forces.add_mutually_exclusive_group(required=True)
    location.add_argument("--geometry", type=Path, metavar="GEO", help="Phenix geometry written for this PDB")
    location.add_argument("--checkpoint", help="use the recorded entrance and final geometry for this checkpoint")
    link_forces.add_argument("--link", nargs=2, type=Path, action="append", required=True, metavar=("CIF", "PHIL"),
                             help="link dictionary and its residue-selection PHIL; repeat for each link, using frozen paths in a run")
    link_forces.add_argument("--preparation-model", type=Path, help="explicit entrance PDB for a standalone file comparison")
    link_forces.add_argument("--json", action="store_true", help="include each requested and observed restraint and source checksum")
    deposition_geometry = cif_sub.add_parser("deposition-geometry", help="remeasure nucleic-acid bond and angle findings from a wwPDB validation CIF")
    deposition_geometry.add_argument("model", type=Path, help="exact coordinate mmCIF assessed by the report")
    deposition_geometry.add_argument("--validation", type=Path, required=True, help="matching wwPDB validation-data mmCIF")
    deposition_geometry.add_argument("--candidate", type=Path, help="revised coordinate mmCIF with the same atom and residue identities")
    deposition_geometry.add_argument("--family", choices=("all", "standard", "mogul"), default="all",
                                     help="reported reference family to reproduce (default: both)")
    deposition_geometry.add_argument("--json", action="store_true", help="include source hashes, atom identities, targets and coordinate measurements")
    deposition_links = cif_sub.add_parser("deposition-links", help="check ordinary nucleic-acid steps and declared O3'–P crystal links in a coordinate mmCIF")
    deposition_links.add_argument("model", type=Path, help="exact coordinate mmCIF (requires NASolve[topology])")
    deposition_links.add_argument("--processed", type=Path, help="optional returned coordinate mmCIF to check for missing covalent declarations")
    deposition_links.add_argument("--max-step", type=float, default=2.2, metavar="ANGSTROMS", help="flag O3'–P distances above this length (default 2.2 Å)")
    deposition_links.add_argument("--ordinary-steps", action="store_true", help="include each sequence step, its atom labels and three phosphate angles in the JSON reading")
    deposition_links.add_argument("--json", action="store_true", help="print distances, image angles and both file hashes")
    residue_geometry = cif_sub.add_parser("residue-geometry", help="inspect the bonds and angles Phenix used inside named residues")
    residue_geometry.add_argument("model", type=Path, metavar="PDB_OR_RUN", help="exact PDB or a numbered run with --checkpoint")
    residue_sites = residue_geometry.add_mutually_exclusive_group(required=True)
    residue_sites.add_argument("--site", action="append", metavar="CHAIN:NUMBER", help="residue to inspect (repeatable)")
    residue_sites.add_argument("--all-sites", action="store_true", help="screen every modeled residue and summarize the largest discrepancies")
    residue_geometry.add_argument("--geometry", type=Path, metavar="FINAL_GEO", help="matching final Phenix geometry for an explicit PDB")
    residue_geometry.add_argument("--sugar-pucker", action="store_true",
                                  help="measure sugar ring phase and amplitude from occupied atoms and five native bonds")
    residue_geometry.add_argument("--checkpoint", help="explicit checkpoint ID or bookmark and its recorded final geometry")
    reference = residue_geometry.add_mutually_exclusive_group()
    reference.add_argument("--reference-pdb", type=Path, metavar="PDB", help="compare with this earlier PDB and its --reference-geometry")
    reference.add_argument("--reference-checkpoint", metavar="ID", help="compare two explicit checkpoints in this run")
    residue_geometry.add_argument("--reference-geometry", type=Path, metavar="GEO", help="matching Phenix geometry for --reference-pdb")
    residue_geometry.add_argument("--json", action="store_true", help="print all observed rows, their origins and file hashes")
    phosphate_image = cif_sub.add_parser("phosphate-image", help="inspect a named O3' crystal image at a phosphate (requires NASolve[topology])")
    phosphate_image.add_argument("model", type=Path, metavar="PDB_OR_RUN", help="exact written PDB with CRYST1, or a numbered run with --checkpoint")
    phosphate_image.add_argument("--na-val-2026", action="store_true",
                                help="compare standard DNA or RNA junction bonds and angles with published outer limits")
    phosphate_image.add_argument("--all-phosphate-angles", action="store_true",
                                 help="measure six O–P–O angles and both neighboring sugar linkage angles against the supplied native GEO")
    phosphate_image.add_argument("--compare-oxygen-order", nargs=3, metavar=("REFERENCE_PDB", "P_SITE", "O3_SITE"),
                                 help="compare named OP1/OP2 order and displacement in the two O3'-P-O5' backbone frames")
    phosphate_image.add_argument("--reference-o3-image", metavar="XYZ",
                                 help="full donor image in the reference PDB for --compare-oxygen-order")
    arm = cif_sub.add_parser("build-phosphate-arm", help="build a five-atom reference start for a local sugar and phosphate fit")
    arm.add_argument("model", type=Path, help="starting PDB with an internal four-oxygen phosphate")
    arm.add_argument("--phosphate", required=True, metavar="CHAIN:NUMBER", help="ordinary receiving nucleotide")
    arm.add_argument("--o3", required=True, metavar="CHAIN:NUMBER", help="donating nucleotide")
    arm.add_argument("--o3-image", required=True, metavar="XYZ", help="donor image in the receiver's coordinate frame")
    arm.add_argument("--reference", required=True, nargs=3, metavar=("MODEL", "P_SITE", "O3_SITE"),
                     help="measured PDB or mmCIF and the two author residue identifiers")
    arm.add_argument("--reference-o3-image", required=True, metavar="XYZ", help="donor image in the reference frame")
    arm.add_argument("--reference-model", type=int, help="model number for a multi-model reference")
    arm.add_argument("--output", required=True, type=Path, help="new directory for the unselected seed and measurements")
    arm.add_argument("--json", action="store_true", help="print construction geometry and input fingerprints")
    phosphate_image.add_argument("--checkpoint", help="read this checkpoint ID or bookmark and its recorded final geometry")
    phosphate_image.add_argument("--phosphate", metavar="CHAIN:NUMBER", help="coordinate site containing P for an explicit or nearest-image inspection")
    phosphate_image.add_argument("--o3", metavar="CHAIN:NUMBER", help="coordinate site containing O3' for an explicit or nearest-image inspection")
    image_choice = phosphate_image.add_mutually_exclusive_group(required=True)
    image_choice.add_argument("--o3-image", metavar="XYZ", help="full fractional operation applied to O3', including any cell translation")
    image_choice.add_argument("--nearest-image", action="store_true", help="compare the closest two crystal copies of the named O3' to the named P")
    image_choice.add_argument("--registered-continuation", type=int, action=_SingleContinuation, metavar="ID",
                              help="read this declared O3'-to-P connection in its registered source frame")
    image_choice.add_argument("--saved-continuation", action="store_true",
                              help="read the crystal bond and native forces saved by this numbered phosphate refinement")
    image_choice.add_argument("--saved-continuation-id", type=int, action=_SingleContinuation, metavar="ID",
                              help="inspect this member of the phosphate set fitted in the named checkpoint")
    phosphate_image.add_argument("--restraint-deviations", action="store_true",
                                help="measure the saved fit's bond, four angles and three torsions against the native targets and intact links")
    phosphate_image.add_argument("--flanking-geometry", action="store_true",
                                help="read the fitted bond and both residues' internal bonds and angles alongside the matching intact links")
    phosphate_image.add_argument("--torsion-response", action="store_true",
                                help="also report each periodic torsion's barrier height fraction and relative turning force")
    _phosphate_topology_arguments(phosphate_image)
    phosphate_image.add_argument("--duplex-partners", nargs=2, metavar=("O3_PARTNER", "P_PARTNER"),
                                 help="measure oxygen direction across two assigned stacked pairs; give each opposite CHAIN:NUMBER")
    phosphate_image.add_argument("--partner-images", nargs=2, metavar=("O3_MATE", "P_MATE"),
                                 help="crystal image of each partner relative to its paired residue (default x,y,z for both)")
    phosphate_image.add_argument("--geometry", type=Path, help="optional matching Phenix GEO with printed bonds and nonbonded contacts")
    phosphate_image.add_argument("--native-receipt", type=Path, help="optional preserved linked native capture for intact backbone references in the same model")
    phosphate_image.add_argument("--json", action="store_true", help="include exact inputs, atom inventory and printed terms")
    cif_link_native = cif_sub.add_parser("link-native", help="read-only comparison of source links with a preserved native capture")
    cif_link_native.add_argument("manifest", type=Path, help="explicit source-link manifest")
    cif_link_native.add_argument("--native-receipt", required=True, type=Path, help="exact preserved native_receipt.json; no native execution")
    cif_link_native.add_argument("--json", action="store_true", help="print complete source/native link evidence")
    cif_links = cif_sub.add_parser("link-plan", help="read-only reciprocal source-port contracts for declared sites")
    cif_links.add_argument("manifest", type=Path, help="schema-1 manifest with explicit hashed relative source/model/context inputs")
    cif_links.add_argument("--json", action="store_true", help="print complete both-end source-link evidence")
    cif_site = cif_sub.add_parser("site-plan", help="read-only explicit single-site source projection contract")
    cif_site.add_argument("dictionary", type=Path, help="explicit source component dictionary")
    cif_site.add_argument("--code", required=True, help="exact source and model component code")
    cif_site.add_argument("--workbook", required=True, type=Path, help="explicit NARestraints Ligands.xlsx")
    cif_site.add_argument("--model", required=True, type=Path, help="explicit single-model PDB without alternate conformers")
    cif_site.add_argument("--context", required=True, type=Path, help="explicit schema-1 site/port context JSON")
    cif_site.add_argument("--candidate", type=Path, help="optional projected source CIF for exact retained-table comparison")
    cif_site.add_argument("--json", action="store_true", help="print the complete source/site contract")
    cif_fana = cif_sub.add_parser("fana", help="read-only FANA source identity and candidate preservation")
    cif_fana.add_argument("dictionary", type=Path, help="explicit source component dictionary")
    cif_fana.add_argument("--code", required=True, help="exact component and NARestraints code")
    cif_fana.add_argument("--workbook", required=True, type=Path, help="explicit NARestraints Ligands.xlsx")
    cif_fana.add_argument("--candidate", type=Path, help="optional complete candidate dictionary to assess")
    cif_fana.add_argument("--bond-representation-policy",
                          choices=["cif-source-declared-neutral-purine-aromatic-v1",
                                   "cif-source-declared-neutral-6-oxo-purine-aromatic-v1"],
                          help="explicit existing representation policy; default exact source bonds")
    cif_fana.add_argument("--json", action="store_true", help="print source and candidate preservation evidence")
    cif_profile = cif_sub.add_parser("profile", help="read-only source topology and attachment-port evidence")
    cif_profile.add_argument("dictionary", type=Path, help="explicit source component dictionary")
    cif_profile.add_argument("--code", required=True, help="exact component and NARestraints code")
    cif_profile.add_argument("--workbook", required=True, type=Path, help="explicit NARestraints Ligands.xlsx")
    cif_profile.add_argument("--carbon-bridges", action="store_true",
                             help="identify a branched 2′,4′ carbon bridge and its terminal bond order")
    cif_profile.add_argument("--check-at-pair", action="store_true",
                             help="compare canonical pairing contacts to adenine with the source ring chemistry")
    cif_profile.add_argument("--explain-base-roles", action="store_true",
                             help="check whether a workbook base role covers part of an unmatched sugar")
    cif_profile.add_argument("--json", action="store_true", help="print complete topology and source-state evidence")
    cif_assess = cif_sub.add_parser("assess", help="read-only dictionary/effective-bundle assessment")
    cif_assess.add_argument("dictionaries", nargs="*", type=Path)
    cif_assess.add_argument("--run", type=Path, help="assess a completed run's frozen checkpoint bundle")
    cif_assess.add_argument("--bundle", type=Path, help="assess an activated portable runtime bundle")
    cif_assess.add_argument("--checkpoint", help="checkpoint ID/bookmark (requires --run)")
    cif_assess.add_argument("--template-bonds", action="store_true",
                            help="measure heavy-atom bonds in each dictionary coordinate set against its own distance targets")
    cif_assess.add_argument("--bond-targets", nargs="?", const=True, type=Path, metavar="GEO",
                            help="compare the bond lengths and sigmas Phenix requested with the supplied CIFs; give a GEO with --model, or use the recorded geometry with --run")
    cif_assess.add_argument("--b-factors-at", action="append", metavar="CHAIN:NUMBER",
                            help="read a residue's saved B factors and occupancies and compare them with the refinement parent (requires --run)")
    cif_assess.add_argument(
        "--refined-planes", nargs="?", const=True, type=Path, metavar="GEO",
        help="inspect component planes and measure ring-to-tip distances with a model and its GEO, or at a named run checkpoint",
    )
    cif_assess.add_argument(
        "--refined-links", action="store_true",
        help="compare inter-residue bonds with the checked preparation and show the most compressed and extended supplied distances before and after refinement (requires --run)",
    )
    cif_assess.add_argument(
        "--contacts-at", action="append", metavar="CHAIN:NUMBER",
        help="read Phenix nonbonded contacts for this residue before and after refinement; may be repeated (requires --run)",
    )
    cif_assess.add_argument(
        "--min-contact-overlap", type=float, metavar="ANGSTROMS",
        help="list every printed contact at the chosen sites whose overlap reaches this value (requires --contacts-at)",
    )
    cif_assess.add_argument("--model", type=Path, help="optional PDB atom inventory (standalone only)")
    cif_assess.add_argument("--stage", choices=("source", "effective", "standalone"), default="standalone")
    cif_assess.add_argument("--output", type=Path, help="new JSON receipt; existing files are refused")
    cif_assess.add_argument("--json", action="store_true", help="print the full JSON receipt")
    pucker = cif_sub.add_parser("explain-pucker", help="compare an isolated Phenix sugar adjustment with the installed targets")
    pucker.add_argument("qualification", type=Path, help="completed two-seed native job directory")
    pucker.add_argument("--json", action="store_true", help="show the component, native inputs and exact checks")
    verify_pucker = cif_sub.add_parser("verify-pucker", help="verify both native and literal isolated RNA targets")
    verify_pucker.add_argument("qualification", type=Path, help="original two-seed qualification with the recorded adjustment")
    verify_pucker.add_argument("literal", type=Path, help="fresh directory for the two literal native reads, or existing directory with --replay")
    verify_pucker.add_argument("--replay", action="store_true", help="check both saved jobs without executing refinement or new native reads")
    verify_pucker.add_argument("--json", action="store_true", help="show the source, candidate and receipt bindings")
    cif_compare = cif_sub.add_parser("compare", help="compare exact same-code source/candidate chemistry")
    cif_compare.add_argument("source", type=Path)
    cif_compare.add_argument("candidate", type=Path)
    cif_compare.add_argument("--output", type=Path, help="new JSON comparison receipt")
    cif_compare.add_argument("--json", action="store_true", help="print the full JSON receipt")
    cif_prepare = cif_sub.add_parser("prepare", help="write an explicit source-preserving derivative")
    cif_prepare.add_argument("dictionary", type=Path)
    cif_prepare.add_argument("--recipe", required=True,
                             choices=RECIPE_IDS)
    cif_prepare.add_argument("--output", required=True, type=Path, help="new candidate CIF path")
    cif_prepare.add_argument("--report", type=Path, help="new JSON preparation receipt")
    cif_prepare.add_argument("--json", action="store_true", help="print the full JSON receipt")
    cif_generate = cif_sub.add_parser(
        "generate-candidate", help="generate an independent eLBOW candidate for review without adoption",
    )
    cif_generate.add_argument("source", type=Path, help="explicit source chemistry dictionary")
    cif_generate.add_argument("--code", required=True, help="exact source component code")
    cif_generate.add_argument("--output-parent", required=True, type=Path,
                              help="parent for a fresh candidate directory outside the source directory")
    cif_generate.add_argument("--timeout-seconds", type=int, default=600,
                              help="positive native generation timeout (default: 600 seconds)")
    cif_generate.add_argument("--json", action="store_true", help="print the full generation receipt")
    checkpoints = subparsers.add_parser(
        "checkpoints", help="list, bookmark, import, or select refinement checkpoints"
    )
    checkpoint_sub = checkpoints.add_subparsers(dest="checkpoint_action", required=True)
    checkpoint_list = checkpoint_sub.add_parser("list", help="list the checkpoint tree")
    checkpoint_list.add_argument("run", nargs="?", type=Path)
    capture = checkpoint_sub.add_parser("capture-native", help="read a checkpoint's linked geometry with the configured Phenix")
    capture.add_argument("run", nargs="?", type=Path)
    capture.add_argument("--from", dest="from_checkpoint", required=True, help="explicit checkpoint ID or bookmark")
    capture.add_argument("--out", type=Path, required=True, help="new evidence directory outside the numbered run")
    capture.add_argument("--json", action="store_true", help="print the portable receipt path and input hashes")
    checkpoint_add = checkpoint_sub.add_parser(
        "add", help="bookmark the current checkpoint or import a manual model"
    )
    checkpoint_add.add_argument("run", nargs="?", type=Path)
    checkpoint_add.add_argument("--name", required=True, help="user-visible checkpoint name")
    checkpoint_add.add_argument("--model", type=Path, help="manual PDB model to import")
    checkpoint_add.add_argument(
        "--mtz", type=Path,
        help="deliberate replacement observation MTZ for an imported model",
    )
    checkpoint_add.add_argument(
        "--from", dest="from_checkpoint",
        help="parent checkpoint ID or bookmark (default: current)",
    )
    checkpoint_use = checkpoint_sub.add_parser("use", help="select a reusable checkpoint")
    checkpoint_use.add_argument(
        "run_or_checkpoint",
        help="run path, or checkpoint ID/bookmark when an active run is selected",
    )
    checkpoint_use.add_argument(
        "checkpoint", nargs="?",
        help="checkpoint ID/bookmark when an explicit run path is supplied",
    )
    show = subparsers.add_parser(
        "show", help="open a run stage in Coot or save a refinement density comparison"
    )
    show.add_argument(
        "target", nargs="?",
        help="run directory, 'last', or omit to use the active run (or newest run in the active dataset)",
    )
    show.add_argument(
        "dataset", nargs="?", type=Path,
        help="dataset directory required by 'show last'",
    )
    show.add_argument(
        "--stage", choices=("automr", "postmr", "autosol", "autorefine"),
        help="view a specific stage instead of the selected current checkpoint",
    )
    show.add_argument(
        "--checkpoint",
        help="open a specific checkpoint without changing the current selection",
    )
    show.add_argument(
        "--preparation-attempt", type=int,
        help="inspect an exact checked CIF Doctor preparation, including a retained fallback; "
             "uses the original MR map and does not select a refinement checkpoint",
    )
    show.add_argument("--coot", help="one-run Coot executable override")
    show.add_argument("--density-html", type=Path, metavar="NEW.html",
                      help="save a local page to measure distances and angles in the refinement and parent "
                           "on the fixed child map, without launching Coot (requires --checkpoint and --site)")
    show.add_argument("--site", action="extend", nargs="+", metavar="CHAIN:NUMBER",
                      help="sites in the written asymmetric unit for --density-html, e.g. A:12 B:4")
    from .bench_commands import add_commands
    add_commands(subparsers, autorefine, checkpoint_list)
    return parser


def _narestraints_version() -> str:
    try:
        return importlib.metadata.version("NARestraints")
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


def _run_report_path(path: Path) -> Path:
    selected = path.expanduser().resolve()
    return selected if selected.name == "report.json" else selected / "report.json"


def _workspace_dataset(
    explicit: Path | None,
    config: AppConfig,
    *,
    current_directory_fallback: bool = True,
) -> Path:
    value: Path | None = explicit
    if value is None and config.workspace.dataset:
        value = Path(config.workspace.dataset)
    if value is None and current_directory_fallback:
        value = Path(".")
    if value is None:
        raise ConfigError(
            "No active dataset. Run 'nasolve workspace use DATASET' or pass a path."
        )
    dataset = value.expanduser().resolve()
    if not dataset.is_dir():
        raise ConfigError(f"Workspace dataset does not exist: {dataset}")
    return dataset


def _workspace_run(explicit: Path | None, config: AppConfig) -> Path:
    value = explicit or (Path(config.workspace.run) if config.workspace.run else None)
    if value is None:
        raise ConfigError(
            "No active run. Run 'nasolve workspace use RUN' or pass a run path."
        )
    report_path = _run_report_path(value)
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigError(f"Active run has no readable report: {report_path}") from exc
    if not isinstance(report, Mapping):
        raise ConfigError(f"Active run report is not a JSON object: {report_path}")
    if report.get("workflow") != "automr":
        raise ConfigError(f"Active run is not a NASolve AutoMR run: {report_path.parent}")
    return report_path.parent


def _remember_workspace(config: AppConfig, run: Path) -> None:
    resolved = run.expanduser().resolve()
    config.workspace.run = str(resolved)
    config.workspace.dataset = str(
        resolved.parent.parent if resolved.parent.name == "AutoMR" else resolved.parent
    )


def _remember_single_campaign_view(
    args: argparse.Namespace, result: Mapping[str, object]
) -> Path | None:
    """Make one verified campaign result accessible as bare 'nasolve show'.

    Only a clearly selected single dataset may change machine-local workspace
    convenience state. Scientific plans, runs, checkpoint selection and
    multi-dataset batch behavior are never modified.
    """
    if getattr(args, "no_activate", False) or result.get("integrity") != "OK":
        return None
    execution = result.get("execution")
    if not isinstance(execution, Mapping):
        return None
    progress = execution.get("datasets")
    if not isinstance(progress, list):
        return None
    selected = args.dataset
    if selected is None:
        planned = result.get("datasets")
        if not isinstance(planned, list) or len(planned) != 1:
            return None
        selected_id = planned[0].get("id") if isinstance(planned[0], Mapping) else None
    elif len(selected) == 1:
        selected_id = selected[0]
    else:
        return None
    if not isinstance(selected_id, str) or not selected_id or "/" in selected_id or "\\" in selected_id or selected_id in {".", ".."}:
        return None
    matches = [
        item for item in progress
        if isinstance(item, Mapping) and item.get("id") == selected_id
    ]
    if len(matches) != 1:
        return None
    item = matches[0]
    if item.get("status") not in {"PAUSED", "SOLVED", "AWAITING_INSPECTION"}:
        return None
    # A worker may have written MR_SUCCESS just before the coordinator
    # stopped the timed-out group. Keep the previous workspace active.
    if item.get("next_stage") == "phaser":
        return None
    if item.get("integrity", "OK") != "OK":
        return None
    candidate = item.get("run")
    if not isinstance(candidate, str):
        return None
    relative = Path(candidate)
    if (
        relative.is_absolute() or len(relative.parts) != 3
        or relative.parts[:2] != (selected_id, "AutoMR")
        or not relative.parts[2].startswith("run_")
        or not relative.parts[2][4:].isdigit()
    ):
        return None
    root = args.root.expanduser().resolve()
    actual = root / relative
    report_path = actual / "report.json"
    try:
        # Resolve only an owned, readable run. No scanning other campaigns,
        # fallback to an older result, or silent path substitution.
        if (
            not actual.resolve().is_relative_to(root)
            or actual.resolve().parent != (root / selected_id / "AutoMR").resolve()
        ):
            return None
        report = json.loads(report_path.read_text(encoding="utf-8"))
        if (
            not isinstance(report, Mapping)
            or report.get("workflow") != "automr"
            or report.get("stage") not in {"phaser", "postmr", "autosol", "autorefine", "refine-doctor"}
        ):
            return None
    except (OSError, ValueError, TypeError):
        return None
    config = load_config()
    _remember_workspace(config, actual)
    save_config(config)
    return actual


def _workspace(args: argparse.Namespace) -> int:
    try:
        config = load_config()
        if args.workspace_action == "clear":
            config.workspace.dataset = None
            config.workspace.run = None
            saved_at = save_config(config)
            print("Active NASolve workspace cleared.")
            print(f"Saved: {saved_at}")
            return 0
        if args.workspace_action == "use":
            target = args.target.expanduser().resolve()
            report_path = _run_report_path(target)
            if report_path.is_file():
                run = _workspace_run(target, config)
                _remember_workspace(config, run)
            else:
                if not target.is_dir():
                    raise ConfigError(f"Workspace target does not exist: {target}")
                config.workspace.dataset = str(target)
                config.workspace.run = None
            saved_at = save_config(config)
            print(f"Active dataset: {config.workspace.dataset}")
            print(f"Active run: {config.workspace.run or 'none'}")
            print(f"Saved: {saved_at}")
            return 0
        print(f"Active dataset: {config.workspace.dataset or 'none'}")
        print(f"Active run: {config.workspace.run or 'none'}")
        print(f"Configuration: {default_config_path()}")
        return 0
    except ConfigError as exc:
        print(f"Workspace error: {exc}", file=sys.stderr)
        return 2


def _preset(args: argparse.Namespace) -> int:
    from .presets import PresetError, load_preset

    try:
        preset = load_preset(args.source)
    except PresetError as exc:
        print(f"Preset error: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(preset.to_dict(), indent=2, sort_keys=True))
    else:
        print(f"Preset: {preset.id} {preset.version}")
        print(f"Source: {preset.source}")
        print(f"Configuration SHA-256: {preset.config_sha256}")
        print(f"Validated resources: {len(preset.resources)}")
        print("Recipe 5'-phosphate/OP3 sites: " + (", ".join(preset.terminal_phosphate_sites) or "none"))
    return 0


def _show_automatic_steps(args: argparse.Namespace) -> None:
    names = [word for name in args.dataset or () for word in ("--dataset", name)]
    command = ["nasolve"]
    if args.phenix_root:
        command.extend(["--phenix-root", str(args.phenix_root)])
    plan = ["nasolve", "campaign", "plan", str(args.root), "--preset", str(args.preset), *names]
    if args.frames_dir:
        plan.extend(["--frames-dir", str(args.frames_dir)])
    run = [*command, "campaign", "run", str(args.root), *names, "--no-activate"]
    if args.through:
        run.extend(["--through", args.through])
    if args.private_donors is not None:
        run.append("--private-donors" if args.private_donors else "--no-private-donors")
    print("Campaign frozen. Equivalent steps")
    print("  " + shlex.join(plan))
    print("  " + shlex.join(run), flush=True)


def _campaign(args: argparse.Namespace) -> int:
    if args.campaign_action == "premr":
        from .premr_campaign import command
        return command(args)
    from .campaigns import CampaignError, plan_campaign

    try:
        if args.campaign_action == "plan":
            result = plan_campaign(
                args.root,
                preset=args.preset,
                datasets=tuple(args.dataset) if args.dataset is not None else None,
                frames_directory=args.frames_dir,
            )
        else:
            from .campaign_execution import (
                execute_campaign, execution_status, request_pause, retry_dataset,
            )

            if args.campaign_action in {"auto", "run"}:
                options = {}
                datasets = tuple(args.dataset) if args.dataset is not None else None
                if args.campaign_action == "auto":
                    planned = plan_campaign(args.root, preset=args.preset, datasets=datasets,
                                            frames_directory=args.frames_dir, require_full_auto=True)
                    options["expected_fingerprint"] = planned["fingerprint"]
                    if not args.json:
                        _show_automatic_steps(args)
                result = execute_campaign(
                    args.root, datasets=datasets, through=args.through,
                    private_donors=args.private_donors, phenix_root=args.phenix_root,
                    progress=None if args.json else lambda message: print(message, flush=True),
                    **options,
                )
            elif args.campaign_action == "pause":
                result = request_pause(args.root)
            elif args.campaign_action == "retry":
                if len(args.dataset) != 1:
                    raise CampaignError("campaign retry requires exactly one --dataset")
                result = retry_dataset(args.root, args.dataset[0])
            else:
                result = execution_status(args.root)
    except (CampaignError, ConfigError) as exc:
        print(f"Campaign error: {exc}", file=sys.stderr)
        return 2
    activated_view: Path | None = None
    if args.campaign_action == "run":
        try:
            activated_view = _remember_single_campaign_view(args, result)
        except (OSError, ConfigError, ValueError) as exc:
            # A machine-local shortcut must never retroactively fail an
            # already completed scientific stage.
            print(f"Workspace view not updated: {exc}", file=sys.stderr)
    counts = result["counts"]
    execution = result.get("execution")
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Campaign: {args.root.expanduser().resolve()}")
        print(f"Plan: {result['plan_path']}")
        print(f"Preset: {result['preset']['id']} {result['preset']['version']}")
        if execution is None:
            print("Input and model selection only; scientific preflight and stage execution are pending.")
            print(
                f"Datasets: {counts['total']} total, {counts['discovered']} discovered, "
                f"{counts['blocked']} blocked"
            )
        else:
            print(f"Execution: {execution['state']}")
            print(f"Datasets: {counts['total']} planned")
            if execution.get("pause_requested"):
                print("Pause requested; the active stage will finish before execution stops.")
        shortlist = result.get("private_donors")
        if shortlist and shortlist["status"] == "COMPLETE":
            print(f"Private donor candidates: {len(shortlist['candidates'])} (campaign-local, inspection required)")
            for candidate in shortlist["candidates"]:
                print(f"  {candidate['dataset']} / {candidate['source']['checkpoint_id']}: "
                      f"{candidate['model']['relative_path']}")
            if shortlist["recipients"] or shortlist["unavailable"]:
                print("  Use campaign status --json for recipient comparisons and unavailable evidence.")
        elif shortlist and shortlist["status"] == "DISABLED":
            print("Private donor discovery disabled for this campaign.")
        if "integrity" in result:
            print(f"Frozen input integrity: {result['integrity']}")
        progress_by_id = {
            item["id"]: item for item in execution["datasets"]
        } if execution is not None else {}
        for planned in result["datasets"]:
            item = {**planned, **progress_by_id.get(planned["id"], {})}
            integrity = f"; integrity {item['integrity']}" if "integrity" in item else ""
            print(f"  {item['id']}: {item['status']}{integrity}")
            effective = planned.get("effective_config")
            if effective is not None:
                from .phosphate import phosphate_intent_summary
                print("    " + phosphate_intent_summary(
                    effective.get("allow_op3_sites", []), effective.get("phosphate_intent")))
                if effective.get("sequence_reference"):
                    print(f"    Sequence reference: {effective['sequence_reference']}")
                if effective.get("sequence_thread"):
                    print(f"    Sequence thread: {effective['sequence_thread']['id']}")
                provider = effective.get("model_provider") or {}
                if effective.get("mode") == "nonstandard":
                    print("    Mode: nonstandard prepared-model")
                    selector = provider.get("selector")
                    if isinstance(selector, str) and selector:
                        selection = provider.get("selection")
                        selection_text = (
                            "explicit" if selection == "user-forced"
                            else "discovered" if selection == "single-pdb-discovery"
                            else str(selection or "provider")
                        )
                        location = provider.get("location", "dataset")
                        print(
                            f"    Model: {selector} ({selection_text}; {location})"
                        )
                    sequence_source = effective.get("sequence_source")
                    if isinstance(sequence_source, dict):
                        source_kind = sequence_source.get("kind")
                        source_selector = sequence_source.get("selector")
                        if source_kind == "sequence-file":
                            print(f"    Sequence source: {source_selector} (frozen file)")
                        elif source_kind == "inline-config":
                            print("    Sequence source: nasolve.txt [sequences]")
                elif effective.get("model_selector"):
                    location = provider.get("location", "explicit")
                    print(
                        f"    Model override: {effective['model_selector']} "
                        f"({location})"
                    )
            if item.get("provisional"):
                if item["status"] == "NO_SOLUTION":
                    print("    PROVISIONAL FULL-AUTO RESULT · No placement to take forward. "
                          "Check the Phaser log, search model and crystal setting.")
                elif item.get("checkpoint"):
                    print("    PROVISIONAL FULL-AUTO RESULT · Inspect maps, model and decisions before accepting.")
                elif item.get("next_stage") == "postmr":
                    print("    PROVISIONAL FULL-AUTO RESULT · Check the selected placement, setting and contacts.")
                    if item.get("status") == "PAUSED":
                        print("    For nonstandard MR_SUCCESS with seven DNA strands in a separate "
                              "sequence file · nasolve guide --route full-auto")
                else:
                    print("    PROVISIONAL FULL-AUTO RESULT · Check the stage and diagnostic before continuing.")
            for note in item.get("preparation_notes", []):
                print("    Preparation note: " + note)
            for warning in item.get("scientific_warnings", []):
                print("    WARNING: " + str(warning))
            if item.get("provisional_selection"):
                selection = item["provisional_selection"]
                print(f"    Automatic working choice: {selection['selected_checkpoint']}; prior current: {selection['previous_current']}; not user-approved")
            if item.get("diagnostic"):
                print(f"    {item['diagnostic']}")
            if item.get("run"):
                print(f"    Run: {args.root.expanduser().resolve() / item['run']}")
            if item.get("next_stage"):
                print(f"    Next stage: {item['next_stage']}")
            if item.get("checkpoint"):
                print(f"    Checkpoint: {item['checkpoint']}")
                if item.get("run"):
                    command = [
                        "nasolve", "show", str(args.root.expanduser().resolve() / item["run"]),
                        "--checkpoint", item["checkpoint"],
                    ]
                    print(f"    Inspect: {shlex.join(command)}")
            if item.get("numerical_success"):
                print("    Numerical refinement criteria passed; inspect the model and maps.")
            if item.get("duplicate_of"):
                print(f"    Same observation bytes as {item['duplicate_of']}")
            for issue in item.get("integrity_issues", []):
                print(f"    {issue}")
        for issue in result.get("integrity_issues", []):
            print(f"  {issue}")
        if activated_view is not None:
            print("Active Coot view: nasolve show (selected run's current checkpoint)")
    flagged = counts["blocked"] or result.get("integrity") == "DRIFT"
    if execution is not None:
        flagged = flagged or any(
            item["status"] in {"BLOCKED", "NO_SOLUTION", "AWAITING_INSPECTION", "DRIFT"}
            for item in execution["datasets"]
        )
    if execution is not None:
        flagged = flagged or any(item.get("scientific_warnings") for item in execution["datasets"])
    return 3 if flagged else 0


def _configure_phenix(path: str | None) -> int:
    candidate = path
    if not candidate:
        if not sys.stdin.isatty():
            print("Phenix path is required in non-interactive mode.", file=sys.stderr)
            return 2
        candidate = input("Phenix installation folder or phenix_env.sh: ").strip()
    try:
        installation = installation_from_candidate(candidate)
        config = load_config()
        remember_phenix(config, installation)
        saved_at = save_config(config)
    except (ConfigError, PhenixDiscoveryError) as exc:
        print(f"Phenix configuration failed: {exc}", file=sys.stderr)
        return 1
    print(f"Phenix {installation.version}: OK")
    print(f"Source: {installation.source}")
    print(f"Root: {installation.root}")
    print(f"Saved: {saved_at}")
    return 0


def _configure_coot(path: str | None) -> int:
    candidate = path
    if not candidate:
        if not sys.stdin.isatty():
            print("Coot path is required in non-interactive mode.", file=sys.stderr)
            return 2
        candidate = input("Coot executable or installation folder: ").strip()
    try:
        installation = coot_from_candidate(candidate)
        config = load_config()
        remember_coot(config, installation)
        saved_at = save_config(config)
    except (ConfigError, CootDiscoveryError) as exc:
        print(f"Coot configuration failed: {exc}", file=sys.stderr)
        return 1
    print(f"Coot {installation.version}: OK")
    print(f"Executable: {installation.executable}")
    print(f"Saved: {saved_at}")
    return 0


def _configure_private_donors(choice: str) -> int:
    try:
        config = load_config()
        if choice == "off" or (choice == "on" and not config.private_donors):
            config.private_donors = choice == "on"
            save_config(config, enable_private_donors=config.private_donors)
            config = load_config()
    except ConfigError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    state = "on" if config.private_donors else "off"
    print(f"Private donor recovery is {state} for this user.")
    return 0


def _remember_checked_tools(config, installation, coot) -> None:
    """Create a first discovery record without replacing any user settings."""
    from tempfile import TemporaryDirectory

    path = default_config_path()
    if not config.private_donors or path.exists() or path.is_symlink():
        return
    remember_phenix(config, installation)
    if coot is not None:
        remember_coot(config, coot)
    try:
        # Discovery can take several seconds. Publish a complete first file
        # only if no explicit configuration or pause appeared meanwhile.
        path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=path.parent, prefix=".nasolve-check-") as staging:
            try:
                saved = save_config(config, Path(staging) / "settings.json")
            except ConfigError as exc:
                if not isinstance(exc.__cause__, OSError):
                    raise
                raise exc.__cause__
            if not load_config().private_donors:
                return
            try:
                os.link(saved, path)
            except FileExistsError:
                return
    except OSError as exc:
        print(
            f"Warning — could not remember tool paths in {path} ({exc.strerror or exc}). "
            "Check directory permissions or set NASOLVE_CONFIG_FILE to a writable private file.",
            file=sys.stderr,
        )
    else:
        print(f"Remembered: {path}")


def _check(explicit: str | None, *, offline: bool = False) -> int:
    print(f"Python {sys.version.split()[0]}: OK")
    na_version = _narestraints_version()
    print(f"NARestraints {na_version}: " + ("OK" if na_version != "not installed" else "MISSING"))
    if not offline:
        from .narestraints_release import release_status
        print(release_status(na_version))
    try:
        config = load_config()
        if config.schema_version != 1:
            raise ConfigError(f"Unsupported configuration version {config.schema_version}")
        for value in (config.phenix.root, config.phenix.setup_script, config.coot.executable):
            if value is not None and not isinstance(value, str):
                raise ConfigError("Configured tool paths must be strings or null")
    except ConfigError as exc:
        print(f"Configuration check failed for {default_config_path()}. {exc}", file=sys.stderr)
        return 1

    override = os.environ.get("NASOLVE_PHENIX_ROOT")
    try:
        if explicit is not None:
            installation = installation_from_candidate(explicit, source="command-line override")
        elif override:
            installation = installation_from_candidate(override, source="NASOLVE_PHENIX_ROOT")
        else:
            installation = discover_phenix(config)
    except PhenixDiscoveryError as exc:
        print(f"Phenix: NOT CONFIGURED\n{exc}")
        print(f"Configuration file: {default_config_path()}")
        return 1
    print(f"Phenix {installation.version}: OK")
    print(f"Source: {installation.source}")
    for name, executable in installation.executables.items():
        print(f"  {name}: {executable}")
    try:
        coot = discover_coot(config)
    except CootDiscoveryError as exc:
        coot = None
        print("Coot: NOT CONFIGURED (needed for new drawing builds and some PostMR base changes)")
        print(str(exc))
    else:
        print(f"Coot {coot.version}: OK")
        print(f"  coot: {coot.executable}")
    if na_version == "not installed":
        return 1
    if explicit is None and not override and not os.environ.get("NASOLVE_COOT"):
        try:
            _remember_checked_tools(config, installation, coot)
        except ConfigError as exc:
            print(f"Configuration check failed. {exc}", file=sys.stderr)
            return 1
    return 0


def _automr(args: argparse.Namespace) -> int:
    try:
        config = load_config()
        dataset = _workspace_dataset(args.dataset, config)
        installation = discover_phenix(config, explicit=args.phenix_root)
        if args.phenix_root is None:
            remember_phenix(config, installation)
            save_config(config)
        result = prepare_automr(
            dataset,
            config_path=args.config,
            frame_override=args.frame,
            pair_override=args.pair,
            model_override=args.model,
            frames_dir=args.frames_dir,
            allow_p1_standard=args.allow_p1_standard,
            mirror=args.mirror,
            mtz_dump_executable=installation.executables.get("phenix.mtz.dump"),
            phenix_environment=installation.environment,
        )
        _remember_workspace(config, result.run_directory)
        save_config(config)
        if args.execute:
            phaser = execute_phaser(
                result.report_path,
                installation.executables["phenix.phaser"],
                environment=installation.environment,
                phenix_version=installation.version,
            )
    except (
        AutoMRInputError,
        ModelAssessmentError,
        ConfigError,
        PhenixDiscoveryError,
        PhaserExecutionError,
    ) as exc:
        print(f"AutoMR input error: {exc}", file=sys.stderr)
        return 2
    if args.execute:
        print(f"{phaser.status}: {phaser.message}")
        print("Phaser executed: yes")
        print(f"Run directory: {phaser.run_directory}")
        print(f"Phaser log: {phaser.log_path}")
        print(f"Report: {phaser.report_path}")
        if result.phosphate_summary:
            print(result.phosphate_summary)
        if phaser.solution_pdb:
            print(f"MR model: {phaser.solution_pdb}")
        if phaser.solution_mtz:
            print(f"MR reflections: {phaser.solution_mtz}")
        return phaser.exit_code
    print(f"{result.status}: {result.message}")
    print("Phaser executed: no (preflight milestone)")
    print(f"Run directory: {result.run_directory}")
    print(f"Report: {result.report_path}")
    if result.phosphate_summary:
        print(result.phosphate_summary)
    if result.generated_config:
        print(f"Generated: {dataset / 'nasolve.txt'}")
    return 0


def _postmr_source_options(args):
    options = {}
    sites = getattr(args, "locked_sugar_site", None)
    if sites:
        options["locked_sugar_site"] = sites[0] if len(sites) == 1 else tuple(sites)
    root = getattr(args, "data_root", None)
    if root is not None:
        root = root.expanduser().resolve()
        if not (root / "ligands").is_dir():
            raise PostMRPreparationError(f"The requested NASolve data root must contain its ligands directory: {root}")
        options["data_root"] = root
    return options


def _postmr(args: argparse.Namespace) -> int:
    try:
        if getattr(args,"locked_sugar_site",None) is not None and not getattr(args,"checked_preparation",False):
            raise PostMRPreparationError("--locked-sugar-site requires --checked-preparation")
        if getattr(args, "automatic_plane_support", False) and not getattr(args, "checked_preparation", False):
            raise PostMRPreparationError("--automatic-plane-support requires --checked-preparation")
        if getattr(args, "dictionary_input_policy", None) is not None and not getattr(args, "checked_preparation", False):
            raise PostMRPreparationError("--dictionary-input-policy requires --checked-preparation")
        source_options = _postmr_source_options(args)
        config = load_config()
        run = _workspace_run(args.run, config)
        phenix = discover_phenix(config, explicit=args.phenix_root)
        if args.phenix_root is None:
            remember_phenix(config, phenix)
        coot = None
        try:
            coot = discover_coot(config, explicit=args.coot)
        except CootDiscoveryError:
            if args.coot:
                raise
        else:
            remember_coot(config, coot)
        save_config(config)
        result = prepare_postmr(
            run,
            phenix.executables["phenix.ready_set"],
            phenix_installation=phenix,
            coot_executable=coot.executable if coot else None,
            environment=phenix.environment,
            allow_mr_review=args.allow_mr_review,
            modified_pairs_only=args.modified_pairs_only,
            restraint_scope=args.restraint_scope,
            **({"exclude_secondary_sites": tuple(args.exclude_secondary_site)}
               if getattr(args, "exclude_secondary_site", None) else {}),
            allow_unreviewed_backbone=args.allow_unreviewed_backbone,
            checked_preparation=getattr(args, "checked_preparation", False),
            **source_options,
            **({"automatic_plane_support": True} if getattr(args, "automatic_plane_support", False) else {}),
            **({"dictionary_input_policy": args.dictionary_input_policy}
               if getattr(args, "dictionary_input_policy", None) is not None else {}),
        )
    except (
        ConfigError,
        CootDiscoveryError,
        PhenixDiscoveryError,
        PostMRPreparationError,
    ) as exc:
        print(f"PostMR preparation error: {exc}", file=sys.stderr)
        if getattr(args, "checked_preparation", False) and 'run' in locals():
            print("Check saved preparation before continuing: " + shlex.join([
                "nasolve", "cif-doctor", "preparation-status", str(run)]), file=sys.stderr)
            print("Preserve partial work; use its exact continuation or publication command instead of rerunning PostMR.", file=sys.stderr)
        return 2
    print(f"{result.status}: {result.message}")
    print(f"Run directory: {result.run_directory}")
    print(f"Prepared model: {result.model_path}")
    for note in getattr(result, "preparation_notes", ()):
        print(f"Preparation note: {note}")
    if getattr(result, "readyset_status", None) is not None:
        print(f"ReadySet: {result.readyset_status}")
    if result.readyset_log is not None:
        print(f"ReadySet log: {result.readyset_log}")
    for restraint in result.restraint_paths:
        print(f"Restraint: {restraint}")
    print(f"Report: {result.report_path}")
    try:
        run_report = json.loads((result.run_directory / "report.json").read_text(encoding="utf-8"))
        policy = requested_backbone_policy(run_report)
        pending = tuple(policy["experimental_passthrough_sites"])
    except (OSError, ValueError, BackboneError):
        pending = ()
    if pending:
        print(_color("WARNING: unreviewed non-standard backbone chemistry: " + ", ".join(pending), "33"))
        print("NASolve did not validate those linkage atoms. After refinement, run:")
        print("  " + shlex.join(["./nasolve", "backbone-review", str(result.run_directory)]))
    return 0


def _backbone_review(args: argparse.Namespace) -> int:
    try:
        config = load_config()
        run = _workspace_run(args.run, config)
        report = json.loads((run / "report.json").read_text(encoding="utf-8"))
        policy = requested_backbone_policy(report)
        sites = tuple(policy["experimental_passthrough_sites"])
        if not sites:
            print("No experimental backbone passthrough sites are recorded for this run.")
            return 0
        if not sys.stdin.isatty():
            raise ConfigError("backbone-review is interactive; run it in a terminal")
        print(_color("NON-STANDARD BACKBONE CHEMISTRY — REVIEW REQUIRED", "33"))
        print("Flagged site(s): " + ", ".join(sites))
        print("NASolve intentionally did not infer or validate their inter-residue linkage chemistry.")
        answer = input("Show the flagged result in Coot? [y/N]: " ).strip().casefold()
        if answer not in {"y", "yes"}:
            print("Review remains pending.")
            return 2
        coot = discover_coot(config, explicit=args.coot)
        remember_coot(config, coot)
        save_config(config)
        view = launch_coot_view(run, coot.executable)
        print(f"Opened {view.model_path} in Coot (PID {view.pid}).")
        print("Inspect the flagged backbone site(s) and maps, then return here.")
        confirm = input("Confirm that you reviewed the non-standard backbone chemistry? [y/N]: " ).strip().casefold()
        if confirm not in {"y", "yes"}:
            print("Review remains pending; passthrough provenance is unchanged.")
            return 2
        review_dir = run / "PostMR" / "BackboneReview"
        review_dir.mkdir(parents=True, exist_ok=True)
        number = 1
        while (review_dir / f"review_{number:03d}.json").exists():
            number += 1
        profile = resolve_view_profile(run)
        review_path = review_dir / f"review_{number:03d}.json"
        write_backbone_review(
            review_path, sites=sites, model=profile.model_path, run=run, reviewed=True
        )
        print(_color("Backbone review recorded as USER_REVIEWED.", "32"))
        print(f"Review record: {review_path}")
        print("Experimental passthrough provenance remains in the run report.")
        return 0
    except (ConfigError, CootDiscoveryError, CootViewError, BackboneError, OSError, ValueError) as exc:
        print(f"Backbone review error: {exc}", file=sys.stderr)
        return 2


def _autosol(args: argparse.Namespace) -> int:
    try:
        config = load_config()
        run = _workspace_run(args.run, config)
        from .autosol_publication import complete_autosol_publication
        result = complete_autosol_publication(
            run, if_present=not getattr(args, "complete_publication", False),
        )
        if result is not None:
            print("Saved AutoSol result verified; no Phenix rerun.")
        else:
            phenix = discover_phenix(config, explicit=args.phenix_root)
            if args.phenix_root is None:
                remember_phenix(config, phenix)
                save_config(config)
            autosol_executable = phenix.executables.get("phenix.autosol")
            mtz_dump_executable = phenix.executables.get("phenix.mtz.dump")
            if autosol_executable is None:
                raise AutoSolPreparationError(
                    "The discovered Phenix installation has no phenix.autosol executable"
                )
            if mtz_dump_executable is None:
                raise AutoSolPreparationError(
                    "AutoSol validation requires phenix.mtz.dump"
                )
            result = execute_autosol(
                run,
                autosol_executable,
                mtz_dump_executable,
                environment=phenix.environment,
            )
    except (
        AutoSolPreparationError,
        ConfigError,
        PhenixDiscoveryError,
    ) as exc:
        print(f"AutoSol preparation error: {exc}", file=sys.stderr)
        return 2
    print(f"{result.status}: {result.message}")
    print(f"Run directory: {result.run_directory}")
    print(f"AutoSol log: {result.log_path}")
    if result.heavy_atom_model:
        print(f"Heavy-atom model: {result.heavy_atom_model}")
    if result.refinement_data:
        print(f"Refinement data: {result.refinement_data}")
    if result.matched_distance is not None:
        print(f"Matched HA distance: {result.matched_distance:.3f} A")
    if result.status != "AUTOSOL_READY":
        print("Refinement continuation: yes, without automatically approved AutoSol phases")
    print(f"Report: {result.report_path}")
    return 0


def _color(text: str, code: str) -> str:
    if not sys.stdout.isatty() or "NO_COLOR" in os.environ:
        return text
    return f"\033[{code}m{text}\033[0m"


def _status_text(status: str, *, current: bool = False) -> str:
    colors = {
        "READY": "32",
        "SUCCESS": "32",
        "USER_APPROVED": "32",
        "REVIEW": "33",
        "FAILED": "31",
    }
    marker = _color(">", "36") if current else " "
    return f"{marker} {_color(status, colors.get(status, '0'))}"


def _format_metric(value: object, digits: int = 3) -> str:
    return f"{value:.{digits}f}" if isinstance(value, (int, float)) else "—"


def _autorefine(args: argparse.Namespace) -> int:
    try:
        from .refinement_phosphate import request_from_args
        try:
            phosphate = request_from_args(args)
        except ValueError as exc:
            raise AutoRefineError(str(exc)) from exc
        config = load_config()
        run = _workspace_run(args.run, config)
        if args.helix_check and (args.helix_check.resolve().exists()
                                or args.helix_check.resolve().is_relative_to(run.resolve())):
            raise AutoRefineError("Choose a new helix review directory outside the run.")
        phenix = discover_phenix(config, explicit=args.phenix_root)
        if args.phenix_root is None:
            remember_phenix(config, phenix)
            save_config(config)
        mtz_dump = phenix.executables.get("phenix.mtz.dump")
        if mtz_dump is None:
            raise AutoRefineError("AutoRefine requires phenix.mtz.dump")

        def progress(checkpoint_id: str, log_path: Path) -> None:
            print(f"AutoRefine {checkpoint_id} started; full output: {log_path}")

        runtime_options = {}
        if args.checked_plane_forces or phosphate is not None:
            python_executable = phenix.executables.get("phenix.python")
            if python_executable is None:
                raise AutoRefineError("Checked plane forces require the configured phenix.python")
            runtime_options = dict(correct_native_parallelity=True,
                                   phenix_python_executable=python_executable)
            if phosphate is not None:
                runtime_options["phosphate_request"] = phosphate
        if args.long_junction_fit:
            runtime_options["long_junction_fit"] = True
        if args.no_weight_search:
            runtime_options["optimize_weights"] = False
        result = execute_autorefine(
            run,
            phenix.executables["phenix.refine"],
            mtz_dump,
            phenix_version=phenix.version,
            environment=phenix.environment,
            from_checkpoint=args.from_checkpoint,
            recipe=args.recipe,
            macro_cycles=args.cycles,
            progress=progress,
            **runtime_options,
        )
    except (AutoRefineError, ConfigError, PhenixDiscoveryError) as exc:
        print(f"AutoRefine error: {exc}", file=sys.stderr)
        return 2
    status_color = (
        "32" if result.status == "AUTOREFINE_READY"
        else "33" if result.status in {"AUTOREFINE_REVIEW", "AUTOREFINE_ANOMALOUS_FALLBACK"}
        else "31"
    )
    print(f"\n{_color(result.status, status_color)}: {result.message}")
    print(f"Checkpoint: {result.checkpoint_id} (parent: {result.parent_checkpoint})")
    print("Cycles: " + str(args.cycles))
    payload = json.loads(result.report_path.read_text(encoding="utf-8"))
    inputs = payload.get("inputs", {})
    refinement = payload.get("refinement", {})
    if isinstance(inputs, dict) and isinstance(refinement, dict):
        print("Target: Automatic")
        print("Observations: " + ",".join(inputs.get("observation_labels", [])))
        phase_labels = inputs.get("phase_labels", [])
        print("Phases: " + (",".join(phase_labels) if phase_labels else "none"))
        selections = refinement.get("anomalous_selections", [])
        print("Anomalous: " + ("; ".join(selections) if selections else "off"))
    stats = result.statistics
    print("\n                 Initial    Final")
    print(
        "Rwork           "
        f"{_format_metric(stats.get('initial_r_work')):>9}"
        f"{_format_metric(stats.get('r_work')):>9}"
    )
    print(
        "Rfree           "
        f"{_format_metric(stats.get('initial_r_free')):>9}"
        f"{_format_metric(stats.get('r_free')):>9}"
    )
    print(f"Rfree - Rwork   {'':>9}{_format_metric(stats.get('r_free_minus_r_work')):>9}")
    print(f"Clashscore      {'':>9}{_format_metric(stats.get('clashscore'), 2):>9}")
    bond = _format_metric(stats.get("bond_rmsd"), 3)
    angle = _format_metric(stats.get("angle_rmsd"), 2)
    print(f"Bond RMSD       {'':>9}{(bond + ' A') if bond != '—' else bond:>9}")
    print(f"Angle RMSD      {'':>9}{(angle + ' deg') if angle != '—' else angle:>9}")
    anomalous_stats = stats.get("anomalous_scatterers")
    if isinstance(anomalous_stats, list) and anomalous_stats:
        print("\nAnomalous-scatterer strength:")
        for item in anomalous_stats:
            if not isinstance(item, dict):
                continue
            label = f"{item.get('site')} {item.get('atom_name')} ({item.get('element')})"
            wavelength = _format_metric(item.get("wavelength"), 6)
            refined_fdp = _format_metric(item.get("refined_f_double_prime"), 3)
            calculated_fdp = _format_metric(item.get("calculated_f_double_prime"), 3)
            occupancy = _format_metric(item.get("model_occupancy"), 3)
            apparent = _format_metric(item.get("apparent_anomalous_occupancy"), 3)
            b_factor = _format_metric(item.get("b_factor"), 2)
            expected_at_occ = _format_metric(
                item.get("calculated_f_double_prime_at_occupancy"), 3
            )
            print(f"  {label}: wavelength {wavelength} A")
            print(f"    f'' refined {refined_fdp}; calculated {calculated_fdp} e-")
            print(
                f"    occupancy {occupancy}; calculated f'' x occupancy "
                f"{expected_at_occ}; apparent anomalous occupancy {apparent}"
            )
            resolution = item.get("resolution_limit")
            if isinstance(resolution, (int, float)):
                expected_edge = _format_metric(
                    item.get("calculated_contribution_at_resolution_limit"), 3
                )
                refined_edge = _format_metric(
                    item.get("refined_contribution_at_resolution_limit"), 3
                )
                print(
                    f"    B {b_factor} A^2; at {resolution:.3f} A: "
                    f"calculated {expected_edge}, refined {refined_edge} e-"
                )
    series = stats.get("cycle_series")
    if isinstance(series, list) and series:
        work_trend = " -> ".join(
            _format_metric(item.get("r_work"))
            for item in series if isinstance(item, dict)
        )
        free_trend = " -> ".join(
            _format_metric(item.get("r_free"))
            for item in series if isinstance(item, dict)
        )
        print(f"\nRwork trend: {work_trend}")
        print(f"Rfree trend: {free_trend}")
    diagnostics = stats.get("diagnostics")
    if isinstance(diagnostics, list) and diagnostics:
        print("\nActionable Phenix messages:")
        for message in diagnostics[:5]:
            print(f"  - {message}")
        if len(diagnostics) > 5:
            print(f"  - {len(diagnostics) - 5} more in the full log")
    if result.model_path:
        print(f"\nRefined model: {result.model_path}")
    if result.model_cif:
        print(f"Refined model mmCIF: {result.model_cif}")
    if result.reflection_cif:
        print(f"Reflections mmCIF: {result.reflection_cif}")
    if result.map_coefficients:
        print(f"Map coefficients: {result.map_coefficients}")
    print(f"Full log: {result.log_path}")
    print(f"Report: {result.report_path}")
    if result.selected_as_current:
        print(_color("Current checkpoint updated.", "32"))
    else:
        print("Current checkpoint unchanged.")
    try:
        resolve_view_profile(result.run_directory, checkpoint=result.checkpoint_id)
    except CootViewError as exc:
        print(f"Model/map inspection unavailable for this result: {exc}")
        print("See the full log and report above.")
    else:
        print("Inspect: " + shlex.join([
            "./nasolve", "show", str(result.run_directory),
            "--checkpoint", result.checkpoint_id,
        ]))
    if result.exit_code == 0:
        if args.helix_check:
            from .refinement_paired_motion import review
            try:
                check = review(result.run_directory, result.checkpoint_id, None, args.helix_check)
            except (ImportError, OSError, ValueError, RuntimeError) as exc:
                print(f"Refinement completed. Helix inspection unavailable: {exc}", file=sys.stderr)
                print("Retry just the inspection with " + shlex.join([
                    "nasolve", "refine-doctor", str(result.run_directory), "--from", result.checkpoint_id,
                    "--helix-check", str(args.helix_check)]), file=sys.stderr)
                return 2
            print(f"Helix inspection: {len(check['windows'])} stretches · {args.helix_check/'index.html'}")
        try:
            run_report = json.loads((run / "report.json").read_text(encoding="utf-8"))
            backbone_policy = requested_backbone_policy(run_report)
            pending_backbone = tuple(backbone_policy["experimental_passthrough_sites"])
        except (OSError, ValueError, BackboneError):
            pending_backbone = ()
        if pending_backbone:
            print()
            print(_color("NON-STANDARD BACKBONE CHEMISTRY — REVIEW REQUIRED", "33"))
            print("Flagged site(s): " + ", ".join(pending_backbone))
            if sys.stdin.isatty():
                # Review is deliberately advisory to refinement status: declining inspection
                # leaves a persistent warning but does not turn a successful refinement into
                # a failed crystallographic run.
                _backbone_review(argparse.Namespace(run=run, coot=None))
            else:
                print("Interactive Coot review was not possible in this session. Run:")
                print("  " + shlex.join(["./nasolve", "backbone-review", str(run)]))
    return result.exit_code


def _refine_doctor(args: argparse.Namespace) -> int:
    try:
        if any((args.helix_check, args.helix_files, args.try_helix, args.helix_work)):
            from .refinement_paired_motion import review
            if args.helix_work and args.try_helix:
                raise RefineDoctorError("Prepare the plan and run the comparison in separate steps.")
            if not args.helix_check or args.regularize_junctions or args.checked_plane_forces or (
                    args.max_trials is not None or args.cycles is not None):
                raise RefineDoctorError("Use --helix-check NEW_FOLDER separately from other trials.")
            if args.helix_files and (args.run or args.from_checkpoint is not None):
                raise RefineDoctorError("Use RUN [--from ID] or --helix-files MODEL MAP_FILE.")
            try:
                run = None if args.helix_files else _workspace_run(args.run, load_config())
                result = review(run, args.from_checkpoint, args.helix_files, args.helix_check,
                                args.try_helix, args.phenix_root, args.helix_work)
            except (ImportError, OSError, ValueError, RuntimeError) as exc:
                raise RefineDoctorError(str(exc)) from exc
            print(f"{result['red']} negative P sites, {len(result['windows'])} stretches to inspect.")
            print(f"{args.helix_check / 'index.html'}  •  selection unchanged")
            if args.helix_work:
                print(f"Add complete paired tracks to {args.helix_check / 'try.json'}. "
                      "Save beside the two working files after confirming work-only provenance.")
            if args.try_helix:
                for role in result["motion"]["roles"]:
                    print(f"{role['role']}  working R {role['R']:.4f}  "
                          f"{role['red']} red P  {role['blue']} blue P  "
                          f"{'check geometry' if role['flag'] else 'inspect'}")
            return 0
        config = load_config()
        run = _workspace_run(args.run, config)
        phenix = discover_phenix(config, explicit=args.phenix_root)
        if args.phenix_root is None:
            remember_phenix(config, phenix)
            save_config(config)
        mtz_dump = phenix.executables.get("phenix.mtz.dump")
        if mtz_dump is None:
            raise RefineDoctorError("Refine Doctor requires phenix.mtz.dump")

        def progress(recipe: str, checkpoint: str, log_path: Path) -> None:
            short_recipe = recipe.rsplit("/", 1)[-1]
            print(
                _color(f"Refine Doctor: {short_recipe} -> {checkpoint}", "36")
                + f"; full output: {log_path}"
            )

        if args.regularize_junctions is not None:
            from .campaigns import CampaignError
            from .checkpoint_candidate import CheckpointCandidateError
            from .junction_regularization import regularize_junctions, summary_lines

            if args.cycles is not None or args.max_trials is not None:
                raise RefineDoctorError("The junction comparison uses two five-cycle fits. "
                                        "Omit --cycles and --max-trials.")
            try:
                review = regularize_junctions(run, args.from_checkpoint, args.regularize_junctions, phenix, progress)
                for line in summary_lines(review):
                    print(line)
                print(f"Review file  {args.regularize_junctions / 'junctions-review.json'}")
            except (AutoRefineError, CheckpointError, CheckpointCandidateError, CampaignError,
                    OSError, ValueError, KeyError, TypeError) as exc:
                raise RefineDoctorError(str(exc)) from exc
            return 0

        runtime_options = {}
        if args.checked_plane_forces:
            python_executable = phenix.executables.get("phenix.python")
            if python_executable is None:
                raise RefineDoctorError("Checked plane forces require the configured phenix.python")
            runtime_options = dict(correct_native_parallelity=True,
                                   phenix_python_executable=python_executable)
        result = execute_refine_doctor(
            run,
            phenix.executables["phenix.refine"],
            mtz_dump,
            phenix_version=phenix.version,
            environment=phenix.environment,
            from_checkpoint=args.from_checkpoint,
            macro_cycles=3 if args.cycles is None else args.cycles,
            max_trials=5 if args.max_trials is None else args.max_trials,
            progress=progress,
            **runtime_options,
        )
    except (RefineDoctorError, ConfigError, PhenixDiscoveryError) as exc:
        print(f"Refine Doctor error: {exc}", file=sys.stderr)
        return 2
    colors = {
        "REFINE_DOCTOR_GOOD_ENOUGH": "32",
        "REFINE_DOCTOR_RECOMMEND": "36",
        "REFINE_DOCTOR_REVIEW": "33",
        "REFINE_DOCTOR_FLAG_REPAIR_REQUIRED": "31",
    }
    print(f"\n{_color(result.status, colors.get(result.status, '0'))}: {result.message}")
    print(f"Source checkpoint: {result.source_checkpoint}")
    print(
        "Current checkpoint: preserved"
        if result.current_checkpoint_preserved else "Current checkpoint: CHANGED"
    )
    details = result.audit.details
    free_groups = details.get("free_independent_groups")
    fraction = details.get("free_fraction")
    fraction_text = f"{100 * fraction:.1f}%" if isinstance(fraction, (int, float)) else "—"
    print(
        f"Free-R audit: {result.audit.status}; independent free groups "
        f"{free_groups if isinstance(free_groups, int) else '—'} ({fraction_text})"
    )
    for warning in result.audit.warnings:
        print(f"  - {warning}")

    if result.benchmark:
        print("\nStored anomalous benchmark:")
        for item in result.benchmark:
            print(
                f"  {item.get('site')} {item.get('atom_name')}: "
                f"f'' refined {_format_metric(item.get('refined_f_double_prime'))}; "
                f"calculated {_format_metric(item.get('calculated_f_double_prime'))}; "
                f"occupancy {_format_metric(item.get('model_occupancy'))}; "
                f"B {_format_metric(item.get('b_factor'), 2)} A^2 "
                f"[{item.get('source_checkpoint')}]"
            )

    payload = json.loads(result.report_path.read_text(encoding="utf-8"))
    inspection_id = payload.get("inspection_checkpoint")
    triage = payload.get("triage")
    if isinstance(triage, dict):
        print(f"\nTriage: {triage.get('stop_reason')}; {len(result.trials)}/{triage.get('max_trials')} trials")
        for item in triage.get("recipes", []):
            if isinstance(item, dict) and item.get("state") in {"skipped", "failed"}:
                print(f"  {item['state']}: {item.get('recipe')}: {item.get('reason')}")
    candidates = payload.get("candidates")
    if isinstance(candidates, list) and candidates:
        print("\nCheckpoint    Rwork   Rfree     Gap  Recipe")
        for item in candidates:
            if not isinstance(item, dict):
                continue
            marker = ">" if item.get("checkpoint") == result.recommended_checkpoint else " "
            print(
                f"{marker} {str(item.get('checkpoint')):<11} "
                f"{_format_metric(item.get('r_work')):>6} "
                f"{_format_metric(item.get('r_free')):>7} "
                f"{_format_metric(item.get('r_free_minus_r_work')):>7}  "
                f"{item.get('recipe')}"
            )
    print(f"\nRecommendation: {result.recommendation}")
    if not result.recommended_checkpoint and isinstance(inspection_id, str):
        print("Candidate for inspection only (no automatic recommendation):")
        print(f"  nasolve show {shlex.quote(str(result.run_directory))} --checkpoint {shlex.quote(inspection_id)}")
    if isinstance(triage, dict):
        for action in triage.get("next_actions", []):
            print(f"  Next: {action}")
    if result.recommended_checkpoint:
        inspect_args = [
            "show", str(result.run_directory), "--checkpoint", result.recommended_checkpoint,
        ]
        inspect_command = shlex.join(["nasolve", *inspect_args])
        select_command = shlex.join([
            "nasolve", "checkpoints", "use", str(result.run_directory),
            result.recommended_checkpoint,
        ])
        print(
            "Select after map/model inspection: "
            + select_command
        )
    print(f"Free-R audit log: {result.audit.log_path}")
    print(f"Report: {result.report_path}")
    if result.recommended_checkpoint:
        if sys.stdin.isatty():
            while True:
                try:
                    answer = input(
                        f"\nUse {result.recommended_checkpoint} as the current checkpoint? "
                        "[y/N/i=inspect]: "
                    ).strip().casefold()
                except (EOFError, KeyboardInterrupt):
                    print()
                    answer = "n"
                if answer in {"i", "inspect"}:
                    view_status = _show(build_parser().parse_args(inspect_args))
                    if view_status == 0:
                        print("Inspect the model and maps in Coot, then return here to enter y or n.")
                    else:
                        print("Inspection could not open. Retry with i, or inspect later:")
                        print(f"  {inspect_command}")
                    continue
                if answer in {"y", "yes"}:
                    try:
                        selected = select_checkpoint(
                            result.run_directory, result.recommended_checkpoint
                        )
                    except CheckpointError as exc:
                        print(f"Checkpoint error: {exc}", file=sys.stderr)
                        return 2
                    print(_color(f"Current checkpoint: {selected.checkpoint_id}", "36"))
                    break
                if answer in {"", "n", "no"}:
                    print("Current checkpoint unchanged.")
                    print("Inspect without selecting:")
                    print(f"  {inspect_command}")
                    print("Select later:")
                    print(f"  {select_command}")
                    print("Return to the diagnosed source if needed:")
                    print("  " + shlex.join([
                        "nasolve", "checkpoints", "use", str(result.run_directory),
                        result.source_checkpoint,
                    ]))
                    break
                print("Please enter y, n, or i.")
        else:
            print("Inspect without selecting:")
            print(f"  {inspect_command}")
            print("Select later:")
            print(f"  {select_command}")
    return result.exit_code


def _checkpoints(args: argparse.Namespace) -> int:
    try:
        config = load_config()
        if args.checkpoint_action == "use":
            if args.checkpoint is None:
                explicit_run = None
                checkpoint = args.run_or_checkpoint
            else:
                explicit_run = Path(args.run_or_checkpoint)
                checkpoint = args.checkpoint
        else:
            explicit_run = args.run
            checkpoint = None
        run = _workspace_run(explicit_run, config)
        if args.checkpoint_action == "capture-native":
            from .campaigns import CampaignError
            from .checkpoint_native import capture_checkpoint_native
            try:
                installation = discover_phenix(config, explicit=args.phenix_root)
                result = capture_checkpoint_native(run, args.from_checkpoint, args.out, installation)
            except (OSError, ValueError, PhenixDiscoveryError, CampaignError) as exc:
                raise CheckpointError(str(exc)) from exc
            if args.json:
                print(json.dumps(result, indent=2, allow_nan=False))
            else:
                print(f"Phenix interpretation of {result['checkpoint']}: {result['native_status']}")
                print(f"Native receipt: {args.out / result['receipt']['relative_path']}")
            return 0 if result["native_status"] == "REVIEW" else 2
        if args.checkpoint_action == "list":
            records, current, bookmarks = list_checkpoints(run)
            names_by_id: dict[str, list[str]] = {}
            for name, target in bookmarks.items():
                names_by_id.setdefault(target, []).append(name)
            print("  Status         Checkpoint   Parent        Rwork/Rfree    Recipe")
            for record in records:
                marker = _status_text(
                    record.status, current=record.checkpoint_id == current
                )
                values = (
                    f"{_format_metric(record.metrics.get('r_work'))}/"
                    f"{_format_metric(record.metrics.get('r_free'))}"
                )
                aliases = names_by_id.get(record.checkpoint_id, [])
                label = f" [{', '.join(aliases)}]" if aliases else ""
                print(
                    f"{marker} {record.checkpoint_id:<12} "
                    f"{(record.parent or '—'):<13} {values:<14} "
                    f"{record.recipe}{label}"
                )
            return 0
        if args.checkpoint_action == "add":
            record = add_checkpoint(
                run,
                name=args.name,
                model=args.model,
                reflections=args.mtz,
                parent=args.from_checkpoint,
            )
            action = "Imported" if args.model else "Bookmarked"
            print(f"{action}: {args.name} -> {record.checkpoint_id}")
            if args.model:
                print("Status: REVIEW (select explicitly after inspection)")
            return 0
        if args.checkpoint_action == "use":
            assert isinstance(checkpoint, str)
            record = select_checkpoint(run, checkpoint)
            print(_color(f"Current checkpoint: {record.checkpoint_id}", "36"))
            print(f"Status: {record.status}")
            print(f"Model: {record.model}")
            return 0
    except (CheckpointError, ConfigError) as exc:
        print(f"Checkpoint error: {exc}", file=sys.stderr)
        return 2
    return 2


def _show_automation(run: Path) -> dict | None:
    # Review warnings travel with the run even outside campaign status.
    try:
        automation = json.loads((run / "report.json").read_text()).get("campaign_automation")
    except (OSError, ValueError, AttributeError):
        automation = None
    if isinstance(automation, dict):
        return automation
    return None


def _print_show_warnings(automation: dict | None) -> None:
    if automation is not None:
        print("PROVISIONAL FULL-AUTO. Inspect the maps, model and decision history before accepting.")
        for warning in automation.get("warnings", []):
            print(f"WARNING: {warning}")


def _show(args: argparse.Namespace) -> int:
    offline = args.density_html is not None or args.site is not None
    if offline and (not args.density_html or not args.site or not args.checkpoint or
                    args.stage or args.coot or args.preparation_attempt is not None):
        print("Use show RUN --checkpoint ID --site A:12 B:4 --density-html NEW.html "
              "without --stage, --coot or --preparation-attempt.", file=sys.stderr)
        return 2
    try:
        config = load_config()
        if args.target is None:
            if config.workspace.run:
                run = _workspace_run(None, config)
            else:
                # Dataset-only workspace selection is a valid zero-path view.
                dataset = _workspace_dataset(
                    None, config, current_directory_fallback=False
                )
                run = resolve_run("last", dataset)
        else:
            dataset = args.dataset
            if str(args.target).casefold() == "last" and dataset is None:
                dataset = _workspace_dataset(
                    None, config, current_directory_fallback=False
                )
            run = resolve_run(args.target, dataset)
        if offline:
            try:
                from .checkpoint_density import save_comparison
                phenix = discover_phenix(config, explicit=args.phenix_root)
                automation = _show_automation(run)
                save_comparison(run, args.checkpoint, args.site, args.density_html, phenix,
                                provisional=automation is not None)
            except ImportError as exc:
                print(f"Density view needs NASolve[topology] and Phenix. {exc}", file=sys.stderr)
                return 2
            except (OSError, ValueError, RuntimeError) as exc:
                print(f"Density view error: {exc}", file=sys.stderr)
                return 2
            print(f"Saved {args.density_html} with the refinement map held fixed. "
                  "No checkpoint was selected or changed.")
            print("Open Measure to pick atoms or choose a printed bond or angle from Final GEO.")
            _print_show_warnings(automation)
            return 0
        coot = discover_coot(config, explicit=args.coot)
        remember_coot(config, coot)
        save_config(config)
        result = launch_coot_view(
            run,
            coot.executable,
            stage=args.stage,
            checkpoint=args.checkpoint,
            preparation_attempt=getattr(args, "preparation_attempt", None),
        )
    except (ConfigError, CootDiscoveryError, CootViewError) as exc:
        mode = "Density" if offline else "Coot"
        print(f"{mode} view error: {exc}", file=sys.stderr)
        return 2
    print(f"Opened {result.stage} in run: {result.run_directory}")
    _print_show_warnings(_show_automation(result.run_directory))
    print(f"Model source: {result.source}")
    print(f"Model: {result.model_path}")
    print(f"Map source: {result.map_source}")
    print(f"Map: {result.map_path}")
    print("Anomalous map: Coot will also open ANOM/PHANOM at 3 sigma when present")
    for extra in result.extra_model_paths:
        print(f"Additional model: {extra}")
    print(f"Coot working directory: {result.working_directory}")
    print(f"Coot log: {result.log_path}")
    print(f"PID: {result.pid}")
    return 0


def _cif_generate_candidate(args: argparse.Namespace) -> int:
    """Only explicit generation discovers native tools; configuration stays read-only."""
    from .cif_generation import generate_elbow_candidate

    try:
        if args.timeout_seconds <= 0:
            raise ValueError("Candidate timeout must be positive")
        # Python's imports are already initialized. Strip inherited Python,
        # virtual-environment and CCP4 overrides only from the native copy.
        # Keep the caller's os.environ and saved workspace/configuration intact.
        native_base = dict(os.environ)
        for name in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CCP4", "CLIBD_MON", "LIBMOL_ROOT",
                     "__PYVENV_LAUNCHER__", "PYTHONEXECUTABLE", "PYTHONUSERBASE"):
            native_base.pop(name, None)
        phenix = discover_phenix(load_config(), explicit=args.phenix_root, environ=native_base)
        executable = phenix.executables.get("phenix.elbow")
        if executable is None:
            raise PhenixDiscoveryError(
                "The selected Phenix installation does not provide phenix.elbow; "
                "explicit numerical candidate generation requires it"
            )
        payload = generate_elbow_candidate(
            args.source.expanduser().resolve(), args.code, args.output_parent.expanduser().resolve(),
            executable, environment=phenix.environment, phenix_version=phenix.version,
            timeout_seconds=args.timeout_seconds,
        )
    except (OSError, ValueError, ConfigError, PhenixDiscoveryError) as exc:
        payload = {
            "schema_version": 1, "audit_kind": "cif_numerical_generation_candidate",
            "component_id": args.code, "status": "FAILED", "error": str(exc),
            "execution": {"status": "NOT_RUN"}, "automatic_adoption": False,
            "readyset_retry": "NOT_RUN", "native_proxy_validation": "NOT_RUN",
            "linked_site_validation": "NOT_RUN",
        }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False))
    else:
        print(f"CIF Doctor candidate: {payload['status']}")
        if payload.get("candidate_directory"):
            directory = Path(payload["candidate_directory"])
            print(f"Candidate directory: {directory}")
            if payload.get("receipt"):
                print(f"Receipt: {directory / payload['receipt']['path']}")
        if payload.get("error"):
            print(f"Reason: {payload['error']}")
        print("Candidate only: review chemistry and linked-site/native interpretation before adoption.")
    return 0 if payload.get("status") == "CANDIDATE_REVIEW" else 2


def _cif_catalogue(args: argparse.Namespace) -> int:
    from .cif_catalogue import audit_catalogue

    try:
        report = audit_catalogue(args.workbook, args.ccd_root, sulfur_phosphates=args.sulfur_phosphates,
                                 oxygen_phosphates=args.oxygen_phosphates)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        else:
            summary = report["summary"]
            print(f"Catalogue census: {summary['records']} records; {summary['distinct_codes']} distinct codes")
            for label, key in (("Source availability", "source_status"), ("Graph checks", "graph_status"),
                               ("NAR records", "record_resolution"), ("Mapped atom names", "mapped_roles")):
                print(label + ": " + ", ".join(f"{name}={count}" for name, count in summary[key].items()))
            if args.sulfur_phosphates:
                counts = summary["sulfur_phosphate_centers"]
                print(f"Found {sum(counts.values())} source phosphorus centres bonded to sulfur.")
            if args.oxygen_phosphates:
                counts = summary["oxygen_phosphate_centers"]
                print(f"Source oxygen roles identified at {counts.get('SOURCE_ROLES_IDENTIFIED', 0)} "
                      f"of {sum(counts.values())} phosphorus centres.")
            print("Native qualification: not assessed; no linkage profile assigned or chemistry changed.")
            print("Use --json for exact worksheet rows, source hashes, findings and next actions.")
        return 2  # A completed census is review evidence, never a support certificate.
    except (OSError, ValueError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1


def _cif_fana(args: argparse.Namespace) -> int:
    from .cif_fana import inspect_fana

    try:
        report = inspect_fana(args.dictionary, args.code, workbook=args.workbook,
                              candidate=args.candidate,
                              bond_representation_policy=args.bond_representation_policy)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        else:
            print(f"FANA: {report['status']}; source-declared family: {report['source_family'] or 'unassigned'}")
            if report["review_reasons"]:
                print("Review: " + ", ".join(report["review_reasons"]))
            print("Source/candidate evidence only; native qualification and model mutation remain separate.")
        return 2  # Evidence does not confer native or model-mutation permission.
    except (OSError, ValueError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1


def _cif_profile(args: argparse.Namespace) -> int:
    from .cif_attachment_profiles import inspect_attachment_profile

    try:
        report = inspect_attachment_profile(args.dictionary, args.code, workbook=args.workbook,
                                            explain_base_roles=args.explain_base_roles, check_at_pair=args.check_at_pair,
                                            carbon_bridges=args.carbon_bridges)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        else:
            print(f"Source topology: {report['topology_status']}; profile: {report['matched_profile'] or 'unassigned'}")
            if bridge := report.get("carbon_bridge"):
                print("Carbon bridge", "–".join(bridge["path"]),
                      f"with a {bridge['branch_order'].lower()} bond to {bridge['branch_atom']}.",
                      "Source configuration at the branch centre", bridge["branch_center_stereo"])
            for name, port in report["ports"].items():
                print(f"  {name}: {port['atom_id']} ({port['element']}); declared charge={port['formal_charge']}")
            if report["review_reasons"]:
                print("Review: " + ", ".join(report["review_reasons"]))
            if check := report.get("at_pair_check"):
                print("Canonical pairing contacts to adenine", check["status"])
                if check["status"] == "CONFLICT":
                    print("  From source chemistry", check["source_atoms_by_adenine_contact"])
                    print("  Emitted by NARestraints", check["narestraints_atoms_by_adenine_contact"])
            if review := report.get("base_role_review"):
                print("Base-role cross-check:", review["status"])
                if review["status"] == "UNIQUE_ROLE_CONFLICT":
                    print("Source sugar–base bond:", "–".join(review["source_bond"]))
                    print("Workbook glycosidic atom:", review["workbook_glycosidic_atom"])
                    for item in review["shared_roles"]:
                        print(f"  {item['atom']} is mapped as {item['base_role']} and belongs to the {item['backbone_role']} position.")
            print("No linkage, leaving atoms or terminal state selected; native qualification not assessed.")
            print("Use --json for source hashes, NAR roles, stereo and bounded-search evidence.")
        return 2  # A topology match remains review evidence, not permission to edit chemistry.
    except (OSError, ValueError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1


def _cif_site_plan(args: argparse.Namespace) -> int:
    from .cif_attachment_sites import inspect_attachment_site

    try:
        report = inspect_attachment_site(args.dictionary, args.code, workbook=args.workbook,
                                         model=args.model, context=args.context, candidate=args.candidate)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        else:
            print(f"Site {report['site']}: {report['plan_status']}; source projection: {report['projection_check']['status']}")
            if report['review_reasons']:
                print("Review: " + ", ".join(report['review_reasons']))
            print("Read-only proposal; partner chemistry, native linkage and adoption remain unqualified.")
            print("Use --json for exact source/model/context hashes and permitted source-table deletions.")
        return 2
    except (OSError, ValueError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1


def _cif_phosphate_image(args: argparse.Namespace) -> int:
    from .cif_phosphate_image import inspect_phosphate_image

    try:
        registered = None
        source_paths = (args.registration, args.discovery_input, args.backbone_continuations)
        if args.registered_continuation is not None:
            from .cif_phosphate_continuation import RegisteredContinuation
            if None in source_paths:
                raise ValueError("A registered continuation needs --registration, --discovery-input and --backbone-continuations")
            registered = RegisteredContinuation(args.registered_continuation, *source_paths)
        elif any(path is not None for path in source_paths):
            raise ValueError("Topology input files require --registered-continuation ID")
        options = dict(phosphate=args.phosphate, o3=args.o3, o3_image=args.o3_image,
                       nearest_image=args.nearest_image, native_receipt=args.native_receipt, registered=registered,
                       duplex_partners=args.duplex_partners, partner_images=args.partner_images, na_val_2026=args.na_val_2026)
        if args.all_phosphate_angles:
            options["all_phosphate_angles"] = True
        if (args.compare_oxygen_order is None) != (args.reference_o3_image is None):
            raise ValueError("--compare-oxygen-order and --reference-o3-image are required together")
        if args.compare_oxygen_order is not None:
            options["oxygen_order_reference"] = (*args.compare_oxygen_order, args.reference_o3_image)
        if args.registration_checkpoint is not None:
            if args.checkpoint is None or registered is None:
                raise ValueError("--registration-checkpoint needs a numbered run, --checkpoint and --registered-continuation")
            options["registration_checkpoint"] = args.registration_checkpoint
        if args.restraint_deviations or args.torsion_response or args.flanking_geometry:
            if args.checkpoint is None:
                raise ValueError("Restraint deviations require a saved continuation in a numbered checkpoint")
            options["restraint_deviations"] = True
            if args.torsion_response:
                options["torsion_response"] = True
            if args.flanking_geometry:
                options["flanking_geometry"] = True
        if args.checkpoint is None:
            if args.saved_continuation or args.saved_continuation_id is not None:
                raise ValueError("--saved-continuation needs a numbered run and --checkpoint")
            result = inspect_phosphate_image(args.model, geometry=args.geometry, **options)
        else:
            from .cif_doctor_run import read_checkpoint_phosphate_image
            if args.geometry is not None:
                raise ValueError("Checkpoint inspection uses its recorded geometry. To supply a GEO, give a PDB path without --checkpoint.")
            if args.saved_continuation_id is not None:
                options["saved_continuation_id"] = args.saved_continuation_id
            result = read_checkpoint_phosphate_image(args.model, checkpoint=args.checkpoint,
                                                     saved_continuation=args.saved_continuation, **options)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1
    population = result.get("na_val_2026")
    comparison = result.get("oxygen_order_comparison")
    six_angles = result.get("all_phosphate_angles")
    partial = any(row is not None and row["status"] != "MEASURED" for row in (population, comparison))
    if six_angles is not None:
        partial |= six_angles["coordinate_status"] != "COMPLETE" or six_angles["native_status"] not in {"COMPLETE", "NOT_SUPPLIED"}
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    else:
        if six_angles is not None:
            from .cif_phosphate_six_angles import print_six_angles
            print_six_angles(six_angles)
        if comparison is not None:
            for role in ("candidate", "reference"):
                row = comparison[role]
                if row["status"] == "MEASURED":
                    print(f"{role.capitalize()} {row['phosphate_site']} P, {row['o3_site']} O3' in {row['o3_image']}. "
                          f"Named oxygen determinant {row['ordered_volume_A3']:+.4f} Å³ "
                          f"(rounding bound {row['rounding_bound_A3']:.4f} Å³).")
                else:
                    print(f"{role.capitalize()} oxygen order unassessed. {row['reason']}.")
            if comparison["relation"]:
                print(f"The two named oxygen orders are {comparison['relation'].lower()}.")
                carried = comparison["reference_in_candidate_frame"]
                if carried["status"] == "MEASURED":
                    print(f"OP1/OP2 RMS displacement in the local backbone frame: {carried['named_rms_A']:.3f} Å.")
        if population is not None:
            print(f"Population reference {population['source']}")
            if population["status"] == "UNASSESSED":
                print(f"Published junction comparison unavailable. {population['reason']}.")
            else:
                print(f"Published {population['family']} junction ranges. {population['measured_count']} measurements, "
                      f"{population['outside_count']} outside the outer limits, {population['missing_count']} unavailable.")
                for row in population["terms"]:
                    if row["outside"]:
                        low, high = row["interval"]
                        print(f"  {row['group']} {row['feature']}  {row['observed']:.3f}{row['unit']} "
                              f"(published {low:.3f} to {high:.3f}{row['unit']})")
        if "checkpoint" in result:
            print(f"Checkpoint {result['checkpoint']['id']}.")
            fit = result.get("numbered_refinement")
            if fit is not None:
                terms, counts = fit["native_forces"], fit["reflections"]
                if "registered_continuation_ids" in fit:
                    ids = ", ".join(map(str, fit["registered_continuation_ids"]))
                    print(f"Phenix fitted parent {fit['parent']} with continuation IDs {ids} together.")
                    subject = f"Continuation {result['registered_continuation']['continuation_id']} contributed"
                else:
                    subject = f"Phenix fitted parent {fit['parent']} with"
                print(f"{subject} {terms['bond_simple']} crystal bond, {terms['angle']} angles and {terms['dihedral']} torsions.")
                print(f"Working reflections {counts['start']['work']} → {counts['finish']['work']}. "
                      f"Free reflections {counts['start']['free']} → {counts['finish']['free']}.")
                if "written_restraint_geometry" in fit:
                    for term in fit["written_restraint_geometry"]["terms"]:
                        names = "–".join(atom for _, atom in term["atoms"])
                        measurement = term["written"]
                        if measurement["value"] is None:
                            print(f"{names} unmeasured. {measurement['reason']}.")
                        else:
                            unit = "Å" if term["kind"] == "bond_simple" else "°"
                            print(f"{names} {measurement['value']:.3f}{unit}, target {term['target']:.3f}{unit}, "
                                  f"{measurement['delta_in_widths']:+.2f} restraint widths.")
                            response = measurement.get("periodic_response")
                            if response and response["status"] == "MEASURED":
                                print(f"  This torsion is at {response['fraction_of_barrier']:.1%} of its barrier "
                                      f"with {response['fraction_of_peak_slope']:.1%} of its peak turning force.")
                            elif response:
                                print(f"  Turning force unassessed. {response['reason']}.")
            if fit and "flanking_residue_geometry" in fit:
                from .refinement_residue_geometry import print_residue_geometry

                flanks = fit["flanking_residue_geometry"]
                print("Residues beside the crystal bond  " + " → ".join(flanks["junction"]))
                print("Matching intact links  " + ", ".join(" → ".join(pair) for pair in flanks["ordinary_links"]))
                print_residue_geometry(flanks, rows_per_site=1)
            transfer = result.get("registered_continuation", {}).get("frame_transfer")
            if transfer is not None:
                print(f"Registration from {transfer['source_checkpoint']}. "
                      f"Same crystal copies for {transfer['atom_count']} occupied atoms at the two residues.")
            if result["printed_geometry"] is None:
                print("This checkpoint has no recorded final geometry. Measurements use its saved coordinates.")
        declared = result.get("registered_continuation")
        if declared is not None:
            donor, acceptor = declared["source"], declared["target"]
            print(f"Registered continuation {declared['continuation_id']} from {donor['logical_site']} O3' "
                  f"to {acceptor['logical_site']} P in image {declared['target_operator_xyz']}.")
            if declared["measurement_status"] == "UNRESOLVED":
                print(f"Coordinate measurement unavailable. {declared['reason']}.")
                return 2 if partial else 0
        ranking = result.get("image_ranking")
        if ranking is not None:
            for label, row in zip(("Nearest", "Next nearest"), ranking["closest_two"]):
                print(f"{label} copy of {args.o3} O3'  {row['image']['operator_xyz']}  {row['distance_A']:.3f} Å")
            if result["o3_image"] is None:
                print("The saved coordinate precision leaves the image ambiguous. Supply --o3-image to inspect a chosen copy.")
                return 2 if partial else 0
        if six_angles is not None and result["distance_A"] is None:
            return 2
        print(f"{result['phosphate'][0]} P to {result['o3'][0]} O3' in image {result['o3_image']} measures {result['distance_A']:.3f} Å.")
        present = [name for name, atom in result["phosphate_atoms"].items() if atom is not None]
        print("Phosphate site contains " + ", ".join(present) + ".")
        direction = result.get("duplex_direction")
        if direction is not None:
            if direction["status"] == "MEASURED":
                print(f"OP1/OP2 midpoint relative to the declared duplex step (positive points outward): "
                      f"{direction['ring_centres']['midpoint_A']:+.3f} Å from base rings, "
                      f"{direction['c1_midpoints']['midpoint_A']:+.3f} Å from sugar positions.")
            else:
                print(f"Duplex direction unavailable. {direction['reason']}.")
        print("Angle at the donor O3' from the written coordinates" if six_angles is not None else "Angles from the written coordinates")
        for name, angle in result["coordinate_angles_degrees"].items():
            if six_angles is not None and name in six_angles["angles"]:
                continue
            print(f"  {name}  {angle:.2f}°" if angle is not None else f"  {name}  unavailable")
        if result["printed_geometry"] is not None:
            for kind in ("bonds", "nonbonded"):
                table = result["printed_geometry"][kind]
                if table["matches"] is None:
                    print(f"Printed {kind}  {table.get('reason') or table['status']}")
                else:
                    print(f"Printed {kind} at this image  {len(table['matches'])}")
                    for row in table["matches"]:
                        reference = (f"target {row['ideal_A']:.3f}" if kind == "bonds"
                                     else f"van der Waals {row['vdw_A']:.3f}")
                        print(f"  {row['origin']}  {row['model_A']:.3f} Å, {reference} Å"
                              f" (printed minus coordinate {row['printed_minus_coordinate_A']:+.3f} Å)")
            angles = result["printed_geometry"]["angles"]
            if angles["matches"] is None:
                print(f"Printed bond angles  {angles.get('reason') or angles['status']}")
            else:
                matches = angles["matches"]
                if six_angles is None:
                    print(f"Printed angles involving these atoms  {len(matches)}")
                else:
                    matches = [row for row in matches if row["angle"] not in six_angles["angles"]]
                    print(f"Printed angles at the donor O3'  {len(matches)}")
                descriptions = {"ASYMMETRIC_UNIT": "matches the asymmetric unit alone",
                                "CRYSTAL_MATE": "matches the named crystal mate alone", "BOTH": "fits both coordinate readings",
                                "NEITHER": "differs from both coordinate readings", "UNAVAILABLE": "coordinate comparison unavailable"}
                for row in matches:
                    image_note = " (different image printed)" if row["image_relation"] == "OTHER_IMAGE" else ""
                    print(f"  {row['angle']}  GEO {row['model_degrees']:.2f}° {descriptions[row['coordinate_agreement']]}{image_note}")
        reference = result.get("native_reference_links")
        if reference is not None:
            print("Intact links with matching residue definitions  " + reference.get("reference_status", reference["status"]))
            if reference.get("reason"):
                print("  " + reference["reason"])
            for group in reference["groups"]:
                pairs = ", ".join(source + " to " + target for source, target in group["links"])
                print(f"  {pairs} share {len(group['terms'])} recorded covalent terms")
    flanks = result.get("numbered_refinement", {}).get("flanking_residue_geometry")
    return 2 if partial or (flanks and flanks["status"] != "OBSERVED") else 0


def _cif_link_native(args: argparse.Namespace) -> int:
    from .cif_attachment_native import inspect_native_attachment_links

    try:
        report = inspect_native_attachment_links(args.manifest, args.native_receipt)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        else:
            print(f"Captured native interpretation: {report['native_status']}; links: {report['link_status']}; source definitions: {report['definition_status']}")
            if 'atom_name_mapping' in report:
                print(f"Observed native atom aliases: {report['atom_name_mapping']['alias_count']}; mapped source definitions: {report['mapped_definition_status']}")
                hydrogen = [row['hydrogen_inventory'] for row in report['mapped_definitions'].values()]
                if hydrogen:
                    print(f"Hydrogen inventories: {sum(row['status'] == 'RECORDED' for row in hydrogen)} recorded; {sum(row['inventory_status'] == 'DIFFERENT' for row in hydrogen)} with attachment/count differences; {sum(row['inventory_status'] == 'MATCH' and row['name_status'] == 'DIFFERENT' for row in hydrogen)} with equal-count label differences; {sum(row['status'] != 'RECORDED' for row in hydrogen)} unavailable")
                else:
                    print("Hydrogen inventories: not assessed (native atom mappings unavailable)")

            if report['native_error']:
                print("Captured error: " + report['native_error'])
            unavailable = [site for site,row in report['definitions'].items() if row['formal_charge_status'] == 'UNSUPPORTED']
            if unavailable:
                print("Formal charge readback unavailable at: " + ", ".join(unavailable))
            print("Read-only comparison. Observed native types and link targets remain chemically/numerically unqualified.")
        return 2
    except (OSError, ValueError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1


def _cif_link_plan(args: argparse.Namespace) -> int:
    from .cif_attachment_links import inspect_attachment_links

    try:
        report = inspect_attachment_links(args.manifest)
        if args.json:
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        else:
            print(f"Source links: {report['binding_status']}; plan: {report['plan_status']}; projections: {report['projection_status']}")
            print(f"Selected sites: {len(report['covered_sites'])}; reciprocal links: {len(report['links'])}; other model sites: {len(report['unselected_model_sites'])}")
            if report['review_reasons']:
                print("Review: " + ", ".join(report['review_reasons']))
            print("Read-only source contract; native linkage remains unqualified. No preparation or adoption occurs.")
        return 2
    except (OSError, ValueError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1


def _cif_prepared_backbone(run, *, registration=None, discovery=None, continuations=None,
                           candidate_model=None, native_receipt=None, as_json=False):
    from .cif_prepared_backbone import review_prepared_backbone
    try:
        report = review_prepared_backbone(run, registration=registration, discovery=discovery, continuations=continuations,
                                          candidate_model=candidate_model, native_receipt=native_receipt)
    except (OSError, ValueError, ImportError, RuntimeError) as exc:
        print(f"Could not review the prepared backbone: {exc}", file=sys.stderr)
        return 2
    if as_json:
        print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
        return 0
    print("Recorded Coot construction: " + report["prepared_model"]["path"])
    print("Local O3′–P bonds: " + str(len(report["local_links"])))
    print("Protected terminal phosphates: " + (", ".join(report["protected_terminal_phosphates"]) or "none"))
    open_sites = [row["site"] for row in report["without_local_incoming"]]
    print("Phosphates without a local incoming O3′: " + (", ".join(open_sites) or "none"))
    for row in report["registered_continuations"]:
        print(f"  {row['o3_site']} O3′ ({row['o3_image']}) to {row['phosphate_site']} P: {row['distance_A']:.3f} Å")
    if open_sites and registration is None:
        print("To check the assigned crystal partners, supply --registration, --discovery-input and --backbone-continuations to cif-doctor prepared-backbone.")
    print("These measurements describe the construction before refinement.")
    if "native_candidate" in report:
        candidate = report["native_candidate"]
        print(f"Unselected candidate read by Phenix {candidate['phenix_version']}: {candidate['candidate_model_sha256']}")
        for row in candidate["registered_continuations"]:
            print(f"  {row['o3_site']} O3′ to {row['phosphate_site']} P measures {row['distance_A']:.3f} Å "
                  f"({len(row['matched_local_links'])} intact reference links, target {row['native_bond_target_A']:.3f} Å)")
    return 0


def _cif_checked_preparation(args: argparse.Namespace) -> int:
    """Explain the existing owner's result without promoting it to refinement."""
    from .campaign_process import CampaignProcessError
    from .phosphate import UnverifiedIncomingPhosphate
    from .cif_ordinary_postmr import (
        _ordinary_request_directory, continue_checked_postmr, prepare_checked_postmr,
        read_ordinary_postmr_result,
    )
    run = args.run.expanduser().absolute()
    try:
        if args.cif_action == "preparation-status":
            from .cif_complete_request import inspect_dictionary_request
            from .postmr_lineage import RECORD_PATH
            state = inspect_dictionary_request(_ordinary_request_directory(run))
            print(f"Preparation: {state['state']}")
            print(f"Further attempt: {state['availability']}")
            if state["state"] == "NOT_RECORDED" and (run / RECORD_PATH).is_file():
                print("Coot returned a construction. There is no published dictionary request.")
                print("Inspect its backbone: " + shlex.join(["nasolve", "cif-doctor", "prepared-backbone", str(run)]))
                return 0
            for row in state['attempts']:
                print(f"Attempt {row['number']}: {row['state']}")
                if row['state'] == 'STOPPED_UNFINISHED':
                    print("  The recorded processes have stopped. The completion record is missing.")
                    repair = row['children'].get('repair', {})
                    if repair.get('state') == 'STOPPED' and repair['finished']['outcome'] == 'RAISED':
                        print("  Dictionary repair ended with an error.")
                    if row['children'].get('continuation', {}).get('state') == 'NOT_CREATED':
                        print("  The run stopped before its ReadySet continuation.")
            if state['availability'] == 'EXHAUSTED':
                print("This request has used all its allowed attempts.")
            else:
                print("A new attempt requires every earlier process to be known stopped.")
            return 0
        if args.cif_action == "prepared-result":
            result = read_ordinary_postmr_result(run, attempt_number=args.attempt)
        else:
            config = load_config()
            phenix = discover_phenix(config, explicit=args.phenix_root)
            if args.cif_action == "continue-preparation":
                result = continue_checked_postmr(run, phenix,
                    after_attempt=args.after_attempt, store_root=args.store)
            else:
                coot = None
                try:
                    coot = discover_coot(config, explicit=args.coot)
                except CootDiscoveryError:
                    if args.coot:
                        raise
                from .cif_generation_input import ordinary_generation_options
                generation_options = ordinary_generation_options(args.dictionary_input_policy)
                result = prepare_checked_postmr(run, phenix, store_root=args.store,
                    **_postmr_source_options(args),
                    coot_executable=coot.executable if coot else None,
                    allow_mr_review=args.allow_mr_review, restraint_scope=args.restraint_scope,
                    **({"exclude_secondary_sites": tuple(args.exclude_secondary_site)}
                       if getattr(args, "exclude_secondary_site", None) else {}),
                    modified_pairs_only=args.modified_pairs_only,
                    allow_unreviewed_backbone=args.allow_unreviewed_backbone,
                    **({"automatic_plane_support":True} if args.automatic_plane_support else {}),
                    **({"generation_options":generation_options} if generation_options else {}))
    except (OSError, ValueError, ConfigError, CootDiscoveryError, PhenixDiscoveryError,
            PostMRPreparationError, CampaignProcessError, TimeoutError) as exc:
        print(f"Preparation could not complete: {exc}", file=sys.stderr)
        if isinstance(exc, UnverifiedIncomingPhosphate):
            print("Inspect the recorded construction: " + shlex.join([
                "nasolve", "cif-doctor", "prepared-backbone", str(run)]), file=sys.stderr)
        else:
            print("Read saved attempts: " + shlex.join([
                "nasolve", "cif-doctor", "preparation-status", str(run)]), file=sys.stderr)
        return 2
    print(result.message)
    print(f"ReadySet: {result.readyset_status}")
    if result.model_path is not None:
        print(f"Checked model: {result.model_path}")
    for path in result.dictionary_paths:
        print(f"Chemical dictionary: {path}")
    for path in result.restraint_paths:
        print(f"Base-pair/geometry restraints: {path}")
    print(f"Preparation report: {result.report_path}")
    if result.model_path is not None:
        print("Inspect this preparation (requires its MR map): " + shlex.join([
            "nasolve", "show", str(result.run_directory),
            "--preparation-attempt", str(result.attempt_number)]))
    for limitation in result.limitations:
        print(limitation)
    if result.model_path is not None and getattr(result, 'local_fit_site', None) is not None:
        print("Fit this sugar for review: " + shlex.join([
            "nasolve", "cif-doctor", "fit-sugar", str(result.run_directory), "--attempt", str(result.attempt_number)]))
    print("Read this result again: " + shlex.join([
        "nasolve", "cif-doctor", "prepared-result", str(result.run_directory),
        "--attempt", str(result.attempt_number)]))
    return 0 if result.model_path is not None else 2


def _cif_fit_sugar(args: argparse.Namespace) -> int:
    from subprocess import TimeoutExpired
    from .campaigns import CampaignError
    from .cif_furanose_fit_attempt import fit_checked_sugar, read_checked_sugar_fit

    try:
        if args.read_fit is not None:
            fit = read_checked_sugar_fit(args.run, attempt_number=args.attempt, fit_number=args.read_fit)
        else:
            fit = fit_checked_sugar(args.run, lambda: discover_phenix(load_config(), explicit=args.phenix_root),
                                    attempt_number=args.attempt, after_fit=args.after_fit)
    except (OSError, ValueError, ConfigError, PhenixDiscoveryError, PostMRPreparationError, CampaignError, TimeoutExpired) as exc:
        print(f"Local sugar fit could not complete: {exc}", file=sys.stderr)
        return 2
    print(f"Geometry-only fit {fit.number} for {fit.observations['site']} {fit.observations['component']}.")
    print(f"Review model: {fit.model}")
    print(f"Fit measurements: {fit.report}")
    return 0


def _cif_publish_preparation(args: argparse.Namespace) -> int:
    from .cif_postmr_publication import publish_checked_preparation_with_notes, publish_preparation_alternative
    from .campaigns import CampaignError
    alternative = getattr(args, "as_alternative", False)
    try:
        fit_options = {k: v for k, v in (("sugar_fit", args.sugar_fit), ("native_receipt", args.native_receipt)) if v is not None}
        if args.sugar_fit is not None and args.native_receipt is None:
            fit_options['discover_phenix'] = lambda: discover_phenix(load_config(), explicit=args.phenix_root)
        if args.after_native_read is not None:
            fit_options['after_native_read'] = args.after_native_read
        publish = publish_preparation_alternative if alternative else publish_checked_preparation_with_notes
        result, notes = publish(args.run, attempt_number=args.attempt, **fit_options)
    except (OSError, ValueError, ConfigError, PhenixDiscoveryError, CampaignError, CheckpointError, PostMRPreparationError) as exc:
        print(f"Preparation handoff could not complete: {exc}", file=sys.stderr)
        print("Preserve saved work; retry the same attempt to finish an interrupted publication.", file=sys.stderr)
        return 2
    identifier = result['checkpoint_id'] if alternative else 'postmr'
    prepared = result['preparation'] if alternative else result
    print(prepared["message"])
    if alternative:
        print("Saved an alternative from the same frozen construction; current checkpoint selection is unchanged.")
    for note in notes:
        print(f"Preparation note: {note}")
    print(f"ReadySet: {prepared['readyset']['status']}")
    print(f"Checkpoint: {identifier} (REVIEW; refinement has not been run)")
    print("Inspect (requires its saved map): " + shlex.join(["nasolve", "show", str(args.run), "--checkpoint", identifier]))
    return 0


def _cif_deposition_links(args: argparse.Namespace) -> int:
    from .cif_deposition_links import inspect_deposition_links

    try:
        result = inspect_deposition_links(args.model, processed=args.processed, maximum=args.max_step,
                                          include_ordinary_steps=args.ordinary_steps)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(result, indent=2, allow_nan=False))
    else:
        for name in ("model", "processed"):
            if name in result:
                data = result[name]
                steps = data["ordinary"]
                print(f"{name.capitalize()}: {steps['measured']} ordinary steps measured, "
                      f"{len(steps['long_steps'])} long, {len(steps['unmeasured'])} unmeasured, "
                      f"{len(steps['sequence_gaps'])} sequence gaps. "
                      f"{len(data['declared'])} declared O3'-P links.")
                if "steps" in steps:
                    complete = sum(row["status"] == "MEASURED" for row in steps["steps"])
                    print(f"  {complete} of {len(steps['steps'])} ordinary steps have complete phosphate geometry within the distance limit.")
                for step in steps["long_steps"][:5]:
                    names = []
                    for side in ("from", "to"):
                        author = step.get(side + "_author")
                        names.append("".join(author) if author else f"{step['label_asym_id']}/{step[side + '_label_seq_id']}")
                    print(f"  {names[0]} to {names[1]}: {step['distance_A']:.3f} Å")
        if "comparison" in result:
            missing = result["comparison"]["missing"]
            print("Processed comparison requires review." if missing is None else
                  f"{len(missing)} source covalent declarations missing from the returned coordinates.")
        print(f"{result['status']}. Use --json for individual sites and crystal images.")
    return 0 if result["status"] == "CHECKED" else 2


def _cif_doctor(args: argparse.Namespace) -> int:
    """Offline assessment/preparation and explicitly requested native candidates."""
    if args.cif_action == "prepare-phosphorothioate":
        from .cif_internal_phosphorothioate import prepare_internal_phosphorothioate
        try:
            result = prepare_internal_phosphorothioate(args.source.expanduser(), args.reference.expanduser(), args.code,
                                                       output=args.output.expanduser())
        except (ValueError, OSError) as exc:
            print(f"CIF Doctor: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(result, indent=2, allow_nan=False))
        elif result["status"] == "PREPARED":
            print(f"Wrote the internal {args.code} dictionary to {args.output}.")
            print("Both backbone links and the requested sulfur side still need to be checked on the model.")
        else:
            print("Review: " + " ".join(result["review_reasons"]))
        return 0 if result["status"] == "PREPARED" else 2
    if args.cif_action == "link-restraints":
        from .refinement_link_inspection import inspect_link_restraints
        try:
            result = inspect_link_restraints(args.model, args.link, geometry=args.geometry, checkpoint=args.checkpoint,
                                             preparation_model=args.preparation_model)
        except (OSError, ValueError, RuntimeError) as exc:
            print(f"CIF Doctor: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(result, indent=2, allow_nan=False))
        else:
            for stage, forces in result["stages"].items():
                if forces is None:
                    continue
                matched = sum(forces["matched_counts"].values())
                requested = sum(forces["expected_counts"].values())
                consistent = sum(forces["numerically_consistent_counts"].values())
                print(f"{stage.capitalize()} verified the source and values for {matched} of {requested} link restraints.")
                if consistent != matched:
                    print(f"The printed values agree for {consistent} of {requested} restraints.")
                for reason in forces["review_reasons"]:
                    print(reason)
            for reason in result["review_reasons"]:
                print(reason)
            print(result["status"])
        return 0 if result["status"] == "MATCH" else 2
    if args.cif_action == "sulfur-links":
        from .cif_sulfur_links import inspect_sulfur_links
        try:
            result = inspect_sulfur_links(args.model, args.dictionary, args.code, maximum=args.max_step)
        except (OSError, ValueError, RuntimeError) as exc:
            print(f"CIF Doctor: {exc}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(result, indent=2, allow_nan=False))
        else:
            print(f"{result['component']} sulfur links: {result['status']}.")
            for site in result["sites"]:
                label = f"Model {site['model']} {site['label_asym_id']}/{site['label_seq_id']}"
                if site["status"] == "MEASURED":
                    print(f"{label}: P–S {site['lengths_A']['sulfur']:.3f} Å, ordered volume {site['ordered_volume_A3']:+.2f} Å³.")
                else:
                    print(f"{label}: {site['status']}.")
            if result.get("review_reasons"):
                print("Review: " + ", ".join(result["review_reasons"]))
        return 0 if result["status"] == "MEASURED" else 2
    if args.cif_action == "deposition-geometry":
        from .cif_deposition_geometry import inspect_deposition_geometry, print_deposition_geometry
        try:
            result = inspect_deposition_geometry(args.model, args.validation, candidate=args.candidate, family=args.family)
        except (OSError, ValueError, RuntimeError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(result, indent=2, allow_nan=False))
        else:
            print_deposition_geometry(result)
        return 0 if result["status"] == "REMEASURED" else 2
    if args.cif_action == "deposition-links":
        return _cif_deposition_links(args)
    if args.cif_action == "residue-geometry":
        from .refinement_residue_geometry import inspect_residue_geometry, print_residue_geometry
        try:
            result = inspect_residue_geometry(args.model, args.site, geometry=args.geometry, checkpoint=args.checkpoint,
                                             reference_pdb=args.reference_pdb, reference_geometry=args.reference_geometry,
                                             reference_checkpoint=args.reference_checkpoint, sugar_pucker=args.sugar_pucker)
        except (OSError, ValueError, CheckpointError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
        elif "reference" in result:
            from .refinement_geometry_change import print_geometry_change
            print_geometry_change(result)
        else:
            print_residue_geometry(result)
        readings = (result["reference"], result["current"]) if "reference" in result else (result,)
        rings_ready = all(r.get("sugar_puckers", {}).get("status", "MEASURED") == "MEASURED" for r in readings)
        return 0 if result["status"] == "OBSERVED" and rings_ready else 2
    if args.cif_action == "phosphate-image":
        return _cif_phosphate_image(args)
    if args.cif_action == "build-phosphate-arm":
        from .cif_phosphate_arm import build_phosphate_arm

        reference, p_site, o3_site = args.reference
        try:
            result = build_phosphate_arm(args.model, reference, args.output, phosphate=args.phosphate,
                o3=args.o3, o3_image=args.o3_image, reference_phosphate=p_site, reference_o3=o3_site,
                reference_o3_image=args.reference_o3_image, reference_model=args.reference_model)
        except (ValueError, RuntimeError, OSError) as exc:
            print(f"Could not construct the phosphate arm: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
        else:
            print(f"Phosphate seed for a local fit: {args.output / 'seed.pdb'}")
            print(f"Receiving C4′–C5′ bond: {result['after']['C5_C4_A']:.3f} Å. Original model and selection preserved.")
        return 0
    if args.cif_action == "prepared-backbone":
        return _cif_prepared_backbone(args.run.expanduser(), registration=args.registration,
            discovery=args.discovery_input, continuations=args.backbone_continuations, as_json=args.json,
            candidate_model=args.candidate_model, native_receipt=args.native_receipt)
    if args.cif_action == "fit-sugar":
        return _cif_fit_sugar(args)
    if args.cif_action == "publish-preparation":
        return _cif_publish_preparation(args)
    if args.cif_action in {"prepare-run", "continue-preparation", "prepared-result", "preparation-status"}:
        return _cif_checked_preparation(args)
    if args.cif_action == "verify-pucker":
        from .cif_rna_pucker import ArchivedPuckerTableUnavailable, read_literal_pucker, verify_literal_pucker
        try:
            if args.replay and args.phenix_root is None:
                try:
                    result = read_literal_pucker(args.qualification, args.literal)
                except ArchivedPuckerTableUnavailable:
                    result = read_literal_pucker(args.qualification, args.literal, discover_phenix(load_config()))
            else:
                installation = discover_phenix(load_config(), explicit=args.phenix_root)
                if args.replay:
                    result = read_literal_pucker(args.qualification, args.literal, installation)
                else:
                    result = verify_literal_pucker(args.qualification, args.literal, installation, include_observed_states=True)
        except (OSError, ValueError, RuntimeError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(result, indent=2, allow_nan=False))
        else:
            print(f"{result['component']}: both coordinate seeds match the literal dictionary "
                  "and the native pucker targets.")
        return 0
    if args.cif_action == "explain-pucker":
        from .cif_rna_pucker import review_pucker_adjustment
        try:
            installation = discover_phenix(load_config(), explicit=args.phenix_root)
            result = review_pucker_adjustment(args.qualification, installation)
        except (OSError, ValueError, RuntimeError) as exc:
            print(str(exc), file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(result, indent=2, allow_nan=False))
        else:
            if "tables" in result:
                print(f"{result['component']} {result['status']}")
                for seed in result["seeds"]:
                    counts = seed["matched_rows"]
                    print(f"  {seed['seed']} selected {seed['modifier']} with {counts['bonds']} bonds, "
                          f"{counts['angles']} angles and {counts['torsions']} torsions.")
            else:
                rows = result["matched_rows"]
                print(f"{result['component']} {result['modifier']}: {result['status']}. "
                      f"Matched rows for bonds ({rows['bonds']}), angles ({rows['angles']}) "
                      f"and torsions ({rows['torsions']}).")
            for seed in result["seeds"]:
                if seed["adjusted_checks_failed"]:
                    print(f"  {seed['seed']}: " + ", ".join(seed["adjusted_checks_failed"]))
        return 0 if result["status"] in {"ADJUSTED_TARGETS_EXPLAINED", "SEED_TARGETS_EXPLAINED"} else 2
    if args.cif_action == "link-native":
        return _cif_link_native(args)
    if args.cif_action == "link-plan":
        return _cif_link_plan(args)
    if args.cif_action == "site-plan":
        return _cif_site_plan(args)
    if args.cif_action == "fana":
        return _cif_fana(args)
    if args.cif_action == "profile":
        return _cif_profile(args)
    if args.cif_action == "catalogue":
        return _cif_catalogue(args)
    if args.cif_action == "generate-candidate":
        return _cif_generate_candidate(args)
    from .cif_doctor import assess_dictionaries
    from .cif_doctor_repair import prepare_dictionary
    from .cif_doctor_run import assess_run

    try:
        outputs = ([args.output, args.report] if args.cif_action == "prepare"
                   else [args.output])
        for output in outputs:
            output = output.expanduser() if output is not None else None
            if output is not None and (output.exists() or output.is_symlink()):
                raise ValueError(f"Refusing to overwrite {output}")
        if args.cif_action == "prepare":
            if args.report is not None and args.report.expanduser().resolve() == args.output.expanduser().resolve():
                raise ValueError("Candidate and JSON receipt need different paths")
            source = args.dictionary.expanduser().resolve()
            candidate = args.output.expanduser().resolve()
            payload = prepare_dictionary(source, candidate, recipe=args.recipe)
            root = Path(os.path.commonpath([str(source.parent), str(candidate.parent)]))
            for key, path in (("source", source), ("output", candidate)):
                payload[key].update({"anchor": "inputs", "relative_path": path.relative_to(root).as_posix()})
            payload["input_context"] = {
                "anchor": "inputs", "root_provenance": str(root),
                "replay_requires_explicit_root": True,
            }
            receipt = args.report.expanduser() if args.report is not None else None
        elif args.cif_action == "compare":
            from .cif_doctor import compare_dictionaries

            source = args.source.expanduser().resolve()
            candidate = args.candidate.expanduser().resolve()
            payload = compare_dictionaries([source], [candidate], compare_stereo_planes=True, compare_stereo_bonds=True)
            root = Path(os.path.commonpath([str(source.parent), str(candidate.parent)]))
            for key, path in (("source_assessment", source), ("effective_assessment", candidate)):
                payload[key]["inputs"][0].update({
                    "anchor": "inputs", "relative_path": path.relative_to(root).as_posix(),
                })
            payload["input_context"] = {
                "anchor": "inputs", "root_provenance": str(root),
                "replay_requires_explicit_root": True,
            }
            receipt = args.output.expanduser() if args.output is not None else None
        else:
            if args.refined_planes is True and args.run is None:
                raise ValueError("--refined-planes requires --run or an explicit GEO path with --model PDB")
            if args.min_contact_overlap is not None and not args.contacts_at:
                raise ValueError("--min-contact-overlap requires --contacts-at")
            if args.contacts_at and args.run is None:
                raise ValueError("--contacts-at requires --run")
            if args.b_factors_at and args.run is None:
                raise ValueError("--b-factors-at requires --run")
            if args.refined_links and args.run is None:
                raise ValueError("--refined-links requires --run")
            if args.bundle is not None:
                if args.refined_planes is not None:
                    raise ValueError("Printed planes need a numbered run or an explicit model and GEO")
                if args.bond_targets is not None:
                    raise ValueError("Bond target inspection needs a numbered run or an explicit model and GEO")
                if args.run is not None or args.dictionaries or args.model is not None or args.checkpoint is not None or args.stage != "standalone":
                    raise ValueError("--bundle selects its frozen model/resources; omit --run, dictionaries, --model, --checkpoint and --stage")
                from .cif_runtime_bundle import assess_runtime_bundle
                payload = assess_runtime_bundle(args.bundle, template_bonds=args.template_bonds)
            elif args.run is not None:
                if args.refined_planes is not None and args.refined_planes is not True:
                    raise ValueError("--run uses its recorded geometry. Give --refined-planes without a GEO path.")
                if args.bond_targets is not None and args.bond_targets is not True:
                    raise ValueError("--run uses its recorded geometry. Give --bond-targets without a GEO path.")
                if args.dictionaries or args.model is not None or args.stage != "standalone":
                    raise ValueError("--run selects its frozen model/bundle; omit dictionaries, --model and --stage")
                payload = assess_run(args.run, checkpoint=args.checkpoint, refined_planes=bool(args.refined_planes),
                                     refined_links=args.refined_links, contact_sites=args.contacts_at,
                                     minimum_contact_overlap=args.min_contact_overlap,
                                     b_factor_sites=args.b_factors_at, bond_targets=args.bond_targets is True,
                                     template_bonds=args.template_bonds)
            else:
                if not args.dictionaries or args.checkpoint is not None:
                    raise ValueError("Provide dictionary paths, or --run with an optional --checkpoint")
                paths = [path.expanduser().resolve() for path in args.dictionaries]
                model = args.model.expanduser().resolve() if args.model is not None else None
                if args.bond_targets is not None and (model is None or args.bond_targets is True):
                    raise ValueError("Standalone --bond-targets requires a GEO path and --model PDB")
                if args.refined_planes is not None and model is None:
                    raise ValueError("Standalone --refined-planes requires a GEO path and --model PDB")
                payload = assess_dictionaries(paths, stage=args.stage, model=model)
                if args.template_bonds:
                    from .cif_template_bonds import read_template_bonds
                    payload["template_bonds"] = read_template_bonds(paths, payload)
                if args.bond_targets is not None or args.refined_planes is not None:
                    from .model_assessment import file_sha256
                    from .refinement_component_bonds import apply_bond_target_review, read_component_bond_targets
                    from .refinement_component_planes import read_component_planes
                    readings = (
                        ("refined_bond_targets", args.bond_targets, read_component_bond_targets),
                        ("refined_printed_planes", args.refined_planes, read_component_planes),
                    )
                    for key, requested, reader in readings:
                        if requested is None:
                            continue
                        geometry = requested.expanduser()
                        options = {"restraint_inputs": zip(paths, payload["inputs"], strict=True)} if key == "refined_bond_targets" else {}
                        observed = reader(model, geometry, payload["components"], **options)
                        if observed["model_sha256"] != payload["model"].get("sha256"):
                            raise ValueError("Model changed during printed geometry inspection")
                        observed["geometry"] = {"anchor": "geometry-input", "relative_path": geometry.name, "sha256": observed["geometry_sha256"]}
                        payload[key] = observed
                    if any(file_sha256(path) != item["sha256"] for path, item in zip(paths, payload["inputs"], strict=True)):
                        raise ValueError("Dictionary changed during printed geometry inspection")
                    if args.bond_targets is not None:
                        apply_bond_target_review(payload)
                root = Path(os.path.commonpath([str(path.parent) for path in paths]))
                for item, path in zip(payload["inputs"], paths):
                    item.update({"anchor": "inputs", "relative_path": path.relative_to(root).as_posix()})
                payload["input_context"] = {
                    "anchor": "inputs", "root_provenance": str(root),
                    "replay_requires_explicit_root": True,
                }
                if model is not None:
                    descriptor = payload.get("model") or {}
                    payload["model_reference"] = {
                        "anchor": "model-input", "relative_path": model.name,
                        "sha256": descriptor.get("sha256"), "size": descriptor.get("size"),
                    }
            receipt = args.output.expanduser() if args.output is not None else None
        text = json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n"
        if receipt is not None:
            with receipt.open("x", encoding="utf-8") as handle:
                handle.write(text)
        if args.json:
            print(text, end="")
        else:
            print(f"CIF Doctor: {payload.get('status', 'PREPARED')}")
            if "dictionary_status" in payload and "refined_links" in payload:
                print(f"Dictionary assessment · {payload['dictionary_status']}. "
                      "Read the preflight and final link checks separately.")
            for item in payload.get("template_bonds", {}).get("components", []):
                label = f"Dictionary {item['input_index'] + 1}, {item['component']}"
                if "reason" in item:
                    print(f"{label} template bonds unavailable ({item['reason']}).")
                for coords in item["coordinate_sets"]:
                    measured = [r for r in coords["bonds"] if "distance_A" in r]
                    print(f"{label}, {coords['family']} measured {len(measured)}/{len(coords['bonds'])} heavy-atom bonds.")
                    if measured:
                        row = max(measured, key=lambda r: abs(r["minus_target_A"]))
                        print(f"  {'–'.join(row['atoms'])} has the largest difference. "
                              f"Coordinates {row['distance_A']:.3f} Å, target {row['target_A']:.3f} Å.")
            for field, stage in (("preflight_printed_planes", "Preflight"), ("refined_printed_planes", "Final")):
                if field not in payload:
                    continue
                reading = payload[field]
                for arm in ((reading or {}).get("written_ring_arms") or [])[:8]:
                    if arm["status"] == "MEASURED":
                        tip = arm["arm_atoms"][-1]
                        height = arm["arm_distances_angstrom"][tip]
                        print(f"{stage} {arm['site']} {arm['component']} {tip} is {height:.3f} Å from its six-atom ring.")
                    else:
                        print(f"{stage} {arm['site']} {arm['component']} arm geometry unavailable. {arm['reason']}.")
                if not reading or reading["sites"] is None:
                    reason = (reading["reason"] or reading["status"]) if reading else "no recorded GEO"
                    print(f"{stage} printed component planes unavailable ({reason}).")
                    continue
                sites = reading["sites"]
                sources = [(site, plane) for site in sites for plane in site["dictionary_planes"] or []]
                mismatches = [(site, plane) for site, plane in sources if plane["status"] != "EXACT_MODELED_MEMBERS"]
                print(f"{stage} covalent planes  {len(sources) - len(mismatches)} of {len(sources)} CIF planes "
                      f"have exactly the modeled atoms as positive-weight members.")
                if any(s["dictionary_planes"] is None for s in sites):
                    print("Conflicting CIF definitions leave additional sites unassessed.")
                for site, plane in mismatches[:8]:
                    missing = plane["modeled_atoms_without_positive_covalent_plane"]
                    detail = "  No positive covalent plane contains " + ", ".join(missing) + "." if missing else ""
                    print(f"  {site['site']} {site['component']} {plane['plane_id']}  {plane['status']}.{detail}")
            for field, stage in (("preflight_bond_targets", "Preflight"), ("refined_bond_targets", "Final")):
                if field not in payload:
                    continue
                bonds = payload[field]
                if bonds is None or bonds["counts"] is None:
                    detail = (bonds.get("reason") or bonds["status"]) if bonds else "no recorded geometry"
                    print(f"{stage} bond target comparison unavailable ({detail}).")
                    continue
                counts = bonds["counts"]
                changes = sum(n for kind, n in counts.items() if kind in {"TARGET_DIFFERS", "TARGET_AND_SIGMA_DIFFER"})
                changed_sigma = counts.get("SIGMA_DIFFERS", 0) + counts.get("TARGET_AND_SIGMA_DIFFER", 0)
                print(f"{stage} bond targets in supplied components  {sum(counts.values())} printed bonds, "
                      f"{changes} different lengths, {changed_sigma} different sigmas.")
                for row in [r for r in bonds["observations"] if r["comparison"] in {"TARGET_DIFFERS", "TARGET_AND_SIGMA_DIFFER"}][:8]:
                    print(f"  {row['site']} {row['component']} {'–'.join(row['atoms'])}  CIF {row['dictionary_ideal_A']:.3f} Å, "
                          f"Phenix {row['printed_ideal_A']:.3f} Å ({row['origin']}), model {row['model_A']:.3f} Å.")
                files = {entry["input_index"]: entry["name"] for entry in bonds.get("edit_inputs", [])}
                matches = [(row, edit) for row in bonds["observations"] for edit in row.get("explicit_bond_edits", [])
                           if edit["matches_printed_parameters"]]
                for row, edit in matches[:8]:
                    print(f"  {row['site']} {row['component']} {'–'.join(row['atoms'])}  Printed target and sigma match "
                          f"{files[edit['input_index']]} (line {edit['line']}).")
            if "b_factors" in payload:
                for site, group in payload["b_factors"]["sites"].items():
                    if group.get("b_change_range_A2") is not None:
                        low, high = group["b_change_range_A2"]
                        print(f"{site} {group['component']} B changes span {low:+.2f} to {high:+.2f} Å² "
                              f"across {group['matched_atoms']} of {len(group['atoms'])} atoms. "
                              f"Occupancies changed for {group['changed_occupancies']}.")
                    elif group["status"] == "PARTIAL":
                        print(f"{site} {group['component']} has no matching atom identities across the two models.")
                    elif group["status"] == "SELECTED_ONLY":
                        print(f"{site} {group['component']} has {len(group['atoms'])} saved B readings "
                              "with no verified refinement parent for comparison.")
                    else:
                        print(f"{site} B factors are unavailable. {group['reason']}")
            for field, stage in (("preflight_contacts", "Preflight"), ("refined_contacts", "Refined")):
                if field not in payload:
                    continue
                contacts = payload[field]
                if contacts is None:
                    print(f"{stage} nonbonded geometry is unavailable.")
                elif contacts["status"] != "OBSERVED":
                    print(f"{stage} nonbonded contacts were {contacts['status']}. {contacts['reason'] or ''}".rstrip())
                else:
                    for site, group in contacts["sites"].items():
                        atoms = group["atoms"]
                        shorter = sum(values["shorter_than_vdw"] > 0 for values in atoms.values())
                        print(f"{stage} {site} {group['component']}: {shorter} of {len(atoms)} atoms have a "
                              "reported distance below the Phenix van der Waals distance.")
                    screen = contacts.get("overlap_screen")
                    if screen is not None:
                        matches = screen["contacts"]
                        print(f"{stage} has {len(matches)} printed contacts with overlap of at least "
                              f"{screen['minimum_overlap_A']:g} Å at the chosen sites.")
                        for row in matches[:8]:
                            left, right = (" ".join(end) for end in row["endpoints"])
                            image = row["image_of_second_atom"]
                            suffix = f" (second atom at {image})" if image else ""
                            print(f"  {left} to {right}{suffix}  {row['overlap_A']:.3f} Å overlap")
                        if len(matches) > 8:
                            print("  Use --json for the complete contact list.")
            for field, stage in (("preflight_links", "Preflight"), ("refined_links", "Refined")):
                if field not in payload:
                    continue
                links = payload[field]
                checkpoint = payload["run_context"]["checkpoint"]["id"]
                if links is None:
                    name = "isolated preflight" if field == "preflight_links" else "final"
                    print(f"{checkpoint} has no frozen {name} geometry.")
                else:
                    print(f"{stage} bonds at {checkpoint} were reported as {links['status']}.")
                    if links.get("reason"):
                        print(f"  {links['reason']}")
                    if links["status"] == "OBSERVED":
                        print("  Comparison requires a checked preparation. The JSON lists the observed bonds.")
                    if links["matched_backbone"] is not None:
                        print(f"  Matched {links['matched_backbone']} backbone bonds and "
                              f"{links['matched_supplied']} explicitly supplied distances.")
                    fit = links.get("supplied_distance_fit")
                    if fit is not None:
                        for key, description in (("most_compressed", "Most compressed"), ("most_extended", "Most extended")):
                            row = fit[key]
                            if row is not None:
                                pair = " to ".join(" ".join(atom) for atom in row["endpoints"])
                                print(f"  {description}: {pair}, {row['model_A']:.3f} Å for a {row['target_A']:.3f} Å target "
                                      f"({row['signed_widths']:+.2f} restraint widths).")
                        if fit["ambiguous"]:
                            print(f"  {fit['ambiguous']} matched distances have multiple same-image terms and cannot be ranked.")
                    for row in links["links"]:
                        if row["classification"] in {"OUTSIDE_DECLARATION", "SYMMETRY_REVIEW"}:
                            pair = " to ".join(" ".join(atom) for atom in row["endpoints"])
                            image = f" (second atom at {row['image_of_second_atom']})" if row["image_of_second_atom"] else ""
                            print(f"  {pair}{image}, {row['origin']}, {row['model_A']:.3f} Å.")
                    for key in ("missing_backbone", "missing_supplied"):
                        for ends in links[key] or []:
                            print("  Missing " + " to ".join(" ".join(atom) for atom in ends) + ".")
            if "refined_planes" in payload:
                checkpoint = payload["run_context"]["checkpoint"]["id"]
                planes = payload["refined_planes"]
                if planes is None:
                    print(f"{checkpoint} has no selected-site plane capture.")
                else:
                    print(f"Refined planes at {checkpoint}: {planes['status']}.")
                    if planes["reason"]:
                        print(planes["reason"])
                    for plane in planes["planes"]:
                        members = [m for m in plane["members"] if m["other_members"]["distance_angstrom"] is not None]
                        if members:
                            furthest = max(members, key=lambda m: m["other_members"]["distance_angstrom"])
                            print(f"  {plane['site']} {plane['component']} plane {plane['proxy_index']}: "
                                  f"{furthest['atom']} lies furthest from the other members "
                                  f"({furthest['other_members']['distance_angstrom']:.3f} Å).")
                    comparison = planes.get("source_ring_arm_changes", {})
                    for phase, reason in comparison.get("unavailable", {}).items():
                        print(f"  The {phase} arm measurement is unavailable. {reason}")
                    changes = {(r["site"], tuple(r["arm_atoms"])): r for r in comparison.get("arms", [])}
                    for arm in planes["source_ring_arms"] or []:
                        tip = arm["arm_atoms"][-1]
                        site = f"{arm['site']} {arm['component']} {tip}"
                        change = changes.get((arm["site"], tuple(arm["arm_atoms"])))
                        if change is not None and change["tip_height_change_A"] is not None:
                            before, after = change["preflight"], change["refined"]
                            print(f"  {site} moved from {before['tip_height_A']:.3f} to {after['tip_height_A']:.3f} Å "
                                  f"from its six ring atoms. Its terminal bond went from {before['terminal_bond_A']:.3f} "
                                  f"to {after['terminal_bond_A']:.3f} Å.")
                        elif arm["status"] == "MEASURED":
                            height = arm["arm_distances_angstrom"][tip]
                            print(f"  {site} lies {height:.3f} Å from the six ring atoms fitted alone.")
                        else:
                            print(f"  {site} could not be measured against its ring. {arm['reason']}.")
            if payload.get("solution_report", {}).get("text"):
                print(payload["solution_report"]["text"])
            assessments = [("", payload)]
            if args.cif_action == "compare":
                assessments.extend((label, payload[key]) for label, key in
                                   (("Source", "source_assessment"), ("Candidate", "effective_assessment")))
            elif args.cif_action == "prepare":
                assessments.append(("Candidate", payload["after_assessment"]))
            for label, assessment in assessments:
                if label:
                    print(f"{label} assessment: {assessment['status']}")
                for finding in assessment.get("findings", []):
                    if finding.get("status") not in {"PASS", "NOT_RUN"}:
                        component = finding.get("component_id", "")
                        print(f"  {component} {finding.get('rule_id', finding.get('rule', '?'))}: "
                              f"{finding.get('status')} — {finding.get('message', finding.get('reason', ''))}")
            if receipt is not None:
                print(f"Receipt: {receipt}")
            if args.cif_action == "prepare":
                print(f"Candidate: {candidate}")
                print(f"Assessment: {payload['after_assessment']['status']}; "
                      f"adoption: {payload['adoption_status']}")
        status = (payload["after_assessment"]["status"] if args.cif_action == "prepare"
                  else payload.get("status"))
        return 3 if status == "INVALID" else 2 if status in {"REVIEW", "UNASSESSED"} else 0
    except (OSError, ValueError, CheckpointError) as exc:
        print(f"CIF Doctor: {exc}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "refine":
        if args.refine_action == "status":
            args.checkpoint_action = "list"
            return _checkpoints(args)
        return _autorefine(args)
    if args.command == "sticky":
        from .bench_commands import sticky_end
        return sticky_end(args)
    if args.command == "solve":
        from .training_session import command
        return command(args)
    if args.command == "guide":
        from .command_guide import command
        return command(args)
    if args.command == "configure" and args.configure_target == "phenix":
        return _configure_phenix(args.path)
    if args.command == "configure" and args.configure_target == "coot":
        return _configure_coot(args.path)
    if args.command == "configure" and args.configure_target == "private-donors":
        return _configure_private_donors(args.choice)
    if args.command == "workspace":
        return _workspace(args)
    if args.command == "preset":
        return _preset(args)
    if args.command == "campaign":
        return _campaign(args)
    if args.command == "check":
        return _check(args.phenix_root, offline=args.offline)
    if args.command == "premr":
        from .pre_mr import pre_mr_command
        return pre_mr_command(args)
    if args.command == "automr":
        return _automr(args)
    if args.command == "postmr":
        return _postmr(args)
    if args.command == "backbone-review":
        return _backbone_review(args)
    if args.command == "autosol":
        return _autosol(args)
    if args.command == "autorefine":
        return _autorefine(args)
    if args.command in {"refine-doctor", "refine_doctor"}:
        return _refine_doctor(args)
    if args.command == "cif-doctor":
        return _cif_doctor(args)
    if args.command == "checkpoints":
        return _checkpoints(args)
    if args.command == "show":
        return _show(args)
    return 2
