"""``nasolve autorefine RUN --xyz-weight W`` (user's request, 2026-12-08): fix
the X-ray/geometry weight for one round instead of Phenix's weight search.

phenix.refine's search keeps a weight only if the bond RMSD is at most
0.015 A. Its bond RMSD includes the user-supplied base-pair (and metal)
restraints, so in U-Y_Ag run_004 every trial was 0.10-0.13 A (covalent bonds
alone 0.011 A); the search then fell back on R-free (47 free reflections) and
took its highest weight, the default, in every macro-cycle. With
``--xyz-weight W`` the round writes ``optimize_xyz_weight = False`` and
``fix_wxc = W`` (Phenix 2.2.1 mmtbx/refinement/weights.py then uses
wxc = W and wxc_scale = 1). Not inherited.

phenix.refine and phenix.mtz.dump are simulated.
"""

import io
import json
import math
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from nasolve.autorefine import AutoRefineError, execute_autorefine, write_recipe_parameters
from nasolve.cli import build_parser, main
from nasolve.config import AppConfig
from nasolve.coot_view import CootViewError

from .test_autorefine import PHENIX_21, make_mtz_dump, make_refine, make_refine_run


def target_weights(params: str) -> list[str]:
    block = params.split("  target_weights {\n", 1)[1].split("  }\n", 1)[0]
    return [line.strip() for line in block.splitlines()]


class XyzWeightTests(unittest.TestCase):
    def refine(self, root: Path, run: Path, **kwargs):
        return execute_autorefine(
            run, make_refine(root), make_mtz_dump(root),
            phenix_version=PHENIX_21, environment={"PATH": "/usr/bin:/bin"},
            macro_cycles=1, auto_select_success=False, **kwargs,
        )

    def test_a_fixed_weight_turns_the_weight_search_off(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run = make_refine_run(root)
            result = self.refine(root, run, xyz_weight=1.5)
            self.assertEqual(result.status, "AUTOREFINE_READY", result.message)
            params = (result.report_path.parent / "autorefine.params").read_text()
            self.assertEqual(target_weights(params), [
                "optimize_xyz_weight = False",
                "optimize_adp_weight = True",
                "wxc_scale = 1",
                "fix_wxc = 1.5",
            ])
            weights = json.loads(result.report_path.read_text())["refinement"]["weights"]
            self.assertEqual(weights, {
                "optimize_xyz": False, "optimize_adp": True,
                "wxc_scale": 1.0, "fixed_xyz_weight": 1.5,
            })

            # Not inherited: the next round searches again.
            later = self.refine(root, run, from_checkpoint=result.checkpoint_id)
            later_params = (later.report_path.parent / "autorefine.params").read_text()
            self.assertEqual(target_weights(later_params), [
                "optimize_xyz_weight = True",
                "optimize_adp_weight = True",
                "wxc_scale = 0.5",
            ])
            self.assertIsNone(
                json.loads(later.report_path.read_text())["refinement"]["weights"]["fixed_xyz_weight"]
            )

    def test_a_fixed_weight_overrides_the_recipe_scale(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run = make_refine_run(root)
            result = self.refine(root, run, recipe="AutoRefine/geometry-conservative", xyz_weight=2)
            params = (result.report_path.parent / "autorefine.params").read_text()
            self.assertIn("    fix_wxc = 2\n", params)
            self.assertIn("    wxc_scale = 1\n", params)
            self.assertNotIn("wxc_scale = 0.1", params)
            self.assertNotIn("optimize_xyz_weight = True", params)

    def test_what_is_refused_before_a_round_exists(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            run = make_refine_run(root)
            registry = run / "AutoRefine" / "checkpoints.json"
            before = registry.read_text() if registry.exists() else None
            for value in (0, -1.0, math.nan, math.inf, True, "1"):
                with self.subTest(value=value), self.assertRaisesRegex(
                    AutoRefineError, "--xyz-weight must be a positive number"
                ):
                    self.refine(root, run, xyz_weight=value)
            with self.assertRaisesRegex(AutoRefineError, "--xyz-weight needs a recipe that refines coordinates"):
                self.refine(root, run, xyz_weight=1.0, refine_coordinates=False,
                            real_space_sites=False)
            self.assertFalse((run / "AutoRefine" / "round_001").exists())
            self.assertEqual(registry.read_text() if registry.exists() else None, before)

    def test_parameter_writer_checks_the_weight(self):
        with tempfile.TemporaryDirectory() as directory:
            run = make_refine_run(Path(directory))
            with self.assertRaisesRegex(AutoRefineError, "needs a recipe that refines coordinates"):
                write_recipe_parameters(
                    Path(directory) / "x.params", selector_policy=None, observations=run,
                    reflection_plan=None, macro_cycles=1, processor_count=1,
                    anomalous_atom_selections=(), real_space_sites=False,
                    refine_coordinates=False, fixed_xyz_weight=1.0,
                )


class XyzWeightCliTests(unittest.TestCase):
    def test_parser(self):
        parser = build_parser()
        self.assertIsNone(parser.parse_args(["autorefine", "run_001"]).xyz_weight)
        self.assertEqual(parser.parse_args(["autorefine", "run_001", "--xyz-weight", "0.5"]).xyz_weight, 0.5)

    def test_the_weight_reaches_autorefine_and_is_printed(self):
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory) / "run_001"
            round_directory = run / "AutoRefine" / "round_001"
            round_directory.mkdir(parents=True)
            report = round_directory / "report.json"
            report.write_text(json.dumps({
                "inputs": {"observation_labels": ["F"]},
                "refinement": {"weights": {"optimize_xyz": False, "fixed_xyz_weight": 1.0}},
            }))
            result = SimpleNamespace(
                status="AUTOREFINE_READY", message="done", checkpoint_id="refine-001",
                parent_checkpoint="postmr", report_path=report, statistics={}, model_path=None,
                model_cif=None, reflection_cif=None, map_coefficients=None,
                log_path=round_directory / "phenix.refine.log", selected_as_current=False,
                run_directory=run, exit_code=0,
            )
            phenix = SimpleNamespace(version="2.2.1", environment=None, executables={
                "phenix.refine": Path("/phenix/phenix.refine"),
                "phenix.mtz.dump": Path("/phenix/phenix.mtz.dump"),
            })
            output = io.StringIO()
            with (patch("nasolve.cli.load_config", return_value=AppConfig()),
                  patch("nasolve.cli._workspace_run", return_value=run),
                  patch("nasolve.cli.discover_phenix", return_value=phenix),
                  patch("nasolve.cli.remember_phenix"), patch("nasolve.cli.save_config"),
                  patch("nasolve.cli.resolve_view_profile", side_effect=CootViewError("no view")),
                  patch("nasolve.cli.execute_autorefine", return_value=result) as call,
                  redirect_stdout(output)):
                main(["autorefine", "run_001", "--xyz-weight", "1"])
            self.assertEqual(call.call_args.kwargs["xyz_weight"], 1.0)
            self.assertIn("X-ray/geometry weight: fixed at 1 (Phenix weight search off)", output.getvalue())


if __name__ == "__main__":
    unittest.main()
