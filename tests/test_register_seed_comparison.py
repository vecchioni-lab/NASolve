"""Explicit fixed-site choices must reproduce the entire reviewed comparison."""
import hashlib
import json
from pathlib import Path
import shutil

import pytest

gemmi = pytest.importorskip("gemmi")
pytest.importorskip("numpy")

from nasolve import fixed_track_seed
from nasolve.campaign_records import read_record, write_record
from nasolve.fixed_track_junctions import inspect_register_junctions
from nasolve.fixed_track_register import main as preview
from nasolve.model_assessment import file_sha256
from nasolve.register_cyclic import compare_cyclic
from .test_fixed_track_seed import complete_triangle
from .test_premr_rank_review import placed_triangle, _review
from .test_register_cyclic import _tips


def _digest(report):
    return hashlib.sha256(json.dumps(report, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _seed(paths, source, out, *, shift=1, start=1, model=None):
    args = [*map(str, paths), "--centre-start", str(start), "--rod-shift", str(shift),
            "--comparison", str(source), "--out", str(out)]
    if model is not None:
        args += ["--model-number", str(model)]
    return fixed_track_seed.main(args)


@pytest.mark.parametrize("start,shift", [(3, 0), (1, 1), (1, 2)])
def test_cli_comparison_preserves_the_direct_seed_and_junction_reader(tmp_path, capsys, start, shift):
    paths = complete_triangle(tmp_path, centre_start=start, as_cif=shift == 2)
    plain, chosen = tmp_path / "plain", tmp_path / "chosen"
    direct = fixed_track_seed.build_register_seed(*paths, centre_start=start, rod_shift=shift, out=plain)
    protected = ["--protect", "A:1"] if shift == 0 else []
    assert preview([*map(str, paths), "--cyclic", "--centre-start", str(start), *protected, "--json"]) == 0
    source = tmp_path / "comparison.json"
    source.write_text(capsys.readouterr().out)
    before = file_sha256(source)
    report = json.loads(source.read_bytes())
    candidate = report["candidates"][shift]
    assert _seed(paths, source, chosen, shift=shift, start=start) == 0
    assert file_sha256(source) == before
    assert {p.name for p in plain.iterdir()} == {"seed.json", direct["written_model"]["file_name"]}
    assert {p.name for p in chosen.iterdir()} == {p.name for p in plain.iterdir()} | {"comparison-link.json"}
    for path in plain.iterdir():
        assert (chosen / path.name).read_bytes() == path.read_bytes()
    link = json.loads((chosen / "comparison-link.json").read_bytes())
    assert link["schema"] == "nasolve.fixed-track-seed-comparison/1"
    assert link["comparison"]["sha256"] == before and link["report_sha256"] == _digest(report)
    assert link["protected_drawing_sites"] == report["protected_drawing_sites"]
    assert link["preview_sha256"] == _digest(candidate["preview"])
    assert link["candidate_status"] == candidate["status"]
    assert (link["rod_shift"], link["degrees"], link["centre_start"]) == (shift, shift * 120, start)
    assert link["seed_receipt"]["sha256"] == file_sha256(chosen / "seed.json")
    assert link["written_model"] == direct["written_model"]
    assert str(tmp_path) not in json.dumps(link)
    checked = inspect_register_junctions(paths[0], candidate["preview"], chosen)
    assert checked["status"] == "written_seed_for_geometry_review"


def _campaign_files(root, capsys):
    assert _review(root, "--json") == 0
    item, = json.loads(capsys.readouterr().out)["rank_reviews"]
    source = root / item["cyclic_review"]["receipt"]
    wrapper = read_record(source)
    paths = [root / wrapper["source"][key]["relative_path"] for key in ("model", "ledger", "target")]
    return paths, source, wrapper


def test_campaign_wrapper_needs_only_the_explicit_inputs_after_relocation(placed_triangle, capsys):
    root = placed_triangle
    paths, wrapper, original = _campaign_files(root, capsys)
    moved = root.parent / "elsewhere"
    moved.mkdir()
    for path in [*paths, wrapper]:
        shutil.copyfile(path, moved / path.name)
    root.rename(root.with_name("campaign-gone"))
    out = moved / "choice"
    assert _seed([moved / path.name for path in paths], moved / wrapper.name, out, start=3, shift=0) == 0
    link = json.loads((out / "comparison-link.json").read_bytes())
    assert link["comparison"]["record_sha256"] == original["record_sha256"]
    assert link["report_sha256"] == _digest(original["comparison"])
    assert link["campaign_review"] == {"sha256": original["source"]["review"]["sha256"], "revalidated": False}
    assert str(root.parent) not in json.dumps(link)


def test_wrapper_refuses_corruption_and_crossed_evidence_even_with_fresh_digest(placed_triangle, capsys):
    paths, file, original = _campaign_files(placed_triangle, capsys)
    out = placed_triangle / "absent" / "choice"
    modified = json.loads(file.read_bytes())
    modified["source"]["review"]["sha256"] = "1" * 64
    damaged = placed_triangle / "damaged.json"
    damaged.write_text(json.dumps(modified))
    assert _seed(paths, damaged, out, start=3) == 2
    for key, field, value in [("model", "sha256", "0"*64), ("ledger", "size", 1),
                              ("target", "relative_path", "/unbound"), ("review", "relative_path", "../review.json"),
                              ("model", "relative_path", "cases/a/whole/different.cif")]:
        original["source"][key][field] = value
        write_record(damaged, original, replace=True)
        assert _seed(paths, damaged, out, start=3) == 2
        original = read_record(file)
    original["comparison"]["candidates"][2]["status"] = "SAME_MATERIAL"
    write_record(damaged, original, replace=True)
    assert _seed(paths, damaged, out, start=3) == 2
    assert not out.parent.exists()


def test_wrong_input_bytes_or_different_start_never_create_the_output_parent(tmp_path):
    paths = complete_triangle(tmp_path)
    source, out = tmp_path / "review.json", tmp_path / "absent" / "choice"
    source.write_text(json.dumps(compare_cyclic(*paths, centre_start=1)))
    assert _seed(paths, source, out, start=3) == 2
    for path in paths:
        saved = path.read_bytes()
        path.write_bytes(saved + b" ")
        assert _seed(paths, source, out) == 2
        path.write_bytes(saved)
    assert not out.parent.exists()


def test_checked_model_number_is_reused_but_cannot_be_overridden(tmp_path):
    paths = complete_triangle(tmp_path, as_cif=True)
    model, ledger, _ = paths
    structure = gemmi.read_structure(str(model))
    structure.add_model(structure[0].clone())
    structure[1].num = 7
    structure.make_mmcif_document().write_file(str(model))
    ledger.write_text(json.dumps({**json.loads(ledger.read_bytes()), "model_sha256": file_sha256(model)}))
    source, out = tmp_path / "review.json", tmp_path / "absent" / "choice"
    source.write_text(json.dumps(compare_cyclic(*paths, centre_start=1, model_number=7)))
    assert _seed(paths, source, out, model=1) == 2
    assert not out.parent.exists()
    assert _seed(paths, source, out) == 0
    assert json.loads((out / "seed.json").read_bytes())["source_model_number"] == 7


def test_refuse_protected_or_unavailable_assignment_before_writing(tmp_path, monkeypatch, capsys):
    source, out = tmp_path / "review.json", tmp_path / "absent" / "choice"
    paths = complete_triangle(tmp_path)
    source.write_text(json.dumps(compare_cyclic(*paths, centre_start=1, protect=["G:1"])))
    assert _seed(paths, source, out) == 2
    assert "PROTECTED_CONFLICT" in capsys.readouterr().err
    unequal = tmp_path / "unequal"
    unequal.mkdir()
    paths = _tips(unequal, monkeypatch, unequal=True)
    source.write_text(json.dumps(compare_cyclic(*paths, centre_start=1)))
    assert _seed(paths, source, out) == 2
    assert "UNAVAILABLE_FIXED_SLOTS" in capsys.readouterr().err
    assert not out.parent.exists()


def test_plain_report_rejects_changes_to_other_candidates_and_invalid_protections(tmp_path):
    paths = complete_triangle(tmp_path)
    source, out = tmp_path / "review.json", tmp_path / "absent" / "choice"
    report = compare_cyclic(*paths, centre_start=1)
    for bad in ([], {}, report["candidates"][1]["preview"], {**report, "selected": 1},
                {**report, "coordinate_changes": 0}, {**report, "protected_drawing_sites": [["A", True]]},
                {**report, "protected_drawing_sites": [["A", 999]]}, {**report, "protected_drawing_sites": None}):
        source.write_text(json.dumps(bad))
        assert _seed(paths, source, out) == 2
    source.write_text('{"selected":null,' + json.dumps(report)[1:])
    assert _seed(paths, source, out) == 2
    report["candidates"][2]["preview"]["sites"][0]["old_base"] = "X"
    source.write_text(json.dumps(report))
    assert _seed(paths, source, out) == 2
    assert not out.parent.exists()


def test_writer_must_observe_exactly_the_replayed_preview(tmp_path, monkeypatch):
    paths = complete_triangle(tmp_path)
    source, out = tmp_path / "review.json", tmp_path / "absent" / "choice"
    source.write_text(json.dumps(compare_cyclic(*paths, centre_start=1)))
    real = fixed_track_seed.preview_register

    def changed(*args, **kwargs):
        return {**real(*args, **kwargs), "changed_bases": 0}

    monkeypatch.setattr(fixed_track_seed, "preview_register", changed)
    assert _seed(paths, source, out) == 2
    assert not out.parent.exists()


def test_comparison_change_during_model_writing_refuses_publication(tmp_path, monkeypatch):
    paths = complete_triangle(tmp_path)
    source, out = tmp_path / "review.json", tmp_path / "choice"
    source.write_text(json.dumps(compare_cyclic(*paths, centre_start=1)))
    real = fixed_track_seed._write_model

    def changed(*args):
        real(*args)
        source.write_bytes(source.read_bytes() + b" ")

    monkeypatch.setattr(fixed_track_seed, "_write_model", changed)
    assert _seed(paths, source, out) == 2
    assert not out.exists()


def test_publishing_failure_rolls_back_the_new_members(tmp_path, monkeypatch):
    paths = complete_triangle(tmp_path)
    source, out = tmp_path / "review.json", tmp_path / "choice"
    source.write_text(json.dumps(compare_cyclic(*paths, centre_start=1)))
    rename = Path.rename

    def refuse_receipt(path, dest):
        if path.name == "seed.json":
            raise OSError("Simulated write failure")
        return rename(path, dest)

    monkeypatch.setattr(Path, "rename", refuse_receipt)
    assert _seed(paths, source, out) == 2
    assert not out.exists()
