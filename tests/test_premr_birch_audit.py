"""Only explicit, source-checked originals may advise a restricted drawing campaign."""
import json

import pytest

from nasolve.cli import main
from .test_birch_source_audit import family, build
from .test_pre_mr_batch import requested, templates
from .test_pre_mr_placements import install_test_launcher
from .test_premr_campaign import launch, prepared


def test_audited_campaign_must_name_a_source(tmp_path, monkeypatch, capsys):
    batch = prepared(tmp_path, monkeypatch)
    out = tmp_path/"review"
    assert launch(batch, out, "--source-audit", "unread", "--original-only", "--max-new-searches", "0") == 2
    assert "name" in capsys.readouterr().err and not out.exists()


def options(collection, donor="4AAA", family="1AAB"):
    return ["--source-audit", str(collection/"audit.json"), "--original-only",
            "--exclude-family", family, "--birch-donor", str(collection), donor]


def read(path):
    return json.loads(path.read_bytes())


def blocked(*args, **kwargs):
    raise AssertionError("Unexpected private access")


def setup(tmp_path, monkeypatch, family):
    from nasolve import premr_private_donors as registry
    build(family)
    monkeypatch.setenv("NASOLVE_CONFIG_FILE", str(tmp_path/"config.json"))
    monkeypatch.setenv("NASOLVE_BIRCH_LIBRARY", str(tmp_path/"unsafe"))
    monkeypatch.setenv("NASOLVE_PRIVATE_DONOR_LIBRARY", str(tmp_path/"unsafe"))
    for name in ("read_library", "remember_locations", "manual_sources", "library_settings",
                 "review_inputs", "store_donor"):
        monkeypatch.setattr(registry, name, blocked)


def test_held_alias_derivative_and_mixed_sources_no_first_launch(tmp_path, monkeypatch, family, capsys):
    from nasolve import premr_campaign
    setup(tmp_path, monkeypatch, family)
    batch = prepared(tmp_path, monkeypatch)
    monkeypatch.setattr(premr_campaign, "_launch", blocked)
    for flags, message in [
        (options(family, "target"), "excluded family"),
        (options(family, "3AAB"), "not an original"),
        (options(family) + ["--birch-donor", str(family), "long"], "exactly once"),
        (options(family) + ["--donor-library", "ambiguous"], "Omit other"),
        (options(family) + ["--previous-donor", "case", "model", "receipt"], "Omit other"),
        (options(family, family="unknown"), "Unknown Birch family"),
    ]:
        assert launch(batch, tmp_path/"rejected", *flags) == 2
        assert message in capsys.readouterr().err and not (tmp_path/"rejected").exists()


@pytest.mark.parametrize("manifest", [False, True])
def test_closed_selection_follows_move_stops_on_drift_and_respects_both_pauses(
        tmp_path, monkeypatch, family, capsys, manifest):
    from nasolve import premr_birch_sources, premr_private_donors

    setup(tmp_path, monkeypatch, family)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    folder = tmp_path / "original lab"
    folder.mkdir()
    family = family.rename(folder/"templates")
    out = folder/"experiment"
    if manifest:
        source, data = requested(tmp_path)
        source.write_text(json.dumps(data))
        coot = source.parent/"sequence.txt"
        templates(monkeypatch, coot)
        flags = ["--coot", str(coot)]
    else:
        source, flags = prepared(tmp_path, monkeypatch), []
    monkeypatch.setattr(premr_birch_sources, "birch_review", blocked)
    assert launch(source, out, *flags, *options(family), "--max-new-searches", "0") == 0
    assert str(tmp_path) not in (out/"private-birch-selection.json").read_text()
    if manifest:
        assert read(out/"workflow.json")["schema"].endswith("/2")
    moved = folder.rename(tmp_path/"different lab")
    root = moved/"experiment"
    placements = root/"placements" if manifest else root
    library = moved/"templates"
    selected = read(placements/"plan.json")
    assert selected["schema"] == "nasolve.premr-campaign/2"
    assert not (placements/"private-donor-locations.json").exists()
    calls = []

    def measure(collection, name):
        assert collection == library.resolve() and name == "4AAA"
        calls.append(name)
        case = "second"
        roles = read(placements/"progress.json")["datasets"][case]
        design = premr_private_donors._target(placements, case, roles)["design"]
        source_row = read(library/"audit.json")["sources"][name]
        return None, dict(case=name, model_sha256=source_row["sha256"], review_sha256=source_row["card_sha256"],
                          shape_sha256="7"*64, basis="synthetic", design=design, observations_sha256=None,
                          crystal=dict(space_group="P 1", cell=[90, 91, 92, 90, 90, 90], asu_nucleotides=20),
                          source="published_birch_deposit", ancestors=[])

    monkeypatch.setattr(premr_birch_sources, "birch_review", measure)
    capsys.readouterr()

    def reopen(path, *args):
        assert main(["campaign", "premr", str(path), *args, "--json"]) == 0
        return json.loads(capsys.readouterr().out)["private_donors"]

    initial = reopen(root)
    assert calls == ["4AAA"]
    assert initial["birch_selection"] == selected["birch_selection"]
    assert [x["source"] for x in initial["targets"]["second"]["candidates"]] == ["4AAA"]
    assert not (root/"private-library").exists()
    assert not (placements/"private-library").exists()
    for args in [["--donor-library", "other"], options(library, "target")]:
        assert main(["campaign", "premr", str(root), *args]) == 2
        assert "fresh campaign" in capsys.readouterr().err
    with monkeypatch.context() as quiet:
        quiet.setattr(premr_birch_sources, "verified", blocked)
        assert main(["campaign", "premr", str(root), "--no-private-donors", *options(library)]) == 2
        capsys.readouterr()
        assert reopen(root) == {"enabled": False}
        assert reopen(placements) == {"enabled": False}
        if manifest:
            assert main(["campaign", "premr", str(placements), "--private-donors"]) == 2
            capsys.readouterr()
    assert reopen(root, "--private-donors") == initial
    assert main(["configure", "private-donors", "off"]) == 0
    capsys.readouterr()
    with monkeypatch.context() as quiet:
        quiet.setattr(premr_birch_sources, "verified", blocked)
        assert reopen(root) == {"enabled": False}
    assert main(["configure", "private-donors", "on"]) == 0
    capsys.readouterr()
    assert calls == ["4AAA", "4AAA"]

    def changed(collection, name):
        _, info = measure(collection, name)
        return None, {**info, "model_sha256": "f"*64}

    monkeypatch.setattr(premr_birch_sources, "birch_review", changed)
    assert main(["campaign", "premr", str(root)]) == 2
    assert "eligible original" in capsys.readouterr().err
    monkeypatch.setattr(premr_birch_sources, "birch_review", blocked)
    selection = root/"private-birch-selection.json"
    frozen = selection.read_bytes()
    selection.write_bytes(frozen + b"?")
    assert main(["campaign", "premr", str(root)]) == 2
    selection.write_bytes(frozen)
    (library/"audit.json").unlink()
    assert main(["campaign", "premr", str(root)]) == 2
    assert reopen(root, "--no-private-donors") == {"enabled": False}


def test_no_audit_access_when_disabled_and_no_retroactive_audit(tmp_path, monkeypatch, family, capsys):
    from nasolve import premr_birch_sources
    monkeypatch.setenv("NASOLVE_CONFIG_FILE", str(tmp_path/"config.json"))
    monkeypatch.setattr(premr_birch_sources, "_decisions", blocked)
    batch = prepared(tmp_path, monkeypatch)
    out = tmp_path/"off"
    assert launch(batch, out, *options(family), "--no-private-donors") == 2
    assert "paused" in capsys.readouterr().err
    assert launch(batch, out, "--max-new-searches", "0", "--no-private-donors") == 0
    assert read(out/"plan.json")["schema"].endswith("/1")
    assert main(["campaign", "premr", str(out), *options(family)]) == 2
    assert "fresh campaign" in capsys.readouterr().err
    assert not (out/"private-birch-selection.json").exists()
