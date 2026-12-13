# Inspect a crossover and its sticky neighbours

Follow a proposed strand from its upstream O3′ to its downstream phosphorus. A
different register can put familiar base letters on another duplex and connect
two different physical residues, even when every sugar C1′ sits in its original
position. The junction report identifies both atoms’ original author residues
and the strands they would occupy after rethreading.

## Read the physical route

For each crossover, `upstream` and `downstream` give the target drawing and
linear addresses, the physical rod, face and slot, and the original author
model, chain, residue number, insertion code, base and chosen conformer.
`old_upstream_successor` and `old_downstream_predecessor` show which
neighbours occupied those two backbone connections. `upstream_paired_site`
and `downstream_paired_site` describe the opposite rail at each slot when
the registered drawing supplies one. Each paired site shows its old and
proposed labels.

A crossover is retained when the same ordered pair of physical residues lies
on the upstream and downstream sides of a source crossover. The source
strand order defines that edge. Its measured O3′–P and O3′–O5′ distances
show how the atoms actually sit. A missing P leaves the O3′–P measurement
empty. The separate `centre_opening` joins the last and first drawing
addresses for inspection only. Its 5′ group can be OH or a true terminal
phosphate.

| Question | Where to look in the result |
| --- | --- |
| Which physical junctions change? | `crossovers`, `removed_physical_crossovers` and `summary` |
| Which phosphate terminates each strand? | `seed.terminal_inventory` includes the actual P, OP1, OP2 and OP3 present at each 5′ end |
| What happened to the sugar attachments? | `written_geometry` on each junction and `seed.new_bridges` give the written C3′–O3′ and C5′–O5′ lengths |
| Which sticky tips approach in the crystal? | `sticky_ends.topostitch.periodic_screening` gives candidate ends, full forward and reciprocal image operators, and competing assignments |
| Do both bases make their expected contacts? | `sticky_ends.topostitch.contact_assessment.candidates` gives the named bonds, angles and plane observations for both paired positions |
| Is the duplex immediately inside the overhang intact? | `sticky_ends.intraduplex_pairs` measures the terminal and next inward pair on the written atoms |

## Locate the neighbouring tip

The registered slots give a 5′ two-base tip when the first two nucleotides
have no opposite site and the next two have antiparallel partners. All four
positions must occupy consecutive slots on the same directed face. The same slots
on the opposite face identify both paired bases. If the opposite backbone has a
nick or switches strands between those slots, their duplex frame remains
measurable. `assignment_evidence` reports the two original author sites and
whether that step is consecutive on the target backbone. Each end is checked
separately, allowing different arm lengths. The declared centre strand supplies the separate nick. A short strand, missing inward pair or unresolved polarity
appears under `unassessed_ends`.

TopoStitch searches all full two-base reverse complements inside the
specified radius from the terminal duplex-frame centre. It applies one
space-group operation and integer lattice translation to the entire partner.
For each candidate it measures base 1 against partner base 2, then base 2
against partner base 1 using the same image. Each end retains its single,
multiple or absent candidates. A candidate with a long donor–acceptor
distance remains visible. `status` describes measurement availability,
and `complete_end_coverage` describes the scope of the search.

The mmCIF seed stays authoritative. A temporary PDB carries the same named
atoms, elements, charges, serials, occupancy and isotropic displacement
parameters into TopoStitch. The report gives actual Cartesian and unit-cell
rounding deltas. It repeats the image search with the original unit cell and
end frames and measures the same named contacts on the original coordinates.
`observed` is the TopoStitch measurement on the carrier and
`authoritative_observed` is the corresponding measurement on the seed.
An unsupported fractional frame, unrepresentable field or radius boundary
that changes the candidate set leaves periodic contacts unassessed. The
measured directed junctions remain available.

## Use an existing register

```python
from pathlib import Path

from nasolve.fixed_track_junctions import inspect_register_junctions
from nasolve.fixed_track_register import preview_register

model = Path("triangle.cif")
register = preview_register(model, Path("slots.json"), Path("order.fa"),
                            centre_start=10, rod_shift=0)
trace = inspect_register_junctions(model, register)
written = inspect_register_junctions(model, register, Path("seed-001"),
                                     sticky_radius=20.0)
```

The preview must come from the supplied source model. To measure a written
seed, supply the directory created by the matching register-seed command.
The reader checks source checksums, sequence, author-to-target mapping, C1′
positions and the exact coordinate member in the seed receipt. The
`nasolve.fixed-track-junctions/1` result can be saved as JSON. All operations
are read-only on the source, preview and seed. The measurements can guide
inspection and subsequent geometry recovery. Refinement scores, steric
validation, density evidence and a decision between alternative end
assignments require their own analyses.

[Prepare the register and seed](fixed-track-register.md) · [Periodic-image method](topostitch-periodic.md) · [Synthetic junction regressions](../tests/test_fixed_track_junctions.py)
