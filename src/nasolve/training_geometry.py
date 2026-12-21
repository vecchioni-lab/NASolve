"""Isolated geometry rehearsal for a numbered, seven-strand DNA cut."""
from __future__ import annotations

import math
import os
from pathlib import Path
import sys
import time

if __name__ == "__main__" and not __package__:
    # Use sibling code with Phenix's own compiled modules, as in register_recovery_native.
    from importlib.util import module_from_spec, spec_from_file_location
    directory = Path(__file__).resolve().parent
    sys.path[:] = [p for p in sys.path if Path(p).resolve() != directory]
    spec = spec_from_file_location("nasolve", directory / "__init__.py")
    sys.modules["nasolve"] = module_from_spec(spec)
    spec.loader.exec_module(sys.modules["nasolve"])

import numpy as np
from scipy.optimize import minimize

from nasolve.fixed_track_seed import _align_bridge, _bond_axes, _frame
from nasolve.model_assessment import file_sha256
from nasolve.pre_mr_parts import _required_atoms
from nasolve.register_recovery import _read, _save
from nasolve.register_recovery_geometry import geometry_groups, volumes
from nasolve.topostitch_helix import require


def _paths(seq, pairs):
    """Follow both directions through each junction. Only 5' prefixes can be unpaired."""
    bases = {(c, n): b for c, s in seq.items() for n, b in enumerate(s, 1)}
    axes = {a[0] for a, b in pairs}
    require(len(seq) == 7 and len(axes) == 3, "Expected seven strands and three axis-first rails")
    rod, opposite = {}, {}
    for a, b in pairs:
        require(a in bases and b in bases and b[0] not in axes and a not in rod and b not in rod
                and bases[a]+bases[b] in ("AT", "TA", "GC", "CG"), f"Invalid or repeated pair {a}, {b}")
        rod[a] = rod[b] = a[0]
        opposite[b] = a
    for c, s in seq.items():
        first = next((i for i in range(1, len(s)+1) if (c, i) in rod), None)
        require(first is not None, f"Unpaired strand {c}")
        for i in range(1, first):
            rod[c, i] = rod[c, first]
    require(rod.keys() == bases.keys(), "Unpaired interior or trailing site")
    joins = [((c, i), (c, i+1)) for c, s in seq.items() for i in range(1, len(s))]
    cross = [(a, b) for a, b in joins if rod[a] != rod[b]]
    require(len(cross) == 6 and len({(rod[a], rod[b]) for a, b in cross}) == 6,
            "Require both directed passages at each of three junctions")
    stacks = [(a, b) for a, b in joins if rod[a] == rod[b]]
    for a, b in stacks:
        if a in opposite and b in opposite:
            require(opposite[a][1] == opposite[b][1]+1, "Pairs must be antiparallel along a rail")
    return joins, cross, stacks


def _indices(job, keys):
    cage, sugar, _ = geometry_groups(dict(job, new_edge=[]), keys)
    return cage, sugar


def _inspect(keys, xyz, job):
    """Require the named phosphate order and enclosed P on every written link."""
    cage, sugar = _indices(job, keys)
    cv = volumes(xyz, cage).reshape(-1, 5)
    require(np.isfinite(xyz).all() and np.all(cv > 0), "Reversed or unenclosed phosphate")
    require(np.all(volumes(xyz, sugar).reshape(-1, 3)*[1, -1, 1] > 0), "Reversed deoxyribose")
    edges = cage[::5]
    phosphorus = cage[1::5, 0]
    d = np.linalg.norm(xyz[edges]-xyz[phosphorus, None], axis=2)
    require(d.min() >= 1.2 and d.max() <= 2.10 and min(d[:, 0]) >= 1.25,
            "Unresolved phosphate or broken linkage")
    ix = {k: i for i, k in enumerate(keys)}
    anchors = np.array([[ix[(*a, "C3'")], ix[(*b, "C5'")]] for a, b in job["joins"]])
    lengths = np.linalg.norm(xyz[anchors]-xyz[edges[:, :2]], axis=2)
    require(lengths.min() >= 1.0 and lengths.max() <= 2.1, "Broken sugar attachment")
    return dict(links=len(cv), O3_P_A=[float(d[:, 0].min()), float(d[:, 0].max())],
                sugar_CO_A=[float(lengths.min()), float(lengths.max())],
                min_P_fraction=float((cv[:, 1:]/cv[:, :1]).min()))


def _translate(sites, job, spans, cut, target):
    # Move each residue together. Share the displacement along uninterrupted
    # stretches and between paired sites. No new links across physical nicks.
    identity = dict(zip(sites, np.eye(len(sites))))
    def incidence(edges):
        return np.array([identity[b]-identity[a] for a, b in edges]).reshape(-1, len(sites))
    steps = incidence(job["joins"])
    pairs = incidence(job["pairs"])
    smooth = .08*np.eye(len(sites)) + 3*steps[~cut].T@steps[~cut] + pairs.T@pairs
    weights = np.where(cut, 750., 100.)

    def objective(vector):
        delta = vector.reshape(-1, 3)
        force = smooth @ delta
        change = spans + steps @ delta
        dist = np.maximum(np.linalg.norm(change, axis=1), 1.e-8)
        error = dist-target
        grad = force + steps.T @ ((weights*error/dist)[:, None]*change)
        return float((delta*force).sum() + weights @ (error**2)), 2*grad.ravel()

    fit = minimize(objective, np.zeros(3*len(sites)), method="L-BFGS-B", jac=True,
                   options={"maxiter": 280, "maxcor": 12, "ftol": 1.e-11, "gtol": 1.e-5})
    delta = fit.x.reshape(-1, 3)
    require(fit.status in (0, 1) and np.max(abs(np.linalg.norm(spans+steps@delta, axis=1)-target)) < .55,
            "Cannot bring the two oxygen anchors into reach")
    return dict(zip(sites, delta)), str(fit.message)


def _seed(keys, xyz, job):
    """A transported five-atom bridge may have two good P links and two torn sugar attachments."""
    indices = {k: i for i, k in enumerate(keys)}
    joins = job["joins"]
    sites = {}
    for i, (c, n, atom) in enumerate(keys):
        sites.setdefault((c, n), {})[atom] = xyz[i].copy()
    edge = lambda s, t: np.array([[indices[(*a, s)], indices[(*b, t)]] for a, b in joins])
    def distances(left, right):
        return np.linalg.norm(xyz[left]-xyz[right], axis=1)
    o3, o5 = edge("O3'", "O5'").T
    c3, c5 = edge("C3'", "C5'").T
    p = edge("O3'", "P")[:, 1]
    cages, sugars = _indices(job, keys)
    chirality = volumes(xyz, sugars).reshape(-1, 3)
    require((chirality[:, (0, 2)] > 0).all(), "Invalid sugar anchor hand")
    order = dict(zip(sites, chirality[:, 1]))
    torn = ((abs(distances(c3, o3)-1.43) > .25) | (abs(distances(c5, o5)-1.43) > .25)
            | np.array([order[a] >= 0 for a, _ in joins]))
    span = distances(o3, o5)
    good = ((~torn) & (abs(span-2.5) < .4) & (abs(distances(o3, p)-1.6) < .3)
            & (volumes(xyz, cages).reshape(-1,5) > 0).all(axis=1))
    cut = ~good | np.array([e in job["crossovers"] for e in joins])
    clean = np.flatnonzero(~cut)
    require(len(clean) > 0, "Need an intact local step for phosphate transport")
    donor = int(clean[np.argmin(abs(span[clean]-np.median(span[clean])))])
    u, v = joins[donor]

    def frame(s, center, a, b):
        return _frame(s[a]-s[center], s[b]-s[center], np)

    for i in np.flatnonzero(torn):
        a, b = joins[i]
        for src, dst, oxygen, center, m, n in (
            (u, a, "O3'", "C3'", "C2'", "C4'"), (v, b, "O5'", "C5'", "C4'", "O4'")
        ):
            old, new = sites[src], sites[dst]
            rotation = frame(old, center, m, n).T @ frame(new, center, m, n)
            new[oxygen] = new[center] + (old[oxygen]-old[center]) @ rotation
    spans = np.array([sites[b]["O5'"]-sites[a]["O3'"] for a, b in joins])
    target = np.where(cut, span[donor], np.clip(span, 2.35, 2.7))
    moves, message = _translate(sites, job, spans, cut, target)
    y = {k: {n: q+moves[k] for n, q in row.items()} for k, row in sites.items()}
    for i, (a, b) in enumerate(joins):
        s, t = (u, v) if cut[i] else (a, b)
        start, end = sites[s], sites[t]
        axes = _bond_axes(start, end, np)
        target_axes = _bond_axes(y[a], y[b], np)
        r = _align_bridge(axes, target_axes, np)
        scale = np.linalg.norm(y[b]["O5'"]-y[a]["O3'"])/np.linalg.norm(end["O5'"]-start["O3'"])
        # Stretch only along the source oxygen axis, leaving its azimuth intact.
        stretch = np.eye(3)+(scale-1)*np.outer(axes[0], axes[0])
        for n in ("P", "OP1", "OP2"):
            y[b][n] = y[a]["O3'"]+(end[n]-start["O3'"]) @ stretch @ r
    result = np.array([y[c, i][n] for c, i, n in keys])
    return result, dict(transport_source=(u, v), reattached=[joins[i] for i in np.flatnonzero(torn)],
                        transported=[joins[i] for i in np.flatnonzero(cut)], preclosure=message,
                        max_C1_shift_A=float(max(np.linalg.norm(d) for d in moves.values())))


def _xyz(pdb):
    return np.array([[float(line[i:i+8]) for i in (30, 38, 46)]
                     for line in pdb.splitlines() if line.startswith(b"ATOM  ")])


def _write(pdb, xyz):
    rows = iter(xyz)
    lines = []
    for line in pdb.splitlines(keepends=True):
        if line.startswith(b"ATOM  "):
            value = b"%8.3f%8.3f%8.3f" % tuple(next(rows))
            require(len(value) == 24, "Coordinate outside PDB range")
            line = line[:30] + value + line[54:]
        lines.append(line)
    require(next(rows, None) is None, "Coordinate count mismatch")
    return b"".join(lines)


def _inventory(source):
    from nasolve.cif_explicit_na_policy import _model
    raw, atoms, _, codes, _, _ = _model(source)
    current, closed = None, set()
    cell = 0
    for line in raw.decode("ascii").splitlines():
        rec = line[:6].strip()
        if rec == "ATOM":
            require(line[21] not in closed and current in (None, line[21]), "Unexpected chain boundary")
            current = line[21]
            require(0 < float(line[54:60]) <= 1 and 0 <= float(line[60:66]) < math.inf,
                    "Invalid occupancy or B factor")
        elif rec == "TER":
            require(current is not None and line[21:22].strip() in ("", current), "Misplaced TER")
            closed.add(current)
            current = None
        elif rec == "CRYST1":
            cell += 1
        else:
            require(rec in ("HEADER", "END", ""), f"Unsupported record {rec}")
    require(cell == 1 and current is None, "Expected one CRYST1 and terminal TER records")
    keys = [(a["identity"]["chain_id"], int(a["identity"]["resseq"]), a["atom_id"]) for a in atoms]
    seq, inventory = {}, {}
    for c, n, name in keys:
        inventory.setdefault((c, n), set()).add(name)
    for site, code in codes.items():
        c, n = site.split(":")
        n = int(n)
        require(code in ("DA", "DC", "DG", "DT") and len(seq.setdefault(c, ""))+1 == n,
                f"Expected canonical DNA numbered from one at {site}")
        seq[c] += code[1]
        names = inventory[c, n]
        require(names == _required_atoms(code[1], n), f"Unexpected inventory or 5′ chemistry at {site}")
    require(all(a["element"] == a["atom_id"][0] for a in atoms), "Element mismatch")
    return raw, keys, seq, atoms


def _forces(seq, pairs, stacks, atoms):
    from collections import Counter
    from restraints.phenix import PairResidue
    from nasolve.cif_na_policy import _requests
    from nasolve.register_recovery import _check_phil, _policy
    from nasolve.register_refinement_policy import _text
    roles = {(c, n): PairResidue(c, str(n), {a: a for a in sorted(_required_atoms(b, n))}, b)
             for c, s in seq.items() for n, b in enumerate(s, 1)}
    text = _text(pairs, stacks, roles, set())
    mapping = [dict(target_linear=k, target_drawing=k) for k in roles]
    forces, _ = _policy(dict(atom_identities=atoms, compiled_requests=_requests(text, atoms)),
                        dict(sites=seq, mapping=mapping), [])
    counts = Counter(row["kind"] for row in forces)
    require(counts["parallelity"] == len(pairs)+len(stacks)
            and counts["bond"] == sum(3 if seq[c][n-1] in "GC" else 2 for (c, n), _ in pairs),
            "Incomplete Watson–Crick or stacking restraint set")
    require(text.startswith("refinement {\n") and text.endswith("}\n"), "Unexpected PHIL wrapper")
    phil = text[len("refinement {\n"):-2]
    # Allow distant, explicitly drawn contacts at intake. Do not infer any extra bonds.
    phil += _check_phil(phil) + "geometry_restraints.edits.excessive_bond_distance_limit = 50\n"
    return forces, counts, phil


def _prepare(model, pairs, out):
    from nasolve.cif_explicit_na_policy import _implementation
    raw, keys, seq, atoms = _inventory(model)
    pairs = [(tuple(a), tuple(b)) for a, b in pairs]
    joins, cross, stacks = _paths(seq, pairs)
    xyz = _xyz(raw)
    job = dict(sites=seq, keys=keys, joins=joins, crossovers=cross, pairs=pairs, stacks=stacks, stages=_STAGES,
               guide=xyz.tolist(), restraints=_implementation())
    (out/"source.pdb").write_bytes(raw)
    seed, job["transport"] = _seed(keys, xyz, job)
    # Keep the same Cartesian frame. Leave enough vacuum to exclude even a
    # translated copy from the short-range interactions, then check the proxies.
    size = np.ptp(seed, axis=0)+80
    require(max(size) < 10000, "Isolation cell outside PDB range")
    header = "CRYST1%9.3f%9.3f%9.3f  90.00  90.00  90.00 P 1           1\n" % tuple(size)
    local = header.encode("ascii") + b"".join(
        line for line in raw.splitlines(keepends=True) if not line.startswith((b"HEADER", b"CRYST1")))
    seed_bytes = _write(local, seed)
    job["seed"] = _inspect(keys, _xyz(seed_bytes), job)
    (out/"seed.pdb").write_bytes(seed_bytes)
    job["forces"], job["counts"], phil = _forces(seq, pairs, stacks, atoms)
    (out/"geometry.phil").write_text(phil, encoding="ascii")
    job["inputs"] = {name: file_sha256(out/name) for name in ("source.pdb", "seed.pdb", "geometry.phil")}
    job["worker"] = file_sha256(Path(__file__))
    _save(out/"intent.json", job)
    return job


# Reference springs fade on the original sugar and glycosidic frame, never on a torn oxygen.
_STAGES = ((1., 240), (.4, 300), (.16, 360))


def _relax(geo, flex, job, keys, order, x, report):
    from nasolve._helix_native import barrier
    from nasolve.register_recovery_native import _derivatives
    ix = {k: i for i, k in enumerate(keys)}
    reverse = np.argsort(order)
    markers = np.array([
        [ix[c, i, name] for name in ("C1'", "C3'", "C4'", "O4'", *(
            ("N9", "C4") if base in "AG" else ("N1", "C2")))]
        for c, seq in job["sites"].items() for i, base in enumerate(seq, 1)])
    ref = np.array(job["guide"])[markers]
    cage, sugar = _indices(job, keys)
    cv, sv = volumes(x, cage), volumes(x, sugar)
    for scale, limit in _STAGES:
        start = time.monotonic()
        weights = np.array([25., 4., 4., 4., 8., 4.])[None, :, None]*scale

        def objective(flat):
            y = flat.reshape(-1, 3)
            native = geo.energies_sites(sites_cart=flex.vec3_double(y[order].tolist()),
                                        compute_gradients=True, normalization=False)
            gradient = np.asarray(native.gradients)[reverse]
            delta = y[markers]-ref
            force = weights*delta
            np.add.at(gradient, markers.ravel(), (2*force).reshape(-1, 3))
            energy = float(native.target + np.sum(force*delta))
            energy += barrier(y, cage, cv, .22, 15., gradient)
            energy += barrier(y, sugar, sv, .65, 1600., gradient)
            require(np.isfinite(energy) and np.isfinite(gradient).all(), "Non-finite geometry objective")
            return float(energy), gradient.ravel()

        initial, g = objective(x.ravel())
        if not report["stages"]:
            report["gradient_checks"] = _derivatives(objective, x.ravel(), g)
            _save(Path("admission.json"), report)
        fit = minimize(objective, x.ravel(), jac=True, method="L-BFGS-B",
                       options=dict(maxiter=limit, maxfun=int(2.2*limit), maxcor=12, maxls=28,
                                    ftol=1.e-10, gtol=3.e-4))
        x = fit.x.reshape(-1, 3)
        shift = np.linalg.norm(x[markers[:, 0]]-ref[:, 0], axis=1)
        report["stages"].append(dict(scale=scale, limit=limit, iterations=int(fit.nit),
                                     reason=str(fit.message), converged=bool(fit.success),
                                     initial=initial, final=float(fit.fun), seconds=time.monotonic()-start,
                                     max_C1_shift_A=float(max(shift)), rms_C1_shift_A=float(np.mean(shift**2)**.5)))
        _save(Path("progress.json"), report)
        require(fit.status in (0, 1) and fit.fun <= initial+1.e-6, "Native geometry stage failed")
    return x


def _native():
    """Reopen the rounded result on an entirely new geometry manager."""
    import gemmi
    import iotbx.phil
    from cctbx import geometry_restraints as gr
    from cctbx.array_family import flex
    from mmtbx.command_line import geometry_minimization as engine
    from nasolve.cif_parallelity_kernel import ParallelityKernel
    from nasolve.register_recovery_graph import check_graph, covalent
    from nasolve.register_recovery_native import _crystal_frame, _native_keys, _runtime

    job = _read("intent.json")
    _verify(job, Path.cwd())
    keys = list(map(tuple, job["keys"]))
    phil = Path("geometry.phil")
    _, unused = engine.master_params().fetch(
        sources=[iotbx.phil.parse(phil.read_text())], track_unused_definitions=True)
    require(not unused, "Native geometry engine did not accept every parameter")
    report = dict(runtime=_runtime(), stages=[], intent_sha256=file_sha256(Path("intent.json")))

    class Completed(Exception):
        pass

    class Worker(engine.run):
        def minimization(self, prefix):
            atoms = self.model.get_hierarchy().atoms()
            native_keys = _native_keys(atoms, job["sites"])
            require(len(native_keys) == len(keys) and set(native_keys) == set(keys), "Native atoms changed")
            _crystal_frame(gemmi.read_structure(str(pdb)), self.model)
            ix = {k: i for i, k in enumerate(keys)}
            order = np.array([ix[k] for k in native_keys])
            x = _xyz(pdb.read_bytes())
            require(np.allclose(x[order], np.asarray(atoms.extract_xyz()), atol=1.e-8, rtol=0),
                    "Native coordinates changed")
            geo = self.model.get_restraints_manager().geometry
            graph, _, proxies = check_graph(geo, atoms.extract_xyz(), native_keys, job)
            require(graph["image_nonbonded_proxies"] == 0, "Isolation box failed")
            report[phase] = dict(graph=graph, geometry=_inspect(keys, x, job),
                                 covalent=covalent(geo, proxies, x[order], native_keys, report_outliers=True))
            if phase == "before":
                stock = gr.parallelity_residual_sum
                kernel = ParallelityKernel(gr, flex)
                gr.parallelity_residual_sum = kernel
                try:
                    result = _relax(geo, flex, job, keys, order, x, report)
                finally:
                    gr.parallelity_residual_sum = stock
                report["parallelity"] = kernel.statistics()
                require(report["parallelity"]["gradient_calls"] > 0, "Missing parallelity gradients")
                written.write_bytes(_write(pdb.read_bytes(), result))
            raise Completed()

    written = Path("written-box.pdb")
    with Path("geometry.log").open("x") as log:
        for phase, pdb in (("before", Path("seed.pdb")), ("after", written)):
            try:
                Worker(args=[str(pdb.resolve()), str(phil.resolve())], log=log)
            except Completed:
                continue
            raise ValueError("Missing native geometry callback")
    report["rounded_sha256"] = file_sha256(written)
    _save(Path("native.json"), report)


def _verify(job, out):
    require(file_sha256(Path(__file__)) == job["worker"], "Training geometry code changed")
    for name, digest in job["inputs"].items():
        require(file_sha256(out/name) == digest, f"Geometry input changed: {name}")


def _pin(path):
    return dict(path=path.name, sha256=file_sha256(path))


def _run(out, installation, timeout, receipt):
    from nasolve.campaign_process import process_alive, run_owned_command
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("PYTHON", "PHENIX", "LIBTBX", "CONDA", "DYLD"))}
    env.update({k: "1" for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
                                  "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS", "PYTHONNOUSERSITE")})
    owner = {}

    def save(doc):
        owner.update(doc)
        _save(out/"owner.json", doc)

    executable = installation.executables.get("phenix.python")
    require(executable, "Require phenix.python in the selected installation")
    start = time.monotonic()
    try:
        receipt["exit_code"] = run_owned_command(
            [str(executable), str(Path(__file__).resolve())], cwd=out, environment=env,
            log_path=out/"worker.log", timeout_seconds=timeout, on_process=save)
    finally:
        receipt.update(native_seconds=time.monotonic()-start, stopped=bool(owner) and process_alive(owner) is False)
    require(receipt["exit_code"] == 0 and receipt["stopped"], f"Check {out/'worker.log'} and geometry.log")


def _contact_review(keys, xyz, forces):
    """Keep hydrogen-bond outliers distinct from covalent strain in the same coordinates."""
    from scipy.spatial import cKDTree
    ix = {k: i for i, k in enumerate(keys)}
    flagged, count = [], 0
    for row in forces:
        if row["kind"] != "bond":
            continue
        a, b = map(tuple, row["atoms"])
        d = math.dist(xyz[ix[a]], xyz[ix[b]])
        z = (d-row["distance_ideal"])*math.sqrt(row["weight"])
        count += 1
        if abs(z) > 4:
            flagged.append(dict(atoms=[a, b], distance_A=d, target_A=row["distance_ideal"], widths=z))
    shorts = []
    for i, j in cKDTree(xyz).query_pairs(2.2):
        a, b = keys[i], keys[j]
        if a[0] == b[0] and abs(a[1]-b[1]) <= 1:
            continue
        d = math.dist(xyz[i], xyz[j])
        if d < 2.2:
            shorts.append((d, a, b))
    closest = None
    if shorts:
        d, a, b = min(shorts)
        closest = dict(atoms=[a, b], distance_A=d)
    return dict(distances=count, beyond_four_widths=flagged,
                nonadjacent_lt_2_2_A=len(shorts), closest=closest)


def _finish(out, model, job, receipt):
    _verify(job, out)
    require(file_sha256(model) == job["inputs"]["source.pdb"] and _pin(out/"intent.json") == receipt["intent"],
            "Changed cut or geometry intent")
    native = _read(out/"native.json")
    require(native["intent_sha256"] == receipt["intent"]["sha256"]
            and native["rounded_sha256"] == file_sha256(out/"written-box.pdb"), "Changed native readback")
    require(native["before"]["graph"] == native["after"]["graph"]
            and native["after"]["graph"]["links"] == len(job["joins"]), "Written graph differs")
    rounded = (out/"written-box.pdb").read_bytes()
    xyz = _xyz(rounded)
    require(_write((out/"seed.pdb").read_bytes(), xyz) == rounded, "Changed native writer inventory")
    output = out/"repaired.pdb"
    raw = (out/"source.pdb").read_bytes()
    writer = _write(raw, xyz)
    require(_write(writer, _xyz(raw)) == raw, "Non-coordinate fields changed")
    check = _inspect(job["keys"], _xyz(writer), job)
    measured = native["after"]["geometry"]
    require(all(np.allclose(value, measured[k], rtol=0, atol=1.e-10) for k, value in check.items()),
            "Written phosphate geometry differs")
    receipt["review"] = _contact_review(job["keys"], xyz, job["forces"])
    output.write_bytes(writer)
    receipt.update(status="GEOMETRY_WRITTEN", links=check["links"], native=_pin(out/"native.json"),
                   output=_pin(output), converged=[s["converged"] for s in native["stages"]])
    return output


def repair(model: Path, pairs: list[tuple[tuple[str, int], tuple[str, int]]], destination: Path, *,
           phenix_root: Path | None, timeout: int) -> Path:
    """Repair a single explicit 5′-OH cut for training. No data, crystal mates or ranking."""
    from subprocess import TimeoutExpired
    from nasolve.config import load_config
    from nasolve.phenix_runtime import discover_phenix

    out = Path(destination).resolve()
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    receipt = dict(schema="nasolve.training-geometry/1", status="HOLD", output=None, timeout=timeout,
                   treatment="Isolated P1 geometry, drawn interior pairs and within-rod stacking only. "
                             "No tip pairing, crystal neighbours, diffraction, recut or selection.")
    try:
        require(isinstance(timeout, int) and timeout > 0, "Require positive timeout seconds")
        job = _prepare(model, pairs, out)
        receipt.update(intent=_pin(out/"intent.json"), preparation_seconds=time.monotonic()-start,
                       source=_pin(out/"source.pdb"), pairs=len(pairs), crossovers=job["crossovers"])
        installation = discover_phenix(load_config(), explicit=phenix_root)
        receipt["phenix"] = installation.version
        _run(out, installation, timeout, receipt)
        return _finish(out, model, job, receipt)
    except Exception as exc:
        receipt["error"] = str(exc)
        if isinstance(exc, TimeoutExpired):
            receipt["status"] = "TIMEOUT"
        raise ValueError(f"Training geometry {receipt['status']} in {out}: {exc}") from exc
    finally:
        receipt["seconds"] = time.monotonic()-start
        _save(out/"receipt.json", receipt)


if __name__ == "__main__":
    _native()
