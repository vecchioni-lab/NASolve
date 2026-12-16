"""Prepare one independent, original-work PreMR search for each explicit drawing experiment."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path, PureWindowsPath
import re
import shlex
import shutil
import subprocess

from .model_assessment import file_sha256
from .pre_mr import prepare_search, verify_search
from .pre_mr_drawing import parse_starts, write_layout
from .pre_mr_parts import _layout, build_parts, parts_search_inputs
from .pre_mr_reflections import OriginalFlags
from .pre_mr_repeat import design_repeat_guidance
from .topostitch_inspect import _keys, _unique_object


REQUIRED = {"target", "observations", "id", "axes", "five_prime", "amplitude", "sigma", "free_label", "test_value"}


def _inputs(row):
    return ("layout" if "layout" in row else "drawing", "target", "observations")


def physical_centre(target, layout, *, axes):
    """Check the exact physical order and recover its single three-arm strand."""
    card = json.loads(layout.read_bytes(), object_pairs_hook=_unique_object)
    if not isinstance(card, dict) or card.get("schema") != "nasolve.duplex-layout/1":
        raise ValueError("Use a physical nasolve.duplex-layout/1 or declare the original NAPrep drawing.")
    if card.get("axes") != axes:
        raise ValueError("The ordered axes differ from the supplied physical layout.")
    strands, plans = _layout(target, layout, card)
    if len(strands) != 7 or len(plans) != 3:
        raise ValueError("A physical triangle requires seven ordered strands and three directed axes.")
    shared = set.intersection(*({site["strand"] for site in arm["sites"]} for arm in plans))
    if len(shared) != 1 or shared.intersection(axes):
        raise ValueError("A physical layout needs one non-axis centre traversing all three arms.")
    return shared.pop()


def _strings(values):
    return isinstance(values, list) and all(isinstance(value, str) and value.strip() for value in values)


def _request(raw):
    request = json.loads(raw, object_pairs_hook=_unique_object)
    _keys(request, {"schema", "datasets"}, {"private_donors"})
    if type(request.get("private_donors", True)) is not bool:
        raise ValueError("private_donors must be true or false.")
    rows = request["datasets"]
    if request["schema"] != "nasolve.premr-drawing-batch/1" or not isinstance(rows, list) or not rows:
        raise ValueError("Supply a nasolve.premr-drawing-batch/1 manifest with at least one dataset.")
    ids = set()
    for row in rows:
        if isinstance(row, dict) and "layout" in row:
            # Layout/1 already numbers the exact linear order. There is no drawing to override.
            _keys(row, REQUIRED | {"layout", "centre"}, {"target_copies"})
            if not _strings([row["centre"]]):
                raise ValueError("Name the centre strand of the physical layout.")
        else:
            _keys(row, REQUIRED | {"drawing"}, {"target_copies", "strand_starts", "accepted_issues"})
        name = row["id"]
        if (not isinstance(name, str) or not re.fullmatch(r"[\w][\w .-]*", name)
                or name != name.rstrip(" .") or PureWindowsPath(name).is_reserved() or name.casefold() in ids):
            raise ValueError(f"Expected a distinct direct-child dataset ID, got {name!r}.")
        ids.add(name.casefold())
        if not _strings([row[k] for k in (*_inputs(row), "amplitude", "sigma", "free_label")]):
            raise ValueError(f"{name}: give explicit design, target and observed MTZ paths and column labels.")
        if type(row["test_value"]) is not int:
            raise ValueError(f"{name}: test_value must be the original integer Free R value.")
        copies = row.get("target_copies", 1)
        if type(copies) is not int or copies < 1:
            raise ValueError(f"{name}: target_copies must be a positive integer.")
        if not row["axes"] or not _strings(row["axes"]) or row["five_prime"] != "hydroxyl":
            raise ValueError(f"{name}: supply the directed axis strands and five_prime='hydroxyl'.")
        if not _strings(row.get("accepted_issues", [])) or not _strings(row.get("strand_starts", [])):
            raise ValueError(f"{name}: accepted_issues and strand_starts must be lists of strings.")
        parse_starts(row.get("strand_starts", []))
    return rows


def _save(root, report):
    pending = root / ".batch.json.tmp"
    pending.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    pending.replace(root / "batch.json")


def add_repeat_commands(guidance, spec):
    if guidance["status"] == "THREEFOLD_DESIGN":
        guidance.update(
            condition="Use the repeat only if independent evidence supports one third per asymmetric unit.",
            command_base="prepared dataset directory; ORIGINAL.mtz denotes this row's original measured file",
            repeat_argv=["nasolve", "premr", "repeat", "--parts", "parts", "--centre", guidance["centre"],
                         "--body", guidance["representative_body"], "--out", "repeat.json"],
            prepare_argv=["nasolve", "premr", "prepare", "--parts", "parts", "--asu-repeat", "repeat.json",
                          "--observed-mtz", "ORIGINAL.mtz", "--amplitudes", spec["amplitude"], spec["sigma"],
                          "--free-label", spec["free_label"], "--test-flag-value", str(spec["test_value"]),
                          "--out", "repeat-search"],
        )


def _prepare_row(spec, row, base, root, coot):
    folder = root / "datasets" / spec["id"]
    folder.mkdir()
    layout, parts, search = (folder / name for name in ("layout", "parts", "search"))
    paths = {key: base / spec[key] for key in _inputs(spec)}
    digests = row["input_sha256"]

    row["stage"] = "layout"
    target = layout / "target.txt"
    if "layout" in spec:
        layout.mkdir()
        shutil.copyfile(paths["target"], target)
        shutil.copyfile(paths["layout"], layout / "layout.json")
        if physical_centre(target, layout / "layout.json", axes=spec["axes"]) != spec["centre"]:
            raise ValueError("The declared centre differs from the strand traversing all three arms.")
    else:
        write_layout(paths["target"], paths["drawing"], layout, spec["axes"], spec["five_prime"],
                     parse_starts(spec.get("strand_starts", [])), spec.get("accepted_issues", []))
    source = "layout" if "layout" in spec else "drawing"
    if file_sha256(target) != digests["target"] or file_sha256(layout / f"{source}.json") != digests[source]:
        raise ValueError("The captured drawing, layout or ordered target changed during layout preparation.")

    row["stage"] = "parts"
    build_parts(target, layout / "layout.json", parts, coot)
    target, models, origin, sources = parts_search_inputs(parts, target=target)
    if origin["target_sha256"] != digests["target"] or origin[source + "_sha256"] != digests[source]:
        raise ValueError("The submitted parts differ from the declared design or target.")

    row["stage"] = "design_repeat"
    guidance = design_repeat_guidance(parts, centre=spec.get("centre"))
    add_repeat_commands(guidance, spec)
    row["design_repeat"] = guidance

    row["stage"] = "search"
    flags = OriginalFlags(spec["amplitude"], spec["sigma"], spec["free_label"], spec["test_value"])
    prepare_search(target, spec.get("target_copies", 1), models, None, search, parts_record=origin,
                   source_files=sources, observed_mtz=paths["observations"], free_flags=flags)
    row["stage"] = "verify"
    setup = verify_search(search, observed_mtz=paths["observations"])
    selected = setup["work_selection"]
    if selected["source_sha256"] != digests["observations"]:
        raise ValueError("The observed MTZ changed during batch preparation.")
    row.update(status="READY_FOR_PHASER", stage="verified", packet=search.relative_to(root).as_posix(),
               setup_sha256=file_sha256(search / "setup.json"), bodies=len(setup["bodies"]),
               work=selected["work"], withheld=selected["withheld"])


def prepare_batch(manifest: Path, out: Path, coot: Path | None = None) -> dict:
    """Run layout, ideal duplex construction and original-flag search preparation serially."""
    raw = manifest.read_bytes()
    jobs = _request(raw)
    # Creating a new root is the ownership claim, including for concurrent invocations.
    out.mkdir(parents=True, exist_ok=False)
    (out / "datasets").mkdir()
    (out / "request.json").write_bytes(raw)
    report = {"schema": "nasolve.premr-drawing-batch-result/1", "status": "IN_PROGRESS",
              "request": {"path": "request.json", "sha256": sha256(raw).hexdigest()},
              "datasets": [{"id": j["id"], "status": "PENDING", "stage": "inputs"} for j in jobs]}
    # Bind every declared file before any case starts external construction.
    source_hashes = {}
    for job, row in zip(jobs, report["datasets"], strict=True):
        try:
            row["input_sha256"] = {}
            for key in _inputs(job):
                path = (manifest.parent / job[key]).resolve()
                if path not in source_hashes:
                    source_hashes[path] = file_sha256(path)
                row["input_sha256"][key] = source_hashes[path]
        except (OSError, RuntimeError) as exc:
            row.update(status="REVIEW", reason=str(exc) or type(exc).__name__)
    _save(out, report)
    for job, row in zip(jobs, report["datasets"], strict=True):
        if row["status"] == "REVIEW":
            continue
        row["status"] = "PREPARING"
        _save(out, report)
        try:
            _prepare_row(job, row, manifest.parent, out, coot)
        except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
            row.update(status="REVIEW", reason=str(exc) or type(exc).__name__)
        _save(out, report)
    report["status"] = "REVIEW" if any(r["status"] == "REVIEW" for r in report["datasets"]) else "PREPARED"
    _save(out, report)
    return report


def show_repeat_option(row, packet):
    """Show the drawing alternative separately from the prepared whole composition."""
    if row["status"] != "READY_FOR_PHASER":
        return
    guidance = row.get("design_repeat") or {}
    status = guidance.get("status")
    if status == "OUTSIDE_TRIANGLE_SCOPE":
        return
    if status == "NO_THREEFOLD_DESIGN":
        print(f"  {row['id']} · {status} · {guidance['reason']}")
    elif status == "THREEFOLD_DESIGN":
        print(f"  {row['id']} · {status} · {guidance['repeat_nucleotides']} of "
              f"{guidance['whole_nucleotides']} nucleotides per repeat. {guidance['condition']}")
        from .pre_mr_repeat import check_repeat_parent

        print("  The campaign keeps all three duplexes. A one-arm search is a separate choice.")
        if file_sha256(packet / "setup.json") != row["setup_sha256"]:
            raise ValueError(f"Changed duplex search for {row['id']}.")
        setup = verify_search(packet)
        try:
            check_repeat_parent(setup)
        except ValueError as exc:
            print(f"  {setup['observations']['space_group']} · One-repeat preparation unavailable. {exc}")
            return
        print("  If the ASU contains one repeat, use the same working data to prepare it separately.")
        print("  " + shlex.join(["nasolve", "premr", "prepare-repeat", str(packet.resolve()),
                                  "--centre", guidance["centre"], "--out", row["id"] + "-repeat"]))
    else:
        print(f"  {row['id']} · Threefold design unmeasured in this preparation.")
