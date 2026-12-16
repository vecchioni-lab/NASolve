import json
from pathlib import Path
from unittest.mock import patch

import pytest

from nasolve.cli import main
from nasolve.model_assessment import file_sha256
from .test_premr_campaign import launch, prepared
from .test_pre_mr_placements import install_test_launcher


def test_personal_optout_precedes_locations_and_survives_campaign_enable(tmp_path, monkeypatch, capsys):
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    monkeypatch.setenv("NASOLVE_CONFIG_FILE", str(tmp_path / "settings.json"))
    out = tmp_path / "placement"
    assert main(["configure", "private-donors", "off"]) == 0
    with patch("nasolve.premr_private_donors.remember_locations", side_effect=AssertionError("donor access")):
        assert launch(batch, out, "--private-donors", "--donor-library", str(tmp_path / "catalogue")) == 0
        capsys.readouterr()
        assert main(["campaign", "premr", str(out), "--json"]) == 0
        assert json.loads(capsys.readouterr().out)["private_donors"] == {"enabled": False}
    assert not (out / "donor-advice").exists()
    assert not (out / "private-donor-locations.json").exists()
    assert main(["configure", "private-donors", "on"]) == 0
    capsys.readouterr()
    assert main(["campaign", "premr", str(out), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["private_donors"]["status"] == "NO_REVIEWED_DONOR"


def test_default_and_private_resume_skip_donor_catalogue(tmp_path,monkeypatch,capsys):
    batch=prepared(tmp_path,monkeypatch)
    install_test_launcher(tmp_path,monkeypatch,"empty")
    out=tmp_path/"placement"
    bank=tmp_path/"private-library"
    args=["--donor-library",str(bank),"--json"]
    assert launch(batch,out,*args)==0
    result=json.loads(capsys.readouterr().out.split(str(batch/"batch.json")+"\n")[-1])
    assert result["private_donors"]["status"]=="NO_REVIEWED_DONOR"
    assert set(result["private_donors"]["targets"])=={"first crystal","second"}
    native=file_sha256(out/"cases/second/duplexes/searches/run_001/result.json")
    first_receipt=out/result["private_donors"]["receipt"]
    first_digest=file_sha256(first_receipt)
    with patch("nasolve.premr_private_donors.read_library",side_effect=AssertionError("disabled catalogue access")):
        assert main(["campaign","premr",str(out),*args,"--no-private-donors"])==0
        disabled=json.loads(capsys.readouterr().out)
        assert disabled["private_donors"]=={"enabled":False}
        assert main(["campaign","premr",str(out),*args])==0
        assert json.loads(capsys.readouterr().out)["private_donors"]=={"enabled":False}
    assert file_sha256(first_receipt)==first_digest
    assert file_sha256(out/"cases/second/duplexes/searches/run_001/result.json")==native


def write_review_fixture(root, case):
    from nasolve.automr_input import read_sequence_file
    from nasolve.pre_mr import verify_search

    packet = root / "cases" / case / "duplexes"
    setup = verify_search(packet)
    order = read_sequence_file(packet / setup["target"]["relative_path"])
    dest = packet.parent / "reviewed-donor"
    dest.mkdir()
    a, b, c, al, be, ga = setup["observations"]["cell"]
    group = setup["observations"]["space_group"]
    lines = [f"CRYST1{a:9.3f}{b:9.3f}{c:9.3f}{al:7.2f}{be:7.2f}{ga:7.2f} {group:<11s}"]
    count = 0
    for name, seq in order.items():
        for index, base in enumerate(seq, 1):
            count += 1
            lines.append(f"ATOM  {count:5d}  C1'  D{base} {name}{index:4d}    "
                         f"{count:8.3f}{2.:8.3f}{3.:8.3f}{1.:6.2f}{20.:6.2f}           C")
        lines.append("TER")
    model = dest / "final.pdb"
    model.write_text("\n".join([*lines, "END", ""]))
    record = {"schema":"nasolve.private-mr-donor-review/1","disposition":"REVIEWED_SOLUTION_FOR_LOCAL_MR",
              "reviewer":"test reviewer","basis":"Independent synthetic-coordinate QA fixture",
              "ancestors":[], "lineage_complete":True, "case":case, "coordinates":model.name,
              "model_sha256":file_sha256(model),"observations_sha256":setup["work_selection"]["source_sha256"],
              "target_sha256":setup["target"]["sha256"], "asu_nucleotides":count}
    (dest / "review.json").write_text(json.dumps(record))
    return model


def test_reviewed_source_is_auto_contributed_and_a_previous_trial_is_skipped(tmp_path, monkeypatch, capsys):
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    out = tmp_path / "placed"
    assert launch(batch, out, "--max-new-searches", "0") == 0
    model = write_review_fixture(out, "first crystal")
    capsys.readouterr()
    args = ["campaign", "premr", str(out), "--json"]
    assert main(args) == 0
    results = json.loads(capsys.readouterr().out)["private_donors"]
    assert results["targets"]["first crystal"]["state"] == "REVIEWED_SOURCE"
    advice = results["targets"]["second"]
    assert advice["state"] == "FAILED_OR_HELD"
    assert [d["relation"] for d in advice["candidates"]] == ["SAME_REGISTERED_DESIGN"]
    assert results["searches_started"] == 0
    folder = out / "private-library" / "reviewed-mr-donors-v1"
    assert sorted(p.name for p in folder.rglob("*") if p.is_file()) == ["coordinates.pdb","donor.json"]
    previous = tmp_path / "previous-trial.json"
    previous.write_text('{"qa":"separate marked trial"}')
    assert main([*args, "--previous-donor", "second", str(model),str(previous)]) == 0
    expected = json.loads(capsys.readouterr().out)["private_donors"]["targets"]["second"]
    assert expected["candidates"] == []
    assert expected["exclusions"][0]["reason"] == "EQUIVALENT_DONOR_ALREADY_USED"
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["private_donors"]["targets"]["second"] == expected


def test_a_quiet_resume_cannot_undo_a_newer_optout_even_if_old_command_was_on(tmp_path, monkeypatch):
    from argparse import Namespace
    from nasolve import premr_private_donors as donors

    batch = prepared(tmp_path, monkeypatch)
    out = tmp_path / "placed"
    with patch.object(donors, "library_settings", side_effect=AssertionError("premature library lookup")):
        assert launch(batch, out, "--max-new-searches", "0", "--private-donors") == 0
        assert main(["campaign","premr",str(out),"--max-new-searches","0","--no-private-donors"]) == 0
        assert donors.advice(out, Namespace(private_donors=True)) == {"enabled":False}


def test_direct_batch_publishes_optout_with_plan(tmp_path, monkeypatch):
    batch = prepared(tmp_path, monkeypatch)
    out = tmp_path / "published"
    rename = Path.rename

    def interrupt_at_publication(path, target):
        result = rename(path, target)
        if target == out:
            raise KeyboardInterrupt()
        return result

    with patch.object(Path, "rename", interrupt_at_publication), pytest.raises(KeyboardInterrupt):
        launch(batch, out, "--max-new-searches", "0", "--no-private-donors")
    assert json.loads((out / "private-donor-policy.json").read_bytes())["enabled"] is False
    with patch("nasolve.premr_private_donors.library_settings", side_effect=AssertionError("disabled lookup")):
        assert main(["campaign","premr",str(out),"--max-new-searches","0"]) == 0


def test_manifest_keeps_optout_even_before_first_preparation_finishes(tmp_path, monkeypatch):
    from .test_pre_mr_batch import requested, templates
    from nasolve import premr_manifest_campaign as manifest

    request, data = requested(tmp_path)
    request.write_text(json.dumps(data))
    coot = request.parent / "sequence.txt"
    templates(monkeypatch, coot)
    out = tmp_path / "workflow"
    args = ["campaign","premr",str(request),"--out",str(out),"--coot",str(coot),"--max-new-searches","0"]
    with patch.object(manifest, "prepare_batch", side_effect=KeyboardInterrupt()), pytest.raises(KeyboardInterrupt):
        main([*args, "--no-private-donors"])
    assert json.loads((out / "workflow.json").read_bytes())["private_donors"] is False
    with patch("nasolve.premr_private_donors.library_settings", side_effect=AssertionError("disabled lookup")):
        assert main(args) == 0
    assert json.loads((out / "placements/private-donor-policy.json").read_bytes())["enabled"] is False


def test_outer_linear_sequences_keep_their_physical_ends():
    from nasolve.private_mr_donors import order_relation

    design = {"order":{"A":"AACG","B":"TGGT","G":"ACTG"},"centre":"G"}
    assert order_relation({"T":"AACG","N":"TGGT","M":"TGAC"},design) == "CENTRE_CUT_DIFFERS"
    assert order_relation({"T":"ACGA","N":"TGGT","M":"ACTG"},design) is None
    assert order_relation({"T":"AACG","N":"TGGT","M":"TGAC"},{**design, "centre":None}) is None


def test_ancestry_excludes_transitive_descendants_and_cycles():
    from nasolve.premr_private_donors import _ancestry

    def source(model, observations, parents=()):
        return {"model_sha256":model, "observations_sha256":observations,
                "ancestors":[{"model_sha256":m,"observations_sha256":o} for m,o in parents]}
    parent = source("parent-model", "other-crystal", [("grandparent","recipient")])
    donor = source("child-model", "child-source", [("parent-model","other-crystal")])
    lookup = {"child-model":[donor],"parent-model":[parent]}
    assert _ancestry(donor,lookup) == ({"child-source","other-crystal","recipient"},False)
    lookup["grandparent"] = [source("grandparent","recipient",[("child-model","child-source")])]
    assert _ancestry(donor,lookup)[1] is True


def test_bad_case_local_review_holds_one_source(tmp_path, monkeypatch, capsys):
    batch = prepared(tmp_path, monkeypatch)
    install_test_launcher(tmp_path, monkeypatch, "empty")
    out = tmp_path / "placed"
    assert launch(batch, out, "--max-new-searches","0") == 0
    capsys.readouterr()
    folder = out / "cases/first crystal/reviewed-donor"
    folder.mkdir()
    (folder / "review.json").write_text("{}")
    assert main(["campaign","premr",str(out),"--json"]) == 0
    advice = json.loads(capsys.readouterr().out)["private_donors"]
    assert advice["status"] == "NO_REVIEWED_DONOR"
    assert advice["admissions"][0]["status"] == "DONOR_HELD"


def test_untraced_crystal_can_reappear_under_a_screw_setting():
    from nasolve.premr_private_donors import same_frame

    manual = dict(space_group="P 65", cell=[135.621, 135.621, 122.175, 90., 90., 120.])
    assert same_frame(manual, dict(manual, space_group="P 6"))
    assert same_frame(manual, dict(manual, space_group="P 61"))
    assert not same_frame(manual, dict(manual, space_group="P 3"))
    assert not same_frame(manual, dict(manual, cell=[135., 135., 122., 90., 90., 120.]))
