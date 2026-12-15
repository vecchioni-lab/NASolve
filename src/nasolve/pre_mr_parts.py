"""Build unplaced B-DNA search bodies from reviewed pairs of physical design sites."""

from __future__ import annotations

from collections import defaultdict
import json
from hashlib import sha256
import math
import os
import shutil
from pathlib import Path
import string
import subprocess
import tempfile

from .automr_input import read_sequence_file
from .config import load_config
from .coot_runtime import discover_coot, installation_from_candidate
from .junction_population_reference import _BACKBONE, _BASE_ATOMS
from .model_assessment import file_sha256
from .run_context import artifact_reference

_COMPLEMENT = dict(zip("ACGT", "TGCA"))
_P = {"P", "OP1", "OP2"}
_SEARCH_CHAINS = string.ascii_uppercase + string.ascii_lowercase + string.digits


def _span(span, strands, direction):
    if not isinstance(span, list) or len(span) != 3:
        raise ValueError("Each pair range needs [chain, first, last].")
    chain, first, last = span
    if (
        not isinstance(chain, str)
        or chain not in strands
        or any(type(i) is not int for i in (first, last))
    ):
        raise ValueError("Pair ranges must name a target strand and integer positions.")
    if not (1 <= first <= len(strands[chain]) and 1 <= last <= len(strands[chain])):
        raise ValueError("A pair range extends outside its physical strand.")
    if (last - first) * direction < 0:
        raise ValueError("List each pair run in ascending then antiparallel descending order.")
    return [(chain, i) for i in range(first, last + direction, direction)]


def plan_duplexes(strands, axes, runs):
    """Each physical position gets one body, one duplex side and one template position."""
    if (
        not isinstance(axes, list)
        or not axes
        or any(not isinstance(c, str) or c not in strands for c in axes)
        or len(set(axes)) != len(axes)
    ):
        raise ValueError("Declare distinct axis chains belonging to this design.")
    if any(not s or set(s) - _COMPLEMENT.keys() for s in strands.values()):
        raise ValueError("The ideal B-DNA constructor supports canonical A, C, G and T.")
    if not isinstance(runs, list) or not runs:
        raise ValueError("Supply the reviewed antiparallel pair runs.")
    placed = {(axis, i): (axis, "A", i) for axis in axes for i in range(1, len(strands[axis]) + 1)}
    paired = set()
    for run in runs:
        if not isinstance(run, list) or len(run) != 2:
            raise ValueError("Each pair run needs two ranges.")
        for a, b in zip(_span(run[0], strands, 1), _span(run[1], strands, -1), strict=True):
            if a[0] not in axes:
                a, b = b, a
            if a[0] not in axes or b[0] in axes:
                raise ValueError("A drawn pair must contain exactly one axis site.")
            if a in paired or b in placed:
                raise ValueError("Two drawn pairs claim the same physical nucleotide.")
            if _COMPLEMENT[strands[a[0]][a[1] - 1]] != strands[b[0]][b[1] - 1]:
                raise ValueError(f"The reviewed pair {a}–{b} is not complementary.")
            paired.update((a, b))
            placed[b] = (a[0], "B", a[1])

    for n, sequence in strands.items():
        positions = [i for i in range(1, len(sequence) + 1) if (n, i) in paired]
        if not positions or len(positions) != positions[-1] - positions[0] + 1:
            raise ValueError(f"Strand {n} has missing or interrupted pair assignments.")
        if n in axes:
            continue
        # Each dangling end extends only the duplex to which it is already tethered.
        for end, outside in (
            (positions[0], range(1, positions[0])),
            (positions[-1], range(positions[-1] + 1, len(sequence) + 1)),
        ):
            arm, side, slot = placed[n, end]
            for i in outside:
                placed[n, i] = (arm, side, slot + end - i)
        for i in range(1, len(sequence)):
            arm, _, slot = placed[n, i]
            next_arm, _, next_slot = placed[n, i + 1]
            if arm == next_arm and next_slot != slot - 1:
                raise ValueError(f"Discontinuous duplex register on strand {n} at {i}.")

    plans = []
    for axis in axes:
        slots = defaultdict(dict)
        for site, (arm, side, slot) in placed.items():
            if axis == arm:
                if side in slots[slot]:
                    raise ValueError("Two physical nucleotides overlap on one duplex side.")
                slots[slot][side] = site
        lo, hi = min(slots), max(slots)
        template, sites = [], []
        for i in range(lo, hi + 1):
            sides = slots.get(i)
            if not sides or (len(sides) == 2 and not set(sides.values()) <= paired):
                raise ValueError("The layout would introduce a gap or an undeclared pair.")
            for side, (chain, pos) in sides.items():
                sites.append(
                    {
                        "strand": chain,
                        "position": pos,
                        "side": side,
                        "slot": i - lo + 1,
                        "base": strands[chain][pos - 1],
                    }
                )
            chain, pos = sides.get("A", sides.get("B"))
            base = strands[chain][pos - 1]
            template.append(base if "A" in sides else _COMPLEMENT[base])
        plans.append(
            {
                "axis": axis,
                "template": "".join(template),
                "paired_count": sum(len(s) == 2 for s in slots.values()),
                "sites": sorted(sites, key=lambda s: (s["strand"], s["position"])),
            }
        )
    return plans


def _layout(target, layout_file, card=None):
    from .pre_mr_drawing import LAYOUT_SCHEMA, attached_drawing, compile_layout

    strands = read_sequence_file(target)
    if card is None:
        card = json.loads(layout_file.read_bytes())
    if (
        not isinstance(card, dict)
        or card.get("schema") not in ("nasolve.duplex-layout/1", LAYOUT_SCHEMA)
        or card.get("target_sha256") != file_sha256(target)
    ):
        raise ValueError("The duplex layout must identify this exact target sequence file.")
    fields = {"schema", "target_sha256", "physical_five_prime", "axes", "pair_runs"}
    if card["schema"] == LAYOUT_SCHEMA:
        evidence = card.get("drawing")
        raw = attached_drawing(layout_file, card)
        rebuilt = compile_layout(target, strands, raw, card.get("axes"), card.get("physical_five_prime"),
                                 evidence.get("declared_starts"), evidence.get("accepted_issues"))
        if card != rebuilt:
            raise ValueError("The reviewed layout differs from the original drawing and physical starts.")
    elif set(card) != fields:
        raise ValueError("Expected layout fields: " + ", ".join(sorted(fields)))
    if card.get("physical_five_prime") != "hydroxyl":
        raise ValueError("This constructor requires an explicit 5′ hydroxyl on every physical strand.")
    if any(len(c) != 1 or c not in _SEARCH_CHAINS or len(s) > 9999 for c, s in strands.items()):
        raise ValueError(
            "This PDB constructor requires single-character chain IDs and at most 9999 sites per strand."
        )
    return strands, plan_duplexes(strands, card.get("axes"), card.get("pair_runs"))


def _atoms(template, sequence):
    expected = {
        (chain, i): "D" + base
        for chain, seq in (("A", sequence), ("B", "".join(_COMPLEMENT[b] for b in reversed(sequence))))
        for i, base in enumerate(seq, 1)
    }
    atoms = defaultdict(dict)
    for row in template.read_text().splitlines():
        if row[:6] not in {"ATOM  ", "HETATM"}:
            continue
        name, element = row[12:16].strip(), row[76:78].strip()
        if element in {"H", "D"}:
            continue
        key = row[21], int(row[22:26])
        if (
            expected.get(key) != row[17:20].strip()
            or row[16] != " "
            or row[26] != " "
            or name in atoms[key]
            or element != name[:1]
            or not 0 < float(row[54:60]) <= 1
            or not all(math.isfinite(float(row[i : i + 8])) for i in (30, 38, 46))
        ):
            raise ValueError(
                f"Unexpected sequence, atom identity or coordinates in the Coot duplex at {key}."
            )
        atoms[key][name] = row
    if atoms.keys() != expected.keys():
        raise ValueError(
            "Coot did not return both complete template strands in the requested directions."
        )
    return atoms


def within_body_link(distance):
    """Broad O3′–P admission interval for an unplaced search body, in Å."""
    return 1.25 <= distance <= 2.10


def _required_atoms(base, physical_position):
    names = _BACKBONE.union(_BASE_ATOMS[base].split())
    return names if physical_position > 1 else names - _P


def _verify_written_body(path, plan, mapping):
    """Check actual atom/residue identities and physical end chemistry at PDB precision."""
    sites = {(mapping[s["strand"]], s["position"]): s["base"] for s in plan["sites"]}
    expected = {
        (chain, pos, "D" + base, atom)
        for (chain, pos), base in sites.items()
        for atom in _required_atoms(base, pos)
    }
    observed = set()
    for row in path.read_text(encoding="ascii").splitlines():
        if row[:6] not in {"ATOM  ", "HETATM"}:
            continue
        key = row[21], int(row[22:26]), row[17:20].strip(), row[12:16].strip()
        if (
            key in observed
            or key not in expected
            or row[16] != " "
            or row[26] != " "
            or row[76:78].strip() != key[3][:1]
            or not 0 < float(row[54:60]) <= 1
            or not all(map(math.isfinite, _xyz(row)))
        ):
            raise ValueError(f"Unexpected atom or physical register in {path.name}: {key}")
        observed.add(key)
    if observed != expected:
        raise ValueError(f"Incomplete physical atom inventory in {path.name}.")


def _xyz(row):
    return tuple(float(row[i : i + 8]) for i in (30, 38, 46))


def _write_body(template, plan, chain_ids, path):
    atoms = _atoms(template, plan["template"])

    def source_rows(site):
        pos = site["slot"] if site["side"] == "A" else len(plan["template"]) + 1 - site["slot"]
        allowed = _BACKBONE.union(_BASE_ATOMS[site["base"]].split())
        if pos == 1:
            allowed.add("OP3")
        return atoms[site["side"], pos], allowed

    path.write_text(_body_text(plan, chain_ids, source_rows), encoding="ascii")


def _body_text(plan, chain_ids, source_rows):
    """Retain the physical register, chemical ends and within-body links for either coordinate source."""
    lines = []
    previous = None
    previous_o3 = None
    serial = 0
    for s in plan["sites"]:
        chain, pos = s["strand"], s["position"]
        rows, allowed = source_rows(s)
        required = _required_atoms(s["base"], pos)
        if not required <= rows.keys() <= allowed:
            raise ValueError(f"Unexpected heavy-atom inventory at {chain}:{pos}.")
        if previous == (chain, pos - 1):
            length = math.dist(previous_o3, _xyz(rows["P"]))
            if not within_body_link(length):
                raise ValueError(f"Broken within-body O3′–P at {chain}:{pos} ({length:.3f} Å).")
        elif previous:
            lines.append("TER")
        for name, row in rows.items():
            if name in required:
                serial += 1
                if serial > 99999:
                    raise ValueError("Too many atoms for a single PDB search body.")
                lines.append(
                    f"ATOM  {serial:5d}" + row[11:21] + chain_ids[chain] + f"{pos:4d}" + row[26:]
                )
        previous, previous_o3 = (chain, pos), _xyz(rows["O3'"])
    return "\n".join([*lines, "TER", "END", ""])


def _templates(work, plans, installation):
    jobs = [(n, p["template"]) for n, p in enumerate(plans, 1)]
    (work / "build.py").write_text(
        "jobs = "
        + repr(jobs)
        + "\n"
        + """import coot
import traceback
status = 1
try:
    for index, sequence in jobs:
        model = coot.ideal_nucleic_acid("DNA", "B", 0, sequence)
        if model < 0:
            raise ValueError("Coot could not build the requested duplex")
        coot.write_pdb_file(model, "template-%d.pdb" % index)
    status = 0
except Exception:
    traceback.print_exc()
finally:
    coot.coot_no_state_real_exit(status)
""",
        encoding="utf-8",
    )
    env = {**os.environ, "XDG_CACHE_HOME": str(work / "cache"), "XDG_STATE_HOME": str(work / "state")}
    from .cif_generation import _terminate_owned_group

    with (work / "coot.log").open("wb") as log:
        process = subprocess.Popen(
            [
                str(installation.executable),
                "--no-graphics",
                "--no-state-script",
                "--no-startup-scripts",
                "--no-guano",
                "--script",
                "build.py",
            ],
            cwd=work,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            stdin=subprocess.DEVNULL,
            start_new_session=os.name == "posix",
        )
        try:
            code = process.wait(timeout=120)
        except BaseException:
            _terminate_owned_group(process)
            raise
        if code:
            raise ValueError(f"Coot exited with status {code}.")


def _body_layout(strands, plans):
    bodies = []
    assigned = {}
    next_chain = 0
    for i, plan in enumerate(plans, 1):
        name = f"body_{i:03d}"
        physical = sorted({s["strand"] for s in plan["sites"]})
        labels = _SEARCH_CHAINS[next_chain : next_chain + len(physical)]
        if len(labels) != len(physical):
            raise ValueError("This set exceeds the PDB search-chain alphabet.")
        chain_ids = dict(zip(physical, labels))
        next_chain += len(labels)
        for site in plan["sites"]:
            chain = site["strand"]
            assigned[chain, site["position"]] = (name, chain_ids[chain])
        bodies.append(
            {
                "id": name,
                "axis": plan["axis"],
                "chain_ids": chain_ids,
                "nucleotides": len(plan["sites"]),
                "paired_sites": plan["paired_count"],
            }
        )
    crossings = []
    for chain, seq in strands.items():
        for pos in range(1, len(seq)):
            donor, acceptor = assigned[chain, pos], assigned[chain, pos + 1]
            if donor[0] != acceptor[0]:
                crossings.append(
                    {
                        "strand": chain,
                        "after": pos,
                        "donor": [*donor, pos, "O3'"],
                        "acceptor": [*acceptor, pos + 1, "P"],
                    }
                )
    return bodies, crossings


def build_parts(target, layout_file, out, coot=None, *, parent=None, handoff=None, strand_copies=()):
    """One reusable local library. Keep physical ends at declared strand positions."""
    from . import pre_mr_parent

    if sum(x is not None for x in (coot, parent, handoff)) > 1:
        raise ValueError("Choose one source of coordinates for the duplex library.")
    if strand_copies and parent is None and handoff is None:
        raise ValueError("Use --strand-copy with a coordinate parent.")
    if out.exists() or out.is_symlink():
        raise ValueError(f"Parts directory already exists: {out}")
    if not target.is_file() or not layout_file.is_file():
        raise ValueError("Supply the reviewed sequence file and duplex layout.")
    out.mkdir()
    target = Path(shutil.copyfile(target, out / "target.txt"))
    from .pre_mr_drawing import attached_drawing

    source_layout = layout_file
    layout_file = Path(shutil.copyfile(layout_file, out / "layout.json"))
    drawing = attached_drawing(source_layout, json.loads(layout_file.read_bytes()))
    if drawing is not None:
        (out / "drawing.json").write_bytes(drawing)
    strands, plans = _layout(target, layout_file)
    bodies, crossings = _body_layout(strands, plans)
    if parent is not None or handoff is not None:
        evidence = pre_mr_parent.freeze_parent(out, parent, handoff, strands)
        catalog = pre_mr_parent.contact_catalog()
        assignment, contents = pre_mr_parent.projected_bodies(
            out, strands, plans, bodies, evidence, catalog, pre_mr_parent.parse_pins(strand_copies),
            report_path=out / "copy-assignment.json")
        for name, data in contents.items():
            (out / f"{name}.pdb").write_bytes(data)
        schema, role = pre_mr_parent.SCHEMA, pre_mr_parent.ROLE
        source = {"coordinate_source": {**evidence, "catalog": catalog, "assignment": assignment}}
    else:
        installation = installation_from_candidate(coot) if coot else discover_coot(load_config())
        with tempfile.TemporaryDirectory(prefix="nasolve-coot-") as temporary:
            work = Path(temporary)
            try:
                _templates(work, plans, installation)
            except (OSError, ValueError, subprocess.SubprocessError):
                if (work / "coot.log").is_file():
                    shutil.copyfile(work / "coot.log", out / "coot.log")
                raise
            for i, (plan, body) in enumerate(zip(plans, bodies, strict=True), 1):
                _write_body(work / f"template-{i}.pdb", plan, body["chain_ids"], out / (body["id"] + ".pdb"))
        schema, role = "nasolve.duplex-parts/1", "independent_unplaced_duplexes"
        source = {"coot": {"version": installation.version, "sha256": file_sha256(installation.executable)}}
    for plan, body in zip(plans, bodies, strict=True):
        pdb = out / (body["id"] + ".pdb")
        _verify_written_body(pdb, plan, body["chain_ids"])
        body["model"] = {**artifact_reference(pdb, out), "sha256": file_sha256(pdb)}
    record = {
        "schema": schema,
        "role": role,
        "target_sha256": file_sha256(target),
        "layout_sha256": file_sha256(layout_file),
        **source,
        "bodies": bodies,
        "strand_crossings": crossings,
    }
    if drawing is not None:
        record["drawing_sha256"] = sha256(drawing).hexdigest()
    tmp = out / ".parts.json.tmp"
    tmp.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    tmp.rename(out / "parts.json")
    return record


def _known_source(record):
    from .pre_mr_parent import ROLE, SCHEMA

    return isinstance(record, dict) and (
        (record.get("schema"), record.get("role")) in (
            ("nasolve.duplex-parts/1", "independent_unplaced_duplexes"), (SCHEMA, ROLE))
        and ("coordinate_source" in record) == (record.get("schema") == SCHEMA))


def select_parts(root, chosen, target=None):
    """Recompute the design joins and recheck every selected body's immutable coordinates."""
    root = root.resolve(strict=True)

    def member(name):
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or redirected parts-library member {name}.")
        return path

    manifest = member("parts.json")
    raw = manifest.read_bytes()
    record = json.loads(raw)
    if not _known_source(record):
        raise ValueError("Expected a completed NASolve duplex-parts record.")
    layout = member("layout.json")
    source_target = member("target.txt")
    target_digest = file_sha256(source_target)
    if (
        record.get("target_sha256") != target_digest
        or record.get("layout_sha256") != file_sha256(layout)
        or (target is not None and file_sha256(target) != target_digest)
    ):
        raise ValueError("The target strands or reviewed layout differ from the construction.")
    available = _registered_bodies(source_target, layout, record)
    ids = list(available) if chosen is None else chosen
    if not ids or len(ids) != len(set(ids)) or any(i not in available for i in ids):
        raise ValueError("Select distinct existing body IDs from the parts record.")
    paths = []
    selected = []
    for name in ids:
        path = member(name + ".pdb")
        body, plan = available[name]
        if body.get("model") != {**artifact_reference(path, root), "sha256": file_sha256(path)}:
            raise ValueError(f"Coordinates for {name} differ from the checked construction.")
        _verify_written_body(path, plan, body["chain_ids"])
        selected.append(body)
        paths.append(path)
    return (
        source_target,
        paths,
        parts_source(record, raw, selected),
    )


def parts_search_inputs(folder, chosen=None, target=None):
    """Select verified bodies and their reconstruction records for an ordinary PreMR packet."""
    target, models, record = select_parts(folder, chosen, target)
    files = {"parts.json": record["manifest_sha256"], "layout.json": record["layout_sha256"]}
    if "drawing_sha256" in record:
        files["drawing.json"] = record["drawing_sha256"]
    files.update(record.get("coordinate_inputs", {}))
    return target, models, record, {name: (folder / name, digest) for name, digest in files.items()}


def parts_source(record, raw, bodies):
    """Describe the selected physical axes in search order using the construction record."""
    from .pre_mr_parent import source_files

    return {
        "schema": record["schema"],
        "manifest_sha256": sha256(raw).hexdigest(),
        "target_sha256": record["target_sha256"],
        "layout_sha256": record["layout_sha256"],
        **({"drawing_sha256": record["drawing_sha256"]} if "drawing_sha256" in record else {}),
        **({"coordinate_inputs": source_files(record["coordinate_source"])} if "coordinate_source" in record else {}),
        "selected": [
            {k: v for k, v in body.items() if k != "model"} | {"model_sha256": body["model"]["sha256"]}
            for body in bodies
        ],
        "strand_crossings": record["strand_crossings"],
    }


def _registered_bodies(source_target, layout, record):
    """Reconstruct the same assignments before selecting or reopening a search."""
    card = json.loads(layout.read_bytes())
    strands, plans = _layout(source_target, layout, card)
    if (("drawing" in card) != ("drawing_sha256" in record)
            or ("drawing" in card and card["drawing"]["sha256"] != record["drawing_sha256"])):
        raise ValueError("The parts record differs from the reviewed drawing source.")
    expected, crossings = _body_layout(strands, plans)
    rows = record.get("bodies")
    if (
        not isinstance(rows, list)
        or len(rows) != len(expected)
        or crossings != record.get("strand_crossings")
    ):
        raise ValueError("The number of bodies or physical crossings has changed.")
    available = {}
    for body, spec, plan in zip(rows, expected, plans, strict=True):
        if not isinstance(body, dict) or {k: v for k, v in body.items() if k != "model"} != spec:
            raise ValueError("A recorded search body disagrees with its physical strand assignment.")
        available[spec["id"]] = (body, plan)
    if "coordinate_source" in record:
        from .pre_mr_parent import projected_bodies

        evidence = record["coordinate_source"]
        if (not isinstance(evidence, dict) or not isinstance(evidence.get("assignment"), dict)
                or "pins" not in evidence["assignment"] or "catalog" not in evidence):
            raise ValueError("The whole-model parts record is missing its source assignment or contact definitions.")
        assignment, contents = projected_bodies(
            layout.parent, strands, plans, rows, evidence, evidence["catalog"], evidence["assignment"]["pins"]
        )
        if (assignment != evidence["assignment"]
                or any(sha256(contents[b["id"]]).hexdigest() != b["model"]["sha256"] for b in rows)):
            raise ValueError("The recorded assignment or coordinates differ from the frozen whole model.")
    return available


def verify_parts_source(proof, raw, *, target=None, layout=None, models=None):
    try:
        manifest = json.loads(raw)
        ids = [row["id"] for row in proof["selected"]]
        by_id = {body["id"]: body for body in manifest["bodies"]}
        if (
            _known_source(manifest)
            and len(ids) == len(set(ids))
            and len(by_id) == len(manifest["bodies"])
            and proof == parts_source(manifest, raw, [by_id[i] for i in ids])
        ):
            if (target is None) != (layout is None) or (models is not None and layout is None):
                raise ValueError("Supply both the frozen target and layout to recheck the drawing.")
            if layout is not None:
                registered = _registered_bodies(target, layout, manifest)
                if models is not None:
                    for name, model in zip(ids, models, strict=True):
                        body, plan = registered[name]
                        _verify_written_body(model, plan, body["chain_ids"])
            return
    except (KeyError, TypeError):
        pass
    raise ValueError("The selected physical strands or joins disagree with their construction record.")
