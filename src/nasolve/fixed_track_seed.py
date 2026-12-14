"""Place canonical DNA bases and named phosphate bridges on a checked fixed-track register."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys
import tempfile

from .cif_phosphate_oxygen_order import assess_oxygen_tetrahedron
from .fixed_track_register import _drawing_paths, _model_residues, preview_register
from .junction_population_reference import _standard_sugar
from .model_assessment import file_sha256
from .nick_catcher import _alt, _name, _read_model
from .phosphate import _MAX_PO, _MIN_PO
from .pre_mr_parts import _BACKBONE, _BASE_ATOMS, _required_atoms
from .pre_mr_scaffold import _TERMINAL_P

_BRIDGE = ("O3'", "O5'", "P", "OP1", "OP2")
_SUGAR = _BACKBONE - _TERMINAL_P


def _unit(vector, np):
    length = np.linalg.norm(vector)
    if length < 1e-10:
        raise ValueError("A named chemical frame has indistinguishable or collinear anchors")
    return vector / length


def _frame(v, hint, np):
    x = _unit(v, np)
    y = _unit(hint - x * (x @ hint), np)
    return np.stack([x, y, np.cross(x, y)])


def _base_frame(xyz, base, np):
    g, ring = ("N9", "C4") if base in "AG" else ("N1", "C2")
    return _frame(xyz[g] - xyz["C1'"], xyz[ring] - xyz[g], np)


def _source_coordinates(model, register, ledger, gemmi, np):
    residues = _model_residues(model, gemmi)
    paths = _drawing_paths(ledger["drawing_sequences"], ledger["centre"], ledger["source_centre_start"])
    firsts = {path[0] for path in paths.values()}
    model_ids, coords = {}, {}
    ignored_hydrogens = 0
    for row in register["sites"]:
        d = tuple(row["source_drawing"])
        key = tuple(row["model"])
        model_ids[d] = key
        residue, _ = residues[key]
        points, conformers = {}, set()
        for atom in residue:
            if not math.isfinite(atom.occ) or atom.occ < 0 or atom.occ > 1.00001:
                raise ValueError(f"Invalid source occupancy at {key}, {atom.name}")
            if not atom.occ:
                continue
            if atom.element.name in ("H", "D", "T"):
                ignored_hydrogens += 1
                continue
            name = _name(atom)
            point = atom.pos.tolist()
            if name in points or atom.element.name != name[0] or not all(map(math.isfinite, point)):
                raise ValueError(f"Ambiguous or invalid heavy-atom inventory at {key}, {name}")
            if _alt(atom):
                conformers.add(_alt(atom))
            points[name] = np.asarray(point)
        if len(conformers) > 1:
            raise ValueError(f"Seed construction requires one occupied conformer at {key}")
        base = row["old_base"]
        expected = _required_atoms(base, 1 if d in firsts else 2)
        if d in firsts and ledger["five_prime"][d[0]] == "P":
            # The source can resolve fewer than three terminal nonbridging
            # oxygens. Their names and coordinates travel with this strand.
            expected = expected | {"P"} | (_TERMINAL_P & points.keys())
            for name in ("O5'", "OP1", "OP2", "OP3"):
                if name in points and not _MIN_PO <= math.dist(points["P"], points[name]) <= _MAX_PO:
                    raise ValueError(f"Terminal P–{name} at {key} is outside the supported P–O range")
        if expected != points.keys():
            raise ValueError(f"Incomplete or noncanonical inventory at {key}: "
                             f"missing {sorted(expected - points.keys())}, extra {sorted(points.keys() - expected)}")
        _, problem = _standard_sugar("D" + base, {k: (v, k[0]) for k, v in points.items()}, acceptor=d not in firsts)
        if problem:
            raise ValueError(f"Source {key}: {problem}")
        coords[d] = points
    skipped = [[c.name, r.seqid.num, r.seqid.icode.strip(), r.name] for c in model for r in c
               if (c.name, r.seqid.num, r.seqid.icode.strip()) not in residues]
    return paths, model_ids, coords, {"hydrogens_omitted": ignored_hydrogens, "non_nucleotide_residues_omitted": skipped}


def _bridge_geometry(prev, cur):
    oxygens = [prev["O3'"], cur["O5'"], cur["OP1"], cur["OP2"]]
    lengths = {name: math.dist(o, cur["P"]) for name, o in zip(("O3'", "O5'", "OP1", "OP2"), oxygens)}
    cage = assess_oxygen_tetrahedron(oxygens, [0.] * 4, cur["P"], 0., {})
    if cage.get("status") != "MEASURED" or any(not _MIN_PO <= v <= _MAX_PO for v in lengths.values()):
        raise ValueError("An internal phosphate requires an enclosed P with four resolved named P–O distances")
    return {"named_order": cage["sign"], "P_O_lengths_A": lengths, "O3_P_A": lengths["O3'"],
            "C3_O3_A": math.dist(prev["C3'"], prev["O3'"]), "C5_O5_A": math.dist(cur["C5'"], cur["O5'"])}


def _bond_axes(prev, cur, np):
    return np.stack([_unit(v, np) for v in (cur["O5'"] - prev["O3'"], prev["C3'"] - prev["O3'"],
                                          cur["C5'"] - cur["O5'"])])


def _align_bridge(source_axes, target_axes, np):
    # Exact O3′→O5′ direction; the remaining roll maximizes the dot products
    # of the two unit O→C vectors with their respective target directions.
    bases = []
    for axis in (source_axes[0], target_axes[0]):
        bases.append(_frame(axis, np.eye(3)[np.argmin(np.abs(axis))], np))
    old, new = bases
    a, b = source_axes[1:] @ old.T, target_axes[1:] @ new.T
    cosine = np.sum(a[:, 1:] * b[:, 1:])
    sine = np.sum(a[:, 1] * b[:, 2] - a[:, 2] * b[:, 1])
    norm = math.hypot(cosine, sine)
    if norm < 1e-10:
        raise ValueError("The named attachment vectors do not determine a bridge roll")
    c, s = cosine / norm, sine / norm
    roll = np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    return old.T @ roll @ new


def _bridge_template(prev, cur, np):
    geometry = _bridge_geometry(prev, cur)
    points = np.stack([prev["O3'"]] + [cur[n] for n in _BRIDGE[1:]])
    return (geometry, points - points[:2].mean(0), _bond_axes(prev, cur, np))


def _place_bridge(prev, cur, templates, np):
    target = _bond_axes(prev, cur, np)
    mid = (prev["O3'"] + cur["O5'"]) / 2
    anchors = np.stack([prev["C3'"], cur["C5'"]])
    best = None
    for edge, (geo, template, axes) in templates.items():
        try:
            r = _align_bridge(axes, target, np)
        except ValueError:
            continue
        points = template @ r + mid
        attachment = anchors - points[:2]
        lengths = np.linalg.norm(attachment, axis=1)
        if min(lengths) < 1e-10:
            continue
        dirs = attachment / lengths[:, None]
        cost = np.sum((lengths - [geo["C3_O3_A"], geo["C5_O5_A"]]) ** 2)
        cost += 2 * np.sum(1 - np.sum((axes[1:] @ r) * dirs, axis=1))
        if best is None or (cost, edge) < best[:2]:
            best = (float(cost), edge, points, r)
    if best is None:
        raise ValueError("No intact source bridge has a resolved transport onto this new edge")
    return best


def _build_sites(register, source, model_ids, paths, np):
    product, site_records = {}, []
    for row in register["sites"]:
        t, d, host = (tuple(row[k]) for k in ("target_linear", "target_drawing", "source_drawing"))
        before, after = row["old_base"], row["target_base"]
        original = source[host]
        xyz = {n: original[n] for n in _SUGAR}
        transfer = None
        if before == after:
            xyz.update({n: original[n] for n in _BASE_ATOMS[after].split()})
        else:
            donor = source[d]
            r = _base_frame(donor, after, np).T @ _base_frame(original, before, np)
            xyz.update({n: (donor[n] - donor["C1'"]) @ r + original["C1'"] for n in _BASE_ATOMS[after].split()})
            transfer = {"source_model": list(model_ids[d]), "atom_names": _BASE_ATOMS[after].split(),
                        "determinant": float(np.linalg.det(r)), "row_rotation": r.tolist(),
                        "translation_A": (original["C1'"] - donor["C1'"] @ r).tolist()}
        term = None
        if t[1] > 1:
            xyz.update({n: original[n] for n in ("P", "OP1", "OP2") if n in original})
        elif register["five_prime_sites"][t[0]]["group"] == "P":
            s = paths[t[0]][0]
            donor = source[s]
            terminal_names = [n for n in ("P", "OP1", "OP2", "OP3") if n in donor]
            if host == s:
                xyz.update({n: original[n] for n in terminal_names})
            else:
                # Carry the measured group at the same target strand's true 5′ P.
                # O5′ stays fixed and C5′/C4′ determine its orientation.
                def end_frame(points):
                    return _frame(points["C5'"] - points["O5'"], points["C4'"] - points["O5'"], np)
                r = end_frame(donor).T @ end_frame(original)
                xyz.update({n: (donor[n] - donor["O5'"]) @ r + original["O5'"] for n in terminal_names})
                term = {"source_model": list(model_ids[s]), "atom_names": terminal_names,
                        "determinant": float(np.linalg.det(r)), "row_rotation": r.tolist(),
                        "translation_A": (original["O5'"] - donor["O5'"] @ r).tolist()}
        product[t] = xyz
        site_records.append({"target_linear": list(t), "target_drawing": list(d), "source_model": list(model_ids[host]),
                             "target_base": after, "source_base": before, "base_transfer": transfer,
                             "terminal_phosphate_transfer": term})
    return product, site_records


def _new_bridges(register, product, source, model_ids, paths, np):
    templates = {(a, b): _bridge_template(source[a], source[b], np) for p in paths.values() for a, b in zip(p, p[1:])}
    order_references, transfers = {}, []
    for row in register["directed_edges"]:
        a, b = (tuple(k) for k in row["target_linear"])
        original = tuple(tuple(k) for k in row["source_drawing"])
        if row["conserved"]:
            order_references[a, b] = templates[original][0]["named_order"]
            continue
        score, donor, q, r = _place_bridge(product[a], product[b], templates, np)
        before = [product[a]["O3'"], product[b]["O5'"]]
        product[a]["O3'"] = q[0]
        product[b].update(dict(zip(_BRIDGE[1:], q[1:])))
        order_references[a, b] = templates[donor][0]["named_order"]
        source_mid = (source[donor[0]]["O3'"] + source[donor[1]]["O5'"]) / 2
        shift = (before[0] + before[1]) / 2 - source_mid @ r
        transfers.append({"target_edge": [list(a), list(b)], "source_donor": [list(model_ids[d]) for d in donor],
                          "transported_atoms": list(_BRIDGE), "determinant": float(np.linalg.det(r)),
                          "row_rotation": r.tolist(), "translation_A": shift.tolist(), "attachment_cost": score,
                          "raw_O3_O5_A": row["raw_O3_O5_A"], "raw_existing_P_A": row["raw_O3_to_existing_P_A"],
                          "O3_O5_shifts_A": [math.dist(old, new) for old, new in zip(before, q[:2])],
                          "source_C3_O3_A": templates[donor][0]["C3_O3_A"],
                          "source_C5_O5_A": templates[donor][0]["C5_O5_A"]})
    return order_references, transfers


def _write_model(file, parent, seq, product, gemmi):
    st = gemmi.Structure()
    st.name, st.cell, st.spacegroup_hm = "fixed_track_seed", parent.cell, parent.spacegroup_hm
    model = gemmi.Model("1")
    for c, s in sorted(seq.items()):
        chain = gemmi.Chain(c)
        for i, base in enumerate(s, 1):
            res = gemmi.Residue()
            res.name, res.seqid = "D" + base, gemmi.SeqId(i, " ")
            res.het_flag, res.entity_type = "A", gemmi.EntityType.Polymer
            p = product[c, i]
            order = ("P", "OP1", "OP2", "OP3", "O5'", "C5'", "C4'", "O4'", "C3'", "O3'", "C2'", "C1'",
                     *_BASE_ATOMS[base].split())
            for name in order:
                if name in p:
                    a = gemmi.Atom()
                    a.name, a.element, a.pos = name, gemmi.Element(name[0]), gemmi.Position(*p[name])
                    a.occ, a.b_iso = 1., 40.
                    res.add_atom(a)
            chain.add_residue(res)
        model.add_chain(chain)
    st.add_model(model)
    st.setup_entities()
    if file.suffix == ".pdb":
        st.write_pdb(str(file))
    else:
        doc = st.make_mmcif_document()
        table = doc.sole_block().find("_atom_site.", ["auth_asym_id", "auth_seq_id", "label_atom_id",
                                                       "Cartn_x", "Cartn_y", "Cartn_z"])
        for row in table:
            p = product[row[0], int(row[1])][gemmi.cif.as_string(row[2])]
            for j, x in enumerate(p, 3):
                row[j] = repr(float(x))
        doc.write_file(str(file))


def _written_geometry(path, parent, register, source, product, references, termini, gemmi):
    st, model = _read_model(path, None, gemmi)
    if parent.find_spacegroup() != st.find_spacegroup() or not parent.cell.is_similar(st.cell, .0001, .02):
        raise ValueError("Written cell or space group differs from the source")
    if not parent.cell.frac.approx(st.cell.frac, 1e-6):
        raise ValueError("Written Cartesian-to-fractional coordinate transform differs from the source")
    target = register["target_sequences"]
    if len(model) != len(target) or {chain.name for chain in model} != target.keys():
        raise ValueError("Written model must contain the seven separately named target strands")
    xyz = {}
    for c in model:
        if ([r.seqid.num for r in c] != list(range(1, len(target[c.name]) + 1))
                or len({r.subchain for r in c}) != 1):
            raise ValueError(f"Written physical residue order or chain boundary differs on {c.name}")
        for r in c:
            t = (c.name, r.seqid.num)
            if t not in product or t in xyz or r.seqid.icode.strip():
                raise ValueError(f"Unrecognized output residue {t}")
            seq = register["target_sequences"][c.name]
            if r.name != "D" + seq[t[1] - 1]:
                raise ValueError(f"Written sequence mismatch at {t}")
            p = {}
            for atom in r:
                name = _name(atom)
                if (name in p or _alt(atom) or atom.element.name != name[0] or atom.aniso.nonzero()
                        or atom.b_iso != 40. or atom.occ != 1.):
                    raise ValueError(f"Unexpected written atom identity or ADP/Q at {t}, {name}")
                p[name] = atom.pos.tolist()
            expected = _required_atoms(seq[t[1] - 1], t[1])
            if t[1] == 1:
                expected = expected | set(termini[c.name])
            if expected != p.keys() or any(math.dist(v, p[n]) > .00087 for n, v in product[t].items()):
                raise ValueError(f"Written inventory or position differs at {t}")
            xyz[t] = p
    if set(product) != xyz.keys():
        raise ValueError("Written residue coverage differs from the requested target")
    hands, joins = [], []
    for row in register["sites"]:
        t, h = tuple(row["target_linear"]), tuple(row["source_drawing"])
        if xyz[t]["C1'"] != source[h]["C1'"].tolist():
            raise ValueError(f"Writing changed the fixed C1′ at {t}; use an mmCIF coordinate source")
        _, issue = _standard_sugar("D" + row["target_base"], {k: (v, k[0]) for k, v in xyz[t].items()}, acceptor=t[1] > 1)
        if issue:
            hands.append({"target": list(t), "reason": issue})
    for r in register["directed_edges"]:
        a, b = (tuple(k) for k in r["target_linear"])
        geo = _bridge_geometry(xyz[a], xyz[b])
        if geo["named_order"] != references[a, b]:
            raise ValueError(f"Named phosphate oxygen order changed at {a} → {b}")
        joins.append({"target_edge": [list(a), list(b)], "conserved": r["conserved"], "crossover": r["crossover"],
                      **geo, "named_order_kept": True})
    return joins, hands


def _coordinate_name(source):
    pdb = source.name.lower().removesuffix(".gz").endswith((".pdb", ".ent"))
    return "seed.pdb" if pdb else "seed.cif"


def build_register_seed(model_path, ledger_path, target_path, *, centre_start, rod_shift, out, model_number=None,
                        comparison=None):
    """Construct one cyclic register seed from the original model and the declared order."""
    try:
        import gemmi
        import numpy as np
    except ImportError as exc:
        raise RuntimeError("Install NASolve[topology] to construct a fixed-track seed") from exc
    out, model_path, ledger_path, target_path = map(Path, (out, model_path, ledger_path, target_path))
    if out.exists() or out.is_symlink():
        raise ValueError("Choose a new seed output directory")
    if comparison is not None:
        from .register_seed_comparison import replay_choice, verify_choice
        comparison = Path(comparison)
        link = replay_choice(model_path, ledger_path, target_path, comparison, centre_start=centre_start,
                             rod_shift=rod_shift, model_number=model_number)
        model_number = link["model_number"]
    report = preview_register(model_path, ledger_path, target_path, centre_start=centre_start, rod_shift=rod_shift,
                              model_number=model_number)
    if comparison is not None:
        verify_choice(comparison, link, report)
    ledger = json.loads(ledger_path.read_bytes())
    structure, model = _read_model(model_path, model_number, gemmi)
    paths, ids, source, omitted = _source_coordinates(model, report, ledger, gemmi, np)
    termini = {c: [n for n in ("P", "OP1", "OP2", "OP3") if n in source[p[0]]] for c, p in paths.items()}
    product, sites = _build_sites(report, source, ids, paths, np)
    refs, bridges = _new_bridges(report, product, source, ids, paths, np)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".register-seed-") as tmp:
        packet = Path(tmp)
        path = packet / _coordinate_name(model_path)
        _write_model(path, structure, report["target_sequences"], product, gemmi)
        joins, hands = _written_geometry(path, structure, report, source, product, refs, termini, gemmi)
        by_edge = {tuple(map(tuple, j["target_edge"])): j for j in joins}
        changes = []
        for bridge in bridges:
            written = by_edge[tuple(map(tuple, bridge["target_edge"]))]
            for bond in ("C3_O3_A", "C5_O5_A"):
                bridge["written_" + bond] = written[bond]
                changes.append(abs(written[bond] - bridge["source_" + bond]))
        record = {"schema": "nasolve.fixed-track-seed/1", "status": "COORDINATE_SEED_FOR_GEOMETRY_REVIEW",
                  "sources": report["sources"], "source_model_number": model.num, "gemmi_version": gemmi.__version__,
                  "rod_shift": rod_shift, "centre_start": centre_start, "centre": report["centre"],
                  "target_rod_to_source_rod": report["target_rod_to_source_rod"], "target_sequences": report["target_sequences"],
                  "five_prime_sites": report["five_prime_sites"], "terminal_phosphate_inventory": termini,
                  "changed_bases": report["changed_bases"],
                  "removed_edges": report["removed_edges"], "sites": sites, "new_bridges": bridges,
                  "written_joins": joins, "written_sugar_hand_issues": hands, "source_omissions": omitted,
                  "max_new_attachment_change_A": max(changes, default=0.),
                  "scattering": {"occupancy": 1., "isotropic_B_A2": 40.}, "fixed_C1_count": len(sites),
                  "written_model": {"file_name": path.name, "sha256": file_sha256(path)}}
        for role, given in (("model", model_path), ("target", target_path), ("ledger", ledger_path)):
            if file_sha256(given) != record["sources"][role]["sha256"]:
                raise ValueError(f"The {role} input changed during construction")
        receipt = packet / "seed.json"
        receipt.write_text(json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        members = [path]
        if comparison is not None:
            verify_choice(comparison, link, report)
            link["seed_receipt"] = {"file_name": receipt.name, "sha256": file_sha256(receipt)}
            link["written_model"] = record["written_model"]
            proof = packet / "comparison-link.json"
            proof.write_text(json.dumps(link, indent=2, allow_nan=False) + "\n", encoding="utf-8")
            members.append(proof)
        members.append(receipt)
        # All files are complete before reserving the directory. Atomic
        # same-volume renames work on filesystems without hard-link support.
        out.mkdir()
        created = []
        try:
            for member in members:
                stat = member.stat()
                dest = member.rename(out / member.name)
                created.append((dest, stat))
        except BaseException:
            for dest, stat in created:
                if dest.exists() and dest.stat().st_ino == stat.st_ino and dest.stat().st_dev == stat.st_dev:
                    dest.unlink()
            if not any(out.iterdir()):
                out.rmdir()
            raise
    return record


def _print_bridges(record):
    for bridge in record["new_bridges"]:
        up, down = bridge["target_edge"]
        print(f"{up[0]}:{up[1]} → {down[0]}:{down[1]}   C3′–O3′ {bridge['written_C3_O3_A']:.3f} Å   "
              f"C5′–O5′ {bridge['written_C5_O5_A']:.3f} Å")


def _print_inspection(result):
    """Keep the end-contact decision distinct from the covalent requirements."""
    j = result["junctions"]
    counts, contacts = j["summary"], result["interfaces"]
    print(f"{result['choice']['degrees']}° · {counts['crossover_count']} crossovers "
          f"({counts['retained_physical_crossovers']} unchanged, "
          f"{counts['new_physical_crossovers']} rebuilt). Geometry review required.")
    _print_bridges(j["seed"])
    for edge in j["crossovers"]:
        if edge["retained_physical_crossover"]:
            continue
        up, down = (edge[key]["target_linear"] for key in ("upstream", "downstream"))
        print(f"Rebuilt crossover {up[0]}:{up[1]} → {down[0]}:{down[1]}   "
              f"O3′–P {edge['written_geometry']['O3_P_A']:.3f} Å")
    gap = j["centre_opening"]["written_geometry"]["O3_O5_A"]
    print(f"Centre opening O3′–O5′ {gap:.3f} Å. {contacts['action']}")
    for edge in contacts["candidates"]:
        span = edge["distance_range_A"]
        values = f"{span[0]:.2f}–{span[1]:.2f} Å" if span else "unmeasured"
        print(f"  {' ↔ '.join(edge['ends'])}  {edge['operator']}  {values}  "
              f"{edge['within_reference_widths']}/{edge['measured_bonds']} in range")
    print("Check the written bonds, angles, packing and density separately.")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", type=Path)
    p.add_argument("ledger", type=Path)
    p.add_argument("target", type=Path)
    p.add_argument("--centre-start", type=int, required=True)
    p.add_argument("--rod-shift", type=int, choices=(0, 1, 2), required=True)
    p.add_argument("--model-number", type=int)
    p.add_argument("--comparison", type=Path, metavar="FILE",
                   help="Recheck the complete cyclic preview or campaign comparison and its protected sites")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="New directory for the seed and its atom-source report")
    mode.add_argument("--inspect", type=Path, metavar="SEED",
                      help="Remeasure a saved seed with its --comparison, without writing or refining")
    p.add_argument("--json", action="store_true", help="Print the full --inspect results as JSON")
    a = p.parse_args(argv)
    try:
        if a.inspect is not None:
            from .register_seed_comparison import inspect_choice

            result = inspect_choice(a.model, a.ledger, a.target, a.comparison, a.inspect,
                                    centre_start=a.centre_start, rod_shift=a.rod_shift, model_number=a.model_number)
            if a.json:
                print(json.dumps(result, indent=2, allow_nan=False))
            else:
                _print_inspection(result)
            return 0
        if a.json:
            raise ValueError("--json is available with --inspect")
        r = build_register_seed(a.model, a.ledger, a.target, centre_start=a.centre_start, rod_shift=a.rod_shift,
                                model_number=a.model_number, out=a.out, comparison=a.comparison)
    except (OSError, ValueError, RuntimeError, ImportError) as exc:
        print(f"Register seed failed: {exc}", file=sys.stderr)
        return 2
    print(f"{a.out / r['written_model']['file_name']}   {r['fixed_C1_count']} fixed C1′ sites, "
          f"{r['changed_bases']} changed bases, {len(r['new_bridges'])} rebuilt bridges. Geometry review required.")
    if a.comparison is not None:
        print(f"Verified cyclic assignment {a.rod_shift * 120}° · {a.out / 'comparison-link.json'}")
    _print_bridges(r)
    if r["written_sugar_hand_issues"]:
        print(f"Sugar hand needs review at {len(r['written_sugar_hand_issues'])} written sites")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
