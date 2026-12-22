"""Construct one unplaced seven-strand DNA molecule from ordered canonical duplexes."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory

from .model_assessment import file_sha256
from .nick_register import _json
from .pre_mr_drawing import parse_starts
from .pre_mr_parts import _layout, select_parts
from .run_context import artifact_reference

SCHEMA = "nasolve.pre-mr-whole/1"


def add_arguments(actions):
    parser = actions.add_parser("whole", help="join three unplaced canonical duplexes into their ordered physical strands")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--parts", type=Path, help="verified directory of unplaced Coot ideal duplex parts")
    source.add_argument("--layout", "--drawing", dest="design", type=Path, help="reviewed NASolve layout or NAPrep pair register")
    parser.add_argument("--target-sequences", type=Path, help="ordered physical target strands for a layout or drawing")
    parser.add_argument("--layout-order", type=Path, help="original fingerprinted FASTA for a layout numbered in a different order")
    parser.add_argument("--centre", help="strand spanning all three rods (required for a physical v1 layout)")
    parser.add_argument("--axes", nargs=3, help="three directed duplex axes in cyclic order")
    parser.add_argument("--strand-start", action="append", default=[], metavar="CHAIN=POSITION")
    parser.add_argument("--accept-issue", action="append", default=[], metavar="CODE")
    parser.add_argument("--five-prime", choices=("hydroxyl",), help="declare physical terminal chemistry for a raw NAPrep drawing")
    parser.add_argument("--coot", type=Path, help="headless Coot for fresh canonical parts")
    parser.add_argument("--regularize", action="store_true", help="also run an unplaced, geometry-only Phenix minimization")
    parser.add_argument("--phenix-root", type=Path, default=argparse.SUPPRESS,
                        help="Phenix installation for --regularize")
    parser.add_argument("--timeout", type=float, default=300., help="native geometry-minimization timeout in seconds")
    parser.add_argument("--out", type=Path, required=True)
    verify = actions.add_parser("verify-whole", help="reopen the whole-body packet and remeasure its written coordinates")
    verify.add_argument("packet",type=Path)


def _pin(path, root):
    return {**artifact_reference(path, root), "sha256":file_sha256(path)}


def _parts_fields(parts):
    _, paths, proof = select_parts(parts, None)
    if proof["schema"] != "nasolve.duplex-parts/1":
        raise ValueError("The whole-body input requires independently constructed canonical Coot duplexes")
    order,plans = _layout(parts/"target.txt",parts/"layout.json")
    from .pre_mr_whole_geometry import read_parts
    keys, xyz, rods = read_parts(paths,proof["selected"],plans)
    return proof,order,plans,keys,xyz,rods


def _publish_stage(stage, out):
    # Claim the new name exclusively before moving the complete preparation into it.
    out.mkdir()
    stage.replace(out)


def _seal(stage, out, report):
    report["schema"] = SCHEMA
    report["files"] = {
        p.relative_to(stage).as_posix(): file_sha256(p)
        for p in sorted(stage.rglob("*")) if p.is_file()
    }
    pending = stage / ".whole.json.tmp"
    _json(pending, report)
    pending.replace(stage / "whole.json")
    if stage != out:
        _publish_stage(stage, out)
    return report


def _usable(audit):
    return not (audit["short_contacts_below_2p2_A"] or audit["phosphate_issues"] or audit["sugar_issues"])


def build_whole(out, *, design=None,target=None,parts=None,axes=None,centre=None,starts=None,
                layout_order=None,accepted=(),five_prime=None,coot=None,regularize=False,phenix_root=None,timeout=300.):
    """Prepare a physical molecule. Its asymmetric-unit multiplicity is a separate input to MR."""
    from .pre_mr_parts import build_parts
    from .pre_mr_whole_input import copy_parts, crossover_topology, physical_design

    out = Path(out)
    out = out.parent.resolve() / out.name
    if out.exists() or out.is_symlink():
        raise ValueError(f"Choose a new whole-body directory: {out}")
    if (design is None)==(parts is None) or (design is not None and target is None):
        raise ValueError("Give a layout/drawing and physical target, or a verified ideal parts directory")
    if parts is not None and any(x is not None for x in (target,layout_order,coot)):
        raise ValueError("Supplied parts already bind their target sequence, coordinate source and layout")
    if not math.isfinite(timeout) or timeout<=0 or (phenix_root is not None and not regularize):
        raise ValueError("Use a positive timeout and request --regularize with an explicit Phenix root")
    starts = dict(starts or {})
    out.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=out.parent,prefix=".whole-body-") as temporary:
        stage = Path(temporary)/"packet"
        stage.mkdir()
        library = stage/"parts"
        if parts is not None:
            copy_parts(Path(parts),library)
            design, target = library/"layout.json",library/"target.txt"
        design,target = Path(design),Path(target)
        register = physical_design(stage,design,target,axes,centre,starts,layout_order,accepted,five_prime)
        if register.get("status")=="HELD_REGISTER":
            return _seal(stage,out,register)
        _json(stage/"register.json", register)
        topology = crossover_topology(register)
        if not topology["two_ports_per_rod_pair"]:
            report = {
                "sources": register["sources"], "register": _pin(stage/"register.json", stage),
                "status":"HELD_GEOMETRY", "geometry_stage":"topology", "topology":topology,
                "reason":"The selected cut does not supply two physical crossover ports per rod pair",
                "search_model":None,
            }
            if parts is not None:
                report.update(parts_directory="parts", parts_proof=select_parts(library,None)[2])
            return _seal(stage, out, report)
        try:
            from .pre_mr_whole_fit import fit_rods
            from .pre_mr_whole_geometry import audit_model, read_written, write_unplaced
            from .pre_mr_whole_verify import checked_placements
            import gemmi
        except ImportError as exc:
            raise RuntimeError("Install NASolve[topology-fit] to build the whole DNA body") from exc
        if parts is None:
            build_parts(stage/"physical/target.txt",stage/"physical/layout.json",library,coot=coot)
        proof,order,plans,keys,xyz,rods = _parts_fields(library)
        _,expected_plans = _layout(stage/"physical/target.txt",stage/"physical/layout.json")
        if order!=register["ordered_sequences"] or plans!=expected_plans:
            raise ValueError("The supplied parts encode a different cut or physical register. Build this choice from its drawing/layout")
        transformed,sign,fit = fit_rods(keys,xyz,rods,order,register["axes"])
        raw = stage/"rigid.pdb"
        write_unplaced(raw,keys,transformed,order)
        fit["written_transforms"] = checked_placements(keys, xyz, rods, read_written(raw, order))
        _json(stage / "rigid-fit.json", fit)
        audit = audit_model(raw,order,rods,sign)
        _json(stage/"rigid-geometry.json",audit)
        report = {"sources":register["sources"],"parts_directory":"parts","parts_proof":proof,
            "register":_pin(stage/"register.json",stage),"rigid_model":_pin(raw,stage),
            "rigid_geometry":_pin(stage/"rigid-geometry.json",stage),"centre_start":register["centre_start"],
            "compatible_centre_starts":register["compatible_centre_starts"],"scope":"complete physical molecule in an unplaced frame",
            "asu_composition":None,"crystal_packing_tested":False,"diffraction_used":False,
            "search_model":None,"status":"HELD_GEOMETRY","geometry_stage":"rigid"}
        ready, candidate = _usable(audit),raw
        if regularize:
            from .pre_mr_whole_regularize import regularize_body
            # Keep an incomplete native attempt inspectable if its process ownership is uncertain.
            _publish_stage(stage, out)
            stage = out
            raw = stage / "rigid.pdb"
            native, candidate, audit = regularize_body(stage,raw,order,rods,register,sign,phenix_root,timeout)
            report["native"] = native
            report["geometry_stage"] = "phenix"
            ready = candidate is not None and native["geometry_ok"] and _usable(audit)
        if ready:
            result = stage/"search-model.pdb"
            result.write_bytes(candidate.read_bytes())
            report.update(status="UNPLACED_SEARCH_PRIOR",search_model=_pin(result,stage))
        return _seal(stage,out,report)


def verify_whole(root):
    """Authenticate the local sources and the chemically qualified PDB (or a documented hold)."""
    try:
        return _verify(root)
    except (KeyError, TypeError, IndexError, OverflowError) as exc:
        raise ValueError("Incomplete or malformed whole-body packet") from exc


def _verify(root):
    from .pre_mr_whole_verify import checked_placements, read_record, replay_register, verify_members

    root = Path(root).resolve()
    file = root / "whole.json"
    if file.is_symlink() or not file.is_file():
        raise ValueError("Missing or redirected completed whole-body receipt")
    record = read_record(file)
    if not isinstance(record, dict) or record.get("schema") != SCHEMA or not isinstance(record.get("files"),dict):
        raise ValueError("Expected a completed whole-body packet")
    verify_members(root, record)
    if record.get("status") == "HELD_REGISTER":
        if record.get("search_model") is not None:
            raise ValueError("A held centre order cannot supply a search body")
        replay_register(root, record, record, held=True)
        return record
    if record.get("geometry_stage") == "topology":
        from .pre_mr_whole_input import crossover_topology
        registry = read_record(root/"register.json")
        replay_register(root, record, registry)
        topology = crossover_topology(registry)
        if (record.get("topology")!=topology or topology["two_ports_per_rod_pair"]
                or record.get("status")!="HELD_GEOMETRY" or record.get("search_model") is not None
                or record.get("register")!=_pin(root/"register.json",root)
                or "register.json" not in record["files"]):
            raise ValueError("The stated crossover-port hold differs from the ordered strands")
        if "parts_proof" in record and select_parts(root/"parts",None)[2]!=record["parts_proof"]:
            raise ValueError("The held topology differs from its input parts")
        return record
    try:
        from .pre_mr_whole_geometry import audit_model, read_written, template_geometry
        import gemmi
    except ImportError as exc:
        raise RuntimeError("Install NASolve[topology-fit] to verify the written whole-body geometry") from exc
    status = record.get("status")
    if status not in ("HELD_GEOMETRY","UNPLACED_SEARCH_PRIOR") or record.get("parts_directory") != "parts":
        raise ValueError("Unknown whole-body geometry disposition")
    required = {"register.json", "rigid.pdb", "rigid-geometry.json", "rigid-fit.json",
                "parts/parts.json", "parts/target.txt", "parts/layout.json"}
    if not required <= record["files"].keys():
        raise ValueError("A required whole-body member is missing from the immutable inventory")
    proof, order, plans, keys, xyz, rods = _parts_fields(root / "parts")
    registry = read_record(root / "register.json")
    if proof != record["parts_proof"] or replay_register(root, record, registry) != (order,plans):
        raise ValueError("The reconstructed duplex provenance differs from the ordered design")
    if (record.get("register") != _pin(root / "register.json",root)
            or record.get("centre_start") != registry["centre_start"]
            or record.get("compatible_centre_starts") != registry["compatible_centre_starts"]
            or record.get("asu_composition") is not None or record.get("crystal_packing_tested") is not False
            or record.get("diffraction_used") is not False):
        raise ValueError("The whole-body cut or unplaced physical scope differs from its source")
    crossings, pairs, ideal, sign = template_geometry(keys,xyz,rods,order)
    fit = read_record(root / "rigid-fit.json")
    targets = [{"atoms":[a,b], "median_intact_template_distance_A":float(t)}
               for (a,b),t in zip(pairs,ideal,strict=True)]
    if (fit["axes"] != registry["axes"] or fit["named_phosphate_order"] != sign
            or fit["crossovers"] != [[c,i,i+1] for c,i in crossings]
            or fit["crossover_targets_A"] != targets):
        raise ValueError("The six crossover ports or measured canonical targets changed")
    rigid = root / "rigid.pdb"
    transforms = checked_placements(keys, xyz, rods, read_written(rigid, order))
    if "written_transforms" in fit:
        import numpy as np
        reported = fit["written_transforms"]
        if set(reported) != set(transforms) or any(
            reported[axis]["atoms"] != row["atoms"] or any(
                not np.allclose(reported[axis][field], row[field], atol=1.e-8, rtol=0.)
                for field in ("rotation", "translation_A", "max_error_A")
            ) for axis, row in transforms.items()
        ):
            raise ValueError("The recorded rigid transforms differ from the written duplex atoms")
    audit = audit_model(rigid,order,rods,sign)
    if (record["rigid_model"] != _pin(rigid,root) or record["rigid_geometry"] != _pin(root/"rigid-geometry.json",root)
            or audit != read_record(root/"rigid-geometry.json")):
        raise ValueError("Written rigid-model geometry differs from its readback")
    source = rigid
    ready = _usable(audit)
    if record.get("geometry_stage") == "phenix":
        from .pre_mr_whole_regularize import measure_native, unplaced_projection

        state = record["native"]
        source = root / "native/unplaced.pdb"
        ready = False
        if "measured" in state:
            writer, geo = root/"native/regularized.pdb", root/"native/regularized.geo"
            measured = measure_native(writer,geo,order,rods,registry["paired_sites"])
            if (measured != state["measured"] or state.get("exit_code") != 0
                    or state["geometry_ok"] != (not any(measured["covalent_above_5sigma"].values()))):
                raise ValueError("The native covalent graph, weights or written geometry changed")
            if source.read_bytes() != unplaced_projection(writer):
                raise ValueError("The unplaced model differs from the native ATOM and TER writer")
            latest = audit_model(source,order,rods,sign)
            if latest != read_record(root/"native/geometry.json"):
                raise ValueError("The written native atoms differ from their geometric readback")
            ready = _usable(latest) and state["geometry_ok"]
        elif state.get("geometry_ok"):
            raise ValueError("Missing the native writer that qualified this model")
    elif record.get("geometry_stage") != "rigid" or "native" in record:
        raise ValueError("Unknown whole-body geometry stage")
    if ready != (status=="UNPLACED_SEARCH_PRIOR"):
        raise ValueError("The claimed disposition differs from the written chemical checks")
    model = record.get("search_model")
    if ready:
        candidate = root / "search-model.pdb"
        if ("search-model.pdb" not in record["files"] or model != _pin(candidate,root)
                or candidate.read_bytes() != source.read_bytes()):
            raise ValueError("The released search model differs from its chemically checked coordinates")
    elif model is not None:
        raise ValueError("A held body cannot supply a search model")
    return record


def run(args):
    if args.pre_mr_action=="verify-whole":
        result = verify_whole(args.packet)
        print(result["status"], args.packet/"whole.json")
        return 0
    result = build_whole(args.out,design=args.design,target=args.target_sequences,parts=args.parts,axes=args.axes,
        centre=args.centre,starts=parse_starts(args.strand_start),layout_order=args.layout_order,accepted=args.accept_issue,
        five_prime=args.five_prime,coot=args.coot,regularize=args.regularize,phenix_root=args.phenix_root,timeout=args.timeout)
    print(result["status"],args.out/"whole.json")
    return 0 if result["search_model"] else 2
