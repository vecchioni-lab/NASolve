"""Prepare and compare the connected parent and one geometry-checked centre recut."""
from __future__ import annotations

import argparse
from collections import Counter
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys

from .campaign_process import CampaignProcessError, run_owned_command
from .model_assessment import file_sha256
from .phenix_runtime import installation_from_candidate
from .register_diffraction_data import observations, read_factors, residuals, selection_phil, verify_selection
from .register_diffraction_geometry import _check_start, _force_signature, audit_role
from .register_recovery import PASS, _check_phil, _member, _policy, _read, _save
from .register_refinement_policy import build_policies
from .register_local_review import REFLECTION_CIF, reflection_source

ROLES = ("source", "recut")
METHOD = Path(__file__).parent / "data/restraints/register-four-cycle.phil"
NATIVE_FILES = ("refined_001.pdb", "refined_001.cif", "refined_001_final.geo", "refined_001.mtz",
                "refined_001_f_model.mtz", "refined_001.log", "refined_001.eff", "selected-data.phil", "command.json")


def _load_repair(construction, recovery, record):
    from .register_triage import _recovery, _verified_file
    model = record["artifacts"]["model"]["sha256"]
    seed = record["artifacts"]["seed_model"]["sha256"]
    _, bound = _recovery(recovery, [{"seed_sha256s": [seed]}], model)
    rec = _read(recovery)
    if (rec.get("construction_sha256") != file_sha256(construction) or bound["status"] != PASS
            or rec.get("owned_group_stopped") is not True):
        raise ValueError("A verified written geometry pass on this exact construction is required")
    root = recovery.parent
    request = _read(_member(root, "request.json", rec["request_sha256"]))
    native = _read(_verified_file(root, rec["native_return"]))
    for key in ["measurements", "written_intake"]:
        evidence = _read(_verified_file(root, native[key]))
        if evidence["written_model"] != rec["written_model"]:
            raise ValueError(f"The written recovery is not the model named in {key}")
    return _verified_file(root, rec["written_model"]), request


def _job(seed, full, omissions, model):
    sites = seed["target_sequences"]
    job = {"sites": sites, "joins": [[(c, n - 1), (c, n)] for c, seq in sites.items() for n in range(2, len(seq)+1)],
           "mapping": seed["sites"], "model": model,
           "crossovers": [r["target_edge"] for r in seed["written_joins"] if r["crossover"]],
           "named_order": [{"edge": r["target_edge"], "sign": r["named_order"]} for r in seed["written_joins"]]}
    job["forces"], _ = _policy(full, job, omissions)
    del job["mapping"]
    return job


def prepare_pair(construction, recovery, data, *, labels, free_label, test_value, out,
                 ready_set=None, data_root=None, omit_pairs=()):
    from .register_recovery_geometry import molecule, measure_bridges
    construction, recovery, data, out = (Path(v).resolve() for v in (construction, recovery, data, out))
    if out.exists():
        raise ValueError("Choose a fresh preparation directory")
    row = _read(construction)
    repaired, actual = _load_repair(construction, recovery, row)
    data_record, _ = observations(data, labels, free_label, test_value, model=repaired)
    src_hashes = {path: file_sha256(path) for path in [construction, recovery, data, repaired]}
    out.mkdir(parents=True)
    pol = build_policies(construction, out=out / "restraints", ready_set=ready_set, data_root=data_root,
                         omit_pairs=omit_pairs)
    full = _read(out / "restraints/physical-policy.json")
    seed_ref = row["artifacts"]["seed_receipt"]
    seed = _read(_member(construction.parent, seed_ref["path"], seed_ref["sha256"]))
    source_seed = _read(out / "restraints/parent/seed.json")
    files = {}
    jobs = {}
    for role, model, obj in [("source", out / "restraints" / pol["parent_B40_model"], source_seed),
                             ("recut", repaired, seed)]:
        role_dir = out / role
        role_dir.mkdir()
        dest = role_dir / ("model" + model.suffix)
        shutil.copyfile(model, dest)
        shutil.copyfile(out / "restraints" / (role + ".phil"), role_dir / "forces.phil")
        job = _job(obj, full, omit_pairs, dest.name)
        _, _, _, sites = molecule(dest, job["sites"])
        issues = measure_bridges(sites, job)
        if issues["phosphate_issues"] or issues["sugar_issues"]:
            raise ValueError(f"{role} B40 input has invalid sugar or phosphate chemistry")
        if role == "recut" and Counter(map(_force_signature, job["forces"])) != Counter(map(_force_signature, actual["forces"])):
            raise ValueError("Drawn refinement forces differ from those used by the geometry repair")
        _save(role_dir / "job.json", job)
        jobs[role] = dest.name
        for name in (dest.name, "forces.phil", "job.json"):
            files[role + "/" + name] = file_sha256(role_dir / name)
    shutil.copyfile(METHOD, out / "method.phil")
    shutil.copyfile(data, out / "observations.mtz")
    files.update({n: file_sha256(out / n) for n in ["method.phil", "observations.mtz", "restraints/restraints.json"]})
    if files["observations.mtz"] != data_record["sha256"] or any(file_sha256(p) != v for p, v in src_hashes.items()):
        raise ValueError("Input changed during preparation")
    result = {"schema": "nasolve.register-diffraction/1", "status": "PREPARED_FOR_MATCHED_FOUR_CYCLE",
              "construction_sha256": src_hashes[construction], "recovery_sha256": src_hashes[recovery],
              "source_model_sha256": pol["source_model_sha256"], "seed_model_sha256": pol["seed_model_sha256"],
              "repaired_model_sha256": src_hashes[repaired], "roles": jobs,
              "drawn_pair_count": len(pol["drawn_pairs"]), "retained_pair_count": pol["retained_pairs"],
              "omitted_pairs": pol["omitted_pairs"], "stacks": len(pol["source_within_duplex_stacks"]),
              "observations": data_record, "files": files}
    _save(out / "packet.json", result)
    return result


def _packet(root):
    packet = _read(root / "packet.json")
    pair = packet["schema"] == "nasolve.register-diffraction/1"
    if pair:
        roles, status = ROLES, "PREPARED_FOR_MATCHED_FOUR_CYCLE"
    elif packet["schema"] == "nasolve.register-rank-diffraction/1":
        roles, status = ("rank",), "PREPARED_FOR_RANK_FOUR_CYCLE"
    else:
        raise ValueError("Unsupported register diffraction packet")
    if packet["status"] != status or set(packet["roles"]) != set(roles):
        raise ValueError("Prepared register roles do not match the requested diffraction procedure")
    for role in roles:
        if packet["roles"][role] not in ("model.pdb", "model.cif"):
            raise ValueError(f"Unknown {role} model format")
    required = {"method.phil", "observations.mtz", "restraints/restraints.json"}
    required.update(f"{role}/{name}" for role in roles for name in [packet["roles"][role], "job.json", "forces.phil"])
    if required != set(packet["files"]):
        raise ValueError("Incomplete or unexpected prepared packet inventory")
    for name, digest in packet["files"].items():
        _member(root, name, digest)
    if packet["files"]["method.phil"] != file_sha256(METHOD):
        raise ValueError("The prepared diffraction method differs from the installed receiver")
    for role in roles:
        phil = (root / role / "forces.phil").read_text()
        if not phil.startswith("refinement {\n") or not phil.endswith("}\n"):
            raise ValueError("Unexpected refinement restraint declaration")
        _check_phil(phil[len("refinement {\n"):-2])
        if _read(root / role / "job.json")["model"] != packet["roles"][role]:
            raise ValueError("Role model and prepared file inventory disagree")
    meta = packet["observations"]
    actual, _ = observations(root / "observations.mtz", meta["labels"], meta["free_label"], meta["test_value"])
    role = "recut" if pair else "rank"
    expected = packet["repaired_model_sha256"] if pair else packet["seed_model_sha256"]
    if actual != meta or packet["files"][role + "/" + packet["roles"][role]] != expected:
        raise ValueError("Diffraction or repaired coordinate bindings disagree")
    return packet


def _native_version(installation):
    exported = installation.environment.get("PHENIX_VERSION")
    if exported:
        return exported
    setup = installation.root / "phenix_env.sh" if installation.root else None
    if setup and setup.is_file():
        match = re.search(r"^export PHENIX_VERSION=['\"]?([\w.+-]+)['\"]?\s*$", setup.read_text(), re.M)
        if match:
            return match[1]
    return installation.version


def _launch(root, role, phase, installation, packet, timeout, *, try_periodic_clashes):
    rel = Path(role) / phase
    cwd = root / rel
    cwd.mkdir()
    model = packet["roles"][role]
    data = "../../observations.mtz"
    meta = packet["observations"]
    (cwd / "selected-data.phil").write_text(selection_phil(meta))
    command = [str(installation.executables["phenix.refine"]), data, "../" + model, "../forces.phil",
               "../../method.phil", "selected-data.phil", f"xray_data.file_name={data}", "xray_data.labels=" + ",".join(meta["labels"]),
               f"xray_data.r_free_flags.file_name={data}", "xray_data.r_free_flags.label=" + meta["free_label"],
               f"xray_data.r_free_flags.test_flag_value={meta['test_value']}",
               "xray_data.r_free_flags.generate=False", 'main.target="auto"', "ordered_solvent=False",
               "simulated_annealing=False", "output.prefix=refined"]
    if phase == "preflight":
        command.extend(["refinement.dry_run=True", "refinement.modify_start_model.output.file_name=after-start-tidy.pdb"])
    _save(cwd / "command.json", {"argv_after_dispatcher": command[1:], "native_version": _native_version(installation),
                                "dispatcher_sha256": file_sha256(installation.executables["phenix.refine"])})
    code = run_owned_command(command, log_path=cwd / "launcher.log", cwd=cwd, environment=installation.environment,
        timeout_seconds=timeout, on_process=lambda p: _save(cwd / "process.json", p))
    if code:
        raise ValueError(f"{role} {phase} exited {code}; see {rel}/launcher.log")
    verify_selection((cwd / "refined_001.eff").read_text(), meta)
    record = {"group_stopped": True, "exit": code}
    if try_periodic_clashes:
        record["try_periodic_clashes"] = True
    if phase == "preflight":
        evidence = audit_role(cwd, _read(cwd.parent / "job.json"), preflight=True,
                              try_periodic_clashes=try_periodic_clashes)
        _save(cwd / "geometry.json", evidence)
        names = ["refined_001.geo", "refined_001.eff", "refined_001.log", "after-start-tidy.pdb", "geometry.json",
                 "selected-data.phil", "command.json"]
    else:
        names = NATIVE_FILES
        # Earlier native receipts name the model CIF only. Keep the original
        # inventory exact and bind a separate reflection writer when present.
        sidecar = cwd / REFLECTION_CIF
        if sidecar.is_symlink():
            raise ValueError("Redirected reflection CIF")
        if sidecar.exists():
            record["reflection_cif_sha256"] = file_sha256(sidecar)
    record["files"] = {name: file_sha256(cwd / name) for name in names}
    _save(cwd / "terminal.json", record)
    return record


def run_pair(packet_file, *, out, phenix, timeout=900, try_periodic_clashes=False):
    if not 1 <= timeout <= 7200:
        raise ValueError("Each native-stage timeout must be between 1 and 7,200 seconds")
    packet_file, out = Path(packet_file).resolve(), Path(out).resolve()
    if packet_file.name != "packet.json" or out.exists():
        raise ValueError("Run a prepared packet.json in a fresh output directory")
    packet = _packet(packet_file.parent)
    if try_periodic_clashes and packet["schema"] != "nasolve.register-rank-diffraction/1":
        raise ValueError("--try-periodic-clashes is only for an unchanged rank from prepare-rank")
    installation = installation_from_candidate(Path(phenix), "matched diffraction", os.environ)
    out.mkdir(parents=True)
    for name, digest in packet["files"].items():
        dest = out / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(_member(packet_file.parent, name, digest), dest)
    shutil.copyfile(packet_file, out / "packet.json")
    _packet(out)
    run = {"schema": "nasolve.register-diffraction-run/1", "status": "UNTESTED", "native_version": _native_version(installation),
           "packet_sha256": file_sha256(out / "packet.json"), "preflight": {}, "native": {}, "reason": None}
    if try_periodic_clashes:
        run["try_periodic_clashes"] = True
    _save(out / "run.json", run)
    try:
        for phase in ("preflight", "native"):
            for role in packet["roles"]:
                run[phase][role] = _launch(out, role, phase, installation, packet, timeout,
                                           try_periodic_clashes=try_periodic_clashes)
                _save(out / "run.json", run)
        run["status"] = _closed_status("rank" not in packet["roles"], try_periodic_clashes)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, CampaignProcessError,
            subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        run["reason"] = str(exc) or "Interrupted"
        _save(out / "run.json", run)
        raise
    _save(out / "run.json", run)
    return inspect_pair(out, out / "readback")


def _closed_status(pair, trial):
    if trial:
        if pair:
            raise ValueError("A periodic contact trial requires one unchanged rank")
        return "RANK_CONTACT_TRIAL_CLOSED"
    return "BOTH_NATIVE_WRITERS_CLOSED" if pair else "RANK_NATIVE_WRITER_CLOSED"


def _check_trial(run, terminal, *, pair):
    trial = run.get("try_periodic_clashes", False)
    if (type(trial) is not bool or run["status"] != _closed_status(pair, trial)
            or terminal.get("try_periodic_clashes", False) is not trial):
        raise ValueError("Periodic contact policy differs between the run and its native stages")
    return trial


def inspect_pair(run_root, out, *, ends_from=None, local_review=False, reflection_sha256=None):
    root = Path(run_root).resolve()
    if Path(out).is_symlink():
        raise ValueError("Choose a new readback directory")
    out = Path(out).resolve()
    if local_review and ends_from is None:
        raise ValueError("Use --ends-from with the unchanged rank construction for --local-review")
    if reflection_sha256 is not None and not local_review:
        raise ValueError("--reflection-sha256 is only for --local-review on a verified older run")
    if local_review and out.is_relative_to(root):
        raise ValueError("Keep the local review outside the immutable run")
    if out.exists() or out.is_symlink():
        raise ValueError("Choose a new readback directory")
    run = _read(root / "run.json")
    packet = _packet(root)
    pair = packet["schema"] == "nasolve.register-diffraction/1"
    if ends_from is not None and (pair or file_sha256(ends_from) != packet["construction_sha256"]):
        raise ValueError("Terminal inspection requires the unchanged rank's original construction.json")
    closed = _closed_status(pair, run.get("try_periodic_clashes", False))
    if (run["schema"] != "nasolve.register-diffraction-run/1" or run["status"] != closed
            or run["packet_sha256"] != file_sha256(root / "packet.json")):
        raise ValueError("The required four-cycle writers must be closed before readback")
    for phase in ("preflight", "native"):
        for role in packet["roles"]:
            stage = root / role / phase
            terminal = _read(stage / "terminal.json")
            if terminal != run[phase][role] or not terminal["group_stopped"] or terminal["exit"] != 0:
                raise ValueError(f"Unclosed native {role} {phase}")
            trial = _check_trial(run, terminal, pair=pair)
            if phase == "native" and set(terminal["files"]) != set(NATIVE_FILES):
                raise ValueError("Incomplete native writer inventory")
            if phase == "native":
                reflection_source(stage, terminal, reflection_sha256)
            for name, digest in terminal["files"].items():
                _member(stage, name, digest)
            if phase == "preflight":
                start = _read(_member(stage, "geometry.json", terminal["files"]["geometry.json"]))
                _check_start(start, try_periodic_clashes=trial)
            if (stage / "selected-data.phil").read_text() != selection_phil(packet["observations"]):
                raise ValueError("Native staged original data selection changed")
            verify_selection((stage / "refined_001.eff").read_text(), packet["observations"])
    meta = packet["observations"]
    _, original = observations(root / "observations.mtz", meta["labels"], meta["free_label"], meta["test_value"])
    result = {"schema": "nasolve.register-diffraction-comparison/1" if pair else "nasolve.register-rank-diffraction-result/1",
              "status": "MATCHED_WRITERS_FOR_REVIEW" if pair else "WRITTEN_RANK_FOR_REVIEW",
              "run_sha256": file_sha256(root / "run.json"), "native_version": run["native_version"], "roles": {}}
    selected = {}
    out.mkdir(parents=True)
    for role in packet["roles"]:
        folder = root / role / "native"
        geom = audit_role(folder, _read(root / role / "job.json"), preflight=False)
        fit, selected[role] = read_factors(folder, original, meta["test_value"], frame=meta)
        _save(out / (role + "-geometry.json"), geom)
        result["roles"][role] = {"diffraction": fit, "geometry": {"file": role + "-geometry.json",
            "sha256": file_sha256(out / (role + "-geometry.json"))},
            "writer": {"path": f"{role}/native/refined_001.pdb",
                       "sha256": run["native"][role]["files"]["refined_001.pdb"]}}
    if not pair:
        if trial:
            result["status"] = "PERIODIC_CONTACT_TRIAL_FOR_REVIEW"
            key = "directed_periodic_contacts_under_2_2_A"
            result["periodic_trial"] = {"initial_directed": len(start[key]), "final_directed": len(geom[key])}
        if ends_from is not None:
            from .register_rank_interfaces import inspect_interfaces
            terminal_path = out / "terminal-interfaces.json"
            interfaces = inspect_interfaces(ends_from, root / "rank" / packet["roles"]["rank"],
                                             root / result["roles"]["rank"]["writer"]["path"])
            _save(terminal_path, interfaces)
            if local_review:
                from .register_local_review import review
                report = review(root / "rank/native", ends_from, interfaces, run["native"]["rank"],
                                reflection_sha256, meta, original, selected["rank"], geom,
                                fit=fit, periodic_trial=result.get("periodic_trial"))
                local = out / "local-review.json"
                _save(local, report)
                result["local_review"] = {"file": local.name, "sha256": file_sha256(local)}
            result["terminal_interfaces"] = {"file": terminal_path.name, "sha256": file_sha256(terminal_path)}
        _save(out / "rank.json", result)
        return result
    common = sorted(selected["source"].keys() & selected["recut"].keys())
    result["common_native_membership"] = {"working": sum(original[h][2] != meta["test_value"] for h in common),
        "test": sum(original[h][2] == meta["test_value"] for h in common),
        "indices": common, "own_processed_F": {r: residuals(selected[r], common, meta["test_value"]) for r in ROLES},
        "identical_native_F_and_SIGF": all((selected["source"][h][0], selected["source"][h][3]) ==
                                           (selected["recut"][h][0], selected["recut"][h][3]) for h in common)}
    _save(out / "comparison.json", result)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    restraints = sub.add_parser("restraints", help="Compile ordered drawn pairs and shared duplex stacks")
    pair = sub.add_parser("prepare", help="Prepare matched B40 parent and geometry-checked recut inputs")
    rank = sub.add_parser("prepare-rank", help="Prepare one accepted connected PostMR rank with its drawn duplex forces")
    for p in (restraints, pair, rank):
        p.add_argument("construction", type=Path)
        p.add_argument("--phenix-ready-set", type=Path, help="Locate the installed canonical CCD dictionaries")
        p.add_argument("--data-root", type=Path, help="NASolve data directory containing ligands/CODE.cif")
        p.add_argument("--out", required=True, type=Path)
    for p in (restraints, pair):
        p.add_argument("--omit-pair", nargs=2, action="append", default=[], metavar=("DRAWING_SITE", "PARTNER"))
    pair.add_argument("recovery", type=Path)
    for p in (pair, rank):
        p.add_argument("--observations", required=True, type=Path)
        p.add_argument("--intensities", nargs=2, required=True, metavar=("I", "SIGI"))
        p.add_argument("--free-label", required=True)
        p.add_argument("--test-flag-value", required=True, type=int)
    rank.add_argument("--postmr", required=True, type=Path, help="The selected AutoMR run's PostMR/report.json")
    rank.add_argument("--processing-mtz", type=Path, help="Common processing MTZ if F and I were supplied separately")
    run = sub.add_parser("run", help="Check all prepared starts, then refine each for four native cycles")
    run.add_argument("packet", type=Path)
    run.add_argument("--phenix", required=True, type=Path, help="Installed Phenix root, setup script or program")
    run.add_argument("--timeout", type=int, default=900, help="Seconds per native stage")
    run.add_argument("--try-periodic-clashes", action="store_true",
                     help="Try an unchanged rank despite initial crystal contacts below 2.2 Å. "
                          "Inspect both the final packing and the intended interfaces.")
    run.add_argument("--out", required=True, type=Path)
    read = sub.add_parser("inspect", help="Recheck closed native writers and signed observations")
    read.add_argument("run", type=Path)
    read.add_argument("--ends-from", type=Path, metavar="CONSTRUCTION",
                      help="Measure the accepted rank's registered two-base 5′ contacts before and after refinement")
    read.add_argument("--local-review", action="store_true",
                      help="With --ends-from, check the written joins, nearest sticky images and native CIFs offline")
    read.add_argument("--reflection-sha256", help="Previously archived reflection CIF digest for a legacy rank")
    read.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action in ("restraints", "prepare"):
            options = {"out": args.out, "omit_pairs": args.omit_pair, "data_root": args.data_root,
                       "ready_set": args.phenix_ready_set}
            if args.action == "restraints":
                build_policies(args.construction, **options)
            else:
                prepare_pair(args.construction, args.recovery, args.observations, labels=args.intensities,
                             free_label=args.free_label, test_value=args.test_flag_value, **options)
        elif args.action == "prepare-rank":
            from .register_rank_refinement import prepare_rank
            prepare_rank(args.construction, args.postmr, args.observations, labels=args.intensities,
                         free_label=args.free_label, test_value=args.test_flag_value, out=args.out,
                         data_root=args.data_root, ready_set=args.phenix_ready_set, processing=args.processing_mtz)
        elif args.action == "run":
            result = run_pair(args.packet, out=args.out, phenix=args.phenix, timeout=args.timeout,
                              try_periodic_clashes=args.try_periodic_clashes)
        else:
            result = inspect_pair(args.run, args.out, ends_from=args.ends_from, local_review=args.local_review,
                                  reflection_sha256=args.reflection_sha256)
        if args.action in ("run", "inspect"):
            if trial := result.get("periodic_trial"):
                print(f"Periodic contact trial for review. Directed contacts below 2.2 Å "
                      f"{trial['initial_directed']} before, {trial['final_directed']} after. "
                      "Check the intended end contacts separately.")
            if args.action == "inspect" and not args.local_review:
                from .register_diffraction_data import scale_warning
                for role, row in result["roles"].items():
                    if reason := scale_warning(row["diffraction"]):
                        print(f"{role} · {reason}", file=sys.stderr)
            if args.action == "inspect" and args.local_review:
                from .register_local_review import show
                ref = result["local_review"]
                report = _read(_member(args.out.resolve(), ref["file"], ref["sha256"]))
                show(report)
                print(args.out.resolve())
                return 2 if report["status"] == "HOLD" else 0
    except (ValueError, OSError, RuntimeError, KeyError, TypeError, ImportError,
            CampaignProcessError, subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
        print(f"Register refinement: {exc}", file=sys.stderr)
        return 2
    print(args.out.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
