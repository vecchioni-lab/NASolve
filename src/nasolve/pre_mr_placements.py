"""Run a frozen PreMR search and keep the native evidence for each returned placement."""
from __future__ import annotations

from collections import defaultdict
import json
import math
import os
from pathlib import Path
import re
import subprocess

from .config import load_config
from .model_assessment import file_sha256
from .phaser import parse_selected_solution_scores, phaser_search_parameters
from .pre_mr import _body_count, _reference, composition_nucleotides, verify_search
from .pre_mr_reflections import indexed_amplitudes


_FILE = re.compile(r"\*\* Solution(?: #([1-9]\d*))? written to (PDB|MTZ) file:\s+(\S+)")
_HISTORY = re.compile(r"Solution(?: #([1-9]\d*))? annotation \(history\):")
_RANK_FILE = re.compile(r"PHASER\.([1-9]\d*)\.(pdb|mtz)")
_SOLUTION_COUNT = re.compile(r"\*\* There (?:was|were) (\d+) solutions?", re.I)
_WRITTEN_COUNT = re.compile(r"\*\* Pdb and/or Mtz files have been written with results for (\d+) of these solutions?", re.I)
_PRINT_LIMIT = re.compile(r"Annotation shown below for a maximum of a further (\d+) solutions?", re.I)
_ANNOTATION_CONTINUATION = re.compile(r"^(?:RFZ|TFZ|PAK|LLG)={1,2}\S+(?:\s|$)")
_ORDER_ROW = re.compile(r"\*\*\s+#(\d+)\s+(\S+)\s*([+*]?)")
_DEFAULT_REQUEST = "nasolve.pre-mr-run/1"
_FIXED_REQUEST = "nasolve.pre-mr-run/2"
_ORIGINAL_RESULT = "nasolve.pre-mr-placements/1"
_NUMBERED_RESULT = "nasolve.pre-mr-placements/2"
_SINGLE_RESULT = "nasolve.pre-mr-placements/3"
_FIXED_RESULT = "nasolve.pre-mr-placements/4"


def _regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or redirected PreMR search file: {path.name}")
    return path


def _run_folder(packet, number):
    if type(number) is not int or number < 1:
        raise ValueError("Supply a positive PreMR run number.")
    parent = packet / "searches"
    folder = parent / f"run_{number:03d}"
    if parent.is_symlink() or folder.is_symlink():
        raise ValueError("The numbered PreMR search must be inside its packet.")
    return folder


def _allocate(packet):
    parent = packet / "searches"
    if parent.is_symlink():
        raise ValueError("The PreMR searches directory is redirected.")
    parent.mkdir(exist_ok=True)
    number = 1
    while True:
        folder = _run_folder(packet, number)
        try:
            folder.mkdir()
        except FileExistsError:
            number += 1
        else:
            return number, folder


def _parameters(record, *, fixed_space_group=None):
    inputs = Path("../../inputs")
    bodies = [(body["id"], inputs / f"{body['id']}.pdb", 1) for body in record["bodies"]]
    return phaser_search_parameters(inputs / "work.mtz", Path("."), composition_nucleotides(record),
                                    record["target_copies"], bodies, single_cpu=True,
                                    keep_placements=record.get("keep_placements"), search_order=record.get("search_order"),
                                    fixed_space_group=fixed_space_group)


def _search_order_evidence(lines, submitted, policy):
    """Read each starred search stage in order, retaining gaps in the native evidence."""
    blocks = []
    current = None
    for raw in lines:
        line = raw.strip()
        if line == "** Search Order (next search *) (placed +):":
            current = []
            blocks.append(current)
        elif current is not None:
            row = _ORDER_ROW.fullmatch(line)
            if row:
                current.append(row.groups())
            else:
                if re.match(r"\*\*\s+#", line):
                    current.clear()
                current = None

    stages = []
    for block in blocks:
        order = [name for _, name, _ in block]
        next_bodies = [name for _, name, marker in block if marker == "*"]
        placed = [name for _, name, marker in block if marker == "+"]
        if ([int(num) for num, _, _ in block] != list(range(1, len(submitted) + 1))
                or set(order) != set(submitted) or len(next_bodies) != 1):
            stages.append(None)
        else:
            stages.append({"order": order, "next": next_bodies[0], "placed": placed})
    first = stages[0] if stages else None
    initial = None
    if first and not first["placed"]:
        initial = first["order"] == submitted and first["next"] == submitted[0]
    all_match = None
    if stages and all(stages):
        all_match = all(stage["order"] == submitted
                        and stage["placed"] + [stage["next"]] == submitted[:len(stage["placed"]) + 1]
                        for stage in stages)
    return {"requested": policy, "submitted": submitted, "stages": stages,
            "initial_order_matches_input": initial, "all_reported_orders_match_input": all_match}


def _tested_space_groups(lines):
    """Keep each actual Phaser search table, including any empty table."""
    groups = []
    header_indent = None
    for raw in lines:
        line = raw.strip()
        indent = len(raw) - len(raw.lstrip())
        if line == "Space Group(s) to be tested:":
            groups.append([])
            header_indent = indent
        elif header_indent is not None:
            if line and indent > header_indent:
                groups[-1].append(line)
            else:
                header_indent = None
    return groups


def _matches_space_group(name, requested, cell):
    import gemmi

    # Cell angles disambiguate rhombohedral axes. An ambiguous origin in the
    # printed symbol cannot certify a specific setting.
    for origin in ("1", "2"):
        group = gemmi.find_spacegroup_by_name(name, alpha=cell[3], gamma=cell[5], prefer=origin)
        if group is None or group.xhm() != requested:
            return False
    return True


def _pose(text):
    tokens = text.split()
    if len(tokens) < 9 or tokens[1] != "EULER" or tokens[5] != "FRAC":
        raise ValueError("Unrecognised Phaser ensemble rotation or translation.")
    rotation = [float(v) for v in tokens[2:5]]
    translation = [float(v) for v in tokens[6:9]]
    if not all(map(math.isfinite, rotation + translation)):
        raise ValueError("Nonfinite Phaser ensemble rotation or translation.")
    return {"ensemble": tokens[0], "euler_deg": rotation, "fractional_translation": translation}


def _summary(log, *, join_wrapped=True, allow_single=True):
    """Bind output to numbered ranks or the explicit single-solution footer."""
    files = defaultdict(dict)
    annotations = defaultdict(list)
    transforms = defaultdict(list)
    total_counts, written_counts, print_limits = set(), set(), set()
    status = version = current = None
    set_indent = None
    in_single = saw_single = False
    with _regular(log).open(encoding="utf-8", errors="replace") as stream:
        for raw in stream:
            line = raw.strip()
            indent = len(raw) - len(raw.lstrip())
            if set_indent is not None:
                if indent > set_indent and _ANNOTATION_CONTINUATION.match(line):
                    if join_wrapped:
                        annotations[current][-1] += " " + line
                    continue
                set_indent = None
            if allow_single and line == "** SINGLE solution":
                in_single = saw_single = True
                total_counts.add(1)
                written_counts.add(1)
            elif in_single and line.startswith(("CPU Time:", "*** Phaser Module:", "EXIT STATUS:")):
                in_single = False
                current = None
            if line.startswith("Version:") and version is None:
                version = line.partition(":")[2].strip()
            if line.startswith("EXIT STATUS:"):
                status = line.partition(":")[2].strip()
            if count := _SOLUTION_COUNT.fullmatch(line):
                total_counts.add(int(count[1]))
            if count := _WRITTEN_COUNT.fullmatch(line):
                written_counts.add(int(count[1]))
            if limit := _PRINT_LIMIT.fullmatch(line):
                print_limits.add((len(files), int(limit[1])))
            written = _FILE.fullmatch(line)
            if written and (written[1] is not None or in_single):
                rank, kind, name = written.groups()
                files[int(rank or 1)].setdefault(kind, []).append(name)
                current = None
            elif (header := _HISTORY.fullmatch(line)) and (header[1] is not None or in_single):
                current = int(header[1] or 1)
            elif not line:
                current = None
            elif current is not None:
                if line.startswith("SOLU SET "):
                    annotations[current].append(line.removeprefix("SOLU SET ").strip())
                    set_indent = indent
                elif line.startswith("SOLU 6DIM ENSE "):
                    transforms[current].append(line.removeprefix("SOLU 6DIM ENSE "))
    return files, annotations, transforms, status, version, total_counts, written_counts, print_limits, saw_single


def _same_pose(a, b):
    # The final Phaser log rounds angles to 0.1 degrees and translations to 0.01
    # fractional units. The PDB remark prints one more decimal place for each.
    return (a["ensemble"] == b["ensemble"]
            and all(abs((x-y+180) % 360 - 180) <= 0.055001
                    for x, y in zip(a["euler_deg"], b["euler_deg"]))
            and all(abs(x-y) <= 0.005501
                    for x, y in zip(a["fractional_translation"], b["fractional_translation"])))


def _map_frame(path, pdb, search, work):
    import gemmi
    import numpy as np

    table = gemmi.read_mtz_file(str(path))
    if not table.spacegroup or not table.cell.is_crystal() or table.nreflections < 1:
        raise ValueError("The ranked MTZ lacks a crystal frame or reflections.")
    columns = {column.label: column.type for column in table.columns}
    if columns.get("FWT") != "F" or columns.get("PHWT") != "P":
        raise ValueError("The ranked MTZ lacks the Phaser FWT/PHWT map coefficients.")
    amplitudes = table.column_with_label("FWT").array
    phases = table.column_with_label("PHWT").array
    usable = int(np.count_nonzero(np.isfinite(amplitudes) & np.isfinite(phases) & (amplitudes != 0)))
    if not usable:
        raise ValueError("The ranked MTZ has no usable FWT/PHWT map coefficient pairs.")
    if pdb is not None:
        structure = gemmi.read_structure(str(pdb))
        group = structure.find_spacegroup()
        if (not group or group.operations() != table.spacegroup.operations()
                or any(abs(x-y) > tolerance for x, y, tolerance in
                       zip(structure.cell.parameters, table.cell.parameters, (0.0011,)*3 + (0.006,)*3))):
            raise ValueError("The ranked model and map have different unit cells or space-group settings.")
    observations = search["observations"]
    same_setting = table.spacegroup.xhm() == observations["space_group"]
    same_cell = all(abs(a-b) <= tolerance for a,b,tolerance in
                    zip(table.cell.parameters, observations["cell"], (0.0011,)*3 + (0.006,)*3))
    comparison = {"status": "FRAME_REVIEW"}
    if same_setting and same_cell:
        f, sigma = ("F", "SIGF") if "F" in columns and "SIGF" in columns else observations["labels"][3:5]
        actual = indexed_amplitudes(table, f, sigma)
        extra = sum(index not in work for index in actual)
        changed = sum(index in work and work[index] != observed for index, observed in actual.items())
        if extra or changed:
            raise ValueError(f"Ranked map contains {extra} unsubmitted indices and {changed} changed work observations.")
        comparison = {"status": "EXACT" if len(work) == len(actual) else "SUBSET",
                      "matching": len(actual), "submitted": len(work)}
    return {"space_group": table.spacegroup.xhm(), "cell": list(table.cell.parameters),
            "reflections": table.nreflections, "usable_map_coefficients": usable, "columns": table.column_labels(),
            "same_input_setting": same_setting, "same_input_cell": same_cell, "work_observations": comparison}


def _history(rank, annotations, transforms, search):
    native = parse_selected_solution_scores("\n".join("REMARK " + line for line in annotations))
    problems = []
    if native["status"] != "PARSED":
        problems.append("The native history is missing a unique valid final score.")
    poses = []
    try:
        poses = [_pose(value) for value in transforms]
        names = [pose["ensemble"] for pose in poses]
        if not names or len(names) != len(set(names)) or not set(names) <= {b["id"] for b in search["bodies"]}:
            raise ValueError("The annotated native transforms do not identify distinct submitted bodies.")
    except ValueError as exc:
        problems.append(str(exc))
    return {"rank": rank, "tfz": native["tfz"], "llg": native["llg"], "score_kind": native["score_kind"],
            "poses": poses, "problems": problems}


def _placement(packet, folder, rank, search, files, history, work):
    pdb, mtz = (folder / f"PHASER.{rank}.{suffix}" for suffix in ("pdb", "mtz"))
    row = {**history, "model": None, "map": None, "nucleotides": None, "map_frame": None}
    problems = row["problems"]
    for kind, key, path in (("PDB", "model", pdb), ("MTZ", "map", mtz)):
        if files.get(kind) != [path.name]:
            problems.append(f"The final native log does not name exactly {path.name} for this rank.")
        if path.is_symlink():
            problems.append(f"Redirected native output: {path.name}.")
        elif path.is_file():
            row[key] = _reference(path, packet)
        else:
            problems.append(f"Missing {path.name}.")
    if row["model"]:
        try:
            text = pdb.read_text(encoding="ascii")
            score = parse_selected_solution_scores(text)
            if score["status"] != "PARSED" or any(score[key] != history[key] for key in ("tfz", "llg", "score_kind")):
                problems.append("The model's final score does not match its rank in the native log.")
            row["nucleotides"] = _body_count(pdb)
            poses = [_pose(line.removeprefix("REMARK ENSEMBLE ")) for line in text.splitlines()
                     if line.startswith("REMARK ENSEMBLE ")]
            row["poses"] = poses
            reported = history["poses"]
            names = [pose["ensemble"] for pose in poses]
            bodies = {body["id"]: body["nucleotides"] for body in search["bodies"]}
            if (not poses or len(set(names)) != len(names) or not set(names) <= bodies.keys()
                    or len(poses) != len(reported) or not all(_same_pose(a,b) for a,b in zip(poses, reported))):
                problems.append("The native ensemble transforms cannot be associated with this model.")
            elif row["nucleotides"] != sum(bodies[name] for name in names):
                problems.append("The placed nucleotide count disagrees with the reported search bodies.")
        except (RuntimeError, ValueError) as exc:
            problems.append(str(exc))
    if row["map"]:
        try:
            row["map_frame"] = _map_frame(mtz, pdb if row["model"] else None, search, work)
            if row["map_frame"]["work_observations"]["status"] == "FRAME_REVIEW":
                problems.append("The ranked output uses a different crystal frame. Review the indexed work observations.")
        except (RuntimeError, ValueError) as exc:
            problems.append(str(exc))
    return row


def _work_values(packet, search):
    import gemmi

    table = gemmi.read_mtz_file(str(packet / "inputs/work.mtz"))
    return indexed_amplitudes(table, *search["observations"]["labels"][3:5])


def _unprinted(total, written, ranks, output_ranks, limits):
    """Recognise only an explicitly limited, contiguous prefix of native ranks."""
    if len(limits) != 1 or total is None or not written:
        return None
    after, limit = next(iter(limits))
    prefix = written + limit
    if (after == written == len(output_ranks) == max(output_ranks, default=0)
            and len(ranks) == max(ranks, default=0) == prefix and prefix < total):
        return {"first": prefix + 1, "last": total, "count": total - prefix}
    return None


def _result(packet, folder, request, search, code, timed_out, work, *, schema=None):
    if type(code) is not int or type(timed_out) is not bool:
        raise ValueError("Invalid native return status.")
    launcher_log = _regular(folder / "launcher.log")
    fixed_group = request.get("fixed_space_group")
    files, annotations, transforms, exit_status, version, total_counts, written_counts, limits, single = _summary(
        launcher_log, join_wrapped=schema != _ORIGINAL_RESULT, allow_single=schema in (None, _SINGLE_RESULT, _FIXED_RESULT)
    )
    if schema is None:
        schema = _SINGLE_RESULT if single else _NUMBERED_RESULT
        if fixed_group is not None:
            schema = _FIXED_RESULT
    output_ranks = set(files)
    for path in folder.iterdir():
        if match := _RANK_FILE.fullmatch(path.name):
            output_ranks.add(int(match[1]))
    ranks = output_ranks | set(annotations) | set(transforms)
    rows, summary_only, problems = [], [], []
    for rank in sorted(ranks):
        history = _history(rank, annotations[rank], transforms[rank], search)
        if rank in output_ranks:
            rows.append(_placement(packet, folder, rank, search, files.get(rank, {}), history, work))
        else:
            summary_only.append(history)
    total = next(iter(total_counts)) if len(total_counts) == 1 else None
    written = next(iter(written_counts)) if len(written_counts) == 1 else None
    unprinted = _unprinted(total, written, ranks, output_ranks, limits) if schema != _ORIGINAL_RESULT else None
    if len(total_counts) > 1 or (total is not None and not unprinted
                                 and (len(ranks) != total or max(ranks, default=0) != total)):
        problems.append("The native solution count and the ranked histories disagree.")
    if len(written_counts) > 1 or (written is not None and written != len(output_ranks)):
        problems.append("The number of ranked outputs disagrees with the native file count.")
    if summary_only and written is None:
        problems.append("Phaser lists ranks without files and did not confirm how many outputs it wrote.")
    setting = {}
    if fixed_group is not None:
        with launcher_log.open(encoding="utf-8", errors="replace") as stream:
            tested = _tested_space_groups(stream)
        cell = search["observations"]["cell"]
        native_match = bool(tested) and all(len(groups) == 1 and _matches_space_group(groups[0], fixed_group, cell)
                                            for groups in tested)
        written_match = all(row["map_frame"] and row["map_frame"]["same_input_setting"] for row in rows)
        if not native_match:
            problems.append(f"Phaser did not report {fixed_group} as the sole tested setting in every native search table.")
        if not written_match:
            problems.append(f"The written ranks do not all verify in the requested setting {fixed_group}.")
        setting["fixed_space_group"] = {"requested": fixed_group, "tested_groups": tested,
                                        "verified": native_match and written_match}
    if timed_out:
        status = "TIMED_OUT"
    elif code != 0 or exit_status != "SUCCESS":
        status = "NATIVE_FAILED"
    elif problems or any(row["problems"] for row in rows + summary_only):
        status = "OUTPUT_REVIEW"
    elif not rows:
        status = "NO_PLACEMENT"
    else:
        status = "PLACEMENTS_RECORDED"
    order = {}
    if "search_order" in search:
        with launcher_log.open(encoding="utf-8", errors="replace") as stream:
            order["search_order"] = _search_order_evidence(
                stream, [body["id"] for body in search["bodies"]], search["search_order"])
    return {"schema": schema, "run": request["run"],
            "request": _reference(folder / "request.json", packet), "phenix_version": request["phenix_version"],
            "phaser_version": version, "parameters": _reference(folder / "phaser.eff", packet),
            "log": _reference(launcher_log, packet), "return_code": code, "timed_out": timed_out,
            "native_exit_status": exit_status, "native_solution_count": total, "native_written_count": written,
            **({"unprinted_ranks": unprinted} if unprinted else {}),
            "status": status, "problems": problems, "placements": rows, "summary_only": summary_only, "selected_rank": None,
            **order, **setting}


def _write(path, record):
    pending = path.with_suffix(".tmp")
    with pending.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2, allow_nan=False)
        stream.write("\n")
    pending.rename(path)


def run_search(packet, phenix_root=None, timeout=None, *, fixed_space_group=False, on_request=None, on_process=None):
    from .cif_generation import _terminate_owned_group
    from .phenix_runtime import discover_phenix

    if timeout is not None and (not math.isfinite(timeout) or timeout <= 0):
        raise ValueError("The time limit must be positive and finite.")
    if on_process is not None and timeout is None:
        raise ValueError("A campaign search requires a finite native time limit.")
    packet = Path(packet).resolve(strict=True)
    setup = _regular(packet / "setup.json")
    digest = file_sha256(setup)
    search = verify_search(packet)
    fixed_group = search["observations"]["space_group"] if fixed_space_group else None
    work = _work_values(packet, search)
    phenix = discover_phenix(load_config(), explicit=phenix_root)
    number, folder = _allocate(packet)
    parameters = folder / "phaser.eff"
    submitted_parameters = _parameters(search, fixed_space_group=fixed_group)
    parameters.write_text(submitted_parameters, encoding="utf-8")
    request = {"schema": _DEFAULT_REQUEST, "run": number, "setup_sha256": digest,
               "phenix_version": phenix.version, "timeout_seconds": timeout}
    if fixed_group is not None:
        request.update(schema=_FIXED_REQUEST, fixed_space_group=fixed_group)
    _write(folder / "request.json", request)
    if on_request is not None:
        on_request(number)
    timed_out = False
    if on_process is not None:
        from .campaign_process import run_owned_command

        try:
            code = run_owned_command([str(phenix.executables["phenix.phaser"]), "phaser.eff"],
                                     log_path=folder / "launcher.log", cwd=folder, environment=phenix.environment,
                                     timeout_seconds=timeout, on_process=on_process)
        except subprocess.TimeoutExpired as exc:
            if not getattr(exc, "stopped_verified", False):
                raise
            code, timed_out = exc.returncode if exc.returncode is not None else 124, True
    else:
        with (folder / "launcher.log").open("xb") as log:
            try:
                process = subprocess.Popen([str(phenix.executables["phenix.phaser"]), "phaser.eff"],
                                           cwd=folder, env=phenix.environment, stdin=subprocess.DEVNULL,
                                           stdout=log, stderr=subprocess.STDOUT, start_new_session=os.name == "posix")
            except OSError as exc:
                log.write(f"Could not start Phaser: {exc}\n".encode())
                code = 127
            else:
                try:
                    code = process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    _terminate_owned_group(process)
                    code, timed_out = process.returncode, True
                except BaseException:
                    _terminate_owned_group(process)
                    raise
    if (file_sha256(setup) != digest or verify_search(packet) != search
            or parameters.read_text(encoding="utf-8") != submitted_parameters):
        raise ValueError("The submitted search changed while Phaser was running.")
    result = _result(packet, folder, request, search, code, timed_out, work)
    _write(folder / "result.json", result)
    return result


def read_numbered_search(packet, number, *, observed_mtz=None):
    """Reopen a native run with the exact verified inputs that produced its ranks."""
    packet = Path(packet).resolve(strict=True)
    search = verify_search(packet, observed_mtz=observed_mtz)
    folder = _run_folder(packet, number)
    request = json.loads(_regular(folder / "request.json").read_bytes())
    if (not isinstance(request, dict) or request.get("schema") not in (_DEFAULT_REQUEST, _FIXED_REQUEST)
            or type(request.get("run")) is not int or request["run"] != number
            or request.get("setup_sha256") != file_sha256(packet / "setup.json")
            or not isinstance(request.get("phenix_version"), str)):
        raise ValueError("The numbered run disagrees with its verified parent search or parameters.")
    fixed_group = request.get("fixed_space_group")
    if request["schema"] == _FIXED_REQUEST:
        if fixed_group != search["observations"]["space_group"]:
            raise ValueError("The fixed space group differs from the verified work MTZ's setting.")
        supported_results = (_FIXED_RESULT,)
    else:
        if "fixed_space_group" in request:
            raise ValueError("The numbered run cannot declare a fixed setting under its default policy.")
        supported_results = (_ORIGINAL_RESULT, _NUMBERED_RESULT, _SINGLE_RESULT)
    if _regular(folder / "phaser.eff").read_text(encoding="utf-8") != _parameters(search, fixed_space_group=fixed_group):
        raise ValueError("The numbered run disagrees with its verified parent search or parameters.")
    saved = json.loads(_regular(folder / "result.json").read_bytes())
    if not isinstance(saved, dict) or saved.get("schema") not in supported_results:
        raise ValueError("Unrecognised numbered PreMR result.")
    inputs = (packet, folder, request, search, saved.get("return_code"), saved.get("timed_out"),
              _work_values(packet, search))
    current = _result(*inputs)
    if saved == current:
        return search, saved
    if saved["schema"] in (_ORIGINAL_RESULT, _NUMBERED_RESULT):
        if (saved["schema"] == _ORIGINAL_RESULT and current["schema"] == _NUMBERED_RESULT
                and "unprinted_ranks" not in current and saved == {**current, "schema": _ORIGINAL_RESULT}):
            return search, saved
        # Reproduce both the frozen files and the historical interpretation before revising a readback.
        if saved == _result(*inputs, schema=saved["schema"]):
            return search, {**current, "recorded_status": saved["status"], "recorded_schema": saved["schema"]}
    raise ValueError("The ranked native model, map, score or original search has changed.")


def read_result(packet, number, *, observed_mtz=None):
    return read_numbered_search(packet, number, observed_mtz=observed_mtz)[1]


def print_result(result, packet):
    print(f"PreMR run {result['run']}: {result['status']} ({len(result['placements'])} file ranks, "
          f"{len(result['summary_only'])} additional native summaries).")
    if "fixed_space_group" in result:
        group = result["fixed_space_group"]
        state = "verified" if group["verified"] else "unverified"
        print(f"  Fixed space group {group['requested']}: {state} in the native evidence.")
    if "search_order" in result:
        order = result["search_order"]
        print(f"  Requested search order: {order['requested']}.")
        for stage in order["stages"]:
            if stage is None:
                print("  Phaser printed an incomplete search stage.")
            else:
                placed = ", ".join(stage["placed"]) or "none"
                print(f"  Placed: {placed}. Next search: {stage['next']}.")
        if not order["stages"]:
            print("  No native search-order stages were reported.")
    if "recorded_status" in result:
        print(f"  Original record: {result['recorded_status']}. Rechecked the native score and print history.")
    if "unprinted_ranks" in result:
        missing = result["unprinted_ranks"]
        print(f"  Phaser counted ranks {missing['first']}–{missing['last']} without printing an individual history.")
    for issue in result["problems"]:
        print(f"  {issue}")
    for row in result["placements"]:
        if row["problems"]:
            print(f"  Rank {row['rank']}: " + " ".join(row["problems"]))
        else:
            print(f"  Rank {row['rank']}: TFZ {row['tfz']:g}, LLG {row['llg']}, "
                  f"{packet / row['model']['relative_path']}")
