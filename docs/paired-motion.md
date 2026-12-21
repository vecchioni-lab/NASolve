# Inspect winding and bend in a refined backbone

When negative difference density follows several phosphates, check the main
map, the sugars and the opposite rail. A displaced double helix can give a
coherent signal. Partial occupancy, local disorder, a scale or B error and
model-biased phases can also leave residuals. The first question is whether
the current path still has support.

## Read a saved map

Install the `topology` extra for viewing. Pick one route and a fresh folder
outside the run.

```sh
nasolve refine-doctor RUN --from refine-001 --helix-check NEW_VIEW
nasolve refine-doctor --helix-files model.cif maps.mtz --helix-check NEW_VIEW
```

The first route checks the saved registry, model, parent, map and native
geometry record. Omit `--from` for current. The second accepts PDB or
mmCIF and MTZ with the same cell and space group. For explicit files the
operator must confirm the pairing of model and maps. Neither route starts
Phenix, uses the ordinary ranking or changes the selected checkpoint.

For an archive comparison you can also supply a deposited pair.

```sh
nasolve refine-doctor --helix-files 7U3Q.cif 7U3Q-sf.cif --helix-check NEW_VIEW
```

This inspection requires matching entry IDs and a single usable set of
`pdbx_FWT/PHWT` and `pdbx_DELFWT/DELPHWT` terms. It preserves the deposited
support of each map. Main coefficients may include extra terms. The output
reports both counts. Neither the original filling policy nor a work-only
subset can be inferred. This route cannot drive a trial.

To add this check to a **new** ordinary round, request
`nasolve autorefine RUN --helix-check NEW_VIEW`. Normal refinement and
selection still apply. Inspection uses the exact returned checkpoint, even
if unselected. If inspection fails after refinement, retry only the read
command printed in the terminal.

Open `NEW_VIEW/index.html` offline. Select a stretch, turn the view and
toggle contours. The profile and strand strips are clickable. A site link
ends in e.g. `#B:2`. Compare the incoming P and C4′. Check the displayed
translation before assigning a green lobe to a strand. Violet points include
P from other chains and translated copies within 13 Å. The image list gives
the operator followed by an integer cell shift. It omits the same chain in
the original ASU and is unavailable when the image enumeration exceeds its
display budget. No pairing is inferred. Save the folder locally with its
`sites.tsv` and `helix.json` (`nasolve.helix-check/1`). The report contains
unpublished coordinates and local density.

### Whole-model controls

Click a phosphate label or the selected phosphate to hide site labels
and gold locators in both views. **Labels** next to either PNG button
restores them. The selected site, measurements, contours and camera stay
in place. The setting follows links between matched treatments.

Choose **↓ PNG** on the whole model or the close-up to save the visible
canvas at its current pixel dimensions. Rotate, adjust the contours,
fade and brightness, or display crystal neighbours before saving. The
image includes the canvas background and any visible labels. Page controls and
tables remain in the report. The filename gives the first ten characters
of the model hash, the selected site and the view. Retain the report and
coefficient files alongside the image for the settings and provenance.

AutoRefine and Refine Doctor use the same offline overview above the
close-up whenever the display fits the limits below. Select a phosphate
in either panel. The map and symmetry radii move independently in 0.2×
steps through 2×, with symmetry initially off. One unit is the shortest
cell edge. Centre both spheres on the model's mean phosphate position or
the selected phosphate. The latter is useful at a sticky end. Zoom out to
see a wide sphere. Violet traces show other images clipped at P. Expand
the image list for the space group operations and integer translations.
The viewer connects consecutive sites only within a single image. Paired
rungs and end partners require a supplied, validated track.

Reduce **Atom brightness** to see through the model. **Density fade** dims
the overview farther from the model's nucleic acid atoms. Set it to zero
to check the entire sphere, especially near crystal neighbours. Neither
control changes the probes. Main and difference levels, opacity and atom
brightness follow both panels. The local fade remains independent.

The overview periodically samples both normalized maps in their actual
unit cell. The first choice uses steps no larger than 1.45 Å or half the
finer map's resolution, whichever is smaller. When this would exceed one
million nodes, the overview tries 1.6, 1.8 and 2.0 Å in order. Each wider
step must retain at least four samples per resolution element of the finer
map. The image list shows the actual spacing. The local view and phosphate
measurements still use the original maps. The viewer interpolates contour
crossings on the three grid axes. A separate 1.25 Å Cartesian grid of
distances to model atoms controls shading. The HTML embeds these display
arrays. The JSON and TSV measurements keep their original precision.
For large cells, wide models or extensive symmetry, the report can omit
this overview and keep the normal local controls. Limits include one
million map nodes, 3.5 million distance nodes and 16,000 model atoms.
If a contour would exceed two million dots, the viewer names the
omitted layer. Reduce the radius or raise its level to inspect it.
An absent neighbour at one radius is not evidence of an open interface.

The green dot on a residue number reports the strongest sampled +3σ or
higher difference signal 2–6 Å from P (`nearby_green`). It is filled if the
same point has main density ≥1σ. The dashed line and `green` field still
refer to a red P and require support from both maps. A weaker peak can
pass that test while the highest peak fails. Several sites can see the
same peak, including a peak belonging to a different strand.

Use the main and difference contour controls to inspect weaker or stronger
features, as in the density inspector. They change the mesh only. The
colour strips and warnings keep their original thresholds. Completed
paired trials add a second row in antiparallel order and show the actual
translation applied to the lower rail at the selected pair. A dash means
there is no phosphorus to sample. Pick the same site in the parent or a
different arm of the trial to keep the viewing direction, zoom and contour
settings. Each view centres on that model's phosphate. This is a comparison
in a shared register, without a new superposition. Standalone files have
no authenticated pairing table and show individual strands only.

### Reading a long bend

In a paired trial, compare `parent_turns` and `proposed_turns` in
`guide.json` with `turns` in each released model's `review.json`.
Pick a station on either strand in a released view to see both measures.
Each row names the axis and return residue. At each centre we measure the
angle between the slopes of two half-windows sharing that centre. We use
15 and 21 distinct pairs, once with C1′ midpoints and once with midpoints
of the two six-membered ring centres. We fit each Cartesian component to
station number, a constant and sine and cosine terms of period 10.5
stations to reduce the rotational ripple. This period is a convention for
measurement. It imposes no restraint on twist. Only declared repeats wrap,
using their cell translation. No window is reported without enough distinct
stations. An undefined direction gives a null angle.

Compare the same span and labels in all arms. A peak that persists across
windows and both markers is a place to check the two rails. The angle
alone gives neither the allowed bend nor its cause. In a low-resolution
42-station repeat the largest 21-pair ring turn was about 41° internally
and about 20° at the opening. Continuing without a shift also reopened a
terminal contact. Check the control, close neighbours and each released
contact before interpreting any improvement in working R. No turn selects
a model or changes the refinement restraints.

### Measurement

For Phenix MTZs, Gemmi transforms the saved unfilled `2FOFCWT_no_fill/PH2FOFCWT_no_fill` and
signed `FOFCWT/PHFOFCWT` coefficients on identical signed indices. Each grid
uses whole-cell centring and RMS normalization. The nominal sampling rate
is 12, falling back to 4 above 64 million grid points. Larger grids stop.
Cubic probes use unrounded maps. Contours are sections through 21³ Cartesian
samples around each of up to 256 lowest difference values at P, quantized to
0.01σ with spacing at most 1 Å and at most one third of d_min. All site
measurements stay in the table. A clipped mesh can end at a cube boundary.

For off-helix peaks, leave **Fade distant** off. Switch it on to keep
red and green lines strong near visible atoms. The segment midpoint uses
a smooth falloff from full strength at 1.5 Å to 15% at 3.5 Å, in 17 display
steps. **Density** adjusts opacity independently of the σ levels.
**Nucleotides** adds local heavy atoms. **Add symmetry atoms** toggles
violet crystal copies separately. Pick an atom to see its name and image.
The same-site links carry these settings across a completed comparison.

The optional `nucleotides` field includes whole residues with any occupied
heavy atom within 12 Å of the selected P, including 5′ ends without a P.
Each copy uses one space-group operation and one integer translation.
Alternate conformers and ambiguous residues are omitted. Local sticks
join atoms within one residue at 1.05–1.90 Å for display only. No extra
inter-residue bond, strand continuation or base pairing is inferred.
Excessive image searches or more than 10,000 copies leave the trace alone.

A stretch has at least two P values ≤−3σ within five consecutive listed
nucleotides. Missing P, strand breaks or O3′–P outside 1.25–2.10 Å interrupt
the trace. At a red P the strongest sampled difference ≥+3σ with main
density ≥1σ on a 1 Å Cartesian grid 2–6 Å away is shown if present.
Retain mixed sites (main ≥1σ on red P) and isolated warnings. This is a
screening convention with no calibrated error rate. The map membership of
ordinary inspections is unknown. Never choose a trial by a test statistic.

## Compare three starts

This experimental comparison needs `topology-fit`, NARestraints, Biopython
and a compatible Phenix installation. Use a parent made using physically
separated working reflections throughout. The operator must verify the
original flags and upstream history. No code here converts a conventional
mixed work/test run to an independent comparison.

```sh
nasolve refine-doctor --helix-files parent.pdb parent.mtz --helix-work data/work.mtz data/parent_f_model.mtz --helix-check NEW_VIEW
```

This also writes `NEW_VIEW/try.json` with the file digests. Save the
completed plan as a new file beside both working MTZs. Keep the input
digests unchanged. Set `work_only` to true only after confirming separation.
Fill `tracks` with one object per paired axis. A finite duplex might use

```json
[{"axis":"A:1..24","return":["B:24..1"],"tips":0,"repeat":[0,0,0]}]
```

Use actual chain names and inclusive residue numbers. Specify each whole
forward strand in written order and its antiparallel partners in order of
pairing. The return may cross physical strand boundaries. Split ranges at
each break. At a real opening in one strand, list the two ranges on either
side and leave the open bond absent in the model. All nucleotides occur
once. For a repeating track, `repeat` advances the axis by that integer
cell vector. The partner of each of the first `tips` positions is brought
back by **minus** that vector. Verify the physical mate from the drawing.
No nearest-image search can supply this declaration.

To test one local stretch, add an optional top-level field to the same
work-only plan, for example `"window": ["B:37", "B:6"]`. This reads forward
from B37 to B6 inclusive on the declared axis. On a 42-site repeat the
window contains B37–42 and B1–6 plus the twelve registered partners, with
the same translations as the full track. Enter both endpoints on one
forward rail. A window needs at least four paired stations and one fixed
flank at each end. Only a declared repeat may cross the end of the axis.
The window cannot insert a bond or change the physical nick.

The local guide tapers to zero with zero slope at the two flanking
stations. During geometry transfer both zero and moved trials keep every
outside atom fixed. The subsequent working-data cycles release all sites
in all three roles. Compare the endpoint against both controls on each
rail, including the symmetry contact and true covalent links at its edges.
The exact station order and mobile atoms are in `intent.json`. Omit
`window` for the full-track procedure. An older reader will refuse the
additional field.

```sh
nasolve refine-doctor --helix-files parent.pdb parent.mtz --helix-check NEW_TRIAL --try-helix data/try.json
```

This second command spends real CPU time. It accepts a single P1 heavy-atom
DNA PDB with separate physical chains, complete standard residues, unit
occupancy and one positive isotropic B. Each axis needs at least nine
stations. Watson–Crick contacts must already be within 2.2–4.0 Å. Refusals
include incomplete sites, anomalous spacing, open interfaces, wrong images,
unsupported LINK records and stereochemical inversions. A registered parent
must also have identical work observations and no inherited phases or
restraints. No automatic recut, pairing search or forced end closure occurs.

The working MTZ must contain only H,K,L,F,SIGF with 60–20,000 positive
unique measured rows. The native F-model export must have all zero flags,
the same signed indices, proportional observations and replayable scaled
amplitudes. Measured values, uncertainties and unfilled coefficient support
are checked against the parent map MTZ and again after release. Direct
calculation is bounded to 10,000 atoms and 24 million atom–row products.

The guide always requires the original amplitude replay. On a **released
writer only**, near cancellation of the atomic and mask contributions can
make the rounded amplitudes fail that point check. In that case the two
native records must give identical final amplitudes and phases. Each complex
residual must fit the propagated half-bin rounding bounds for its float32
amplitudes, phases in radians and scale products. Relative to summed observed
amplitude, the summed bound cannot exceed 10⁻⁵ and the summed absolute
amplitude discrepancy cannot exceed 10⁻⁶. Failure keeps the hold. Success
adds `factor_rounding` to that role's review with the count, maximum fraction
of the bound, relative discrepancy and printed working R. The reported
working R still uses the reconstructed factors. Inspect this warning even
when the two residuals agree. This check establishes numerical consistency
only. No forces or observed values change.

### What moves

TopoStitch unwraps the pair images and carries each pair rigidly. A cubic
spline links translations and local rotations over roughly four stations
per knot, with periodic continuation or stationary finite ends in the
guide. The guide minimizes a smooth working amplitude residual with
link-vector, length and displacement penalties. Direct IT92 changes are
added to the parent's complex model with mask and scales fixed. Every
fifth working row in resolution order is left out of the guide objective.
That slice was exposed to the parent and contributes to the final cycles.
It is a sensitivity check only. The guide uses no attractive force toward
individual map maxima.

1. Continue the unchanged parent.
2. Apply the same geometry transfer with zero displacement.
3. Transfer the calculated guide with the same geometry treatment.

Arms 2 and 3 use three staged positional restraints with the native
monomer and packing geometry, internal base distances and phosphate/sugar
handedness barriers. The guide alone never becomes a checkpoint. Reopen
the written starts and release all three with two equal XYZ cycles, 80
iterations per cycle, unit fixed weights and no outlier rejection.
Remove the positional restraints. Retain the declared internal pairing
and stacking restraints. Apply no pairing force across the external tips.
Finite endpoints can move during cleanup and release.

### Decision

Inspect `motion.json` (`nasolve.paired-comparison/1`) and the three linked
views. Check actual signed work R from the exported scaled factors, both
phosphate traces, joins, sugar and phosphate order, χ, ring-plane tilts,
crystal contacts and the native GEO. Terminal and internal distances are
screened at 2.4–3.5 Å. Distances alone do not establish hydrogen bonding.
Read the iteration stops in `guide.json` and `stages.json`. A cap is not
convergence. A stopped or partial comparison supplies no winner. Keep the
original if reductions depend on forcing a tip, a different register, loss
of main density, new packing conflicts or a small gain without corroboration.
Ordinary MR, workspace selection and campaign policy remain unchanged.

Evidence so far includes one private low-resolution P1 replay with a
successful paired move, an open start refused before native motion and a
further anchored bend that did not preserve every contact. In another
private comparison a twelve-station window spanned an open end and its
translated neighbour. Working R improved against both controls, but the
opposite rail lost density support and one end distance exceeded 3.50 Å.
The initial point check stopped at the unchanged release. The saved
writers passed the later complex rounding check with warnings. These are
method checks on exposed data. Healthy, displaced, heterogeneous and
independent-resolution controls remain open under B06.
