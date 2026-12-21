"""Rebuild the fixed 899 training hypothesis from its original public exercise.

The bend, centre start and three registers were learned on this crystal. No
template coordinates, solved poses, previous fits or private files are inputs.
"""
from __future__ import annotations

import json
from pathlib import Path

from .model_assessment import file_sha256
from .pre_mr_reflections import OriginalFlags, select_work

ORIGINAL = {
    "drawing.json": "d9cc4cff5c39ff6c455ba9d2b437392fc0e5cbc948134aa2d3f1806a84fd5a85",
    "9N.mtz": "086f518cb6f4eef69ead41ae1637e7325de6d4e5863ec56ef1afecc85a2be17f",
}
AXES = "BDF"
# In physical target B,D,F order. Reversed host tracks with positive steps
# counted along each *host*. Each image, including its lattice translation,
# must be recovered from the fresh pose by the usual oxygen-span search.
REGISTER = (("F", True, 6), ("B", True, 5), ("D", True, 7))


def _fasta(raw):
    strands = json.loads(raw)["strands"]
    return "".join(f">{s['chain']}\n{s['sequence']}\n" for s in strands)


def prepare(inputs: Path, out: Path):
    """Expose only the original work amplitudes to the placement and fit."""
    for name, digest in ORIGINAL.items():
        if not (inputs / name).is_file() or file_sha256(inputs / name) != digest:
            raise ValueError(f"Use the original examples/899/inputs/{name}.")
    raw = (inputs / "drawing.json").read_bytes()
    proof = select_work(inputs / "9N.mtz", OriginalFlags("F", "SIGF", "FreeR_flag", 0),
                        destination=out / "work.mtz")
    if (proof["source_sha256"], proof["work"], proof["withheld"]) != (ORIGINAL["9N.mtz"], 2228, 136):
        raise ValueError("The original 9N work and test membership could not be verified.")
    (out / "drawing.json").write_bytes(raw)
    (out / "target.fa").write_text(_fasta(raw), encoding="ascii")
    read_plan(out)
    return proof


def read_plan(folder):
    from .pre_mr_drawing import compile_layout
    from .pre_mr_parts import plan_duplexes
    from .pre_mr_stitch import _paired_slots
    from .pre_mr_trace import triangle

    path, target = folder / "drawing.json", folder / "target.fa"
    raw = path.read_bytes()
    if file_sha256(path) != ORIGINAL[path.name] or target.read_bytes() != _fasta(raw).encode("ascii"):
        raise ValueError("The original drawing or the G1 target has changed.")
    strands = {s["chain"]: s["sequence"] for s in json.loads(raw)["strands"]}
    card = compile_layout(target, strands, raw, list(AXES), "hydroxyl", {"G": 1}, ["duplicate-label"])
    plans = plan_duplexes(strands, list(AXES), card["pair_runs"])
    return plans, triangle(strands, plans, {"G": 1}), sorted(_paired_slots(plans).items())


def _bend(sites):
    """Carry each rung with a circular axis, preserving its internal frame."""
    import numpy as np
    from scipy.spatial.transform import Rotation

    sugars = {key: atoms["C1'"] for key, atoms in sites.items()}
    midpoints = np.array([(sugars["A", i] + sugars["B", i]) / 2 for i in range(3, 22)])
    steps = np.arange(-9, 10, dtype=float)
    centre = midpoints.mean(0)
    slope = steps @ (midpoints - centre) / (steps @ steps)
    rise = np.linalg.norm(slope)
    axis = slope / rise
    across = sugars["A", 12] - sugars["B", 12]
    u = across - axis * (across @ axis)
    u /= np.linalg.norm(u)
    normal = np.cross(axis, u)
    curvature = np.radians(-35.) / (18 * rise)
    for (_, slot), atoms in sites.items():
        z = (slot - 12) * rise
        theta = curvature * z
        rotate = Rotation.from_rotvec(normal * theta).as_matrix()
        new = centre + (np.sin(theta) * axis + (1 - np.cos(theta)) * u) / curvature
        for name, point in atoms.items():
            atoms[name] = new + rotate @ (point - centre - z * axis)


def _probe(plan, template):
    """Use distinct fragment chains and encode the drawing address in resid."""
    import numpy as np

    from .junction_population_reference import _BASE_ATOMS
    from .pre_mr_parts import _atoms, _required_atoms, _xyz, within_body_link

    raw = _atoms(template, "A" + plan["template"] + "T")
    sites, positions = {}, {}
    for s in plan["sites"]:
        side, slot = s["side"], s["slot"]
        address = s["strand"], s["position"]
        i = slot if side == "A" else len(plan["template"]) + 1 - slot
        rows = raw[side, i + 1]
        if rows.keys() != _required_atoms(s["base"], 2):
            raise ValueError(f"Unexpected Coot atoms at {address}.")
        sites[side, slot] = {name: np.array(_xyz(row)) for name, row in rows.items()
                             if name in _required_atoms(s["base"], address[1])}
        positions[address] = s["base"], sites[side, slot]
    _bend(sites)
    centre = np.mean([p for atoms in sites.values() for p in atoms.values()], axis=0)
    backbone = "P OP1 OP2 O5' C5' C4' O4' C3' O3' C2' C1'"
    serial, fragment, previous = 0, 0, None
    rows = []
    for c, i in sorted(positions, key=lambda x: (x[0] != plan["axis"], *x)):
        base, atoms = positions[c, i]
        if previous != (c, i - 1):
            if previous:
                rows.append("TER")
            fragment += 1
        elif not within_body_link(np.linalg.norm(positions[previous][1]["O3'"] - atoms["P"])):
            raise ValueError(f"The bent fragment broke at {c}{i}.")
        previous = c, i
        for name in (backbone + " " + _BASE_ATOMS[base]).split():
            if name in atoms:
                serial += 1
                xyz = "".join(f"{x:8.3f}" for x in atoms[name] - centre)
                number = (ord(c) - 64) * 100 + i
                rows.append(f"ATOM  {serial:5d}  {name:<3}  D{base} {chr(64 + fragment)}{number:4d}"
                            f"    {xyz}  1.00 40.00          {name[0]:>2}")
    return "\n".join([*rows, "TER", "END", ""])


def build_probes(folder, coot):
    from .pre_mr_parts import _templates

    plans, _, _ = read_plan(folder)
    work = folder / "templates"
    work.mkdir()
    _templates(work, [{"template": "A" + p["template"] + "T"} for p in plans], coot)
    for i, plan in enumerate(plans, 1):
        text = _probe(plan, work / f"template-{i}.pdb")
        (folder / (plan["axis"] + ".pdb")).write_text(text, encoding="ascii")


def search_recipe():
    # One fixed-hand demonstration. Keep the ordinary search purges enabled,
    # even when saving alternatives (unlike the broad teaching rank survey).
    lines = [
        "phaser {", "  mode = MR_AUTO", '  hklin = "work.mtz"', "  labin = F,SIGF",
        "  chain_type = dna", '  crystal_symmetry.space_group = "P 65"',
        "  composition {", "    chain {", "      chain_type = na", "      comp_type = nres",
        "      nres = 126", "      num = 1", "    }", "  }",
    ]
    for axis in AXES:
        lines.extend(["  ensemble {", f"    model_id = rod{axis}", "    use_hetatm = False",
                      "    coordinates {", f'      pdb = "{axis}.pdb"', "      rmsd = 1.0",
                      "    }", "  }"])
    for axis in AXES:
        lines.extend(["  search {", f"    ensembles = rod{axis}", "    copies = 1", "  }"])
    lines.extend(['  output_dir = "."', "  keywords {", '    sgalternative.select = "none"',
                  "    topfiles = 4", "    tncs.use = False", "    tncs.rlist_add = True",
                  "    purge_rnp.enable = True", "    purge_translation.enable = True",
                  "    general {", "      jobs = 1", '      root = "PHASER"', "    }",
                  "  }", "}", ""])
    return "\n".join(lines)


def _read_pose(folder, design):
    import gemmi
    import numpy as np

    from .pre_mr_pose import checked_rigid_transform, heavy_atoms_from_pdb
    from .pre_mr_reflections import indexed_amplitudes

    model = folder / "PHASER.1.pdb"
    if not model.is_file() or not (folder / "PHASER.1.mtz").is_file():
        raise ValueError("No complete first placement. Keep the Phaser log for review.")
    parent = gemmi.read_structure(str(model))
    saved = gemmi.read_mtz_file(str(folder / "PHASER.1.mtz"))
    work = gemmi.read_mtz_file(str(folder / "work.mtz"))
    if (saved.spacegroup.number != 170 or parent.find_spacegroup() != work.spacegroup
            or work.spacegroup != saved.spacegroup
            or any(not work.cell.approx(cell, 0.001) for cell in (saved.cell, parent.cell))
            or saved.nreflections != 2228
            or indexed_amplitudes(saved, "F", "SIGF") != indexed_amplitudes(work, "F", "SIGF")):
        raise ValueError("The written hand, cell or measured amplitudes differ from the working data.")

    labels, original = {}, {}
    for (chain, number, ins, base, atom, _), xyz in heavy_atoms_from_pdb(model.read_bytes()).items():
        strand, index = divmod(number, 100)
        site = chr(64 + strand), index
        atoms = original.setdefault(site, {})
        if (ins or site not in design.slots or base != "D" + design.strands[site[0]][index - 1]
                or labels.setdefault(site, (chain, number)) != (chain, number) or atom in atoms):
            raise ValueError("Ambiguous or mislabelled residue in the first placement.")
        atoms[atom] = np.array(xyz)
    if original.keys() != design.slots.keys():
        raise ValueError("Phaser must write every nucleotide of all three duplexes exactly once.")
    for axis in AXES:
        before = heavy_atoms_from_pdb((folder / f"{axis}.pdb").read_bytes())
        matched = []
        for (_, number, _, _, name, _), xyz in before.items():
            matched.append(original[(chr(64 + number // 100), number % 100)].get(name))
        if any(p is None for p in matched) or len(matched) != sum(
                len(original[key]) for key, slot in design.slots.items() if slot[0] == axis):
            raise ValueError("Phaser changed the heavy-atom inventory of a search body.")
        checked_rigid_transform(np.array(list(before.values())), np.array(matched))
    return parent, labels, original


def _assignments(folder):
    from . import pre_mr_trace_images as images

    plans, design, pairs = read_plan(folder)
    parent, labels, original = _read_pose(folder, design)
    crystal = images.Crystal(parent.cell.parameters, parent.spacegroup_hm)
    points = {design.slots[key]: atoms for key, atoms in original.items()}
    repeats = {a: crystal.continuation(a, design.length, points)[0][1] for a in AXES}
    choices = images.solve(design, points, crystal, repeats)
    return plans, design, pairs, parent, labels, original, crystal, points, repeats, choices


def shortlist(rows, capacity=3):
    """Use the same anchored distance ties and directed paths as premr shortlist."""
    from .pre_mr_cut_order import ANGSTROM_TIE, _ranks, _score

    scores = [_score(dict(row, shell_cc=None)) for row in rows]
    ranked = _ranks(scores, "rms", ANGSTROM_TIE, 1)
    if len(ranked) != len(rows) or not rows:
        raise ValueError("The full six-span ranking is unavailable. Inspect the placement.")
    distinct = {}
    for row in ranked:
        distinct.setdefault(row["register"], row)
    order = list(distinct.values())
    if len(order) > capacity and order[capacity]["rms_rank"] == order[capacity-1]["rms_rank"]:
        raise ValueError("A reach tie crosses the three-register limit. Inspect the saved scores.")
    return [row["id"] for row in order[:capacity]]


def offers(folder):
    """Infer opposing sugars from ideal guides on the observed phosphorus paths."""
    from .pre_mr_parts import _atoms, _xyz
    from .pre_mr_shortlist import _label, _reach, _tracks
    from .pre_mr_cut_order import physical
    from .pre_mr_trace import _evaluate

    plans, design, _, _, labels, original, crystal, points, repeats, choices = _assignments(folder)
    positions = {_label(labels[k]): v for k, v in original.items()}
    edges = [(_label((c, i)), _label((c, i+1))) for c, i in design.donors]
    tracks = _tracks(design)
    guide = {}
    for index, plan in enumerate(plans, 1):
        template = folder / f"templates/template-{index}.pdb"
        atoms = _atoms(template, "A" + plan["template"] + "T")
        for site in plan["sites"]:
            side, slot = site["side"], site["slot"]
            i = slot if side == "A" else len(plan["template"]) + 1 - slot
            guide[plan["axis"], side, slot] = _xyz(atoms[side, i+1]["P" if side == "A" else "C1'"])
    rows = []
    for n, (span, arms) in enumerate(choices, 1):
        trial = _evaluate(design, labels, points, crystal, repeats, arms)
        hosts = {s["physical"]: (s["written"], s["operator"]) for s in trial["sites"]}
        spans, counts = _reach(design, guide, positions, hosts, crystal)
        key, links = physical(hosts, edges, tracks)
        rows.append(dict(id=n, register=key, spans=spans, phosphorus=counts, links=links,
                         hosts=trial["hosts"], longest_oxygen_span=span))
    return rows


def connected_trial(folder, destination, choice=None):
    """Recover the unique taught assignment or the named automatic hypothesis."""
    import gemmi

    from .pre_mr_trace import _evaluate
    from .pre_mr_trace_cuts import _construct

    _, design, pairs, parent, labels, original, crystal, points, repeats, choices = _assignments(folder)
    if choice is None:
        matching = [arms for _, arms in choices
                    if tuple((a.host, a.reverse, a.phase) for a in arms) == REGISTER]
    else:
        matching = [arms for i, (_, arms) in enumerate(choices, 1) if i == choice]
    if len(matching) != 1:
        raise ValueError("The first placement does not uniquely support the selected register. "
                         "Inspect the placement before attempting chemistry.")
    trial = _evaluate(design, labels, points, crystal, repeats, matching[0])
    result = _construct(destination, parent, design, labels, original,
                        dict(trial, rotation_degrees=0, step=0), crystal)
    model = gemmi.read_structure(str(destination / "unrepaired.cif"))
    model.write_pdb(str(destination / "unrepaired.pdb"))
    (destination / "pairs.json").write_text(json.dumps(pairs, indent=1) + "\n")
    return {**result, "assignments": len(choices), "hosts": trial["hosts"],
            "crossings": trial["crossings"], "changed_letters": trial["changed_letters"]}
