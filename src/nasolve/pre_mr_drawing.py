"""Translate a NAPrep drawing's paired positions into the actual 5′→3′ target strands."""
from __future__ import annotations

from hashlib import sha256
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
        or record.get("schema") != "naprep.pair-register/1"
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
    drawn, starts, numbers = {}, {}, set()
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
        if c in requested:
            first = requested[c]
            if type(first) is not int or not 1 <= first <= len(seq) or seq[first-1:] + seq[:first-1] != target[c]:
                raise ValueError(f"The stated physical start on {c} disagrees with the target sequence.")
        else:
            cycle = (seq + seq)[:-1]
            at = cycle.find(target[c])
            if at < 0:
                raise ValueError(f"The physical strand {c} does not match a rotation of the drawing.")
            if cycle.find(target[c], at + 1) >= 0:
                raise ValueError(f"Several drawing positions match the 5′ end of {c}; give --strand-start {c}=POSITION.")
            first = at + 1
        starts[c] = first
    if target.keys() != drawn.keys() or requested.keys() - starts.keys():
        raise ValueError("Target chains and declared starts must belong to the selected drawing.")
    return drawn, starts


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
    drawn, starts = _strands(record, strands, requested)
    runs = _physical_runs(record, drawn, starts)
    if five_prime != "hydroxyl":
        raise ValueError("The independent-duplex constructor requires a physical 5′ hydroxyl on every strand.")
    return {
        "schema": LAYOUT_SCHEMA, "target_sha256": file_sha256(target),
        "physical_five_prime": five_prime, "axes": axes, "pair_runs": runs,
        "drawing": {"file": "drawing.json", "sha256": sha256(raw).hexdigest(),
                    "starts": starts, "declared_starts": requested, "accepted_issues": sorted(accepted)},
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
