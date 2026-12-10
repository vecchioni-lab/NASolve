import json
import shutil
import tempfile
import unittest

import pytest
from functools import partial
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from nasolve.automr_input import AutoMRInputError
from nasolve.campaign_stages import CampaignStageError, execute_stage
from nasolve.campaigns import CampaignError, campaign_status, plan_campaign
from nasolve.config import AppConfig
from nasolve.model_compatibility import load_model_compatibility_facts
from nasolve.phenix_runtime import PhenixInstallation
from nasolve.phaser import PhaserExecutionError
from nasolve.postmr import prepare_postmr
from nasolve.coot_runtime import CootDiscoveryError
from nasolve.presets import load_preset

from .helpers import make_dataset, make_mtz_dump, make_phaser, w_model_text as model_text, make_postmr_report, make_ready_set
from .test_autorefine import make_refine, make_refine_run, make_mtz_dump as refine_dump
from .test_autosol import make_autosol, make_run as make_autosol_run, make_mtz_dump as autosol_dump
from .test_postmr import make_data_root, postmr_model_text
from .test_sequence_family_integration import model_text as sequence_family_model_text


REFERENCE = Path(__file__).parents[1] / "src/nasolve/data/sequence_references/w-metal-scaffold.json"
FORCED_W = Path(__file__).parents[1] / "MR_frames/5W6W/5W6W_noPO4.pdb"


class CampaignStageTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name).resolve()
        self.root = self.base / "campaign"
        self.root.mkdir()
        self.tools = self.base / "tools"
        self.tools.mkdir()
        self.frames = self.base / "frames" / "5W6W"
        self.frames.mkdir(parents=True)
        (self.frames / "C_G.pdb").write_text(model_text())
        (self.frames / "seq_base.txt").write_text("AC\n")
        self.phenix = PhenixInstallation(
            self.tools, None, "2.2.1", {"phenix.mtz.dump": make_mtz_dump(self.tools)},
            {"PATH": "/usr/bin:/bin"}, "fixture",
        )
        self.addCleanup(patch.stopall)
        patch("nasolve.campaign_stages.load_config", return_value=AppConfig()).start()
        patch("nasolve.campaign_stages.discover_phenix", return_value=self.phenix).start()
        patch("nasolve.autosol.os.cpu_count", return_value=8).start()
        # Stage workers may read configuration but never replace active workspace.
        patch("nasolve.config.save_config", side_effect=AssertionError("No config writes")).start()

    def plan(self, pair="D:T", *, config=True):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        if config:
            (dataset / "nasolve.txt").write_text(f"[automr]\npair = {pair}\n")
            plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        else:
            preset = self.base / "preset.toml"
            preset.write_text('schema_version = 1\nid = "test"\nversion = "1"\n'
                              f'[automr]\npair = "{pair}"\n')
            plan = plan_campaign(self.root, preset=preset, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        return plan

    def attempt(self, name):
        attempt = self.root / "NASolveCampaign" / "jobs" / name
        attempt.mkdir(parents=True)
        return attempt

    def stage(self, stage, run=None, **kwargs):
        return execute_stage(self.root, self.dataset, self.policy, stage,
                             self.attempt(stage), run, **kwargs)

    def set_run(self, run, *, anomalous=True):
        self.dataset = {"id": "dataset", "relative_path": "dataset"}
        self.policy = {"postmr": {"modified_pairs_only": False},
                       "autosol": {"policy": "when-anomalous", "on_unaccepted": "inspect"},
                       "autorefine": {"recipe": "AutoRefine/default", "cycles": 5}}
        report = json.loads((run / "report.json").read_text())
        report["postmr"]["status"] = "POSTMR_READY"
        report["postmr"]["anomalous"]["autosol_required"] = anomalous
        if not anomalous:
            report["postmr"]["anomalous"]["candidates"] = []
        (run / "report.json").write_text(json.dumps(report))

    def test_op3_explicit_dataset_request_survives_campaign_freezing(self):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        (dataset / "nasolve.txt").write_text("[automr]\npair = C:G\nallow_op3_sites = A:1\n")
        plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        self.assertEqual(self.dataset["effective_config"]["allow_op3_sites"], ["A:1"])
        result = self.stage("preflight")
        report = json.loads((self.root / result["run"] / "report.json").read_text())
        self.assertEqual(report["post_mr_plan"]["allow_op3_sites"], ["A:1"])
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")

    def test_full_model_scope_survives_campaign_preflight_freezing(self):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        (dataset / "nasolve.txt").write_text("[automr]\npair = C:G\nrestraint_scope = all\n")
        plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        self.assertEqual(self.dataset["effective_config"]["restraint_scope"], "all")
        result = self.stage("preflight")
        report = json.loads((self.root / result["run"] / "report.json").read_text())
        self.assertEqual(report["post_mr_plan"]["restraint_scope"], "all")
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")

    def test_forced_restraint_geometry_survives_campaign_preflight_freezing(self):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        (dataset / "nasolve.txt").write_text(
            "[automr]\nmode = standard\nframe = W\n"
            "pair = G:Z\nforce = G:C\n"
        )
        plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        self.assertEqual(self.dataset["status"], "DISCOVERED", self.dataset["diagnostic"])
        self.assertEqual(self.dataset["effective_config"]["pair"], "G:Z")
        self.assertEqual(self.dataset["effective_config"]["force"], "G:C")
        self.assertEqual(self.dataset["effective_config"]["force_pair"], ["G", "C"])

        result = self.stage("preflight")
        run = self.root / result["run"]
        report = json.loads((run / "report.json").read_text())
        self.assertEqual(report["post_mr_plan"]["standard_pair"]["requested"], "G:Z")
        self.assertEqual(
            report["post_mr_plan"]["restraint_geometry_override"],
            {
                "schema_version": 1,
                "source": "force",
                "requested": "G:C",
                "base_classes": ["G", "C"],
                "scope": "standard_pair",
                "changes_residue_identity": False,
            },
        )
        frozen = (run / "nasolve.input.txt").read_text()
        self.assertIn("pair = G:Z", frozen)
        self.assertIn("force = G:C", frozen)

    def test_sequence_reference_preflight_uses_frozen_campaign_copy(self):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        # This test exercises the sequence-family correspondence gate, so its
        # search scaffold must contain the complete reviewed 42-site W inventory.
        (self.frames / "C_G.pdb").write_text(sequence_family_model_text())
        custom = dataset / "family.json"
        shutil.copyfile(REFERENCE, custom)
        (dataset / "nasolve.txt").write_text(
            "[automr]\npair = C:G\nsequence_reference = family.json\n"
        )
        plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        frozen = self.dataset["inputs"]["sequence_reference"]
        self.assertEqual(
            (self.root / frozen["relative_path"]).read_bytes(),
            REFERENCE.read_bytes(),
        )

        # The campaign resource is authoritative after planning; execution must
        # not reopen the dataset-relative source or the installed reference.
        custom.unlink()
        result = self.stage("preflight")
        run = self.root / result["run"]
        report = json.loads((run / "report.json").read_text())

        self.assertEqual(result["status"], "READY_POST_MR_MUTATION")
        self.assertEqual(report["sequence_family_preflight"]["target_count"], 42)
        self.assertEqual(
            (run / "Model/sequence_reference.json").read_bytes(),
            REFERENCE.read_bytes(),
        )
        self.assertIn(
            "sequence_reference = family.json",
            (run / "nasolve.input.txt").read_text(),
        )
        self.assertTrue(
            any(path.endswith("/frozen/sequence_reference.json") for path in result["artifacts"])
        )
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")

    def test_sequence_thread_overlays_reach_frozen_family_target(self):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        (self.frames / "C_G.pdb").write_text(sequence_family_model_text())
        (dataset / "nasolve.txt").write_text("[automr]\npair = C:G\n")
        (self.root / "nasolve-campaign.toml").write_text(
            'schema_version = 1\n\n'
            '[sequence_threads.w-family]\n'
            'datasets = ["dataset"]\n'
            'sequence_reference = "w-metal-scaffold"\n\n'
            '[sequence_threads.w-family.sequences]\n'
            'B = "CCCCCCC"\n\n'
            '[sequence_threads.w-family.site_codes]\n'
            '"A:13" = "1AP"\n'
        )
        plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        self.assertEqual(
            self.dataset["effective_config"]["sequence_reference_source"], "thread"
        )

        result = self.stage("preflight")
        run = self.root / result["run"]
        report = json.loads((run / "report.json").read_text())
        target = json.loads((run / "Model/sequence_family_target.json").read_text())
        rows = {row["site"]: row for row in target["sites"]}

        self.assertEqual(report["post_mr_plan"]["sequence_thread"], {
            "id": "w-family",
            "sequences": {"B": "CCCCCCC"},
            "site_codes": {"A:13": "1AP"},
        })
        self.assertEqual(rows["B:3"]["residue_code"], "DC")
        self.assertEqual(rows["B:3"]["source"], "thread_sequence")
        self.assertEqual(rows["A:13"]["residue_code"], "1AP")
        self.assertEqual(rows["A:13"]["source"], "thread_site_chemistry")
        self.assertEqual(rows["B:4"]["residue_code"], "DG")
        self.assertEqual(rows["B:4"]["source"], "dataset_site_chemistry")
        overlays = report["post_mr_plan"]["sequence_family"]["overlays"]
        self.assertEqual(overlays["thread_sequences"], {"B": "CCCCCCC"})
        self.assertEqual(overlays["thread_site_codes"], {"A:13": "1AP"})
        self.assertEqual(report["sequence_family_preflight"]["target_count"], 42)
        facts = load_model_compatibility_facts(report, run)
        self.assertEqual(facts["dimensions"]["frame_identity"]["relation"], "SAME")
        self.assertEqual(facts["dimensions"]["site_set"]["relation"], "SAME")
        self.assertEqual(
            facts["dimensions"]["construct_family"]["recipient_reference"]["id"],
            "w-metal-scaffold",
        )
        self.assertIsNone(
            facts["dimensions"]["construct_family"]["candidate_declared_family"]
        )
        self.assertEqual(
            facts["dimensions"]["construct_family"]["relation"],
            "UNKNOWN",
        )
        self.assertEqual(
            facts["evidence"]["search_model_comparison"],
            report["search_model_comparison"],
        )
        self.assertIsNone(facts["semantics"]["donor_eligibility"])

    def test_forced_dataset_model_preflight_uses_only_frozen_provider_resources(self):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        shutil.copyfile(FORCED_W, dataset / "alternate.pdb")
        (dataset / "nasolve.txt").write_text(
            "[automr]\n"
            "pair = D:T\n"
            "model = alternate.pdb\n"
            "model_family = w-metal-scaffold\n"
        )
        (self.frames / "seq_base.txt").write_text("FRAME-CONTEXT\n")
        plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        provider = self.dataset["effective_config"]["model_provider"]
        self.assertEqual(provider["location"], "dataset")
        self.assertEqual(provider["construct_family"], "w-metal-scaffold")
        self.assertEqual(
            self.dataset["effective_config"]["model_family"],
            "w-metal-scaffold",
        )
        frozen_model = self.root / self.dataset["inputs"]["model"]["relative_path"]
        expected_model = frozen_model.read_bytes()

        (dataset / "alternate.pdb").unlink()
        shutil.rmtree(self.frames.parent)
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")

        result = self.stage("preflight")
        run = self.root / result["run"]
        report = json.loads((run / "report.json").read_text())
        self.assertEqual(result["status"], "READY_POST_MR_MUTATION")
        self.assertEqual(report["inputs"]["model_provider"], {
            "kind": "explicit-standard-model",
            "selection": "user-forced",
            "frame": "W",
            "location": "dataset",
            "selector": "alternate.pdb",
            "construct_family": "w-metal-scaffold",
        })
        self.assertEqual(report["inputs"]["model_selector"], "alternate.pdb")
        self.assertEqual((run / "Model/input_model.pdb").read_bytes(), expected_model)
        self.assertEqual((run / "Model/seq_base.txt").read_text(), "FRAME-CONTEXT\n")
        snapshot = (run / "nasolve.input.txt").read_text()
        self.assertIn("model = alternate.pdb", snapshot)
        self.assertIn("model_family = w-metal-scaffold", snapshot)
        facts = load_model_compatibility_facts(report, run)
        self.assertEqual(
            facts["candidate"]["provider"]["location"],
            "dataset",
        )
        self.assertEqual(facts["dimensions"]["frame_identity"]["relation"], "SAME")
        self.assertEqual(facts["dimensions"]["site_set"]["relation"], "UNKNOWN")
        self.assertEqual(
            facts["dimensions"]["construct_family"]["candidate_declared_family"],
            "w-metal-scaffold",
        )
        self.assertEqual(
            facts["dimensions"]["construct_family"]["relation"],
            "UNKNOWN",
        )
        self.assertEqual(
            facts["dimensions"]["terminal_phosphate_chemistry"]["recipient_sites"],
            ["D:1"],
        )
        self.assertTrue((run / "Model/model_compatibility_facts.json").is_file())

    def test_nonstandard_sequence_file_preflight_uses_only_frozen_campaign_resources(self):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        models = dataset / "models"
        models.mkdir()
        source_model = models / "search.pdb"
        source_model.write_text(model_text())
        source_sequence = dataset / "construct.fasta"
        source_sequence.write_text(">A\nAC\n")
        (dataset / "nasolve.txt").write_text(
            "[automr]\n"
            "mode = nonstandard\n"
            "model = models/search.pdb\n"
            "sequence_file = construct.fasta\n"
            "model_family = triangle-v1\n"
        )
        plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        expected_model = (
            self.root / self.dataset["inputs"]["model"]["relative_path"]
        ).read_bytes()
        expected_sequence = (
            self.root / self.dataset["inputs"]["sequence_source"]["relative_path"]
        ).read_bytes()

        # The content-addressed campaign resources are authoritative after plan.
        source_model.unlink()
        source_sequence.unlink()
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")

        with patch(
            "nasolve.automr.resolve_automr_input",
            side_effect=AssertionError("No source-folder/model rediscovery"),
        ):
            result = self.stage("preflight")

        run = self.root / result["run"]
        report = json.loads((run / "report.json").read_text())
        snapshot = (run / "nasolve.input.txt").read_text()

        self.assertEqual(result["status"], "READY_POST_MR_MUTATION")
        self.assertEqual(report["mode"], "nonstandard")
        self.assertIsNone(report["frame"])
        self.assertEqual(report["inputs"]["model_provider"], {
            "kind": "explicit-nonstandard-model",
            "selection": "user-forced",
            "location": "dataset",
            "selector": "models/search.pdb",
            "construct_family": "triangle-v1",
        })
        self.assertEqual(report["inputs"]["model_selector"], "models/search.pdb")
        self.assertEqual(report["post_mr_plan"]["sequences"], {"A": "AC"})
        self.assertIsNone(report["post_mr_plan"]["standard_pair"])
        self.assertEqual(report["post_mr_plan"]["allow_op3_sites"], [])
        self.assertEqual(report["post_mr_plan"]["phosphate_intent"]["source"], "none")
        self.assertEqual((run / "Model/input_model.pdb").read_bytes(), expected_model)
        frozen_sequence = Path(report["inputs"]["sequence_file"])
        self.assertTrue(frozen_sequence.is_file())
        self.assertEqual(frozen_sequence.read_bytes(), expected_sequence)
        self.assertIn("model = models/search.pdb", snapshot)
        self.assertIn("[sequences]\nA = AC", snapshot)
        self.assertNotIn("sequence_file", snapshot)
        self.assertTrue(
            any(path.endswith("/frozen/sequence_source.fasta") for path in result["artifacts"])
        )
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")

    def test_discovered_nonstandard_preflight_preserves_discovery_provenance(self):
        dataset = make_dataset(self.root / "dataset", include_model=False)
        source_model = dataset / "search.pdb"
        source_model.write_text(model_text())
        (dataset / "nasolve.txt").write_text(
            "[automr]\nmode = nonstandard\n\n"
            "[sequences]\nA = AC\n"
        )
        plan = plan_campaign(self.root, frames_directory=self.frames.parent)
        self.dataset = plan["datasets"][0]
        self.policy = plan["preset"]["policy"]
        expected_model = (
            self.root / self.dataset["inputs"]["model"]["relative_path"]
        ).read_bytes()

        source_model.unlink()
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")
        result = self.stage("preflight")

        run = self.root / result["run"]
        report = json.loads((run / "report.json").read_text())
        snapshot = (run / "nasolve.input.txt").read_text()

        self.assertEqual(report["inputs"]["model_provider"], {
            "kind": "discovered-nonstandard-model",
            "selection": "single-pdb-discovery",
            "location": "dataset",
            "selector": "search.pdb",
        })
        self.assertIsNone(report["inputs"]["model_selector"])
        self.assertIsNone(report["inputs"]["sequence_file"])
        self.assertEqual((run / "Model/input_model.pdb").read_bytes(), expected_model)
        self.assertIn("model = search.pdb", snapshot)
        self.assertIn("[sequences]\nA = AC", snapshot)

    def test_preflight_uses_frozen_catalogue_and_does_not_generate_dataset_config(self):
        self.plan(config=False)
        shutil.rmtree(self.frames.parent)
        allocated = []

        def record_allocation(run):
            self.assertTrue(run.is_dir())
            self.assertFalse((run / "Model").exists())
            allocated.append(run)

        with patch("nasolve.automr.resolve_automr_input", side_effect=AssertionError("No rediscovery")):
            result = self.stage("preflight", on_run_allocated=record_allocation)
        self.assertEqual(result["status"], "READY_POST_MR_MUTATION")
        run = self.root / result["run"]
        self.assertEqual(allocated, [run])
        self.assertFalse((self.root / "dataset" / "nasolve.txt").exists())
        report = json.loads((run / "report.json").read_text())
        self.assertFalse(report["configuration"]["generated"])
        self.assertEqual(report["post_mr_plan"]["standard_pair"]["ligand_codes"], ["1AP", "DT"])
        self.assertFalse(report["post_mr_plan"]["standard_pair"]["exact_model_match"])
        self.assertEqual((run / "Model" / "seq_base.txt").read_text(), "AC\n")
        self.assertEqual((run / "Model" / "input_model.pdb").read_text(), model_text())
        self.assertEqual(result["tool_versions"], {"phenix": "2.2.1"})
        self.assertIn(result["run_report_snapshot"], result["artifacts"])
        self.assertNotIn(str(run / "report.json"), result["artifacts"])
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")

    def test_exact_pair_selection_and_original_model_name_survive_relocation(self):
        (self.frames / "D_T.pdb").write_text(model_text() + "REMARK frozen exact\n")
        self.plan()
        old = self.root
        self.root = self.base / "relocated"
        shutil.copytree(old, self.root)
        shutil.rmtree(old)
        shutil.rmtree(self.frames.parent)
        result = self.stage("preflight")
        report = json.loads((self.root / result["run"] / "report.json").read_text())
        self.assertEqual(result["status"], "READY")
        self.assertTrue(report["post_mr_plan"]["standard_pair"]["exact_model_match"])
        self.assertTrue(report["inputs"]["model"].endswith("D_T.pdb"))
        self.assertIn("REMARK frozen exact", (self.root / result["run"] / "Model/input_model.pdb").read_text())
        self.assertEqual(campaign_status(self.root)["integrity"], "OK")

    def test_damaged_frozen_model_stops_before_run_allocation(self):
        self.plan()
        (self.root / self.dataset["inputs"]["model"]["relative_path"]).write_bytes(b"wrong")
        with self.assertRaisesRegex(CampaignStageError, "checksum"):
            self.stage("preflight")
        self.assertFalse((self.root / "dataset" / "AutoMR").exists())

    def test_preflight_rejects_linked_run_parent_before_allocating_outside_campaign(self):
        self.plan()
        outside = self.base / "unrelated-runs"
        outside.mkdir()
        (self.root / "dataset" / "AutoMR").symlink_to(outside, target_is_directory=True)
        allocated = []
        with self.assertRaisesRegex(CampaignError, "symbolic link"):
            self.stage("preflight", on_run_allocated=allocated.append)
        self.assertEqual(allocated, [])
        self.assertEqual(list(outside.iterdir()), [])

    def test_symmetry_gate_still_runs_and_stops_before_allocation(self):
        self.plan()
        self.phenix.executables["phenix.mtz.dump"] = make_mtz_dump(self.tools, "P 21 21 21")
        with self.assertRaisesRegex(AutoMRInputError, "space|symmetry|disagree"):
            self.stage("preflight")
        self.assertFalse((self.root / "dataset" / "AutoMR").exists())

    def test_allocation_callback_failure_leaves_identified_run_and_no_outputs(self):
        self.plan()
        allocated = []

        def interrupted(run):
            allocated.append(run)
            raise RuntimeError("journal interruption")

        with self.assertRaisesRegex(RuntimeError, "journal interruption"):
            self.stage("preflight", on_run_allocated=interrupted)
        self.assertEqual(len(allocated), 1)
        self.assertEqual(list(allocated[0].iterdir()), [])

    def test_phaser_receipts_immutable_snapshot_and_preserves_scientific_review(self):
        self.plan()
        preflight = self.stage("preflight")
        old_snapshot = (self.root / preflight["run_report_snapshot"]).read_bytes()
        self.phenix.executables["phenix.phaser"] = make_phaser(self.tools, tfz=7.5)
        run = self.root / preflight["run"]
        result = self.stage("phaser", run)
        self.assertEqual(result["status"], "MR_REVIEW")
        self.assertEqual(result["tfz"], 7.5)
        self.assertIn("dataset/AutoMR/run_001/Phaser/mr_solution.mtz", result["artifacts"])
        self.assertEqual((self.root / preflight["run_report_snapshot"]).read_bytes(), old_snapshot)
        with patch("nasolve.campaign_stages.prepare_postmr") as postmr:
            with self.assertRaisesRegex(CampaignStageError, "MR_SUCCESS"):
                self.stage("postmr", run)
            postmr.assert_not_called()

    def test_phaser_refuses_to_overwrite_an_existing_stage(self):
        self.plan()
        preflight = self.stage("preflight")
        self.phenix.executables["phenix.phaser"] = make_phaser(self.tools)
        run = self.root / preflight["run"]
        self.stage("phaser", run)
        with self.assertRaises(PhaserExecutionError):
            execute_stage(self.root, self.dataset, self.policy, "phaser",
                          self.attempt("phaser-again"), run)

    def test_autosol_skip_needs_explicit_consistent_eligibility_and_no_runtime(self):
        run = make_autosol_run(self.root, (1, 2, 3))
        self.set_run(run, anomalous=False)
        with patch("nasolve.campaign_stages.discover_phenix", side_effect=AssertionError("No Phenix needed")):
            result = self.stage("autosol", run)
        self.assertEqual(result["status"], "SKIPPED")
        self.assertIn(result["run_report_snapshot"], result["artifacts"])
        self.assertEqual((self.root / result["run_report_snapshot"]).read_bytes(),
                         (run / "report.json").read_bytes())
        self.assertFalse((run / "AutoSol").exists())
        report = json.loads((run / "report.json").read_text())
        report["postmr"]["anomalous"]["autosol_required"] = True
        (run / "report.json").write_text(json.dumps(report))
        with self.assertRaisesRegex(CampaignStageError, "eligibility"):
            execute_stage(self.root, self.dataset, self.policy, "autosol",
                          self.attempt("bad-eligibility"), run)

    def test_explicit_disabled_autosol_preserves_candidates_and_needs_no_runtime(self):
        run = make_refine_run(self.root, autosol=False)
        self.set_run(run)
        self.policy.update(schema_version=2, autosol={"policy": "disabled", "reason": "Synthetic donor test"})
        before = json.loads((run / "report.json").read_text())["postmr"]["anomalous"]
        observations = (self.root / "dataset/staraniso.mtz").read_bytes()
        with patch("nasolve.campaign_stages.discover_phenix", side_effect=AssertionError("No runtime")), \
                patch("nasolve.campaign_stages.execute_autosol", side_effect=AssertionError("AutoSol is disabled")):
            result = self.stage("autosol", run)
        self.assertEqual(result["status"], "SKIPPED")
        self.assertIn("Synthetic donor test", result["message"])
        self.assertTrue(result["nucleotide_candidates_present"])
        report = json.loads((run / "report.json").read_text())
        self.assertEqual(report["postmr"]["anomalous"], before)
        self.assertEqual(report["autosol"]["reason"], "Synthetic donor test")
        self.assertFalse(report["autosol"]["use_for_refinement"])
        self.assertEqual((self.root / "dataset/staraniso.mtz").read_bytes(), observations)
        self.assertFalse((run / "AutoSol").exists())

    def test_disabled_campaign_refinement_has_no_phase_inputs_or_checkpoint(self):
        run = make_refine_run(self.root, autosol=False)
        self.set_run(run)
        self.policy.update(schema_version=2, autosol={"policy": "disabled", "reason": "Synthetic donor test"})
        self.stage("autosol", run)
        self.phenix.executables.update({"phenix.refine": make_refine(self.tools),
                                      "phenix.mtz.dump": refine_dump(self.tools)})
        result = self.stage("autorefine", run)
        self.assertEqual(result["status"], "AUTOREFINE_READY")
        refinement = json.loads((run / "AutoRefine/round_001/report.json").read_text())
        self.assertFalse(refinement["refinement"]["use_experimental_phases"])
        self.assertIsNone(refinement["inputs"].get("phase_file"))
        registry = json.loads((run / "AutoRefine/checkpoints.json").read_text())
        self.assertTrue(all(item.get("phases") is None for item in registry["checkpoints"]))

    def test_disabled_autosol_refuses_existing_accepted_phase_execution(self):
        run = make_refine_run(self.root)
        self.set_run(run)
        self.policy.update(schema_version=2, autosol={"policy": "disabled", "reason": "Synthetic donor test"})
        before = (run / "report.json").read_bytes()
        phases = (run / "AutoSol/overall_best_refine_data.mtz").read_bytes()
        with self.assertRaisesRegex(CampaignStageError, "existing AutoSol"):
            self.stage("autosol", run)
        with self.assertRaisesRegex(CampaignStageError, "frozen AutoSol skip"):
            self.stage("autorefine", run)
        self.assertEqual((run / "report.json").read_bytes(), before)
        self.assertEqual((run / "AutoSol/overall_best_refine_data.mtz").read_bytes(), phases)

    def test_postmr_keeps_existing_curated_dictionary_and_readyset_outputs_in_receipt(self):
        source = self.base / "source.pdb"
        source.write_text(postmr_model_text())
        run = self.root / "dataset" / "AutoMR" / "run_001"
        make_postmr_report(run, source)
        self.dataset = {"id": "dataset", "relative_path": "dataset"}
        self.policy = load_preset().to_dict()
        self.phenix.executables["phenix.ready_set"] = make_ready_set(
            self.tools, generated_components=("DE",),
        )

        def builder(model, pairs, output):
            output.write_text("geometry_restraints.edits {}\n")

        stage_engine = partial(prepare_postmr, data_root=make_data_root(self.base),
                               narestraints_builder=builder)
        with patch("nasolve.campaign_stages.prepare_postmr", side_effect=stage_engine) as postmr, \
                patch("nasolve.campaign_stages.discover_coot", side_effect=CootDiscoveryError("unused")):
            result = self.stage("postmr", run)
        self.assertIs(postmr.call_args.kwargs["phenix_installation"], self.phenix)
        self.assertEqual(result["status"], "POSTMR_READY")
        for suffix in ("Model/readyset_model.pdb", "Restraints/DE.cif",
                       "Restraints/curated_ligands.cif", "ReadySet/prepared_model.ligands.cif"):
            self.assertTrue(any(path.endswith(suffix) for path in result["artifacts"]), suffix)

    def test_autosol_review_cannot_silently_drop_phases_and_refine(self):
        run = make_autosol_run(self.root, (1, 2, 3))
        self.set_run(run)
        self.phenix.executables.update({"phenix.autosol": make_autosol(self.tools, (6, 2, 3)),
                                      "phenix.mtz.dump": autosol_dump(self.tools)})
        result = self.stage("autosol", run)
        self.assertEqual(result["status"], "AUTOSOL_REVIEW", result["message"])
        self.assertIsNotNone(result["matched_distance"])
        with patch("nasolve.campaign_stages.execute_autorefine") as refine:
            with self.assertRaisesRegex(CampaignStageError, "AUTOSOL_READY"):
                self.stage("autorefine", run)
            refine.assert_not_called()

    def test_accepted_autosol_receipts_phase_and_heavy_atom_files(self):
        run = make_autosol_run(self.root, (1, 2, 3))
        self.set_run(run)
        self.phenix.executables.update({"phenix.autosol": make_autosol(self.tools, (1, 2, 3)),
                                      "phenix.mtz.dump": autosol_dump(self.tools)})
        result = self.stage("autosol", run)
        self.assertEqual(result["status"], "AUTOSOL_READY", result["message"])
        for name in ("overall_best_ha_pdb.pdb", "overall_best_refine_data.mtz"):
            self.assertTrue(any(path.endswith(name) for path in result["artifacts"]))

    def test_autosol_preflight_warning_without_console_log_retains_inspection_reason(self):
        from nasolve.autosol import AutoSolPreparationError
        run = make_autosol_run(self.root, (1, 2, 3))
        self.set_run(run)
        self.phenix.executables.update({"phenix.autosol": make_autosol(self.tools, (1, 2, 3)),
                                      "phenix.mtz.dump": autosol_dump(self.tools)})
        with patch("nasolve.autosol.read_wavelength", side_effect=AutoSolPreparationError("Missing wavelength")):
            result = self.stage("autosol", run)
        self.assertEqual(result["status"], "AUTOSOL_WARNING")
        self.assertIn("Missing wavelength", result["message"])
        self.assertIn("inspection", result["message"])
        self.assertFalse((run / "AutoSol/autosol.console.log").exists())
        self.assertTrue(result["run_report_snapshot"])

    def test_refinement_uses_postmr_parent_and_preserves_review_checkpoint(self):
        run = make_refine_run(self.root)
        self.set_run(run)
        self.phenix.executables.update({"phenix.refine": make_refine(self.tools, final_work=0.24, final_free=0.22),
                                      "phenix.mtz.dump": refine_dump(self.tools)})
        result = self.stage("autorefine", run)
        self.assertEqual(result["status"], "AUTOREFINE_REVIEW")
        self.assertEqual(result["checkpoint"], "refine-001")
        self.assertFalse(result["selected_as_current"])
        registry = json.loads((run / "AutoRefine/checkpoints.json").read_text())
        self.assertEqual(registry["current"], "postmr")
        self.assertTrue(any(path.endswith("checkpoints.json") for path in result["artifacts"]))

    def test_campaign_refine_doctor_receipts_new_trials_and_preserves_current(self):
        run = make_refine_run(self.root)
        self.set_run(run)
        self.phenix.executables.update({
            "phenix.refine": make_refine(self.tools, final_work=0.24, final_free=0.22),
            "phenix.mtz.dump": refine_dump(self.tools),
        })
        review = self.stage("autorefine", run)
        self.assertEqual(review["status"], "AUTOREFINE_REVIEW")
        self.assertFalse(review["selected_as_current"])

        def doctor_engine(
            doctor_run, refine_executable, mtz_dump_executable, *,
            phenix_version, environment, from_checkpoint, macro_cycles, max_trials,
        ):
            self.assertEqual(doctor_run, run)
            self.assertEqual(from_checkpoint, "refine-001")
            self.assertEqual((macro_cycles, max_trials), (3, 5))
            doctor = run / "RefineDoctor" / "doctor_001"
            doctor.mkdir(parents=True)
            report_path = doctor / "report.json"
            report_path.write_text('{"status":"REFINE_DOCTOR_RECOMMEND"}\n')
            audit_log = doctor / "free_r_audit.log"
            audit_log.write_text("valid\n")
            round_two = run / "AutoRefine" / "round_002"
            round_two.mkdir()
            (round_two / "doctor_trial.dat").write_text("trial\n")
            # A real AutoRefineResult supplies both checkpoint_id and report_path.
            # Deliberately differ from the source anomalous/phase refinement so
            # the audit must read the presented trial, not the source checkpoint.
            trial_report_path = round_two / "report.json"
            trial_report_path.write_text(json.dumps({
                "status": "AUTOREFINE_READY", "checkpoint": "refine-002",
                "refinement": {"anomalous": False, "use_experimental_phases": False},
                "inputs": {"observation_labels": ["IMEAN", "SIGIMEAN"]},
            }))
            report = json.loads((run / "report.json").read_text())
            report["refine_doctor"] = {
                "status": "REFINE_DOCTOR_RECOMMEND",
                "source_checkpoint": "refine-001",
                "recommended_checkpoint": "refine-002",
            }
            (run / "report.json").write_text(json.dumps(report))
            return SimpleNamespace(
                status="REFINE_DOCTOR_RECOMMEND",
                message="A bounded refinement branch is recommended for inspection",
                exit_code=0,
                run_directory=run,
                doctor_directory=doctor,
                source_checkpoint="refine-001",
                current_checkpoint_preserved=True,
                recommended_checkpoint="refine-002",
                recommendation="Inspect refine-002 before selecting it",
                audit=SimpleNamespace(log_path=audit_log),
                trials=(SimpleNamespace(
                    round_directory=round_two,
                    checkpoint_id="refine-002",
                    report_path=trial_report_path,
                ),),
                report_path=report_path,
            )

        with patch(
            "nasolve.campaign_stages.execute_refine_doctor",
            side_effect=doctor_engine,
        ):
            result = self.stage("refine-doctor", run)

        self.assertEqual(result["status"], "REFINE_DOCTOR_RECOMMEND")
        self.assertEqual(result["source_checkpoint"], "refine-001")
        self.assertEqual(result["recommended_checkpoint"], "refine-002")
        self.assertEqual(result["checkpoint"], "refine-002")
        self.assertTrue(result["current_checkpoint_preserved"])
        self.assertIn("Inspect refine-002", result["message"])
        audit = result["iodine_anomalous_audit"]
        self.assertEqual(audit["checkpoint"], "refine-002")
        self.assertFalse(audit["anomalous_refinement"])
        self.assertFalse(audit["experimental_phases_used"])
        self.assertEqual(audit["observation_labels"], ["IMEAN", "SIGIMEAN"])
        self.assertTrue(audit["iodine_candidates"])
        self.assertTrue(any("did not use anomalous" in warning
                            for warning in result["scientific_warnings"]))
        self.assertTrue(any(path.endswith("AutoRefine/round_002/report.json")
                            for path in result["artifacts"]))
        self.assertTrue(
            any(path.endswith("RefineDoctor/doctor_001/report.json") for path in result["artifacts"])
        )
        self.assertTrue(
            any(path.endswith("AutoRefine/round_002/doctor_trial.dat") for path in result["artifacts"])
        )
        self.assertTrue(
            any(path.endswith("refine-doctor-checkpoints.json") for path in result["artifacts"])
        )
        self.assertEqual(
            (self.root / result["run_report_snapshot"]).read_bytes(),
            (run / "report.json").read_bytes(),
        )
        registry = json.loads((run / "AutoRefine/checkpoints.json").read_text())
        self.assertEqual(registry["current"], "postmr")

    def test_mean_refinement_returns_numerical_success_without_visual_approval(self):
        run = make_refine_run(self.root, autosol=False)
        self.set_run(run, anomalous=False)
        self.phenix.executables.update({"phenix.refine": make_refine(self.tools),
                                      "phenix.mtz.dump": refine_dump(self.tools, anomalous=False)})
        result = self.stage("autorefine", run)
        self.assertEqual(result["status"], "AUTOREFINE_READY")
        self.assertTrue(result["selected_as_current"])
        report = json.loads((run / "AutoRefine/round_001/report.json").read_text())
        self.assertEqual(report["parent_checkpoint"], "postmr")
        self.assertTrue(report["acceptance"]["visual_inspection_required"])

    def test_foreign_refinement_and_run_paths_are_not_adopted(self):
        run = make_refine_run(self.root, autosol=False)
        self.set_run(run, anomalous=False)
        (run / "AutoRefine").mkdir()
        with self.assertRaisesRegex(CampaignStageError, "existing AutoRefine"):
            self.stage("autorefine", run)
        with self.assertRaises(CampaignError):
            execute_stage(self.root, self.dataset, self.policy, "postmr",
                          self.attempt("foreign"), self.base / "foreign" / "run_001")

    def test_ready_autosol_without_explicit_phase_acceptance_is_an_inspection_stop(self):
        run = make_refine_run(self.root)
        self.set_run(run)
        report = json.loads((run / "report.json").read_text())
        report["autosol"]["use_for_refinement"] = False
        (run / "report.json").write_text(json.dumps(report))
        with patch("nasolve.campaign_stages.execute_autorefine") as refine:
            with self.assertRaisesRegex(CampaignStageError, "AUTOSOL_READY"):
                self.stage("autorefine", run)
            refine.assert_not_called()


# Reuse the ordinary-publication fixture: actual caller, publisher and artifact
# collector, with controlled construction/execution and native-proof seams.


@pytest.mark.parametrize("choice", ["verified_parent_runtime", "readyset_checked_model"])
@pytest.mark.parametrize("mode", ["guarded", "full-auto"])
@pytest.mark.parametrize("automatic", [None, False, True])
def test_campaign_checked_postmr_keeps_exact_review_and_real_receipt(tmp_path, monkeypatch, choice, mode, automatic):
    from tests.test_postmr_runtime import checked_case
    from nasolve.checkpoints import read_registry, inherited_paths
    run, ready, sdk, exact, calls, reads = checked_case(tmp_path, monkeypatch, choice)
    policy = load_preset().to_dict()
    policy.update(schema_version=2, workflow={"mode": mode})
    policy["postmr"]["checked_preparation"] = True
    if automatic is not None:
        policy["postmr"]["automatic_plane_support"] = automatic
    attempt = tmp_path / "NASolveCampaign/jobs/postmr"
    attempt.mkdir(parents=True)
    with patch("nasolve.campaign_stages.load_config", return_value=AppConfig()), \
            patch("nasolve.campaign_stages.discover_phenix", return_value=sdk), \
            patch("nasolve.campaign_stages.discover_coot", side_effect=CootDiscoveryError("unused")), \
            patch("nasolve.postmr._prepare_postmr", side_effect=AssertionError("No legacy second preparation")):
        result = execute_stage(tmp_path, {"id": "dataset", "relative_path": "dataset"}, policy, "postmr", attempt, run)
    assert result["status"] == "POSTMR_READY"
    assert result["readyset_status"] == ("FAILED" if choice == "verified_parent_runtime" else "COMPLETED")
    assert result["preparation_mode"] == "checked"
    assert calls[0][0] == "construct" and calls[1][0] == "execute" and len(calls) == 2
    assert calls[0][1].get("automatic_plane_support", False) is bool(automatic)
    assert reads == [1]  # Publication replays the proof once, no collector replay.
    assert (run / "PostMR/report.json").relative_to(tmp_path).as_posix() in result["artifacts"]
    assert (run / "PostMR/DictionaryEngine/request/attempts/attempt-0001/result.json").relative_to(tmp_path).as_posix() in result["artifacts"]
    _, registry = read_registry(run)
    root = registry["checkpoints"][0]
    assert root["status"] == "REVIEW" and registry["current"] == "postmr"
    assert inherited_paths(root, run)["restraints"] == exact["runtime"]["phils"] + exact["runtime"]["dictionaries"]


def test_campaign_unqualified_checked_postmr_preserves_attempt_without_legacy_retry(tmp_path, monkeypatch):
    from tests.test_postmr_runtime import checked_case
    from nasolve.postmr import PostMRPreparationError
    run, ready, sdk, exact, calls, reads = checked_case(tmp_path, monkeypatch)
    exact["runtime"] = None
    before = (run / "report.json").read_bytes()
    policy = load_preset().to_dict(); policy["schema_version"] = 2
    policy["postmr"]["checked_preparation"] = True
    attempt = tmp_path / "NASolveCampaign/jobs/postmr"; attempt.mkdir(parents=True)
    with patch("nasolve.campaign_stages.load_config", return_value=AppConfig()), \
            patch("nasolve.campaign_stages.discover_phenix", return_value=sdk), \
            patch("nasolve.campaign_stages.discover_coot", side_effect=CootDiscoveryError("unused")), \
            patch("nasolve.postmr._prepare_postmr", side_effect=AssertionError("No unchecked retry")):
        with pytest.raises(PostMRPreparationError, match="no independently checked"):
            execute_stage(tmp_path, {"id": "dataset", "relative_path": "dataset"}, policy, "postmr", attempt, run)
    assert (run / "report.json").read_bytes() == before
    assert (run / "PostMR/DictionaryEngine/request/attempts/attempt-0001/result.json").is_file()
    assert not (run / "PostMR/report.json").exists()
    assert len(calls) == 2 and reads == [1]


@pytest.mark.parametrize("defect", ["schema", "type", "unknown", "plane_schema", "plane_type", "plane_unchecked", "plane_missing_checked"])
def test_campaign_rejects_invalid_preparation_choice_before_discovery(tmp_path, monkeypatch, defect):
    from tests.test_cif_postmr_publication import setup
    run, _, _ = setup(tmp_path, monkeypatch)
    policy = load_preset().to_dict(); policy["schema_version"] = 2
    policy["postmr"]["checked_preparation"] = True
    if defect == "schema": policy["schema_version"] = 1
    if defect == "type": policy["postmr"]["checked_preparation"] = "true"
    if defect == "unknown": policy["postmr"]["retry_in_place"] = True
    if defect.startswith("plane_"):
        policy["postmr"]["automatic_plane_support"] = True
    if defect == "plane_schema": policy["schema_version"] = 1
    if defect == "plane_type": policy["postmr"]["automatic_plane_support"] = 1
    if defect == "plane_unchecked": policy["postmr"]["checked_preparation"] = False
    if defect == "plane_missing_checked": del policy["postmr"]["checked_preparation"]
    attempt = tmp_path / "NASolveCampaign/jobs/postmr"; attempt.mkdir(parents=True)
    with patch("nasolve.campaign_stages.discover_phenix", side_effect=AssertionError("Invalid intent must not reach tools")):
        with pytest.raises(CampaignStageError):
            execute_stage(tmp_path, {"id": "dataset", "relative_path": "dataset"}, policy, "postmr", attempt, run)


@pytest.mark.parametrize("automatic", [False, True])
def test_campaign_checked_publication_interrupt_keeps_exact_attempt_for_existing_recovery(tmp_path, monkeypatch, automatic):
    from tests.test_postmr_runtime import checked_case
    from tests.test_cif_postmr_publication import snapshot
    from nasolve.cif_postmr_publication import publish_checked_preparation
    from nasolve.postmr import PostMRPreparationError
    run, ready, sdk, exact, calls, reads = checked_case(tmp_path, monkeypatch)
    policy = load_preset().to_dict(); policy["schema_version"] = 2
    policy["postmr"]["checked_preparation"] = True
    policy["postmr"]["automatic_plane_support"] = automatic
    attempt = tmp_path / "NASolveCampaign/jobs/postmr"; attempt.mkdir(parents=True)
    before = (run / "report.json").read_bytes()
    with patch("nasolve.campaign_stages.load_config", return_value=AppConfig()), \
            patch("nasolve.campaign_stages.discover_phenix", return_value=sdk), \
            patch("nasolve.campaign_stages.discover_coot", side_effect=CootDiscoveryError("unused")), \
            patch("nasolve.cif_postmr_publication._publish_run_report", side_effect=OSError("interrupted save")):
        with pytest.raises(PostMRPreparationError, match="interrupted save"):
            execute_stage(tmp_path, {"id": "dataset", "relative_path": "dataset"}, policy, "postmr", attempt, run)
    assert (run / "report.json").read_bytes() == before
    sealed = snapshot(run / "PostMR")
    assert "report.json" in sealed
    with patch("subprocess.Popen", side_effect=AssertionError("Recovery cannot rerun preparation")):
        publish_checked_preparation(run, attempt_number=1)
    assert snapshot(run / "PostMR") == sealed
    assert len(calls) == 2
    assert calls[0][1].get("automatic_plane_support", False) is automatic
    assert not (attempt / "run-report.json").exists()  # No completed campaign receipt.



def test_campaign_records_preparation_notes_without_replaying_or_changing_gate(tmp_path, monkeypatch):
    from tests.test_postmr_runtime import checked_case
    run, ready, sdk, exact, calls, reads = checked_case(tmp_path, monkeypatch)
    exact['result']['plane_generation'] = dict(components={'PDU': dict(
        status='KNOWN_GENERATION_FAILURE', missing_centres=['C5'], proof=dict(failure_kind='TIMED_OUT'))})
    policy = load_preset().to_dict(); policy['schema_version'] = 2
    policy['postmr'].update(checked_preparation=True, automatic_plane_support=True)
    attempt = tmp_path/'NASolveCampaign/jobs/postmr'; attempt.mkdir(parents=True)
    with patch('nasolve.campaign_stages.load_config', return_value=AppConfig()), patch('nasolve.campaign_stages.discover_phenix', return_value=sdk), patch('nasolve.campaign_stages.discover_coot', side_effect=CootDiscoveryError('absent')):
        result = execute_stage(tmp_path, {'id':'dataset', 'relative_path':'dataset'}, policy, 'postmr', attempt, run)
    notes = '\n'.join(result['preparation_notes'])
    assert 'optional plane generation timed out' in notes
    assert 'does not establish final plane adoption' in notes
    assert result['status'] == 'POSTMR_READY' and result['readyset_status'] == 'FAILED'
    assert reads == [1] and len(calls) == 2
