# Repair the cut before the training fit

A change in register can leave an apparently intact phosphate midway between
two distant sugars. Check C3′–O3′ and O5′–C5′ as well as O3′–P. This stage
takes one already chosen cut and rebuilds those attachments before the first
reciprocal-space cycle. It uses **no reflections, map, neighbouring crystal
copy or external sticky-end pair**. A written model still needs a packing and
density review in the original crystal.

## What goes in

The training caller supplies one complete canonical DNA PDB and the interior
Watson–Crick pairs in its written numbering. Each pair lists the long rail
first. There are seven strands, numbered from 1 on each, with explicit TER
records, 5′ hydroxyls and one conformer. All internal phosphates must be
present. Only unpaired 5′ prefixes are supported. The drawing must define
both directed passages at each of three junctions. Keep the unrepaired PDB
and the drawing. A missing link, a different nick or a contact in another
crystal image needs a separate treatment.

## What moves

1. Inspect each backbone step, including the attachments to the sugars.
   Replace displaced bridging oxygens in their own sugar frames using an
   intact step from this molecule. Share residue translations along intact
   stretches and between paired bases to bring the two oxygen anchors
   within reach. Transport P, OP1 and OP2 in the directed oxygen frame.
2. Isolate the molecule in a temporary P1 box. Use native Phenix monomer,
   link and nonbonded geometry with explicit NARestraints hydrogen-bond
   distances, angles and parallelities for the drawn pairs, and parallelity
   across consecutive bases on the same rod. Stacking can include the
   terminal bases. No term pairs them to another end. Inspect the actual
   bond, angle, torsion and added restraint inventories before movement.
3. Allow every atom to move in three bounded minimizations. Weaken springs
   to the original sugar and glycosidic frames in successive stages. Protect
   the three sugar stereocentres and the ordered tetrahedron of four oxygens
   enclosing each phosphorus. Check the corrected plane gradients and
   rebuild the native restraints from the rounded coordinates.
4. Restore the original cell. Only the XYZ columns change. Labels,
   occupancies, displacement parameters and strand boundaries are preserved.

## Read the result

`receipt.json` records the treatment, timings, status and relative file
references with SHA-256 digests. `intent.json` identifies the source cut,
paired positions, actual reattachments, crossovers and force terms.
`native.json` compares the **preclosed seed** and the rounded return.
Inspect its geometry, covalent outliers, stage limits and C1′ movements.
The preclosure itself can move sugars significantly, especially where the
chosen register wraps. Check those positions against the untouched cut.
Look at `receipt.json` → `review` even when covalent geometry looks good.
It names drawn hydrogen-bond distances beyond four supplied widths and
counts contacts shorter than 2.2 Å between nonadjacent residues, including
partners on different chains. These checks cover this molecule only.
An explicitly restrained pair can still be severely compressed.

`GEOMETRY_WRITTEN` means the geometry handoff produced `repaired.pdb`.
An iteration limit is recorded even when the geometry passes. Remaining
strain, base orientation, stacking, crystal contacts, fit and register are
open questions. A hold or timeout leaves the diagnostics in the attempt
directory and supplies no model for automatic continuation. Use a fresh
directory for any new attempt.

The internal entry point is `nasolve.training_geometry.repair`. The caller
passes a model path, a list of pairs such as `(("B", 4), ("A", 7))`, a fresh
directory, an optional Phenix installation root and a positive native timeout
in seconds. The topology fitting dependencies and a compatible Phenix Python
are required. Existing refinement and placement workflows are unchanged.
