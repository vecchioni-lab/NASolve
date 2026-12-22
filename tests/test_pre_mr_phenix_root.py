"""A one-run Phenix choice must reach both native PreMR consumers."""
from pathlib import Path
from unittest.mock import patch

import pytest

from nasolve.cli import main


@pytest.mark.parametrize("command", ["run", "whole"])
@pytest.mark.parametrize("global_path, local_path", [
    ("chosen install/phenix_env.sh", None),
    (None, "local/bin/phenix.phaser"),
    ("other", "local"),
    (None, None),
])
def test_phenix_choice_reaches_premr(command, global_path, local_path):
    prefix = ["--phenix-root", global_path] if global_path else []
    suffix = ["--phenix-root", local_path] if local_path else []
    args = prefix + ["premr", command]
    if command == "run":
        with patch("nasolve.pre_mr_placements.run_search", return_value={"status": "TIMED_OUT"}) as run, \
             patch("nasolve.pre_mr_placements.print_result"):
            assert main(args + ["packet"] + suffix) == 3
        chosen = run.call_args.args[1]
    else:
        result = {"status": "UNPLACED", "search_model": True}
        with patch("nasolve.pre_mr_whole.build_whole", return_value=result) as build:
            assert main(args + ["--parts", "parts", "--regularize", "--out", "new"] + suffix) == 0
        chosen = build.call_args.kwargs["phenix_root"]
    expected = local_path or global_path
    assert (Path(chosen) if chosen is not None else None) == (Path(expected) if expected else None)
