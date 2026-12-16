"""Accommodate one centre phosphate bridge on a constructed fixed-track DNA model."""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys

from .campaign_process import CampaignProcessError, run_owned_command
from .model_assessment import file_sha256

SCHEMA = "nasolve.register-recovery/1"
SEED_STATUS = "COORDINATE_SEED_FOR_GEOMETRY_REVIEW"
PASS = "WRITTEN_GEOMETRY_PASS"
HOLD = "MEASURED_GEOMETRY_HOLD"
UNTESTED = "UNTESTED"


def _read(path):
    return json.loads(Path(path).read_bytes())


def _save(path, record):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def _member(root, relative, expected):
    path = (root / relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root) or not path.is_file():
        raise ValueError(f"Missing or uncontained construction member {relative!r}")
    if file_sha256(path) != expected:
        raise ValueError(f"Construction member changed: {relative}")
    return path


def _validate_sugars(paths, root, record, seed):
    import gemmi
    from .nick_catcher import _alt, _name, _read_model
    from .fixed_track_register import _model_residues
    parent, model = _read_model(paths["model"], record["source_model_number"], gemmi)
    source = _model_residues(model, gemmi)
    written, target = _read_model(paths["seed_model"], None, gemmi)
    if (parent.find_spacegroup() != written.find_spacegroup()
            or not parent.cell.frac.approx(written.cell.frac, 1e-6)):
        raise ValueError("Placed source and seed have different crystal frames")
    if not written.cell.is_crystal() or not written.find_spacegroup():
        raise ValueError("Real crystal cell and space group required for native packing review")
    target = _model_residues(target, gemmi)
    preview = _read(_member(root, "identity-preview.json", record["files"]["identity-preview.json"]))
    labels = {tuple(s["source_drawing"]): s for s in preview["sites"]}
    for row in seed["sites"]:
        key = tuple(row["source_model"])
        track = labels[tuple(row["target_drawing"])]
        if (tuple(track["model"]) != key or row["source_base"] != row["target_base"]
                or not row["target_base"] == source[key][0].name[-1]):
            raise ValueError("Recut must retain placed sugar and base identities")
        a, b = source[key][0], target[(*row["target_linear"], "")][0]
        old = [v.pos.tolist() for v in a if v.occ > 0 and _name(v) == "C1'" and _alt(v) in ("", track["altloc"])]
        new = [v.pos.tolist() for v in b if v.occ > 0 and _name(v) == "C1'" and not _alt(v)]
        if len(old) != 1 or len(new) != 1 or old != new or old[0] != track["C1_A"]:
            raise ValueError(f"Source and constructor C1′ positions differ at {key}")


def prepare(construction, *, unchanged_rank=False):
    """Verify the complete constructor packet for a centre recut or unchanged rank."""
    construction = Path(construction).resolve()
    root = construction.parent
    record = _read(construction)
    if record["schema"] != "nasolve.drawn-register-construction/1" or record["status"] != SEED_STATUS:
        raise ValueError("Require a coordinate seed from the drawing constructor")
    files = record["files"]
    for name, digest in files.items():
        _member(root, name, digest)
    refs = record["artifacts"]
    paths = {role: _member(root, ref["path"], ref["sha256"]) for role, ref in refs.items()}
    if any(files.get(ref["path"]) != ref["sha256"] for ref in refs.values()):
        raise ValueError("Artifact and construction file hashes disagree")
    seed = _read(paths["seed_receipt"])
    if (seed["schema"] != "nasolve.fixed-track-seed/1" or seed["status"] != SEED_STATUS
            or seed["written_model"]["sha256"] != refs["seed_model"]["sha256"]
            or any(seed["sources"][k]["sha256"] != refs[k]["sha256"] for k in ("model", "target", "ledger"))):
        raise ValueError("Seed lineage differs from the bound construction")
    centre = record["centre"]
    count = 0 if unchanged_rank else 1
    if (record["rod_shift"] != 0 or seed["rod_shift"] != 0 or seed["changed_bases"] != 0
            or seed["centre"] != centre or seed["centre_start"] != record["target_centre_start"]
            or (record["source_centre_start"] == record["target_centre_start"]) != unchanged_rank
            or len(seed["new_bridges"]) != count or len(seed["removed_edges"]) != count):
        expected = "an unchanged cut" if unchanged_rank else "one centre recut"
        raise ValueError(f"Require {expected} with unchanged arm assignment and base identities")
    sites = seed["target_sequences"]
    inventory = seed["terminal_phosphate_inventory"]
    if (set(inventory) != set(sites) or any(inventory.values())
            or any(not seq or set(seq) - set("ACGT") for seq in sites.values())
            or seed["scattering"] != {"occupancy": 1.0, "isotropic_B_A2": 40.0}):
        raise ValueError("Recovery supports canonical DNA with a 5′ hydroxyl on every chain and B40/Q1")
    joins = [[(c, i - 1), (c, i)] for c, seq in sites.items() for i in range(2, len(seq) + 1)]
    rows = seed["written_joins"]
    expected = {tuple(edge) for edge in joins}
    if (len(rows) != len(expected) or {tuple(map(tuple, r["target_edge"])) for r in rows} != expected
            or not all(r["named_order_kept"] for r in rows) or seed["written_sugar_hand_issues"]):
        raise ValueError("Constructor phosphate, link or sugar readback is incomplete")
    new = seed["new_bridges"][0]["target_edge"] if seed["new_bridges"] else None
    if [r["target_edge"] for r in rows if not r["conserved"]] != ([new] if new else []):
        raise ValueError("The written graph must match the declared physical cut")
    if new and (new[0][0] != centre or any(s[0] != centre for s in seed["removed_edges"][0]["source_drawing"])):
        raise ValueError("The constructed and removed edges must be the single physical centre-strand change")
    drawing_to_linear = {tuple(s["target_drawing"]): tuple(s["target_linear"]) for s in seed["sites"]}
    expected_sites = {(c, i) for c, seq in sites.items() for i in range(1, len(seq) + 1)}
    if (set(drawing_to_linear) != expected_sites or set(drawing_to_linear.values()) != expected_sites
            or len(seed["sites"]) != len(expected_sites) or seed["fixed_C1_count"] != len(expected_sites)):
        raise ValueError("The fixed C1′ register must cover every target site exactly once")
    _validate_sugars(paths, root, record, seed)
    return dict(input_model=paths["seed_model"], sites=sites, joins=joins, new_edge=new,
                named_order=[{"edge": r["target_edge"], "sign": r["named_order"]} for r in rows],
                crossovers=[r["target_edge"] for r in rows if r["crossover"]],
                mapping=seed["sites"], source_model_sha256=refs["model"]["sha256"],
                seed_model_sha256=refs["seed_model"]["sha256"])


def _site(site):
    chain, number = site.rsplit(":", 1)
    if not chain or int(number) < 1:
        raise ValueError("Use drawing sites CHAIN:POS with positive positions")
    return chain, int(number)


def _policy(policy, job, omissions):
    from .pre_mr_parts import _required_atoms
    from .cif_na_policy import _signature
    site_map = {tuple(s["target_drawing"]): tuple(s["target_linear"]) for s in job["mapping"]}
    skipped = {frozenset(map(_site, pair)) for pair in omissions}
    if len(skipped) != len(omissions) or any(len(p) != 2 or p - site_map.keys() for p in skipped):
        raise ValueError("Repeated, identical or unknown drawing sites in omitted pair")
    identities = {row["label"]: row for row in policy["atom_identities"]}
    if len(identities) != len(policy["atom_identities"]):
        raise ValueError("Force-policy atom labels must be unique")
    resolved = {}
    counts = dict.fromkeys(skipped, 0)
    expected, seen = [], set()
    fields = {"bond": "distance_ideal", "angle": "angle_ideal", "parallelity": "target_angle_deg"}
    for raw in policy["compiled_requests"]:
        kind = raw["kind"]
        if kind not in fields or raw.get("action", "add") != "add":
            raise ValueError(f"Unsupported geometry force {kind!r}")
        target, weight = raw[fields[kind]], raw["weight"]
        if (not math.isfinite(target) or not math.isfinite(weight) or weight <= 0
                or (kind == "bond" and target <= 0)):
            raise ValueError(f"Invalid {kind} force target or weight")
        row = {"kind": kind, fields[kind]: target, "weight": weight}
        drawing_sites = set()
        for key in ("atoms", "j_atoms") if kind == "parallelity" else ("atoms",):
            row[key] = []
            labels = raw[key]
            if len(set(labels)) != len(labels) or (kind == "parallelity" and len(labels) < 3
                    or kind == "angle" and len(labels) != 3 or kind == "bond" and len(labels) != 2):
                raise ValueError(f"Invalid {kind} force membership")
            for label in labels:
                atom = identities[label]
                ident, name = atom["identity"], atom["atom_id"]
                draw = ident["chain_id"], int(ident["resseq"])
                c, i = site_map[draw]
                base = job["sites"][c][i - 1]
                if (ident["resname"] != "D" + base or ident.get("altloc", "").strip()
                        or ident.get("icode", "").strip() or atom["element"] != name[0]
                        or name not in _required_atoms(base, i)):
                    raise ValueError(f"Force-policy chemical identity differs at {label}")
                atom_key = c, i, name
                if resolved.setdefault(atom_key, label) != label:
                    raise ValueError(f"Ambiguous force-policy identity at {atom_key}")
                row[key].append(atom_key)
                drawing_sites.add(draw)
        signature = _signature(kind, row, values=False)
        if signature in seen:
            raise ValueError(f"Repeated force-policy membership {signature}")
        seen.add(signature)
        if frozenset(drawing_sites) in skipped:
            counts[frozenset(drawing_sites)] += 1
        else:
            expected.append(row)
    if not expected or any(n == 0 for n in counts.values()):
        raise ValueError("Require explicit retained forces and at least one force per declared omitted pair")
    return expected, [{"sites": sorted(p), "removed_force_count": n} for p, n in sorted(counts.items(), key=lambda kv: sorted(kv[0]))]


def _check_phil(text):
    """Accept explicit base forces and the geometry-only switches qualified by this receiver."""
    from .cif_na_policy import _parse
    switches = {"fix_rotamer_outliers": "false", "write_geo_file": "false", "minimization.macro_cycles": "1",
                "minimization.riding_h": "false", "pdb_interpretation.ncs_search.enabled": "false",
                "pdb_interpretation.sort_atoms": "false", "pdb_interpretation.restraints_library.cdl": "false",
                "pdb_interpretation.restraints_library.cdl_nucleotides.enable": "false",
                "pdb_interpretation.secondary_structure.enabled": "false"}
    targets = {"bond": "distance_ideal", "angle": "angle_ideal", "parallelity": "target_angle_deg"}
    allowed = {"recovery", "recovery.geometry_restraints", "recovery.geometry_restraints.edits"}
    for setting in switches:
        pieces = setting.split(".")
        allowed.update("recovery." + ".".join(pieces[:n]) for n in range(1, len(pieces)))
    seen = {}
    nodes, _ = _parse("recovery {\n" + text + "\n}")
    for node in nodes:
        path, fields = node["path"], node["fields"]
        if path in allowed:
            for name, value in fields.items():
                key = (path + "." + name).removeprefix("recovery.")
                if switches.get(key) != value.lower() or key in seen:
                    raise ValueError(f"Unsupported geometry PHIL setting {key}={value}")
                seen[key] = value.lower()
            continue
        kind = path.removeprefix("recovery.geometry_restraints.edits.")
        if kind not in targets or node["children"]:
            raise ValueError(f"Unsupported geometry PHIL scope {path}")
        permitted = {"action", "sigma", targets[kind], "atom_selection_1", "atom_selection_2"}
        if kind == "angle":
            permitted.add("atom_selection_3")
        if (set(fields) != permitted or fields["action"] != "add"
                or not math.isfinite(float(fields["sigma"])) or float(fields["sigma"]) <= 0
                or not math.isfinite(float(fields[targets[kind]]))):
            raise ValueError(f"Unsupported geometry PHIL force {kind}")
    # Locally apply every qualified switch missing from a supplied term-only file.
    return "".join(f"{key} = {value}\n" for key, value in switches.items() if key not in seen)


def recover(construction, *, geometry_phil, force_policy, phenix_python, out, omit_pairs=(), timeout=1200):
    """Run the bounded, data-free Phenix receiver and bind the actual coordinate and geometry return."""
    construction, geometry_phil, force_policy = map(lambda p: Path(p).resolve(), (construction, geometry_phil, force_policy))
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    result = dict(schema=SCHEMA, status=UNTESTED, stage="intake", reason="Input review pending",
                  construction_sha256=None, source_model_sha256=None, seed_model_sha256=None,
                  force_policy_sha256=None, geometry_phil_sha256=None, written_model=None)
    _save(out / "recovery.json", result)
    try:
        result["construction_sha256"] = file_sha256(construction)
        construction_refs = _read(construction)["artifacts"]
        for role, field in [("model", "source_model_sha256"), ("seed_model", "seed_model_sha256")]:
            ref = construction_refs[role]
            result[field] = file_sha256(_member(construction.parent, ref["path"], ref["sha256"]))
        job = prepare(construction)
        result["force_policy_sha256"] = file_sha256(force_policy)
        result["geometry_phil_sha256"] = file_sha256(geometry_phil)
        _check_phil(geometry_phil.read_text())
        job["forces"], job["omitted_pairs"] = _policy(_read(force_policy), job, omit_pairs)
        seed = job.pop("input_model")
        job["seed"] = "seed" + seed.suffix
        shutil.copyfile(seed, out / job["seed"])
        shutil.copyfile(geometry_phil, out / "geometry.phil")
        if file_sha256(out / job["seed"]) != result["seed_model_sha256"] or file_sha256(out / "geometry.phil") != result["geometry_phil_sha256"]:
            raise ValueError("Input changed while staging geometry")
        job["geometry_phil_sha256"] = result["geometry_phil_sha256"]
        _save(out / "request.json", job)
        result.update(stage="native", reason="Native return pending", request_sha256=file_sha256(out / "request.json"))
        _save(out / "recovery.json", result)
        binary = shutil.which(str(phenix_python))
        if not binary:
            raise ValueError("Declared Phenix Python is unavailable")
        result["phenix_dispatcher_sha256"] = file_sha256(Path(binary))
        worker = Path(__file__).with_name("register_recovery_native.py")
        code = run_owned_command([os.path.abspath(binary), "-B", str(worker), str(out)],
                                 log_path=out / "worker.log", cwd=out, environment=dict(os.environ),
                                 timeout_seconds=timeout,
                                 on_process=lambda info: _save(out / "process.json", info))
        result["owned_group_stopped"] = True
        if code:
            raise ValueError(f"The native process exited {code} (see worker.log)")
        if (file_sha256(out / job["seed"]) != result["seed_model_sha256"]
                or file_sha256(out / "geometry.phil") != result["geometry_phil_sha256"]):
            raise ValueError("A staged input changed during native recovery")
        native = _read(out / "native-return.json")
        if native["request_sha256"] != result["request_sha256"] or native["status"] not in {PASS, HOLD, UNTESTED}:
            raise ValueError("Unbound or incomplete native return")
        writer, stage = native.get("written_model"), native["stage"]
        if writer:
            _member(out, writer["path"], writer["sha256"])
        if native["status"] == PASS:
            for key in ["measurements", "written_intake"]:
                ref = native[key]
                evidence = _read(_member(out, ref["path"], ref["sha256"]))
                if evidence.get("written_model") != writer:
                    raise ValueError(f"Written coordinate mismatch in {key}")
        if native["status"] == PASS and (not writer or stage != "written_geometry"):
            raise ValueError("Successful recovery requires a measured, written endpoint")
        result.update(status=native["status"], stage=stage, reason=native["reason"], written_model=writer,
                      native_return={"path": "native-return.json", "sha256": file_sha256(out / "native-return.json")})
    except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        result.update(reason="Native deadline reached" if isinstance(exc, subprocess.TimeoutExpired)
                      else "Native run interrupted", owned_group_stopped=getattr(exc, "stopped_verified", False))
    except (CampaignProcessError, OSError, KeyError, ValueError, TypeError, ImportError) as exc:
        result["reason"] = str(exc)
        if isinstance(exc, CampaignProcessError):
            result["owned_group_stopped"] = exc.stopped_verified
    _save(out / "recovery.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("construction", type=Path, help="construction.json from nasolve-register-construct")
    parser.add_argument("--geometry-phil", required=True, type=Path, help="Geometry PHIL in target-linear numbering")
    parser.add_argument("--force-policy", required=True, type=Path, help="Compiled force identities and requests in original drawing numbering")
    parser.add_argument("--omit-pair", nargs=2, metavar=("SITE1", "SITE2"), action="append", default=[],
                        help="Explicit drawing-site pair whose forces were removed from the supplied PHIL, e.g. B:17 C:7")
    parser.add_argument("--phenix-python", required=True, help="Installed phenix.python executable")
    parser.add_argument("--timeout", type=float, default=1200, help="Native wall-clock limit in seconds")
    parser.add_argument("--out", required=True, type=Path, help="New recovery directory")
    args = parser.parse_args(argv)
    try:
        result = recover(args.construction, geometry_phil=args.geometry_phil, force_policy=args.force_policy,
                         phenix_python=args.phenix_python, out=args.out, omit_pairs=args.omit_pair, timeout=args.timeout)
    except OSError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(f"{result['status']} · {result['reason']}")
    return 0 if result["status"] == PASS else 2


if __name__ == "__main__":
    raise SystemExit(main())
