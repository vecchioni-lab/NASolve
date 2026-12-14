"""Build a local, fixed-frame comparison, without scoring a model against a sibling map."""
from __future__ import annotations

from importlib.resources import files
import json
import math

from .nick_catcher import _read_model, scan_nicks
from .nick_density_scene import density_scenes, source_landmarks


def _inventory(model):
    residues = {}
    for chain in model:
        for residue in chain:
            address = chain.name, residue.seqid.num, residue.seqid.icode.strip()
            atoms = {}
            for atom in residue:
                if atom.element.is_hydrogen:
                    continue
                if (atom.name in atoms or not math.isfinite(atom.occ) or atom.occ <= 0
                        or not all(map(math.isfinite, atom.pos.tolist()))):
                    raise ValueError(f"Require one occupied atom per name at {address}")
                atoms[atom.name] = atom
            if address in residues or "C1'" not in atoms:
                raise ValueError(f"Expected one DNA sugar per seed address at {address}")
            residues[address] = (residue.name, atoms)
    return residues


def _validate_frame(seed_path, model_path):
    """Guard against swapped cyclic labels, changed end chemistry and translated copies."""
    import gemmi
    ref, seed = _read_model(seed_path, None, gemmi)
    st, returned = _read_model(model_path, None, gemmi)
    if (not st.find_spacegroup() or not ref.find_spacegroup()
            or st.find_spacegroup().operations() != ref.find_spacegroup().operations()
            or not st.cell.is_similar(ref.cell, .0001, .02)):
        raise ValueError("Refined crystal frame differs from the assignment seed")
    expected, actual = _inventory(seed), _inventory(returned)
    if actual.keys() != expected.keys():
        raise ValueError("Refined addresses differ from the assignment seed")
    distances = []
    for address, (base, atoms) in expected.items():
        name, group = actual[address]
        if name != base or atoms.keys() != group.keys() or any(
                atoms[k].element != group[k].element for k in atoms):
            raise ValueError(f"Refined identities or end groups differ from the seed at {address}")
        distances.append(atoms["C1'"].pos.dist(group["C1'"].pos))
    rms = math.sqrt(sum(d*d for d in distances)/len(distances))
    if not math.isfinite(rms) or rms > 3.:
        raise ValueError("Refined model is outside the fixed assignment frame (C1′ RMS > 3 Å)")
    return rms


def _site(row):
    trough = row.get("local_negative_peak") or {}
    return dict(address=[row["chain"], row["residue_number"], row["insertion_code"]],
                alt=row["altloc"], residue=row["residue"], rank=row["rank"], sigma=row["p_sigma"],
                B_A2=row["p_b_iso_A2"], occupancy=row["p_occupancy"],
                grid=row.get("p_sigma_grid", row["p_sigma"]), xyz=row["p_xyz_A"],
                trough=trough.get("sigma"), offset=trough.get("distance_from_P_A"),
                shell=(row.get("nearby_positive_peak") or {}).get("sigma"))


def _outputs(views, scan):
    """Retain the lowest P even when the negative threshold flags nothing."""
    hosts = {}
    for site in scan["sites"][:1]:
        address = _site(site)["address"]
        hosts[tuple(address)] = "Lowest source P"
    routes = {}
    for row in views:
        preview = row["preview"]
        if preview is None or row["rod_shift"] is None:
            continue
        end = preview["five_prime_sites"][preview["centre"]]["model"]
        hosts.setdefault(tuple(end), "Possible centre start")
        routes[row["hypothesis"], row["rod_shift"]] = (
            row, {tuple(site["model"]): site for site in preview["sites"]})
    # Bound wire data even if many orders were supplied. All sites remain in the tables.
    for site in scan["sites"][:3]:
        hosts.setdefault(tuple(_site(site)["address"]), "Low source P")
    landmarks = []
    for address, reason in list(hosts.items())[:9]:
        assignments = []
        for (h, shift), (row, by_host) in routes.items():
            site = by_host[address]
            chain, index = site["target_linear"]
            assignments.append(dict(hypothesis=h, shift=shift, address=[chain, index, ""],
                                    base=site["target_base"], phosphate=site["target_phosphate"],
                                    seed="Seed coordinates" in row["links"]))
        landmarks.append(dict(address=list(address), reason=reason, assignments=assignments))
    return routes, landmarks


def _samples(root, model, coefficients, scan, marks, main, *, model_number=None):
    sites = [_site(site) for site in scan["sites"]]
    scenes = density_scenes(root/model["path"], root/coefficients["path"], scan, marks,
                            main=main, model_number=model_number)
    probes = []
    for key, mark in marks.items():
        matches = [site for site in sites if site["address"] == mark["address"]]
        site = matches[0] if len(matches) == 1 else None
        motion = math.dist(mark["origin"], site["xyz"]) if site and "origin" in mark else None
        probes.append(dict(address=mark["address"], site=site, motion_A=motion, scene=scenes[key]))
    return dict(model=model, coefficients=coefficients, probes=probes, sites=sites, main=main,
                difference=[scan["map"]["amplitude"], scan["map"]["phase"]],
                count=scan["negative_at_P_count"], unscored=len(scan["unscored_sites"]))


def _identity(order, shift):
    if not str(order).isdecimal() or str(shift) not in ("0", "1", "2"):
        raise ValueError("Expected a one-based hypothesis and a cyclic shift of 0, 1 or 2")
    return int(order), int(shift)


def write_density_review(root, inputs, scan, views, options, review, snapshot, dump):
    """Snapshot optional same-frame returns. An assignment preview alone never gets a map."""
    routes, landmarks = _outputs(views, scan)
    model_number = options["model_number"]
    sampling = options.get("p_sampling", "grid")
    addresses = {str(i): mark["address"] for i, mark in enumerate(landmarks)}
    marks = source_landmarks(root/inputs["model"]["path"], scan, addresses, model_number=model_number)
    source_main = review["main"]
    if source_main and options["dataset_id"] is not None:
        source_main = [*source_main, options["dataset_id"]]
    first = _samples(root, inputs["model"], inputs["map"], scan, marks, source_main,
                     model_number=model_number)
    models = [dict(first, label="Source", scan="phosphate-screen.json")]
    seen, maps = set(), {inputs["map"]["sha256"]}
    if review["refined_main"] and not review["refined"]:
        raise ValueError("Return main-map columns require a refined assignment")
    for order, shift, model_path, mtz_path in review["refined"]:
        key = _identity(order, shift)
        if key not in routes or key in seen:
            raise ValueError(f"Refined assignment {key} absent or repeated")
        seen.add(key)
        candidate, by_host = routes[key]
        seed = candidate["links"].get("Seed coordinates")
        if not seed:
            raise ValueError(f"Unavailable seed for assignment {key}")
        h, rot = key
        prefix = f"refined-{h}-{rot}"
        model = snapshot(root, prefix+"-model", model_path)
        mtz = snapshot(root, prefix+"-map", mtz_path)
        if mtz["sha256"] in maps:
            raise ValueError("Each return needs a separate map from its own refinement")
        maps.add(mtz["sha256"])
        rms = _validate_frame(root/seed, root/model["path"])
        amp, phase = review["refined_difference"]
        measured = scan_nicks(root/model["path"], root/mtz["path"], amplitude=amp, phase=phase,
                              threshold=options["threshold"], p_sampling=sampling)
        name = prefix+"-screen.json"
        dump(root/name, measured)
        translated = {}
        for k, mark in marks.items():
            site = by_host[tuple(mark["address"])]
            translated[k] = {**mark, "address": [*site["target_linear"], ""]}
        data = _samples(root, model, mtz, measured, translated, review["refined_main"])
        models.append(dict(data, label=f"Order {h} · {rot*120}°", hypothesis=h, shift=rot, scan=name,
                           seed=seed, C1_rms_A=rms))
    info = dict(schema="nasolve.nick-density-review/1", viewer="density.html", sampling=sampling,
                threshold=scan["threshold_sigma"], landmarks=landmarks, frames=marks, models=models)
    filename = "density-review.json"
    dump(root/filename, info)
    encoded = json.dumps(info, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    encoded = encoded.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    template = files("nasolve").joinpath("data", "register-density.html").read_text(encoding="utf-8")
    (root/info["viewer"]).write_text(template.replace("__REVIEW__", encoded), encoding="utf-8")
    return filename
