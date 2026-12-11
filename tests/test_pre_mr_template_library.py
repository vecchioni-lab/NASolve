import json
from hashlib import sha256
from pathlib import Path

import pytest

from nasolve.cli import main


def library(root):
    rows = []
    for name, entry, partition, resolution, aliases in (
        ("target", "1AAA", [5, 12, 4], 2., ["1AAB"]),
        ("left", "2AAA", [6, 11, 4], 5., []),
        ("right", "3AAA", [5, 13, 3], 4., ["3AAB"]),
        ("long", "4AAA", [9, 12, 9], 3., []),
    ):
        directory = root / name
        directory.mkdir()
        card = directory / "card.json"
        card.write_text(json.dumps({"name": name, "entry": entry}))
        rows.append(dict(name=name, entry=entry, equivalent_entries=aliases, topology="three equivalent axes",
                         partition_bp=partition, axis_nt=sum(partition) + 2, resolution_A=resolution,
                         card=dict(relative_path=f"{name}/card.json", sha256=sha256(card.read_bytes()).hexdigest())))
    (root / "index.json").write_text(json.dumps(dict(schema="nasolve.mr-template-library/1", templates=rows)))
    return root


def test_neighbours_use_directional_counts_and_hold_out_target_alias(tmp_path, capsys):
    root = library(tmp_path)
    # An index-only drawing query works with the held-out coordinates and card offline.
    (root / "target/card.json").unlink()
    assert main(["premr", "templates", str(root), "--like", "1aab", "--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert [r["name"] for r in result] == ["right", "left", "long"]
    assert [r["drawing_rank"] for r in result] == [1, 1, 2]
    assert result[0]["differences_bp"] == [0, 1, 1]
    assert result[1]["differences_bp"] == [0, 1, 1]
    assert main(["premr", "templates", str(root), "--like", "target", "--exclude", "3aab", "--json"]) == 0
    assert [r["name"] for r in json.loads(capsys.readouterr().out)] == ["left", "long"]


def test_locally_relocated_card_and_changed_digest(tmp_path, capsys):
    src = tmp_path / "original"
    src.mkdir()
    root = library(src).rename(tmp_path / "moved")
    assert main(["premr", "templates", str(root), "--check-cards", "--json"]) == 0
    rows = json.loads(capsys.readouterr().out)
    assert len(rows) == 4
    assert all((root / row["card"]["relative_path"]).is_file() for row in rows)
    (root / "left/card.json").write_text("{}")
    assert main(["premr", "templates", str(root), "--check-cards"]) == 2
    assert "digest" in capsys.readouterr().err


@pytest.mark.parametrize("change", ["alias", "nonpositive", "outside", "unknown_exclusion", "unknown_target"])
def test_misidentified_donors_refuse(tmp_path, change):
    root = library(tmp_path)
    p = root / "index.json"
    index = json.loads(p.read_bytes())
    row = index["templates"][1]
    options = []
    if change == "alias":
        row["equivalent_entries"] = ["1AAB"]
    elif change == "nonpositive":
        row["partition_bp"][0] = False
    elif change == "outside":
        row["card"]["relative_path"] = "../card.json"
    elif change == "unknown_exclusion":
        options = ["--exclude", "unlisted"]
    else:
        options = ["--like", "unlisted"]
    p.write_text(json.dumps(index))
    assert main(["premr", "templates", str(root), *options]) == 2
