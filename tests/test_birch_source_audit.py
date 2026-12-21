"""A held source must stay out of a measured arm, including after copying."""
import json
from hashlib import sha256

import pytest

from nasolve.cli import main
from .test_pre_mr_template_library import library


def test_no_exclusion_without_a_matching_review(tmp_path, capsys):
    root = library(tmp_path)
    assert main(["premr", "templates", str(root), "--exclude-family", "1AAB"]) == 2
    assert "--source-audit" in capsys.readouterr().err


def _put(path, data):
    raw = json.dumps(data).encode()
    path.write_bytes(raw)
    return sha256(raw).hexdigest()


def _record(key, family, *parents, **changes):
    row = dict(entry=key, aliases=[], families=[family], kind="derived" if parents else "original",
               sha256=sha256(key.encode()).hexdigest(), parents=list(parents), review="accept", basis="local check")
    return {**row, **changes}


def _pack(root, rows, sources):
    relatives = dict(records=[dict(parent="old family", forms=[dict(entry="1AAA")])])
    ref = dict(relative_path="families.json", sha256=_put(root/"families.json", relatives))
    index = dict(schema="nasolve.mr-template-library/1", templates=rows, motif_catalogue=ref)
    digest = _put(root/"index.json", index)
    _put(root/"manifest.json", dict(schema="nasolve.local-collection-manifest/1",
                                    files={"index.json": digest, "families.json": ref["sha256"]}))
    _put(root/"notes.json", dict(schema="nasolve.birch-source-notes/1", index_sha256=digest, sources=sources))


@pytest.fixture
def family(tmp_path, monkeypatch):
    from nasolve import birch_sources

    (tmp_path / "original").mkdir()
    root = library(tmp_path / "original")
    rows = json.loads((root/"index.json").read_bytes())["templates"]
    _pack(root, rows, [_record("1AAA", "subset"), _record("2AAA", "second", "1AAA"),
                       _record("3AAA", "third", "2AAA", "4AAA"), _record("4AAA", "unrelated"),
                       _record("LOCAL", "supplement", "1AAA", kind="correction",
                               changes=["C3 G to T"], review="hold")])
    monkeypatch.setattr(birch_sources, "_inspect", lambda r, row, files:
                        (sha256(row["entry"].encode()).hexdigest(), dict(holds=[])))
    return root


def build(root, *, name="audit.json"):
    from nasolve.birch_sources import make_audit
    return make_audit(root, root/name, root/"notes.json")


@pytest.mark.parametrize("extra,kept", [
    (["--exclude-family", "old family"], ["4AAA"]),
    (["--exclude-family", "1aab", "--exclude-family", "unrelated"], []),
    (["--exclude", "1AAB"], ["4AAA"]),
    (["--like", "target"], ["4AAA"]),
    (["--exclude-family", "second"], ["1AAA", "4AAA"]),
    (["--exclude-family", "4aaa"], ["1AAA", "2AAA"]),
    (["--original-only"], ["1AAA", "4AAA"]),
    ([], ["1AAA", "2AAA", "3AAA", "4AAA"]),
])
def test_transitive_filter(family, extra, kept, capsys):
    build(family)
    root = family.rename(family.with_name(family.name + "-moved"))
    assert main(["premr", "templates", str(root), "--source-audit", str(root/"audit.json"),
                 "--json", *extra]) == 0
    assert [r["entry"] for r in json.loads(capsys.readouterr().out)] == kept


def test_explain_unregistered_correction_and_reject_second_publication(family, capsys):
    args = ["premr", "templates", str(family)]
    make = [*args, "--make-source-audit", str(family/"audit.json"), "--source-notes", str(family/"notes.json")]
    assert main(make) == 0
    old = (family/"audit.json").read_bytes()
    assert main(make) == 2
    assert main(make + ["--exclude-family", "second"]) == 2
    assert (family/"audit.json").read_bytes() == old
    capsys.readouterr()
    run = [*args, "--source-audit", str(family/"audit.json")]
    (family/"target/card.json").unlink()
    assert main([*run, "--exclude-family", "old family", "--audit-source", "local", "--json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert not report["eligible"]
    assert report["lineage"]["LOCAL"]["changes"] == ["C3 G to T"]
    assert "1AAA belongs to excluded family old family" in report["reasons"]
    assert main([*run, "--compare-arms", "1AAA", "2AAA"]) == 2
    assert main([*run, "--exclude-family", "unknown"]) == 2
    assert main([*run, "--audit-source", "unknown"]) == 2


@pytest.mark.parametrize("failure", ["cycle", "unknown", "alias", "string", "digest", "copy",
                                     "approval", "unsigned", "forgotten_change", "bad_index"])
def test_incomplete_or_inconsistent_lineage(family, failure):
    notes = json.loads((family/"notes.json").read_bytes())
    a, b, c, d, correction = notes["sources"]
    if failure == "cycle":
        b["parents"] = ["3AAA"]
    elif failure == "unknown":
        b["parents"] = ["fiction"]
    elif failure == "alias":
        b["aliases"] = ["1aab"]
    elif failure == "string":
        b["families"] = "second"
    elif failure == "digest":
        b["sha256"] = "0"*64
    elif failure == "copy":
        correction["sha256"] = c["sha256"]
    elif failure == "approval":
        correction["review"] = "accept"
    elif failure == "unsigned":
        a["basis"] = " "
    elif failure == "forgotten_change":
        correction["changes"] = []
    else:
        notes["index_sha256"] = "0"*64
    _put(family/"notes.json", notes)
    with pytest.raises(ValueError):
        build(family)
    assert not (family/"audit.json").exists()


@pytest.mark.parametrize("path", ["manifest.json", "index.json", "audit.json"])
def test_audit_requires_unchanged_collection(family, path):
    from nasolve.birch_sources import SourcePolicy
    build(family)
    with (family/path).open("ab") as f:
        f.write(b"oops")
    with pytest.raises(ValueError):
        SourcePolicy(family, family/"audit.json")


def test_blanks_and_held_parents_do_not_become_teachers(family):
    from nasolve.birch_sources import SourcePolicy, make_audit
    make_audit(family, family/"inventory.json", None)
    assert not SourcePolicy(family, family/"inventory.json").report("3aab")["eligible"]
    notes = json.loads((family/"notes.json").read_bytes())
    notes["sources"][0]["review"] = "hold"
    _put(family/"notes.json", notes)
    build(family)
    decision = SourcePolicy(family, family/"audit.json").report("3aab")
    assert not decision["eligible"] and decision["reasons"] == ["1AAA held by source review"]


def test_audit_checks_named_links_and_observed_letters():
    from nasolve.birch_sources import _quality

    mismatch = dict(axis=0, centre_cyclic_repeat=0, crossover=0)
    geo = dict(source_role_assessment=dict(mismatches_from_drawing=mismatch), ambiguous_pair_images=[],
               paired_sites=[dict(slot=3, complementary=True, annotated=True)])
    step = dict(strand="B", donor=1, acceptor=2, O3_P_A=1.25)
    whole = dict(physical_links=[step])
    measured = dict(molecular_images=["x,y,z"], observed_matches_drawing=True)

    def check():
        return _quality(geo, whole, measured, {"B": "AC"})["holds"]

    assert not check()
    step["O3_P_A"] = 2.10
    assert not check()
    step.update(acceptor=3, O3_P_A=None)
    mismatch["axis"] = 1
    geo["paired_sites"][0]["annotated"] = False
    assert len(check()) == 4
