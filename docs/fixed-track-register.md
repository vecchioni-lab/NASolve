# Trace a different strand order over fixed duplexes

A duplex placement gives the two backbone tracks. A nick or sticky end can
distinguish which ordered strand occupies them. This read-only preview puts
each drawing address on a named physical residue, then follows every proposed
strand from 5′ to 3′. It reports which bases, joins and phosphate groups would
change. The input coordinates supply the distances.

To try this with downloaded files, [follow the 7U3O and 9ZYW
walkthrough](p1-register-walkthrough.md). It supplies both example
ledgers and a case where the proposed sites do not exist.

```bash
nasolve-register-preview triangle.cif slots.json order.fa --rod-shift 0 --centre-start 10
```

Add `--json` for all sites and joins. To trace a single reading, use `--rod-shift`. With ordered
rods `["B","D","F"]`, shift 1 puts target B on physical D, D on F and F on B.
Shift 2 uses the other cyclic assignment. Each position keeps its face and
slot. The centre start is the one-based drawing address of its new physical
5′ end. The other six target strands begin at their drawn 5′ ends.

To check a reversed cyclic order use, for example, `--rod-order D B F` in
place of `--rod-shift`. Specify the physical rod for each target in ledger
order. The preview labels all three reversed assignments explicitly and
measures their crossovers on the same physical sites. Each individual strand
still follows its directed track from 5′ to 3′.

## Compare all three assignments

Use this when a duplex placement looks plausible but the strand names, junctions
or nick are in doubt. Start with the [model-bound ledger](#prepare-a-model-bound-ledger)
for the actual coordinate file and the intended linear oligos. For a centre
starting at drawing base 10, run

```bash
nasolve-register-preview triangle.cif slots.json order.fa --centre-start 10 --cyclic --json --out comparison.json
```

Save the HTML view separately with the same model, chain assignments
and protected sites. Open it locally. The JSON file is the record a seed
can consume. `--out` requires a new file in an existing directory.
Without it, both formats still go to standard output.
Pick a nucleotide and switch assignments to follow the same physical
site. Each colour identifies one ordered strand. The amber line marks a
base change, the white circle marks a 5′ end and the amber outline marks
a site locked explicitly with `--protect`. A lock protects identity and
connectivity. It says nothing about a base needing local adjustment.
Choose one strand crossing at a junction to see both physical endpoints.
The upstream square turns cyan with a dashed border and the downstream
square turns yellow with a solid border. Select **From** or **To** to
bring that square into view on a narrow screen. A single selected base
also turns yellow. When both squares fit, they appear together.

For 899 there are **three crossover junctions**. At each one, two strands
cross between the same pair of arms in opposite directions. In inspection
model 004, the D–F junction stays in place at 120° and B–D stays at 240°.
In each proposal the other two junctions move along the arms. All three
remain part of the triangle. A site stays the same only if both physical
endpoints and the direction agree. The preview moves the proposed cuts
while keeping the sugar positions fixed.

The viewer groups crossings only when the drawing has one in each
direction for all three arm pairs. Otherwise it shows individual crossings.
For compatibility, the JSON fields `junctions.crossover_count`, `retained`,
`added` and `removed` count directed strand connections.
The page includes sequence and contact information.
Handle it as private experimental material where appropriate.

```bash
nasolve-register-preview triangle.cif slots.json order.fa --centre-start 10 --cyclic --html --out arms.html
```

The three angles describe **which physical track receives each strand**.
All atoms, occupancies and displacement tensors stay where they are. A
different face needs another placement. Here is the mapping for a ledger
with rods B, D and F, in that order.

| Target | 0° | 120° | 240° |
| --- | --- | --- | --- |
| B | B | D | F |
| D | D | F | B |
| F | F | B | D |

Read the parent first. The 0° reading uses the *requested* centre start,
which can already differ from the source. Check each candidate as follows.

1. **Account for the whole molecule.** The two rails move together as
   assignments. The slot, polarity and physical occurrence stay fixed.
   `arm_mapping` shows rail counts, paired lengths and return tracts.
   Missing slots and unused author residues appear together. The sum of
   positive per-rail deficits bounds how many sites must at least change
   rails before a length mismatch can be resolved. No periodic wrapping,
   borrowing, stretching or partial coordinate model is implicit.
2. **Trace the graph.** The complete preview includes the ordered bases,
   all directed joins, moved strand crossings, all seven ends and changes
   to incoming phosphate groups. Inspect `bridge_geometry` and `cut_geometry`
   for the actual O3′–P and P–O5′ lengths and included angle. A missing P
   gives a null angle. A short distance across an opening cannot establish
   an executed bond. Use [the native graph check](register-doctor.md)
   on a written model and its matching final restraints.
3. **Check both ends of each contact.** A two-base 5′ tip needs two inward
   pairs and a continuous opposing 3′ flank. Each candidate lists all
   complementary partners. The nearest proper external image minimizes
   the sum of squared distances for the named contacts of the whole pair
   of tips. Both O3′–O5′ openings use that image and its inverse.
   `RESEQUENCE_BEFORE_CONTACTS` withholds contacts for new bases. When both
   original physical tip frames match, `parent_apertures` preserves the
   original oxygen measurements in the requested direction. Ambiguous
   partners or images, unresolved widths and repeated symmetry copies
   need separate review.
4. **Keep distinct cuts.** Physical groups in `equivalence` use the bases,
   directed edges, partners within the duplex and end chemistry. The second
   grouping temporarily ignores only the centre opening. If only that
   grouping collapses, compare the individual cuts. Add repeated
   `--protect G:10` options for source drawing addresses that must retain
   their assignment, base, incoming group and both neighbours. Protected
   conflicts and unavailable readings stay visible outside both groups.

Exit 0 records a completed comparison (`nasolve.register-cyclic/1`), including
holds. Invalid or altered inputs return 2. The report has `selected: null`
and writes no coordinates or map. To build a reviewed alternative, use the
[checked seed command](#use-a-reviewed-comparison) with its explicit shift,
comparison file and centre start. Resequence before phasing. Recheck geometry, packing and
working density before comparing matched refinements with the original
Free flags. A fixed-site comparison cannot join disconnected MR fragments.

## Prepare a model-bound ledger

Supply one assembled model of the seven canonical DNA strands (DA, DC, DG,
DT), plus the seven independently ordered sequences in chain-labelled FASTA
or `CHAIN=SEQUENCE` format. Drawing strand labels are single characters.
Author chain IDs, residue numbers and insertion codes come from the model.
Create a JSON object with the following fields.

| Field | Meaning |
| --- | --- |
| `schema` | `nasolve.fixed-track-ledger/1` |
| `model_sha256` | SHA-256 of the exact PDB or mmCIF file |
| `rods`, `centre` | Three directed rod-strand labels in cyclic order and the closed drawing's centre-strand label |
| `source_centre_start` | One-based centre drawing position at the 5′ end in this model |
| `drawing_sequences` | All seven sequences in forward drawing order, indexed by drawing strand label |
| `five_prime` | Each strand's declared terminal group, `"OH"` or `"P"`, carried with that strand |
| `sites` | One row per drawing nucleotide, including sticky overhangs |

Example site row for drawing G10, on rod D's return face at slot 3, at author
residue J217 with a blank insertion code, is encoded as follows.

```json
{"drawing":["G",10], "track":["D","B",3], "model":["J",217,""]}
```

Reuse the `axis` and each site's `strand`, `position`, `side` and `slot` from
a reviewed `plan_duplexes` layout. Convert the plan to drawing numbering if it
was serialized after a centre-strand recut. Supply the author residue from
the separately registered coordinate model. The registered model supplies the experimental duplex identity. At a disordered site use the optional
`"altloc":"A"` (or the intended conformer). Supply `--model-number` for a
multi-model file. [Drawing and strand preparation](pre-mr-models.md).

The preview checks three one-to-one mappings (drawing position, fixed slot
and author residue), the written source sequence and 5′ phosphorus inventory,
and the ordered target sequence. The axis face A advances in slot number in
the 5′→3′ direction. The opposite face B decreases. A proposed transfer onto
a missing slot fails explicitly. A declared 5′ OH requires an occupied O5′
and no occupied phosphate group in the selected conformer. The report lists
occupied P, OP1, OP2 and terminal OP3, including legacy oxygen names.

## Read the results

Each retained, removed and added directed join records the actual upstream
O3′ to downstream O5′ distance and, where present in the input, the distance
to the existing downstream P. All distances use the supplied coordinates
and the declared occurrence. For a proposed new join into an old 5′ OH,
the measured O3′–P distance is `null`. The open centre seam separately reports
the last-to-first O3′–O5′ aperture in `centre_cut`.

| Synthetic six-base centre in ordered strand G | Original start 1 | Proposed start 3 on the same rods |
| --- | --- | --- |
| Physical 5′ residue | V100 | V102 |
| Directed join that opens | — | V101B → V102 |
| Directed join to rebuild | — | V105 → V100, 21.6 Å O3′–O5′ |
| Phosphate inventory change | — | Remove V102 P and restore V100 P |
| Base identities changed | 0 | 0 |

The `nasolve.fixed-track-preview/1` JSON includes all seven physical 5′ sites,
old and target bases on every site, the edge lists, the terminal P changes
and all three input hashes. `same_material_on_fixed_sites` means the base,
directed join and P inventory coincide everywhere even if the drawing labels
were permuted. The actual
crystal images and terminal pairing contacts still require their own check.
A new thread through the same duplex tracks can need new atom identities,
phosphate construction and geometry recovery before any diffraction trial.
[Phosphate density screen](nick-catcher.md) · [Crystal mate and end inspection](topostitch-periodic.md) · [Executable synthetic examples](../tests/test_fixed_track_register.py).

## Use a reviewed comparison

Run this step only after deciding which physical assignment to test.
Use the same model, ledger, ordered strands and centre start as in
[the three-way comparison](#compare-all-three-assignments). For example,
to evaluate the 120° option on a fresh copy of the inputs, run

```bash
nasolve-register-seed triangle.cif slots.json order.fa --centre-start 10 --rod-shift 1 --comparison comparison.json --out test-120
```

Choose 0, 1 or 2 explicitly. The file can be the full standalone JSON or
the campaign's `nasolve.premr-rank-cyclic/1` companion. Retain the original
file names and bytes when moving inputs. A screenshot, an HTML view and
an individual preview all omit information needed to check this choice.

The writer reconstructs **every** option from the inputs and compares the
whole table, including the unchosen alternatives and the recorded protected
sites. It refuses an unavailable assignment or a conflict before writing
the seed. Keep the trusted comparison and its checksum. Creating another
table without the protections or invoking the original command without
`--comparison` does not carry the earlier protections over.

A successful run adds `comparison-link.json` (`nasolve.fixed-track-seed-comparison/1`)
beside `seed.json` and the model (`seed.cif` for mmCIF input, `seed.pdb`
for PDB input). The link records the
comparison file, model, ordered strands, ledger, selected preview, protection
list and written outputs by digest. A campaign link also records the old
rank-review digest for provenance. Reopen that review in the campaign to
check the earlier search and its data.

**Remeasure the written seed.** Use the same choice and comparison file,
replacing `--out` with `--inspect`. This reads the original and written
atoms, verifies the complete link and rechecks each changed bridge.
It writes no files and starts no fit.

```bash
nasolve-register-seed triangle.cif slots.json order.fa --centre-start 10 --rod-shift 1 --comparison comparison.json --inspect test-120
```

Add `--json` for the full `nasolve.fixed-track-seed-inspection/1` report.
`junctions` gives the original and written distances, strand crossings,
changed attachments, separate centre opening and sticky contacts. Each
two-base contact candidate uses one mate for the entire tip in the same
40 Å search as campaign review. Inspect `interfaces.action` and the
unassessed ends. Exit 0 means the measurement completed. The overall
status stays `GEOMETRY_REVIEW_REQUIRED`. This reader uses only seeds
written with a comparison. Preserve older direct seeds and their own
receipts separately.

For 899-9N G19 both shifted seeds kept all 126 C1′ sites. Each changed
72 bases and rebuilt seven bridges. Each also gave C3′–O3′ at 4.262 Å
and O5′–C5′ at 3.672 Å on opposite sides of a seemingly ideal 1.613 Å
O3′–P bond. The jump from physical A7 to A9 occurs at E7→E8 for 120°
and C7→C8 for 240°. A separate packing audit counted 67 and 58 internal
interresidue contacts below 2.2 Å after excluding directly bonded
and two-bond neighbours. Hold both. A seed alone cannot enter
[centre recovery](centre-recut-recovery.md), which requires a qualified
construction with unchanged bases and arm assignment.

## Construct the coordinate seed

For a cyclic assignment, the optional writer builds one atom model ready for
geometry inspection. It takes the same three source files as the preview.
The output directory must be new.

```bash
nasolve-register-seed triangle.cif slots.json order.fa --rod-shift 0 --centre-start 10 --out seed-001
```

The input needs the complete heavy atoms of each canonical DNA sugar and
base, one occupied conformer per residue, and each modeled internal phosphate
enclosed by its four named oxygens. The source model supplies every atom
template used. The writer proves that every C1′ retains its exact source
Cartesian position and that each written strand follows the ordered sequence.

**Base identity.** Unchanged bases stay on their measured sugars. For a
substitution, the original residue at that *target drawing address* supplies
the new base. The C1′→N9 direction and N9→C4 direction define a purine frame.
Pyrimidines use C1′→N1 and N1→C2. A proper rigid rotation carries the complete
base from its measured frame onto the assigned host sugar.

**Phosphate and nick.** An open 5′ OH retains O5′. A declared terminal
phosphate carries the P and named nonbridging oxygens actually observed on
the same source strand. If its 5′ site changes, O5′, C5′ and C4′ set the new
frame of that group. This preserves partial terminal oxygen inventories,
including a source with P, OP1 and OP2.

For each changed internal join, the upstream O3′ and downstream O5′, P, OP1
and OP2 move together as a rigid group. The two anchor carbons stay fixed.

```mermaid
flowchart LR
  A["C3′ upstream"] --- B["O3′"]
  B --- C["P"]
  C --- D["O5′"]
  D --- E["C5′ downstream"]
  C --- F["OP1"]
  C --- G["OP2"]
  classDef moved fill:#d7efe6,stroke:#276750,color:#133c30
  class B,C,D,F,G moved
```

Every intact internal source join supplies a candidate. The O3′→O5′ axis
aligns exactly with the proposed opening. The remaining rotation best aligns
the two O→C attachment directions. The source and target oxygen midpoints
coincide. Source selection minimizes the sum of squared C–O length changes
(in Å) and squared unit-direction differences over the two attachments. Donor
addresses break equal-score ties. The receipt gives each source identity,
row-vector rotation and translation, oxygen movement and both **written**
C–O bond lengths. Large carbon–oxygen distortions flag a seam that still needs
local geometry accommodation even when the phosphorus cage itself is sound.

The writer uses a fresh uniform isotropic B of 40 Å² and occupancy 1. The
output contains the seven DNA strands, each numbered from 1 in new 5′ order.
The `nasolve.fixed-track-seed/1` receipt lists omitted non-nucleotide residues
and hydrogens, the native source IDs including insertion codes, each target
sequence, all directed written O3′–P distances and any sugar-hand issues.
Coordinates use the input's format (`seed.pdb` or `seed.cif`). The reader
rechecks the cell, fractional frame, exact C1′ values, inventories and named
oxygen order after writing. The packet closes with `seed.json` and the model's
SHA-256. Review each attachment, sugar and crystal contact before diffraction
refinement. [Coordinate regressions](../tests/test_fixed_track_seed.py).
