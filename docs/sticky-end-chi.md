# Check the face of a sticky-end base

After [TopoStitch contact inspection](topostitch.md), look at both sugars,
their connecting strands and the atoms that approach one another across the
crystal interface. An adenine facing the wrong oxygen can already be **anti**.
In that case, inspect the sugar and relative base placement before changing χ.

`nasolve-topostitch-chi` is a local, opt-in review using the topology extra
(Gemmi and NumPy). It accepts a PDB or mmCIF asymmetric unit and a register
you supply. It never chooses a mate, changes the input or advances a run.

In the [899-8N hand reconstruction](drawing-to-coot.md#distinguish-the-hand-edit-from-the-half-turn)
the tighter return puts all five A/F contacts in range. The two remaining
A1 sugar–base angle outliers require a separate `cif-doctor residue-geometry`
check against its own final GEO. The χ reader checks local contacts and
the orientation of each base. It cannot clear those valence angles.

## One explicit edge

The following example assumes paired sites A1 with B2 and A2 with B1.
Use the physical author numbers, map column names and right-hand image from
your inspection. The operator acts on **every** atom of B.

```sh
nasolve-topostitch-chi model.cif \
  --edge A:1,2 B:2,1 'x+1,y,z' \
  --mtz maps.mtz --main 2FOFCWT_no_fill PH2FOFCWT_no_fill \
  --difference FOFCWT PHFOFCWT --out chi-01
```

Repeat `--edge` for independent interfaces. For an operation beginning with
a minus sign, write e.g. `'op=-x,-y,z'`. Use `--dataset-id` to disambiguate
repeated labels. Use the same parent model's map coefficients. Matching
cell, setting and column types alone cannot establish map ancestry or
whether the coefficients include test reflections.

Alternatively supply the periodic contact report for those model bytes
instead of explicit edges. This geometry-only invocation produces no model.

```sh
nasolve-topostitch-chi model.pdb --contacts contacts.json --out chi-02
```

The report supplies only the paired addresses and image. All geometry is
measured anew. Split competing assignments into separate explicit reviews.
Append `--probe B:2` to the first example for a deliberate half-turn comparison,
including at an already anti site. With any probe specified the run is
read-only with respect to coordinates. Parallel pairs stay excluded.

## Which drawn pairs are worth trying?

For each explicit `--edge` the terminal shows repair advice for canonical
pairs on antiparallel strands. Use it only if your Birch or TopoStitch
drawing specifies those partners. For example, if B1 pairs with C2 and B2
with C1 in this crystal image, run

```sh
nasolve-topostitch-chi model.pdb \
  --edge B:1,2 C:2,1 'x-y-1,x-1,z-1/6' --out chi-drawn
```

The operator is specific to the placement. You supply the assignment.
The command reads no drawing file. Add the map arguments above when
available. Repeat `--edge` only for disjoint tracks.

For the original readout, add `--drawn-edge off` once to the command.

```sh
nasolve-topostitch-chi model.pdb \
  --edge B:1,2 C:2,1 'x-y-1,x-1,z-1/6' --drawn-edge off --out chi-plain
```

`--edge` (also `-edge`) names the sites and image. `--drawn-edge on` or
`off` controls advice for **all** those edges in this command. The default
is on. The older `--drawn-edge LEFT RIGHT OP` spelling still supplies an
edge. Neither form changes the saved evidence or hides warnings. With
`--contacts`, the partners may be incidental neighbours. This route gives
no drawing advice and refuses an explicit request to turn it on.

* **Through 5.5 Å**, keep the pair for a repair trial by distance. Use the
  longest of the two A·T or three G·C donor–acceptor distances. Check
  clashes, χ, competing faces and density even for short distances.
* **Beyond 5.5 Å**, look for a sound pair immediately beside it along the
  same antiparallel tracks, under the same operator. The command names
  neighbours with clear anti bases and no source alerts apart from missing
  maps. This includes the stricter 2.4–3.6 Å χ screen. Where maps are
  supplied, a sampled atom at or below −3σ in the difference map also
  removes that neighbour from the supporting evidence. A proposed repair
  cannot support the next proposal.
* **If neither neighbour qualifies**, inspect the wider helix, including
  across any nick. A matching register farther along the helix may still
  justify a separate trial. Do not force a remote crystal copy across the
  cell because the sequence fits.

The advice is printed only. Both settings give the same `review.json`,
probe and coordinate-preview checks. A visibly
misplaced base can merit a trial even if the current model gives no
convincing contact. Examine both χ angles before suggesting a turn. A
poorly aligned anti/anti pair can require motion of the sugars and bases
together. The [paired construction](topostitch-paired-inputs.md) and
[planned regularization and release](campaign-model-roadmap.md#automatic-mr-recovery-across-a-campaign)
are separate steps. The command never runs refinement or joins two strands.

## Read the decision

Open `review.json` in the new private directory. Keep the folder private as
it includes the exact input files and checksums. Each edge records the
operator and both directed tracks. Each pair records measurements, input
alerts, any comparison and reasons for withholding a coordinate preview.
A successful command means the review ran to completion. All outcomes
require inspection.

* Supply at least two consecutive pairs on terminal stretches. Residue
  order within each physical chain and O3′–P and P–O5′ distances of
  1.2–2.1 Å establish direction. The two orders in the supplied pairing
  determine parallel versus antiparallel. A single distance or a projected
  ring normal cannot establish strand polarity. The caller owns the register,
  termini and full ASU. Circular, truncated or ambiguous inputs require
  separate verification. Use complete canonical DNA heavy atoms on the tips,
  unit occupancy and a single conformation.
* The [IUPAC χ convention](https://iupac.qmul.ac.uk/misc/pnuc2.html)
  uses O4′–C1′–N9–C4 for purines and O4′–C1′–N1–C2 for pyrimidines.
  Anti centres on 180° and syn on 0°. Sites within 10° of either ±90°
  boundary require inspection. The angle alone cannot establish an edge.
  For [possible A·T Hoogsteen contacts](https://academic.oup.com/nar/article/43/7/3420/2414725)
  check syn A, N7···N3 and N6···O4 together. A 2.4–3.6 Å interval at
  both contacts puts the preview on hold. Protonation and hydrogen
  directions remain unresolved.
* For a clearly syn site in a declared antiparallel A·T or G·C pair,
  rotate the entire named base by 180° around C1′–N, leaving both sugars,
  other coordinates, occupancies and ADPs fixed. Compare one pair at
  a time, including both bases if both were syn. Anti/anti input, parallel
  tracks and noncanonical pairs receive measurements only.
* Sample the parent main and signed difference maps at each movable atom
  and each of the five sugar-ring atoms. The two fourfold FFT grids use
  their own full-cell mean and standard deviation and cubic interpolation.
  Local signed extrema use 0.5 Å steps within 2 Å of each sampled atom.
  A sugar neighbourhood reaching ±3σ, new base mean below 1σ in the main
  map, or a new atom at or below −3σ in the difference map blocks output.
  At an old site vacated by at least 1 Å from all new mobile atoms, also
  hold for a positive residual of at least 3σ or a loss over 0.5σ from a
  main-map value of at least 1σ at the same named atom. Nearby ring atoms
  can trade positions in a half-turn. An atom average counts overlapping
  density repeatedly. A nearby peak cannot identify a sugar flip.
* To write an `ANTI_PREVIEW_REVIEW` mmCIF the pair must now be clearly
  anti/anti. The Watson–Crick distances must lie within 2.4–3.6 Å with a
  smaller sum of squared deviations from 2.9 Å. Each listed competing
  distance must exceed 3 Å, the ring tilt must be at most 25°, and the
  moving base must have no heavy contact below 2.2 Å with its sugar or
  neighbours, including symmetry copies. The local list excludes the
  rotation axis and within-base contacts and may show both directions.
  Each file is a separate full-ASU hypothesis. Do not combine previews.

These conservative screens are heuristic. The same parent phases support
both samples, with no omit calculation, model update, fit or independent
validation. The grid spacing is a sampling interval. Resolution, map bias
and prior observation exposure limit interpretation. Check signed and main
density, stacking, alternate sugar poses, hydrogen clashes and full geometry
before considering any subsequent refinement. The review carries no
adoption or deposition authority.
