# Follow a phosphate difference peak through alternative strand orders

Use `nasolve-nick-register` when molecular replacement places the duplexes of
a seven-strand DNA triangle and you want to know which strand puts a 5′ end
at a particular phosphate. Each proposal uses the same crystal frame, map
and physical sugar sites.

[Try both public examples](p1-register-walkthrough.md) to see an internal
P become a terminal P and inspect the lowest reading on a quiet map.

```bash
nasolve-nick-register triangle.cif signed.mtz slots.json \
  --amplitude FOFCWT --phase PHFOFCWT \
  --hypothesis 1 order-start-1.fa --hypothesis 10 order-start-10.fa \
  --include-reversed --out nick-review
```

Open `nick-review/index.html` locally. Choose **Lowest at P** to jump to
the lowest signed density at a mapped, occupied phosphorus, even when
no point reaches the contour. **Input P by signed density** lists the
mapped conformers in the original scan's rank order. The gold dot marks
the selected P. Red rings still require the negative contour. Changing
assignments keeps the same rank selected when it is available.

Read the value at the atom separately from the lowest grid sample
within 1.5 Å and the highest sample 2–5 Å away. A concentrated trough
may lie off the atom. Rank one is relative to this input map, and a
phosphorylated 5′ end still contains P. Confirm the ordered strand and
both flanks before proposing a cut. This display does not add flags
or change the suggested trial. Older saved pages retain their original
controls. Generate a new packet in a fresh directory to use this view.

The inputs are the exact coordinate
model and signed MTZ coefficients, its [registered drawing-slot
ledger](fixed-track-register.md#prepare-a-model-bound-ledger), and the seven
ordered strands for each proposed centre start. Each `--hypothesis` gives the
one-based centre **drawing position** at the physical 5′ end in that order.
For an all-OH design with a reviewed NAPrep duplex layout and known author-chain assignment,
[prepare the model-bound ledger](fixed-track-ledger.md). Supply one model number for an ensemble and a dataset ID for ambiguous MTZ
labels. The [map scanner](nick-catcher.md) accepts PDB and coordinate mmCIF.
The comparison requires canonical DNA in all seven registered strands.
For an asymmetric unit containing only part of the triangle, first supply
the assembled occurrences in the map frame and verify the register against
those author residues.

| Readout | Question it answers |
| --- | --- |
| Phosphate rank, signed height, positive lobe and model-wide distribution | Is the negative signal localized, displaced or widespread? |
| Physical source residue → target drawing and linear address | Does that site become a 5′ OH, retain a terminal phosphate or sit inside a strand? |
| Added and removed directed joins, O3′–P and O3′–O5′ distances | Which bonds must be opened or rebuilt on the fixed duplexes? |
| Crossovers, sticky-end approaches and crystal images | Are plausible partners nearby in the actual cell? |
| Signed map at the fixed flanks and centre of each opening | Does the residual reach an unphosphorylated end or another proposed cut? |
| Written seed, carbon–oxygen attachment strain and sugar checks | What chemistry still needs recovery before refinement? |

The program scans the supplied map once using a whole-cell standard
deviation. For every ordered target it tests all three cyclic physical rod
assignments. `--include-reversed` adds the three other permutations as
coordinate previews. Each rod keeps its face, slot and 5′→3′ polarity.
The terminal groups come from the model-bound ledger and the observed atom
inventory. The threshold (default −3σ) selects sites to follow through every
feasible assignment. The full scan contains all measured sites.

Use `--p-sampling fourier` when a phosphorus lies near the chosen contour.
The viewer then follows the flags from a direct Fourier sum at the occupied P
coordinate and shows the fourfold-grid value beside it. All opening-density
measurements, including the downstream P control in an opening plot, use the
periodic trilinear grid. This keeps those probes on the same map-sampling
convention across every proposed cut.

Every cyclic preview that supports construction gets an explicit,
[resequenced B40/Q1 seed](fixed-track-register.md#construct-the-coordinate-seed)
with the per-atom source records and all C1′ positions fixed. Review the
written bonds, end chemistry, sticky neighbours and local geometry. A single
negative P can land at a 5′ OH in several distinct, fully resequenced models.
The comparison reports each assignment and its unresolved geometry. Gaps,
ambiguous partners and peaks near a displaced phosphate remain visible.

## Compare density at one physical site

Every new packet includes [a local density view](a2t7-centre-register.md).
Open `density.html` from the strand page. Start with the lowest signed P,
even on a quiet map. Select a proposed centre start to follow the same
position across assignments. The page draws up to nine source landmarks
from the lowest P, distinct cyclic centre starts and two other low sites.
The table retains every occupied P and its separate grid minimum.

With just the original files, the viewer shows one measured map. When you
have a completed refinement, supply its target-numbered model and its own
MTZ together. The first two values after `--refined` identify the order
by its position among the `--hypothesis` arguments, starting at 1, and
the shift, 0 for unchanged, 1 for 120° or 2 for 240°. The command reads
existing files. It launches no refinement and changes no repair decision.

```bash
nasolve-nick-register model.cif maps.mtz slots.json \
  --amplitude DELFWT --phase PHDELWT --main FWT PHWT \
  --hypothesis 1 order.fa --p-sampling fourier \
  --refined 1 0 control.cif control.mtz \
  --refined 1 1 shifted.cif shifted.mtz \
  --refined-main 2FOFCWT_no_fill PH2FOFCWT_no_fill \
  --out compared
```

Use `--refined-difference AMP PHI` to change the default return labels
`FOFCWT PHFOFCWT`. Omit both main-map options for a signed-only view.
The source `--dataset-id` applies to both source pairs. All returns
share one set of column names. Supply one DNA model per file
in the written seed numbering, with the same heavy atoms, no alternates,
the same unit cell and space-group operators, and C1′ RMS at most 3 Å
from that seed without a superposition. This scope catches other images
and most sibling mix-ups. Byte-identical reuse of an MTZ is refused.
File checks cannot establish the refinement history. Verify the model,
coefficient labels, working and test rows from the refinement record.

Each panel keeps the original P as its origin. The contours use 33 samples
per axis within 7.35 Å, trilinear interpolation on the fourfold map grid
and each map's own whole-cell σ. Optional main density is drawn at +1σ.
The P label follows the actual atom. Its readout can use a direct Fourier
sum. The comparison table reports each P's displacement from its source
position, rank, B and occupancy. An absent or ambiguous P has no local scene.
The wire drawing uses
ASU atoms and approximate display bonds. Check actual joins in the final
restraint table. No local reading by itself establishes strand identity.

## Read or move the packet

`packet.json` (schema `nasolve.nick-register/1`) indexes the exact local
sources, signed scan, every candidate and offline viewer by relative path.
The optional `density_review` member points to `density-review.json`
(`nasolve.nick-density-review/1`), its local `density.html` and the copied
model/map pairs. Older packets remain readable without this member.
The member list gives file sizes and SHA-256 digests. Copy the whole folder
to reopen elsewhere. `--json` prints this index. A candidate's
`fixed_site_chemistry_sha256` identifies its assigned bases, phosphate
inventory and directed edges on the same source residues. Two identical
assignments by this measure can have different drawing labels.

The packet also includes `repair-decision.json`. Its trial list ranks the
chemically distinct assignments and identifies each flagged P that could
become a permitted 5′ end. The viewer can switch directly to the proposed
assignment. [Interpret or update the strand assessment](register-doctor.md).

The [junction readback](fixed-track-junctions.md) measures crossovers and
sticky neighbours. Every opening-density sample uses the **fixed input**
oxygen and C1′ flanks, including those at a proposed 5′ OH. Both oxygen
ends and the midpoint are sampled. The downstream P is sampled only when
the selected input conformer contains that atom. Midpoint and lateral
samples are ordinary map coordinates. The ±2 Å lateral axis is perpendicular
to the O3′–O5′ chord along the projected sum of both oxygen-to-C1′ flank
vectors. Either flank alone can define the axis when the sum is degenerate.
Undefined controls are reported explicitly. The mapped original centre cut
stays available beside the proposed cut. Sticky candidates use the measured
forward and reciprocal crystal operations. The viewer counts named sticky openings
and the directed O3′→O5′ locations they occupy in this fixed Cartesian frame.
Rows join the first group in source order for which both oxygen positions agree
with every member to 0.000001 Å. This allowance accommodates numerical image
transforms and is 1,000 times finer than three-decimal PDB coordinates. Each
named row retains its author sites, crystal operation and own density probes.
Reverse directions and distinct lattice positions can therefore be followed
separately. The additive `sticky_locations.opening_indices` groups refer to
zero-based rows of `sticky_openings`. Coincidence describes positions in the
displayed model and does not determine chemical identity.

Each cyclic seed has status `SEED_FOR_GEOMETRY_REVIEW`. A valid preview with
unsupported coordinate chemistry records `SEED_UNAVAILABLE` while the remaining
previews continue. A permutation that cannot map all fixed slots records
`INAPPLICABLE_TRACKS`. Reversed orders record `PREVIEW_ONLY_REVERSED`.
The map's observed amplitudes, weighting and phases are those supplied by
the caller. Refinement and comparison using the original Free-R flags
belong to a subsequent matched experiment.

Supply a new output directory for each comparison. The producer streams
local copies of explicit inputs, stages the complete result on the same
filesystem, and publishes it with a directory rename. On macOS and Linux
a per-destination kernel lock protects concurrent requests. Its small hidden
lock file may stay beside the output after a run. An interrupted, unpublished
attempt can be retried at the same destination. A published packet remains
immutable. [Controlled workflow tests](../tests/test_nick_register.py).
