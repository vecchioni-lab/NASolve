"""The teaching example must be usable without the laboratory's data directories."""

from hashlib import sha256
from pathlib import Path
import shutil

import pytest

pytest.importorskip("gemmi")

from nasolve.campaigns import _inventory
from nasolve.pre_mr_batch import _request
from nasolve.pre_mr_drawing import parse_starts, write_layout
from nasolve.pre_mr_parts import _body_layout, _layout
from nasolve.pre_mr_reflections import OriginalFlags, select_work

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def test_two_drawing_searches_from_a_relocated_copy(tmp_path):
    original = EXAMPLES / "899"
    folder = tmp_path / "new lab's drawing"
    tmp = tmp_path / "first"
    shutil.copytree(original, tmp)
    tmp.rename(folder)
    assert not _inventory(folder)  # Never appear as one ordinary AutoMR dataset.
    source = folder / "inputs"
    wanted = {
        name.removeprefix("examples/899/inputs/"): digest
        for line in (EXAMPLES / "inputs.sha256").read_text().splitlines()
        for digest, name in [line.split(maxsplit=1)] if name.startswith("examples/899/inputs/")
    }
    assert len(wanted) == 6
    assert wanted == {name: sha256((source / name).read_bytes()).hexdigest() for name in wanted}
    rows = _request((source / "two.json").read_bytes())
    assert [row["id"] for row in rows] == ["8N-order10", "9N2-order2"]
    for row, start, expected, work, test, checksum in (
        (rows[0], 10, [4, 13, 22], 1881, 88, "d6982aa149a933b2bc80d9e2674158c77521c0c43a12463c99bc3a629d14b206"),
        (rows[1], 2, [4, 12, 21], 2228, 136, "0da8b98f9fded74ce6f02d85f455deae7a931a083f8bf4e8550eb072dc8dbf3b"),
    ):
        out = tmp_path / row["id"]
        starts = parse_starts(row["strand_starts"])
        assert starts == {"G": start}
        write_layout(source / row["target"], source / row["drawing"], out, row["axes"],
                     row["five_prime"], starts, row["accepted_issues"])
        strands, plans = _layout(out / "target.txt", out / "layout.json")
        bodies, seams = _body_layout(strands, plans)
        assert len(strands) == 7 and sum(map(len, strands.values())) == 126
        assert [arm["axis"] for arm in bodies] == ["B", "D", "F"]
        assert sum(arm["paired_sites"] for arm in bodies) == 57
        assert len(seams) == 6
        assert [s["after"] for s in seams if s["strand"] == "G"] == expected
        flags = OriginalFlags(row["amplitude"], row["sigma"], row["free_label"], row["test_value"])
        proof = select_work(source / row["observations"], flags)
        assert proof["measurement_frame"]["space_group"] == "P 65"
        assert (proof["work"], proof["withheld"], proof["unmeasured"]) == (work, test, 0)
        assert proof["work_sha256"] == checksum
