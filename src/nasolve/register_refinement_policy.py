"""Translate the drawn physical base relationships into both actual strand numberings."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path

from .automr_input import read_sequence_file
from .cif_explicit_na_policy import _implementation, _model, _source_roles, _wrap
from .cif_na_policy import _requests
from .curated_ligands import ligand_source
from .drawn_register_constructor import _start, _starts
from .fixed_track_ledger import _drawing_tracks
from .fixed_track_register import _drawing_paths, _site_ledger
from .fixed_track_seed import build_register_seed
from .model_assessment import file_sha256
from .pre_mr_parts import _layout, _span
from .register_recovery import _member, _policy, _read, _save, _site, prepare
from .topostitch_inspect import _unique_object


def _artifact(root, record, name):
    ref = record["artifacts"].get(name)
    if (not isinstance(ref, dict) or not isinstance(ref.get("path"), str)
            or not isinstance(ref.get("sha256"), str) or record["files"].get(ref["path"]) != ref["sha256"]):
        raise ValueError(f"Missing or inconsistent construction artifact: {name}")
    path = _member(root, ref["path"], ref["sha256"])
    if path != root / ref["path"] or ("bytes" in ref and ref["bytes"] != path.stat().st_size):
        raise ValueError(f"Redirected or incorrectly sized construction artifact: {name}")
    return path


def _physical_reference(root, record, design, layout, ledger, seed, stacks):
    """Replay the physical layout in its fingerprinted order, before either centre cut."""
    target = _artifact(root, record, "target")
    order = _artifact(root, record, "layout_order") if "layout_order" in record["artifacts"] else target
    reference, plans = _layout(order, design, layout)
    centre = record["centre"]
    if (reference != ledger["drawing_sequences"] or layout["axes"] != ledger["rods"]
            or layout["axes"] != record["axes"] or centre != ledger["centre"] or centre != seed["centre"]
            or record["source_centre_start"] != ledger["source_centre_start"]
            or record["target_centre_start"] != seed["centre_start"]
            or read_sequence_file(target) != seed["target_sequences"]):
        raise ValueError("Physical layout order, axes or centre starts disagree with the construction")
    sites, _, source_paths, target_paths = _site_ledger(ledger, seed["target_sequences"], seed["centre_start"])
    tracks = _drawing_tracks(plans, _drawing_paths(reference, centre, 1))
    if tracks != {d: list(site["track"]) for d, site in sites.items()}:
        raise ValueError("Physical layout and fixed sugar tracks disagree")
    source = {c: "".join(reference[c][i - 1] for _, i in path) for c, path in source_paths.items()}
    if source != read_sequence_file(_artifact(root, record, "model_order")):
        raise ValueError("The original source order differs from the physical layout at the placed cut")
    for role, sequences, flag in (("source", source, "--source-strand-start"),
                                  ("target", seed["target_sequences"], "--strand-start")):
        options = _starts(reference[centre], sequences[centre])
        chosen = _start(centre, options, record[f"declared_{role}_starts"], flag)
        if chosen != record[f"{role}_centre_start"] or options != record["sequence_compatible_starts"][role]:
            raise ValueError(f"The declared {role} centre cut disagrees with the physical layout")
    expected = {(c, i): d for c, path in target_paths.items() for i, d in enumerate(path, 1)}
    if record["rod_shift"] or seed["rod_shift"] or seed["changed_bases"] or len(seed["sites"]) != len(expected):
        raise ValueError("The physical layout requires unchanged arm assignment and base identities")
    for row in seed["sites"]:
        d = tuple(row["target_drawing"])
        if (expected.pop(tuple(row["target_linear"]), None) != d or tuple(row["source_model"]) != sites[d]["model"]
                or not row["source_base"] == row["target_base"] == reference[d[0]][d[1] - 1]):
            raise ValueError("The seed disagrees with the physical site, base or centre numbering")
    expected_stacks = {(a, b) for path in source_paths.values() for a, b in zip(path, path[1:])
                       if tracks[a][0] == tracks[b][0]}
    if set(stacks) != expected_stacks:
        raise ValueError("Source stacks disagree with the physical layout and original centre cut")
    # Layout v1 uses its own physical positions as drawing addresses. Only the
    # final force selections are renumbered onto the parent and recut writers.
    return reference, {d: d for d in sites}


def relationships(construction, record):
    """Find pairs from the declared layout and retain source within-duplex stacking."""
    root = Path(construction).parent.resolve()
    ledger = _read(_artifact(root, record, "ledger"))
    seed = _read(_artifact(root, record, "seed_receipt"))
    origin = _read(_artifact(root, record, "identity_preview"))
    stacks = [tuple(map(tuple, row["source_drawing"])) for row in origin["directed_edges"] if not row["crossover"]]
    if len(stacks) != len(set(stacks)):
        raise ValueError("Repeated source stacking edge")
    design = _artifact(root, record, "design")
    layout = json.loads(design.read_bytes(), object_pairs_hook=_unique_object)
    if not isinstance(layout, dict):
        raise ValueError("Require the original drawing or physical duplex layout")
    layout_name = "ordered-layout/layout.json"
    if layout.get("schema") == "nasolve.duplex-layout/1":
        if layout_name in record["files"]:
            raise ValueError("Conflicting physical and ordered layouts in this construction")
        seq, physical_to_drawing = _physical_reference(root, record, design, layout, ledger, seed, stacks)
    else:
        if layout_name not in record["files"]:
            raise ValueError("Missing ordered layout for this drawing construction")
        layout = _read(_member(root, layout_name, record["files"][layout_name]))
        physical_to_drawing = {tuple(s["target_linear"]): tuple(s["target_drawing"]) for s in seed["sites"]}
        seq = seed["target_sequences"]
    pairs = set()
    for left, right in layout["pair_runs"]:
        for a, b in zip(_span(left, seq, 1), _span(right, seq, -1), strict=True):
            edge = tuple(sorted((physical_to_drawing[a], physical_to_drawing[b])))
            if edge in pairs:
                raise ValueError("Repeated drawn pair")
            pairs.add(edge)
    rails = defaultdict(dict)
    for site in ledger["sites"]:
        rod, rail, slot = site["track"]
        if rail in rails[rod, slot]:
            raise ValueError("Two sites occupy the same duplex rail and slot")
        rails[rod, slot][rail] = tuple(site["drawing"])
    on_tracks = {tuple(sorted(r.values())) for r in rails.values() if len(r) == 2}
    if pairs != on_tracks:
        raise ValueError("Ordered drawing and fixed sugar track disagree on paired sites")
    return sorted(pairs), sorted(stacks)


def _pdb_for_atom_roles(path, out):
    # NARestraints reads PDB sites. A CIF view is used only to resolve base atom names.
    if path.suffix.lower() == ".pdb":
        return path
    import gemmi
    from .nick_catcher import _read_model
    st, _ = _read_model(path, None, gemmi)
    out.mkdir()
    view = out / "sites.pdb"
    st.write_pdb(str(view))
    return view


def _mapped_sites(rows):
    return {tuple(r["target_drawing"]): tuple(r["target_linear"]) for r in rows}


def _tokens(draw_map, site):
    c, n = draw_map[site]
    return f"{c}:{n}"


def _text(pairs, stacks, roles, omitted):
    from restraints.phenix import generate_pair_restraints
    from restraints.stacking import _manual_parallelity
    blocks = []
    for a, b in pairs:
        if frozenset((a, b)) in omitted:
            continue
        text = generate_pair_restraints(roles[a], roles[b], planes=False)
        if not text:
            raise ValueError(f"No NARestraints pair chemistry for {a} and {b}")
        blocks.append(text)
    for a, b in stacks:
        blocks.append(_manual_parallelity(roles[a], roles[b]))
    return _wrap(blocks)


def _drawing_atoms(atoms, remap):
    result = []
    for atom in atoms:
        identity = atom["identity"]
        draw = remap[identity["chain_id"], int(identity["resseq"])]
        revised = dict(identity, chain_id=draw[0], resseq=str(draw[1]))
        name, code = atom["atom_id"], revised["resname"]
        label = f"pdb-record-{atom['i_seq']}:{draw[0]}:{draw[1]}:{code}:{name}"
        result.append(dict(atom, label=label, identity=revised))
    return result


def build_policies(construction, *, out, ready_set=None, data_root=None, omit_pairs=()):
    """Emit reproducible geometry and refinement PHIL from standard constructor outputs."""
    construction, out = Path(construction).resolve(), Path(out)
    if out.exists() or out.is_symlink():
        raise ValueError("Choose a new restraint output directory")
    job = prepare(construction)
    record, root = _read(construction), construction.parent
    pairs, stacks = relationships(construction, record)
    omit = {frozenset(map(_site, p)) for p in omit_pairs}
    if len(omit) != len(omit_pairs) or omit - {frozenset(p) for p in pairs}:
        raise ValueError("Every omitted pair must identify one distinct declared pair in drawing addresses")
    if len(omit) == len(pairs):
        raise ValueError("At least one drawn pair must be retained")
    out.mkdir(parents=True)
    parent = build_register_seed(_artifact(root, record, "model"), _artifact(root, record, "ledger"),
        _artifact(root, record, "model_order"), centre_start=record["source_centre_start"], rod_shift=0,
        model_number=record["source_model_number"], out=out / "parent")
    if parent["changed_bases"] or parent["new_bridges"] or parent["removed_edges"] or parent["written_sugar_hand_issues"]:
        raise ValueError("Parent control must preserve the original bases and all physical joins")
    source = out / "parent" / parent["written_model"]["file_name"]
    _, atoms, residues, codes, by_key, _ = _model(_pdb_for_atom_roles(source, out / "parent-sites"))
    parent_map, repaired_map = _mapped_sites(parent["sites"]), _mapped_sites(job["mapping"])
    drawings = {x for edge in [*pairs, *stacks] for x in edge}
    needed = {_tokens(parent_map, s) for s in drawings}
    dictionaries = {c: ligand_source(c, data_root, ready_set_executable=ready_set).path.resolve()
                    for c in {codes[k] for k in needed}}
    mapping, _, source_data, _ = _source_roles(residues, codes, by_key, needed, dictionaries)
    parent_roles = {s: mapping[_tokens(parent_map, s)] for s in drawings}

    def mapped_roles(target):
        return {s: replace(role, chain=target[s][0], resid=str(target[s][1])) for s, role in parent_roles.items()}

    drawing_roles = mapped_roles({s: s for s in drawings})
    draw_atoms = _drawing_atoms(atoms, {v: k for k, v in parent_map.items()})
    full = {"atom_identities": draw_atoms,
            "compiled_requests": _requests(_text(pairs, stacks, drawing_roles, set()), draw_atoms)}
    expected, removed = _policy(full, job, omit_pairs)
    from .cif_na_policy import _signature
    parent_atoms = {tuple(v): k for k, v in parent_map.items()}
    counts = {}
    for name, roles, model, physical in [
        ("source", parent_roles, source, parent_atoms),
        ("recut", mapped_roles(repaired_map), job["input_model"], {v: k for k, v in repaired_map.items()}),
    ]:
        text = _text(pairs, stacks, roles, omit)
        (out / f"{name}.phil").write_text(text, encoding="ascii")
        model_atoms = atoms if name == "source" else _model(_pdb_for_atom_roles(model, out / "recut-sites"))[1]
        identity = {}
        for atom in model_atoms:
            ident = atom["identity"]
            drawing = physical[ident["chain_id"], int(ident["resseq"])]
            identity[atom["label"]] = (*repaired_map[drawing], atom["atom_id"])
        received = _requests(text, model_atoms)
        for row in received:
            for field in ("atoms", "j_atoms") if row["kind"] == "parallelity" else ("atoms",):
                row[field] = [identity[k] for k in row[field]]
        signatures = lambda rows: sorted(_signature(r["kind"], r) for r in rows)
        if signatures(received) != signatures(expected):
            raise ValueError(f"Explicit forces on the {name} writer disagree with the drawing policy")
        counts[name] = len(received)
    recut_phil = (out / "recut.phil").read_text()
    geometry = recut_phil.removeprefix("refinement {\n").removesuffix("}\n")
    (out / "geometry.phil").write_text(geometry, encoding="ascii")
    _save(out / "physical-policy.json", full)
    report = {"schema": "nasolve.register-restraints/1", "construction_sha256": file_sha256(construction),
        "source_model_sha256": job["source_model_sha256"], "seed_model_sha256": job["seed_model_sha256"],
        "parent_B40_model": str(source.relative_to(out)), "parent_B40_sha256": file_sha256(source),
        "drawn_pairs": pairs, "omitted_pairs": removed, "retained_pairs": len(pairs) - len(omit),
        "source_within_duplex_stacks": stacks, "verified_force_counts": counts,
        "narestraints_sources": _implementation(),
        "component_dictionary_sha256": {c: sha256(data).hexdigest() for c, data in source_data.items()},
        "files": {n: file_sha256(out / n) for n in ("source.phil", "recut.phil", "geometry.phil", "physical-policy.json")}}
    _save(out / "restraints.json", report)
    return report
