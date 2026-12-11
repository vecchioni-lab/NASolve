"""Translate a NAPrep drawing's paired positions into the actual 5′→3′ target strands."""
from __future__ import annotations

from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import re
import shutil
import tempfile

from .automr_input import read_sequence_file
from .model_assessment import file_sha256
from .pre_mr_parts import _SEARCH_CHAINS, _span, plan_duplexes

LAYOUT_SCHEMA = "nasolve.duplex-layout/2"


def parse_starts(values):
    starts = {}
    for value in values:
        match = re.fullmatch(r"([A-Za-z0-9])=([1-9][0-9]*)", value)
        if match is None or match[1] in starts:
            raise ValueError("Use --strand-start CHAIN=POSITION once per closed drawing strand.")
        starts[match[1]] = int(match[2])
    return starts


def _source(record):
    if (
        not isinstance(record, dict)
        or (record.get("schema"), record.get("motif")) not in (
            ("naprep.pair-register/1", None), ("naprep.pair-register/2", "tensegrity_triangle"))
        or record.get("numbering") != "drawing"
        or type(record.get("slide")) is not int
        or record["slide"] < 1
        or not isinstance(record.get("design"), str)
        or not re.fullmatch(rf"s{record['slide']:02d}-d[0-9]{{2,}}", record["design"])
    ):
        raise ValueError("Supply a NAPrep pair register in the original drawing numbering.")
    for field in ("deck", "designs"):
        row = record.get(field)
        if not (
            isinstance(row, dict)
            and isinstance(row.get("file"), str) and row["file"]
            and isinstance(row.get("sha256"), str) and re.fullmatch("[0-9a-f]{64}", row["sha256"])
        ):
            raise ValueError(f"The drawing lacks its {field} source fingerprint.")
    if record.get("held_groups") != []:
        raise ValueError("The drawing has unresolved pairing groups; review those boxes first.")


def _strands(record, target, requested):
    drawn, starts, numbers, repeated = {}, {}, set(), {}
    rows = record.get("strands")
    if not isinstance(rows, list) or not rows or not isinstance(requested, dict):
        raise ValueError("Expected the physical strands and their declared starts.")
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Invalid drawing strand.")
        c, n = row.get("chain"), row.get("strand")
        seq, closed = row.get("sequence"), row.get("closed_loop_in_drawing")
        if (not isinstance(c, str) or len(c) != 1 or c not in _SEARCH_CHAINS or c in drawn
                or c not in target or type(n) is not int or n < 1 or n in numbers
                or not isinstance(seq, str) or not seq or set(seq) - set("ACGT")
                or type(closed) is not bool):
            raise ValueError("Drawing strand labels, numbers and canonical sequences must identify the target.")
        drawn[c] = seq
        numbers.add(n)
        if not closed:
            if seq != target[c] or c in requested:
                raise ValueError(f"The physical strand {c} must match the open drawing from its 5′ end.")
            continue
        if len(seq) != len(target[c]):
            raise ValueError(f"Length differs for physical strand {c}.")
        cycle = (seq + seq)[:-1]
        at = cycle.find(target[c])
        if at < 0:
            raise ValueError(f"The physical strand {c} does not match a rotation of the drawing.")
        if cycle.find(target[c], at + 1) >= 0:
            repeated[c] = at + 1
        if c in requested:
            first = requested[c]
            if type(first) is not int or not 1 <= first <= len(seq) or seq[first-1:] + seq[:first-1] != target[c]:
                raise ValueError(f"The stated physical start on {c} disagrees with the target sequence.")
        else:
            if c in repeated and record.get("motif") != "tensegrity_triangle":
                raise ValueError(f"Several drawing positions match the 5′ end of {c}; give --strand-start {c}=POSITION.")
            first = at + 1
        starts[c] = first
    if target.keys() != drawn.keys() or requested.keys() - starts.keys():
        raise ValueError("Target chains and declared starts must belong to the selected drawing.")
    return drawn, starts, repeated


def triangle_strand_rotation(strands, centre, axes, runs, step):
    """One directed cyclic permutation preserving every drawn pair and open-strand sequence."""
    if (not isinstance(axes, list) or len(axes) != 3 or not all(isinstance(c, str) for c in axes)
            or len(set(axes)) != 3 or centre in axes or not set(axes) <= strands.keys()):
        return None
    outer = sorted(strands.keys() - {centre} - set(axes))
    if len(outer) != 3:
        return None
    pairs = {frozenset((a, b)) for left, right in runs
             for a, b in zip(_span(left, strands, 1), _span(right, strands, -1), strict=True)}
    partners = {c for pair in pairs if any(ch == centre for ch, _ in pair) for c, _ in pair if c != centre}
    if partners != set(axes):
        return None
    for shift in (1, 2):
        rotated_axes = axes[shift:] + axes[:shift]
        for other in permutations(outer):
            mapping = dict(zip([*axes, *outer], [*rotated_axes, *other], strict=True))
            if any(strands[c] != strands[d] or mapping[mapping[d]] != c for c, d in mapping.items()):
                continue
            rotated = {frozenset((centre, (i - 1 + step) % len(strands[centre]) + 1)
                                 if c == centre else (mapping[c], i) for c, i in pair) for pair in pairs}
            if rotated == pairs:
                return mapping
    return None


def _triangle_nick(strands, axes, runs, starts, requested, repeated):
    """Report numbering choices equivalent in the canonical sequence and pairing design."""
    report = {"equivalent_starts": {}, "numbering_only": []}
    if not repeated:
        return report
    if len(starts) == 1:
        centre = next(iter(starts))
        seq = strands[centre]
        step, remainder = divmod(len(seq), 3)
        # Additional sequence-compatible starts outside this threefold orbit
        # require their own register assignment.
        if (not remainder and (seq + seq).find(seq, 1) == step
                and triangle_strand_rotation(strands, centre, axes, runs, step)):
            first = repeated[centre]
            report["equivalent_starts"][centre] = sorted((first - 1 + j * step) % len(seq) + 1 for j in range(3))
            if centre not in requested:
                report["numbering_only"].append(centre)
            return report
    ambiguous = sorted(repeated.keys() - requested.keys())
    if ambiguous:
        raise ValueError(f"The triangle drawing does not establish equivalent nick registers on {', '.join(ambiguous)}; give --strand-start.")
    return report


def _physical_runs(record, drawn, starts):
    groups = record.get("groups")
    if not isinstance(groups, list) or not groups:
        raise ValueError("The drawing contains no assigned pair groups.")
    used, pairs = set(), []
    for group in groups:
        if not isinstance(group, dict) or not isinstance(group.get("runs"), list) or not group["runs"]:
            raise ValueError("Malformed pair group in the drawing.")
        for run in group["runs"]:
            if not isinstance(run, list) or len(run) != 2:
                raise ValueError("Each drawing pair run needs two ranges.")
            left, right = _span(run[0], drawn, 1), _span(run[1], drawn, -1)
            if len(left) != len(right) or left[0][0] == right[0][0]:
                raise ValueError("A pair needs equal-length antiparallel ranges on distinct strands.")
            for a, b in zip(left, right):
                if a in used or b in used:
                    raise ValueError("Two drawing pairs claim the same physical nucleotide.")
                used.update((a, b))
                pairs.append(sorted((c, (i - starts.get(c, 1)) % len(drawn[c]) + 1) for c, i in (a, b)))
    counts = {"pairs": len(pairs), "unassigned_nt": sum(map(len, drawn.values())) - len(used)}
    if record.get("counts") != counts or any(type(v) is not int for v in record["counts"].values()):
        raise ValueError("The drawn pairing counts disagree with the strand positions.")
    return _pair_runs(pairs)


def _pair_runs(pairs):
    """Group explicitly ordered partners into consecutive antiparallel runs."""
    runs = []
    for (a, i), (b, j) in sorted(pairs):
        if runs:
            left, right = runs[-1]
            if left[0] == a and right[0] == b and i == left[2] + 1 and j == right[2] - 1:
                left[2], right[2] = i, j
                continue
        runs.append([[a, i, i], [b, j, j]])
    return runs


def compile_layout(target, strands, raw, axes, five_prime, requested, accepted):
    record = json.loads(raw)
    _source(record)
    issues = record.get("open_issues")
    if (not isinstance(issues, list) or not isinstance(accepted, list)
            or any(not isinstance(code, str) or not code for code in [*issues, *accepted])
            or sorted(accepted) != sorted(set(issues))):
        raise ValueError(f"Review the drawing and name its exact unresolved codes with --accept-issue: {issues}")
    drawn, starts, repeated = _strands(record, strands, requested)
    runs = _physical_runs(record, drawn, starts)
    if five_prime != "hydroxyl":
        raise ValueError("The independent-duplex constructor requires a physical 5′ hydroxyl on every strand.")
    evidence = {"file": "drawing.json", "sha256": sha256(raw).hexdigest(),
                "starts": starts, "declared_starts": requested, "accepted_issues": sorted(accepted)}
    if record.get("motif") == "tensegrity_triangle":
        evidence["triangle_register"] = _triangle_nick(drawn, axes, runs, starts, requested, repeated)
    return {
        "schema": LAYOUT_SCHEMA, "target_sha256": file_sha256(target),
        "physical_five_prime": five_prime, "axes": axes, "pair_runs": runs,
        "drawing": evidence,
    }


def attached_drawing(layout_path, card):
    if not isinstance(card, dict) or card.get("schema") != LAYOUT_SCHEMA:
        return None
    evidence = card.get("drawing")
    if not isinstance(evidence, dict) or evidence.get("file") != "drawing.json":
        raise ValueError("The reviewed layout must name its local drawing.json.")
    path = layout_path.parent / "drawing.json"
    if path.is_symlink() or not path.is_file():
        raise ValueError("The original drawing register is missing or redirected.")
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != evidence.get("sha256"):
        raise ValueError("The drawing register differs from the reviewed layout.")
    return raw


def write_layout(target, drawing, out, axes, five_prime, starts, accepted):
    if out.exists() or out.is_symlink():
        raise ValueError(f"Reviewed layout folder already exists: {out}")
    with tempfile.TemporaryDirectory(dir=out.parent) as name:
        stage = Path(name)
        sequence = Path(shutil.copyfile(target, stage / "target.txt"))
        raw = drawing.read_bytes()
        strands = read_sequence_file(sequence)
        card = compile_layout(sequence, strands, raw, axes, five_prime, starts, accepted)
        plan_duplexes(strands, axes, card["pair_runs"])
        (stage / "drawing.json").write_bytes(raw)
        (stage / "layout.json").write_text(json.dumps(card, indent=2) + "\n", encoding="utf-8")
        out.mkdir()
        for member in ("target.txt", "drawing.json", "layout.json"):
            (stage / member).rename(out / member)
    return card
