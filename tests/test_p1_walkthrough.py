"""Offline checks on the published-example worksheet. Never fetch experimental data in CI."""
from collections import Counter
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/prepare_p1_example.py"


@pytest.mark.parametrize("code,arms,centre,first,observed", [
    ("7u3o", {"A": 21, "B": 21, "C": 21}, "M", 101, 57),
    ("9zyw", {"A": 20, "C": 21, "E": 22}, "G", 1, 55),
])
def test_deposited_tracks_cover_the_two_rails_once(code, arms, centre, first, observed):
    sheet = runpy.run_path(str(SCRIPT))
    rows = sheet["tracks"](code)
    slots = {tuple(row["track"]): tuple(row["model"]) for row in rows}
    assert len(rows) == len(slots) == len(set(slots.values())) == 126
    assert len({tuple(row["drawing"]) for row in rows}) == 126
    assert Counter(r["drawing"][0] for r in rows)[centre] == 21
    for row in rows:
        strand, ordinal = row["drawing"]
        assert row["model"] == [strand, first + ordinal - 1, ""]
    pairs = set()
    for rod, n in arms.items():
        for slot in range(1, n + 1):
            assert slots[rod, "A", slot] == (rod, first + slot - 1, "")
        for slot in range(3, n + 3):
            assert (rod, "B", slot) in slots
            if slot <= n:
                pairs.add(frozenset(slots[rod, side, slot][:2] for side in "AB"))
    omitted = {frozenset((("C", 12), ("G", 14))), frozenset((("C", 14), ("G", 12)))}
    deposited = pairs - omitted if code == "9zyw" else pairs
    assert len(deposited) == observed
    sheet["check_pairs"](code, rows, deposited)
    with pytest.raises(ValueError, match="pair"):
        sheet["check_pairs"](code, rows, deposited - {next(iter(deposited))})


def test_example_refuses_unpinned_bytes_without_writing(tmp_path):
    altered = tmp_path / "revised.cif"
    altered.write_text("data_7U3O\n", encoding="utf-8")
    target = tmp_path / "replay"
    run = subprocess.run([sys.executable, str(SCRIPT), "7u3o", str(altered), str(altered),
                          "--out", str(target)], capture_output=True, text=True)
    assert run.returncode == 2 and "SHA-256" in run.stderr
    assert not target.exists()


def test_example_preserves_signed_data_and_does_not_fill_or_reflag():
    gemmi = pytest.importorskip("gemmi")
    pytest.importorskip("numpy")
    check = runpy.run_path(str(SCRIPT))["verify_columns"]
    doc = gemmi.cif.read_string("""data_example
_cell.length_a 60
_cell.length_b 61
_cell.length_c 63
_cell.angle_alpha 90
_cell.angle_beta 91
_cell.angle_gamma 99
_symmetry.space_group_name_H-M 'P 1'
loop_
_refln.index_h
_refln.index_k
_refln.index_l
_refln.pdbx_r_free_flag
_refln.intensity_meas
_refln.intensity_sigma
_refln.pdbx_FWT
_refln.pdbx_PHWT
_refln.pdbx_DELFWT
_refln.pdbx_DELPHWT
-1 2 3 0 -4.2 1.9 10 113.6 2.7 -141.1
 2 3 4 8 19.1 2.3 15 -9.7 1.5   23.4
 3 4 5 ?    ?   ?  3  2.0   ?      ?
""")
    block, = gemmi.as_refln_blocks(doc)
    mtz = gemmi.CifToMtz().convert_block_to_mtz(block)
    assert check(block.block, mtz) == (2, 1)
    for label, index in (("FreeR_flag", 0), ("H", 0), ("DELFWT", 2), ("PHDELWT", 0)):
        values = mtz.column_with_label(label).array
        old = values[index]
        values[index] = 1
        with pytest.raises(ValueError, match=label):
            check(block.block, mtz)
        values[index] = old


def test_walkthrough_is_reachable_and_explains_the_failure():
    page = "p1-register-walkthrough.md"
    for name in ["README.md", "docs/README.md", "docs/fixed-track-register.md"]:
        assert page in (ROOT / name).read_text(encoding="utf-8")
    guide = (ROOT / "docs" / page).read_text(encoding="utf-8")
    for key in ("7U3O", "9ZYW", "prepare_p1_example.py", "nasolve-register-preview",
                "nasolve-register-seed", "--inspect", "--comparison", "nasolve-nick-register",
                "DELFWT", "PHDELWT", "UNAVAILABLE_FIXED_SLOTS"):
        assert key in guide
    assert "branch-artifacts" not in guide


def test_two_case_instructions_propagate_a_failed_command(tmp_path):
    bash = shutil.which("bash")
    if not bash:
        pytest.skip("The walkthrough uses Bash")
    guide = (ROOT / "docs/p1-register-walkthrough.md").read_text(encoding="utf-8")
    blocks = [b for b in re.findall(r"^```bash\n(.*?)^```$", guide, re.M | re.S)
              if "for entry in 7u3o 9zyw" in b]
    assert len(blocks) == 2
    (tmp_path / "7u3o").mkdir()
    (tmp_path / "9zyw").mkdir()
    for block in blocks:
        commands = ['LAB="$PWD"']
        for name in set(re.findall(r"\bnasolve-[a-z-]+", block)):
            commands.append(name + '() { echo "$PWD" >> "$LAB/calls" && return 19; }')
        run = subprocess.run([bash, "--noprofile", "--norc", "-c", "\n".join(commands + [block])],
                             cwd=tmp_path, env={"PATH": str(tmp_path)}, capture_output=True)
        assert run.returncode == 19
        calls = tmp_path / "calls"
        assert [Path(p).name for p in calls.read_text().splitlines()] == ["7u3o"]
        calls.write_text("")
