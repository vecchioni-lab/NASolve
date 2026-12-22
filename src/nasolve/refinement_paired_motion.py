"""Refine Doctor's unselected sugar–phosphate screen and explicit same-register trial."""
from __future__ import annotations

import base64
import csv
import json
import math
from pathlib import Path

from .model_assessment import file_sha256
from .report_brand import report_template
from .nick_catcher import _read_model, _difference_coefficients, _nucleic_acid, _name


def _published(structure, path, gemmi, np):
    """Keep exactly the two deposited map series. Do not read observed data as coefficients."""
    pairs = (("main","pdbx_FWT","pdbx_PHWT"),("difference","pdbx_DELFWT","pdbx_DELPHWT"))
    names = [label for _,a,p in pairs for label in (a,p)]
    blocks = [b for b in gemmi.as_refln_blocks(gemmi.cif.read_file(str(path)))
              if set(names).issubset(b.column_labels())]
    if len(blocks)!=1:
        raise ValueError("Require one reflection block containing both deposited coefficient pairs.")
    block = blocks[0]
    entry = (block.block.find_value('_cell.entry_id') or '').upper()
    if (not block.spacegroup or entry in ("", "?", ".") or
            entry != dict(structure.info).get('_entry.id','').upper()):
        raise ValueError("Require matching coordinate and reflection CIF entry identifiers and setting.")
    values = np.column_stack([block.make_float_array(k) for k in names])
    observed = np.isfinite(values)
    if (np.any(observed[:,::2]!=observed[:,1::2]) or np.any(observed[:,2]&~observed[:,0])
            or np.any(values[:,::2]<0)):
        raise ValueError("Incomplete coefficient pair, negative amplitude or unmatched difference row.")
    table = gemmi.Mtz(with_base=True)
    table.spacegroup = block.spacegroup
    table.add_dataset(block.block.name)
    table.set_cell_for_all(block.cell)
    for name,kind in zip(names,'FPFP'):
        table.add_column(name,kind)
    table.set_data(np.column_stack([block.make_miller_array(),values]).astype('f'))
    return table,pairs


def _read_maps(structure, path):
    import gemmi
    import numpy as np
    from .checkpoint_density import _COLUMNS

    maps, columns = [], []
    published = path.suffix.lower() in ('.cif','.mmcif')
    table,pairs = (_published(structure,path,gemmi,np) if published
                   else (gemmi.read_mtz_file(str(path)),_COLUMNS))
    for _, a, p in pairs:
        mtz, info = _difference_coefficients(structure, table, a, p, None, gemmi, np)
        hkl = mtz.array[:, :3].astype(int)
        if maps and not published and (not np.array_equal(hkl, earlier) or info["dataset_id"] != columns[0]["dataset_id"]):
            raise ValueError("Both unfilled maps must share one dataset and the same signed reflections.")
        earlier = hkl
        size = mtz.get_size_for_hkl(sample_rate=12.)
        if math.prod(size) > 64_000_000:
            size = mtz.get_size_for_hkl(sample_rate=4.)
        if math.prod(size) > 64_000_000:
            raise ValueError("Map exceeds this diagnostic's grid budget.")
        grid = mtz.transform_f_phi_to_map("AMP", "PHI", exact_size=size)
        arr = grid.array
        mean, sigma = float(arr.mean(dtype=float)), float(arr.std(dtype=float))
        if not math.isfinite(mean + sigma) or sigma <= 0:
            raise ValueError("Each map needs a finite, nonzero whole-cell standard deviation.")
        arr -= mean
        arr /= sigma
        columns.append(dict(info, shape=list(size), mean=mean, sigma=sigma))
        maps.append(grid)
    return maps, columns, earlier


def _windows(rows):
    """Merge overlapping 5-site windows, never string together unrelated breaks."""
    calls = []
    for i, row in enumerate(rows):
        if not row["red"]:
            continue
        for j in range(i+1, min(i+5, len(rows))):
            if not rows[j]["connected"]:
                break
            if rows[j]["red"]:
                if calls and calls[-1][1] >= i:
                    calls[-1][1] = max(calls[-1][1], j)
                else:
                    calls.append([i, j])
    return [dict(start=rows[i]["site"], end=rows[j]["site"],
                 sites=[r["site"] for r in rows[i:j+1]],
                 red=sum(r["red"] for r in rows[i:j+1]),
                 mixed=sum(r["mixed"] for r in rows[i:j+1]),
                 candidates=sum(r["red"] and r["green"] is not None for r in rows[i:j+1]))
            for i, j in calls]


def _cubes(rows, grids, columns):
    """Small display samples only. The probes above use unrounded grids."""
    import numpy as np
    size = 21
    pitch = min(1., columns[0]["resolution_high_A"] / 3.)
    offsets = (np.indices((size,)*3).reshape(3, -1).T.astype(float)-size//2)*pitch
    patches = {}
    for row in sorted(rows, key=lambda r: r['diff'])[:256]:
        points = np.ascontiguousarray(offsets + row["xyz"])
        values = np.array([g.interpolate_position_array(points, order=3) for g in grids])
        packed = np.rint(np.clip(values,-300,300)*100).astype("<i2")
        patches[row["site"]] = base64.b64encode(packed.tobytes()).decode("ascii")
    return dict(edge=size, spacing=pitch, encoding="main then difference, x/y/z, int16le ×0.01σ",
                patches=patches)


def _nearby(rows, cubes, structure):
    """Other P in the field of view, with their complete image. No pair assignment."""
    from itertools import product
    import numpy as np
    f = np.array(structure.cell.frac.mat)
    o = np.array(structure.cell.orth.mat)
    positions = np.array([r["xyz"] for r in rows]) @ f.T
    bound = 13*np.linalg.norm(f,axis=1)
    shifts = [range(-int(np.floor(x+.5)),int(np.floor(x+.5))+1) for x in bound]
    ops = list(structure.find_spacegroup().operations())
    if len(ops)*len(rows)*math.prod(map(len,shifts))*len(cubes['patches']) > 20_000_000:
        return None
    near = {}
    for r, centre in zip(rows,positions):
        if r["site"] not in cubes["patches"]:
            continue
        points = []
        for op in ops:
            m = np.array(op.float_seitz())
            rel = positions @ m[:3,:3].T + m[:3,3]-centre
            for t in product(*shifts):
                lattice = np.rint(-rel).astype(int)+t
                delta = (rel+lattice) @ o.T
                for j in np.flatnonzero(np.linalg.norm(delta,axis=1)<13):
                    if op.triplet()=="x,y,z" and not lattice[j].any() and (
                            rows[j]['site'].split(':')[0]==r['site'].split(':')[0]):
                        continue
                    points.append(dict(site=rows[j]['site'],op=op.triplet(),cell=lattice[j].tolist(),
                                       shift=delta[j].tolist()))
        near[r["site"]] = points
    return near


def _nucleotide_scene(structure, model, rows):
    """Local display sticks only. Keep each nucleotide in one complete image."""
    from itertools import product
    import gemmi
    import numpy as np

    # Include 5′ OH residues as neighbours even though they have no P probe.
    parts, skipped = [], []
    for chain in model:
        for res in chain:
            if not _nucleic_acid(res, gemmi):
                continue
            name = f"{chain.name}:{res.seqid}"
            atoms = [a for a in res if not a.element.is_hydrogen and a.occ > 0]
            coords = np.array([a.pos.tolist() for a in atoms])
            if (not atoms or len(atoms) > 96 or not np.isfinite(coords).all() or
                    any(a.altloc.strip(" \0") for a in atoms) or
                    len({_name(a) for a in atoms}) != len(atoms)):
                skipped.append(name)
                continue
            ids = np.triu_indices(len(atoms), 1)
            lengths = np.linalg.norm(coords[ids[0]] - coords[ids[1]], axis=1)
            sticks = np.column_stack(ids)[(lengths >= 1.05) & (lengths <= 1.90)]
            parts.append((name, [(_name(a), a.element.name) for a in atoms], coords, sticks.tolist()))
    if not parts:
        return None

    # The residue bounding sphere only shortlists images. Test individual atoms below.
    f = np.array(structure.cell.frac.mat)
    o = np.array(structure.cell.orth.mat)
    centres = np.array([xyz.mean(0) for _, _, xyz, _ in parts])
    radii = 12. + np.array([np.linalg.norm(xyz - c, axis=1).max()
                            for (_, _, xyz, _), c in zip(parts, centres)])
    limit = np.floor(radii.max() * np.linalg.norm(f, axis=1) + .5)
    ops = list(structure.find_spacegroup().operations())
    if len(rows)*len(parts)*len(ops)*math.prod(2*n+1 for n in limit) > 20_000_000:
        return None
    shifts = list(product(*(range(-int(n), int(n)+1) for n in limit)))
    probes = np.array([r["xyz"] for r in rows])
    near = {r["site"]: [] for r in rows}
    copies, lookup = [], {}
    for op in ops:
        affine = np.array(op.float_seitz())
        rotation, translation = affine[:3, :3], affine[:3, 3]
        image = (centres @ f.T) @ rotation.T + translation
        rot = o @ rotation @ f
        for row, probe in zip(rows, probes):
            delta = image - f @ probe
            base = np.rint(-delta).astype(int)
            for shift in shifts:
                cells = base + shift
                close = np.linalg.norm((delta + cells) @ o.T, axis=1) <= radii
                for i in np.flatnonzero(close):
                    key = i, op.triplet(), tuple(cells[i])
                    name, labels, xyz, sticks = parts[i]
                    points = xyz @ rot.T + o @ (translation + cells[i])
                    if np.linalg.norm(points - probe, axis=1).min() > 12.:
                        continue
                    if key not in lookup:
                        if len(copies) >= 10000:
                            return None
                        lookup[key] = len(copies)
                        copies.append(dict(site=name, op=op.triplet(), cell=cells[i].tolist(),
                                           asu=op.triplet()=="x,y,z" and not cells[i].any(),
                                           atoms=[[a, e, p.tolist()] for (a, e), p in zip(labels, points)],
                                           sticks=sticks))
                    near[row['site']].append(lookup[key])
    return dict(copies=copies, near=near, skipped=skipped)


def _lobes(offsets, main, diff, red):
    """Keep the strongest nearby residual distinct from the red-site screen."""
    import numpy as np

    def strongest(mask):
        choices = np.flatnonzero(mask)
        if len(choices):
            n = choices[np.argmax(diff[choices])]
            return dict(shift=offsets[n].tolist(), main=float(main[n]), diff=float(diff[n]))

    positive = diff >= 3
    return strongest(positive), strongest(positive & (main >= 1)) if red else None


def scan(model_path, mtz_path, *, for_report=False):
    """Only measured contour values are observations. Nearby lobes have no assigned identity."""
    import gemmi
    import numpy as np

    structure, model = _read_model(model_path, None, gemmi)
    grids, columns, _ = _read_maps(structure, mtz_path)
    offsets = np.indices((13, 13, 13)).reshape(3, -1).T.astype(float) - 6
    distances = np.linalg.norm(offsets, axis=1)
    offsets = offsets[(distances >= 2) & (distances <= 6)]
    rows, breaks, missing, seen = [], [], [], set()
    for chain in model:
        previous = None
        for res in chain:
            if not _nucleic_acid(res, gemmi):
                previous = None
                continue
            site = f"{chain.name}:{res.seqid}"
            if site in seen:
                raise ValueError("Ambiguous polymer site " + site)
            seen.add(site)
            atoms = {}
            for atom in res:
                key = _name(atom)
                if key in ("P", "O5'", "C5'", "C4'", "C3'", "O3'"):
                    if key in atoms or atom.altloc.strip(" \0") or atom.element.name != key[0]:
                        raise ValueError(f"Resolve atom identity and conformer at {site} {key}.")
                    if not math.isfinite(atom.occ) or atom.occ <= 0 or not np.isfinite(atom.pos.tolist()).all():
                        raise ValueError(f"Invalid or absent scatterer at {site} {key}.")
                    atoms[key] = atom
            if "P" not in atoms:
                missing.append(site)
                previous = None
                continue
            p = atoms["P"]
            conn = bool(previous and previous[1] and 1.25 <= previous[1].pos.dist(p.pos) <= 2.10)
            if previous and not conn:
                breaks.append([previous[0], site])
            previous = site, atoms.get("O3'")
            coord = np.array(p.pos.tolist())
            vals = [g.interpolate_value(p.pos, order=3) for g in grids]
            red, blue = vals[1] <= -3, vals[0] >= 1
            points = np.ascontiguousarray(coord + offsets)
            main, diff = [g.interpolate_position_array(points, order=3) for g in grids]
            near, green = _lobes(offsets, main, diff, red)
            backbone = [atoms[n].pos.tolist() if n in atoms else None for n in
                        ("P", "O5'", "C5'", "C4'", "C3'", "O3'")]
            rows.append(dict(site=site, base=res.name, connected=conn, main=vals[0], diff=vals[1],
                             backbone=backbone,
                             c4=grids[1].interpolate_value(atoms["C4'"].pos, order=3) if "C4'" in atoms else None,
                             occ=p.occ, B=p.b_iso, xyz=coord.tolist(), red=red, blue=blue, mixed=red and blue,
                             green=green, nearby_green=near))
    if not rows:
        raise ValueError("No unique nucleic acid phosphorus sites to inspect.")
    cubes = _cubes(rows,grids,columns)
    result = dict(sites=rows, columns=columns, breaks=breaks, missing_P=missing,
                contours=cubes, nearby=_nearby(rows,cubes,structure),
                nucleotides=_nucleotide_scene(structure, model, rows),
                red=sum(x["red"] for x in rows), blue=sum(x["blue"] for x in rows),
                windows=_windows(rows))
    if for_report:
        from .helix_overview import overview
        result["_overview"] = overview(structure, model, grids, columns, rows)
    return result


def paired_display(graph):
    """Only the explicit, validated paired trial defines the return image."""
    return [dict(axis=t["left"], partner=t["right"], tips=t["tips"],
                 partner_shift=(-t["step"]).tolist()) for t in graph["tracks"]]


def comparison_views(parent, screens):
    """Link only read-back siblings with the same physical atom addresses."""
    if not set(screens) <= {"unchanged", "zero", "moved"}:
        raise ValueError("Unexpected comparison role")
    parent["current_role"] = "parent"
    parent["compare"] = {role: role + "/index.html" for role in screens}
    for key, screen in screens.items():
        screen["current_role"] = key
        screen["compare"] = {"parent": "../index.html"}
        screen["compare"].update({k: "../" + path for k, path in parent["compare"].items() if k != key})


def write_report(out, result):
    scene = result.pop("_overview", None)
    raw = json.dumps(result, allow_nan=False, ensure_ascii=True)
    with (out/"helix.json").open("x") as f:
        f.write(raw+"\n")
    with (out/"sites.tsv").open("x", newline="") as f:
        keys = list(result["sites"][0])
        w = csv.writer(f, delimiter="\t")
        w.writerow(keys)
        for r in result["sites"]:
            w.writerow([json.dumps(r[k]) if isinstance(r[k], (dict,list)) else r[k] for k in keys])
    # Only the HTML receives display grids. The measured helix.json stays unchanged.
    page = report_template("helix-check.html")
    page = page.replace("__OVERVIEW_JS__", report_template("helix-overview.js"))
    page = page.replace("__OVERVIEW__", json.dumps(scene, allow_nan=False).replace("<", "\\u003c"))
    page = page.replace("__HELIX__", raw.replace("<","\\u003c"))
    with (out/"index.html").open("x") as f:
        f.write(page)


def _draft(model, maps, paths, hashes):
    from .topostitch_helix import atoms, support
    work, factors = [Path(p).resolve(strict=True) for p in paths]
    if work.parent != factors.parent or work==factors:
        raise ValueError("The working and F-model MTZs must be distinct sibling files.")
    def refs():
        return {k:dict(file=f.name,sha256=file_sha256(f)) for k,f in (("work",work),("factors",factors))}
    before = refs()
    support(work,factors,maps,atoms(model)[0])
    if before!=refs():
        raise ValueError("Working files changed during preparation.")
    return dict(schema="nasolve.helix-motion/1",input_sha256=hashes,tracks=[],work_only=False,**before)


def review(run, checkpoint, files, out, plan=None, phenix_root=None, draft=None):
    from .checkpoints import read_registry
    from .checkpoint_density import _inputs
    from .topostitch_checkpoint import inspect_checkpoint_inputs

    out = out.resolve()
    if out.exists():
        raise ValueError("Choose a fresh helix review directory.")
    observation = None
    if run:
        run = Path(run).resolve()
        if out.is_relative_to(run):
            raise ValueError("Write the helix review outside the run.")
        checkpoint, _, paths, refs, _, _ = _inputs(run, checkpoint)
        model, maps = paths["model"], paths["map"]
        def observe():
            return inspect_checkpoint_inputs(
                run, expected_checkpoint_id=checkpoint, checkpoint=checkpoint,
                expected_model_sha256=refs["model"]["sha256"], registry_reader=read_registry)
        observation = observe()
    else:
        model, maps = [Path(f).resolve(strict=True) for f in files]
    def digests():
        return dict(model=file_sha256(model), maps=file_sha256(maps))
    hashes = digests()
    published = maps.suffix.lower() in ('.cif','.mmcif')
    if published and (plan or draft):
        raise ValueError("Deposited CIF coefficients are for inspection only.")
    result = dict(schema="nasolve.helix-check/1", checkpoint=checkpoint,
                  selection_applied=False, input_sha256=hashes, observation=observation,
                  maps="saved coefficients, membership unverified for inspection", **scan(model, maps, for_report=True))
    if published:
        counts = [c['coefficient_pairs'] for c in result['columns']]
        result['maps'] = (f"Deposited coefficients · {counts[0]} main and {counts[1]} difference terms. "
                          "Main density may include filled data. Inspection only")
        result['published'] = True
    if digests() != hashes or (run and (observation != observe() or refs["map"]["sha256"] != hashes["maps"])):
        raise ValueError("Input changed during helix scan.")
    if draft:
        template = _draft(model,maps,draft,hashes)
        if hashes != digests() or (run and observation != observe()):
            raise ValueError("Inputs changed during preparation.")
    if plan:
        from .topostitch_helix import prepare_motion
        launch = prepare_motion(model, maps, plan, result, phenix_root)
    out.mkdir(parents=True)
    if draft:
        with (out/"try.json").open("x") as f:
            json.dump(template,f,indent=2)
    if plan:
        def verify():
            if hashes != digests() or (run and observation != observe()):
                raise ValueError("Model or checkpoint changed during comparison.")
        try:
            launch(out, verify)
            verify()
            trial = json.loads((out/"motion.json").read_text())
            result["maps"] = "declared work-only, signed amplitudes and row membership checked"
            result["motion"] = dict(message="Working comparisons for review. No selection.",
                                    roles=[dict(role=k,R=v["Rwork"],red=v["negative"],blue=v["blue"],
                                                flag=v["review_warning"],
                                                tips=[p["distance"] for p in v["contacts"] if p["external"]])
                                           for k,v in trial["results"].items()])
        finally:
            write_report(out,result)
    else:
        write_report(out, result)
    return result
