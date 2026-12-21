"""A normal O3′–P length need not put P inside its four oxygens."""
import pytest


def _trial(*, exterior=False, swap=False, extra="", omit="", shift=-1, distances=None, group="P 2 2 2"):
    pytest.importorskip("gemmi")
    from nasolve.birch_phosphates import review_phosphates

    # C25 is one cell ahead of A1. The first transform restores the whole
    # donor. The second rotates the entire physical copy for strand Y.
    op = [(4.100, 5.900, 4.100), (4.100, 4.100, 5.900)]
    if exterior:
        op[1] = (5.100, 6.300, 5.800)
    if swap:
        op.reverse()
    rows = [("C Q 25 DC", "O3'", (15.900, 5.900, 5.900)),
            ("A R 1 DA", "P", (5., 5., 5.)), ("A R 1 DA", "O5'", (5.900, 4.100, 4.100)),
            ("A R 1 DA", "OP1", op[0]), ("A R 1 DA", "OP2", op[1])]
    body = "".join(f'{s} "{a}" {a[0]} {x:.3f} {y:.3f} {z:.3f} 1.00\n'
                   for s, a, (x, y, z) in rows if a != omit)
    fields = ("auth_asym_id label_asym_id auth_seq_id auth_comp_id label_atom_id "
              "type_symbol Cartn_x Cartn_y Cartn_z occupancy")
    raw = "data_example\nloop_\n" + "".join("_atom_site." + x + "\n" for x in fields.split()) + body + extra
    copies = ["x,y,z", "-x,-y,z+1"]
    d = 3**.5 * .9
    whole = {"molecular_images": copies, "representative": {}, "physical_links": []}
    for n, site, i in [(1, "C Q 25 DC", shift), (2, "A R 1 DA", 0)]:
        whole["representative"][str(n)] = dict(physical_sites=[["X", n], ["Y", n]], source_site=site.split(),
                                               source_image=["x,y,z", [i, 0, 0]])
    for c, length in zip("XY", distances or [d, d]):
        whole["physical_links"].append(dict(strand=c, donor=1, acceptor=2, O3_P_A=length))
    return review_phosphates(raw.encode(), whole, {"cell": [10, 10, 20, 90, 90, 90], "space_group": group})


def test_recheck_a_donor_on_the_declared_images_only():
    check = _trial()
    assert check["inspected"] == 2 and not check["issues"]
    assert check["sign"] in (-1, 1)
    assert _trial(swap=True)["sign"] == -check["sign"]
    issues = _trial(exterior=True)["issues"]
    assert [i["strand"] for i in issues] == ["X", "Y"]
    assert all("outside" in i["reason"] for i in issues)
    assert len(_trial(shift=0)["issues"]) == 2
    assert len(_trial(distances=[3**.5 * .9, 1.40])["issues"]) == 1


@pytest.mark.parametrize("kwargs", [
    {"omit": "OP2"}, {"omit": "P"}, {"omit": "O3'"},
    {"extra": "A R 1 DA OP1 O 4.100 5.900 4.100 1\n"},
    {"extra": "A R 1 DA OP3 O 4.100 5.900 4.100 1\n"},
    {"extra": "A R 1 DA S1 S 4.100 5.900 4.100 1\n"},
])
def test_missing_ambiguous_or_extra_oxygen_requires_review(kwargs):
    assert len(_trial(**kwargs)["issues"]) == 2


def test_incomplete_prerelease_audit_is_not_new_teaching_evidence(tmp_path, monkeypatch):
    from nasolve import birch_sources
    monkeypatch.setattr(birch_sources, "read_record", lambda path: {"schema": "nasolve.birch-source-audit/1"})
    with pytest.raises(ValueError, match="Regenerate"):
        birch_sources.SourcePolicy(tmp_path, tmp_path / "old.json")

def test_an_unoccupied_second_position_is_ignored_but_improper_images_are_held():
    assert not _trial(extra="A R 1 DA OP1 O 7.800 4.400 4.700 0.00\n")["issues"]
    with pytest.raises(ValueError, match="Sohncke"):
        _trial(group="P -1")
