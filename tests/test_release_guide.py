"""Keep the public workflow examples usable as the CLI evolves."""
import json
from pathlib import Path

import pytest

from nasolve import __version__
from nasolve.cli import build_parser

ROOT = Path(__file__).resolve().parents[1]


def test_released_commands_and_guide_paths():
    guide = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))
    assert guide["nasolve_version"] == __version__
    parser = build_parser()
    parser.parse_args(guide["install"]["check_argv"][1:])
    for key, workflow in guide["workflows"].items():
        entry, *arguments = workflow["argv"]
        assert entry in guide["install"]["entry_points"], key
        assert (ROOT / workflow["guide"].partition("#")[0]).is_file(), key
        if entry == "nasolve":
            parser.parse_args(arguments)


def test_documented_sticky_end_inspection(tmp_path, capsys):
    pytest.importorskip("gemmi")
    from nasolve.topostitch_inspect import main
    from .test_topostitch_inspect import inputs

    guide = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))
    entry, *arguments = guide["workflows"]["sticky_end_candidates"]["argv"]
    assert entry == "nasolve-topostitch-inspect"
    model, manifest, _ = inputs(tmp_path)
    paths = {"MODEL.pdb": str(model), "ENDS.json": str(manifest)}
    assert main([paths.get(arg, arg) for arg in arguments]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["periodic_screening"]["candidates"]
    assert result["changes"] == []


def test_documented_sulfur_link_inspection(tmp_path, capsys):
    pytest.importorskip("gemmi")
    from nasolve.cli import main
    from .test_cif_sulfur_links import inputs

    guide = json.loads((ROOT / "docs/current-behavior.json").read_text(encoding="utf-8"))
    workflow = guide["workflows"]["sulfur_link_measurement"]
    model, source = inputs(tmp_path)
    arguments = {"MODEL.cif": str(model), "SOURCE_COMPONENT.cif": str(source), "CODE": "PDU"}
    assert main([arguments.get(word, word) for word in workflow["argv"][1:]]) == 0
    site, = json.loads(capsys.readouterr().out)["sites"]
    assert site["status"] == "MEASURED"
    assert len(site["angles_deg"]) == 6


def test_drawing_campaign_and_replay_are_discoverable_from_the_user_guide():
    guide = json.loads((ROOT / "docs/current-behavior.json").read_text())
    route = guide["workflows"]["drawing_campaign_to_coot"]
    parser = build_parser()
    first = parser.parse_args(route["argv"][1:])
    replay = parser.parse_args(route["reopen_argv"][1:])
    assert first.build_whole_on_fallback and first.review_ranks
    assert replay.review_ranks and replay.max_new_searches == 0
    assert route["guide"] in (ROOT / "README.md").read_text()
    assert Path(route["guide"]).name in (ROOT / "docs/README.md").read_text()
