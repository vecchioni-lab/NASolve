"""Read primary atom roles in an isolated source phosphate monoester."""
from collections import Counter

from .cif_attachment_sites import _neutral_hydroxyl_hydrogens
from .cif_linked_preparation import atom_rows
from .cif_stereochemistry_audit import _graph
from .cif_whole_furanose import _RETAINED_PHOSPHATE_OXYGENS


def _review(row, issue, names, *, incomplete=False):
    return {**row, "status": "INCOMPLETE_SOURCE_DECLARATIONS" if incomplete else "UNRESOLVED_SOURCE_ROLES",
            "issue": issue, "offending_atoms": sorted(set(names))}


def _local_evidence(p, atoms, graph):
    elements, bonds, charges, neighbors = graph
    adjacent = neighbors[p]
    local = {p, *adjacent}
    edges = set()
    for atom in adjacent:
        local.update(neighbors[atom])
        edges.update(tuple(sorted((atom, other))) for other in neighbors[atom])
    flags = {a: atoms[a].get("pdbx_leaving_atom_flag") for a in local}
    records = {a: {"element": elements[a], "formal_charge": charges[a], "leaving_flag": flags[a],
                   "alternate_id": atoms[a].get("alt_atom_id")} for a in sorted(local)}
    collisions = {}
    for primary, record in atoms.items():
        alternate = record.get("alt_atom_id")
        if alternate in atoms and alternate != primary and (primary in local or alternate in local):
            collisions[primary] = alternate
    row = dict(phosphorus=p, atoms=records, bonds=[{"atoms": list(edge), "order": bonds[edge]} for edge in sorted(edges)],
               alternate_primary_collisions=collisions)

    return row, flags, edges


def _center(p, centers, atoms, graph, aromatic_edges):
    elements, bonds, charges, neighbors = graph
    adjacent = neighbors[p]
    row, flags, edges = _local_evidence(p, atoms, graph)
    linked_phosphorus = {n for a in adjacent if elements[a] == "O"
                         for n in neighbors[a] - {p} if elements[n] == "P"}
    if linked_phosphorus:
        bridges = [a for a in adjacent if elements[a] == "O" and neighbors[a] & linked_phosphorus]
        return _review(row, "PHOSPHORUS_OXYGEN_PHOSPHORUS_BRIDGE", [p, *bridges, *linked_phosphorus])
    if len(centers) != 1:
        return _review(row, "MULTIPLE_PHOSPHORUS_CENTERS", centers)
    sulfur = [a for a in adjacent if elements[a] == "S"]
    if sulfur:
        return _review(row, "PHOSPHORUS_SULFUR_BOND", [p, *sulfur])
    if len(adjacent) != 4 or any(elements[a] != "O" for a in adjacent):
        return _review(row, "REQUIRE_FOUR_OXYGEN_NEIGHBORS", [p, *adjacent])
    aromatic = edges & aromatic_edges
    if aromatic:
        return _review(row, "AROMATIC_BOND_IN_PHOSPHATE", [a for edge in aromatic for a in edge])
    unknown_charge = [a for a in row["atoms"] if charges[a] is None or not charges[a].is_integer()]
    if unknown_charge:
        return _review(row, "MISSING_OR_NONINTEGRAL_FORMAL_CHARGE", unknown_charge, incomplete=True)
    unknown_flag = [a for a in row["atoms"] if flags[a] not in {"Y", "N"}]
    if unknown_flag:
        return _review(row, "MISSING_OR_UNRECOGNIZED_LEAVING_FLAG", unknown_flag, incomplete=True)

    heavy = {a: {n for n in neighbors[a] if n != p and elements[n] not in {"H", "D"}} for a in adjacent}
    bridges = [a for a in adjacent if heavy[a]]
    if len(bridges) != 1:
        return _review(row, "REQUIRE_ONE_CARBON_LINKED_OXYGEN", [p, *bridges, *(n for a in bridges for n in heavy[a])])
    bridge, = bridges
    other = sorted(heavy[bridge])
    if len(other) != 1 or elements[other[0]] != "C":
        return _review(row, "UNSUPPORTED_BRIDGE_PARTNER", [bridge, *other])
    carbon, = other

    def order(a, b):
        return bonds[tuple(sorted((a, b)))]

    if (neighbors[bridge] != {p, carbon} or charges[bridge] != 0
            or order(p, bridge) != "SINGLE" or order(bridge, carbon) != "SINGLE"):
        return _review(row, "REQUIRE_NEUTRAL_CARBON_OXYGEN_PHOSPHORUS_BRIDGE", [p, bridge, carbon])
    marked_scaffold = [a for a in (p, bridge, carbon) if flags[a] == "Y"]
    if marked_scaffold:
        return _review(row, "NONTERMINAL_ATOM_MARKED_LEAVING", marked_scaffold)
    marked = sorted(a for a in adjacent - {bridge} if flags[a] == "Y")
    if len(marked) != 1:
        return _review(row, "REQUIRE_ONE_MARKED_TERMINAL_OXYGEN", marked or adjacent - {bridge})
    leaving, = marked
    hydrogens = _neutral_hydroxyl_hydrogens(leaving, *graph)
    if not hydrogens or order(p, leaving) != "SINGLE":
        return _review(row, "REQUIRE_EXPLICIT_NEUTRAL_LEAVING_HYDROXYL", [leaving, *neighbors[leaving] - {p}])
    hydrogen, = hydrogens

    retained = sorted(adjacent - {bridge, leaving})
    for atom in retained:
        others = neighbors[atom] - {p}
        flagged_hydrogens = [n for n in others if flags[n] == "Y"]
        if flagged_hydrogens:
            return _review(row, "RETAINED_OXYGEN_HYDROGEN_MARKED_LEAVING", [atom, *flagged_hydrogens])
        kind = order(p, atom)
        if kind == "SINGLE" and _neutral_hydroxyl_hydrogens(atom, *graph):
            continue
        if others or (kind, charges[atom]) not in {("SINGLE", -1), ("DOUBLE", 0)}:
            return _review(row, "UNSUPPORTED_RETAINED_OXYGEN_STATE", [atom, *others])
    doubles = sum(order(p, a) == "DOUBLE" for a in adjacent)
    if (charges[p], doubles) not in {(0, 1), (1, 0)}:
        return _review(row, "UNSUPPORTED_PHOSPHORUS_CHARGE_AND_ORDERS", [p, *adjacent])
    return {**row, "status": "SOURCE_ROLES_IDENTIFIED",
            "protected_leaving_spelling": leaving.upper() in _RETAINED_PHOSPHATE_OXYGENS,
            "roles": dict(carbon_linked_oxygen=bridge, linked_carbon=carbon, leaving_oxygen=leaving,
                          leaving_hydrogen=hydrogen, retained_oxygens=retained)}


def source_oxygen_phosphates(values, phosphorus_atoms):
    """Read each phosphorus from an assessed CIF component using only its primary identities.

    The supplied inventory must cover every phosphorus. A failure carries no assigned roles.
    Alternate identifiers are observations and never substitute for a primary bond endpoint.
    """
    names = values.get("_chem_comp_atom.atom_id", [])
    elements = values.get("_chem_comp_atom.type_symbol", [])
    declared = {name for name, element in zip(names, elements) if element.upper() == "P"}
    supplied = sorted(phosphorus_atoms)
    centers = sorted(declared | set(supplied))
    if not centers:
        return []

    def incomplete(issue, names):
        return [_review({"phosphorus": p}, issue, names, incomplete=True) for p in centers]

    bad_names = [n for n, count in Counter(names).items() if count != 1 or n in {"", ".", "?"}]
    if bad_names:
        return incomplete("AMBIGUOUS_PRIMARY_ATOM_IDS", bad_names)
    if supplied != sorted(declared):
        return incomplete("PHOSPHORUS_INVENTORY_DIFFERS", centers)
    try:
        atoms = atom_rows(values)
        first, second = (values["_chem_comp_bond.atom_id_"+i] for i in ("1", "2"))
        if any(len(v) != len(first) for k, v in values.items() if k.startswith("_chem_comp_bond.")):
            return incomplete("INCOMPLETE_BOND_TABLE", centers)
        ordered_edges = [tuple(sorted(edge)) for edge in zip(first, second)]
        pairs = Counter(ordered_edges)
        bad_edges = [edge for edge, count in pairs.items()
                     if count != 1 or edge[0] == edge[1] or not all(a in atoms for a in edge)]
        if bad_edges:
            return incomplete("AMBIGUOUS_BOND_ENDPOINTS", [a for edge in bad_edges for a in edge])
        graph = _graph(values)
        aromatic_edges = {edge for field in ("aromatic", "pdbx_aromatic_flag")
                          for edge, flag in zip(ordered_edges, values.get("_chem_comp_bond."+field, []))
                          if flag.upper() == "Y"}
    except (KeyError, ValueError, IndexError) as exc:
        return [{**row, "reason": str(exc)} for row in incomplete("INVALID_SOURCE_DECLARATIONS", centers)]
    return [_center(p, centers, atoms, graph, aromatic_edges) for p in centers]
