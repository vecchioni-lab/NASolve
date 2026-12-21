"""Publish or verify the advisory trace, retaining the checked run as source of truth."""

from __future__ import annotations

import json

from .pre_mr_pose import check_pose_destination, report_bytes, write_new_outputs
from .report_brand import report_template


def _files(args):
    path = args.out or args.check
    if path is None:
        return []
    suffix = path.suffix.lower()
    if suffix not in (".html", ".json"):
        raise ValueError("Choose a .json or .html filename for the path report.")
    files = [path.with_suffix(".json"), path] if suffix == ".html" else [path]
    for file in files:
        if file.resolve().is_relative_to(args.packet.resolve(strict=True)):
            raise ValueError("Keep path reports outside the source packet.")
        if args.out:
            check_pose_destination(file, args.packet)
        elif file.is_symlink() or not file.is_file():
            raise ValueError(f"Missing original path report file {file}.")
    return files


def _save_or_check(report, files, check):
    outputs = [(files[0], report_bytes(report))]
    if len(files) == 2:
        page = report_template("premr-paths.html")
        # Keep previous HTML replays byte-identical when an option is absent.
        for field, panel in (("project_reach", "projected reach"), ("step_axes", "step axes")):
            if not report.get(field):
                before, _, rest = page.partition(f" // BEGIN {panel}\n")
                _, end, after = rest.partition(f" // END {panel}\n")
                if not end:
                    raise ValueError(f"Missing {panel} section in the junction path template.")
                page = before + after
        scope = "the chosen duplexes" if report.get("step_axes") else "all three duplexes"
        page = page.replace("__STEP_SCOPE__", scope)
        data = json.dumps(report, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c")
        outputs.append((files[1], page.replace("__PATHS__", data, 1).encode("utf-8")))
    if check:
        for path, data in outputs:
            if path.read_bytes() != data:
                raise ValueError(f"{path} differs from this replay. Check the inputs, version and trace options.")
    else:
        write_new_outputs(outputs)


def command(args):
    from .pre_mr_trace import trace_junctions

    files = _files(args)
    report = trace_junctions(args.packet, args.run, args.rank, observed_mtz=args.observed_mtz,
                             cuts=args.cuts, minimum=args.minimum, along=args.step_along,
                             score_work=args.score_work, reach_first=args.reach_first, topology="explore",
                             all_paths=args.all_paths, project_reach=args.project_reach, step_axes=args.step_axis)
    if files:
        _save_or_check(report, files, args.check is not None)
        print(("Verified " if args.check else "Saved ") + " and ".join(map(str, files)))
    print(f"Run {args.run}, rank {args.rank}, {report['source']['map_frame']['space_group']}. "
          f"Walk {' → '.join(report['axes'])} → {report['axes'][0]} in the next image.")
    print("Drawn centre opening " + " → ".join(report["centre_opening_drawing"]) + ". "
          + ("Original observations rechecked." if report["original_rechecked"]
             else "Original observations were not rechecked."))
    print("Paired positions between junctions: " +
          ", ".join(f"{a} {j-i}" for a, (i, j) in report["intervals"].items()))
    if report.get("step_axes"):
        print("Drawing axes to step " + ", ".join(report["step_axes"]) + f" (±1 along the {args.step_along}).")
    print("Nearest axial copies, before assigning junctions:")
    for axis, images in report["axial_images"].items():
        best = images[0]
        print(f"  {axis}  {best['operator']}  RMS error {best['rms_A']:.2f} Å, "
              f"longest axial O3′–O5′ {max(best['distances_A'][:2]):.2f} Å")
    for kind, n in report["counts"].items():
        row = next((p for p in report["paths"] if p["kind"] == kind), None)
        detail = (f". Smallest worst span error {row['worst_A']:.3f} Å. "
                  f"One path returns by {row['return']}, power {row['power']} gives {row['after']}."
                  if row else "")
        print(f"  {kind} {n}{detail}")
        if row and report.get("project_reach") and row.get("views"):
            p = row["views"][1]["projected_reach"]
            result = f'{p["rms_A"]:.3f} Å RMS' if p["rms_A"] is not None else p["reason"]
            print(f'    Predicted C1′ spans, unshifted path {row["id"]}. {result}')
            for a, fit in p["markers"].items():
                if fit["rms_A"] is not None:
                    print(f'      {a}  {p["support"][a]}/{report["arm_length"]-2} P markers, '
                          f'fit RMS {fit["rms_A"]:.2f} Å')
    if not report["paths"]:
        print("No compatible six-span path in the window. Two-face counts by middle axis "
              f"({', '.join(report['axes'])}), third face untested:")
        for row in report["support"]:
            print(f"  {' '.join(row['hosts'])}  {row['two_faces']}")
    for warning in report["warnings"]:
        print(warning)
    print("Geometry for review only. No physical closure inferred, no model selected or written.")
    return 0 if report["paths"] else 2
