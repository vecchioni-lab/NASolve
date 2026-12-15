"""Use one camera and output policy for both repeat viewers."""
from importlib.resources import files
import json

from .pre_mr_pose import report_bytes, write_new_outputs


def _page(report, kind):
    template = files("nasolve").joinpath(f"data/repeat-{kind}.html").read_text(encoding="utf-8")
    scene = files("nasolve").joinpath("data/repeat-scene.js").read_text(encoding="utf-8").rstrip()
    # Empty extension points preserve previously installed comparison pages byte for byte.
    review = kind == "review"
    scene = scene.replace("/*__UNDERLAY__*/", " ghost(view,project,line);\n" if review else "")
    scene = scene.replace("/*__PICK__*/", " picks(view,project,dot);\n" if review else "")
    template = template.replace("__REPEAT_SCENE__", scene)
    if review:
        extra = ""
        if "fixed_C1" in report["limits"]:
            extra = files("nasolve").joinpath("data/repeat-reach.js").read_text(encoding="utf-8")
        if "stitch" in report["limits"]:
            extra += files("nasolve").joinpath("data/repeat-stitch.js").read_text(encoding="utf-8")
        template = template.replace("__REACH_VIEW__", extra)
    data = json.dumps(report, ensure_ascii=True, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    return template.replace("__REPEAT_DATA__", data).encode("utf-8")


def publish(directory, report, kind, check):
    outputs = [(directory / f"{kind}.json", report_bytes(report)), (directory / "index.html", _page(report, kind))]
    if check:
        if any(path.is_symlink() or path.read_bytes() != raw for path, raw in outputs):
            source = "the two checked searches" if kind == "comparison" else "the checked expansion and trials"
            raise ValueError(f"The {kind} differs from {source} or the installed viewer.")
    else:
        directory.mkdir()
        try:
            write_new_outputs(outputs)
        except BaseException:
            if not any(directory.iterdir()):
                directory.rmdir()
            raise
    return report
