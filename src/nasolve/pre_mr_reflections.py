"""Trace merged search amplitudes by Miller index and the original Free R flags."""
from collections import Counter
from dataclasses import dataclass
import hashlib
import math
import re
import struct

from .model_assessment import file_sha256


def _mean_columns(table, amplitude, sigma):
    labels = table.column_labels()
    if labels.count(amplitude) != 1 or labels.count(sigma) != 1:
        raise ValueError("The measured amplitude and sigma columns must each be unambiguous.")
    f, sig = table.column_with_label(amplitude), table.column_with_label(sigma)
    if (labels[:3] != ["H", "K", "L"] or table.batches or f.type != "F" or sig.type != "Q" or f.dataset_id != sig.dataset_id
            or not table.spacegroup or not table.cell.is_crystal()):
        raise ValueError("Supply merged mean amplitudes and sigmas from one indexed dataset.")
    return f, sig


def _measured_rows(table, f, sig):
    import gemmi

    asu = gemmi.ReciprocalAsu(table.spacegroup)
    ops = table.spacegroup.operations()
    seen = set()
    for index, row in enumerate(table.array):
        value, error = float(row[f.idx]), float(row[sig.idx])
        if math.isnan(value) and math.isnan(error):
            continue
        if not (math.isfinite(value) and value >= 0 and math.isfinite(error) and error > 0):
            raise ValueError("A measured amplitude has an invalid value or missing positive sigma.")
        hkl = tuple(float(v) for v in row[:3])
        if not all(v.is_integer() and abs(v) < 2**31 for v in hkl) or hkl == (0, 0, 0):
            raise ValueError("Invalid Miller index in the amplitude table.")
        key = tuple(asu.to_asu([int(v) for v in hkl], ops)[0])
        if key in seen:
            raise ValueError("Repeated symmetry-equivalent Miller index in the merged amplitudes.")
        seen.add(key)
        yield index, key, (value, error)
    if not seen:
        raise ValueError("No measured amplitudes in the selected columns.")


def indexed_amplitudes(table, amplitude, sigma):
    """Key measured scalar values by symmetry and Friedel equivalence."""
    f, sig = _mean_columns(table, amplitude, sigma)
    return {key: values for _, key, values in _measured_rows(table, f, sig)}


@dataclass(frozen=True)
class OriginalFlags:
    amplitude: str
    sigma: str
    flag_label: str
    test_value: int

    def __post_init__(self):
        if not all(isinstance(label, str) and label for label in (self.amplitude, self.sigma, self.flag_label)):
            raise ValueError("Give the original amplitude, sigma and Free R column labels.")
        if type(self.test_value) is not int or not 0 <= self.test_value < 2**31:
            raise ValueError("Give the original nonnegative integer Free R test value.")


def _indexed_digest(values, packing):
    """Network-order Miller indices and on-disk MTZ scalar values, in ASU index order."""
    digest = hashlib.sha256()
    row = struct.Struct(packing)
    for hkl in sorted(values):
        digest.update(row.pack(*hkl, *values[hkl]))
    return digest.hexdigest()


def _measurement_frame(table, amplitude):
    dataset = table.dataset(amplitude.dataset_id)
    cell = dataset.cell if dataset.cell.is_crystal() else table.cell
    return {
        "space_group": table.spacegroup.xhm(),
        "cell": list(cell.parameters),
        "project": dataset.project_name,
        "crystal": dataset.crystal_name,
        "dataset": dataset.dataset_name,
        "wavelength": dataset.wavelength,
    }


def select_work(source, selection, *, destination=None):
    """Apply the declared original flags without changing the indexed data or copying the full MTZ."""
    try:
        import gemmi
    except ImportError as exc:
        raise ValueError("Install NASolve's topology extra to read the measured MTZ.") from exc

    source_digest = file_sha256(source)
    table = gemmi.read_mtz_file(str(source))
    amplitude, sigma = _mean_columns(table, selection.amplitude, selection.sigma)
    frame = _measurement_frame(table, amplitude)
    if table.column_labels().count(selection.flag_label) != 1:
        raise ValueError("The original Free R flag column must exist and be unambiguous.")
    flag = table.column_with_label(selection.flag_label)
    if flag.type != "I":
        raise ValueError("The Free R flag column must have MTZ integer type I.")

    work_rows, work, assignments = [], {}, {}
    bins = Counter()
    flag_data = flag.array
    for index, hkl, values in _measured_rows(table, amplitude, sigma):
        number = float(flag_data[index])
        if not (number.is_integer() and 0 <= number < 2**31):
            raise ValueError("A measured reflection has a missing or invalid integer Free R flag.")
        original = int(number)
        assignments[hkl] = (original,)
        bins[original] += 1
        if original != selection.test_value:
            work_rows.append(index)
            work[hkl] = values
    if not work_rows or not bins[selection.test_value]:
        raise ValueError("The declared test value must separate measured observations into work and free sets.")
    if file_sha256(source) != source_digest:
        raise ValueError("The original observations changed during work-set selection.")

    if destination is not None:
        import numpy as np

        output = gemmi.Mtz(with_base=True)
        output.spacegroup = table.spacegroup
        output.set_cell_for_all(gemmi.UnitCell(*frame["cell"]))
        copied = output.add_dataset(frame["dataset"])
        copied.project_name, copied.crystal_name = frame["project"], frame["crystal"]
        copied.wavelength = frame["wavelength"]
        output.add_column(amplitude.label, "F", copied.id)
        output.add_column(sigma.label, "Q", copied.id)
        output.set_data(table.array[np.ix_(work_rows, [0, 1, 2, amplitude.idx, sigma.idx])])
        output.update_reso()
        output.write_to_file(str(destination))

    return {
        "schema": "nasolve.pre-mr-work-selection/1",
        "source_sha256": source_digest, "source_rows": table.nreflections, "measurement_frame": frame,
        "amplitude": selection.amplitude, "sigma": selection.sigma,
        "flag_label": selection.flag_label, "test_value": selection.test_value,
        "work": len(work), "withheld": bins[selection.test_value],
        "unmeasured": table.nreflections - len(assignments),
        "flag_counts": {str(k): bins[k] for k in sorted(bins)},
        "flag_assignments_sha256": _indexed_digest(assignments, ">4i"),
        "work_sha256": _indexed_digest(work, ">3i2f"),
    }


def verify_work_selection(proof, work_table, original=None):
    """Verify portable work values; when supplied, replay the experiment's original flag assignments."""
    if not isinstance(proof, dict) or proof.get("schema") != "nasolve.pre-mr-work-selection/1":
        raise ValueError("Invalid original Free R selection record.")
    selection = OriginalFlags(*(proof.get(k) for k in ("amplitude", "sigma", "flag_label", "test_value")))
    bins = proof.get("flag_counts")
    if (not isinstance(bins, dict) or not bins
            or not all(re.fullmatch(r"0|[1-9][0-9]*", key) and type(n) is int and n > 0 for key, n in bins.items())
            or not all(type(proof.get(k)) is int and proof[k] >= 0 for k in ("source_rows", "work", "withheld", "unmeasured"))
            or not all(isinstance(proof.get(k), str) and re.fullmatch("[0-9a-f]{64}", proof[k])
                       for k in ("source_sha256", "flag_assignments_sha256", "work_sha256"))
            or not proof["withheld"] or bins.get(str(selection.test_value)) != proof["withheld"]
            or sum(bins.values()) != proof["work"] + proof["withheld"]
            or proof["source_rows"] != sum(bins.values()) + proof["unmeasured"]):
        raise ValueError("The recorded original Free R bins and observation counts disagree.")
    values = indexed_amplitudes(work_table, selection.amplitude, selection.sigma)
    frame = _measurement_frame(work_table, work_table.column_with_label(selection.amplitude))
    if proof.get("measurement_frame") != frame or list(work_table.cell.parameters) != frame["cell"]:
        raise ValueError("The search crystal frame differs from the selected measured dataset.")
    if len(values) != proof["work"] or _indexed_digest(values, ">3i2f") != proof["work_sha256"]:
        raise ValueError("The search MTZ differs from the work observations selected by the original flags.")
    if original is not None and select_work(original, selection) != proof:
        raise ValueError("The supplied observed MTZ and original flags do not reproduce this search.")


def handoff_selection(pose, work_file, original, requested):
    """Prove that this placed rank used the original experiment's indexed work amplitudes."""
    recorded = pose["work_selection"]
    if recorded is not None:
        declared = OriginalFlags(*(recorded[k] for k in ("amplitude", "sigma", "flag_label", "test_value")))
        if requested is not None and requested != declared:
            raise ValueError("The requested columns or test value differ from the original PreMR selection.")
        if select_work(original, declared) != recorded:
            raise ValueError("The receiving observations and original flags differ from the selected search.")
        return recorded, "recorded_at_preparation"
    if requested is None:
        raise ValueError("This work-only search needs the original Free R column and test value to match it to measured data.")

    import gemmi

    measured = select_work(original, requested)
    work = gemmi.read_mtz_file(str(work_file))
    amplitude, sigma = pose["observations"]["labels"][3:5]
    frame = _measurement_frame(work, work.column_with_label(amplitude))
    source_frame = measured["measurement_frame"]
    if (frame["space_group"] != source_frame["space_group"] or frame["cell"] != source_frame["cell"]
            or list(work.cell.parameters) != source_frame["cell"]):
        raise ValueError("The saved work amplitudes and original data use different crystal settings or cells.")
    values = indexed_amplitudes(work, amplitude, sigma)
    if len(values) != measured["work"] or _indexed_digest(values, ">3i2f") != measured["work_sha256"]:
        raise ValueError("The original flag selection does not reproduce the saved work indices, amplitudes and sigmas.")
    return measured, "matched_at_handoff"
