"""Compare an intact drawing repeat and its bent sibling after two numbered searches."""
from __future__ import annotations

from hashlib import sha256
from importlib.resources import files
import json
from pathlib import Path

from .pre_mr_assembly import physical_strands
from .pre_mr_pose import check_pose_destination, read_written_poses, report_bytes, write_new_outputs
from .pre_mr_repeat_geometry import dna_reach_limits, measure_rank
from .run_context import resolve_artifact_path


def _record(packet, ref):
    path = resolve_artifact_path(ref, packet)
    if path is None:
        raise ValueError("The comparison needs all checked records inside the supplied search folders.")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != ref["sha256"]:
        raise ValueError("A search record changed during the comparison.")
    return json.loads(raw)


def _signed_indices(packet, ref):
    """Distinguish literal signed row equality from the native symmetry-equivalent comparison."""
    import gemmi
    from .model_assessment import file_sha256

    path = resolve_artifact_path(ref, packet)
    if path is None:
        raise ValueError("A submitted or written reflection table is missing from its packet.")
    table = gemmi.read_mtz_file(str(path))
    if file_sha256(path) != ref["sha256"]:
        raise ValueError("A reflection table changed while measuring its index set.")
    return {tuple(row) for row in table.make_miller_array().tolist()}


def _sibling(packet, number, observed_mtz, *, bent):
    run, poses = read_written_poses(packet, number, observed_mtz=observed_mtz)
    first = poses[0]
    if "asu_repeat" not in first or "paired_core" in first or len(first["bodies"]) != 1:
        raise ValueError("Both searches must use one complete --asu-repeat arm.")
    if ("bent_bodies" in first) != bent:
        raise ValueError("Supply the original repeat first and its --bent-body search second.")
    for field in ("phenix_version", "phaser_version"):
        version = run.get(field)
        if not isinstance(version, str) or version.strip().lower() in ("", "unknown"):
            raise ValueError("A matched comparison needs recorded Phenix and Phaser versions. "
                             "Inspect an individual rank with premr pose --repeat-orbits.")
    setup = _record(packet, first["setup"])
    request = _record(packet, run["request"])
    arm = first["asu_repeat"]["body"]
    parent = first["bodies"][0]["model"]["sha256"]
    if bent:
        parent = first["sources"][f"parent-{arm}.pdb"]["sha256"]
    count = first["observations"]["count"]
    indices = _signed_indices(packet, first["work_mtz"])
    for pose in poses:
        frame = pose["map_frame"]
        support = frame["work_observations"]
        if (not frame["same_input_cell"] or not frame["same_input_setting"] or frame["reflections"] != count
                or support.get("status") != "EXACT" or support.get("matching") != count
                or support.get("submitted") != count):
            raise ValueError("Every written rank needs the original cell, setting and exact working observations.")
        pose["same_signed_indices"] = indices == _signed_indices(packet, pose["map"])
    # Bind both the preparation and the effective settings submitted by the numbered launcher.
    controls = {
        "common_setup": {k: v for k, v in setup.items() if k not in
                         ("schema", "sources", "bent_bodies", "bodies")},
        "original_model": parent,
        "sources": {k: first["sources"][k] for k in ("parts.json", "layout.json", "repeat.json")},
        "request": {k: v for k, v in request.items() if k not in ("run", "setup_sha256")},
        "submitted_sha256": run["parameters"]["sha256"],
        "phenix_version": run["phenix_version"], "phaser_version": run["phaser_version"],
    }
    return controls, run, poses


def _role(packet, run, poses, strands, reach):
    fields = ("rank", "tfz", "llg", "score_kind")
    first = poses[0]
    return {**{key: first[key] for key in ("run", "setup", "result", "target", "sources", "work_mtz")},
            "request": run["request"], "parameters": run["parameters"],
            "native_solution_count": run["native_solution_count"],
            "summary_only": [{k: row[k] for k in fields} for row in run["summary_only"]],
            "unprinted_ranks": run.get("unprinted_ranks"),
            "ranks": [measure_rank(packet, pose, strands, reach) for pose in poses]}


def _comparison(straight, bent, straight_run, bent_run, observed_mtz):
    original, left, a = _sibling(straight, straight_run, observed_mtz, bent=False)
    variant, right, b = _sibling(bent, bent_run, observed_mtz, bent=True)
    if original != variant:
        raise ValueError("Match the original arm, design, work data, search settings, budget and software.")
    common = original["common_setup"]
    arm = common["asu_repeat"]["body"]
    receipt = _record(bent, b[0]["sources"][f"bend-{arm}.json"])
    motion = {k: v for k, v in receipt["motion"].items() if k != "recipe"}
    motion.update(axis=receipt["body"]["axis"], maximum_A=receipt["maximum_written_shift_A"],
                  C1_rms_A=receipt["C1_RMS_shift_A"], original_model_sha256=original["original_model"],
                  bent_model_sha256=receipt["model_sha256"])
    strands = physical_strands(straight, a[0])
    reach = dna_reach_limits()
    work = {**common["observations"], "sha256": common["work_mtz"]["sha256"],
            "original_flags_rechecked": observed_mtz is not None}
    return {
        "schema": "nasolve.pre-mr-repeat-comparison/1",
        "comparison_scope": "placement_and_reconstruction_review",
        "anchors": {"straight": "supplied original packet", "bent": "supplied bent packet"},
        "work": work, "repeat": common["asu_repeat"], "strands": strands, "motion": motion,
        "settings": original["request"], "submitted_sha256": original["submitted_sha256"],
        "phenix_version": original["phenix_version"], "phaser_version": original["phaser_version"],
        "limits": {"O3_P_range_A": [1.25, 2.10], "short_below_A": 2.2, "severe_below_A": 1.2,
                   "backbone_reach": reach},
        "straight": _role(straight, left, a, strands, reach),
        "bent": _role(bent, right, b, strands, reach),
    }


def _page(report):
    template = files("nasolve").joinpath("data/repeat-comparison.html").read_text(encoding="utf-8")
    data = json.dumps(report, ensure_ascii=True, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    return template.replace("__REPEAT_DATA__", data).encode("utf-8")


def compare_repeats(straight, bent, straight_run, bent_run, directory, *, check=False, observed_mtz=None):
    straight, bent = (Path(p).resolve(strict=True) for p in (straight, bent))
    directory = Path(directory)
    if not check:
        for packet in (straight, bent):
            check_pose_destination(directory, packet)
    report = _comparison(straight, bent, straight_run, bent_run, observed_mtz)
    outputs = [(directory / "comparison.json", report_bytes(report)), (directory / "index.html", _page(report))]
    if check:
        if any(path.is_symlink() or path.read_bytes() != raw for path, raw in outputs):
            raise ValueError("The comparison differs from the two checked searches or the installed viewer.")
    else:
        directory.mkdir()
        try:
            write_new_outputs(outputs)
        except BaseException:
            if not any(directory.iterdir()):
                directory.rmdir()
            raise
    return report
