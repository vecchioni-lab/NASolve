"""Trace the complete physical sequence through the coordinate hosts of a moved crossover."""
import json
from pathlib import Path
from shutil import copyfile
from types import SimpleNamespace

import pytest

from nasolve.automr_input import read_sequence_file
from nasolve.cli import main
from nasolve.pre_mr_parts import _required_atoms

from .test_phosphate_duplex import FRAMES
from .test_pre_mr_stitch_register import drawing


def physical_pdb(target, dest):
    templates = {}
    for path in sorted(FRAMES.glob("*.pdb")):
        sites = {}
        for line in path.read_text().splitlines():
            if line[:6] != "ATOM  " or line[76:78].strip() in ("H", "D") or line[16] != " ":
                continue
            sites.setdefault((line[21:26], line[17:20].strip()), {})[line[12:16].strip()] = line
        for (_, code), atoms in sites.items():
            if code in ("DA", "DC", "DG", "DT") and _required_atoms(code[-1], 2) == atoms.keys():
                templates.setdefault(code[-1], atoms)
    assert len(templates) == 4
    lines = []
    for j, (chain, seq) in enumerate(read_sequence_file(target).items()):
        for n, base in enumerate(seq, 1):
            for name, line in templates[base].items():
                if name not in _required_atoms(base, n):
                    continue
                xyz = [float(line[k:k+8]) + delta for k, delta in zip((30, 38, 46), (5*j, 4*n, 0))]
                coords = "".join(f"{v:8.3f}" for v in xyz)
                lines.append(line[:6] + f"{len(lines)+1:5d}" + line[11:21] + f"{chain}{n:4d}"
                             + line[26:30] + coords + line[54:])
    dest.write_text("\n".join([*lines, "END", ""]))


def inputs(root, y="ACGTAC"):
    base = drawing(root, y=y)
    reg = root / "register"
    assert main(base + ["--after", "A:3", "--out", str(reg)]) == 0
    model = root / "physical.pdb"
    physical_pdb(root / "target.txt", model)
    return reg, model


def build(register, model, out, *, offset=1, coot=None):
    args = ["premr", "stitch-model", "--register", str(register), "--physical-model", str(model),
            "--offset", str(offset), "--out", str(out)]
    return main(args if coot is None else [*args, "--coot", str(coot)])


def sugars(path):
    return {row[21:26]: row[30:54] for row in path.read_text().splitlines() if row[12:16].strip() == "C1'"}


def test_same_letter_stitch_still_transfers_the_numbered_residues(tmp_path):
    reg, model = inputs(tmp_path)
    dest = tmp_path / "moved"
    assert build(reg, model, dest) == 0
    result = json.loads((dest / "construction.json").read_bytes())
    assert result["base_substitutions"] == [] and result["physical_links"] == 20
    assert result["geometry"]["residues"] == 24 and result["geometry"]["max_retained_shift_A"] == 0
    source, final = sugars(model), sugars(dest / "model.pdb")
    assert final["A   4"] == source["C   4"] and final["C   4"] == source["A   4"]
    assert build(reg, model, dest) == 2 and final == sugars(dest / "model.pdb")


def test_changed_pairing_calls_postmr_with_the_full_chemical_resequence(tmp_path, monkeypatch):
    import nasolve.pre_mr_stitch_model as owner
    reg, model = inputs(tmp_path, y="ACACAC")
    seen = []

    def capture(seed, actions, dictionaries, output, **kw):
        seen.extend((a.site, a.before, a.after) for a in actions)
        assert kw["coot_executable"] == Path("/fake/coot")
        # This deliberately broken return still has the pre-resequence bases.
        copyfile(seed, output)

    monkeypatch.setattr(owner, "construct_postmr_model", capture)
    monkeypatch.setattr(owner, "installation_from_candidate",
                        lambda path: SimpleNamespace(executable=Path("/fake/coot"), version="test"))
    out = tmp_path / "substituted"
    assert build(reg, model, out, coot="/fake/coot") == 2
    assert sorted(seen) == [("A:4", "DC", "DT"), ("C:4", "DT", "DC")]
    assert not (out / "construction.json").exists() and not (out / "model.pdb").exists()


def test_tampered_site_assignment_refuses_even_if_physical_sequences_match(tmp_path):
    reg, model = inputs(tmp_path)
    path = reg / "register.json"
    rec = json.loads(path.read_bytes())
    rec["alternatives"][2]["changed_pairs"][0]["partner_site"] = "C:1"
    path.write_text(json.dumps(rec))
    out = tmp_path / "bad"
    assert build(reg, model, out) == 2 and not out.exists()


@pytest.mark.parametrize("error", ["missing-site", "wrong-sequence", "missing-phosphate", "anisotropic"])
def test_source_requires_the_physical_sequences_ends_and_heavy_atoms(tmp_path, error):
    reg, model = inputs(tmp_path)
    lines = model.read_text().splitlines()
    if error == "missing-site":
        lines = [row for row in lines if row[21:26] != "A   1"]
    elif error == "wrong-sequence":
        lines = [row[:17] + " DA" + row[20:] if row[21:26] == "A   1" else row for row in lines]
    elif error == "missing-phosphate":
        lines = [row for row in lines if not (row[21:26] == "A   2" and row[12:16].strip() == "P")]
    else:
        lines.insert(1, "ANISOU" + lines[0][6:])
    model.write_text("\n".join(lines) + "\n")
    out = tmp_path / "bad"
    assert build(reg, model, out) == 2 and not out.exists()
