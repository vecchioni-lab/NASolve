"""Compare ordered DNA paths with the bonds actually present in a Phenix GEO table."""
from __future__ import annotations

from collections import defaultdict
from math import dist, sqrt
from pathlib import Path
import re

from .automr_input import read_sequence_file
from .fixed_track_register import _model_residues
from .fixed_track_seed import _MIN_PO, _MAX_PO
from .model_assessment import file_sha256
from .nick_catcher import _alt, _name, _read_model
from .refinement_link_geometry import _printed_rows, _within
from .register_paths import bind_path_chains


_LEGACY = "legacy Bond restraints"


def _table(text):
    """The older format prints its main bond list separately from bond-like restraints."""
    headings = list(re.finditer(r"^Bond restraints: (\d+)\s*$", text, re.M))
    if not headings:
        return text, "covalent geometry"
    if len(headings) != 1 or re.search(r"^Bond\s*\|", text, re.M):
        raise ValueError("Ambiguous mixture of native bond table formats")
    head, = headings
    trailing = text[head.end():]
    next_section = re.search(r"^[A-Z][^\n|]*? (?:restraints|interactions):\s*\d+[ \t]*$", trailing, re.M)
    body = trailing if next_section is None else trailing[:next_section.start()]
    return f"Bond | {_LEGACY} | restraints: {head[1]}\n" + body, _LEGACY


def _labels(model):
    """Match Phenix's fixed-column pdb= label in either coordinate format."""
    labels = {}
    for chain in model:
        for res in chain:
            key = (chain.name, res.seqid.num, res.seqid.icode.strip())
            for atom in res:
                label = (f"{atom.padded_name():4s}{_alt(atom) or ' '}{res.name:>3} "
                         f"{chain.name:1s}{res.seqid.num:4d}{res.seqid.icode}")
                if len(label) != 15 or label in labels:
                    raise ValueError(f"Label cannot be represented uniquely in the printed PDB table: {label!r}")
                labels[label] = ((key, res.name, _name(atom)), tuple(atom.pos))
    return labels


def _oxygen_or_p(res, name):
    sites = [tuple(a.pos) for a in res if _name(a) == name and a.occ > 0]
    if len(sites) > 1:
        raise ValueError(f"Multiple occupied {name} atoms at {res}")
    return sites[0] if sites else None


def verify_bonds(model_path, order, geometry, chain_map=None, model_number=None):
    """Keep chemical table membership, coordinate correspondence and sequence distinct."""
    import gemmi

    inputs = {"model": Path(model_path), "order": Path(order), "geometry": Path(geometry)}
    fingerprints = {k: file_sha256(path) for k, path in inputs.items()}
    _, selected = _read_model(inputs["model"], model_number, gemmi)
    target = read_sequence_file(inputs["order"])
    residues = _model_residues(selected, gemmi)
    by_chain = defaultdict(list)
    for site in residues:
        by_chain[site[0]].append(site)
    pins = chain_map or {}
    mapping = bind_path_chains(target, by_chain, pins)
    binding_basis = "declared_or_matching_chain_names"
    if mapping is None or any(len(by_chain[c]) != len(target[s]) for s, c in mapping.items()):
        # Existing explicit assignments constrain every alternative. Trust a
        # renamed strand only when the complete physical sequences identify it.
        sequences = {c: tuple(residues[k][0].name for k in path) for c, path in by_chain.items()}
        options = {s: [c for c, names in sequences.items() if names == tuple("D" + b for b in letters)
                       and (s not in pins or c == pins[s]) and (c not in pins.values() or pins.get(s) == c)]
                   for s, letters in target.items()}
        mapping = {s: choices[0] for s, choices in options.items() if len(choices) == 1}
        if set(mapping) == set(target) and set(mapping.values()) == set(by_chain) and len(target) == len(by_chain):
            binding_basis = "unique_exact_sequences"
        else:
            mapping, binding_basis = None, "unresolved"
    expected, sequence = {}, []
    path_map = mapping if mapping is not None else {c: c for c in by_chain}
    for strand, author in sorted(path_map.items()):
        path = by_chain[author]
        for i, key in enumerate(path):
            res, part = residues[key]
            if mapping is not None and res.name != "D" + target[strand][i]:
                sequence.append({"strand": strand, "ordinal": i+1, "author": key, "written": res.name,
                                 "target": target[strand][i]})
            if i:
                upstream = path[i-1]
                prev, start = residues[upstream]
                o3, phosphorus = _oxygen_or_p(prev, "O3'"), _oxygen_or_p(res, "P")
                expected[upstream, key] = {"strand": strand if mapping else None, "ordinals": [i, i+1], "author": [upstream, key],
                                           "across_segment_boundary": start[:2] != part[:2],
                                           "written_O3_P_A": dist(o3, phosphorus) if o3 and phosphorus else None}

    text, main = _table(inputs["geometry"].read_text(encoding="utf-8"))
    # Historical .geo files may report the effective model used when the table
    # was written. Preserve its printed distances and compare the final coordinates below.
    sections, rows = _printed_rows(text, _labels(selected), verify_lengths=False)
    if main not in sections:
        raise ValueError("The native file has no complete main bond table")
    observed, other = {}, []
    for ends, origin, numbers, image in rows:
        left, right = ends
        if left[2] == "P":
            left, right = right, left
        if (left[2], right[2]) != ("O3'", "P"):
            continue
        edge = (left[0], right[0])
        if image is not None or origin != main:
            other.append({"author": edge, "section": origin, "operator_on_printed_second": image,
                          "printed_endpoints": ends, "printed_O3_P_A": float(numbers["model"])})
        else:
            if edge in observed:
                raise ValueError(f"Duplicated native backbone bond at {edge}")
            observed[edge] = numbers["model"]
    matched, missing = [], []
    for edge, detail in expected.items():
        if edge not in observed:
            missing.append(detail)
            continue
        printed = observed[edge]
        written = detail["written_O3_P_A"]
        matches = written is not None and _within(written, printed, extra=sqrt(3)*.001)
        matched.append({**detail, "printed_O3_P_A": float(printed), "same_distance_within_rounding": matches})
    unexpected = [{"author": edge, "printed_O3_P_A": float(printed)} for edge, printed in observed.items()
                  if edge not in expected]
    differing = sum(not row["same_distance_within_rounding"] for row in matched)
    long_or_short = [row["author"] for row in matched if row["written_O3_P_A"] is None or
                     not _MIN_PO <= row["written_O3_P_A"] <= _MAX_PO]
    if mapping is None:
        status = "REVIEW_UNREGISTERED_GRAPH"
    elif missing or unexpected or sequence or other or long_or_short:
        status = "REVIEW_NATIVE_GRAPH"
    elif differing or main == _LEGACY:
        status = "REVIEW_NATIVE_PROVENANCE"
    else:
        status = "CONFIRMED_WRITTEN_BACKBONE"
    if fingerprints != {k: file_sha256(path) for k, path in inputs.items()}:
        raise ValueError("An input changed while the native bond table was being read")
    return {"schema": "nasolve.written-backbone/1", "status": status, "inputs_sha256": fingerprints,
            "model_number": selected.num, "strand_to_author": mapping, "binding_basis": binding_basis,
            "path_basis": "ordered_strands" if mapping is not None else "written_author_paths",
            "target_lengths": {s: len(seq) for s, seq in target.items()},
            "author_lengths": {c: len(path) for c, path in by_chain.items()}, "native_main_section": main,
            "outside_written_PO_range": long_or_short, "screened_PO_range_A": [_MIN_PO, _MAX_PO],
            "native_sections": sections, "expected_count": len(expected), "matched_count": len(matched),
            "matched": matched, "missing": missing, "unexpected": unexpected,
            "other_O3_P_rows": other, "sequence_mismatches": sequence, "coordinate_mismatches": differing}
