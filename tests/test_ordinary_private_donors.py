"""Ordinary campaign replay with deterministic workers and a real checkpoint registry."""
import json
import os
import shutil
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from nasolve import cli
from nasolve.campaign_execution import execute_campaign, execution_status, retry_dataset
from nasolve.checkpoints import append_checkpoint, initialize_registry, resolve_checkpoint
from . import test_campaign_execution as campaign
from .test_checkpoints import make_checkpoint_run


class OrdinaryPrivateDonorsTests(unittest.TestCase):
    setUp = campaign.CampaignExecutionTests.setUp
    stage = campaign.CampaignExecutionTests.stage
    run_job = campaign.CampaignExecutionTests.run_job

    def prepare_checkpoint(self):
        source = make_checkpoint_run(self.base / "fixture")
        ordinary = self.stage

        def stage(root, dataset, policy, name, attempt, run, **kwargs):
            result = ordinary(root, dataset, policy, name, attempt, run, **kwargs)
            if name in {"autorefine", "phaser"} and run is not None:
                report = json.loads((source / "report.json").read_text().replace(
                    str(source.parent.parent), str(run.parent.parent)))
                if name == "autorefine":
                    shutil.copytree(source / "PostMR", run / "PostMR")
                    shutil.copyfile(source.parent.parent / "staraniso.mtz", run / "observations.mtz")
                    report["inputs"]["reflections"] = str(run / "observations.mtz")
                (run / "report.json").write_text(json.dumps(report))
                (attempt / "run-report.json").write_bytes((run / "report.json").read_bytes())
                if name == "autorefine":
                    _, registry = initialize_registry(run)
                    parent = resolve_checkpoint(registry, "postmr")
                    child = {**parent, "id": "refine-001", "parent": "postmr",
                             "kind": "refinement", "status": "SUCCESS", "recipe": "fixture"}
                    append_checkpoint(run, registry, child, select=True)
                    snapshot = attempt / "checkpoints.json"
                    shutil.copyfile(run / "AutoRefine/checkpoints.json", snapshot)
                    result["artifacts"].extend([
                        snapshot.relative_to(root).as_posix(),
                        (run / "PostMR/Model/readyset_model.pdb").relative_to(root).as_posix(),
                    ])
            return result

        patch("nasolve.campaign_worker.execute_stage", side_effect=stage).start()
        self.outcomes["B", "phaser"] = "MR_FAILED"

    def invoke(self, *options):
        buf = StringIO()
        with redirect_stdout(buf):
            code = cli.main(["campaign", "run", str(self.root), "--json", "--no-activate", *options])
        self.assertEqual(code, 3)
        return json.loads(buf.getvalue())

    def test_completed_batch_uses_selected_current_artifacts(self):
        self.prepare_checkpoint()
        report = self.invoke()["private_donors"]
        self.assertEqual(report["status"], "COMPLETE")
        donor, = report["candidates"]
        self.assertEqual(donor["dataset"], "A")
        self.assertTrue(donor["inspection_required"])
        self.assertEqual(donor["source"]["lineage"], ["postmr", "refine-001"])
        self.assertEqual(donor["model"]["anchor"], "campaign")
        self.assertTrue((self.root / donor["model"]["relative_path"]).is_file())
        recipient, = report["recipients"]
        self.assertEqual(recipient["dataset"], "B")
        self.assertEqual(recipient["comparisons"][0]["dimensions"]["residue_identity"]["relation"], "UNKNOWN")
        self.assertIsNone(report["donor_eligibility"])
        self.assertEqual(execution_status(self.root)["private_donors"], report)
        self.assertFalse(report["rescue_authorized"])
        self.calls.clear()
        self.assertEqual(self.invoke()["private_donors"], report)
        self.assertFalse(self.calls)
        (self.root / donor["model"]["relative_path"]).write_text("changed")
        checked = execution_status(self.root)["private_donors"]
        self.assertFalse(checked["candidates"])
        self.assertEqual(checked["unavailable"][0]["dataset"], "A")

    def test_privacy_and_incomplete_batches_do_not_describe(self):
        self.prepare_checkpoint()
        self.assertEqual(execute_campaign(self.root, datasets=("A",))["private_donors"]["status"], "PENDING_BATCH")
        with patch("nasolve.campaign_private_donors.describe_checkpoint_candidate", side_effect=AssertionError):
            self.assertEqual(self.invoke("--no-private-donors")["private_donors"]["status"], "DISABLED")
            self.assertEqual(self.invoke()["private_donors"]["status"], "DISABLED")
            self.assertEqual(execution_status(self.root)["private_donors"]["status"], "DISABLED")
        self.assertEqual(len(self.invoke("--private-donors")["private_donors"]["candidates"]), 1)
        paused = retry_dataset(self.root, "B")
        self.assertEqual(paused["private_donors"]["status"], "PENDING_BATCH")
        repeated = self.invoke()["private_donors"]
        retry, = repeated["recipients"]
        self.assertEqual(retry["evidence"]["attempt"], 2)
        self.assertEqual(retry["evidence"]["earlier_attempt_numbers"], [1])
        self.assertEqual(retry["comparisons"][0]["prior_donor_use"], "UNASSESSED")

    def test_no_solved_members(self):
        self.outcomes.update({(d, "phaser"): "MR_FAILED" for d in ("A", "B")})
        report = self.invoke()["private_donors"]
        self.assertFalse(report["candidates"])
        self.assertEqual(report["status"], "COMPLETE")

    def test_personal_privacy_wins_over_explicit_campaign_enable_for_run_and_status(self):
        self.prepare_checkpoint()
        with patch.dict(os.environ, {"NASOLVE_CONFIG_FILE": str(self.base / "user.json")}):
            self.assertEqual(cli.main(["configure", "private-donors", "off"]), 0)
            with patch("nasolve.campaign_private_donors._latest_writer", side_effect=AssertionError("donor lookup")):
                self.assertEqual(self.invoke("--private-donors")["private_donors"]["status"], "DISABLED")
                self.assertEqual(execution_status(self.root)["private_donors"]["status"], "DISABLED")
            self.assertEqual(cli.main(["configure", "private-donors", "on"]), 0)
            self.assertEqual(len(execution_status(self.root)["private_donors"]["candidates"]), 1)
            self.invoke("--no-private-donors")
            self.assertEqual(cli.main(["configure", "private-donors", "on"]), 0)
            self.assertEqual(execution_status(self.root)["private_donors"]["status"], "DISABLED")

    def test_unreadable_personal_choice_keeps_private_lookup_closed(self):
        self.prepare_checkpoint()
        self.invoke()
        path = self.base / "user.json"
        path.write_text('{"private_donors": "off"}')
        with patch.dict(os.environ, {"NASOLVE_CONFIG_FILE": str(path)}), patch(
                "nasolve.campaign_private_donors._latest_writer", side_effect=AssertionError("donor lookup")):
            self.assertEqual(cli.main(["campaign", "status", str(self.root), "--json"]), 2)

    def test_changed_registry_is_held_even_if_selected_id_is_preserved(self):
        self.prepare_checkpoint()
        donor, = self.invoke()["private_donors"]["candidates"]
        path = self.root / donor["evidence"]["run"] / "AutoRefine/checkpoints.json"
        path.write_bytes(path.read_bytes() + b"\n")
        report = execution_status(self.root)["private_donors"]
        self.assertEqual(report["candidates"], [])
        self.assertIn("registry", report["unavailable"][0]["reason"])

    def test_failed_recipient_changed_since_last_stage_is_unavailable(self):
        self.prepare_checkpoint()
        recipient, = self.invoke()["private_donors"]["recipients"]
        report_path = self.root / recipient["evidence"]["run"] / "report.json"
        report_path.write_text("{}")
        report = execution_status(self.root)["private_donors"]
        self.assertEqual(report["recipients"], [])
        self.assertEqual(report["unavailable"][0]["dataset"], "B")
        self.assertEqual(report["candidates"][0]["dataset"], "A")
