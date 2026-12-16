"""Confirm the actual native backbone, including a joined or broken TER boundary."""
import json

import pytest

from nasolve.register_doctor import main


def example(tmp_path, legacy=False):
    model, order, geometry = (tmp_path / f for f in ("written.pdb", "oligos.fa", "final.geo"))
    rows = []
    # Alternate author numbering/insertion code and a TER split on the same strand.
    def atom(site, nucleotide, name, x, insertion=" "):
        line = (f"ATOM  {len(rows)+1:5} {name:4} {nucleotide:>3} F{site:4}{insertion}   "
                f"{x:8.3f}{0.:8.3f}{0.:8.3f}{1.:6.2f}{40.:6.2f}          {name.strip()[0]:>2}  ")
        rows.append(line)
        return line[12:27]

    a = atom(-1, "DA", " O3'", 0.)
    rows.append("TER")
    b = atom(5, "DT", " P  ", 1.605, "B")
    c = atom(5, "DT", " O3'", 4., "B")
    d = atom(6, "DG", " P  ", 8.8)
    model.write_text("\n".join(rows + ["END", ""]))
    order.write_text(">F\nATG\n")
    def bond(left, right, distance):
        return (f'bond pdb="{left}"\n     pdb="{right}"\n'
                '  ideal model delta sigma weight residual\n'
                f'  1.605 {distance:.3f} 0.000 2.00e-02 2.50e+03 0.0\n')
    kind = "Bond restraints: 1" if legacy else "Bond | covalent geometry | restraints: 1"
    geom = f"Geometry restraints\n{kind}\nSorted by residual:\n" + bond(b, a, 1.605)
    if not legacy:
        geom += "Bond | User supplied | restraints: 1\n" + bond(c, d, 4.800)
    geometry.write_text(geom)
    return model, order, geometry


@pytest.mark.parametrize("legacy", [True, False])
def test_missing_native_bond_is_visible_after_a_recut(tmp_path, legacy):
    model, order, geometry = example(tmp_path, legacy)
    out = tmp_path / "comparison.json"
    command = ["verify-bonds", str(model), str(order), str(geometry), "--out", str(out)]
    assert main(command) == 0
    data = json.loads(out.read_bytes())
    assert data["status"] == "REVIEW_NATIVE_GRAPH"
    assert (data["expected_count"], data["matched_count"]) == (2, 1)
    assert data["missing"][0]["author"] == [["F", 5, "B"], ["F", 6, ""]]
    assert data["missing"][0]["written_O3_P_A"] == pytest.approx(4.8)
    assert len(data["other_O3_P_rows"]) == (0 if legacy else 1)
    assert data["matched"][0]["across_segment_boundary"]
    assert main(command) == 2


def test_distance_provenance_and_order_are_checked_separately(tmp_path):
    model, order, geometry = example(tmp_path)
    order.write_text(">F\nAAA\n")
    geometry.write_text(geometry.read_text().replace("1.605 1.605 0.000", "1.605 1.805 0.000"))
    out = tmp_path / "comparison.json"
    assert main(["verify-bonds", str(model), str(order), str(geometry), "--out", str(out)]) == 0
    data = json.loads(out.read_bytes())
    assert data["coordinate_mismatches"] == 1
    assert len(data["sequence_mismatches"]) == 2
    assert data["matched"][0]["printed_O3_P_A"] == 1.805
    assert data["matched"][0]["written_O3_P_A"] == pytest.approx(1.605)


def test_incomplete_bond_table_cannot_assign_an_absent_link(tmp_path):
    model, order, geometry = example(tmp_path, True)
    geometry.write_text(geometry.read_text().replace("Bond restraints: 1", "Bond restraints: 2"))
    out = tmp_path / "refused.json"
    assert main(["verify-bonds", str(model), str(order), str(geometry), "--out", str(out)]) == 2
    assert not out.exists()


def test_unregistered_author_paths_can_still_reveal_missing_bonds(tmp_path):
    model, order, geometry = example(tmp_path)
    order.write_text(">Z\nAT\n")
    out = tmp_path / "review.json"
    assert main(["verify-bonds", str(model), str(order), str(geometry), "--out", str(out)]) == 0
    report = json.loads(out.read_bytes())
    assert report["path_basis"] == "written_author_paths"
    assert report["strand_to_author"] is None
    assert report["matched_count"] == 1 and len(report["missing"]) == 1
    assert report["status"] == "REVIEW_UNREGISTERED_GRAPH"


def test_exact_sequence_can_bind_a_renamed_chain_and_mmcif(tmp_path):
    import gemmi

    model, order, geometry = example(tmp_path, True)
    cif = tmp_path / "writer.cif"
    gemmi.read_pdb(str(model), split_chain_on_ter=True).make_mmcif_document().write_file(str(cif))
    order.write_text(">X\nATG\n")
    out = tmp_path / "renamed.json"
    assert main(["verify-bonds", str(cif), str(order), str(geometry), "--out", str(out)]) == 0
    report = json.loads(out.read_bytes())
    assert report["strand_to_author"] == {"X": "F"}
    assert report["binding_basis"] == "unique_exact_sequences"
    assert report["matched_count"] == 1


def test_completed_verification_reports_hold_without_polluting_json(tmp_path, capsys):
    model, order, geometry = example(tmp_path)
    command = ["verify-bonds", str(model), str(order), str(geometry)]
    assert main(command) == 0
    first = json.loads(capsys.readouterr().out)
    out = tmp_path / "links.json"
    assert main([*command, "--out", str(out)]) == 0
    message = capsys.readouterr().out
    assert "REVIEW_NATIVE_GRAPH" in message and "1/2" in message
    assert "HOLD" in message and "F" in message and "4.8" in message
    assert json.loads(out.read_bytes()) == first
