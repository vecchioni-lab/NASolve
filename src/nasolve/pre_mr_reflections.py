"""Read merged amplitudes in a common indexed crystal frame."""
import math


def indexed_amplitudes(table, amplitude, sigma):
    """Key the measured scalar values by symmetry and Friedel equivalence."""
    import gemmi

    labels = table.column_labels()
    if labels.count(amplitude) != 1 or labels.count(sigma) != 1:
        raise ValueError("The measured amplitude and sigma columns must each be unambiguous.")
    f, sig = table.column_with_label(amplitude), table.column_with_label(sigma)
    if (labels[:3] != ["H", "K", "L"] or table.batches or f.type != "F" or sig.type != "Q" or f.dataset_id != sig.dataset_id
            or not table.spacegroup):
        raise ValueError("Supply merged mean amplitudes and sigmas from one indexed dataset.")
    asu = gemmi.ReciprocalAsu(table.spacegroup)
    ops = table.spacegroup.operations()
    indexed = {}
    for row in table.array:
        value, error = float(row[f.idx]), float(row[sig.idx])
        if math.isnan(value) and math.isnan(error):
            continue
        if not (math.isfinite(value) and value >= 0 and math.isfinite(error) and error > 0):
            raise ValueError("A measured amplitude has an invalid value or missing positive sigma.")
        hkl = tuple(float(v) for v in row[:3])
        if not all(v.is_integer() for v in hkl) or hkl == (0, 0, 0):
            raise ValueError("Invalid Miller index in the amplitude table.")
        key = tuple(asu.to_asu([int(v) for v in hkl], ops)[0])
        if key in indexed:
            raise ValueError("Repeated symmetry-equivalent Miller index in the merged amplitudes.")
        indexed[key] = (value, error)
    if not indexed:
        raise ValueError("No measured amplitudes in the selected columns.")
    return indexed
