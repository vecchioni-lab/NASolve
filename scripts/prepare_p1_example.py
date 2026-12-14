"""Expand the two reviewed public P1 worksheets. No NASolve internals or network access."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory


# Public coordinate and reflection files from files.rcsb.org/download/.
# Author numbering is consecutive with no insertion codes in these two models.
# Return tracts are (arm, first slot, last slot) in 5′ to 3′ order, inclusive.
CASES = {
    "7u3o": {
        "model": "df89dc88bb216aec514d95361c070794f83d12ef974b4b6419c6b4df9dd7f85c",
        "sf": "19eec7331e42c6c644b30bf404c25b19eac9b0476fc914d3ef825bf227aed078",
        "first": 101, "centre": "M", "arms": {"A": 21, "B": 21, "C": 21},
        "returns": {
            "D": [("A", 23, 16), ("B", 8, 3)],
            "E": [("C", 23, 16), ("A", 8, 3)],
            "F": [("B", 23, 16), ("C", 8, 3)],
            "M": [("A", 11, 9), ("C", 15, 9), ("B", 15, 9), ("A", 15, 12)],
        },
    },
    "9zyw": {
        "model": "b6fd1d82d5c77d4515117f71fd620e73ecdbfdb39fa95386adc23fbc3055615c",
        "sf": "fa3d5ee2616b70aac6f81adc546170ca2ae6cf1d5afe43d50515219e99e21361",
        "first": 1, "centre": "G", "arms": {"A": 20, "C": 21, "E": 22},
        "returns": {
            "B": [("E", 24, 16), ("A", 7, 3)],
            "D": [("A", 22, 15), ("C", 8, 3)],
            "F": [("C", 23, 16), ("E", 8, 3)],
            "G": [("A", 10, 8), ("E", 15, 9), ("C", 15, 9), ("A", 14, 11)],
        },
    },
}


def tracks(code):
    case = CASES[code]
    paths = {arm: [(arm, "A", i) for i in range(1, n + 1)] for arm, n in case["arms"].items()}
    for chain, tracts in case["returns"].items():
        paths[chain] = [(arm, "B", i) for arm, start, end in tracts
                        for i in range(start, end - 1, -1)]
    return [{"drawing": [chain, j], "track": list(slot), "model": [chain, case["first"] + j - 1, ""]}
            for chain, path in paths.items() for j, slot in enumerate(path, 1)]


def check_pairs(code, rows, deposited):
    slots = {tuple(r["track"]): tuple(r["model"][:2]) for r in rows}
    proposed = {frozenset((address, slots[arm, "B", i]))
                for (arm, side, i), address in slots.items() if side == "A" and i >= 3}
    # Two slots between the flanking C/G pairs are register hypotheses only.
    extra = set()
    if code == "9zyw":
        extra = {frozenset((("C", 12), ("G", 14))), frozenset((("C", 14), ("G", 12)))}
    if len(proposed) != 57 or deposited != proposed - extra:
        raise ValueError("Worksheet and deposited base pairs disagree")


def ledger(code, model):
    case = CASES[code]
    seq = dict((chain, sequence) for chain, sequence in model.find(
        "_entity_poly.", ["pdbx_strand_id", "pdbx_seq_one_letter_code_can"]))
    rows = tracks(code)
    expected = {(chain, i) for chain, sequence in seq.items() for i in range(1, len(sequence) + 1)}
    if len(expected) != 126 or expected != {tuple(r["drawing"]) for r in rows}:
        raise ValueError("Worksheet and deposited strand lengths disagree")
    pairs = model.find("_ndb_struct_na_base_pair.", [
        "i_auth_asym_id", "i_auth_seq_id", "j_auth_asym_id", "j_auth_seq_id",
        "i_symmetry", "j_symmetry"])
    check_pairs(code, rows, {frozenset(((a, int(i)), (b, int(j))))
                             for a, i, b, j, op1, op2 in pairs if op1 == op2 == "1_555"})
    return {"schema": "nasolve.fixed-track-ledger/1", "model_sha256": case["model"],
            "centre": case["centre"], "source_centre_start": 1, "rods": list(case["arms"]),
            "drawing_sequences": seq, "sites": rows,
            "five_prime": {chain: "P" if chain == "M" else "OH" for chain in seq}}


def verify_columns(block, mtz):
    """Check float32 equality, retaining indices, missing values and original test assignments."""
    import gemmi
    import numpy as np

    columns = {"index_h": "H", "index_k": "K", "index_l": "L", "pdbx_r_free_flag": "FreeR_flag",
               "intensity_meas": "IMEAN", "intensity_sigma": "SIGIMEAN",
               "pdbx_FWT": "FWT", "pdbx_PHWT": "PHWT", "pdbx_DELFWT": "DELFWT",
               "pdbx_DELPHWT": "PHDELWT"}
    for tag, label in columns.items():
        values = block.find_values("_refln." + tag)
        original = np.array([gemmi.cif.as_number(v) for v in values], dtype=np.float32)
        if label not in mtz.column_labels() or not np.array_equal(original, mtz.column_with_label(label).array,
                                                                  equal_nan=True):
            raise ValueError(f"Check Gemmi version and conversion of {tag} to {label}")
    valid = np.isfinite(mtz.column_with_label("DELFWT").array) & np.isfinite(mtz.column_with_label("PHDELWT").array)
    test = mtz.column_with_label("FreeR_flag").array == 0
    return int(valid.sum()), int((test & valid).sum())


def prepare(code, coordinates, reflections, out):
    if out.exists() or out.is_symlink():
        raise ValueError(f"Choose a fresh output directory. {out} already exists.")
    files = {}
    for name, path in (("model", coordinates), ("sf", reflections)):
        files[name] = path.read_bytes()
        if sha256(files[name]).hexdigest() != CASES[code][name]:
            raise ValueError(f"{path} does not match the reviewed {code.upper()} {name} SHA-256. "
                             "Check the entry, file type and revision before continuing.")
    import gemmi

    book = ledger(code, gemmi.cif.read_string(files["model"]).sole_block())
    blocks = gemmi.as_refln_blocks(gemmi.cif.read_string(files["sf"]))
    block, = (b for b in blocks if b.block.name == f"r{code}sf")
    with TemporaryDirectory(dir=out.parent) as parent:
        stage = Path(parent) / "inputs"
        stage.mkdir()
        (stage / "model.cif").write_bytes(files["model"])
        (stage / "slots.json").write_text(json.dumps(book, indent=2) + "\n", encoding="utf-8")
        order = "".join(f">{k}\n{v}\n" for k, v in book["drawing_sequences"].items())
        (stage / "order.fa").write_text(order, encoding="utf-8")
        path = str(stage / "maps.mtz")
        gemmi.CifToMtz().convert_block_to_mtz(block).write_to_file(path)
        count, held = verify_columns(block.block, gemmi.read_mtz_file(path))
        stage.rename(out)
    print(f"{code.upper()} · {len(book['sites'])} sites · {count} complete difference coefficients "
          f"including {held} test rows · {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code", choices=CASES)
    parser.add_argument("coordinates", type=Path)
    parser.add_argument("reflections", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        prepare(args.code, args.coordinates, args.reflections, args.out)
    except (OSError, RuntimeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
