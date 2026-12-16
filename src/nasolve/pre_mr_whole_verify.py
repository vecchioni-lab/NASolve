"""Replay the ordered drawing, rigid placement and native writer from local packet members."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .model_assessment import file_sha256
from .pre_mr_parts import _layout
from .pre_mr_whole_input import physical_design
from .topostitch_inspect import _unique_object


def read_record(path):
    return json.loads(path.read_bytes(), object_pairs_hook=_unique_object)


def verify_members(root, record):
    for name, digest in record["files"].items():
        if not isinstance(name, str):
            raise ValueError("Require a relative packet member name")
        ref = Path(name)
        if not ref.parts or ref.is_absolute() or ".." in ref.parts or (root/ref).resolve() != root/ref:
            raise ValueError("The whole-body packet contains a redirected or escaping member")
        if not (root/ref).is_file() or file_sha256(root/ref) != digest:
            raise ValueError(f"Missing or changed whole-body packet member {name}")
    sources = record.get("sources", {})
    if set(sources) not in ({"design","target"}, {"design","target","layout_order"}):
        raise ValueError("Missing or unrecognized whole-body design sources")
    for role, ref in sources.items():
        if not isinstance(ref, dict) or ref.get("sha256") != record["files"].get(ref.get("path")):
            raise ValueError(f"Cannot authenticate the recorded {role} source")
        path = root / ref["path"]
        if path.stat().st_size != ref["bytes"]:
            raise ValueError(f"The recorded size of the {role} source differs")


def replay_register(root, record, register, *, held=False):
    sources = record["sources"]
    design = root / sources["design"]["path"]
    target = root / sources["target"]["path"]
    axes = register.get("axes", read_record(design).get("axes"))
    centre = register["centre"]
    starts = {} if held else {centre:register["centre_start"]}
    original_order = root / sources["layout_order"]["path"] if "layout_order" in sources else None
    accepted = register.get("accepted_issues")
    if accepted is None:
        compiled = root / "ordered-layout/layout.json"
        accepted = read_record(compiled)["drawing"]["accepted_issues"] if compiled.exists() else []
    with TemporaryDirectory(prefix="nasolve-whole-replay-") as temporary:
        temp = Path(temporary)
        replayed = physical_design(temp,design,target,axes,centre,starts,original_order,accepted,"hydroxyl")
        if held:
            if (replayed.get("status")!="HELD_REGISTER" or replayed["centre"]!=centre
                    or replayed["compatible_centre_starts"]!=register["compatible_centre_starts"]):
                raise ValueError("The declared ambiguous centre cut disagrees with the ordered drawing")
            return None
        fields = ("sources","centre","axes","centre_start","compatible_centre_starts","sites",
                  "paired_sites","ordered_sequences","physical_five_prime")
        if "terminal_overhangs" in register:
            fields += ("terminal_overhangs",)
        if any(replayed.get(key)!=register.get(key) for key in fields):
            raise ValueError("The written site register cannot be reproduced from the drawing and physical strands")
        return _layout(temp/"physical/target.txt",temp/"physical/layout.json")


def checked_placements(keys, coordinates, rods, sites):
    """Confirm each placed atom from a single proper transform of its canonical rod."""
    import numpy as np
    from .pre_mr_pose import checked_rigid_transform

    transforms = {}
    for axis in sorted(set(rods.values())):
        selected = [i for i,k in enumerate(keys) if rods[k[:2]]==axis]
        written = np.array([sites[k[:2]][k[2]] for k in (keys[i] for i in selected)])
        rotation,translation,errors = checked_rigid_transform(coordinates[selected],written)
        transforms[axis] = {"atoms":len(selected), "max_error_A":float(errors.max()),
                            "rotation":rotation.tolist(), "translation_A":translation.tolist()}
    return transforms
