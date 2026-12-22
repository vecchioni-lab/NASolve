# Changelog

All notable user-visible, compatibility, schema, and reproducibility changes
to NASolve are recorded here.

The format follows Keep a Changelog. Early entries were reconstructed from the
repository history.

## [Unreleased]

### Documentation

- Open the saved-map guide from the density viewer image at the top of the README.

### From placement to refinement

- Start a new ordinary run with `nasolve campaign auto ROOT --preset FILE`.
  Freeze a full-auto recipe, verify the plan and run eligible datasets.
  Keep the current workspace and use `campaign run` for later stages.
- On `check`, remember a first automatic discovery only when no settings
  are present. Explicit paths and existing preferences remain unchanged.
  An unavailable first cache emits a warning without hiding a detected
  installation. An unsuccessful explicit `configure` still reports failure.

- Add `nasolve solve 899 --through fit` for the calibrated G1 register,
  `--auto` for up to three reach-ranked registers and `--check`
  to verify a saved directory. The original drawing and amplitudes are
  sufficient. Five fixed-weight cycles report working agreement and
  identify the closest nonadjacent clash. New `nasolve.899-training/1` and `nasolve.training-geometry/1`
  receipts keep trial models separate from the ordinary run registry.
  See [899 training](docs/899-training.md) and
  [the attachment and phosphate checks](docs/training-geometry.md).
- Add `nasolve refine status` and `nasolve refine continue` as short forms
  of checkpoint listing and single-round AutoRefine. Keep explicit paths,
  bookmarks and safeguards. `nasolve sticky end check` inspects one
  specified edge. `nasolve sticky end force` reports a proposal from saved
  end evidence without moving any atoms.
- Respect a global `--phenix-root` before `premr run` and
  `premr whole --regularize`. A path after the action still takes precedence.
- Use indexed Cartesian plane reads on the verified Phenix 2.2.1-6174
  binary pair for direct calculations. The native log names the reader.
  Other installations retain normal iteration. Set
  `NASOLVE_PLANE_READS=original` for a direct comparison. Archived workers
  retain their original code and native settings.

### Junction paths

- Add `--step-axis` to `premr trace --topology explore` to move one
  drawing duplex at both junctions. Repeat for a second moving duplex.
  The neighbouring views, saved report and SVG identify the axes.
  Without this option all three still move and prior reports replay.

- Add `--project-reach` to `premr trace --topology explore` to predict
  opposite C1′ spans from the placed phosphorus markers on straight guides.
  Each displayed step includes the returning image, marker fit error,
  widest adjacent P spacing and longer distances across missing markers.
  Reuse the same options for verification. The list, existing reports and
  all choices of model are unchanged.

- Inspect a three-duplex placement with `nasolve premr trace --topology explore`.
  Compare direct and later returns with screws and translations, check both
  directions at each junction and move all three guides by one paired step.
  Save or verify a new `nasolve.premr-junction-paths/1` report and offline
  viewer. Add `--all-paths` to rotate every assignment in a bounded report
  and see the largest gap over the whole backbone. The ordinary closed
  trace, compact viewer, cut writer and saved scores are unchanged.

### PreMR copy checks

- Explain a repeated one-body Phaser result on run and verification when
  the PDB records +TNCS, matching transforms and repeated complete chain
  inventories. Keep the original review status and suggest a separate
  control if the crystal contents support one copy.

### Paired backbone motion

- Flag a post-release amplitude discrepancy for inspection when independently
  printed phases and amplitudes agree and all complex residuals fit a bounded
  single-precision rounding check. Starting guides retain the point check.
- Allow a site-to-site window on one explicitly paired track, including a
  translated sticky end in P1. Hold the flanks during the paired guide and
  geometry transfer, then release all sites in the matched comparisons.

- Save the displayed whole model or density close-up as a PNG from the
  offline helix viewer. Each image retains the camera and visible layers.
  Click a phosphate label to clear site labels and gold locators in both
  views. Choose **Labels** to bring them back without moving the camera.

- Keep whole-cell views available for more low-resolution maps. When
  the standard display exceeds one million nodes, try wider steps up
  to 2 Å within the same budget. Local probes and saved values are unchanged.

- Add a whole-model density view above the local phosphate panel in
  AutoRefine and Refine Doctor helix reports. Dim atoms, fade distant
  contours and vary map and crystal-image radii independently in 0.2×
  steps. Large cases keep the local view. No fitting or selection change.

- Inspect signed residuals at full strength or fade them away from
  visible atoms. The helix viewer now offers local nucleotides, separately
  labelled crystal copies and density opacity. Up to 256 P sites carry
  contours. These controls leave the original measurements unchanged.

- Add adjustable map contours and links to the same site across a
  completed paired trial. Verified tracks show both strands in register,
  with the return image and a labelled break at each change of strand.
- Show nearby positive difference density for each phosphate, independently
  of negative density at the atom. Report local changes of direction over
  15 and 21 pairs in the paired trial and each released model.
- Add `--helix-check` to AutoRefine and Refine Doctor for an offline
  phosphate trace, local contours, strand plots and inspectable values.
  Refine Doctor also accepts explicit files, reads matching deposited
  coordinate and reflection CIFs for inspection, and can run a separate,
  [work-only P1 comparison](docs/paired-motion.md) with unchanged,
  zero-transfer and moved starts. This opt-in test leaves the checkpoint
  registry, MR scores and automatic refinement choices unchanged.

### Birch teaching sources

- Check phosphate placement inside the four oxygens on each directed
  step before accepting a whole teaching template. Regenerate version 1
  draft source audits with the original notes to get the version 2 checks.
  Completed bend receipts remain available for replay.
- [Audit measured donors](docs/birch-source-audit.md) before listing or
  borrowing them. An optional local review follows every declared parent,
  supports original-only and family exclusions and preserves the selected
  ancestry in the bend receipt. Existing unaudited searches are unchanged.
- New drawing campaigns may limit donor advice to named, audited originals.
  Version 2 plans keep the exclusions through relocation, pause and resume.
  Existing version 1 plans continue to use their original donor settings.

### Molecular replacement · 17 cases, 20 December 2026

We checked whether the proposed strands occupy the intended positions
(the **register**), then examined the connections and ends separately.
The panel includes manual repairs and retrospective comparisons. The
counts describe these experiments. They cannot estimate the success
rate of an unattended run. A supported register still needs a chemistry
check before deposition. Paired residuals below are Rwork / Rfree.

| Outcome | Cases |
| --- | --- |
| **8 supported registers** | 10HD, 3T18, 5LNA, 7SPL, 9Q5J, 5VY7 and two lab cases |
| **3 partial placements** | 3T15, 2T8 and 8EPF |
| **3 unresolved choices** | 2T13 and two lab cases |
| **1 failed placement** | 5VY6 |
| **Control** | 899-9N development data |
| **Stress test** | 9MTD |

**What helped recover the register**

- **10HD.** Among 322,896 assignments, the recovered cut ranked 65,285th
  by correlation and third by predicted sugar span. We revisited it after
  seeing the reference. It matched 39/41 positions in the original and
  41/41 in the re-refined reference. After ten matched cycles, the fit
  was 0.151 / 0.189 against 0.156 / 0.186 for the reference.
- **3T18.** The 3T17 guide recovered 18/18 positions before end repair.
  All five end distances reached their targets under restraint. After
  release, 18/18 positions and 2/5 end distances held at 6.31 Å
  resolution. The fit was 0.1215 / 0.1238.
- **5LNA.** After the first automatic placement failed, both rescued
  starts matched 17/17 positions. Using all original measurements, the
  bent start gave 0.2776 / 0.3164 and the straight start 0.3619 / 0.4053.
  The straight start was closer to the reference core.
- **7SPL.** A short span identified the left-handed crossing where
  diffraction alone tied the two directions. A shifted placement gave
  Rwork 0.2961 after five cycles.
- **9Q5J.** Broader sampling recovered 12/12 positions on both strands.
  A corrected bridge with the published sequence gave 0.2925 / 0.2849.
  The sequence discrepancy remains open.
- **5VY7.** A fresh L-DNA duplex in the opposite orientation recovered
  19/19 positions on both strands and five end contacts without end
  restraints. Rwork reached 0.2537 after backbone repair. The proposed
  crossover bonds remain uncertain.

**What remains in review**

- **3T15.** The central positions agreed at 15/15 when scored as pairs
  and 10/15 when both strands had to agree independently. The screw
  advances a unit cell in three steps. Closing a triangle would be wrong.
- **2T8 and 8EPF.** On 2T8, the fourth candidate offered a different
  axis and matched 12/12 crossing sugars. That test ended at docking.
  On the 8EPF double crossover, all 24 sugars matched their assigned
  positions at 0.90 Å RMS, yet the best five-cycle fit had Rwork 0.489.
- **2T13 and two lab cases.** The paper and deposit disagree on the
  2T13 sequence. The correlation and shortest-span choices matched 6/12
  and 3/12 crossing sugars respectively. In the lab cases, position and
  diffraction favoured different candidates.

**What the failures and controls exposed**

- **5VY6.** No completed trial recovered both crossings. The best fit to
  working data left gaps of 34.23 and 28.25 Å. A control produced two
  plausible 1.61 Å bonds in the wrong placement.
- **899-9N.** Only 12 of 18 assignments had matched short refinements.
  The one with the lowest Rwork on common observations ranked 3rd by
  sugar span and 13th by initial correlation. The six unrefined alternatives
  could change that result.
- **9MTD.** On this nonplanar tile, remapping recovered all 14 physical
  positions, but the nominated B connection was wrong. A retained
  alternative matched 47 sugars at 0.624 Å RMS. A terminal phosphate
  can explain the same peak as a proposed bridge.

### Software changes

- [Limit working correlations to the first registers by reach](docs/duplex-register.md#limit-diffraction-calculations)
  with `premr trace --score-work --reach-first N`. All available cuts stay
  visible. Planned deferrals are recorded separately from failed measurements.
- [Compare repair costs](docs/duplex-register.md#compare-repair-budgets)
  and try `premr shortlist --score-version coverage-0.1.0` on saved scores.
  The viewer separates competing chemical labels from a single label
  and shows placed and predicted sugar spans. The full screen and
  default repair order are unchanged.
- The [documentation map](docs/README.md#find-a-command-offline) now
  lists `nasolve guide --route trace` and distinguishes the 899, DOHU
  and P1 exercises. The [milestone ledger](docs/topostitch-roadmap.md)
  records the teaching checks and the remaining work on automatic repair.

- Review the two passages at a crossing together, including the placed
  O5′–C5′ bonds, the closest facing oxygens and other leaders under
  resolution-band omission. These checks leave the repair order unchanged.
- Scored [duplex cuts](docs/duplex-register.md#which-trial-should-i-repair-first)
  now include an offline rotating overlay, an editable SVG and a versioned
  shortlist. Compare predicted C1′ spans with the existing six-shell
  correlation. Distinct sequence assignments remain visible even when the
  same six connections and intervening rails coincide. Reorder new score
  folders with `nasolve premr shortlist`. Older traces remain readable and
  need a fresh destination for the additional measurements. No trial is adopted.

- [Place junctions on three duplexes](docs/duplex-register.md) with
  `nasolve premr trace`. Compare whole-arm assignments and one-base
  shifts, inspect placed phosphorus in the difference map when available,
  and use `--cuts` to write nine resequenced trials per minimum. Optional
  `--score-work` suggests a repair order from the working amplitudes
  with the original test reflections excluded. The new
  `nasolve.premr-junction-trace/1` and `nasolve.premr-cut/1` files
  record unselected trials for repair. Existing runs are unchanged.

- [Trace 899-9N and 899-8N](examples/899/README.md) from one drawing and
  two flagged amplitude tables in the source examples. Both physical
  orders are explicit hypotheses. The walkthrough distinguishes the
  six crossovers from a numbering gap. No solved coordinates, saved
  runs or personal settings are included in the new example.

- [Compare strained crystal junctions](docs/cif-doctor.md#regularize-junction-angles)
  with `nasolve refine-doctor RUN --from ID --regularize-junctions NEW_REVIEW`.
  Two five-cycle fits retain the declared image restraints and current
  selection. The new local `junctions-review.json` compares written angles,
  neighbours and matched Rwork. `autorefine --long-junction-fit` runs one
  side with an explicit parent receipt. Existing defaults and checkpoint
  formats are unchanged.

- [Fit registered crystal junctions](docs/cif-doctor.md#fit-a-verified-cut)
  with `nasolve autorefine --from PARENT --junctions FILE --native-receipt RECEIPT`.
  A complete Birch junction review, a receiving slice handoff or an intact
  Pine preview can supply the declared group. NASolve checks the original
  crystal images and uses the existing Phenix bond, angle and torsion forces.
  Ordinary runs, stored checkpoints and explicit registration options are unchanged.

- [`nasolve-topostitch-chi --edge`](docs/sticky-end-chi.md#which-drawn-pairs-are-worth-trying)
  now prints repair advice for intended partners through 5.5 Å and for
  longer distances beside a sound pair in the same crystal image.
  Add `--drawn-edge off` to hide those suggestions across all explicit
  edges. `-edge` and `--drawn-edge LEFT RIGHT OP` also accept site
  assignments. Stored observations, source warnings, half-turn safeguards
  and the `--contacts` readout are unchanged.

- [Rotate a saved assignment](docs/fixed-track-ledger.md#rotate-a-saved-assignment)
  with `nasolve-register-construct --current --rotate 120` or `240`.
  The original explicit inputs and construction format remain available.
  Find the two kinds of context with `nasolve guide rotate` and `nasolve guide workspace`.
- [Phaser searches](docs/campaign-execution.md#phaser-time-limits) warn
  on standard error at one and ten minutes and stop by twenty minutes.
  Shorter drawing timeouts still apply. AutoMR records `MR_TIMED_OUT`.
  Campaigns retain interrupted attempts for explicit review and retry.
- [Register refinement inspection](docs/centre-recut-diffraction.md#when-scaling-needs-review)
  reports suspect scale or amplitude counts. The local JSON also carries
  the scale check and any periodic trial counts. A flagged fit now holds
  that review. Phenix defaults and Free R assignments stay unchanged.
- Try four Phenix cycles on [one unchanged rank with close crystal
  neighbours](docs/centre-recut-diffraction.md#try-a-close-crystal-contact-on-one-rank)
  using `nasolve-register-refine run --try-periodic-clashes`. The trial
  preserves the starting and final contact lists. Standard admission and
  final inspection remain strict. Reopen these trials with this build.
- [Prepared-source review](docs/prepared-source-review.md#run-and-reopen-a-coordinate-refinement)
  now checks each ANISOU tensor and accepts equivalent B rounding from the
  same tensor. Changed tensors fail even when the printed B stays fixed.
  Earlier attempts stay immutable.

- [Choose an installed workflow](docs/README.md#find-a-command-offline)
  from the material in hand. The [quick start](README.md#start-with-what-you-have)
  separates drawing searches, campaign pauses and final file checks and
  explains how to update the examples and keep an earlier donor opt-out.

- Keep [Refine Doctor inspection](README.md#inspect-the-prepared-model-in-coot) working alongside the
  offline density viewer. The `i` choice uses the same Coot defaults as
  the printed `show` command and leaves checkpoint selection to the user.

- [Pause full auto for a drawing review](docs/register-doctor.md#review-a-paused-campaign).
  `nasolve guide --route full-auto` leads through planning, placement and
  status, including the three required processing files. With a matching
  seven-chain order, Register Doctor can review
  the recorded placement, compare cuts and try one explicit centre join
  outside the campaign. The campaign stays paused for inspection.
- [Check an unchanged DNA rank locally](docs/centre-recut-diffraction.md#review-the-local-files)
  with `--local-review`. The optional `nasolve.register-local-review/1`
  report covers the final bond table, ends, coordinate formats, measured
  intensities and original flags. New native records bind the reflection
  CIF when present. Older unbound exports need independent provenance.
- Separate captured `Phaser/launcher.log` from the native `PHASER.log`.
  Preserve verified older receipts with both spellings for one file.
  Report selected model scores, placement failures, frame mismatches,
  unresolved tips and provisional inspection needs at the relevant stage.
  Clarify campaign frame paths and Birch design versus template lookup.
- Preserve personal donor opt-outs across configuration saves and outer
  workflow pauses when reopening placements. Flag possible same-crystal
  donors across screw-axis changes. Keep Phenix recovery workers on their
  native compiled libraries when launched from an installed environment.

- [Inspect a written prepared-source refinement](docs/prepared-source-review.md#inspect-the-written-pairs)
  with `--pair-geometry`. The table gives both sites, the second site's image
  and deviations from pair targets. Add `json` for plane measurements and
  coverage. Existing inspections and saved records stay unchanged.

- [Measure a distance or angle](docs/dohu-walkthrough.md#compare-the-same-sites)
  in both displayed models. The offline checkpoint page also lists
  final within-residue targets from CIF Doctor. Pick atoms by label
  or click in 3D, centre them and reopen a link to those picks.
  Generate a new HTML file to use the controls. Existing runs and
  saved pages need no migration.

- [Follow the published DOHU example](docs/dohu-walkthrough.md) with
  `nasolve guide --route dohu`. For a usable refinement, add
  `--checkpoint ID --site A:12 B:4 --density-html pair.html` to
  `nasolve show RUN` to compare selected atoms with the parent on the
  child's saved maps. The private offline page can select the lowest
  signed sample at a refined atom. Creation needs the topology extra
  and Phenix. Existing Coot commands and run formats are unchanged.

- [Prepare one repeat from a verified three-arm search](docs/pre-mr-models.md#prepare-one-repeat-from-a-saved-search)
  with `nasolve premr prepare-repeat`. The new unplaced packet keeps
  the ordered target, original work selection and working MTZ. Check the
  original flags and signed rows with `--observed-mtz`. The installed
  campaign guide now stages the arms before asking which search to run.
  Existing batch files and command defaults remain compatible.

- Save [fixed-site comparisons](docs/fixed-track-register.md#compare-all-three-assignments)
  and [Birch arm charts](docs/pre-mr-models.md#compare-a-donor-and-recipient)
  directly with `--out`. The campaign prints a command for each available
  page. Existing files and the default terminal outputs are preserved.
  Repeat preparation and verification display both the assumed ASU and
  full design sizes.
- Find [installed command examples](docs/README.md#find-a-command-offline)
  by task with `nasolve guide` or save a searchable offline page. The
  command catalogue adds routes, display titles and labels for optional
  actions such as switching off private donors. Follow one rank from
  inspection to handoff and one reviewed drawing through construction.
  Existing entries stay addressable by key. The runtime check identifies
  new drawing builds as a use of Coot.
- Follow a [written repeat](docs/pre-mr-models.md#follow-the-strands-across-three-crystal-images)
  from its numbered search to an explicit image, an unedited review and a
  map-free strand check. Drawing campaigns now surface the conditional
  repeat and a zero-search rank review. The [standalone bond check](docs/register-doctor.md#check-what-refinement-actually-bonded)
  prints a decision when saving JSON. CIF Doctor shows dictionary and
  link verdicts separately. The scientific checks, saved run formats,
  machine outputs and exit codes are unchanged.

- [Screen starting O3′–P gaps](docs/pre-mr-models.md#which-gaps-are-worth-trying)
  with `premr review-repeat` or `premr templates --compare-arms`. The
  default is 6.5 Å with caution above 4 Å. Use `--stitch-max` to change
  the starting maximum or preview it in the repeat viewer. The version-1
  reports gain distance classifications. Older repeat reviews still
  recheck without that flag. Native fitting and AutoRefine are unchanged.

- The optional [`review-repeat --repair-radius`](docs/pre-mr-models.md#could-a-local-repair-reach-with-the-bases-held)
  shows which backbone gaps cannot close with C1′ held, both with a
  movement limit on P and with a new phosphate. The viewer previews
  other allowances. The same option reproduces the additional
  `fixed_C1` measurements on replay. Find the creation and replay
  commands under **PreMR repeat reach** in the offline guide. Default
  reports are unchanged.
- [`nasolve premr review-repeat`](docs/pre-mr-models.md#review-a-placed-repeat-after-editing)
  replays a numbered placement and its exact physical expansion. Inspect
  coordinate-only edits in the same frame, including junctions, the actual
  centre opening, local DNA geometry and short contacts. The offline viewer
  and `nasolve.pre-mr-repeat-review/1` are optional. Earlier packets,
  saved comparisons and expansion files require no migration.
- Both repeat viewers now explain how to install the SciPy dependency.
  The search guide checks the NAPrep triangle option in the actual installation.

- The [drawing walkthrough](docs/drawing-to-coot.md#check-the-triangle-exporter)
  now checks for NAPrep’s `pairs --triangle` option and identifies a
  tested revision. Two builds labelled 0.3.0 differ in this capability.

- `nasolve premr compare-repeats` opens two matched one-arm searches
  side by side. Review every written rank and tied threefold assignment,
  isolate either backbone crossing at a junction and distinguish short
  contacts at overhangs from those between paired sites. Vary a hypothetical
  displacement limit to see whether the flanking sugars could reach across
  a gap. The local JSON and HTML outputs support read-only replay with
  `--check`.

- Carry curvature from a measured Birch duplex onto a sequence-matched
  stretch of a drawing arm with `nasolve premr borrow-bend`. Keep the
  recipient bases, ends and scattering inventory. Inspect a distorted
  model locally even when an internal O3′–P distance blocks search.
  `premr prepare --asu-repeat` accepts a checked complete `--bent-body`
  in search format 6. Older packets retain their existing formats.

- Compare two Birch designs with `nasolve premr templates COLLECTION
  --compare-arms DONOR RECIPIENT` in text, JSON or offline HTML. The v4
  shortlist also prints arm sizes and indexed angle windows. A yellow
  marker above each relevant arm identifies the designed centre end. Completed
  drawing campaigns now include arm comparisons in local donor advice.
  Existing private donor keys, the privacy switch and search order stay
  unchanged. Re-contribute a checked card to add its arm measurements.
  [Guide](docs/pre-mr-models.md#compare-a-donor-and-recipient)

- Generate an offline local density comparison with `nasolve-nick-register`.
  Track the lowest occupied P and alternative centre starts, then use
  `--refined` to compare written models in their own maps. The optional
  `density_review` link preserves the original packet and decision format.

- Record the [a2T7 centre-strand result](docs/a2t7-centre-register.md)
  for 7U3O. Follow the same physical phosphorus across three strand
  assignments and distinguish the exposed comparison from the planned
  independent orientation test.

- Clarify how to activate the [standalone commands](README.md#install)
  and [check donor privacy across a resume](docs/pre-mr-models.md#consider-a-reviewed-model-from-another-crystal).
  The roadmap now links to the correct donor graph section. The periodic
  guide identifies private review folders separately from public links.

- Reproduce [strand and phosphate inspection on 7U3O and 9ZYW](docs/p1-register-walkthrough.md)
  with public coordinates and map coefficients. The example includes
  a checked refusal on unequal arms and reopening after relocation.

- Find the [lowest signed density at a phosphorus](docs/nick-register.md)
  in the register viewer even if no sites cross the contour. Follow an
  atom by rank and compare it with the nearby grid minimum. The scan
  threshold, flags and strand recommendations are unchanged.

- The [strand viewer](docs/fixed-track-register.md#compare-all-three-assignments)
  groups the two strand crossings at each junction and shows which
  junction sites move. Select one strand crossing
  to see the two endpoints in bright cyan and yellow. **From** and **To**
  bring each square into view. The nick viewer and seed inspection also
  count individual strand crossings. Explicit site locks apply only
  to the requested assignment. Reopen
  a checked seed with `nasolve-register-seed --inspect` to measure the
  written attachments, centre opening and crystal contacts without a fit.

- Carry a [saved comparison](docs/fixed-track-register.md#use-a-reviewed-comparison)
  into `nasolve-register-seed --comparison`. It checks all three options
  and the protected sites before writing a chosen seed. The extra link
  records the choice without changing the original seed format.

- Compare all three [cyclic strand assignments](docs/fixed-track-register.md#compare-all-three-assignments)
  on a fixed DNA triangle with `nasolve-register-preview --cyclic`.
  Use `--html` to inspect both rails, junctions, sticky partners
  and the physical centre cut. `campaign premr --review-ranks` adds this
  comparison for complete unchanged assignments, preserving the existing
  rank review and its action.

- Generate a [searchable offline command guide](docs/README.md#find-a-command-offline)
  from the same argument lists tested against the CLI. The page displays
  example commands and the steps for reopening a result without running jobs.

- Distinguish [checkpoint link review](docs/cif-doctor-completion-queue.md#pipeline-position)
  from the [written DNA backbone check](docs/drawing-to-coot.md#carry-a-complete-rank-into-refinement).
  Record where the matched centre-cut comparison applies pair omissions and
  how to reopen the terminal measurements.

- Explain whether the signed working rows match when a previous PreMR
  packet lacks the original Free R selection. Keep such runs in review.

- Show the applied bend, as-written crossover distances and eligible
  adjacent-register commands when inspecting a bent PreMR pose. The pose
  file and search policy are unchanged.
- Compile centre-recut forces from a verified physical layout and its
  original order, with the same physical pair addresses on both writers.
- Link the installed tools to their laboratory uses and test the command
  examples against the entry points and parsers in this checkout.
  Document the handoff into PostMR and the native bond review outcomes.

- Accept a checked seven-strand physical duplex layout and its centre
  alongside NAPrep rows in PreMR batches. Retain the physical strand
  order through campaign preparation, whole-model fallback and rank review.

- Add [sticky-end χ review](docs/sticky-end-chi.md) for assigned
  crystal mates. Compare syn-to-anti base turns against the original
  sugar, contacts and maps. Parallel pairs remain unchanged and every
  coordinate preview stays separate for inspection.

- Distinguish a tentative duplex placement from assembled strands in
  the drawing guide. Add a two-window bend example, recut and density
  controls, and the matched 8N end check. Keep the native handoff rules.

- Open the cell and symmetry mates alongside the main X-ray map in
  `nasolve show`. Both display radii follow the narrowest cell width up to
  60 Å. Keep Coot's map colours and handle its boolean label check.
- Document the Birch v4 arm chart and machine-readable comparisons on
  local design and crystal cards. Existing template rankings are unchanged.

- Keep the editable Willow/Pine repair figure in sync with the roadmap
  through the existing `--write` and `--check` commands. SVG generation
  needs only Python. Optional PNG previews use `rsvg-convert`.

- Document how to compare a Birch donor's symmetry, helical strand lengths,
  crossover positions and measured bend before transferring its shape.

- Add a personal switch for campaign neighbour discovery.
  `nasolve configure private-donors off` pauses local donor lookup and
  contribution across campaigns. Existing configurations default to on.

- List verified numerical checkpoints as provisional private templates after
  an ordinary campaign, with recipient target comparisons in JSON. The local
  `--no-private-donors` choice persists across resumes.

- Verify standalone runners against their exact embedded source inventories
  so a build with more than 512 package files can still run after relocation.

- Carry explicit physical arm bends from `premr prepare --parts --bent-body`
  through a numbered Phaser search and its crossover measurements. The
  opt-in packet retains each original source arm and replays the submitted
  shape and drawing register after relocation.

- Drawing campaigns now check local, reviewed models from neighbouring crystals
  after their first search pass. They report compatible donors, required
  rethreading and previous trials. The persistent `--no-private-donors`
  switch disables contribution and lookup.

- Keep `nasolve campaign premr --json` machine-readable during a fresh
  connected-model build. Restraint writer messages go to standard error.

- Add `nasolve premr bend-body` and `inspect-bend-body` for a single physical
  duplex from a verified parts library. Each arm keeps its own drawn register,
  strand breaks and end groups, including arms of different lengths.

- Drawing-batch preparation now records whether one verified duplex recreates
  the complete three-arm design. Eligible rows give the whole and repeat
  lengths, the three centre-end occurrences and standalone preparation
  commands for a separately supported one-repeat ASU hypothesis.

- Add `nasolve premr run --fixed-space-group` to search only the verified
  work MTZ's setting. The numbered request retains the fixed group, and the
  reader checks actual Phaser search tables and written ranks before handoff.

- `nasolve campaign premr collection.json --out RUN` prepares the declared
  drawing experiments and runs their ordinary work-only searches. With
  `--build-whole-on-fallback`, a failed duplex placement can trigger one
  connected model built from that crystal's verified parts and physical
  strand order. The workflow retains each numbered attempt and resumes
  from its staged directory after rechecking its queued Coot parts and the
  recorded owner of any interrupted geometry calculation.

- `nasolve-register-doctor path-recover` tests the local sugar and phosphate
  attachments of a terminal-transfer seed with stock Phenix monomer geometry.
  The receipt retains sequence conflicts, distant contacts, held coordinates
  and the actual graph recognized after reopening each written model.

- The strand assessment now proposes directed transfers of a terminal block
  when two physical strand lengths disagree with the drawing. It measures
  alternative crystal images and every drawn pair, and records each base or
  terminal phosphate that needs attention before a new bond can be built.
  `nasolve-register-doctor path-seed` writes a rethreaded coordinate trial
  with per-site provenance and measures both sugar attachments at each new join.
  `verify-bonds` checks which directed joins the native geometry table actually
  contains, including junctions that cross coordinate-file segment boundaries.

- `nasolve campaign premr` now runs and resumes explicit drawing-based
  searches on each crystal's original working amplitudes. It records every
  written Phaser rank and its directed crossover measurements, supports
  verified reuse of an equivalent numbered search, and can test one
  predeclared connected model after a placement or crossover failure.
  Add `--review-ranks` to check written strand paths and both bases of each
  supported sticky end against a single proper crystal image. Version 2 also
  measures nucleotide heavy-atom contacts on the written rank and its crystal
  images, preserving author atom names and omitted residues. Reviews support
  raw collection manifests and relocated workflow directories. Each review
  travels with its numbered search and leaves rank selection to the scientist.

- Allow `nasolve-register-refine prepare-rank` to receive an unchanged accepted
  PostMR triangle, retain the ordinary preparation, compile stacking within
  the drawn duplexes and evaluate four cycles on its original intensities.
  The optional `inspect --ends-from` measures registered two-base termini in
  their proper crystal images before and after refinement.

- Add `nasolve-register-refine` to generate the drawn DNA force policy in both
  strand numberings and compare a written centre recut with its connected
  parent through four native cycles on original merged intensities and flags.
- Add `nasolve premr whole` to construct an unplaced canonical DNA triangle
  from ordered strands and a NAPrep drawing, NASolve layout or verified Coot
  duplex library. It reports ambiguous cuts and physical geometry holds.
  `nasolve premr verify-whole` rechecks the written model and its provenance.

- Add `nasolve-register-doctor` to check a placed DNA triangle against its
  NAPrep drawing or NASolve layout and ordered strands. Nick/register
  packets now carry a reversible trial decision and an offline viewer
  link to the proposed cut. An exact geometry return advances its own trial.

- Add `nasolve-register-plan` to compare ordered strands and directed
  crossovers on fixed duplexes before molecular replacement. It retains
  distinct physical cuts and reports candidate whole-body symmetry operations
  when a lattice frame is supplied.

- Add `nasolve-register-recover` for geometry-only Phenix recovery of a single
  centre recut from the standard constructor, with complete native graph and
  force checks, fixed C1′ sites and a reimported coordinate writer.

- Prepare independent Phaser packets for multiple named crystals with
  `nasolve premr batch-prepare`. Each row uses its own drawing, ordered DNA
  strands, original measured amplitudes and Free R flags.

- Show how many directed sticky-end locations the named openings occupy in
  the fixed model frame, retaining every pair of author sites and crystal image.

- Add `nasolve-register-construct` to build a resequenced coordinate seed
  from an assembled DNA triangle, a NAPrep drawing or NASolve duplex layout,
  and ordered oligos. It checks source chain assignments and both centre cuts.

- The offline density viewer can colour atoms and bonds by strand and label
  the 5′ and 3′ ends at their supplied atoms during rotation. Each model state
  can identify its own termini when comparing alternative nicks.

- Add optional direct Fourier sampling at occupied P atoms to
  `nasolve-nick-catcher` and `nasolve-nick-register`. Choosing
  `--p-sampling fourier` reports the grid and direct readings together and
  carries the selected ranks and contour flags into the register viewer.

- Add `nasolve-register-ledger` to bind a reviewed NAPrep duplex layout
  and the explicit seven-strand author-chain assignment to its coordinate model.

- Add `nasolve-nick-register` to compare signed phosphate density, ordered
  centre cuts and duplex assignments in one portable local packet. It records
  the chemistry at each flagged physical P, the changed crossovers, symmetry
  neighbours and coordinate seed for every feasible cyclic assignment, with
  an offline viewer and explicit reasons for incomplete candidates.

- Add `nasolve-register-seed` for explicitly registered canonical DNA. It
  resequences each fixed sugar and transports complete source phosphate
  bridges onto changed cyclic joins. Each true 5′ end retains its declared
  group and measured terminal oxygen inventory. The seed carries uniform
  B40/Q1 and a report of its atom sources, written joins and attachment strain.

- Add `nasolve-register-preview` to trace another ordered centre cut and
  cyclic duplex assignment over an explicit model-bound DNA design ledger.
  The read-only table and JSON identify the physical 5′ ends, changed bases
  and phosphate groups, and measure added and removed directed joins. The optional
  explicit rod order also screens the three reversed cyclic assignments.

- Add `nasolve-nick-catcher` for read-only PDB/mmCIF and signed MTZ inspection.
  It ranks occupied nucleotide phosphorus sites, records oxygen and sugar
  samples, locates neighbouring signed peaks and lists unphosphorylated or
  zero-occupancy sites. Model-wide P quantiles and the fraction crossing the
  contour put each ranked site in context. The JSON report binds both input hashes and the map
  normalization. Synthetic controls cover absent, displaced and intact groups.

- Record the private 899-8N donor-shape reconstructions, matched Phenix XYZ children, directional scattering controls, four forced Phaser settings and the locally paired A/F graft that retained F-side strain. Keep the native and fixed-coordinate results, map provenance and remaining interface costs distinct.

- Record W545's private density-informed complete-atom construction and one
  matched installed XYZ refinement, including partial phosphate-shift survival,
  cleared sugar strain, small mixed R changes and two fixed-density comparisons.
  Preserve remaining packing/network limits and no-adoption status. This is
  scientific evidence and documentation, not a new runtime or density optimizer.

- Record W544's private density-path, phase-omission and phosphorus-only
  scattering controls, independent arithmetic and three source-bound 3D views.
  Preserve the ambiguous first interval and conditional F3 direction; queue one
  separate complete-atom hypothesis with full chemistry/refinement gates.
  No runtime, schema, molecular model or new Rfree changes in this diagnostic.

- Reserve the full test suite for final main-integration candidates, with stable
  work normally batched about weekly. Keep focused interface checks during
  development and retain installed CLI/documentation gates before main.
  This changes collaboration policy only, not runtime or scientific behavior.

- Add a numbered prepared-source REVIEW refinement after a selected zero-cycle
  Phenix preflight. A fresh local v15 admission must match the original
  force policy before one fixed-weight XYZ cycle. Bind the native writer's PDB
  and the exact measured/exported reflection assignments. Retain successful
  and refused attempts for offline inspection after relocation. Existing
  prepared sources, preflights and ordinary checkpoint readers retain their formats.

- Record W543's installed prepared-source refinement and relocated written
  REVIEW child, independent geometry readback and source/child saved-ML density
  comparison. Update the current queue and editable pipeline caption while
  preserving unresolved interfaces, test-inclusive map provenance and the
  separate software and scientific acceptance gates. Scientific payloads remain private.

- Extend the main-merge gate to synchronized README/GitHub entry points,
  documentation and maintained walkthrough reports. Require affected installed
  command, returning-user, link, rendering and viewer checks with exact revision
  evidence, while preserving immutable historical reports. Record the gate in
  agent instructions and the PR checklist; no runtime or schema change.

- Queue report-style CLI walkthroughs beyond the README, beginning with a
  manageable deposited model and its matching dataset. Record 3T16/7R96 as
  candidates, their existing evidence limits and the fresh installed replay
  required before a teaching example is presented as supported. Planning only;
  no new scientific run, runtime or schema change.

- Record the qualified unified main release and W542 fixed-model conditioning
  result. Work-only observation normalization reproduces the prior unsaturated
  scale solution; a separately frozen plain Fo−Fc map has explicit Coot loading
  and test-exclusion provenance. Update the current queue and editable pipeline
  figure. This is documentation and private scientific evidence only: product
  runtime, schemas, worker policies and model coordinates are unchanged.

- Add the opt-in prepared-source review CLI for a complete placed canonical DNA
  model. It freezes the measured original observations and Free R assignments,
  ordered PHIL and reviewed image pairs, reopens the bundle after relocation
  and verifies the native O3′–P graph with a zero-cycle Phenix preflight.
  Existing checkpoint types and worker payloads retain their existing readers.

- Add an explicit counted coordinate-refinement protocol for complete packed
  covalent exclusion shells. The new worker preserves each excluded atom pair
  and crystal image, checks the same native force owners, and requires the
  ordinary verified preparation and final pair observations. Earlier workers
  keep their exact payloads and retain their existing snapshot limits.

- Reconcile Birch, Pine, Cedar and Willow for main review on the fully tested
  joint runtime, retaining the final installed preparation evidence and current
  scientific receiving limits. Carry the final documentation corrections
  separately from the exact full-suite revision; no runtime or schema change
  follows from this reconciliation.

- Add a complete scientist-facing input path for paired preparation:
  `nasolve-topostitch-prepare example` exports an installed synthetic arithmetic
  bundle, and `request` binds explicit source/template files and one reviewed
  intent record into the existing request/authority format. Exact input bytes,
  hashes, real-end/image choices and exclusive outputs survive relocation.
  The guide includes a complete review, refusal and detached inspection. Existing
  paired construction, schema-1 preparations and native policies are unchanged;
  no automatic routing, chemical acceptance or refinement is added.
  Record W541’s independent installed authoring/relocation/refusal evidence in
  the maintained roadmap, keeping the scientific milestones partial.

- Bring the released Birch/Pine/Cedar/Willow main baseline into Willow without
  changing its tested runtime, retaining the newer scientific handoff and the
  standing CLI-usability merge gate. Main PR #32 preserves the qualified
  preparation scope; further receiver and CLI-input work stays separately gated.

- Establish non-agentic CLI usability as a standing main-merge gate in agent
  instructions, collaboration policy and the PR checklist. Require a documented
  input-to-result command path, inspection/reopening and actionable refusals;
  distinguish private research glue from supported product behavior. No runtime,
  artifact-schema or scientific model change.

- Prioritize the qualified unified-main integration before further chemistry or
  geometry experiments. Scope the separate prepared-source REVIEW receiver to
  binding, relocated reopening and zero-cycle preflight; retain genuine prior
  lineage and distinguish descriptive test-containing maps from future work-only
  steering. Keep normalization and X11 follow-ups queued. Planning/documentation
  only; no runtime/schema change or new scientific result.

- Record W539 solved-donor MR, the whole repaired-model carry and four matched
  direct Phenix controls, preserving original 9N evidence, source nick/terminal
  differences and the native scaling limitation. Record W540's archived
  AF-derived work-only search without raw-prediction or refinement claims.
  Update the current handoff, roadmap, editable pipeline caption and local
  three-page PDF/rotator; keep 3T18 active and record Hazel’s bounded X11-12
  MR/refinement and matched P6₅ continuation as complete but unsolved, with
  original flags and prior test exposure retained. Record the fragment-search
  timeout as computationally incomplete and park further science at user request. Documentation
  only; no runtime/schema change, scientific adoption or private-data commit.

- Record W536–538 corrected-899 re-MR, fixed-coordinate scaling with frozen
  original-test predictions, and the matched P6₁/P6₅ comparison. Preserve all
  ranks, the saturated scale result, prior test exposure and unresolved
  processing/shape limits. Update the current queue, evidence ledger, editable
  pipeline caption and three-page local research checkout. Documentation only;
  no public runtime/schema change, model adoption or private-data commit.

- Record matched 899 native diffraction, source-qualified local phosphate recovery
  and its successful matched continuation, preserving original observations and
  explicit external-source lineage. Reassess 3T18 complete-force/paired-motion
  limits, installed second-interface construction, its bounded refusal and
  fixed-attachment audit, and next ordinary-root/ADP gates. Update the current
  handoff and editable pipeline figure; private models
  remain excluded, with no public runtime/schema or scientific adoption change.

- Record W530 static AutoRefine intake for the frozen 3T18 and 899 repairs,
  preserving original flags and the remaining live-force/checkpoint gates.
  Clarify NASolve construction and Phenix geometry minimization versus later
  diffraction refinement in a seven-page methods PDF and editable workflow.
  No public runtime or scientific model changes.

- Expand the source-bound geometry methods to a complete MR-to-recovery workflow
  with matching molecular insets, editable sources and a detached six-page
  rendering check. Link the evening checkout and installed preparation evidence;
  preserve prior scientific controls and unresolved ordinary receiving.

- Add explicit canonical paired-template preparation and read-only inspection
  through `nasolve-topostitch-prepare`. Reuse existing transport/image owners,
  retain real terminal inventories and unchanged inputs, reject held/write
  contradictions, and freeze a schema-1 artifact for exact relocated replay.
  Saved 899/3T18 constructions are qualification controls; this does not add
  automatic routing, native recovery or scientific adoption. Existing commands
  and worker policies are unchanged; no migration is required.

- Queue a source-bound MR-to-recovery workflow figure with linked methods insets
  and the editable geometry methods draft. Presentation planning only; no new
  experiment, scientific selection, runtime or schema change.

- Record all-atom 3T18 finishing, source-qualified named phosphate-oxygen recovery,
  independent same-target chemical audit and fixed-work readback. Preserve prior
  cap refusals, remaining pair/packing defects and the rotatable checkout. Update
  the short handoff and open receiving gates; no public runtime or schema change.

- Record a matched fixed-coordinate working-data comparison of target middle/end
  constructions and the retained over-cap return, with family balancing, common
  scales, independent checks and the compact rotatable checkout. No public runtime
  or schema change.

- Record a private generic paired-preparation replay on saved 899/3T18 controls,
  including held/write alias refusal, representation checks and relocated
  execution. No public runtime or schema change.

- Record exact target middle/end composition and one bounded full-cell native
  geometry cycle, including the over-cap return, independent reach checks and
  unresolved held/mobile chemistry. Update the rotatable science handoff and
  preparation contract; no public runtime or schema change.

- Document which paired-end steps are deterministic machinery versus investigator
  choices, the exact pair-frame transport recipe, and the smallest generic
  preparation receiver with saved-control acceptance checks. Documentation only;
  no new experiment, runtime behavior or schema.

- Record the target 3T18 complete sticky-end network, paired construction and
  exact physical P1 admission, retaining driver-size and bounded-runtime limits.
  Reconcile the current Willow/Pine handoff and middle/end composition scope.
  Documentation/private evidence only; no public runtime or schema change.

- Record one target-sequenced junction-X work-only search and its exact physical
  copy/nick limitations, retaining all ranks and the donor comparison.
  Documentation/evidence only; no public runtime or schema change.

- Record donor-specific P1/native covalent admission and one fixed-base seam
  recovery, retaining the over-budget return, original-source limit and held
  packing failures. No public runtime, schema or compatibility changes.

- Retain the finite paired donor-duplex repair and the separate native receiving
  boundary: donor nick/sequence admission and held exterior contacts remain open.
  No runtime, schema or compatibility changes; no new native recovery.

- Record the ordinary measured donor junction-X search, duplex-seam and packing
  readback, preserving its distinction from the wing control and target repair.
  No public runtime or artifact schema changes.

- Record the retained donor scaffold, planned target-register redistribution and
  source-anchored sticky-end diagnostic; distinguish unsearched restoration from
  observed MR coordinates and future native repair. No runtime change.

- Record the intact donor wing MR control and distinguish its unresolved duplex
  seams from the still-pending ordinary junction-centred X test. No runtime change.

- Retain the finite paired-junction transfer test on a placed 3T18 duplex.
  Selected phosphate geometry improves while neighbouring links/packing and
  movement limits prevent receiving; no native recovery or runtime change.

- Document the successful paired-end construction/reopened-recovery method,
  existing automation components and the explicit-request receiver still needed.
  Preserve alternative tests, chemical/data limits and numerical refusals;
  no public runtime, schema or scientific artifact changes.

- Reorganize Willow/Pine current documentation around the four-case end library
  and the routing → motion → chemistry → diffraction → review path. Preserve
  exact prior Git documents, all experiment evidence and acceptance gates;
  reconcile shared 2T3/8DAG cards and separate branch ownership after W507.

- Willow records a connected-template 899 end construction and bounded recovery
  after restoring the real nicks, with both attachments, neighbouring chemistry,
  execution limits and rotatable controls retained. The earlier documentation
  draft is retained separately from the subsequently applied W508 reconciliation.

- Willow records bounded original 899 end accommodation, with improved planes
  and packing, open contacts, residual attachment strain and a preserved cap
  refusal. Transparent same-frame views accompany the private evidence; no
  public runtime change or automatic model adoption.

- Willow records both-sided 899 end-cap construction and periodic neighbour
  costs, retaining all alternatives, unsupported references and complete end
  matching. No native optimization, runtime change or adopted model.

- Willow records the authenticated fixed-scale working-data comparison for four
  saved 889 end models. The local repair preserves fit; independent membership,
  original test isolation and reader refusals remain explicit. No runtime change.

- Willow qualifies one native-scored local sugar/attachment repair with unchanged
  movement limits and crystal neighbours. Exact accepted-parameter replay, the
  initial refusal, residual strain and compact transparent views are retained;
  runtime, public schemas and model selection remain unchanged.

- Willow retains three finite local chemical proposals that fail their paired
  attachment criterion, with no new native run or change to movement limits.

- Willow binds the residual paired-end sugar strain to exact native chemical
  targets and saved forces, retaining the donor-site correction, unscored
  alternatives and original movement limits. No runtime or selection changes.

- Willow records a matched fixed/mobile-base end-cap recovery: pairing survives
  while donor sugar strain and the movement-limit stop remain explicit. Exact
  controls, private models and transparent comparison figures are retained;
  public runtime, schemas and model selection are unchanged.

- Willow records the exact failed-step boundary and a shorter unscored geometry
  probe, distinguishing feasible movement, sugar strain and predicted target
  change. Earlier models/refusals and public runtime remain unchanged.

- Willow records a separately bounded paired-end construction followed by
  fixed-base backbone cleanup, with both movement origins, preserved refusal,
  remaining sugar strain and transparent same-frame views. Generated models
  remain private; runtime, schemas and ordinary refinement are unchanged.

- Willow records the matched 889 relative-stack recovery, retaining the small
  plane/packing response, original movement refusal and complete written
  chemistry. Transparent comparison views and exact private evidence remain
  linked; no runtime, schema, default or model-selection change.

- Willow retains source-cap and independent-pair construction refusals under
  the original local movement limit, distinguishing closed pair contacts from
  backbone attachment and later stack repair. No runtime or adoption change.

- Willow records relative end-stack admission and an exact common-image
  interface round trip, keeping staged backbone/stack recovery distinct from
  accepted geometry. No runtime, schema, default or selected model changes.

- Willow records the bounded 889 local end-repair control, preserving intact-cap
  refusals, the last accepted native state and the over-limit request. The
  illustrated handoff distinguishes decluttering from closure and exposes the
  missing stacking control; no public runtime, schema or default changes.

- Willow adds a pure relative end-frame observer for signed axial/lateral
  displacement, facing-axis tilt and radial phase, with explicit undefined
  twist and no repair/selection authority. The four-case end library reuses
  existing complete-matching, self-image and atom-orbit checks. Raw pose and
  actual repair corrections remain separate; 9Y3B is queued for later transfer.

- Willow independently records the source-only measured stem/wing comparison:
  distinct contiguous cuts, exact shared stem, unique donor image and the
  target-register gaps remain explicit before placement or chemical acceptance.

- Willow’s private four-case MR atlas now has six physical end views per case,
  complete named crystal neighbours, transparent figures and an offline
  rotatable atom-distance viewer. Original placements and ambiguities remain.

- Willow records a four-case source-model MR/end-alignment survey, retaining
  archived asymmetric controls, new paper-sequenced duplex searches, full
  physical-image gaps and sequence/placement limitations. Compact transparent
  figures distinguish end repair from an unestablished bend; no runtime change.

- Willow records a complete native graph-admission check for the measured 3T18
  arm and one fixed-base recovery, retaining the movement-cap and phosphate
  refusals alongside bond/packing improvement. Source-bound figures and the
  next repair gate are linked; no public runtime, default or selection change.

- Willow records a complete target-sequenced measured-arm search using existing Coot mutation, with all ranks, closer crossover starts and explicit internal-gap/packing refusals. No runtime or adoption change.

- Willow records a sequence-exact measured 3T17 partial against a matched drawing-derived 3T18 search control, retaining all ranks, source gaps, incomplete junction coverage and a transparent molecular comparison. No public runtime change.

- Willow records separate original-register interior and terminal bend controls,
  preserving physical crossovers, sequence and matched working-data provenance.
  Frozen candidates, failed directions, actual end-angle descriptors and
  illustrated recovery handoffs remain distinct from ordinary validation.
  Runtime, schemas and selection are unchanged.

- Willow records four source-measured local paired-step displacement controls,
  preserving sequence/routing and fixed duplex regions while retaining chemical
  refusals and mixed work-score changes. The maintained queue distinguishes
  these from a chemically rebuilt resequenced stitch. Transparent figures and
  independent checks are linked; runtime, schemas and model selection unchanged.

- Willow records a fixed-flank core-placement control with an exact crystal-frame
  witness, retained output B-factor limitation, all experimental alternatives and
  a transparent molecular comparison. Improved working-data agreement does not
  establish physical closure. No runtime/schema or model-selection change.

- Willow records a joint MR search of complementary DNA fragments, preserving
  distinct physical coverage, the disconnected return, a native chain-renaming
  refusal and the difference between requested and actual search order. Exact
  controls and a transparent molecular report remain linked from the roadmap.
  No assembly is selected and public runtime/schemas are unchanged.

- Willow records joint accommodation of two crossover phosphates, retaining the
  bounded construction and a geometry-recovery refusal under the original motion
  allowance. Matched ordinary refinement preserves enclosure and improves local
  geometry with unresolved placement and residual strain. Source-bound receipts,
  controls and transparent molecular figures accompany the maintained handoff;
  runtime, schemas and model selection are unchanged.

- Willow records a common-crystal-frame comparison of retained DNA fragments,
  distinguishing shared-register agreement, written sites and full physical-orbit
  coverage. Positive, precision-negative and zero-extra-coverage controls remain
  alongside all ranked alternatives. No combination or extra molecular mass is
  adopted; runtime/schemas stay unchanged. The local-bridge handoff additionally
  records the owner-verified phosphate-enclosure failure despite normal link lengths.

- Willow records source-bound bending and periodic backbone recovery of a placed
  3T18 triangle. Six crossovers close while all 179 strand links, chemical nick,
  original metadata and movement allowances survive. Failed profiles, original
  working maps and tiny fixed-scale score changes remain visible. Matched ordinary
  diffraction and adoption stay separate. An editable illustrated handoff records
  methods and limits; public runtime and saved schemas are unchanged.
  A smaller paired-window follow-up retains the placed exterior and records an
  over-budget native return alongside one predeclared bounded partial. Working
  agreement improves while held-base/phosphate strain remains; matched ordinary
  assessment stays separate, with no automatic model selection. The source-bound
  ordinary follow-through now records cleared contacts and recovered links, while
  the gapped control retains the better diffraction fit; no model is promoted.


- Scientific checkout figures now default to transparent ChimeraX PNG exports,
  allowing the report to set its background while retaining the grey live-view
  convention. Historical images and scientific coordinates are preserved.

- Willow records the ideal 31-bp→3T18 pilot through installed PreMR, two actual
  MR searches, bounded 30° bend proposals and matched native backbone recovery.
  The low-text checkout includes actual ChimeraX exports, frozen work scores
  and the retrospective placement refusal: improved shape/chemistry does not
  establish the correct sequence-labelled arm. Original Free-R membership,
  all alternatives and receiving failures remain preserved. Runtime and saved
  artifact schemas are unchanged.
  The design-aware follow-up preserves matched duplex/X searches and a terminal
  bend that gains sticky-end reach with fixed junctions. Its graded controls
  expose neighbouring-backbone/base collisions and mixed work scores; no
  structure is adopted or isolated recovery claimed.
  A subsequent finite local direction improves contact reach and opens the
  competing approach without another close pair, while retaining its small
  backbone-strain cost and the unresolved complete-path requirement.
  A bounded continuation preserves six advances and all failed requests when
  a second neighbouring contact reaches its diagnostic guard; the exact and
  written states remain distinct and unselected. A retrospective 29-pair
  midpoint-path diagnostic now retains the original drawing control and three
  window widths: local turning does not establish a physical bend location.
  Source-bound measurements and an editable figure preserve that limitation;
  forward models and runtime remain unchanged.

- Willow adds opt-in enumeration of eligible paired interior bend windows.
  Each immutable plan separates movable pairs from both fixed flanks, retaining
  declared-route, pairing, protected-site and free-site boundaries. Existing
  preview admission still owns actual coordinates and limits; ordinary terminal
  discovery, refinement and saved artifact schemas are unchanged.
  A source-bound fixed-coordinate comparison now retains all three installed
  proposals and the unchanged parent under one frozen working scale, without
  choosing or rejecting a raw bend. Matched recovery remains separate.

- Willow records fixed-model work-only residual-map inspection for the bend
  window. Exact model phases, coefficient scale, original test exclusion and
  all fourteen phosphate sites are retained alongside controls and refusals.
  The editable atlas distinguishes this unweighted diagnostic from ordinary
  refinement maps and a calibrated repair trigger. A same-pose scale control
  shows that overall conditioning changes eleven phosphate residual signs
  without atomic movement; the tensor, both sigma conventions and failed
  captures are retained. Both saved bend recoveries retain a work-score gain
  under one frozen source scale, while their near tie leaves profile selection
  unresolved. A relocatable local candidate kit qualifies the existing installed
  paired-window preview and viewer with exact replay and inherited movement
  limits. Runtime is unchanged.

- Willow records matched flexible bend recovery with and without working
  diffraction, preserving the original data, motion limits and chemical costs.
  A second starting profile receives the identical treatment without rerunning
  the first; both source identities and score/chemistry differences are retained.
  A local illustrated comparison uses the existing offline and ChimeraX viewers.
  Public refinement, installation and schemas are unchanged.

- Willow records a native work-only gradient qualification and a finite bend-
  profile control. The original test observations remain excluded; strained and
  serialization-refused candidates are retained. Public refinement, artifact
  schemas and installed behavior are unchanged.

- Willow qualifies combined pair/stack and periodic-phosphate native context for
  two matched mobile-base recoveries. The bend and local joins survive; residual
  strain and a working-data tradeoff remain explicit. The next gate is data-coupled
  recovery. A source-bound follow-up identifies the existing receiver/mask and
  work-map provenance boundary without another native run. Public refinement,
  schemas and installation are unchanged.
  The existing B06 queue now orders drawing-led 4T28/8SJW and 3T18/8SJS transfer
  controls after moving-window qualification, requiring paper-agnostic installed
  replay without embedded-agent steering. No new run is implied.
  The planned 3T18 control also includes an ideal straight 31-bp search seed
  and a shorter placement control, separating MR capture from bend recovery.


- Willow records a fixed-end bend-profile search and matched backbone recovery,
  with the same working observations, withheld test indices and original caps.
  The small late-profile advantage survives recovery; held bases, residual strain
  and search-selection limits remain explicit. The existing router plan now names
  the moving bend-window search and revisable junction prior. Public runtime and
  refinement defaults are unchanged.

- Willow records bounded repeated atomic recovery with exact accepted-state
  retention, original movement limits and per-state chemical readback. Three
  native advances pass; residual strain and private experimental scope remain
  explicit. A saved-force follow-up records the native request/history boundary
  without scoring another model. The private consumer additionally preserves its
  last accepted state after malformed score responses, with exact saved-result
  replay. A separate analytic control binds complete failed native requests;
  five actual native advances then preserve the outer link and original bounds,
  with residual sugar strain explicit. A separately scored chemical direction
  improves the donor angle by 0.94 degrees while lowering full/written targets;
  the larger refusal remains. A captured-target direction also improves the donor
  and attachment together, with a verified but tiny finite gain. Public refinement
  and installation are unchanged.

- Willow records a predeclared half-step that achieves measured native decrease
  after the larger step was refused. Original limits, derivative audits, residual
  strain and unselected review status remain explicit; public refinement is unchanged.

- Willow records one actually scored Cartesian recovery probe and its decrease
  refusal, preserving the previous state and original limits. The private observation
  helper does not change public refinement or enable automatic recovery.

- Willow records an unscored feasible-direction check and the missing pure-atomic
  step adapter, distinguishing it from replay of an unavailable rejected vector.
  Original movement limits and the retained failed-trial history stay unchanged.

- Willow records a predeclared longer junction recovery that stops at its original
  movement guard, preserving the last accepted state and prior model. Chemistry
  and numerical stopping remain separate; runtime and refinement defaults are unchanged.

- Willow records saved-force and same-mask restart controls for the periodic
  outer junction. Further local recovery is possible with the existing anchors,
  while donor-angle strain redistributes. Original bounds, incomplete convergence
  and all earlier controls remain explicit; no runtime or refinement default changes.

- Willow records source-qualified outer image-junction recovery on the saved
  reference-guided bend, comparing six connecting atoms with two released sugars.
  Native controls, remaining strain, original movement limits and a checked
  before/after viewer are retained. This is documentation/evidence only; no
  runtime behavior, ordinary refinement default or scientific selection changes.

- Willow records the periodic neighbouring-strand and unresolved-nick context of
  the reference-guided 3GBI-to-7R96 bend. The planned opt-in sticky-end router now
  explicitly includes lower-ranked alternatives, density-aware matched recovery,
  and an unresolved-connectivity fallback retaining the best usable result.
  This changes documentation only; no new bond, runtime control or default.

- Willow records a reference-guided 3GBI-to-7R96 construction control, including
  strand correspondence, the refused exact endpoint request, an inspectable
  approximate bend and its periodic recovery boundary. A matched fixed-pose
  working-amplitude comparison retains the rigid controls, original Free-R mask
  and resolution-dependent limitations. No runtime, scientific adoption or
  refinement default changes.

- The offline cut inspector distinguishes declared 5′/3′ strand ends, representation
  boundaries and unresolved ends, with endpoint focus and explicit display-seam
  labels. It preserves physical-copy nick ambiguity, coordinates, saved scenes,
  review preferences and refinement behavior.

- Willow records an isolated combined Birch/Willow installation check, including
  installed preparation commands and a relocated real cut inspection. This is
  integration evidence; neither branch's runtime or release status changes.

- The offline Pine cut inspector now lists declared protected spans in physical
  strand order, outlines their atoms and offers a focus control. Missing-coordinate
  spans remain visible. The view distinguishes bend-window exclusion from the
  still-unassessed physical cut clearance; no planner, model, preference schema,
  checkpoint selection or refinement behavior changes.

- Willow/Pine documentation now includes an editable milestone timeline and
  corrects the GUI handoff to reflect the delivered child inspector and checked-
  history reader. Persistent GUI interaction and scientific adoption remain open;
  this documentation audit changes no runtime behavior.

- The canonical helical reader can now explicitly report endpoint and summed
  base-pair-normal turning, separately from origin-chord turning. Python callers
  opt in with `include_frame_turns=True`; the reader CLI adds `--frame-turns`
  alongside `--simple-twist`. Missing/broken or inconsistently oriented steps
  refuse the summary. Defaults, dependencies and ordinary refinement are unchanged;
  these descriptive measurements do not infer a helix axis or accept geometry.

- A separate experimental joined-motion recovery driver now preserves its exact
  last accepted model when a proposal, score or budget fails. It checks complete
  Cartesian gradients, submitted/scored coordinates, exact replay and sufficient
  decrease after correction. An optional per-atom Cartesian step limit measures
  the corrected pose from the last accepted coordinates before scoring, separately
  from the original-source allowance. Proposal construction and native interpretation stay
  with their existing callers; ordinary refinement, dependencies and CLI are unchanged.

- Explicit sugar attachments can retain their reference lengths while their
  anchors move with a rigid base core. Independent flexible endpoints may share
  an anchor; analytic force contributions accumulate back onto that core.
  Stage/original movement checks remain active. This experimental Python API
  does not alter ordinary refinement or infer periodic connections.

- The experimental Python motion API can retain explicitly declared, disjoint
  join lengths during finite endpoint movement. It supports a moving midpoint
  or one held endpoint, with analytic force transport and explicit refusals.
  Its explicit partition composition checks the corrected pose against both
  the current step and original physical movement limits, including after
  re-anchoring. Chemical acceptance remains separate; ordinary refinement and
  CLI behavior are unchanged.

- Willow integrates published main `c438d8a`, including sulfur-aware checkpoint
  validation and portable manual imports, with affected source/installed and
  relocated checked-history qualification. Older W304/C642 contexts remain
  readable without changing their refinements; the combined full suite passes
  15,083 tests (18 scoped skips). No wider motion admission.


- An explicit mixed-coordinate ray can now stop at one declared scalar change
  using a bounded Brent root solve. Missing brackets, exhausted measurement
  budgets or changed measurements return no endpoint. This is finite placement
  along a caller-supplied direction, not geometry minimization or native adoption;
  the existing optional topology-fit dependency supplies SciPy.

- TopoStitch adds an explicit mathematical composition of disjoint rigid atom
  groups and flexible Cartesian atoms, with shared source/order/displacement
  checks and an analytical gradient pullback. It preserves fixed atoms and
  existing refinement interfaces; chemical scope, symmetry-force qualification
  and finite repair remain separate gates. No CLI, artifact schema, optimizer
  or automatic model-selection behavior changes.

- TopoStitch's read-only checkpoint inspector can observe supported checked
  histories in saved registry schemas 3–5 through Cedar's trusted reader, while
  preserving exact model, metadata and anchored input bindings. Motion/restart
  intake remains schema-2-only; legacy and future registry versions are refused.
  Existing observation reports and selected models are unchanged.

- Willow now includes the released sulfur-link inspector and explicit-connection
  alternate-conformer parsing from main. TopoStitch remains opt-in; W322 records
  the combined-source and installation qualification. The current handoff is
  consolidated, and construct-registration guidance now distinguishes historical
  stock-proxy limits from qualified explicit phosphate enforcement.

- Reopening a checked ReadySet continuation qualifies its starting model and
  restraints once per read. Each subsequent comparison verifies the same
  manifest, evidence archive and selected files against that qualification.
- An ordinary mutation card can specify an internal deoxy
  phosphorothioate, its sulfur side and both neighboring residues. Checked
  PostMR verifies the chemical source, numerical dictionary and exact two
  link selections, then places sulfur on the matching phosphate oxygen ray.
  Reopening a manual or refined checkpoint checks the written model against
  the same chemistry and the heavy-atom inventory of every polymer residue.
  The optional card and its source files travel with the
  numbered run. Campaigns retain these requests for review.
- Manual imports supplying both a model and reflections place them in separate
  directories inside the new checkpoint. Files with the same name or differing
  capitalization retain their original contents and checksums after relocation.
- A checked preparation can now publish its first checkpoint after the dataset
  directory is renamed. When the AutoMR report records the original dataset
  and a reflection checksum, NASolve follows the same path within the new
  dataset and verifies its contents before using it. This recovery uses the
  checkpoint publisher and preserves the path resolver already qualified for
  native refinement workers.
- Fresh checked PostMR preparations carry the chemical source’s DNA linking
  type into the internal phosphorothioate dictionary. ReadySet can use that
  field when combining DNA and RNA component lists. Earlier requests reopen
  with the dictionary representation recorded when the request was made.
- `cif-doctor prepare-phosphorothioate` writes a candidate internal
  deoxy phosphorothioate dictionary using the source leaving-atom declarations
  and a supplied numerical reference for the same nucleotide. Explicit mixed
  preparations retain the sulfur hand, two strand links and their selections
  together. Native checks verify the four neighbours, six angles and signed
  volume that Phenix actually uses.
- `cif-doctor link-restraints` compares applied CIF bonds, angles,
  torsions and signed centres with the written Phenix geometry and coordinates.
  A numbered round can reopen the exact source files from its native command.
- `nasolve cif-doctor sulfur-links MODEL.cif COMPONENT.cif --code CODE`
  reads an explicitly linked phosphorothioate in its crystal image. The report
  identifies the sulfur side and measures four bond lengths, six phosphate
  angles and the donor-side angle when its carbon is present. Ambiguous atoms
  and undeclared connections go to review. The command reads both input files
  without changing them.
- The deposition-link and sulfur-link readers accept either spelling of the
  connection's alternate-conformer field. Conflicting identifiers now produce
  an explicit input error.

- Willow's read-only inspector can audit an explicitly proposed set of periodic
  connections with `--audit-scheme`. It combines the existing all-atom orbit
  observations and reciprocal incidence to expose cross-edge aliases and multiple
  partners. Uncertainty remains review-only; no model, chemistry, checkpoint or
  existing report is changed. The additive descriptive report needs no migration.

- Willow's installed `nasolve-topostitch-view` can reopen a saved cut on a verified
  refinement child using explicit run, parent-preview and refresh-digest inputs.
  It reuses the existing history, image and preference checks and displays the
  viewed child separately from the current model at creation. Inspection leaves
  selection and scientific approval unchanged; existing packet schemas and
  comparison fingerprints are preserved.

- Willow’s movement-summary API now coexists with Cedar’s qualified counted
  and crystal-phosphate workers. Those workers retain their exact transport
  source bytes and existing fingerprints; saved requests need no migration.

- Willow compatibility integration preserves its five TopoStitch commands, fit
  extra and inspection resources alongside Cedar chemistry. Refinement summaries
  retain both the native final-log reader and final-PDB geometry fallback.
  Combined branch qualification is recorded in W318; this merge does not select
  a scientific result or enable automatic sticky-end repair.

### Willow development — unreleased

### W317 — Preserve the actual-browser qualification boundary

- Record the local-file browser policy refusal before page load; do not count
  generated HTML or a synthetic preference as exercised browser interaction.
- Keep P02 partial and retain W316 as the installed joint test. No runtime change.

### W316 — Audit installed child review and reopening

- Verify the existing parent/child, cut comparison and saved-review owners together
  after relocation, keeping the current checkpoint unchanged.
- Record the missing production caller and separate Willow/Cedar map-profile
  fields. Stop at the tested interface until authenticated history/image owners
  are available together; no weaker-reader or local-checkout shortcut.
  No runtime, schema or migration change; synthetic review only.

### W315 — Record the coupled-sugar trial and its stopping decision

- Preserve the successful bond shortening and failed torsion-progress criterion,
  endpoint contacts, derivative qualification and inspection-only comparison.
- Keep D7/C8 conformer/target suitability open; move next to the existing P05
  installed review/reopen lifecycle. No runtime, schema or migration change.

### W314 — Qualify the corrected coupled-sugar gradient

- Record the actual19-atom D7/C8 derivative check with both registered groups,
  including C1-dependent plane forces. All57 variables pass at both steps.
- Preserve the substantial D7 C1 raw/corrected difference and the separate
  initial-state-only limitation. No runtime, model or optimization change.

### W313 — Bind the wider sugar scope to its actual source

- Reuse existing scope and captured-geometry owners for D7/C8, retaining fixed
  bases, outer phosphates, six sugar hands and C1-dependent planes.
- Record saved strain tradeoffs and the next derivative-only gate. No runtime,
  model, native evaluator or admission change.

### W312 — Compare local motion with O3′ held or released

- Record matched geometry-only trials with both registered image-force groups.
  Both shorten the bond but stop at the iteration cap with unresolved torsion
  and one worsened existing contact; preserve this inconclusive result.
- Provide audited inspection-only comparisons and record the native torsion's
  weak/opposed local drive. No product, schema, diffraction or adoption change.

### W311 — Verify both registered local coordinate masks

- Record complete five/six-atom native derivative checks before movement;
  both pass while preserving both image-force groups, source state and packing.
- Audit saved arithmetic independently and retain exact limits and next matched
  experiment. Documentation/evidence only; no runtime, schema or model change.

### W310 — Observe a registered full-native gradient before local movement

- Add a read-only zero-step observer using the existing native evaluator and
  coordinate masks. Require every declared image-force group to be visited
  together, retain an exact repeated full target/gradient and expose each
  explicit mask projection without moving coordinates.
- Keep source/manager/packing authentication and hook restoration with the
  calling native owner. No optimizer, pair recipe or NativeMaskedObjective
  admission is introduced; existing trial behavior is unchanged.

### W307–W309 — Audit local closure strain and the native force boundary

- Preserve fixed-sugar analytical results: no tested one-width ε placement passes
  the provisional C4′ angle screen; this does not rule out soft-restraint repair.
- Stop held/free-O3′ trials before execution because the generic masked route
  lacks the registered two-link force lifetime. Propose a zero-step comparison
  through Cedar's existing preflight owner before any new optimization.
- Documentation and saved-result audit only; no runtime, schema or model changes.

### W306 — Test fixed-anchor phosphate reach before another fit

- Record a read-only geometric feasibility check using W304's saved native
  targets. D7's target passes necessary radial reach but needs a 2.788 Å P move;
  B7's exact target fails this stricter fixed-O3 subproblem.
- Keep chain orientation, sugar handedness, complete phosphate chemistry and
  density as separate gates. No model, product code or native request changes.

### W305 — Keep refined-child context while comparing cuts

- Extend the existing verified-child inspector with same-child alternatives and
  saved preference intake, reusing the existing comparison and preference rules.
- Distinguish a retained parent cut from an alternative on the same child.
  Preserve comparison fingerprints and old preference files; verify all packets,
  preference bytes and parent/child contexts before writing the new view.
- Refuse stale, mismatched, duplicate or drifting inputs. Reopening a preference
  never authenticates a reviewer, approves chemistry or changes current selection.

### W304 — Compare ordinary recovery at two native image joins

- Record a complete three-cycle sibling against the saved one-cycle PDU/5W6W
  control: both O3′–P distances and worst angles improve, with mixed torsions
  and local density. Preserve all 862 atom identities, occupancies and Free flags.
- Retain unselected children, exact native/source context, saved-map inspection
  and a checked ChimeraX comparison. No product/schema change or new force owner.

### W303 — Compare two cuts of the same refined molecule

- Reuse the existing comparison/preference inspector for the original ASU and
  retained whole-C cut of the same genuine refinement child. All 862 atoms and
  both periodic connections persist; no fit or molecular deformation.
- Show why a 32.15 Å display gap can represent a 1.658 Å physical image bond,
  and why a nonidentity cycle leaves an image connection in every vertex cut.
  Preference remains separate from approval and checkpoint selection.

### W302 — Verify saved child-cut relationships before inspection

- Recompute saved checkpoint refreshes through the maintained producer and
  compare exact observations and packet bytes. Reject forged claims, substituted
  valid cuts, stale run contexts and incomplete refreshes.
- Reuse the offline inspector with verified parent/child context, fresh-review
  status and physical atom movement distinct from symmetry-image shifts.
  Existing views and same-source comparisons remain unchanged; no model adoption.


### W301 — Refresh an existing cut onto its exact refinement child

- Add a checkpoint-bound child-preview builder through existing input, graph
  descent, registration and preview owners. Preserve declared links and chosen
  images, tolerate reordered atom records, and require fresh human review.
- Reject stale contexts, wrong lineage, lost atoms or changed representatives;
  preserve parents and current selection. An additive completion observation
  grants no native admission, forces, inherited approval or model adoption.


### W300 — Audit ordinary two-connection restart and child recut

- Record a complete ordinary inherited refinement child, freshly bound recut and
  cold readback: both symmetry connections, 862 atom identities and original
  parent survive; child remains unselected and preview unreviewed.
- Preserve mixed local geometry and reflection-rescaling limits despite improved
  R values. Queue maintained checkpoint-bound refresh; no product/schema change.


### W299 — Keep joint phosphate identity through a recut preview

- Add a read-only binding from the complete Cedar-inspected continuation group
  to an exactly replayed Willow preview. Check logical/coordinate endpoints,
  atom identity, both directed source operators and numerical distance; retain
  separate display operators, strand IDs and source/preview provenance.
- Delegate common-source and distinct-end validation to Cedar's existing group
  owner. This additive API grants no native force, chemistry, checkpoint or
  selection authority; existing previews and refinement routes remain unchanged.

### W298 — Audit the saved density in whole-model context

- Record source-wide atom/residue samples and a saved atomic/mask/scale
  decomposition before extending endpoint motion. Preserve map, thermal and
  model-selection limits; park the B-only comparison at its actual parent gate.
- Scientific inspection and documentation only: no product behavior, schema,
  refinement, installation or checkpoint change. Raw evidence stays local.

### W297 — Release canonical endpoint bases explicitly

- Add opt-in `movement_scope: coupled-endpoints` to the unphased native
  phosphate receiver. Reuse coupled-sugar admission and NARestraints canonical
  atom roles; require complete heavy-atom inventories and positive native
  monomer planes. Only the two registered endpoint bases are additionally
  released; opposite strands and outer phosphates remain held.
- Retain all original native definitions, source-relative sugar hands, source
  bytes outside the mask, ADPs, occupancy and diffraction observations. Existing
  six-atom and coupled-sugar requests retain their behavior.
- For this new scope, record raw directed packing after native hooks restore,
  with two disclosed extra evaluations per phase and unchanged fixed nonbonded
  policy/model/data. This is not full-capture authentication or packing approval;
  temporary image angle/torsion terms have been released, so its total energy
  is not the refinement objective.



### W296 — Admit an explicit two-sugar movement scope

- Add optional `movement_scope: coupled-sugars` to the native phosphate request;
  omission or `connecting-backbone` retains the existing six-atom route.
- Admit 19 canonical DNA atoms only after checking complete sugar rings, fixed
  base attachments/outer phosphates, and six source-relative sugar hands. Keep
  all original native proxy definitions and the existing eight seam terms.
- Record actual initial/returned native geometry, full-precision and serialized
  hand checks, and existing Cedar pucker/bond/angle observations. All other
  coordinates, ADPs, occupancy and bound observations remain protected.
- This opt-in scope is unphased and experimental. Reports remain unselected;
  measurable pucker is not a preferred-pucker or packing acceptance claim.


### W295 — Share the qualified phase and Free-R source reader

- Receive Alder's unchanged `refinement_diffraction_source` owner and native
  regression cases; delegate the maintained Willow phased guard to that reader.
- Preserve explicit amplitude/HL/index semantics, source flags with additional
  reflections, native source pins, actual target/scattering checks and the old
  private index-helper alias. Historical frozen workers remain untouched.
- No request or report schema, input filtering, tolerance, force, refinement or
  model-selection change. Shared source reading does not itself admit a fit.


### W294 — Select the existing native-frame arithmetic policy explicitly

- Add optional `native_frame_policy: exact | native-roundoff` to the registered
  phosphate request. Reuse the existing 1e-10 cell/matrix arithmetic bound and
  physical Cartesian tensor checks; do not add a tolerance or refinement budget.
- Omitted fields preserve historical behavior: ML uses exact frames; MLHL uses
  its qualified roundoff policy. An explicit `exact` request remains strict in
  both routes. Keep masks, forces, observations and checkpoint selection unchanged.


### W293 — Qualify coupled-sugar forces and isolate native worker owners

- Bind the native phosphate worker to the chosen Cedar package and its own
  companion modules. Load only the two runtime owners in Phenix Python, avoiding
  mixed-branch imports and unnecessary catalogue/spreadsheet dependencies.
- Preserve request schemas, six-atom admission, exact-frame defaults, force
  policy and checkpoint selection. The broader 19-atom numerical diagnostic
  retains all six C1-dependent plane groups; it is not a wider product receiver
  or a completed refinement. Full packing-review intake remains a separate gate.


### W292 — Map the proposed two-sugar movement scope

- Record a source-bound 19-atom proposal, its local bonds, sugar signs and complete
  captured proxy dependencies. Identify six C1′-dependent plane/parallelity groups
  despite fixed nucleobase rings; retain the existing Cedar force ownership.
- Provide a local schematic and checked ChimeraX scope view. Read-only audit and
  documentation only; the ordinary six-atom receiver and all native policy remain
  unchanged. No new coordinates, refinement or model selection.

### W291 — Inspect an explicit bend window before generating coordinates

- Add `nasolve-topostitch-preview --inspect-window` and the matching read-only API
  to expose moving residues, fixed anchors/context, ordinary backbone links and
  source-order atom indices through the existing selection/mapping owners.
- Distinguish unspecified duplex partners from an explicitly empty complete
  inventory in window-proposal reports. Additive report fields only; existing
  trial schemas, preview behavior and native admission remain unchanged.
- Eight distinct fail-before regressions; 161 focused source / 161 relocated
  installed checks and exact genuine-parent inspection. The subsequent complete
  Willow suite passes 3,010 tests plus 234 subtests with no skips; initial missing
  optional-dependency collection failure retained. No native fit or selection.

### W290 — Inspect endpoint maps and the fixed sugar boundary

- Bind both saved phosphate endpoints to their own maps and native observations;
  distinguish the older map with seven fewer reflections. Record weak sugar
  support, residual torsion limits and a compact model/map inspection checkout.
- Read-only scientific inspection and documentation; no new coefficients, native
  refinement, maintained code, schema, default or selected model.

### W289 — Consolidate Willow/Pine guidance and audit integration gaps

- Replace the repeated handoff/index chronology with current capabilities, two
  decisions and links to preserved exact evidence. Correct stale export/native
  scope and branch-availability wording; retain historical reference anchors.
- Audit shared Cedar/Alder/deposition boundaries and remove only regenerable
  ignored bytecode with tracked sources. Preserve the nonempty historical failure
  cache, all unique runs/checkouts/collaboration notes and unrelated dirty work.
- Documentation/cache cleanup only; no product, tests, native fit, schema or merge.

### W288 — Resolve the local starting-pose comparison at matched weights

- Record two complete fixed-coefficient native controls: the original gap recovers
  near the geometry-seeded endpoint. Preserve the initial frame-roundoff refusal,
  exact comparison evidence, residual torsion/density limits and compact checkout.
- Local experiment only; no maintained code, default, schema, checkpoint or selected
  model change. Keep broader bending and deferred stress-test gates separate.

### W287 — Reopen saved connection proposals against original inputs

- Add read-only replay with a trusted raw-file digest and independently supplied
  source, changes and evidence. Reuse the existing proposal builder and typed
  canonical fingerprint; reject edited/rehashed reports and changing files.
- Existing proposal schema and export gates remain unchanged. Reopening does not
  apply metadata or approve chemistry, endpoints, native execution or selection.


### W286 — Prepare explicit connection-annotation proposals

- Add a read-only proposal API for source-bound contact types and partner images.
  Pin each original row and each field's evidence; retain untouched rows and
  reject identity edits, unbound evidence, unknown images and input drift.
- Return an additive version-1 proposal report. No CIF application, inferred
  chemistry, entity repair, checkpoint or native-policy change; strict export
  admission remains unchanged. Source and relocated installation each pass 71
  focused checks, including exact replay of the genuine 49-row proposal.

### W285 — Separate native connection images from chemical typing

- Bind Cedar C585’s matched refinement to its committed documentation and verified
  archive/member hashes: five contact labels depend on restraint input form despite
  identical final atom positions at written PDB precision. Close the provisional
  reference while retaining the separate geometry and metadata-repair gates.

- Account for all 49 original CIF rows through the existing native geometry
  reader. Preserve five base-contact `covale` rows as explicit chemical-review
  findings; do not infer covalency from a distance restraint. Evidence only;
  all sources, unapplied proposals and runtime behavior remain unchanged.

### W284 — Trace archived sequence authority before metadata repair

- Bind the actual reference and recipe to their saved hashes and distinguish two
  inherited search-model identities from explicit PDU substitutions. Preserve
  unresolved physical-oligo/entity authority. Evidence and planning only; no
  model, sequence, runtime or installed-code change.

### W283 — Record genuine descendant export gaps

- Preserve the observed missing-entity export refusal and all original connection
  rows. Bind two proposed phosphate images to graph/native evidence without
  applying them; remaining metadata stays unresolved. Documentation/evidence only,
  with no model, runtime, checkpoint or installed-code change.

### W282 — Demonstrate ordinary descendant recut inspection

- Record a genuine PDU descendant preview built through existing registration
  and preview owners. The D:7–C:8 symmetry connection becomes an in-cell display
  contact while all 40 declared bonds and 160 angles remain unchanged. Local
  diagnostics only; no native execution, selected model or runtime change.

### W281 — Follow graph identities through a coordinate refinement

- Add a read-only source-to-descendant graph observation with explicit atom
  reordering and unique same-crystal image checks. Original registration stays
  immutable; missing identities, image ambiguity and input drift are refused.
  No recut, checkpoint or native force policy is changed.

### W280 — Observe exact checkpoint inputs without a bend preview

- Add an explicit trusted-reader adapter for saved parent inputs, including
  refined descendants. Bind model, observations and ordered restraints; reject
  changed metadata or selection across reads. Existing preview behavior stays
  compatible. This observer grants no native restart or chemical authority.

### W279 — Audit existing-owner restart readiness

- Record actual 3LNA anisotropic/TLS coexistence and unset residual flag; distinguish
  preserved scattering state from a qualified native thermal-refinement policy.
- Map the export to existing Cedar parent/data/chemistry/frame requirements and
  retain the restart gate. Read-only audit; no product/schema or native change.

### W278 — Inspect saved exports through the existing viewer

- Require the trusted producer receipt digest and regenerate the saved packet
  before displaying its working preview. Recheck artifacts after scene assembly.
- Label verified CIF versus working-preview coordinates and retain review status.
  Refuse mixed preview options, changed inputs and writes inside frozen exports.
- No native run, model selection, geometry acceptance or stored-packet change.

### W277 — Expose explicit export and trusted replay in the existing command

- Add whole-asym export/replay modes to `nasolve-topostitch-cut-preview`, with
  caller-reviewed options and explicit Cedar source. Legacy previews stay intact.
- Emit a run-relative JSON handoff with the producer-derived receipt file digest;
  require that trusted digest for replay, and reject mixed modes or changed output.
- No checkpoint, native execution, policy inference or inspector integration.

### W276 — Publish complete export receipts atomically

- Publish the existing canonical receipt bytes only after a temporary file is
  complete and synced; use a no-clobber link rather than exposing an open final file.
- Refuse competing completion markers and retain incomplete packet evidence.
  Receipt schema and historical packet replay remain unchanged; full multi-file
  power-loss durability and automatic consumer admission are not implied.

### Planned — fragmented-ASU refinement publication experiment

- Record B11 / PUB05: matched readable, short-block and per-nucleotide image
  representations, gated on mixed-image export, complete chemistry and restart.
- Separate preserved computational-frame operation, direct native symmetry
  support and later damage recovery; retain invariant/scattering/geometry checks.
- Keep LNA chemistry planned; defer metal B/occupancy/f″ recovery until Alder
  supplies a qualified nonzero-f″ case and recovery/identifiability tools. Query
  Hazel at that later gate; fixed-zero-f″ FT_Hg is historical, not selected.
- Planning only: no runtime/schema changes, generated inputs or new execution.

### W275 — Save and replay reviewed whole-asym diagnostic exports

- Add a fresh-directory export packet containing the source CIF/preview,
  reviewed representative CIF and source-bound draft/coverage receipts.
- Require full declared backbone coverage and exact local artifact anchors;
  refuse source drift, existing destinations and incomplete/altered output.
- Recompute derived bytes on replay, including after original input paths are
  removed. Receipt-last completion preserves interrupted partial evidence.
- No CLI/default, checkpoint selection, native restart or chemistry change.

### W274 — Consume public per-step backbone evidence

- Add a source-bound serialized-CIF coverage observer using Cedar's public
  per-step interface. Preserve ordinary/explicit overlap, missing or ambiguous
  endpoints, unexpected links across declared nicks and image conflicts.
- Keep known connectivity separate from long-link or partial-angle geometry
  review. Verify immutable labels/input hashes and preserve unregistered scope.
- No automatic writer, inferred bond, native restart, checkpoint selection or
  existing-default change; the new report is an additive schema1 observation.

### W273 — Audit every declared backbone edge in the whole-chain draft

- Account for 60 actual serialized backbone links using the existing Cedar
  reader and saved graph; distinguish ordinary and explicit/image annotations.
- Record discriminating missing/image/ambiguity controls and the public ordinary
  evidence dependency before a maintained save wrapper. No runtime/schema change.
- Keep the interrupted full-suite attempt explicit; completed focused/installed
  checks remain W272, with complete regression deferred to integration.

### W272 — Prepare source-bound whole-asym CIF drafts

- Add an explicit in-memory draft API that reuses source, connection, assembly
  and TLS owners. Require caller-reviewed category fingerprints; preserve original
  labels, scalar/loop layout, component templates and scalar displacement state.
- Re-express XYZ/deposited U/raw TLS, preserve assembly occurrence lineage and
  update supplied polymer centers under a checked convention. Refuse mixed
  asym/TLS images, unresolved references and unsupported uncertainty fields.
- Qualify 185 source and 185 relocated installed checks, two existing skips each;
  exact installed 3LNA bytes/report and independent native parse/scattering pass.
  No CLI/default change, automatic file write, native restart or model selection.

### W271 — Plan whole-asym output fields and separate native TLS restart

- Classify every original category occurrence and require coherent assembly,
  center-of-mass, coordinate/tensor and scalar/loop output handling.
- Record a new native nonzero-trace TLS counterexample and zero-trace control;
  reuse prior R3 source-image evidence. No deposited ADP or coordinate changes.
- Clarify that the fragmented two-rung ASU is a bookkeeping stress test, not a
  physical nick or preferred deposition cut. No runtime/schema or writer change.

### W270 — Scope whole-asym export without inventing strand or nick identity

- Record the agreed first-writer contract: one image per original asym/TLS group,
  preserved source labels and explicit unsupported mixed memberships/categories.
- Qualify four saved membership checks and one nonidentity in-memory whole-A
  preview; inventory all 82/75 category occurrences including attached definitions.
- Preserve source-declared R3 nick ambiguity and distinguish COMPLETE ASU mapping
  from physical strand/copy identity. No product writer, native run or model output.

### W269 — Observe complete labelled assembly instances and deposited ADPs

- Add a bounded read-only function to the existing assembly owner, preserving
  original reports and scalar/ADP modes. Keep duplicate instances, unresolved
  references and finite-set failures explicit; never add or substitute TLS U.
- Qualify 172 source/172 relocated installed checks, two existing skips each,
  four exact W268 replays and an exact installed 3LNA report. No default/CLI,
  Cedar, writer, native run or migration change.

### W268 — Audit finite assembly instances and deposited atomic ADPs

- Record four read-only LNA controls: complete labelled instance coverage and
  raw tensor transport to round-off, with original ADPs separate from TLS U.
- Demonstrate finite C3 set preservation for these recuts, plus failed partial-
  generator and whole-cell-shift controls. No general assembly/writer approval.
- Reuse the pinned independent W249 native evidence; no product code, native run,
  test-suite or installation repeat. Scientific diagnostics remain local.

### W267 — Inspect assembly references beside the saved ASU cut

- Extend the existing recut viewer with optional explicit assembly-rounding bounds.
  Display raw matrices, exact crystal images, namespace IDs and mixed partitions;
  recompute evidence from the bound source. Ordinary/TLS-only behavior is unchanged.
- Qualify 158 source/158 relocated installed checks, two existing skips each, and
  the exact installed 3LNA report. Generated JavaScript syntax passes; no browser
  render or new native experiment. No assembly expansion, writer or policy change.

### W266 — Observe original assembly and true symmetry-image references

- Add a read-only source-bound assembly observer using existing fragment and
  crystal-image owners. Retain curated/depositor namespaces, raw matrices,
  exact fractional matches, lattice shifts and original membership.
- Preserve raw H G⁻¹ endpoints; unresolved references, contradictory inline
  matrices and CIF nulls remain reviewable. No output labels, ADP writes or fit.
- Qualify 268 source/268 relocated installed checks and four existing LNA controls.
  Actual 3LNA operator 2/3 namespace distinction and mixed-image paths 3/6 survive;
  maximum raw endpoint transport error 1.59e-14 Å. No full-suite/native repeat.

### W265 — Inspect original TLS membership through the existing recut viewer

- Add optional explicit original-CIF/binding arguments to the installed viewer.
  Recompute and display original TLS groups, image membership and exact atom IDs;
  preserve mixed groups as review items and retain ordinary default behavior.
- Qualify actual 3LNA inspection after input/package relocation: exact W264 report,
  four mixed/two uniform groups, 738 mixed members and 1,271 displayed atoms.
- Record a separate complete read-only cctbx shared-motion diagnostic: eight
  derived images retain per-atom TLS U within 3.55e-15 Å². No independent groups,
  native fitting, covariance claim, coordinate/ADP write or scientific approval.
- 225 source/225 installed checks; full Willow 2,853 passed/four skipped/234 subtests.
  Browser visual rendering remains unverified; generated JavaScript syntax passes.

### W264 — Transport declared TLS only under a uniform crystal image

- Add a read-only TLS observer and proper-image tensor arithmetic. Retain every
  supplied S component; keep unknown membership, mixed images and refinement-ID
  ambiguity explicit. Never split groups or change atom ADPs by inference.
- Qualify 200 focused source/200 installed checks and 18 independent cctbx field
  comparisons. Raw U transport agrees within 5.33e-15 Å²; native trace-zero
  reinterpretation is measured separately and remains a compatibility gate.
- Each real recut has two uniform and four mixed TLS groups. No writer, native
  refinement, new independent groups or scientific selection is introduced.

### W263 — Preserve sequence-reference ranges through ASU fragment splits

- Project original entity-sequence ranges to explicit fragment segments, retaining
  alignment/reference IDs and raw discrepancy/depositor rows. Keep author-number
  evidence distinct from source sequence position and missing coordinates.
- Use explicit scheme evidence for unreported atom insertion fields; ambiguous,
  inserted, reversed or unmodeled cases stay reviewable. Never interpolate external
  database coordinates from endpoint spans or infer physical repeat/nick phase.
- Qualify 184 source/184 relocated installed checks and four real range replays.
  Four references become ten recut segments over all 62 positions. No writer.

### W262 — Bind explicit strand-design documents through existing registration

- Verify an optional exact-hash sequence-family target by rebuilding its supplied
  registration against the saved model and source-defined polymer roles. Preserve
  all target codes, including unmapped positions; reject inconsistent declarations.
- Keep ASU target reuse neutral and physical copy/nick phase unproved. Existing
  calls and all four real-control W261 reports remain unchanged.
- Qualify 169 source/169 relocated installed checks and four source replays;
  no new schema owner, native job, coordinate writer or default change.

### W261 — Preserve fragment lineage without promoting an ASU map to an oligo

- Add an optional read-only observer joining original CIF sites, registered copy/
  logical identities and visible recut paths through existing owners. Retain every
  declared backbone edge, including cross-entity and wrapped transitions.
- Keep supplied registrations neutral until target-document qualification. Detect
  re-use of the saved ASU target across reserialization; preserve partial/missing
  target sites separately from source residues without coordinates.
- Qualify focused source/relocated installation and the four existing LNA controls.
  No registration schema change, writer, coordinates, default or native call.

### W260 — Compare deposited sequence text without guessing modified parents

- Add an optional source-bound literal/canonical sequence-text observation using
  the existing tokenizer and W259 coverage. Preserve original alternatives and
  unmodeled positions; distinguish DNA literal tokens from user-target coercion.
- Require explicit parent evidence for modified canonical letters. Missing,
  unknown, conflicting and multiple parents stay unresolved; quoted null-like
  strings cannot become CIF nulls. Existing W259 reports remain unchanged.
- Record the output-fragment policy gate and coordinated Alder results. No writer,
  output entity assignment, external CCD fetch, native run or default change.

### W259 — Account for original polymer declarations and absent coordinates

- Add a read-only source-bound coverage observer preserving original entity,
  asym, sequence and scheme tables, alternative monomers, unregistered polymers
  and declared positions with no coordinates. Conflicting labels remain unresolved.
- Reuse Cedar's pinned public sequence inspection and the existing isolated owner
  loader. Retain W258 connection behavior exactly; no chemical entity or nick is
  inferred from a geometric cut. Author numbering and canonical text remain open.
- Qualify source tests, relocated installation and four original 3LNA/5LNA controls.
  Additive observation schema 1; no writer, native execution, defaults or migration.

### W258 — Preserve deposited connection endpoints through a recut

- Add a read-only observer retaining every original `_struct_conn` row and its
  atom identity while transporting explicit images through the saved recut.
  Reuse Cedar's pinned public symmetry decoder and existing exact image algebra.
- Preserve unresolved rows/reasons, including unknown or conflicting identifiers,
  ambiguous alternates, missing polymer locators and unsupported third partners.
  An explicitly blank value cannot match unknown or absent source metadata.
- Verify focused source/relocated installation and original 3LNA/5LNA files.
  No CIF writer, inferred chemistry, native execution, default or schema migration.

### W257 — Project declared backbone paths onto complete original CIF sites

- Reuse the original-source reader and saved graph to partition existing edges
  into local paths and explicit image boundaries, preserving original site/atom
  labels, boundary intent and unregistered context. Refuse incomplete/ambiguous
  sites, branching and uncut identity cycles; do not infer bonds or write chains.
- Qualify focused/relocated installation, the full Willow suite and four exact
  earlier path replays. No native calculation, changed existing API or migration.

### W256 — Bind original mmCIF precision to an explicit saved recut

- Add a read-only source context preserving original document bytes, atom IDs,
  raw double XYZ/U, attached component definitions and complete working-atom
  mapping. Require pinned inputs, explicit spelling aliases/precision and
  consistent crystal operations. No writer, chemistry or annotation approval.
- Qualify focused source/relocated installation and exact four-case W249 replay.
  Existing readers/defaults are unchanged; no artifact migration or native rerun.

### W255 — Record coordinated feasible-step progress and remaining gates

- Record the completed 2 Å cap comparison, projected diagnostic and independent
  boundary derivative audit without promoting an unconverged or infeasible
  rounded endpoint. Alder's reviewed pure helpers remain separately owned.
- Replace the stale planned-experiment queue with convergence, explicit boundary
  audit and serialized-state qualification gates. No Willow optimizer change.

### W254 — Observe failed optimizer proposals without accepting them

- When an atomic trial objective raises, retain compact proposal/mask digests,
  source model hash when supplied, and the first displacement beyond the existing
  mask bound. Preserve the original failure and last accepted point separately.
- Do not store another coordinate array, evaluate the failed point again, alter
  optimizer policy or infer the cause of unrelated failures. Malformed proposals
  remain unavailable. Existing W253 evidence cannot gain the missing proposal.
- Add focused rejection/serialization regressions and verify a relocated clean
  installation. No native rerun, CLI change, force change or request migration.

### W253 — Audit the boundary-limited local geometry diagnostic

- Record one same-parent geometry-plus-tether trial through existing native
  owners; retain its rejected motion proposal outcome and last accepted state
  separately. Near-target bond length coexists with significant local strain.
- Reuse the independent map rendering and provide a checksum-bound three-state
  ChimeraX view, displaying the failed last step in memory without a candidate
  PDB. Preserve branch dependencies and the unresolved scientific gate.
- Evidence/docs only: no new production force, optimizer, default or schema;
  no automatic bound expansion, retry, merge or scientific data in Git.

### W252 — Complete phased output without lossy next-run defaults

- Omit Phenix's optional `.def` only for explicit phased local jobs. Native
  parameter formatting can change selection spelling and round fixed scattering,
  aborting output after refinement; frozen requests and original inputs remain
  the exact replay authority. Legacy ML output policy stays unchanged.
- Retain observed coordinate-target admission counts even when later writing or
  return validation fails. Counts alone never establish completed refinement.
- Native PHIL regression fails on the previous code and passes in source and
  relocated installation. Focused scope and the separate native replay are
  recorded in the current handoff; no scientific acceptance or force change.

### W251 — Preserve the first phased-fit failure and strained geometry

- Record the completed refinement cycles followed by optional native-defaults
  serialization failure. Retain raw output as diagnostic only, without a valid
  written-model return or recovered target-call counts.
- A shorter image bond accompanies distorted local phosphate/sugar geometry;
  do not accept closure from bond distance alone. No parameter search or
  scientific artifacts are committed.

### W250 — Bind phased local refinement to its actual native objective

- Add optional pinned experimental phases and complete fixed-scattering inputs
  to the existing phosphate request, retaining historical ML behavior. Observe
  the initialized native target, actual coordinate-target arrays and fixed atom
  scattering rather than trusting declared parameters alone.
- Add `--preflight-only` / `preflight_only=True`, with a review-only qualification
  result and no fit candidate. No default campaign policy or force kernel changes.
- Preserve dedicated phase/flag/source bindings, fixed geometry/thermal state and
  native failures. Exact validation and the qualified native scope are recorded
  in the current handoff; private scientific inputs and outputs remain local.

### W249 — Audit full-precision ASU boundary metadata

- Record original-mmCIF graph/sequence/connection transport with exact source and
  alias lineage, retaining all original atom IDs and connection types. Independent
  native readback preserves unrefined scattering near round-off.
- Retain the scalar-category formatting failure and missing/wrong-annotation
  controls. Evidence/docs only: no production writer, force change or new fit;
  generated diagnostic coordinates and reports stay local.

### W248 — Inspect serialized models against the saved recut

- Add a read-only exact-receipt/export-bound PDB/mmCIF inspector in existing
  packet/scattering owners. Check complete atom identity mapping, thermal state,
  parsed crystal and explicit coordinate/U precision; retain external link intent
  separately from coordinate annotations. Reordered files retain a full permutation.
- Add an observation schema without changing saved packets, CLI defaults or native
  forces. No writer or structural acceptance; installation and focused relocation
  checks pass. Full integration testing remains deferred.

### W247 — Audit recut serialization precision and independent readback

- Record default PDB/mmCIF rounding and a full-precision CIF control, with complete
  ordered atom/tensor inventory and independent Phenix readback. Retain failed
  precision and harness-ordering attempts; separate graph intent from annotations.
- Evidence/docs only; no production writer, runtime/default change or native fit.
  Generated coordinates and reports remain local. P03 stays partial.

### W246 — Observe two R3 routes in the same recut

- Record unchanged/compound-recut controls using the installed saved-preview,
  scattering, orbit and intent owners. Both declared links and full atom
  inventories survive; selected representatives remain distinct from whole-ASU
  scattering scope. Scientific inputs and the compact checkout remain local.
- Evidence/docs only: no native run, model writer, force/default change or
  coupled-refinement claim. Full native serialization and acceptance stay open.

### W245 — Bind sampled scattering to the saved recut

- Add a read-only exact-receipt-bound scattering observation for immutable recut
  previews. Reuse the existing packet and Gemmi owners, including forest choices
  and explicit continuations; refuse drift or mismatched calculation bindings.
- Add a schema-1 observation wrapper without changing existing packets, direct
  APIs, defaults or runtime authority. Sampled scattering is not whole-ASU or
  serialization acceptance; no new force, writer or scientific rerun.

### W244 — Audit coordinated anisotropic native returns

- Record Cedar's 3LNA V51 annotation-retention result as complete/NOT RETAINED,
  separately from unchanged physical geometry and thermal state. Keep curator
  action and the independent 5LNA return open; observation/docs only.

- Schedule processed-mmCIF intent verification, pure-recut invariance, coupled-cut
  qualification and single-owner restart at the existing Pine/Willow gates.
  Preserve W241/W242's distinct open comparison; planning only, no native rerun.

- Bind Cedar C547's durable control evidence: matched fixed-unit distance-only
  versus complete restraints distinguishes phosphate-angle preservation. Keep
  simultaneous two-junction qualification separate from the completed individual
  junction tests; no new native execution or fixed-weight product mode.

- Record four completed Cedar-coordinated real-data fits and independent exported
  tensor readbacks. Healthy registered connections survive with all eight local
  terms within 1.82 sigma; original atoms, thermal records and Free membership stay.
- Audit 84 frozen-input hashes and saved return bindings without duplicate runs.
  Documentation/evidence only; general damaged-seam repair and whole-ASU scattering
  remain open. No runtime/schema/default changes or private scientific data in Git.

### W243 — Compare returned anisotropic tensors in physical units

- Fix false return failures from native reciprocal-tensor round-off. Compare all
  six Cartesian ADP components at an absolute 1e-12 Å² bound in an unchanged
  native cell/group/frame; keep ADP modes, Uiso and isotropic behavior strict.
- Preserve original ANISOU and ATOM B/Q export bytes. Add frame evidence to native
  state receipts and a component-level ADP comparison summary; no request or
  checkpoint migration. Fresh jobs/preflights bind the new receipt fields.
- Reproduce both real failures, reject deliberate physical tensor changes, and
  qualify source/installed cold replay. Native fits remain Cedar-coordinated.


### W242 — Observe saved native XYZ weight summaries

- Add a dependency-free, read-only observer of source-pinned per-cycle native
  weight summaries. Reject incomplete/ambiguous logs and preserve exact printed
  values, source lines and rounding limits in an additive schema-1 report.
- Never infer fixed policy or scientific/runtime acceptance from printed weights.
  Reuse the two existing W241 logs; no native hook, parameter/default change,
  additional fit or existing-report migration.


### W241 — Measure seeded receiving and audit native weighting

- Record two matched-protocol five-cycle native fits: the geometry seed retains
  healthy local bond/oxygen-angle geometry; the original start remains strained.
- Keep the strong native adaptive-weight difference explicit. Identical requested
  settings are not fixed-objective evidence; torsions, density and R statistics
  remain under review. Reuse the existing density/ChimeraX inspection owners.
- Evidence/docs only; no new force, default, schema or generated scientific data
  in Git. Qualify explicit weight policy before a mechanistic comparison.


### W240 — Expose bounded registered-phosphate refinement

- Add opt-in `nasolve-topostitch-fit native-phosphate` and its schema-1 request,
  reusing Cedar's registered continuation, full image angle/torsion forces and
  native bond/exclusion owners. Legacy geometric fitting remains unchanged.
- Freeze checksummed inputs, require successful preflight, verify the six-atom
  coordinate-only return, and retain P/OP1/OP2 without adding OP3. Preserve fixed
  coordinates, ADPs, occupancies, exact reflection indices and Free-R flags;
  permit only the native common amplitude/sigma normalization.
- Return an unselected review candidate, never scientific acceptance. Standalone
  Willow requires explicitly supplied compatible Cedar modules; no branch merge
  or campaign activation. Installation and complete native execution are qualified
  in the bounded scope documented in the periodic evidence.


### W239 — Regress explicit staggered duplex recuts

- Exercise the existing registered preview, phosphate-intent and complete frame
  owners together for a one-pair stagger in screw and hexagonal settings.
- Preserve source identities, reciprocal edge images, continuation P/OP1/OP2,
  no terminal OP3, and coordinate/tensor round trips. Tests/docs only; automatic
  duplex choice, native serialization and end-to-end repair remain open.

### W238 — Reject unaccepted atomic optimizer endpoints

- Bring the Cartesian trial's completion checks into line with the collective
  driver: reject returned optimizer errors, inconsistent counts and final points
  that were never accepted. Preserve the original failure and separate accepted
  diagnostic; retain a legitimate unchanged start and explicit iteration caps.
- Successful schemas and force calculations remain unchanged. Five fail-before
  regressions, an unchanged-start control and installed validation cover the fix.

### W237 — View the local geometry proposal in its fixed source map

- Reuse the installed density inspector with the original saved checkpoint maps,
  explicit crystal image and separate coordinate/map labels. Keep mixed density
  support and Free-R inclusion visible; no candidate map or fit is implied.
- Evidence/docs and local visualizations only; no product behavior/schema change.

### W236 — Qualify matched receiving preparation without fitting

- Bind the saved local closure to its own native capture and complete image
  forces in two matched dry runs, preserving the exact six-atom mask and B/Q.
- Preserve parser/mask preparation failures and corrected input versions.
  Evidence/docs only; diffraction fits remain held for coordinator scheduling.

### W235 — Demonstrate constrained local symmetry closure

- Record one complete native geometry trial using Cedar's installed image-force
  runtime and the existing Willow masked driver. Six atoms close the original
  connection while all rings/856 other atoms and B/Q remain fixed.
- Keep the iteration cap, residual torsions and untested diffraction receiving
  explicit. Evidence/docs and a local visual checkout only; no product default,
  API/schema change or generated crystallographic data in Git.

### W234 — Retain boundary strain when judging a closed connection

- Record a six-atom donor graft that closes the symmetry seam but strains its
  fixed-sugar bonds. Keep the diagnostic candidate separate from accepted
  geometry and require local boundary forces in the next constrained trial.
- Evidence/docs only; no runtime, schema or default change. Generated coordinates
  remain local; no new native fit or full-suite repeat.

### W233 — Compare stacking through declared state correspondence

- Carry opt-in stacking descriptors through the existing before/after helical
  comparison. Keep directed adjacency, explicit strand mapping and per-metric
  missing values; never bridge unmatched steps or hide the intact strand.
- Preserve default reports and signed-twist arithmetic. The new optional report
  fields use ordinary candidate-minus-reference differences, not contact or
  acceptance scores. No CLI, dependency, force or migration change.

### W232 — Bind a conservative connecting-backbone candidate window

- Bind six exact backbone atoms and 856 held atoms to the real numbered child,
  ancestor and authenticated native support. Preserve source identities and
  explicit sugar-boundary checks; no displaced model or native run.
- Evidence/docs only. A descendant is not relabelled as a preparation; complete
  symmetry-force restart and physical narrow-window feasibility remain open.

### W231 — Preserve crossover geometry when scoping seam repair

- Record independent source/image measurements distinguishing the declared
  central covalent seam from an ordinary stacked duplex step. Keep outer
  junction mobility unresolved; prefer a bounded backbone-only proposal before
  releasing whole pairs. Evidence/docs only, no runtime or schema change.

### W230 — Read internal stacking through existing canonical frames

- Opt into same-strand ring-plane angle, centroid spacing and lateral offset in
  the helical reader. Keep signed twist and within-pair geometry separate;
  missing frames/breaks remain explicit, with independent strand coverage.
- Preserve default reports and existing frame/fit policy. Descriptors do not
  infer contacts, measure overlap, score energy or authorize motion/refinement.
- Existing API gains one optional boolean and an opt-in report section; no CLI,
  dependency/default change or report migration. Raw science remains local.

- Clarify internal stacking recovery as an explicit placement/recovery gate:
  distinguish paired-base coplanarity from neighbouring-step orientation,
  spacing, overlap and twist. Planning/docs only; no new run or runtime change.

### W229 — Bind the next wider-window experiment to real route scope

- Record that the current 205-atom core already fills its only declared
  two-fixed-flank interval; a larger pair cap cannot supply missing neighbours.
- Require a newly declared source/image/junction scope before wider placement.
  Evidence/docs only; no coordinates, native run, runtime or schema change.

### W228 — Cross-check Cedar's registered symmetry-connection reader

- Independently replay the shared source-frame graph adapter on the canonical
  scaffold and original numbered checkpoint; preserve intended connectivity,
  measured image geometry and actually printed native restraints separately.
- Evidence/docs only in Willow: no force, coordinate, runtime, schema or default
  change; generated crystallographic inputs and review receipts remain local.

### W227 — Keep a core measurement fixed while the editable window expands

- Add optional `measurement_indices` to the existing displacement summary;
  measure a declared movable subset while validating the complete motion mask.
- Preserve default reports and all bounds/fixed-atom checks. Explicit subset
  reports retain the whole motion index list; weights follow measurement order.
- No motion, force, native lifecycle, CLI or default change. No report migration
  or new experimental recovery claim; generated science remains local.

### W226 — Bound native collective-motion trials explicitly

- Add a six-parameter trial driver beside the unchanged Cartesian API, using
  source-bound motion and caller-qualified native callbacks.
- Retain physical units, exact prescribed points, hard evaluation limits,
  accepted/rejected step distinctions, derivative audits, optimizer source pins
  and baseline restoration; preserve capped/failed outcomes without adoption.
- Add a detached report schema; no coordinate writer, PDB-rounding claim,
  CLI/default/dependency change or migration of existing reports.

### W222–W225 — Qualify staged recovery of a large synthetic perturbation

- Qualify the existing live corrected collective force callback, then record a
  capped six-parameter geometry warm-start and one matched receiving refinement.
- Preserve the failed direct comparison, all source chemistry/data, successful
  sugar retention and remaining written bond/angle outliers; no R-only acceptance.
- Add a necessary fixed-flank path-length calculation to the planning evidence,
  explicitly separate from calibrated DNA geometry and centerline measurements.
- Evidence/docs only; no runtime/schema/default/dependency change or migration.
  Generated coordinates, diffraction and local inspection files remain out of Git.

### W220–W221 — Distinguish raw diagnostic and corrected collective forces

- Preserve whole-residue sugar geometry along five frozen stress-path poses;
  record stretched connections and 24 failed raw derivative comparisons.
- Reuse Cedar's existing plane correction to explain all 24 differences with
  unchanged energy/tolerances. Actual refinement already uses that owner.
- Evidence/docs only; no force patch, runtime/schema/default/dependency change
  or migration. Local science remains excluded from Git.

- Record the investigator's editable 5W6W central-strand covalent default,
  with construct-specific nick overrides, endpoint remapping and a reference
  to Cedar's canonical chemistry guide. Keep image evidence separate from intent;
  no native activation or retrospective chemistry change.

### W219 — Preserve a failed 10 Å centroid recovery stress test

- Test one explicitly measured 10 Å selected-region centroid perturbation with
  fixed flanks and original native chemistry/data; record the much larger
  17.857 Å maximum atom displacement and severely stretched starting links.
- Preserve the completed recovery's sugar inversion, large bond/angle errors,
  remaining displacement and high final R statistics. No accepted closure or retry.
- Evidence/docs only; the separate centerline target remains open. No runtime,
  schema, defaults, dependencies or migration changes; science stays local.

### W218 — Distinguish region-centroid, RMS and maximum atom displacement

- Add a read-only displacement summary to the existing coordinate mask with
  explicit indices/positive weights and preserved fixed-atom/bound checks.
- Keep centroid cancellation distinct from individual motion; do not infer
  alignment, atom correspondence, crystal images, masses or a helix centerline.
- Existing endpoint/preview/native formats and behavior remain unchanged. No
  dependency, CLI/default or migration changes; 310 source/310 relocated
  installed tests and exact saved-endpoint checks qualify the new method.

### W217 — Verify maintained shoulder seeds in native recovery

- Complete one matched preflight/five-cycle recovery using installed W216 seeds,
  original source chemistry, fixed surroundings and unchanged work/Free data.
- Reproduce the prior local phosphate repair after saved-PDB rounding; all four
  bonds and six P-centered angles at each repaired site remain within two native
  sigmas. Preserve synthetic-only and whole-model limitations.
- Evidence/docs only; no runtime/default/schema/dependency changes or migration.
  Scientific inputs and results remain local.

### W216 — Propose explicit local phosphate-shoulder alternatives

- Add a source-bound canonical P–O5′–C5′–C4′ proposal with fixed P/C4′ and
  caller-chosen congruent branch/axial rotation. No score or automatic selection.
- Reuse exact endpoint/mask checks; preserve fixed atoms/metadata and local
  sugar handedness before and after PDB rounding. Unsupported local identities,
  hydrogens, tensors, degenerate frames and excessive displacement refuse.
- Add a detached proposal report; existing whole-pair/ordinary schemas, CLI,
  dependencies and defaults remain unchanged. No migration or motion admission.
- Qualify source and relocated installation (247 tests each) and replay 48
  historical states within saved-PDB precision. Science remains local.

### W214/W215 — Bind a real dictionary-only geometry parent

- Bind the unchanged real X11_22 PostMR checkpoint and original observations;
  preserve the distinction between genuine ancestry and missing motion intent.
- Add explicit `cif-typed-native-dictionary-parent-v1` to the existing native
  input binder. It accepts authenticated controls with no invented restraints;
  the default literal policy still requires compiled restraints.
- Preserve parent/source hashes, four reader controls, detached snapshots and
  role checks. No CLI/default/dependency/schema migration or ordinary activation.
- Validate source and relocated installation (225 tests each), real source
  binding and Phenix Python 3.11 compatibility. Scientific artifacts stay local.

### W209–W213 — Diagnose, recover and trace local backbone alternatives

- Record native chemical-energy paths and 48 frozen intrinsic local-chain
  alternatives, scored with 7,165 original work amplitudes and 389 Free excluded.
  A11 improves both declared scores; A14 retains a chemistry/data tradeoff.
- Preserve local/boundary lengths and sugar handedness in the proposed seeds; retain derivative,
  earlier failed-attempt and synthetic-data limitations. Matched recovery
  is separately declared and completed, with no automatic selection.
- Four matched five-cycle arms show both intrinsic phosphate-shoulder seeds
  surviving refinement, with original data, chemistry and fixed context retained;
  residual geometry and synthetic-only scope remain explicit. All four bonds
  and six angles at each repaired phosphate are within two native sigmas.
- Trace exact same-parent registered motion and typed source, while refusing to
  invent missing campaign checkpoint ancestry or an ordinary typed-parent role.
- Evidence/documentation only: no runtime/schema/default/dependency changes or
  migration. Scientific data stays local; no full-suite or new install claim.

### W208 — Maintain the source-bound parent builder

- Add an explicit opt-in builder beside the existing W200 preparation context.
  It composes Cedar source chemistry/topology with trusted native snapshots and
  the coordinate writer; it owns no native hooks, files, process or dispatch.
- Require original native bytes and source MATCH before transfer; retain exact
  protected state, geometry definitions and candidate diffraction. Any failure
  invalidates the builder; original exceptions propagate and the manager is discarded.
- Old APIs/defaults and execution policies remain unchanged. Native success/failure
  and relocated-install qualification are recorded in the current handoff.

### W207 — Record larger fixed-flank recovery and its remaining defects

- Saved-map inspection (46 checks) distinguishes strong A14 positive context
  from weak A11 atom-centred negative density despite poor local angles; no new
  fit or experimental threshold. Clarify 0.253 Å whole-region centroid motion
  versus 4.96 Å maximum atom motion and the unmeasured helix centerline.

- One4.96 Å maximum-atom perturbation and five-cycle synthetic recovery retain
  source chemistry,859 atoms and654 fixed surroundings.39 preflight/41 final
  cold checks pass; A11 phosphate-angle and A14 sugar-shoulder defects remain.
- Add a local three-model comparison and explicit future 10 Å centroid/5 Å
  centerline stress targets. These are distinct measurements, not attained claims.
- Documentation/evidence only; no runtime/schema/default changes, no migration.
  Generated scientific inputs and outputs remain local; no full-suite run.

### W206 — Bind the original native observation with preparation inputs

- Add opt-in `include_source_native=True` to the existing typed input binder;
  `NativePreparationInputs.source_native_json` carries exact declared original
  native-observation bytes. Default None and all earlier PHIL roles remain unchanged.
- Require one source role, the declared anchor/path, non-aliasing, exact size/hash
  and stable repeated source reads. Cedar still validates chemistry and the byte
  pin at use; the bundle grants no runtime, locking or storage authority.
- 191 focused source/191 relocated installed tests pass. Sixteen real-source
  checks each in source/installed Python 3.12 and Phenix Python 3.11 agree after
  original temporary input/build/install paths are gone. No native run or schema,
  CLI, dependency/default change; old callers need no migration.

### W205 — Join source chemistry and candidate transfer

- Qualify C510 original source-definition/restraint agreement during the same
  W204 interpretation, with exact prepared geometry and candidate diffraction
  retained after movement. One dry-run and one pre-interpretation source refusal
  pass 72 cold checks; no refinement. Formal-charge limitations remain explicit.
- Documentation/qualification only; ordinary runtime authority, defaults and
  schemas remain unchanged. Scientific observations and inputs stay local.

### W204 — Compose installed parent interpretation and coordinate transfer

- Qualify Cedar C509 with W203 source binding and W200 transfer: 99 cold checks
  on one actual Phenix 2.2.1-6174 dry-run and one intentional pre-transfer failure.
  Exact prior geometry, atom mappings and candidate diffraction survive together.
- Record the initial import-only failure and remaining original-source chemical
  admission/lifetime gates. Documentation only; no refinement, runtime schema,
  dependency, default, migration or scientific acceptance change.

### Planned regional helicity model construction

- Record geometry-driven regional twist targets, smooth transitions, endpoint
  feasibility and shared backbone regularization in the existing helix plan and
  deferred roadmap. No implementation, runtime schema, dependency or default
  changes; current native-service integration stays next.

### W203 — Bind immutable native preparation source inputs

- Add an in-memory source binding through the existing trusted Cedar compiler
  and control readers. Pin the complete typed report and exact current parent;
  preserve ordered compiled PHIL bytes and separate original control PHIL bytes.
- Require all four authenticated False controls. Refuse role overlap, shadow
  settings, stale source/report bindings and changes during repeated owner reads.
  The detached frozen object is not chemical, motion or runtime authority.
- 175 focused source/175 relocated installed tests pass; the real typed source
  passes 14 cold checks identically in source/installed Python 3.12 and Phenix's
  Python 3.11. Original temporary input/install paths are gone. No native
  interpretation, refinement, dispatcher, disk schema or dependency change.

### W202 — Qualify typed reader controls and the shared live collector

- Reuse installed Cedar C507 atom/geometry collectors and the current topology
  reader in a source-bound native diagnostic. Retire the private collector copies
  from the new run; historical workers, execution policies and inputs stay intact.
- Explicitly change NCS=True from W200 to the authenticated source's False value
  and preserve all four control roles and retained-plane provenance. One actual
  Phenix 2.2.1-6174 dry-run plus one injected failure pass 84 cold checks, after
  12 source checks. Prepared state and candidate diffraction reproduce exactly.
- Willow documentation/qualification only; no refinement, new schema/default,
  complete chemical admission or maintained builder/ordinary dispatcher claim.
  Scientific evidence remains local. Eight roadmap checks cover documentation.

### W201 — Specify the separate geometry-parent execution role

- Record five cold controls against the existing execution owner: ordinary v3
  remains readable with unchanged helpers, while a geometry-only parent cannot
  be added as an untyped sidecar or unknown request field/policy.
- Propose a named opt-in versioned contract in existing human/machine docs.
  No new route is registered; old runtime policies, schemas and defaults stay
  unchanged. Shared native-builder/input integration requires owner agreement.
- Docs/planning only; zero native calls, no full-suite/install repeat or raw
  scientific payload in Git. Eight focused roadmap checks cover synchronization.

### W200 — Maintain one-shot parent geometry preparation

- Add an opt-in in-memory context around an explicitly qualified native builder:
  bind the initial candidate, verify source geometry before transferring candidate
  coordinates, and expose a result only after successful final verification.
- Reuse W198 mappings across changed native atom order. Refuse stale state,
  replaced managers, repeated/reentrant calls, false verifier returns and swallowed
  failures. Outer worker retains native binding cleanup and failed-model disposal.
- 160 focused source + 160 relocated installed tests; one actual Phenix
  2.2.1-6174 dry-run and one injected preparation failure pass 81 cold checks.
  Zero refinements; native/counted execution policies, CLI and schemas unchanged.
- Full-suite attempt was interrupted at the coordinated task-specific stop:
  446 passed, 15 skipped, 133 subtests; five process tests encountered sandbox
  denial of /bin/ps. No full-suite success is claimed and unrelated code was not
  changed. Scientific artifacts and test logs remain local.

### W199 — Check live parent preparation and failure cleanup

- Qualify the installed W198 coordinate handoff across candidate diffraction,
  parent-only interpretation and candidate restoration. Existing prepared state
  and diffraction reproduce exactly in one actual Phenix 2.2.1-6174 dry-run.
- Inject a separate preparation failure; retain the original error, restore
  bindings and discard the failed manager/process. 71 independent cold checks.
- Local diagnostic and documentation only; zero refinements, no product schema,
  runtime-policy or dependency change. Preserve the first startup failure and
  keep scientific payload out of Git. Maintained context remains the next step.

### W198 — Hand off endpoint coordinates in exact native atom order

- Extend the existing endpoint owner with a detached immutable mapping of an
  admitted source/candidate and explicit native role. Reuse Cedar's atom reader
  and share W188's bijection; carry the movable/fixed scope with both coordinate
  representations instead of assuming PDB and native indices are interchangeable.
- Refuse altered identities, missing/duplicate atoms, coordinate-role mismatch
  and changed endpoint bindings. Existing input order remains strict.
- 141 focused source and 141 relocated installed checks pass; nine actual saved
  native stages and altered-identity controls reproduce in Python 3.12/3.11.
  No native launch, file/execution schema, default, migration or new dependency.
  Native chemistry, crystal/ADPs, lifecycle and live application remain separate.

### W197 — Record native recovery with fixed end frames

- Compare fresh zero/signed interior proposals under the same explicit native
  policy, original synthetic reflections and fixed 654-atom context. Record
  strong boundary-bond recovery and the remaining local phosphate-angle cost.
- Three actual Phenix 2.2.1-6174 dry-runs and three five-cycle refinements pass
  74 dry/80 final cold checks. Preserve all atoms, phosphate intent and Free-R.
- Documentation and local scientific diagnostics only; no product API/schema,
  dependency, default or migration change. Ordinary native integration and full
  chemical/experimental acceptance remain open. Raw science stays out of Git.

### W196 — Replay registered interior pair motion with fixed flanks

- Extend the existing preview/replay/motion owner with additive schema-3 trials:
  explicit ordered antiparallel pairs, per-pair weights, a declared origin pair
  and fixed paired flanks on both sides. Reuse full-precision motion and the
  extended bond/angle/torsion audit; preserve schema-1/2 terminal behavior.
- Refuse route gaps, protected junctions, malformed weights and changed parents.
  This delivers a prospective initializer, not backbone closure or native repair.
- 155 focused source and 155 installed compatibility checks pass; three fresh
  5W6W zero/signed controls replay after relocation in their generating Python
  version. Cross-Python last-bit audit differences remain a strict refusal.

### W195 — Summarize declared regional twist without hiding gaps

- Add a bounded API on the existing twist reader: one explicit weight per step,
  raw step retention, coverage, signed arithmetic mean and signed bp/turn.
  Missing positive-weight steps, disjoint selections and ambiguous angular branches
  leave the regional mean unavailable; near-zero means retain no unstable repeat.
- Require a caller-declared mean-magnitude limit. No CLI/export layer, workflow
  change, new dependency or migration; existing reports remain unchanged.
- 136 focused source and 136 relocated installed checks pass; twelve saved-state
  summaries reproduce. Small regional means can conceal large local departures,
  so the next solving gate returns to local repair rather than another metric.

### W194 — Compare explicitly matched helix states

- Add a read-only API composing existing span/twist readers for two named models.
  Require explicit complete pair accounting and strand correspondence, preserve
  missing/changed sites, compare only actual matching adjacency and use signed
  wrap-safe twist changes. No inference from numbering or spatial proximity.
- New schema-1 comparison report with independently pinned states and raw values;
  default readers and CLI remain unchanged. No new dependency or migration.
- 113 focused source and 113 relocated installed checks pass. Five saved 5W6W
  comparisons reproduce from the installed package; 35 span changes independently
  agree with Gemmi. No new coordinates/refinement or scientific acceptance.

### W193 — Measure canonical simple step twist

- Add opt-in canonical ring-frame/simple-step twist to the shared paired-region
  reader and installed CLI, with an explicit ring-fit limit and existing optional
  Gemmi dependency. Preserve per-quantity missing and degenerate results.
- Bind frame atoms, fit quality, source bytes and convention. All 13 saved current
  3DNA reference steps reproduce at printed precision; 96 focused source and 96
  fresh relocated installed checks pass. Default phosphate reports are unchanged.
- New opt-in schema-1 regional report; no existing migration, coordinate changes,
  pair inference, axis-radius measurement, refinement or workflow activation.

### W192 — Qualify the simple-twist reference convention

- Preserve the original non-WC pilot failures and identify the author's required
  pair-normal orientation step. Seven corrected 1XVK steps match a fresh exact
  3DNA reference run; retain its small difference from the historical web table.
- Confirm the existing six-step 7SDG calculation independently without resolving
  its publication/input discrepancy. Update the shared plan and next gates.
- Documentation and local diagnostics only: no runtime, schema, coordinate,
  installation or workflow changes; generated reference outputs remain local.

### W191 — Measure declared paired phosphate spans

- Add a shared offline API and `python -m nasolve.helical_geometry` CLI for
  byte-pinned single-model PDBs and explicit identity-image paired regions.
  Preserve exact sites/components/conformers, logical order, flanks and breaks;
  report missing/ambiguous phosphates independently without filling gaps.
- Distinguish P–P distance and optional half-span from unmeasured axis radii and
  twist. No pair inference, chemistry change, movement or workflow activation.
- New schema-1 measurement report; existing APIs/reports need no migration.
  67 focused source and 67 fresh relocated installed checks pass; one public
  modified-site control reproduces the prior pilot. No new dependencies.

### W190 — Bind derived ordinary source connectivity

- Add an explicit trusted ordinary-model-context owner to both preparation
  readers. Bind derived canonical source intent separately from checked chemistry;
  preserve defaults and refuse missing frozen plans or mismatched model/context.
- Qualify 128 focused source and 128 relocated installed checks, plus real saved
  native topology and protected cold readback. No schema migration, native run,
  coordinate change, automatic pairing or motion admission.

### W189 — Preserve a local and remote geometry baseline before bending

- Reuse the maintained captured-geometry reader to record exact boundary scalars,
  local geometry and existing remote strain on the real canonical PostMR parent.
- Add a compact local scientific checkout; advance the source-intent integration
  step without introducing a target, new native run, runtime change or acceptance.

### W188 — Inspect native support around a proposed preparation window

- Add an opt-in read-only report binding an exact preparation, native capture and
  source-order atom window through existing Cedar readers. Preserve named crossing
  terms, both parallelity planes, proxy multiplicity and unavailable families.
- Keep inherited-file inclusion separate from effective-setting equivalence and
  missing pairing intent. No motion, chemical admission, selection or CLI default.
- Verify 117 focused source and 117 relocated installed checks; one actual
  fixed-coordinate canonical capture and protected installed cold replay pass.

### W186–W187 — Connect ordinary controls and audit real canonical ancestry

- Record Cedar's integrated opt-in reader-control handoff, focused source/install
  qualification and one fixed-coordinate native capture. Willow runtime is unchanged.
- Reopen a normal canonical PostMR root on a protected relocated copy, retaining
  the legacy initialization stop and separating real root metadata from missing
  chemical/compiled-restraint authority. No resolver, schema or default change.
- Advance the audited handoff/roadmap; raw science and local diagnostics stay out
  of Git. No new refinement, bend acceptance or full-suite qualification.

### W185 — Record independent matched-input review

- Verify the two saved PDU trial requests differ only by the declared plane and
  paths; retain the historical terminal fixture and separate native outcome review.
- Documentation/local read-only diagnostics; no code, schema or default changes.

### W184 — Compare surrounding DNA between completed plane trials

- Record the matched sibling coordinate shifts with explicit nearby/distant groups,
  exact input/frame binding and independent parsing; distinguish ring-relative
  tip heights from absolute movement. Ordinary motion gates remain open.
- Documentation/local analysis only; no product, schema, default, installation or
  new native execution change. Scientific coordinates and results stay local.

### W180–W183 — Record preparation progress and remaining owner/view boundaries

- Update the Willow handoff and audited roadmap for Cedar's typed reader-control
  artifact and opt-in ReadySet atom-name comparison, preserving legacy behavior.
- Record the public-entry refusal and exact frozen native dispatch diagnostic;
  specify the missing typed ordinary handoff before retained-chemistry motion.
- Retain P02 as open after the browser tool refused the existing local preview.
- Documentation only on Willow: no product/default/schema or installation change,
  new native run, scientific data publication or milestone closure.

### W179 — Capture original intent and isolate interpreter-control roles

- Record one fixed original-literal native capture and the existing compiler’s
  exact restraint conversion, including 15 binding and 14 mechanics checks.
- Preserve the producer refusal for interpreter-control PHIL and distinguish the
  diagnostic input partition from a supported artifact or ordinary parent.
- No product code/schema/default, installation, optimizer or motion-admission
  change; native scientific evidence remains local.

### W178 — Bind source-literal evidence without inventing ordinary authority

- Record the existing canonical source producer, exact compiled/native term
  readback, relocation and changed-input refusals; distinguish its source index
  basis from native-index admission and missing ordinary parent provenance.
- Update FT intent to the investigator-confirmed C/D crossover after the A21
  condition is verified. Direction-specific coordinate realization remains separate.
- Documentation/local diagnostics only: no installed-code, schema/default,
  motion-admission or refinement change; generated science remains local.

### W177 — Inspect authenticated preparation fields for the selected parent

- Record Hazel’s new investigator-declared B:7→B:1 periodic continuation,
  keeping reciprocal image direction, tentative C/D intent and native limits explicit.
- Add a read-only adapter for existing Cedar checked-publication results. Pin
  the selected preparation identity/model, report available or missing frozen
  model/restraint/compiler fields, and keep source and selected model hashes distinct.
- Explicit PostMR/preparation checkpoints are supported; refined descendants,
  chemical admission and motion remain separate. Standalone Willow requires an
  explicitly supplied trusted Cedar reader; no CLI, checkpoint schema, default
  refinement or legacy behavior changes.

### W176 — Capture the complete fixed-parent native interpretation

- Record one maintained full-monomer/policy capture and exact named-proxy
  comparison, including explicit NCS mapping policy and the prelaunch layout stop.
- Narrow ordinary integration to existing checked-publication/result readers;
  no installed-code, runtime schema/default or compatibility change, refinement
  or chemical acceptance. Private scientific captures remain outside Git.

### W175 — Check the moving region and untouched chemical context together

- Bind the existing private candidate/request to declared topology, supplied
  restraints and complete captured proxy partitions without another native run.
- Identify existing first-capture producers and the missing ordinary provenance
  join. Documentation/local diagnostics only; no new schema, hook or acceptance.

### W174 — Join checked motion to a frozen refinement request

- Add an opt-in read-only join to Cedar's existing request and restraint-adaptation
  readers. Bind parent/child identities, exact parent versus preview-candidate
  model roles, ordered inputs and separately generated round parameters.
- Refuse changed requests, selection or inputs; preserve relocation. Require
  installed shared readers or explicitly supplied trusted compatibility readers.
  No new executor, chemical admission, native hook, stored schema or default.

### W173 — Bind registered motion to a selected checkpoint

- Add a read-only checkpoint-aware preview loader using existing checkpoint,
  preview and endpoint owners. Verify the exact requested parent, inherited
  model/data/restraints/phases and protected candidate bytes before returning.
- A context digest permits a fresh dispatch-time read to detect changed
  selection, declarations or inputs. Require a saved anchored schema-2 registry;
  preserve existing APIs and current selection. No lock, native chemistry
  approval, installed retention hook, CLI/default or checkpoint-schema change.

### W172 — Require intended topology before retained-parent motion

- Record saved positive/unintended-bond controls and a live preparation gate that
  holds the legacy soft policy before coordinate transfer. A separately declared
  explicit-policy dry-run retains all intended links and supplied restraints
  through a small prospectively bound move.
- Preserve setup failures and scope limits. Documentation/local diagnostics only;
  no installed hook, schema/default, refinement or automatic adoption change.

### Visualization preference

- Add `camera ortho` to the shared defaults and Python snippet for newly
  generated ChimeraX scripts. Preserve historical checkouts.

### W171 — Bind a saved bend to the current parent snapshot

- Add optional `parent_model_bytes` to `load_bend_motion`. Exact current-parent
  bytes must match the pinned preview source before the existing unrounded
  motion is returned; changed coordinates, B/Q, identity or metadata are refused.
- Preserve the existing call and return shape when the option is omitted. The
  strict endpoint auditor still owns candidate-byte and tensor policy; checkpoint
  identity, dispatch freshness and retained-chemistry execution remain separate.
- No CLI, artifact schema, native preparation/refinement or default-policy change.

### W170 — Inspect remaining backbone distortion in saved maps

- Complete the read-only B2/A13 map review and retain the distinction between
  ordinary density, signed residuals, common/own map σ and local geometry.
  Add a small PNG/SVG lab figure and matched-control table without another fit.
- Clarify that existing rigid/tapered motion does not supply a qualified
  two-donor base/sugar opening with closed flanking polymer junctions.
- Identify the existing saved-motion and full-precision diagnostic request
  owners for the next integration; no duplicate helper or new experiment.
- Record Alder's connected-region inspector as a planned dependency; no
  movement or combined-runtime qualification is implied.
- Update current human/machine milestones only; no product code, runtime
  schema/default, calibrated detector, new coefficients or accepted repair.

### W169 — Reuse existing coordinate-only admission checks

- Verify the current endpoint and recipe owners on the real displaced input and
  deliberately changed B/Q, protected coordinates, identities/order and frame.
  Source and existing installed readbacks agree; no duplicate guard is added.
- Correct the next integration step and preserve the full-precision/prospective
  binding limit. Documentation/local diagnostics only; generic rebinding,
  product code, runtime schemas/defaults and installation behavior are unchanged.

### W168 — Retain parent chemistry through child diffraction and recovery

- Record the actual native interpretation order, two qualified dry-runs and one
  five-cycle synthetic recovery with retained source links at the ordinary cutoff.
  Report remaining local angle strain and the small, non-identical control delta.
- Add a local four-model inspection packet; update existing human/machine
  milestones and the strict admission plan. Confirm cluster architecture with
  Hazel and route regional helix measurements to Cedar's shared Q15 owner.
- Diagnostics and documentation only: no installed hook, schema/default,
  migration or accepted experimental repair; generated science stays local.

### W167 — Align planned cluster placement and DNA accommodation

- Clarify with Hazel that preserving chemical identity and restraints permits
  coupled sugar/backbone coordinate movement; it does not freeze conformation.
- Record Alder/Willow/Cedar ownership for intact-cluster rigid-body placement,
  bounded DNA opening/closing, chemical geometry retention and matched recovery.
  Separate cluster coordination from a linear single-bridge hypothesis and
  local donor/sugar spans from a general helix-width claim.
- Extend human/machine intent and milestone planning only; no new fit, runtime
  behavior, schema/default, dependency or installed-code change.

### W166 — Retain known topology in a transported native geometry manager

- Record the bounded canonical same-ASU parent-manager diagnostic: stretched
  coordinates retain the known bond, flank angles and exclusions at the default
  interpretation cutoff, matching independently prepared control forces.
- Document exact atom-identity mapping, native preparation reordering and the
  remaining pre-fmodel/execution integration gate. Local diagnostic and docs only;
  no installed code, schema, default, migration or automatic acceptance change.

### W165 — Plan the default backbone-fit check

- Record the user-confirmed high-Rfree/difference-density review trigger and
  default-on check intent, keeping detection, permission to try a bend and
  adoption separate. Route calibration through S06, inspection through S07 and
  bounded campaign use through S08.
- Planning only: no operational threshold, runtime flag, automatic displacement,
  schema/default implementation or scientific acceptance change.

### W162–W164 — Record larger backbone recovery and its boundaries

- Preserve the bounded actual-state capture/profile result, including its
  data-only derivative limit and historical torsion-field omission. No numerical
  policy change or repeated optimization sweep follows.
- Record larger signed backbone recovery, a held missing-link preparation,
  a matched continuation and remaining local distortion despite low synthetic
  Rfree. Add a small local Python/ChimeraX inspection packet and define the next
  parent-derived topology retention contract through existing owners.
- Update human/machine milestone evidence and inspection preferences, including
  grey-background, silhouette-on, soft-lighting and thin nucleic-ring defaults
  for future ChimeraX scripts. Product
  code, runtime schemas, defaults and installation behavior are unchanged;
  raw science stays local and no global repair milestone is closed.

### W161 — Resolve local recovery context before another fit

- Audit saved residue/geometry/map changes and the native weight-screen fallback,
  reusing the completed C395/C396 diagnosis without a new selector experiment.
  Add one posthoc A9–11 view to the existing local recovery packet.
- Record actual-state/parallelity admission requirements for a future bounded
  backbone profile. No refinement, runtime/schema or policy change; data stay local.

### W160 — Qualify bounded model-assisted density controls

- Complete the noiseless correct-model/position/B panel through the native map
  owner, retaining common-scale ambiguity and numerical amplification by a
  near-zero map's own σ. Independent cold readback and a compact figure pass.
- Update milestone scope and next work without a detector, motion inference,
  runtime/schema change or raw-data publication; noisy calibration remains open.

### W159 — Audit ordinary recovery against the experimental baseline

- Record one complete same-source ordinary-recipe diagnostic: retained molecular
  content and data/Free, unresolved drift and phosphate density, explicit coupled
  protocol changes and Free-dependent weight selection. Ordinary PostMR ancestry
  remains unqualified; no repair acceptance or opposite-start expansion.
- Publish evidence pointers and a small local coordinate/density inspection packet.
  Runtime, schemas and install behavior are unchanged; raw science stays local.

### W158 — Plan discriminating recovery and density controls

- Specify the next matched protocol comparison and separate model-assisted
  density panel, preserving ordinary parent/restraint ownership, effective data
  membership and post-recovery interpretation. Close duplicate experiment queues.
- Planning/docs only; no execution, runtime/schema/default, migration or install
  change. Existing scientific evidence stays local and milestone status is unchanged.

### W157 — Read recovery histories by native stage

- Bind saved scaling/coordinate stages, iteration budgets and effective counts
  to the existing experimental report. Preserve the distinction between stage
  totals and independently audited endpoint reflection membership.
- Saved-data analysis/docs only; no new refinement, parser/schema/default or
  installation change. No raw scientific artifacts committed.

### W156 — Distinguish initial deformation from refinement recovery

- Carry explicit structural intent and the user's post-recovery 0.30 review gate
  into human/machine planning: worse final Rfree needs map review even below the
  gate; higher values trigger named structural checks with other causes retained.

- Record the user-requested recovery window: early poor Rfree alone must not
  reject a deformation. Preserve raw, smoothed and post-Phenix trajectories,
  matched budgets and unresolved outcomes without Rfree-driven retuning.
- Planning and milestone criteria only; no runtime/schema/default changes,
  new refinement, migration or scientific acceptance.

### W155 — Preserve density-attribution counterexamples

- Record future correlation/omit-map qualifications from the installed Phenix
  source and official documentation; explicitly distinguish X-ray scattering,
  frame/ADP handling and solvent omission from causal or bias-free evidence.

- Record prescribed coordinate, occupancy and B-factor scattering errors that
  each produce negative modeled-phosphorus density, without fitting or claiming
  experimental attribution. Preserve the original missing version-API capture
  and separate identity supplement explicitly.
- Update the density gate and small local science report; no detector, runtime,
  schema, installation or acceptance-policy changes, and no raw science committed.

### W153–W154 — Experimental control and independent density-source labels

- Retain a cold movement/geometry supplement: reference drift is predominantly
  internal, with broad geometry changes rather than causal attribution to one
  restraint family. No aligned coordinates, new fit or runtime change.

- Record the mixed deposited-5W6W result, native adaptive filtering, common-HKL
  endpoint arithmetic and saved density inspection. Preserve original observations,
  Free membership and failed diagnostics; no new acceptance/weight policy or
  scientific payload is committed.

- Allow the offline inspector to name its two density sources independently of
  the two coordinate states, so a fixed control map is not labelled as if it came
  from a displaced model. Existing calls retain their model-label defaults.
- No coordinate, map, sampling, provenance or checkpoint policy changes; the
  optional presentation argument needs no existing scene migration.

### W152 — Qualify independent opposite-direction backbone recovery

- Record deposited 5W6W opposite displacements and matched no-op refinement,
  independent coordinate/geometry review and the exact stacking scope. Close the
  bounded idealized-data subgate while retaining experimental/general-repair limits.
- Preserve a small local actual-coordinate inspection and indexed native evidence;
  no runtime, schema, compatibility or migration changes, and no raw data committed.

### W150–W151 — Qualify shared inspection and reference interpretation

- Preserve the temporary receiving-owner composition, focused/source-free install
  and exact saved-science/native-preview evidence without claiming active adoption
  or a fresh combined full-suite pass.
- Bind the 8D93 B107/B111 numbering jump to deposited polymer adjacency, keeping
  reference deformation and existing phosphate-angle defects explicit. Update
  the next independent local no-op/bending gate; no runtime or scientific policy
  changes on the active Willow branch and no raw scientific payload committed.

### W149 — Package the shared density inspection renderer

- Extract the approved offline two-state display into an installed HTML resource
  and a bounded Python rendering API. Preserve lighting, Paper/Slate themes,
  independent map/model selection, contour controls and residual fading.
- Accept caller-supplied labels and explicit source/frame notes; display missing
  maps as unavailable. Validate display geometry before creating an output and
  refuse overwriting an existing file. Bound both the local camera envelope and
  generated contour-band work, including mesh geometry. No native reader, map generation, fitting,
  source authentication, checkpoint selection or CLI activation is added.

### W148 — Qualify one matching-data backbone recovery control

- Record the frozen canonical displacement, matching synthetic diffraction, native
  recovery, local geometry and independent review, with explicit imperfect-source
  and idealized-data limits. Preserve the four-model local inspection and archive.
- Update human/machine milestones without closing general repair or density
  calibration. Documentation and private scientific evidence only; no runtime,
  schema, CLI, installation or default-policy change.

### W147 — Share exact native coefficient selection and descriptive headers

- Extract the existing exact complex-array label selector for shared inspection;
  retain missing/duplicate refusals and return the original native array.
- Describe explicit labels, cell and space-group/operator headers separately from
  generation policy and model/frame proof. No file finder, new reader, launcher,
  FFT, fitting or numerical-policy change is added by these helpers.

### W146 — Pin the files in a read-only inspection snapshot

- Add `model_inspection.inspect_model_map` over the existing view and anchored
  reference owners. It measures selected model/map/support file hashes and sizes,
  carries W145 ancestry, and rechecks selection and artifacts before returning.
- Preserve explicit external paths with an honest reference-scope label. Keep
  generation/frame evidence unassessed; a newly measured legacy hash does not
  retroactively authenticate a producer. No writes, launches, selection or map
  calculation; existing run/checkpoint schemas and CLI behavior are unchanged.

### W145 — Expose the selected map's stage and checkpoint ancestry

- Add optional, keyword-only `ViewProfile.map_origin` with the selected map's
  stage, associated refinement checkpoint and ordered consuming checkpoints.
  The existing resolver carries this identity without parsing display labels.
- Preserve Coot paths, labels, checksum/observation refusals and positional API
  compatibility, including legacy maps whose ancestor model is unavailable.
  This is selection provenance, not proof of generating XYZ/ADPs, coefficient
  policy or frame equivalence. No map generation, schema migration or GUI launch.

### W144 — Bind saved density to the inspected frame

- Close the separate C406 source gate: 12,043 tests +293 subtests pass, with
  two expected native opt-in skips; preserve old-map-owner compatibility and
  archive receipts before retiring only owned source/test scratch.
- Verify the real ordinary checkpoint/diagnostic map join, inherited-map labels,
  relocation and rejection of substituted bytes or changed observations.
- Measure symmetry-image interpolation differences and compose existing complete
  frame transport with the shared sampler to preserve source-query consistency.
- Record explicit remaining generation/origin/calibration gates. Read-only local
  science and documentation only; no runtime/schema/default or acceptance change.

### W143 — Make backbone density inspectable in 3D

- Record the local, self-contained backbone view: real density surfaces, fixed
  frame/camera, independent model/map selection, true-scale movement and solid
  depth-tested atoms. Preserve Hazel's complementary residue/metal view.
- Add a local Paper/Slate graphics study with soft lighting, genuine difference
  contour choices and optional distance fading. These controls affect display,
  not map values, noise classification or scientific acceptance.
- The user confirmed v1 rotation and reviewed v2. The revised view defaults to
  Slate, offers stronger Paper contours, independent map contour levels through
  6σ (difference default 3.5σ), and a contrast control; 16 offline contracts pass.
  The user approved v3 and selected it as the shared NASolve dynamic inspector
  direction across stages/campaign review; main architecture, user and GUI docs
  record the planned reuse. No maintained runtime/schema/install changes;
  derived scientific payloads remain local and excluded from Git.

### W142 — Close shared qualification and map the density boundary

- Close C402 and Alder full-suite evidence at their exact pins; retain corrected
  installed-fixture failures and independent sampler checks. Final C404 completes
  with 12,032 tests +293 subtests passing and two expected native opt-in skips.
- Record existing map/checkpoint owners, missing coefficient-generation evidence
  and reader-specific frame representation. Plan one shared read-only adapter;
  no duplicate reader, density detector or numerical-policy change is added.
- Archive receipts and retire only proven-owned software/test scratch. Scientific
  data stay local; runtime schemas, CLI defaults and migration are unchanged.

### W141 — Qualify shared periodic grid sampling

- Independently qualify Alder's extracted sampler against every saved W140 map
  sample in relocated package and native bare-import modes, preserving exact
  arithmetic, old policies and receipt compatibility.
- Record the shared-owner integration boundary and a reproducible scientific
  figure. No Willow runtime dependency, detector, threshold, new coefficients,
  refinement policy or checkpoint selection is added; W142 closes full Alder coverage.

### W140 — Audit backbone response and saved density

- Measure existing native sugar/phosphate/glycosidic supports around the matched
  sticky-end improvement, independently checking printed geometry and torsions.
- Bind and sample saved ordinary ML maps without new refinement; retain signed
  own/common-position evidence, Free-R inclusion and occupancy/ADP alternatives.
- Reuse the ChimeraX comparison with phosphate highlights. Consolidate duplicated
  roadmap delivery history and remove completed work from the next-action queue.
  Small R/clash changes are context, not automatic rejection thresholds.
- Documentation/local inspection only: no runtime, schema, CLI, numerical policy,
  automatic density threshold or scientific checkpoint selection change.

### W139 — Measure matched sticky-end benefit

- Record exact native/zero identity, passive full-control equivalence and common
  fourteen-pair endpoint measurements. Local pairing improves; Rwork and final
  clashes worsen, and both optimizations stop with line-search errors.
- Preserve the refused zero fixture and final-PDB statistics amendment; link the
  compact matched ChimeraX checkout. Documentation only; no numerical-policy,
  schema, migration or default changes. Keep the stable-objective sketch deferred
  under the shared execution queue, and retire only the qualified software scratch.

### W138 — Qualify the explicit longer coordinate control

- Record the 100-cap v8 candidate's full, installed and actual ordinary native
  qualification, preserving old payloads/defaults and failed setup evidence.
- Add a local five-file scientific inspection handoff: improved pair geometry,
  unchanged Rfree and worsened Rwork/bond RMS. Matched efficacy remains separate.
  Willow changes are documentation only; Rowan owns shared runtime integration.

### W137 — Audit actual-state derivatives and chemistry lineage

- Record independent FFT/direct derivative and original preparation-provenance
  checks; preserve failed setup attempts and non-acceptance limits.
- Stage the separately reviewed longer-control candidate with focused/installed
  evidence; full and native gates remain separate. No runtime source, default,
  schema or migration changes on Willow in this documentation update.

### W136 — Audit separate screening and normalization controls

- Record independent C396 source-bounded eligibility and A85 normalization audits;
  preserve worse-R and non-converged outcomes without activating private policies.
- Refresh the next steps for bending/local geometry after the bounded ordinary
  refinement integration; retain longer canonical controls and density gates.
- Documentation/local evidence only; no runtime, schema, compatibility or migration
  change, and no additional full suite is needed for this documentation update.

### W135 — Close frozen integration regression

- Record the clean C391 full run (11,983 tests +292 subtests, two existing native
  opt-in skips), exact dependency/source audit and C393 observer coexistence.
- Keep poorer pair/diffraction geometry distinct from local chemistry screens;
  queue the bounded longer-control and normalization-observation requirements.
- Record actual W-catalogue sequence/terminal inventory for B10 preparation;
  retain intentional-variant uncertainty and require explicit contact review.
- Retain C395 actual-trial source-membership audit and distinguish pooled RMS
  screening from energy, plus raw bending versus normalized refinement objectives.
- Condense the handoff while preserving detailed ledger evidence. Documentation
  only; no new runtime scope, default, schema or scientific acceptance.

### W134 — Qualify ordinary continuation and retain density boundaries

- Record the actual C391 ordinary descendant, immutable ancestry, exact earlier
  endpoint and final-state pair readback; preserve worse R factors and review status.
- Queue explicit map-generation/Free-R policy after inspecting current display-map
  coefficient membership. No density threshold, force policy or CLI change.
- Documentation and local evidence only; no source or artifact-schema migration.

### W133 — Audit actual final-state pair geometry

- Independently verify Cedar C391's explicit v7 capture and cold readback against
  actual completed writer state, exact old endpoint and unchanged counted lifetime.
- Record the separate descriptive kernel call, preserved old worker payloads,
  relocated installed/native evidence and ongoing complete regression scope.
- Willow documentation/evidence only; no force, CLI or scientific acceptance change.

### W132 — Record complete regression and resolve test prerequisites

- Preserve the failed C386 full run and exact same-source diagnostic reruns:
  all 46 failures resolve with process permissions and actual Git source metadata,
  including the exact installed NARestraints revision; no product fix or added skip.
- Keep failed full versus successful rerun scopes explicit. A final unfiltered
  integration run remains separate; this documentation does not claim a current
  uninterrupted full-suite pass or scientific acceptance.

### W131 — Read pair geometry independently of force-provider placement

- Add optional `topostitch_pair_geometry.review_pair_geometry`: join the existing
  complete recipe attribution, compiled declarations, exact native force-state
  observation and frozen provider coverage without launching Phenix.
- Report unweighted pair-distance/angle deviations and separate plane metrics,
  retain energy separately, and leave unmatched native terms explicitly unclassified.
- Keep frozen runtime helpers, ordinary defaults, selectors and CLI unchanged.
  This is a new descriptive report, not an operational schema migration or repair.
- Validation: 203 focused and relocated installed tests; 2,050 full tests +229
  subtests after preserving five sandbox process-inspection failures and repeating
  with appropriate permission. One 15.13s passive Phenix 2.2.1-6174 comparison and
  cold report/physical-arithmetic audit pass; no optimization or scientific approval.

### W130 — Audit chemistry and counted-pair coexistence

- Record C388 projection inheritance, older-reader refusal and matched native
  observer off/on controls with both zero and nonzero additive pair terms.
- Preserve the poor crystallographic statistics and distinction between exact
  within-pair state and only rounded PDB equality across provider arrangements.
- Willow documentation/evidence only; no numerical/helper, CLI or selector change.

### W129 — Separate force equivalence from geometry-summary equivalence

- Record a passive native comparison: equivalent complete intended forces at
  unchanged coordinates can still produce different native angle RMS when a
  restraint moves between native and additive providers.
- Preserve the tiny measured effect, unchanged standard-origin statistics and
  lack of any actual weight-selection or repair claim. Future classification must
  use semantic ownership rather than dropping every user-edited restraint.
- Willow docs/evidence only; no new optimizer, weighting policy or scientific inputs
  are committed. Full C386 validation continues as a separate gate.

### W128 — Audit ordinary counted-pair refinement

- Record Cedar C386's explicit bounded Python API through ordinary AutoRefine,
  original intent/frame preservation, pre-publication written-model proof and
  unselected REVIEW; existing ordinary settings remain byte-identical.
- Independently verify the installed/committed package, actual native control,
  label-only reflection staging and relocated cold reads. Full Cedar regression
  runs separately; no new structural improvement or user-facing option is claimed.
- Queue provider-independent geometry-statistic qualification before automatic
  weights. This Willow change is docs/evidence only; scientific artifacts stay local.

### W127 — Audit native-written-model checkpoint binding

- Record Cedar C385 explicit v6 output provenance: actual final-writer bytes/state
  must match the published usable checkpoint; historical v3/v4/v5 retain meaning.
- Verify the installed/committed package, complete native reproduction of C382,
  relocated cold reads and rejection of a checksum-valid previous output.
- Keep ordinary workflow activation and physical acceptance open. This Willow
  change is docs/evidence only; the scientific checkout and raw models stay local.

### W126 — Audit counted continuation and inherited restraint adaptation

- Record Cedar C382's registered same-intent continuation and C383's reuse of
  existing C278 input proof, with focused installed/source and native evidence.
- Distinguish modest PDB contact/plane improvement from worsening R stats and
  unselected REVIEW; no ordinary activation, current full-suite or repair claim.
- Consolidate the current handoff and next owner/frame/protocol boundary; adopt
  the shared local ScienceCheckouts policy and provide a small scientific view.
- Add the independently audited C384 follow-up: refuse intervening unrecorded
  refinements when inheriting pair intent; final-output association remains open.
- Willow documentation/evidence only; raw models/maps and reports stay local.

### W125 — Audit durable counted admission and native outcomes

- Record C381's saved intent, actual preflight, immutable admission and complete
  bounded refinement, with truthful refusal/final-writer failure and a guard
  against silently dropping pair intent in ordinary descendants.
- Independently verify relocated cold reads, exact prior prepared/final state,
  298 committed package files and unchanged native payload; reference 347
  installed focused tests +13 subtests. Willow documentation/evidence only.
- Positive descendant continuation, ordinary activation and physical repair
  remain open; no current full-suite or diffraction-benefit claim.

### W124 — Audit maintained package integration and refused admission

- Record Cedar C379's truthful preflight-success/admission-refusal outcome and
  C380's exact same-path Willow library integration with existing tests.
- Independently verify 36 upstream files, 296 installed source/resources and the
  qualified wheel; reference 887 relocated installed tests +13 subtests.
- Willow evidence/docs only: no new native/full-suite claim, positive counted
  admission, user-facing sticky-end activation or accepted repair.

### W123 — Attribute saved ordinary-refinement pair geometry

- Reuse existing native attribution on the exact W116 saved endpoints: 124 terms,
  14 pairs, modest selected-pair improvement and small retained-core changes.
- Preserve the failed initial-state reconstruction, distinguish serialized source
  and endpoint rounding, and retain no Rfree benefit or repair-acceptance claim.
- Evidence/docs only; no production code, schema, defaults or new refinement.

### W122 — Plan explicit sticky-end enforcement during refinement

- Queue an opt-in, general supported-model feature after durable execution and
  continuation integration: canonical full-pair enforcement first, separately
  qualified plane-only mismatch hypotheses next, before inference/large-bend repair.
- Record 8D93, independent 5W6W/DOHU and later 7R96 controls and honest geometry /
  diffraction acceptance. Planning only: no code, runtime schema, defaults or runs.

### W121 — Qualify the current joined Willow/Cedar installation

- Record one installed W118/C377 composition: 556 focused tests, six CLI entry
  points and 306 source/resource byte checks pass after source removal/relocation.
- Cross-reference Cedar's maintained one-cycle restraint lifetime, actual final-
  output failure recovery and a 343 KB frozen worker source set separately. No branch merge, production activation or repair
  acceptance; durable execution/admission and continuation remain next.

### W120 — Replay the complete cycle with stronger prepared-state ownership

- Qualify one complete original W116 full-recipe control with current W118/C375
  sources, stronger sealed preflight consumption and the existing final writer.
- Preserve exact final state, written physical records, R statistics, optimizer
  trace, counted score and original data/Free-R. Record 37.03s versus historical
  83.21s as one observed phase comparison, without a new scientific-benefit claim.
- No production code/schema/default change or accepted repaired structure.

### W119 — Qualify the stronger actual preflight-to-refinement boundary

- Record exact stronger prepared-state consumption at the genuine non-dry Phenix
  driver boundary, using a W118-rebound parent and the installed C375 consumer.
- Preserve original data/Free-R, one checked contribution call, explicit stop
  before optimization and truthful native `FAILED` evidence for that planned stop.
- Compact the current handoff; retain historical validation in existing ledgers.
  No production code/schema/default change, completed refinement or accepted stitch.

### W118 — Rebind unchanged pair intent to a compatible refined parent

- Add data-only `rebind_pair_recipe` in the existing recipe module. Preserve all
  frozen pair, image, purpose, library and restraint definitions; change only the
  source-model digest after checking both explicit model byte strings.
- Allow coordinate/displacement changes and equivalent group spelling; refuse
  changed atom order/identity, element, charge, occupancy, internal chain breaks
  or crystal frame. No regeneration, inference, files, schema or runtime authority.
- Qualify saved-parent replay and exact native compiler/energy/gradient agreement.
  Ordinary descendant execution still requires fresh preflight and lineage checks.

### W117 — Avoid repeated arithmetic for identical validated images

- Cancel equal full symmetry images directly inside pair coverage, retaining all
  validation and the existing exact arithmetic for distinct images. No cache,
  tolerance, schema, provider-selection or physical-objective change.
- Qualify exact old/new inventory and native target/gradient/count equality;
  retain mutation refusals, complete source tests and clean installation checks.
- Record the measured direct-call improvement separately from whole-refinement
  performance and scientific acceptance, which this patch does not establish.

### W116 — Qualify one bounded ordinary coordinate-refinement lifecycle

- Record three actual one-cycle controls through the existing native driver and
  writer. Zero-addition ownership reproduces the native-only endpoint exactly;
  the full recipe carries its 17 added terms through optimization and writing.
- Preserve sealed preflight selection, effective weights, iteration budget,
  original observations/Free-R, non-coordinate scattering and binding evidence.
- Retain the lack of diffraction improvement and measured checking overhead.
  No production runtime/default/schema change or accepted stitch.

### W115 — Observe actual ordinary preflight before admitting pair forces

- Qualify the installed shared prepared-state reader on the model returned by
  ordinary Phenix preprocessing: exact ordered atoms, original observations and
  Free-R, native inventory and frozen initial provider selection are retained.
- Preserve the initial MTZ/PDB cell-precision refusal and an explicit working-cell
  control. Do not widen the source-frame tolerance or silently rebuild images.
- Record source-model lineage and the next bounded lifecycle gate. No Willow
  runtime/API/schema change, optimization or accepted structural repair.

### W114 — Qualify shared direct-call ownership and source compatibility

- Record eight native lifecycle cases through the frozen Cedar counted owner:
  zero additions, provider-independent counts/weighting, select-all rebinding,
  scattering movement with stale hierarchy, exact restoration and fresh restart.
- Record the separate full-source W112/C366 baseline: 12,138 tests and 284 subtests
  pass; the opt-in native module skips. Preserve exact pins and unresolved doc conflicts.
- Advance the integration queue to existing runtime, copied reports and final
  writer boundaries. No Willow runtime/API/schema change or refinement activation.

### W113 — Freeze a fresh selected-pair contribution

- Add optional `NativePairContribution` in the existing recipe module. Construct
  a fresh compiler from exact model/packet inputs, preserve the frozen W108 provider
  selection and revalidate it against supplied current native declarations.
- Reuse the unchanged W109 evaluator, with finite full-gradient checks and an
  explicit four-family one-per-proxy count policy. Export the fixed helper-module
  closure for the existing loader; no callback, loader or persistent request schema.
- Narrow the shared admission proposal to one counted-contribution owner, with
  actual buffer ownership, hierarchy staleness and in-place normalization explicit.

### W112 — Observe hierarchy and native scattering state together

- Add an opt-in v2 native pair observation using the existing checksum-bound
  Cedar output-state readers, with separate hierarchy, scattering, fractional
  coordinate and actual-force coordinate fingerprints. Preserve default v1 output.
- Refuse inconsistent atom ordering, crystal context or state drift; record stale
  ADPs without synchronizing them. Native controls detect no-motion fractional
  round trips and preserve original energies/forces. No active guard or refinement
  behavior changes.

### W111 — Qualify local counted contributions and exact native restoration

- Record provider-invariant normalized targets/forces through actual model entry
  using the native counted-contribution hook in a local diagnostic adapter.
  Preserve explicit C331 refusal; no production adapter or runtime policy changes.
- Retain both failed attempts and the independent dual-coordinate restoration
  finding: hierarchy and fractional scattering state require distinct binding.
  Native derivative/composition controls pass after exact restoration, without
  relaxing thresholds; active owner and ordinary refinement remain open.

### W110 — Audit model-level normalization and active contribution requirements

- Demonstrate that moving unchanged terms between native and callback providers
  preserves raw forces but changes the model's normalization denominator.
  Retain this as an explicit production-weighting gate; change no runtime policy.
- Record the reviewed separate active-guard/lifetime proposal with Cedar, native
  buffer ownership, restart/restoration requirements and the counted-contribution
  seam still to qualify. Preserve C331's callback-free contract.

### W109 — Evaluate only frozen selected pair terms

- Add optional `NativePairRecipe.evaluate_terms`, validating the original packet,
  compiled binding and exact selected declarations on every call before using the
  existing proxies and shared kernel/gradient path. Empty subsets remain checked.
- Preserve full-recipe evaluation and compiler behavior. Qualify full/empty/subset
  and complement forces with native derivatives; no callback, exclusion or
  refinement activation is added.

### W108 — Select native and additive providers term by term

- Add optional read-only `select_pair_providers` using frozen requested/native
  inventories and existing exact-image coverage rules. Preserve native terms;
  select only missing requested supports, including incomplete individual pairs.
- Refuse duplicate coverage, conflicting score parameters and stale bindings.
  Return detached declarations and the existing coverage binding/review; do not
  activate forces, infer chemistry or change exclusions or refinement behavior.

### Documentation housekeeping — 2026-11-16

- Replace the stale October Pine opening and accumulated Willow session diary
  with a current branch-scoped handoff, validation pins and next integration gates.
- Refresh the documentation map and retain historical agent-link anchors.
  Runtime, schemas, dependencies and scientific artifacts are unchanged.

### W107 — Qualify native core plus explicit missing-pair arithmetic

- Record eight actual-model derivative controls with 107 ordinary native pair
  terms plus only 17 explicitly missing periodic terms. Complete coverage,
  native normalization and zero-callback invariance pass before/after selection.
- Preserve callback-aware policy, exclusion choice, frozen refinement lifecycle
  and scientific acceptance as separate gates. No production code or activation
  changes; retain bounded results and failed preparation/archive tooling locally.

### W106 — Observe native pair coverage without activation

- Add optional `observe_native_pair_terms` for complete bond, angle, planarity and
  parallelity inventories, with exact atom/image references and origin metadata.
  Reuse the checksum-bound Cedar callback-free policy owner before/after reading.
- Compare group membership with exact rationals across native denominator choices;
  retain full lattice offsets in declarations. Reject changed source ordering,
  policy, unsupported types, special positions and drift during observation.
- Preserve existing workers and refinement behavior. Document the native
  parallelity constructor's image limit and retain all diagnostic failures.

### W105 — Export the existing compiled pair recipe

- Add optional `describe_compiled_pair_terms` to the coverage module. Read live
  compiled proxy parameters and exact packet image roles, checking the original
  binding, atom membership, counts and Cartesian references before export.
- Preserve the existing compiler, workers and runtime behavior. This supplies
  requested-term declarations; actual-manager observation, exclusions and
  refinement activation remain separate qualification gates.

### W104 — Check explicit native/additive pair coverage

- Add the opt-in, read-only `review_pair_coverage` API. Bind declared inventories,
  atom/crystal/exclusion context and explicit providers; reject duplicate/missing
  coverage, target or image mismatches, stale context and unrequested additions.
- Preserve exact lattice translations and per-atom plane weights while comparing
  equivalent term orderings. No native observer, callback, exclusion mutation,
  refinement behavior or scientific approval is added; existing APIs stay unchanged.

### W103 — Audit native pair membership and exclusions

- Compare complete periodic-pair supports with actual native managers and ordinary
  core-pair PHIL. Record existing terms that must not be added twice, exclusion
  changes and their normalization effect. Preserve the initial diagnostic API
  failure and tiny reinterpretation drift; no force or runtime policy changes.

### W102 — Qualify actual model-entry pair arithmetic

- Verify complete pair targets/forces and native normalization through the actual
  model energy method, with explicit rebinding after all-atom selection. Eight
  derivative controls and twelve unsupported-setting controls pass. No automatic
  lifecycle, exclusion policy, refinement or scientific acceptance is enabled.

### W101 — Qualify existing pair-kernel composition

- Verify complete pair recipes under raw and globally Cedar-corrected native
  kernels: all four derivative controls pass with exact baseline targets/forces.
  No double-correction fix is needed. Preserve the initial ABI launcher failure;
  ordinary refinement lifecycle and scientific acceptance remain unqualified.

### W100 — Audit independent source-displaced controls

- Clarify the next ordinary-refinement integration gate with Cedar: reuse frozen
  round/final-writer owners and separately qualify complete periodic-pair forces,
  exclusions and normalization before matched density/refinement comparisons.
- Verify focused installed/relocated Willow + Cedar C338 compatibility, preserving
  package resources, legacy-reader pins and unresolved documentation conflicts.
  No actual merge, full combined suite or new native execution in this check.
- Audit all three actual-input-tether controls and endpoint observations. Pair
  forces preserve contacts better than native-only relaxation in the displaced
  control; nonconvergence, healthy drift and local packing/torsion tradeoffs remain.
  Verify the local archive and five inspection PDBs, retaining preparation history.
  No physical acceptance, runtime/schema change or scientific data release.

### W99 — Audit the complete full-window comparison

- Record matched full-window numerical controls and common native endpoint
  observations, preserving iteration limits, reference bias, rounding sensitivity
  and individual packing/torsion regressions. Local archive and inspection PDBs
  are verified; no scientific acceptance, runtime change or data release.

### Geotest final alignment gate

- Bind the named geotest seeds through read-only historical receipts and
  checkpoint hashes, retaining X11_18's review/current-checkpoint distinction
  and input/model symmetry-setting lineage. Private inventory stays local.

- Add the altered-arm geotest family (X11_18 in P4_3, X11_22 and a panel to be
  frozen) as the final TopoStitch end-to-end demonstration. Require coupled
  bend/rise/twist/backbone relaxation and intended contacts that survive matched
  refinement with geometry, density and human review. Planning only; no new
  runtime, schema, scientific run or data release.

### Publication demonstration planning

- Record the requested A2T7 rotation, recut-with-bending, standard-data/DOHU and
  metal-data demonstrations in the shared campaign roadmap, linked from the
  documentation index and current handoff. Planning only; no runtime or data release.

### W98 — Forward declared starts through captured native trials

- Record user-requested local inspection PDBs and a replayed cut viewer from
  existing evidence; these are visual diagnostics with unchanged scientific status.

- Add optional `initial_displacements` to the captured-objective Python API.
  Freeze and validate the 3N vector before job allocation, including the explicit
  movement mask's atom count and radial limit; require an opted-in trial.
- Reuse the existing atomic trial, original model/tether and derivative/budget
  policy. Retain the vector in the immutable request and original trial failures.
  Default calls and worker text remain unchanged; no new CLI or adoption policy.
- Qualify the installed guarded path with bounded paired-step trials and
  per-contact/native/packing observations. Preserve iteration limits, reference
  tether bias and the interrupted full-window attempt; no physical repair claim.


### W97 — Carry the explicit policy guard into captured diagnostics

- Add `guard_live_policy=False` to the captured-objective Python API. Opt-in
  requires the qualified Cedar guard/profile, stages both with tracked hashes,
  and freezes a new baseline after authenticated fresh-context comparison.
- Retain a model/capture-bound `live-policy.json` observation and verify its
  identity/digest against the child binding before accepting a successful job.
  Legacy worker bytes and default request/report shapes remain unchanged.
- Qualify installed, relocated execution on the retained public-DNA case with
  original input paths absent and exact guarded/unguarded values and gradients.
  No optimization, refinement, edited model or automatic adoption is enabled.

### W96 — Bind the optional shared native policy guard

- Let `NativeMaskedObjective` accept an explicit trusted live-policy owner and
  expected snapshot together. Freeze the baseline, check before native/static
  work and after evaluation, and record owner/profile provenance when opted in.
- Reject hidden/mid-call policy drift while allowing native neighbor rebuilding;
  preserve existing native failures and default binding/result shapes.
- Qualify the direct consumer against Cedar C331 with focused/full/install and
  bounded actual Phenix controls. Captured workers and campaign defaults are
  unchanged; no automatic guard activation or geometry acceptance is added.

### W95 — Prepare the shared guard integration boundary

- Specify the optional objective consumer, native/static check ordering, frozen
  baseline and error semantics, exact call options and installed profile checks.
- Keep Cedar qualification, direct integration and captured-worker adoption
  distinct. Documentation only; no runtime, schema or default change.

### W94 — Compile explicit molecular rotations about a Cartesian pivot

- Add a checked pivot constructor to the existing rigid image owner, retaining
  inverse, tensor and gradient transport; reuse it for preview ANISOU handling.
  Existing centered PDB coordinate rounding, artifact schemas and defaults remain.
- Correct the future asymmetric-triangle experiment to start after PostMR and
  first refinement without rerunning MR. The missing third local AlphaFold model
  is optional follow-up. Shared Cedar live-policy integration remains gated.

### W93 — Queue blunt-contact and asymmetric-orientation experiments

- Specify density-aware single-base blunt stacking without mandatory backbone
  alignment, and an opt-in three-orientation campaign with independent bending,
  matched data/Free-R and explicit ambiguous/duplicate/failed outcomes.
- Add public controls and a private inventory gate to the existing roadmap.
  Planning only: no new CLI, artifact schema, runtime behavior or solve.

### W92 — Specify the shared live-policy guard boundary

- Record the proposed Cedar owner/Willow consumer contract, including hidden
  parameter changes, actual evaluation options and legitimate neighbor rebuilds.
- Close W92 as a recorded contract and gate W93 on Cedar owner qualification
  before optional Willow integration. Condense the handoff to current results.
  Documentation only; no runtime, schema or default change.

### W91 — Compare staged atomic starts and clarify shared native-policy work

- Record matched cold/coarse-seeded atomic diagnostics: retained failures,
  independent derivative/geometry observations and no demonstrated seed benefit.
- Separate the missing live nonbonded-policy guard from Cedar Q06 chemistry
  survival. Evidence and documentation only; no defaults, schema or model changes.

### W90 — Accept explicit diagnostic starts for atomic trials

- Allow a frozen displacement start in the existing bounded atomic trial, retaining
  the original source, tether, initial/endpoint audits and failure/stopping policy.
- Refuse an insufficient remaining evaluation budget before launching work.
  Default zero starts remain unchanged; explicit starts add initialization metadata.

### W89 — Record the numerical-resolution audit and atomic handoff boundary

- Preserve failed coarse trials while measuring their local step/score resolution.
- Define an explicit diagnostic-start role for subsequent atomic trials, without
  changing source/tether, stopping rules or scientific acceptance. Evidence only.

### W88 — Bind reusable motions to saved bend previews

- Compile atom-order masks, registered pair weights and pivots from an exactly
  pinned, replayed preview; reject changed inputs and unrounded bound violations.
- Bind workflow motions to exact source model bytes before native evaluation.
  Existing numerical callers, CLI behavior and saved schemas remain compatible.

### W87 — Preserve matched coarse-placement failures and endpoint evidence

- Record paired/core-only native trials and exact failed-last-accepted diagnostics
  under a common recipe, separating aggregate improvement from individual packing.
- Keep both line-search failures, original interpreter/import checks and scientific
  limits. Documentation only; no runtime, schema, migration or default changes.

### W86 — Add a bounded numerical motion view of the native objective

- Reuse the existing preview rotation kernel for an immutable, mask-bound
  tapered motion with analytical rotation/translation gradients.
- Expose that motion through the existing native/pair/tether evaluator while
  retaining Cartesian gradients, components and budgets. Existing previews,
  CLI defaults and saved schemas are unchanged; no optimizer or writer is added.

### W85 — Audit coarse bending against native gradients and rebuilt contacts

- Record local finite-difference checks of the existing tapered motion coupled
  to the authenticated native, pair and tether objective.
- Distinguish correct derivatives and stable rebuilt energies from individual
  packing improvement; no runtime, optimizer, model or schema changes.

### W84 — Verify the repaired installed Willow/Cedar composition

- Record focused installed checks of Cedar C325 historical-reader repair and
  saved TopoStitch frame/contact replay, retaining both package resources.
- Preserve the earlier full-suite failures and the distinction between a tested
  virtual composition and an actual merge. No runtime or schema changes.

### W83 — Separate scattering preservation from source scientific validity

- Record complete native special-position, partial/zero-occupancy and mixed-ADP
  controls with freshly constructed target symmetry tables and retained labels.
- Preserve the distinction between equivalent representatives and scientifically
  valid source content. No runtime, schema, model writer or refinement changes.

### W82 — Bind numerical frames to immutable saved previews

- Replay an explicitly pinned preview before compiling its complete source-order
  coordinate/tensor frame. Preserve exact atom identities and unchanged context
  atoms; check the compiled coordinates against the saved observation.
- Reject stale receipts and inputs changed during binding. This read-only API
  adds no packet schema, model writer, checkpoint adoption or external-edit import.


### W81 — Record combined validation and a narrower Pine integration candidate

- Pin a fresh combined Willow/Cedar installation for an unfiltered full audit;
  the full run records four failures, with source-test assumptions separated
  from a real installed historical-reader resource gap assigned to Cedar.
- Prefer evaluating one native computational frame with explicitly bound derived
  views before an in-engine adapter. Changed children and external edits need
  fresh checked binding; no runtime workflow or repair is enabled.

### W80 — Bind Cartesian tensors to the same frame as coordinates

- Add finite symmetric-tensor rotation and complete label/context-bound tensor
  transport in the existing coordinate core, retaining full reindexing and inverse
  mapping. Translation never acts on tensor components.
- Reuse that rotation in the existing ANISOU preview writer; retain PDB scaling,
  field rounding, source/anchor preservation and existing packet formats. This
  does not choose ADP flags, refine displacement parameters or enable ASU export.

### W79 — Audit native outlier and geometry-report coordinate frames

- Record an actual native statistics mismatch: an energy-only frame adapter can
  preserve scalar geometry while losing or substituting torsion-outlier identities.
- Qualify explicit coordinate remapping only in a local diagnostic. Preserve raw
  report differences and narrow their causes; no native adapter is activated.

### W78 — Audit native source-manager copies and current Cedar composition

- Distinguish native identity/model copies from generic Python deepcopy: the latter
  loses nonbonded parameter tables and clash energy despite retaining contact rows.
- Record source-only native controls and installed Willow/Cedar compatibility.
  No native hook, runtime schema, SDK patch or recut-refinement activation changes.

### W77 — Bind native contact reports to saved representative previews

- Add a read-only preview API that reuses Cedar authentication and the existing
  immutable packet binding; verify native atom order, source coordinates, cell
  and proposed positions before representing contacts.
- Share the binding owner with existing native-link observations, retaining their
  output and all CLI/view defaults. Reports write no files and activate no native
  pair table, chemistry, refinement or ASU export.

### W76 — Represent captured native contacts in chosen crystal images

- Add a read-only packing API that transports exact directed contact operations
  into complete source-bound representative frames, preserving native row
  multiplicity, weights and source proxy kinds.
- Check captured and transformed distances; refuse stale bindings, incompatible
  images/metrics or changed review input. Existing comparison output is unchanged.
  This does not rebuild native pair tables, alter exclusions or enable refinement.

### W75 — Observe native copy, weighting and report consumers

- Record stock source-only synthetic dry-run and coordinate-cycle call traces,
  with matched unprofiled output and preserved setup failures.
- Make geometry ownership, copy/report semantics and frame-aware weighting explicit
  next gates. No runtime hook, recut refinement or scientific adoption is enabled.

### W74 — Check joint diffraction/geometry and model-copy boundaries

- Record native synthetic-target agreement with explicit anisotropic tensor
  transport, retaining the isotropic-guard and omitted-tensor controls.
- Identify actual model-copy/pair-table and ADP consumers beyond the energy entry.
  No runtime, chemistry, model materialization or ordinary refinement change.

### W73 — Keep complete coordinate-frame bindings through explicit reindexing

- Add an immutable complete-model `ReferenceFrame` to the existing transport core.
  Preserve source order, atom identities, proper image transforms and caller-owned
  context binding through explicit full permutations.
- Reject partial/ambiguous selections, changed context and mismatched labels.
  Native selection/refinement integration remains experimental and disabled.

### W72 — Audit complete geometry in a retained reference frame

- Record native whole-objective/image-gradient equivalence, directed-neighbor
  rebuild controls and the actual mmtbx normalization/shared-buffer entry path.
- Retain identity-selection loss as a blocker. This is evidence only: no runtime
  hook, new chemical link, model materialization or ordinary refinement activation.

### W71 — Preserve native angle images across diagnostic reloads

- Add a checked plain-data angle snapshot and private native reconstruction with
  explicit unit-cell evaluation. Preserve live symmetry operators, slack, weights,
  origins and atom order; reject missing or changed metadata.
- Qualify JSON, deepcopy and pickle reconstruction independently of the still-broken
  raw native proxy pickle. Existing managers, refinement and seam chemistry are
  unchanged; this angle-family diagnostic must not be added twice to an objective.

### W70 — Describe a registered graph before choosing a cut

- Add read-only `--describe-graph` to the existing cut-preview command, exposing
  verified node/link IDs, exact graph identity and optional proposal MATCH/MISMATCH.
- Reuse the strict proposal/graph owners; never rewrite a stale hash or treat a
  matching graph as cut validation. Existing build requests and packets stay exact.

### W69 — Audit the virtual Willow/Cedar integration

- Verify the automatically combined statistics parser and Cedar refinement lifecycle
  in an installed virtual-tree package; retain seven unresolved documentation conflicts.
- Refresh the existing human overview and architecture to describe all five current
  commands and distinguish implemented inspection from unqualified repair.
- No branch merge, runtime change, native execution or full combined-suite claim.

### W68 — Identify seam-angle persistence limits

- Record a read-only source-native angle transport and lifecycle audit: exact image
  energies/gradients pass, while native proxy pickling drops image operators and
  the tested geometry manager omits cell context during angle evaluation.
- Refine the P04 next gate to explicit reconstruction/persistence plus complete
  seam chemistry; no runtime, schema, native installation or activation change.

### W67 — Resolve explicitly declared representation-boundary partners

- Add directed backbone continuation declarations to the existing registered graph
  and schema-2 representative/forest requests, with exact crystallographic images.
- Require two representation boundaries; reject interior sites, chemical/unknown
  boundaries, competing partners and do-not-connect sites. Preserve periodic winding.
- Replay partner intent and image geometry through existing packets, observers and
  views. Keep old schema-1/default results exact; no native bond/angle activation,
  automatic partner inference, phosphate edit or model materialization.

### W66 — Retain declared backbone continuation at proposed cuts

- Add a replay-bound observation of directed route links, representation/chemical/
  unknown boundaries and existing phosphate atoms, with optional `--backbone-intent`
  details in the existing viewer and saved-preference context.
- Keep unresolved continuation and P/OP1/OP2 intent distinct from partner coordinates
  and native enforcement. Report missing/ambiguous atoms and OP3 conflicts only at
  declared continuations; infer no terminal phosphate, new bond or atom edit.
- Preserve old packets, scenes and preferences when the optional observation is off.

### W65 — Save and reopen source-bound cut preferences

- Add a preference download and `--preference` readback to the comparison view;
  validate the exact source, graph, ordered comparison and preferred packet.
- Keep preference evidence separate from authenticated review, model selection
  and scientific approval. Preserve literal template/script text safely in notes.

### W64 — Compare explicit ASU cuts in the existing viewer

- Add repeatable `--compare` for source/graph-bound representative packets and a
  shared-camera cut selector with current seam details and cleared stale selections.
- Preserve single-cut/bend behavior; reject mixed sources, stale or duplicate
  packets and excess display budgets. Inspection does not select or approve a cut.

### W63 — Expose existing backbone bonds at proposed cuts

- Bind Cedar's authenticated source-native interresidue links to exact proposed
  images and show affected links/phosphate inventory in the optional preview.
- Expose missing declared-graph coverage; retain source symmetry bonds as
  unqualified evidence. Preserve old packets/scenes and P/OP1/OP2; no new
  bond restraint, atom editing, model writing or scientific approval.

### W62 — Verify complete labelled image permutations

- Add a source-bound read-only orbit observer that checks exact symmetry-copy
  permutations, inverse lattice shifts, complete atom ownership and coordinates.
- Retain special-position multiplicity without inferring physical uniqueness;
  old packets/views/scattering reports remain unchanged. No model or chemistry edit.

### W61 — Audit chemistry at failed optimizer endpoints

- Record two read-only native observations with common pair policy and explicit
  local geometry/packing tradeoffs. Preserve both optimizer failures; no runtime,
  schema, restraint, model-selection or acceptance-policy change.

### W60 — Retain chosen links and anchors in saved cut requests

- Add an explicit forest request kind to the existing preview command; recompute
  image assignments through the registered graph and preserve the original choice.
- Show that intent in the read-only viewer. Old direct-image packets and scenes
  remain unchanged; no migration, model edit, chemical link or approval action.

### W59 — Calculate explicit connected representative choices

- Reuse exact periodic graph algebra to assign images along caller-selected
  acyclic links with one fixed anchor per component; preserve residual winding.
- Reject ambiguous selectors and type-edited graph reports. Existing valid
  reports, saved packets and commands retain their behavior.
- Add a read-only proposal API; no automatic partner/cut choice, chemical link,
  model materialization, native refinement or graphical approval.

### W58 — Validate viewer assets before creating output

- Missing installed templates now fail before creating an empty HTML file.
- Qualify a temporary installed Willow/C299 composition with the explicit union
  of package assets, topology extras and entry points; retain the earlier missing-
  asset failure. No branch merge, native refinement or chemistry change.

### W57 — Inspect exact periodic representatives and graph edges

- Extend the existing offline viewer to replay saved representative packets and
  show all source atoms, logical ownership, exact image endpoints and unit cells.
- Keep typed edges, declared boundaries, missing anchors and unchanged context
  explicit. Reuse atom inspection, rotation and comparison controls.
- Preserve bend-view behavior; no cut selection, model writer, chemical bond,
  persistent review or checkpoint action is added. Browser visual review is open.

### W56 — Save replayable representative proposals

- Add an installed explicit-path command and immutable preview packet containing
  unchanged source inputs, an image proposal and a fully recomputed observation.
- Verify anchored checksums, typed report replay and input stability after
  relocation. Preserve partial writes and refuse existing output directories.
- Keep review, chemistry, model materialization and checkpoint authority separate;
  existing bend previews and commands retain their behavior.

### W55 — Observe representative-change scattering and ADP transport

- Add a bounded read-only complex Fcalc observer over explicit reflections,
  using all present atoms and in-memory anisotropic tensor transport.
- Retain raw differences, source/preview/kernel/coefficient bindings and scope;
  reject unsupported inputs without changing caller-owned scattering settings.
- Add synthetic controls and independent native observations. No coordinate
  writer, acceptance threshold, restraint, refinement or existing CLI change.

### W54 — Retain accepted-point diagnostics after optimizer failure

- Audit only the callback-confirmed last accepted step after an optimizer error,
  preserving the original FAILED status and error even if its derivatives pass.
- Keep absent endpoints, insufficient budget, source drift and partial diagnostic
  failures explicit. Never substitute a rejected/best trial or emit a candidate.
- Add nested trial observations and receipt metadata; existing successful trial
  behavior, native stopping parameters and CLI remain unchanged.

### W53 — Observe failed-trial numerical precision

- Reproduce both W51 last accepted points in fresh native contexts and pass the
  unchanged full derivative diagnostic; retain predeclared directional precision
  observations supporting a numerical-resolution limit.
- Preserve original failed status and stopping policy. No optimizer, candidate,
  scientific acceptance or runtime change follows from these read-only probes.

### W52 — Bind representative previews to registered atom ownership

- Compose the existing graph, exact relabeling, all-present orbit and Cartesian
  image owners into a read-only registered preview. Verify the outer source
  binding before resolving requested whole-residue atom indices.
- Keep unrequested/context atoms unchanged; retain missing anchors and scope;
  verify coordinate round trips and graph-edge image arithmetic.
- Return in-memory observations only. No coordinate writer, ANISOU transport,
  chemical boundary edit, symmetry-bond restraint or GUI approval is added.

### W51 — Record bounded native stopping limits and shared periodic intent

- Retain two predeclared 500-iteration native controls as line-search rounding
  failures, including exact agreement with the earlier 200-iteration traces.
  No endpoint qualification, stopping-policy change or candidate adoption follows.
- Clarify Pine/TopoStitch/Cedar ownership: preserve declared periodic phosphate
  continuation and P/OP1/OP2 independently of partner resolution and native support.
  Symmetry-bond-only enforcement remains disabled pending complete angle policy.

### W50 — Observe all present model atom orbits

- Extend the existing bounded orbit engine to every ATOM/HETATM record in source
  order, including unregistered residues, waters, ions and alternate records.
- Retain exact source binding, special-position/duplicate-label observations and
  occupancy/identity uncertainty without merging or filtering atom identities.
- Add a read-only API/report; existing selected-end audits and fitting behavior
  are unchanged. Whole-molecule identity, ASU cuts and scattering remain unqualified.

### W49 — Preview exact periodic image relabeling

- Replay and verify a declared graph before applying explicit node-image labels.
  Preserve edge kinds and verify root-loop conjugacy plus an exact inverse round trip.
- Retain identity/no-op and disconnected cases; reject stale reports, duplicate
  assignments, wrong-group images and arithmetic-budget overflow.
- Add a read-only preview report only. No ASU coordinate writer, chemistry change,
  graphical approval, scattering claim or existing CLI/schema migration is added.

### W48 — Preserve declared periodic routes and exact image loops

- Add a read-only typed periodic multigraph and a checksum-bound Pine registration
  adapter. Retain missing sites, uncertain/chemical/representation boundaries,
  protected sites, excluded coordinates and other-copy scope explicitly.
- Keep backbone, pairing, stacking and symmetry correspondence separate. Exact
  spanning-tree/cycle operators preserve noncommuting rotations and lattice winding.
- Bound graph size and integer arithmetic. No existing CLI/schema is changed;
  new graph reports do not authorize covalent seam creation, recutting or refinement.

### W47 — Bind a periodic edge to exact reciprocal partner incidence

- Reuse one exact incidence calculation in pairing alternatives and selected
  image audits. Preserve lattice translations when counting forward/inverse mates.
- Bind a single-edge capacity report to fresh source and transformed atom-level
  observations; retain ambiguity for shared atoms, coincidences and occupancy.
- Require one partner within that selected scope before periodic fitting.
  Existing public numerical placement is unchanged. No global assignment,
  molecular identity merge, chemical linkage or connection approval is added.

### W46 — Observe individual native torsions and monomer planes

- Compose Cedar's maintained native torsion/plane kernels into endpoint review,
  checking live proxy semantics, original-proxy values/gradients and complete
  family sums before reporting source/full-precision/rounded changes.
- Retain atom identities, measurements, conditioning, selected/boundary/fixed
  dependence and deferred families. Reject missing/nonidentity or unsupported
  torsion policy rather than silently reconstructing it.
- Add diagnostic fields only; existing objective, CLI, candidate/checkpoint and
  acceptance behavior stay compatible. No geometry approval or Cedar edits.

### W45 — Isolate contact terms from core-pair preservation

- Record a predeclared native control retaining the same core pairs as the paired
  trial, using existing recipe/trial/review APIs without new runtime code.
- Preserve capped outcomes, per-pair and packing regressions, fresh native parity
  and the next chemistry-observation gate. No model or checkpoint is approved.

### W44 — Attribute selected and core pair changes

- Describe each existing native pair term and verify its contribution against the
  complete native containers; retain measurements and individual pair/role changes.
- Expose this read-only attribution beside endpoint geometry and packing, including
  cleanup controls whose pair weight is zero. Aggregate improvement cannot hide
  a worsening pair. No objective, optimizer or acceptance policy changes.
- Write the large endpoint review as compact JSON, preserving every existing
  scientific table and adding attribution. Existing consumers still parse JSON;
  no checkpoint or input schema migration is required.

### W43 — Observe full-precision and rounded native endpoint packing

- Add an explicit read-only endpoint mode to the existing captured-job API/CLI.
  Bind coordinate JSON by checksum and the original movement mask before launch.
- Capture actual native directed ASU pairs at source, full precision and rounded
  coordinates; reuse Cedar scalar/environment/arithmetic review and the existing
  packing comparator. Keep this distinct from ordinary model reinterpretation.
- Preserve the actual binary displacement roundtrip, failed observations and
  precision-dependent contact changes. No coordinates, restraints or checkpoints
  are changed and no convergence or scientific acceptance is granted.

### W42 — Reuse the captured native job from the installed package

- Move the existing developer orchestration into `run_captured_objective`, keeping
  the explicit-path CLI, worker arithmetic and diagnostic report format.
- Consume installed Cedar owners by default, retaining the explicit trusted-source
  developer route. Reuse Cedar observation layering and its owned process runner.
- Preserve failed receipts while propagating uncertain process ownership to the
  caller. Pin dispatcher bytes through execution and allow repeated isolated jobs.
- Validate a temporary combined package without merging branches. No campaign
  registration, scientific acceptance or new refinement route is enabled.

### W41 — Bounded native trials with endpoint derivative checks

- Reuse the captured native context for explicit, bounded scitbx trials, checking
  every movable derivative before optimization and at full-precision and rounded
  endpoints. Retain raw samples, stopping limits, evaluation history and failures.
- Add a matched cleanup control that removes only additive pair contributions
  while retaining their raw score. Reject preexisting native geometry edits in
  the initial trial scope to prevent unqualified pair duplication.
- Keep default probes read-only and all results unselected. Native checks expose
  geometry/packing tradeoffs; they do not establish refinement or repair success.

### W40 — Bind endpoint review to the explicit movement mask

- Audit full-precision motion and exact PDB rounding while preserving fixed atoms,
  identities, headers and all noncoordinate bytes. Reject rounding beyond limits.
- Extend the existing packing reader with optional endpoint evidence, reusing
  Cedar geometry and selected/boundary/fixed-environment review. Legacy packing
  output remains unchanged when the optional inputs are absent.
- Require explicit Cartesian tensor preservation for coordinate-only ANISOU
  motion; no rigid-body tensor transport, ADP refinement or geometry approval.

### W39 — Reconstruct the observed native starting context

- Authenticate a Cedar capture, rebuild its manager from freshly generated trusted
  code and compare complete observed initial inventories before masked evaluation.
- Preserve exact initial symmetry-pair/energy evidence and frozen inputs; reject
  stale requests and altered captured workers. This is a developer probe, without
  optimization, candidate publication or complete exclusion-policy qualification.
- Queue density-supported bend location/width and bounded curvature alternatives,
  including the user-proposed 4T28/8SJW control, for later calibrated work.

### W38 — Explicit native movement masks

- Add bounded displacement expansion and gradient projection that keep every
  unselected ASU coordinate fixed, preserving interactions with fixed atoms.
- Compose Cedar native geometry, complete pair recipes and an explicit tether
  directly, with identity/definition checks and finite evaluation budgets.
- Add a read-only full-coordinate native probe. No optimizer, manager callback,
  native policy authentication, refinement or automatic model adoption is added.

### W37 — Complete canonical image recipes

- Freeze explicit canonical AT/GC pairs, full NARestraints atom roles/planes,
  exact model identities and symmetry images in an additive schema-1 packet.
- Evaluate native pair energies and ASU gradients through shared image transport
  and Cedar's existing plane correction; reject partial recipes and atom reorder.
- Add a bounded read-only native derivative probe. No optimizer, native callback,
  bond/exclusion edit, automatic partner inference or checkpoint is introduced.
- Record independent structure/symmetry controls, including retained derivative
  review outcomes. Queue calibrated backbone difference-density detection and
  explicitly require a general input-driven method rather than benchmark fitting.

### W36 — Native refinement integration decision

- Record a bounded native image-term callback probe, including lost callbacks
  after selection, normalization and reporting limits; no production native
  adapter or refinement behavior is changed.
- Keep supported periodic restraint integration and a qualified Pine recut as
  explicit alternative routes before further repair/refinement trials.

### W35 — Final Phenix geometry statistics

- Read bond/angle RMSDs from the final PDB's named Phenix geometry summary when
  the log has no combined geometry line, instead of reporting missing values.
- Preserve existing log precedence, R-factor parsing and checkpoint selection;
  incomplete or unrecognized model summaries remain unmeasured.

### W34 — Public-reference refinement control

- Record three complete matched Phenix refinements with unchanged observations
  and Free-R membership, including contact/geometry/packing tradeoffs.
- Retain the lack of meaningful additional Rfree benefit from bending; no
  damaged-model repair, GUI acceptance or checkpoint adoption is claimed.

### W33 — Human-readable Willow updates

- Start human update numbering at W33 and increment for each substantial audited
  update. Keep Git provenance in the machine ledger without renumbering history.
- Show the current/next number in the roadmap; reject duplicate, skipped or
  inconsistent numbers and invalid references.

### TopoStitch captured packing comparison

- Compare authenticated Cedar native captures by atom identity and relative image,
  preserving directed multiplicity and reporting collateral overlaps separately
  from neighbor-list changes. Add a read-only developer report command.
- Reuse Cedar capture and pair replay; no native worker, model edit, acceptance
  threshold or default dependency changes. Detached report schema is additive.

### TopoStitch native acceptance audit

- Record complete NARestraints recipe and masked native derivative controls,
  and distinguish additive contacts from bond edits that change exclusions.
- Retain the broader-bend cleanup result and its collateral symmetry-contact
  regressions. Local geometry remains partial; no refinement or model promotion.

### Shared TopoStitch image transport

- Share Cartesian image coordinates and transpose-gradient accumulation between
  the offline viewer and native derivative probe. Repeated atom/image instances
  contribute to the same ASU variable without overwriting one another.
- Validate proper rotations, finite values, explicit indices and optional
  cell/group/operator membership. The numerical core needs no Gemmi or Phenix.
- Preserve preview/fitter schemas and model bytes. This arithmetic helper does
  not add a production native optimizer or qualify a connection.

### TopoStitch offline candidate view

- Add `nasolve-topostitch-view` to compare a verified frozen source/candidate
  window, optionally with one explicitly selected exact symmetry mate.
- Package a self-contained HTML view with rotation, point inspection, declared
  O3′ traces, base outlines, contact distances and separate review/refinement
  status. It creates no model, checkpoint, approval or network request.
- Preserve schema-1/2 preview replay and relocation. This is a read-only visual
  component; Pine cut selection and campaign GUI integration remain open.

### TopoStitch native plane integration gate

- Add a synthetic, read-only developer probe for symmetry contact derivatives.
  Retain the native plane failures and check explicit Cartesian image pullback.
- Reuse Cedar's existing optional parallelity correction rather than creating a
  second correction or treating plausible native energies as derivative approval.

### TopoStitch transformed-image review

- Recheck improving serialized periodic fits against their original selected
  atom identities and exact image; withhold transforms that introduce a
  coincidence, even when the source audit and base-pair score pass.
- Record separate candidate-hash-bound image evidence without rerunning partner
  selection or changing preview replay. This remains a coincidence check, not
  full packing approval.
- Record local native symmetry-gradient and fixed-base backbone-relaxation
  controls, with iteration-limit, geometry-component and integration caveats.

### TopoStitch extended backbone checks

- Add opt-in schema-2 fitting and previews with nonbridging phosphate angles and
  circular epsilon/zeta/alpha torsion changes, checked after PDB serialization.
- Preserve schema-1 objectives and exact frozen-preview replay; reject incomplete
  schema-2 policy or atom inventories instead of silently reducing the audit.
- Record complete native 8D93 comparison and source/installed/relocated/full
  regression evidence. Source-change limits do not establish ideal geometry.

### TopoStitch periodic fitting eligibility

- Defer periodic fits whose selected source image audit finds coincident identities,
  stabilizer observations or occupancy uncertainty, returning a review outcome
  before optimization. Existing eligible requests and preview replay remain valid.
- Record three tighter-backbone native controls that avoid the earlier added angle
  outlier; preserve their remaining closure, torsion, packing and diffraction limits.

### TopoStitch selected atom-image audit

- Add an opt-in, bounded audit for one periodic candidate using present atoms,
  exact symmetry operators and metric-aware lattice translations. Report
  stabilizer observations and coincident source identities without merging them.
- Preserve the existing inspector and fitter behavior; this descriptive evidence
  does not approve an image, pairing, model edit or campaign checkpoint.

### Audited TopoStitch and Pine roadmaps

- Add one machine-readable work ledger and synchronized human roadmap with
  separate sticky-end repair and ASU-slicing tracks, explicit dependencies,
  closure audits, evidence limits and a required Pine graphical workflow.
- Record forward/reverse shape and supplied-data benchmarks; reconcile existing
  work and deferred extensions so historical notes do not create parallel queues.

### TopoStitch bounded placement proposals

- Add optional `topology-fit` and a read-only fitting command for one explicit
  pairing/image and editable window, with finite motion and residual-call bounds.
- Audit the rounded candidate through the existing preview engine before offering
  a transform; retain no-op, budget, convergence and limit failures distinctly.
- Record public 8D93 native interpretation evidence, including remaining angle
  degradation. Convergence and successful interpretation do not approve a repair.

### TopoStitch crystallographic development notes

- Record the proposed 8D93-to-hexagonal-data benchmark, later density-aware and
  strand-specific relaxation, nonuniform bending and review of NARestraints' MR
  pair inference. Explicit shape benchmarks include straight-to-curved, unbending
  and changed curvature direction, including future AlphaFold-derived inputs.
  These are planned capabilities, not current scientific claims.

### TopoStitch isolated bend previews

- Add an explicit single-window trial writer with whole-pair tapered motion,
  unchanged source/fixed anchors, and rotation of selected ANISOU tensors.
- Check displacement and backbone bond/angle changes after PDB serialization;
  reject unsupported records, stale inputs and out-of-limit trials before output.
- Freeze checksummed source/candidate/input snapshots with replayable run-relative
  references. No automatic fitting, native refinement or campaign adoption.

### TopoStitch editable windows

- Add `--windows` whole-pair scope proposals with fixed inner anchors, bounded
  expansion and junction/routing stops. No coordinates move or window is selected.
- Preserve explicit do-not-connect sites as free ends, excluding them from
  candidate/window generation. Keep earlier schema-1 discovery reports readable.
- Consolidate current validation/handoff guidance instead of accumulating diaries.

### TopoStitch declared-topology end discovery

- Derive end roles from explicit chemical strand order and duplex-core pairing,
  with registered coordinate resolution through the existing inspector.
- Preserve uncertainty for partial pairing inventories, internal gaps, chain-cut
  boundaries, protected junctions and unsupported tail patterns. No missing
  evidence is silently converted into a chemical terminus or new bond.

### TopoStitch logical end mapping

- Add optional checksum-bound logical end manifests and `--registration` input,
  reusing Pine's existing construct-registration contract for explicit copies.
- Verify selected actual/target residue identities; retain unresolved ends and
  partial coverage. Preserve coordinate manifests, source files and existing
  registration/checkpoint schemas. No topology or periodic cut is inferred.

### TopoStitch pairing alternatives

- Add optional `--pairings` combinatorial capacity analysis with bounded,
  factorized alternatives, empty/partial choices and deferred self-orbit cases.
  Competing image choices cannot reuse an end. No scheme is selected or ranked.
- Keep coordinate/checkpoint behavior unchanged; physical image identity and
  global scientific assignment remain separate qualification gates.

### TopoStitch contact observations

- Add optional `--contacts` inspection using installed NARestraints canonical
  role mappings and recipes, with effective-reference fingerprints and exact
  target-image atom transformations. Report distance/angle deviations and plane
  observations; retain missing/unusable atoms as incomplete measurements.
- Keep default reports and all model/checkpoint behavior unchanged. No contact
  threshold, automatic pairing decision or refinement restraint is introduced.

### Contributor workflow

- Record standing publication of validated feature-branch updates, cross-branch
  compatibility review, concise human/agent documentation and task-owned cleanup.
- Use focused validation for isolated patches, reserving the complete suite for
  shared mechanics; retain installation checks after substantial code changes.

### TopoStitch periodic proposal inspection

- Add optional Gemmi-backed, metric-bounded periodic endpoint enumeration with
  exact image/inverse operators, finite budgets, self-image capacity warnings
  and explicit special-position uncertainty. Preserve no-selection semantics.
- Add verified CRYST1/SCALE integration, observed transformed end frames for
  future GUI previews, and strict checksum-bound assignment manifests.
- Add `nasolve-topostitch-inspect`, a read-only stdout JSON command, and the
  optional `topology` extra. Default dependencies, Cedar, main CLI, checkpoint
  schemas and campaign behavior are unchanged; no construction is enabled.


### TopoStitch verified coordinate adapter

- Add a read-only single-model PDB adapter for explicit end/pair site assignments,
  deriving coordinate sequences and descriptive oriented end frames from verified
  bytes. Missing/ambiguous sites remain unassessed; no guessed termini or atoms.
- Add a schema-1 descriptive coordinate report separating proposal, execution
  and review states for the future Campaign desk. No GUI or construction is run.
- Preserve old candidate-screen semantics, runtime policies and Cedar interfaces;
  relocation is tested with the original input removed.


### TopoStitch initial read-only backend

- Add `nasolve.topostitch` with explicit immutable duplex-end records and a
  bounded canonical full-overhang candidate screen. Retain competing partners,
  no-connection alternatives, declared free/connected ends and uncertainty.
- Return a deterministic schema-1 descriptive report with the supplied model
  hash, detached input snapshot and input fingerprint. No coordinate detection,
  symmetry search, model editing, checkpoint selection or campaign policy change.
- Keep Cedar integration untouched; this new module has no third-party imports.


### TopoStitch planning — not implemented

- Record one proposed tool for periodic DNA recutting and connection repair,
  replacing tentative Topo Surgeon / Topo Doctor naming. Define opt-in
  standalone/campaign inference, tentative logical-scheme transfer, bounded
  geometry construction, matched Rwork/Rfree comparisons and human review.
- Add human and machine-readable design intent on Willow; no runtime policy,
  executable, checkpoint schema, scientific artifact or existing recipe changes.

## [0.2.0] - 2026-11-28

This release brings Pine and Cedar into the standard NASolve installation.
The [user guide](README.md) and [workflow index](docs/current-behavior.json)
identify the ordinary solve, optional chemistry checks and crystal-end tools.

- Older checked preparation checkpoints can reopen after comparison-only updates to CIF Doctor. Readback verifies the named historical assessor and retains its recorded identity. New chemical comparison rules are maintained separately from the component assessor.

- NASolve 0.2.0 packages Cedar's checked preparation and registered crystal-phosphate refinement. The installed `nasolve-topostitch-inspect` command reads declared sticky ends and their crystal mates. The Coot view resolver also identifies the source of the selected map while retaining preparation-attempt inspection and the existing positional interface.

- `nasolve cif-doctor catalogue --sulfur-phosphates` can read the sulfur, retained oxygen, leaving oxygen and carbon-linked oxygen directly from component bonds and leaving-atom declarations. The optional report preserves source orders, charges and atom names and distinguishes bridging and multiple sulfurs.

- `nasolve postmr RUN --checked-preparation --dictionary-input-policy source-preserving-v2` can take one source-qualified C-linked sugar on a mutation card through local fitting and into the normal review checkpoint alongside ordinary substitutions. If the fit or its Phenix reading is interrupted, the diagnostic identifies the saved work and the command for inspecting or resuming it.

- `nasolve cif-doctor publish-preparation RUN --attempt N --sugar-fit M` can give AutoRefine a locally fitted sugar. The first publication can obtain its own fixed-coordinate Phenix reading or reuse a named one. It verifies the original residue assignments and restraints. A retry preserves the previous reading and the completed fit. The saved checkpoint reopens offline after moving the run.

- `nasolve cif-doctor fit-sugar RUN --attempt N` fits the selected sugar against the restraints Phenix actually read. The fitted coordinates and geometry measurements belong to a numbered attempt. A saved fit reopens offline after moving the run. The original model remains available for comparison.

- `nasolve cif-doctor prepare-run --dictionary-input-policy source-preserving-v2` can recognize one unsupported Coot mutation as a C-linked, 2′-O-methyl uracil analogue from its source, host and restraint workbook. It acquires the required dictionary from the frozen card. A proven extra eLBOW bond can trigger one fresh source-order attempt within the original time allowance.

- Checked PostMR preparation can use a retained dictionary to build a C-linked uracil analogue on a 2′-O-methyl ribose alongside ordinary Coot mutations. It requires both qualified sugar-pucker tables and the NARestraints pairing edge. The raw seed stays available for a local fit and cannot become a refinement checkpoint.

- A local sugar fit can return its coordinates to the original PDB after checks on the crystal frame, fixed atoms, occupancies, B values and stereochemistry. Base-pair distance restraints that Phenix writes as `LINK` records stay out of the returned model.

- A trusted diagnostic can read the live Phenix geometry and gradient counters for a registered set of crystal phosphates during a zero-cycle preflight. NASolve checks that the observation preserves the model, phosphate forces and bonded exclusions. Existing refinement workers retain their original fingerprints.

- The whole-sugar builder can select the adenine-pairing face from the source and host uracil rings when their sugar attachment changes between carbon and nitrogen. It checks the NARestraints pairing atoms and sugar hand and records the resolved placement for replay.

- When a whole-sugar substitution changes the uracil attachment between C and N, its new atoms can start with the median isotropic B of the fully occupied host residue. The constructor checks the connected heavy-atom inventory and records the starting value. Older frozen seeds reproduce their original B values.

- Source-preserving PostMR requests can now recognize a neutral 2′-O-methyl ribose at an already constructed internal RNA site and select the appropriate Phenix sugar tables. The source graph, workbook attachment, methyl group in the model and both backbone connections must agree. Historical retained dictionaries keep their original permissions.

- An internal RNA methyl ether can carry both fingerprinted sugar-restraint tables from a qualified dictionary into linked-model preparation. The site check compares the table that Phenix actually selected with its active restraints and the earlier isolated readings.

- Explicit dictionary acquisition can qualify a source-declared RNA 2′-O-methyl ether when Phenix chooses different sugar puckers from two starting geometries. It checks each observed set of targets, repeats both readings with the native pucker changes switched off, and retains the exact tables with the acquisition. Previously saved single-table qualifications retain their original scope.

- Fresh whole-sugar placements use standard PDB atom-name columns. Phenix can now recognize a constructed phosphate when it uses the following nucleotide to choose sugar restraints. Existing frozen constructions still reproduce their original files.

- The explicit furanose constructor can place a C-linked uracil-like residue
  using its adenine-pairing face and the host sugar–base torsion. It checks the
  source bonds, compiled pairing restraints and sugar hand. Frozen placement
  and phosphate-arm construction can reproduce the result after relocation.

- `nasolve cif-doctor profile --check-at-pair` checks which ring oxygen the
  source chemistry places toward adenine and which atoms NARestraints actually
  uses. It recognizes a neutral uracil-like ring through its bonds, including
  a sugar attached to carbon. A conflict can now be found before refinement.

- Registered symmetry-phosphate refinement can again start from checkpoints
  written with worker versions 10–12. Those jobs now include their qualified
  base-restraint reader. Ordinary preparation continues to read the selected
  NARestraints workbook.

- CIF Doctor’s `explain-pucker` can read which sugar pucker Phenix selected for
  each of two starting geometries and check the corresponding bond, angle and
  torsion targets. It can report when the two choices differ. Existing stored
  qualifications retain their original numerical checks. The separate
  `verify-pucker` control can freeze both observed tables and compare both
  starts again with only the pucker adjustment disabled. Those controls can
  be reopened without the original Phenix installation.

- On the source-preserving path, checked PostMR can recover when Phenix adds
  a bond absent from the chemical source. It first checks for an exact qualified
  dictionary. With an empty cache, the stopped native attempt must prove the
  extra bond before NASolve retries once with the same atoms in a different
  order. Both attempts remain in the run and share the original time budget.
  The selected dictionary and whole model go through their normal checks.

- When Coot gives a new methylated RNA base a single starting B factor, fresh
  PostMR construction can recover the original site’s atom-by-atom values. The
  two source dictionaries must establish that one base hydrogen was replaced
  by a methyl group. Its carbon starts with the B factor of its bonded atom.
  The construction record identifies every transferred value or explains why
  the seed was retained.

- Ordinary PostMR can prepare a canonical RNA parent from the
  corresponding deoxy residue. The two source dictionaries must agree on the
  retained chemistry. NASolve adds the 2′ oxygen with the reference ribose hand
  and records the local geometry for replay. With a matching N-linked ribose
  dictionary, Coot places the modified base at the parent orientation. NASolve
  preserves the sugar, backbone and their displacement values and checks any
  internal OP3 removal against both neighboring links.

- The source-preserving PostMR recipe can now recognize an internal N-linked
  ribose with a neutral 2′ hydroxyl from its source graph, workbook roles and
  two declared backbone links. All qualifying sites share one frozen copy of
  the workbook. Reopening the complete request uses that copy for the pairing
  recipe when its fingerprint matches the original compiler record.

- Fresh linked-site checks follow the Phenix requirement for four modeled atoms
  in a component planarity restraint. An omitted hydrogen can leave three points
  and no active plane. Missing heavy atoms, changed plane membership or weights,
  and unexpected planes require review. Saved site checks retain their original
  interpretation. Base-pair parallelity is a separate restraint.

- For source-backed internal RNA, ordinary dictionary acquisition can now verify
  the source and candidate coordinates twice, with Phenix's normal RNA pucker
  adjustment and with the literal dictionary. Each returned restraint must match
  its selected numerical target. The recorded Phenix table and consumer identify
  the cache entry. The linked-model check uses the same table only when Phenix
  reports both the selected site modification and the native pucker. The effective
  dictionary and active forces must independently agree. Earlier requests retain
  their original qualification rules.

- Newly recorded `cif-doctor verify-pucker` comparisons keep the small native RNA
  target table with the literal read. `--replay` can reconstruct both coordinate
  seeds after relocation with the Phenix installation offline. An explicitly
  selected installation is also checked. Earlier comparisons keep their original
  readback against the matching installation.

- Checked PostMR preparation now reuses the verified whole-model NARestraints
  output when `restraint_scope = all`. The saved request binds the original model,
  compiled restraints and sources through the existing compiler receipt.

- Before refinement, the ordinary ReadySet check compares a generated plane with
  the source atom connections and stereochemistry. It requests a fresh dictionary
  when a plane pulls a handed carbon and three bonded neighbors together as tightly
  as their bond restraints. The same check flags an explicit aromatic bond at
  such a carbon even in a plane-free dictionary. `nasolve cif-doctor compare`
  also reports looser planes.

- `cif-doctor assess --run RUN --refined-links` also names the most compressed
  and most extended supplied inter-residue distances, in units of the actual
  restraint width. It measures bonds whose targets match the checked preparation
  and identifies ambiguous duplicate terms separately.

- When an isolated component fails native checking, the diagnostic lists the
  affected coordinate seeds, failed checks and any recorded Phenix modifications.
  `nasolve cif-doctor explain-pucker QUALIFICATION` can reread both jobs and
  compare the actual bond, angle and torsion targets with the selected Phenix
  `rna2p` table. `nasolve cif-doctor verify-pucker` can then run two separate
  isolated Phenix reads with the pucker adjustment disabled and recheck all four
  reads with `--replay`. Whole-model refinement keeps its usual pucker handling.
  Historical qualification and cache entries retain their original scope.

- An extra bond reported by eLBOW can now qualify for a fresh atom-order
  recovery after a verified whole-ring aromatic conversion. The recovery binds
  the observed conversion to the original source and preserves exact-order
  historical records.

- Diagnostic runners assembled from a wheel installation verify the captured
  NARestraints package against its installed file record. A virtual environment
  inside another repository can no longer give the runner the wrong Git revision.

- New installations use the latest stable NARestraints GitHub release. `nasolve check`
  compares the installed and published versions and offers an upgrade command.
  `nasolve check --offline` checks the local tools without a network request.

- When Coot exits without producing a PostMR model, NASolve reports the
  requested and observed residue at the failed site when the native transcript
  supplies them. The retained Coot log remains available for inspection.

- CIF Doctor compares a workbook's explicit sugar and base attachment atoms
  with the bond in the component dictionary. A disagreement identifies both
  assignments and withholds the candidate linkage sites. Workbooks that lack
  the optional backbone atom retain their previous behavior.

- `cif-doctor profile --explain-base-roles` can show the source sugar–base
  bond and which workbook role overlaps the sugar when a furanose profile
  fails. The optional inspection preserves the original admission decision.

- With `cif-doctor assess --run RUN --contacts-at SITE`, an optional
  `--min-contact-overlap ANGSTROMS` lists all local contacts meeting that
  cutoff in the saved Phenix tables, including additional partners at the
  same atom and the printed crystal image of the second atom.

- AutoRefine round reports record which diffraction target Phenix
  announced in each numbered cycle when the native log identifies it.
  This can reveal a change from least squares to maximum likelihood at a
  constant coordinate weight.

- `cif-doctor assess --refined-planes` shows how far a ring-attached
  alkynyl tip lies from the fitted restraint plane and how much that
  plane tilts toward the tip. It uses the written coordinates and the
  weights Phenix reports for that residue.

- `cif-doctor phosphate-image --na-val-2026` compares a named standard DNA
  or RNA phosphodiester and its two sugars with published population ranges.
  The comparison uses the specified crystal copy and reports individual
  measurements, coverage and the original reference.

- `cif-doctor residue-geometry --sugar-pucker` measures the shape of a
  five-membered nucleotide sugar ring in a written refinement. It shows
  the phase and amplitude for comparisons between two models or checkpoints.

- `cif-doctor deposition-geometry` remeasures nucleic-acid bonds and angles
  listed in a returned wwPDB validation CIF. It can compare the same atoms
  in a revised coordinate file against the original reported references.

- `cif-doctor residue-geometry` now shows how far the atoms actually moved
  when a refinement changed a bond or angle restraint's width. Both models
  can be read on the original scale even if Phenix changed the term's origin.

- Numbered refinements now reopen across Python versions when the same
  coordinates reproduce their four crystal-phosphate angles to seven
  significant figures. Saved measurements and restraint targets retain
  their original precision.

- `cif-doctor deposition-links --ordinary-steps` exposes the two atom labels,
  distance and three phosphate angles at each sequence step. This lets a crystal
  recut check each backbone connection against its recorded partners.

- `cif-doctor residue-geometry` compares two written models against the Phenix
  restraints that both fits used. It identifies newly distorted or improved
  bonds and angles and reports where the chemical targets or coverage differ.

- `cif-doctor phosphate-image --flanking-geometry` checks the bonds and angles
  inside both residues at a fitted crystal junction and at its intact reference
  links. It reads the named checkpoint’s final Phenix geometry listing.

- `cif-doctor phosphate-image --torsion-response` shows how strongly each
  fitted backbone torsion can turn the atoms at their written positions.
  The report also measures the same torsion on the intact reference links.

- `cif-doctor residue-geometry` measures within-residue bonds and angles
  against the targets in the final Phenix GEO. Inspect specific residues or
  screen the whole PDB. An explicit checkpoint supplies its own files, and
  the report identifies missing measurements and tables from a different model.

- `cif-doctor prepare --recipe alkynyl-methyl-template-v1` writes a separate
  trial dictionary for one neutral alkynyl methyl. It moves the terminal
  carbon and its three explicit hydrogens to the dictionary's own bond target.
  The receipt records what moved and the original and achieved distances.

- When Coot and ReadySet built a model in the same run, AutoRefine can now
  fit its registered crystal bonds directly from `--from postmr`. The round
  records the original Coot construction separately from the ReadySet starting
  coordinates. Subsequent rounds can verify both after the run moves.

- `cif-doctor assess --template-bonds` compares the heavy-atom distances
  in each dictionary coordinate set with its own refinement targets. It accepts
  standalone CIFs, the frozen dictionary of a numbered checkpoint or an
  activated bundle. The comparison leaves chemical decisions with the caller.

- `autorefine --prepared-backbone-source RUN` can fit a reviewed ReadySet
  candidate in a numbered checkpoint. It checks the Coot construction,
  every declared crystal junction, the actual parent restraints and the
  original diffraction observations and Free-R flags. The child retains
  the missing captured restraints and remains available for inspection.

- `cif-doctor prepared-backbone RUN` reads Coot's recorded construction and
  accounts for local O3′–P bonds, protected terminal phosphates and open incoming
  ends. With the construct registration, strand-end discovery and directed
  continuation files it measures every declared crystal partner in its exact
  image. A preparation that stops at an open phosphate points to this review.
  With `--candidate-model` and `--native-receipt` it also checks the candidate's
  local backbone and both ends of each crystal bond against the original
  construction. The report identifies the actual Phenix inputs and the intact
  local bonds that supply each target.

- The [OneDep preparation guide](docs/pdb-deposition.md) records how to pair
  Phenix model and reflection CIFs, retain a crystal's processing data and
  free flags, and check what wwPDB preserved after processing.
  Coordinate tools can reuse the same file-specific crystal-image decoder
  through `nasolve.cif_deposition_links.resolve_deposition_image`.

- The Phenix phosphate-restraint engine can evaluate independently registered
  O3′–P linkages in their respective crystal images during the same refinement.
  Numbered AutoRefine accepts an explicit set with `--registered-continuations`
  and carries that complete set into subsequent rounds. Inspect a single member
  of the fit with `cif-doctor phosphate-image --saved-continuation-id ID`.
  Before allocating a round, AutoRefine checks whether the input chemistry
  already gives either O3′ or P another partner. The diagnostic names the
  conflicting atoms and distinguishes different crystal copies of the same pair.
  An existing crystal bond whose image is unavailable requires review.
  Inspector JSON retains the evidence from the intact
  reference links. Older one-link workers retain their original source bytes.
  Add `--restraint-deviations` to measure the written bond, four angles and
  three torsions against the fitted targets. JSON includes the actual values
  on each chemically matched ordinary link in that same checkpoint.

- When several inspected phosphates each lack both OP3 and a verified local
  incoming O3′–P link, the preparation diagnostic names those sites together.
  Before reporting those gaps it checks the three P–O bonds still visible
  in each phosphate, the angles between them and its outgoing backbone link.
  A distorted oxygen or ambiguous partner now gets its own diagnostic.
  The 5W6W-derived PDU:PDU example now has an explicit two-connection
  declaration for its central strand and D:7–C:8 crossover.
  Repeating the singular `--registered-continuation` option with different
  IDs reports an error. Earlier versions kept only the last.

- `cif-doctor assess --bond-targets` points to the file and line of a
  literal site edit that matches a target printed by Phenix. The JSON keeps
  conflicting declarations and identifies files it could only partly read.

- `cif-doctor assess --refined-planes` measures a carbon alkyne side arm
  from the six atoms of its ring in the written PDB. It can read older
  checkpoints and standalone Phenix outputs alongside their supplied CIFs.

- `cif-doctor phosphate-image --duplex-partners` measures the direction of
  the two nonbridging oxygens relative to two assigned base pairs. It works
  on an explicit PDB or a named checkpoint, including declared crystal copies.

- AutoRefine can carry a registered crystal phosphodiester into a numbered
  child. Phenix checks the bond, four angles and three torsions in the declared
  crystal copy during preflight and refinement. The fitted child awaits review.
  `cif-doctor phosphate-image RUN --checkpoint ID --saved-continuation`
  reads that child's written geometry, the linkage forces Phenix used and the
  working and held-out reflection counts directly from the saved run.

- Registered-phosphate refinement accepts the same element when Phenix
  capitalizes its PDB spelling, for example `Hg` to `HG`. The recorded
  charge, atom identity, coordinates, occupancy and displacement checks still
  apply. Earlier numbered refinements retain their exact execution fingerprints.

- Registered crystal phosphates can use PDB models with anisotropic atoms.
  Before refinement, Cedar checks each displacement tensor against Phenix's
  coordinate and diffraction models and allows for the printed precision of B.

- `cif-doctor deposition-links` checks the backbone that a deposition
  reader sees from the polymer sequence, measures explicit crystal
  phosphates, and compares an optional returned coordinate mmCIF.

- A registered phosphate connection can carry four angles and three torsions
  into a fresh Phenix geometry manager across the declared crystal image.
  Two matched five-cycle refinements tested this opt-in runtime.

- `cif-doctor phosphate-image --registered-continuation ID` reads a named
  O3′–P connection from a construct registration and reports what the exact
  model or refinement checkpoint contains. A missing coordinate endpoint
  leaves the declared connection available for review.
  With `--registration-checkpoint`, the same command can follow that bond
  into a named descendant after checking the crystal copies at both residues.

- `cif-doctor assess --refined-planes` now shows which modeled atoms Phenix
  included with positive weight in a residue's own plane. It can read an
  explicit model, CIF and GEO, or both saved stages of a numbered refinement.
  The existing selected-site measurements remain available.

- `cif-doctor phosphate-image --nearest-image` reports the two closest
  crystal copies of a named O3′ to a named phosphorus in a model or
  checkpoint. Ambiguity at PDB coordinate precision stays visible. The
  qualified periodic module used by frozen refinement workers keeps its
  original bytes.

- `cif-doctor assess --bond-targets` compares the bond lengths and sigmas
  Phenix used with the explicitly supplied residue dictionaries. It works on
  saved checkpoints or a model and GEO, and preserves the separate dictionary
  verdict when a native target differs.

- The backbone guide records the standard 5W6W B:7 O3′–B:1 P symmetry
  connection and its operator, with the separate D:1 terminal phosphate.
  A reusable directed declaration has been checked on the shipped C_G frame.

- A geometry-parent capture can explicitly record use of the installed Phenix
  dictionaries and four verified reader settings with zero added restraint
  files. This gives a canonical model with no declared pairing a reproducible
  source. Existing explicit pair and stacking inputs keep their original format.
  The optional live comparison verifies the original residue definitions and
  all recorded geometry terms, including any native secondary-structure terms.

- CIF Doctor can measure a named crystal-image O3′ against a phosphate and show
  whether Phenix printed that pair as a bond or a nonbonded contact. The
  read-only `cif-doctor phosphate-image` command uses the optional topology
  installation and accepts existing PDB and GEO files. An optional preserved
  native capture also shows the bonds, angles and torsions at intact links with
  matching residue chemistry. A run directory and `--checkpoint` open the
  selected model and its recorded final GEO by verified file references.
  Doctor excludes reference pairs with an extra
  bond edit and recognizes hydrogen bonds labelled by Phenix. It compares the
  four printed backbone angles with both the named crystal mate and the
  asymmetric unit, including any operators printed for the angle atoms.

### Preparing restraints for a bent model

- A worker can give Phenix the authenticated geometry parent for one
  interpretation while retaining the identity of the incoming candidate.
  The service checks the compiled restraints and four reader settings before
  returning the live interpretation. This Python interface requires the
  qualified Phenix 2.2.1-6174 build.
- Supplying the original native chemistry record also compares the effective
  dictionary at every residue and the restraints built from it. A difference
  identifies the affected sites and gives an example of a changed target.
- Whole-model chemistry and a requested residue can now be inspected on the
  same Phenix interpretation. Create the service before installing either
  worker hook.
- An explicitly configured bend worker can now receive the pending Phenix
  model after the candidate diffraction calculation and return its prepared
  restraints after the coordinate and chemistry checks both complete.

### Checking crowding around a modified residue

- On a saved refinement, `cif-doctor assess --contacts-at CHAIN:NUMBER`
  reports the local nonbonded contacts Phenix printed before and after the
  round. Repeat the option for more residues. The JSON includes each atom's
  largest overlap, including a separate reading for crystal images.
- `cif-doctor assess --b-factors-at CHAIN:NUMBER` reads the occupancies and
  B factors recorded in a saved model. On a refinement it also compares
  matching atoms with the recorded parent. Repeat the option for more sites.

### Following the same molecule while Phenix prepares it

- Cedar and Willow can use `collect_live_atoms(model)` and
  `collect_live_geometry(model, processed=interpretation)` to read the actual
  model, its restraints and the crystal images involved. The geometry reader
  checks that the selections belong to this hierarchy and use its atom order.

### Following a modified base through refinement

- `cif-doctor assess --run RUN --checkpoint ID --refined-planes` now shows
  the height of a source-defined carbon alkyne above its six ring atoms and
  the length of its terminal bond at native preflight and after refinement.
  The JSON includes both phases' actual bond targets and weights. Unavailable
  measurements, missing local targets and contacts across symmetry stay explicit.
- For the same arm, each bond now has a signed rise and elevation relative
  to the ring. This shows where the terminal carbon's departure accumulates.

### Reading terminal-phosphate restraints from Phenix

- AutoRefine reads each printed bond or angle through its own value row,
  including the last angle before a dihedral table. It verifies the identity
  of all eleven expected local restraints and names any missing or repeated
  term. The six protective angles must cover six distinct oxygen pairs.

### Checking bonds between residues before and after refinement

- `nasolve cif-doctor assess --run RUN --checkpoint ID --refined-links`
  reads the final bond table that Phenix wrote for the selected checkpoint.
  For rounds with an isolated native preflight it also reads the initial
  table against the exact model that entered refinement.
  It identifies distances outside the checked preparation, missing backbone or
  supplied distances, and contacts with a symmetry image that need review.
  Older checkpoints with a frozen final table can list the observed bonds.
- AutoRefine now checks both tables when a round uses `--observe-declared-sites`
  with a checked preparation. A missing or additional bond, a crystal-image
  bond or an unreadable table leaves the completed model available for review.
  Automatic selection and numerical ranking require both tables to match.
  The read-only assessment can reproduce the decision from the frozen files.

### Building an internal locked sugar during checked preparation

- When a proposed sugar fit moves its base too far, the diagnostic identifies
  the residue, site, atom, measured distance and configured limit in ångströms.
- For an internal locked sugar on the mutation card, checked PostMR accepts
  `--locked-sugar-site CHAIN:RESIDUE`. It finds the target, the host sugar and
  the installed NARestraints workbook. The local dictionary store can reuse a
  qualified entry or acquire one before model building. Checkpoint publication
  rechecks the current card with the source-bound construction that produced
  the model. Explicit source and temporary-parent choices work after relocation.
- The ordinary PostMR dictionary engine can now use one explicitly selected
  locked sugar alongside Coot substitutions. It reads the base anchors from
  the two chemical graphs and the NARestraints workbook, and reads the two
  backbone partners from the model. The prepared model, original dictionary,
  departing oxygen and retained sugar centres can be checked after relocation.

### Recovering a bond absent from the source dictionary

- An explicit dictionary acquisition can now recover from a stopped eLBOW
  attempt that printed all source bonds and one extra heavy-atom bond. Cedar
  changes the atom order seen by the reader, preserves the original source and
  its authority, and applies the usual native checks. The fresh request carries
  a compact reference to the failed attempt and can be reopened after relocation.

### Placing a locked sugar between its observed neighbours

- The base-anchored placement API can now read both covalent partners from the
  host model and its PostMR phosphate intent. It records the exact model and
  checks those links again when the placement is reopened.
- The same route can identify the departing phosphate oxygen from the source
  dictionary. It requires one flagged, singly bonded neutral hydroxyl on the
  phosphate. OP1, OP2 and their O1P/O2P aliases stay on the model. Disputed
  sources remain available for review. Existing placement records still open.

### Inspecting a refined base and the coordinate weights Phenix chose

- `nasolve cif-doctor assess --run RUN --checkpoint ID --refined-planes`
  measures each captured plane member against the fit to the other atoms. A
  long substituent can tilt a plane fitted through itself. The JSON receipt
  gives both distances and identifies fits with too few independent atoms.
- The same option measures a pendant carbon alkyne against the six C/N ring
  atoms named by its source graph. Ordinary and experimental refinements use
  the same reference even when Phenix gave the tip a different plane.
- AutoRefine uses Phenix's final printed Start/Final summary for the starting
  and final Rwork/Rfree. The history retains the earlier unscaled observation
  and shows the footer only as a final endpoint. Older or incomplete logs
  continue to use the first and last observed values.
- AutoRefine records the coordinate weight printed for each recognized
  reciprocal-space XYZ step in the round report. Incomplete or unfamiliar
  tables leave the weight unknown. The measurements do not affect selection.

### Carry captured Phenix reader settings through preparation

- Explicit typed-input requests can now retain reviewed sorting, CDL and
  full-monomer settings separately from geometric restraints through acquisition,
  stored preparation and the existing native workflow. Captured NCS settings
  replace the redundant generated definition; conflicting declarations refuse.
  Default requests and historical artifacts retain their original behavior.
  This adds a Python API opt-in, not automatic CLI/campaign activation.

### Recognizing atom-name spacing after ReadySet

- A new dictionary request can opt into comparing the exact atoms behind
  each restraint. ReadySet may move ordinary spaces within the four-column PDB
  atom-name field. The captured identities retain their usual fixed-width
  space padding rules. Cedar verifies that spacing against the native atom table and still
  requires every atom index, selection, symmetry operator, restraint target,
  plane and request order to agree. The saved choice travels with the result.
  Earlier requests continue to use their recorded comparison.

### Installed ligand source records

- The Python package now ships the source records for its 5CM, DP and DZ
  dictionaries. Each record identifies the original Git object and the
  checksum of the supplied CIF.

### Captured reader controls in literal restraint evidence

- A separate typed native-input artifact freezes explicit ordered PHIL roles and
  reviewed sorting/CDL/full-monomer reader controls with the complete capture.
  Inspection replays the unchanged restraint compiler. Ordinary execution
  refuses until its owner binds the controls; existing native and source literal
  artifact bytes and behavior remain unchanged.

### Reopening large checked preparations

- When verifying a compact ReadySet result, NASolve now releases the enclosing
  temporary files before reading a parent's individual repair proofs. The same
  archive checks and shared disk limit apply. Existing bundles retain their format.

### Starting B factors for a matched base

- An optional whole-sugar construction seed can borrow individual isotropic B
  factors from the host base. The NARestraints atom roles, complete separated
  base graph, isotopes, charges, hydrogen attachments and occupancies must agree.
  A missing or conflicting donor keeps the previous starting values and records
  the reason. Sugar and phosphate atoms retain their own seed values.

### Internal sugars in stored dictionary bundles

- A component can supply its catalogue workbook and the two reacting sugar
  ports when preparing a model with stored dictionaries. Cedar checks each
  partner against the declared backbone, preserves the source stereocentres and
  compares both the numerical group and the source polymer class with Phenix.
  The complete PostMR dictionary request freezes one copy of each distinct
  workbook and carries the site reaction through acquisition and recovery.
  The model must already contain the selected residue.

### Reopen large mixtures after ReadySet

- Cedar verifies the repaired parent and the ReadySet result in turn. It checks
  the complete parent again when comparing model and restraints. Mixtures whose
  two evidence sets exceed the temporary limit together can now reopen with the
  existing archive format and the same disk limit.

### Reopen large mixed-residue preparations within the working limit

- A completed multi-component preparation can now archive repeated native
  captures and intermediate repairs once per distinct file. The public model
  and restraints retain their usual paths. Each original intermediate can be
  read individually and checked against the sealed attempt after relocation.
  Earlier archives remain readable.

### Record both completed and interrupted mixed preparations

- New multi-component preparations that request automatic plane and bond repair
  record the original files of each repair stage separately. A stopped job can
  be verified even if it never published a dictionary. A fresh attempt keeps
  its own identity. The individual file, proof and total working limits still
  apply. Existing requests keep the policy written when they started.

### Keep complete repair evidence for mixtures of modified residues

- When a compact preparation exceeds the combined evidence allowance, Cedar
  stores each repair separately. The usual selector reopens each proof in order,
  verifies its chemical source, and checks the starting and repaired dictionaries
  against their own Phenix derivative results. It can publish a portable
  diagnostic bundle within the original storage limits. Existing expanded
  bundles and smaller preparations retain their format.

### Recognize verified aromatic rings when checking base planes

- The ordinary PostMR plane check now uses the bond orders in the supplied
  chemical definition when the isolated native check has independently verified
  an equivalent aromatic ring. It checks the identity of every affected bond,
  every atom, its charge and its neighbors. The selected restraints are checked
  again after ReadySet. A missing substituent is reported even when a separate
  base-pair plane includes it.
- An optional plane-generation job that finishes with chemically incorrect bond
  orders can now report the verified reason and retain the original evidence.
  A return code of zero alone cannot qualify its output. Earlier exact-order
  reports retain their original format and meaning.
- When combining repairs, checking the original or repaired dictionaries, and
  publishing the selected bundle, Cedar checks the shared file and byte
  allowance before reading the next payload. An over-budget request identifies
  the stage and both counts. Accepted records retain their storage format.
- `cif-doctor preparation-status` explains when all recorded workers stopped
  before the completion record was written. It reports a verified repair error,
  a pending ReadySet continuation and an exhausted attempt allowance when the
  corresponding records establish them. Reading status preserves the attempt.

### Preserve the two nonbridging oxygens when linking a phosphate dianion

- Fresh PostMR requests using `source-preserving-v2` can link a source
  phosphate whose disposable OP3 is singly bonded, negatively charged and
  carries no hydrogen. The reaction preserves the supplied OP1 and OP2 bond
  orders and charges. It requires an explicitly linked site in the same
  asymmetric unit and retains the original free-end and symmetry decisions.
  Previously recorded requests keep their original chemistry.

### Select dictionary input representation for each frozen source

- Checked PostMR and schema-2 campaigns accept `source-preserving-v2`.
  The recipe matches supported aromatic rings by the declared source graph.
  An exact-order choice binds the same strict native and site checks when the
  ring rules do not apply. A separate neutral thioxopurine rule preserves C=S
  while allowing the declared aromatic five-membered ring. Existing requests
  retain their recorded recipes.

### Preserve host B factors on restored DNA sugars and phosphates

- Fresh PostMR mutations carry the original isotropic B factors of corresponding
  sugar and phosphate atoms when coordinate restoration, element identity and
  occupancy agree. The mutation report names the transferred atoms. Ambiguous
  sites retain the existing values and record the reason. New base atoms and
  historical coordinate-only constructions retain their original handling.

### Preserve the base orientation when Coot matches the wrong ring atoms

- Ordinary DNA mutation can recover a mismatched glycosidic angle. It rotates
  the complete connected base about the single sugar attachment, checks each
  atom and measures the named angle again before and after Coot overlaps it.
  An unsupported or unsuccessful recovery still stops before replacement.
  This resolves the observed DP and IMC construction failures on the mixed
  scaffold. Existing checkpoints and chemical dictionaries require no migration.
- Explicit whole-sugar placement now preserves the three crystal-axis SCALE
  records written by Coot, allowing a freshly built scaffold to enter the
  existing locked-sugar placement and backbone checks.

### Identify the exact Refine Doctor source (C420)

- Refine Doctor now names the source checkpoint that meets its numerical gate,
  including when another checkpoint remains selected. Its incomplete-input
  diagnostic also identifies the requested source.

### Keep declared modified-site observations in Refine Doctor trials (C415)

- An explicit Python Refine Doctor call can now ask each ordinary checked trial
  to observe the modified sites declared by its preparation. Each trial retains
  its own parent model, source definitions and final native observation.
- The Doctor report records the request even if the Free-R audit stops the trial.
  Executed evidence remains on the individual checkpoint. Existing calls and
  reports retain their defaults, including rejection of unsupported counted ancestry.

### Measure the shape of a refined base and its linear substituents (C413)

- The explicit Python reader reports each captured local plane on the exact
  checkpoint model. It measures additional atoms implied by active 180° targets
  against that same plane. This makes whole-arm movement visible even when the
  alkyne angle screen passes.
- Positive-weight members define the fit. Missing planes, ambiguous fits and
  unavailable symmetry information remain explicit. This read-only report uses
  existing checkpoint records and adds no refinement force or selection rule.
  Existing installations and checkpoints require no migration.

### Declare an imide proton-loss source without changing its parent (C409)

- Add an explicit Python source operation for neutral N(H/D) between two
  C(=O/S) groups. Match chemical connectivity, not residue or atom names; require
  declared intent and a distinct output identity. Return new source bytes and
  provenance without editing a model, writing files or adopting the derivative.
- Remove only the chosen H/D, declare the localized N formal charge change,
  preserve remote chemistry and parent coordinate seeds, and omit stale neutral
  descriptors. Reject ambiguous charges, unsupported reactive state and numerical
  dictionary inputs. Reuse existing source validation, pruning and serialization.
- The existing generator and two-seed isolated qualifier accept the recorded
  DF/DT derivatives. This does not qualify Hg links, native formal-charge readback,
  optimizer convergence or refinement survival. Ordinary defaults, existing
  records, curated definitions and native workers are unchanged; no migration.

### Read final modified-site bond, angle and handedness deviations (C407)

- Add an explicit cold Python report for the scalar geometry already captured
  during refinement. Reuse the existing Cartesian calculations and execution/
  source/model checks; preserve global atom indices and separate selected-site
  from whole-model counts.
- Report recorded targets, achieved values, relative chirality signs and nominal
  deviations without approving chemistry or evaluating native energies. Missing
  conventions, unavailable observations and deferred terms remain explicit.
- Recheck the sealed source references after scalar, trigonal and triple reports.
  A source changed between initial validation and measurement now refuses instead
  of being reported under mismatched native provenance. Unchanged reports stay exact.
- Historical whole-inventory and triple reports, native workers, scientific
  thresholds and ordinary defaults stay unchanged. No new refinement or repair
  runs during inspection; no record migration is required.

### Observe declared modified sites without requiring a triple bond (C406)

- Add explicit Python `execute_autorefine(observe_declared_sites=True)` for the
  ordinary checked runtime. Select graph-valid projections from the exact checked
  preparation, including non-triple residues; keep default triple-only scope.
- A new v9 request policy reuses the exact frozen v3 native helper. The cold site
  reader reports authenticated heavy atoms and effective intra-site terms without
  approving chemistry. Descendants must explicitly retain the observation choice.
- Historical requests/workers remain unchanged. Counted combinations, CLI/default
  activation, hydrogen/cross-site completeness and general repair remain outside
  this option; unavailable evidence and absent triple screens stay unassessed.

### Inspect actual refined trigonal geometry (C404)

- Add an explicit read-only Python report of source-selected trigonal carbon
  shape and captured intra-site planes from Phenix's authenticated final state.
  Reuse the existing chemistry selector and geometry calculations; report plane
  presence, positive member weights and achieved shape separately.
- Reuse the same model/source/execution checks as the existing triple report,
  whose output remains unchanged. Missing or unsupported captured scope stays
  unassessed; no new capture, force, threshold, selection or default is introduced.
- This report covers only already captured sites. It does not qualify every
  modified residue, infer symmetry planes or approve chemical survival.

### Archive working copies after automatic bond preparation (C402)

- Let newly published v4 preparations use the same bounded archive and cleanup
  owner as v3. Automatic bond discovery no longer leaves all successful working
  copies beside the published model and restraints.
- Preserve older and unknown layouts, historical publication, read-only inspection,
  failed or uncertain work, and public model/restraint paths. Interrupted cleanup
  remains recoverable; cleanup errors cannot hide an unreadable scientific result.
- No chemistry, schema, refinement setting or checkpoint selection changes.

### Explicit longer coordinate control (Willow review candidate)

- Add Python-only `counted-xyz-fixed-unit-100-v1` with a configured cap of 100,
  mandatory final pair measurements, fixed unit weights and the existing
  one-cycle/all-site XYZ constraints. Native stopping may occur earlier.
- Bind fresh v8 worker/admission/driver evidence to explicit cycle-v2 scope;
  preserve written-model proof, pair intent, final capture and review lineage.
- Preserve all v3–v7 worker bytes, old ten-iteration bounds, and defaults.
  Existing records need no migration; new v8 records require a supporting reader.
  No force, diffraction algorithm, normalization or scientific acceptance change.
- C400 completes the matched native/zero/full mechanics qualification. Pair
  geometry improves in the full arm, but all arms stop early; this does not
  demonstrate convergence or an accepted repaired model.

### Read final geometry after numbered native stage labels (C394)

- Keep reading a recognized Phenix step table through stage names such as
  `1_realsrl2`, so its completed `end` row supplies final bond/angle summaries.
  Incomplete or malformed tables still do not supply final geometry. These remain
  pooled native values, not covalent-only chemical acceptance.
- No refinement, worker, schema, weight, threshold or checkpoint change. Existing
  saved reports remain unchanged; the fix applies when parsing log text anew.

### Retain pair measurements from the actual refined model (C391)

- Add explicit `counted_pair_geometry=True` to the Python counted control. New
  execution policy v7 measures after counted ownership closes, while the existing
  native correction/writer context still owns the final model. Bind hierarchy,
  scattering and exact written bytes; preserve the original provider selection.
- Reuse the existing compact archive and pure pair reporter. Cold reads require
  no Phenix execution. Diagnostic energy calls remain separate from refinement
  evaluations; covalent geometry and scientific acceptance remain unassessed.
- Preserve all v3–v6 worker bytes and ordinary defaults. New records require this
  reader; v7 descendants cannot silently drop final-state evidence. Failed captures
  retain partial outputs. No force, weight, threshold, CLI or selection change.

### Report intended pair geometry consistently across providers (C390 / W131)

- Integrate Linden's optional read-only pair report, preserving the same physical
  measurements when Phenix and NASolve split the intended terms differently.
  Source/recipe/atom identity, actual force coordinates and coverage must agree.
- Keep unweighted physical deviations separate from energy. Unmatched native
  restraints remain unclassified, including edits; this report does not infer
  covalent chemistry, choose weights or change refinement. Existing records with
  no measured attribution remain unassessed. Native helpers and defaults are unchanged.

### Preserve newly supplied restraints in counted AutoRefine (C389)

- Explicit counted controls can accept additional restraint files through the
  ordinary input preparation and checkpoint inheritance paths. Capture their
  portable references before allocating a round and verify the same source bytes
  before freezing the native request; changed sources cannot be silently adopted.
- Keep original files, exact namespace adaptations and source order. Relative
  run/dataset/repository anchors are required for this explicit mode; ordinary
  explicit-path behavior is unchanged. New terminal-protection records and
  experimental phases remain outside this qualification. No native helper,
  schema, force, weight or acceptance change.

### Keep chemical readback alongside counted pair forces (C388)

- Explicit v6 counted controls can retain the existing source-selected triple-bond
  observation through actual refinement. The unchanged native worker combines
  that observation with its exact written-model check; default and v5 scope stay
  unchanged. Older readers reject this newly supported combination explicitly.
- Preserve site/component/source-byte identity through ordinary pre-allocation,
  frozen-input checks, explicit continuation and cold checkpoint lineage. A later
  counted child cannot silently drop or substitute inherited chemistry projections.
- Actual matched PDU-containing controls show no output change when observation
  is enabled, including one nonzero added plane-parallel term. This qualifies
  coexistence only: the short fixed-weight control has poor diffraction agreement,
  and broader PDU/DF survival remains open. No targets or weights were tuned.

### Read final geometry from Phenix step summaries (C387)

- AutoRefine now reads bond/angle RMS deviations from the explicit final `end`
  row of the recognized native step table, alongside the existing legacy format.
  Initial-only blocks and weight-search candidates do not stand in for final
  geometry; incomplete, malformed or nonfinite new-format results remain absent.
- Preserve log order when formats coexist. These are Phenix's pooled native
  summary values, not covalent-only statistics or complete additive-pair evidence.
  No force, weight, acceptance, checkpoint selection or historical record changes.

### Carry explicit pair forces through the ordinary refinement owner (C386)

- Add the Python-only `counted-xyz-fixed-unit-v1` control to AutoRefine. Require
  explicit one-cycle/one-process/XYZ-only settings and original pair recipe/source;
  preserve the ordinary defaults. The existing owner seals actual preflight,
  consumes its exact preparation and saves a usable result as unselected REVIEW.
- Request v6 explicitly, preserve inherited original intent, and validate native
  written-model identity before saving the checkpoint. A fresh request can take
  a v5 ancestor forward without upgrading its old evidence. Unknown launch state
  remains a preserved error, never a fabricated no-launch result.
- Permit an explicit recipe-frame choice, recorded in the parameters/report.
  Unsupported phases, chemistry projections and new extra/terminal protection
  refuse before round allocation; existing inherited protection remains checked.
  No native-helper, CLI, campaign, default-weight or scientific-acceptance change.

### Bind a counted checkpoint to the model Phenix actually wrote (C385)

- Add explicit counted execution policy v6. Reuse the existing final-writer
  callback to capture a fresh native output path before Phenix increments its
  serial, then bind the completed file's exact bytes to the unchanged native
  atom state and the published usable checkpoint. Previous or modified models
  refuse even when their own checksums are valid. Failed writers retain their
  original error and partial files; they cannot claim a completed export.
- Continuation retains its inherited policy and refuses loss of v6 output proof.
  Freeze historical v4/v5 helper bytes separately; older evidence keeps its
  original narrower meaning. Default v3 and scientific settings are unchanged.

### Refuse a missing refinement step in counted ancestry (C384)

- Explicit counted continuation now refuses an intervening refinement with no
  execution receipt, including through a later manual child. Only the existing
  declared manual-import checkpoint may omit its own native execution record.
  Refusal precedes new runtime allocation and preserves all earlier files.
  Native helpers, schemas and ordinary defaults are unchanged.

### Reuse checked policy copies during counted continuation (C383)

- Accept the existing round-local refinement-input receipt in explicit counted
  continuation. Validate its exact namespace-only copies against the selected
  parent's unchanged ordered sources before preparing runtime files. Wrong parent,
  round, contents or missing publication proof refuse. Original input semantics,
  native helpers, schemas and ordinary defaults remain unchanged.

### Preserve original pair intent across registered descendants (C382)

- Add explicit counted continuation using existing checkpoint lineage, inherited
  inputs and compatible-model rebind, with fresh preparation/admission per round.
  Original recipe/source remain exact; ordinary defaults and native helper pins
  do not change. Direct and compatible manual descendants are supported explicitly.
- Existing checkpoint validation rejects changed original intent or an intervening
  refinement that lost it, without recursive registry reads or new schemas.
  Ordinary AutoRefine/Doctor integration, broader protocols and chemistry-projection
  combinations remain separate; short-cycle completion is not scientific acceptance.
- Record the shared small science-checkout convention: local sibling
  `ScienceCheckouts/AGENT/` visual reports link exact evidence after substantial
  work, without duplicating raw scientific storage or authorizing publication.

### Preserve explicit pair intent through preflight and refinement (C381)

- Add opt-in v5 request schema 2 and immutable counted admission to the existing
  execution owner. Save original pair recipe/source, validate the current parent,
  freeze qualified source, and consume the exact actual preflight preparation.
  Compact preparation uses the existing archive owner and temporary read views.
- Bind successful native outcome to admission and exclusive durable launch marker;
  preserve first errors and partial outputs. The marker prevents duplicate starts,
  not process-liveness checks. Completed relocated runs remain readable; pending
  moved commands require a fresh anchored attempt.
- Refuse ordinary AutoRefine/Doctor continuation before allocating a round if its
  ancestry carries counted intent that would be lost. Positive descendant
  continuation remains separate. Default v3/CLI and old schemas retain their meaning.
- Initial scope is one all-site XYZ cycle/process, fixed unit weights, 1–10 iterations,
  and no chemistry-projection combination. New records require updated readers;
  no migration, broader scientific acceptance or automatic activation is implied.


### Package the maintained pair-recipe library for refinement integration (C380)

- Integrate the exact complete library dependency set from Willow/W118 under its
  existing `nasolve` module paths, with its existing tests and comparison script.
  Recipe preparation/rebind and native compilation no longer require a sibling
  worktree. Add the existing optional `topology` Gemmi dependency; native imports
  remain lazy. No new console scripts, defaults or automatic pair activation.
- Check qualified refinement helper bytes before allocating an AutoRefine/Doctor
  round, and before a direct freezer creates its runtime directory. Missing or
  changed helpers leave no new round; the freeze still rechecks actual bytes.
- This is a bounded source integration, not a full Willow merge. Existing Cedar
  native profiles and historical frozen helpers remain unchanged; durable counted
  admission and continuation are still pending.

### Keep a truthful record when preflight evidence is refused (C379)

- Checked AutoRefine now saves an unusable failed checkpoint when Phenix returns
  zero but NASolve rejects its preflight evidence. Record native preflight zero,
  refinement `NOT_LAUNCHED`, and the original typed refusal separately; preserve
  partial evidence and the previously selected checkpoint.
- A distinct schema-2 outcome envelope retains raw files by anchored hashes even
  when their contents are invalid. Cold reads never repair evidence or grant
  admission. Missing, altered, added or symlinked evidence refuses; existing
  schema-1 success/failure meanings and native helper versions stay unchanged.
- New refusal records require the updated reader. No artifact migration, retry,
  counted-force activation or change to scientific acceptance. Changed request
  inputs/code still prevent publication rather than becoming a valid receipt.

### Keep checked pair restraints attached through one native cycle (C377)

- Add an explicit prepared refinement lifetime around the unchanged v4 runtime:
  authenticate the native driver, reuse the checked starting restraints, and keep
  the same model through refinement and final writing.
- Read the actual prepared protocol, refuse unsupported or repeated entry,
  preserve foreign hooks on failure and retain the original error cause. Do not
  add a final energy evaluation for bookkeeping.
- Initial qualification is one all-site XYZ cycle/process, fixed unit weights and
  at most ten iterations. This is not a scientific default; ordinary AutoRefine,
  Doctor and saved execution policies are unchanged. Durable admission and broader
  protocols remain separate work.

### Reuse the checked starting restraint setup without replanning (C375)

- Explicit prepared observation can also bind existing torsion/chirality and
  other bonded targets plus outer normalization, using the existing fingerprint.
- Reconstruct an unentered counted owner from the exact stronger record without
  selecting providers again or evaluating forces. Recheck initial atom state at
  entry; ordinary optimizer movement afterward remains allowed.
- Default pair-only observations and frozen execution versions retain their
  meaning. No ordinary activation, new execution owner or target changes; durable
  request/preflight authority and actual phase integration remain separate.

### Preserve competing native hooks under explicit runtime v4 (C372)

- Restore only owned kernel, final-writer and monomer-summary bindings. Preserve
  foreign replacements and report failed ownership, including interrupted calls.
- Add explicit programmatic v4 selection through the existing execution owner.
  Ordinary default v3 freezes its exact prior helper bytes from compact checked
  package data; historical v1/v2/v3 reads and chemistry checks remain unchanged.
- New v4 records need the updated reader. No CLI/default change, artifact migration,
  added-force activation or new execution/storage framework.

### Read actual prepared pair restraints before selecting providers (C371)

- Add an explicit read-only composition of the existing recipe compiler, native
  policy/state observer and initial provider selector. Bind the actual native
  inventory, source/frame and both atom representations; reject changed state.
- Return existing detached records without forces, files, adapters or a new
  persistent schema. Preflight lineage, immutable admission and actual refinement
  remain the enclosing execution owner's responsibility. Default paths unchanged.

### Keep added pair forces in their declared crystal frame (C370)

- Refuse explicit counted ownership when the actual native cell/group differs
  from the validated source recipe, even if its new native policy is internally
  consistent. Preserve the existing cell tolerance and equivalent group aliases.
- Check before installing adapters. No new artifact schema, migration, automatic
  refinement activation, target changes or modification of frozen v3 runtime.

### Recognize existing refinement usage observations during direct calls (C369)

- Explicit counted ownership can authenticate the existing frozen runtime's exact
  observation function and closure, with one extra runtime-source pin. Preserve
  its unique usage rows, verify history growth and reject changed retained records.
- Keep the plain-kernel route, historical runtime bytes and v1/v2/v3 readers
  unchanged. No new correction installer, runtime activation or migration. Global
  cleanup changes remain gated on a separately qualified runtime version.

### Own explicit added pair forces during direct native calls (C368)

- Add an opt-in process-local owner for a fresh, source-qualified pair contribution.
  Bind actual model/scattering sites, complete fixed native inputs, actual call
  settings and native-owned buffers; count each selected contribution once before
  the native normalization. No automatic provider selection or refinement activation.
- Poison failed calls and entries; verify lifetime and restore only owned instance
  adapters. Retain the original native code qualification across cached admissions.
  The added profile is scoped to Phenix 2.2.1-6174 on Darwin arm64; historical C331
  admission/profile and frozen artifacts remain unchanged. No migration required.

### Share complete native-policy observation without widening admission (C367)

- Reuse one complete fixed-input traversal for future native owners. The existing
  callback-free guard retains identical records, native profile and refusals;
  reading fixed inputs alone does not authorize an adapter or force contribution.
- New captured callers must pin the changed helper source. Historical captured
  helpers and artifact schemas remain unchanged; no migration or force activation.

### Carry explicit custom chemistry through ordinary Coot preparation (C366)

- Ordinary checked PostMR accepts frozen sources and qualified per-component
  projection/parent choices before Coot. Existing planning, per-site selection,
  source composition and request lineage retain their independent validations.
- Reject mismatched source/component/site/model/consumer/phosphate choices before
  construction. Preserve partial outputs and refuse in-place retries. Explicit
  multiple-plane recipe selection is forwarded; default behavior is unchanged.
- The mixed-end DY control passes actual Coot and relocated request readback.
  No automatic alias, pairing rule, ReadySet execution or refinement approval.

### Distinguish chemical sources from construction restraints (C365)

- Projected construction now joins the selected acquisition source to the original
  qualified chemical source and its authority. Numerical Coot dictionaries retain
  their independent exact-file checks and declared chain-end derivation.
- This admits the real mixed-end DY construction through prepared-request intake
  and cold readback. Non-projected lineage keeps its original exact-byte rule;
  a numerical dictionary cannot be substituted for the qualified chemical source.

### Keep the chemical inputs used to compose a custom residue (C364)

- The existing source freezer can retain explicitly selected backbone/base inputs
  and reproduce the exact composed source and derivation during readback.
- Complete requests carry that small closure after relocation. Older selection
  modes keep their exact bytes; composition does not grant numerical qualification,
  mutation activation or a base-pairing rule.

### Retain why each construction dictionary was chosen (C363)

- Ordinary construction lineage can retain the existing canonical-input projection
  bundle, checking exact input, actions, phosphate intent and consumed site dictionaries.
- Complete requests preserve that same closure and compare its declared ends/links
  against the actual prepared model. Cold replay requires no original paths or SDK;
  old lineage defaults remain unchanged and no scientific acceptance is implied.

### Prepare modified dictionaries before building the modified model (C362)

- The existing site preparer accepts explicit canonical input identities and
  declared end states. It derives construction dictionaries from qualified sources
  without relabelling coordinates or requiring an already-mutated model.
- A separate preconstruction policy replays after relocation and exposes only
  canonical input/projections. Actual constructed-model/native qualification is
  still required; existing preparation defaults and chemical rules are unchanged.

### Recognize unchanged residue names despite Coot field padding (C360)

- Permit only component-name padding differences in the existing explicit input
  identity proof. Coordinates, occupancy, B factors, element, charge, atom names
  and all other nonserial fields retain their exact checks; emitted fields stay raw.
- Record a distinct nested policy/count only when padding actually differs and
  independently reconstruct that proof. Byte-exact cases retain the old record.
  Phosphate/source/serial-reference guards remain required; no DF repair is implied.

### Build different end states of one residue in the same Coot request (C359)

- Accept explicit per-site dictionaries for supported non-curated DNA overlap
  sites. Reload the chosen dictionary before each monomer, including fallbacks;
  check actual heavy atoms and retain the same choice through context/restoration.
- Existing construction lineage records these exact run-local files under an
  opt-in policy and carries them through complete-request freezing/relocation.
  Defaults and historical readers stay unchanged. This does not choose end states,
  qualify a source or automatically register custom mutations.

### Plan a custom mutation from its explicit chemical source (C358)

- Allow an explicit source dictionary and canonical parent for requested non-curated
  targets. Check the existing DNA graph/chi frame and declared D-deoxy stereochemistry;
  reject incompatible, changing or ambiguous sources before construction.
- Preserve ordinary catalogue planning and action schemas. This opt-in planning API
  adds no registry entry, pairing rule, numerical qualification or automatic CLI route.

### Freeze explicitly selected custom chemical sources (C355)

- Accept exact non-curated source files through the existing frozen-source owner,
  with a distinct opt-in policy and recorded component choices. Preserve curated
  precedence and all ordinary default output bytes; reject changing or invalid files.
- Existing component acquisition and complete requests consume these frozen inputs
  after relocation. Selection grants no native qualification, automatic mutation,
  pairing rule or implicit registry entry; chemical validation remains required.

### Read chemical references from the installed package (C354)

- Add exact manifest/checksum/component-bound reference lookup and explicit DNA
  composition through the existing compositor. Package and ZIP-resource use
  return the same source bytes with package anchors, without temporary paths.
- Keep metadata claims separate from native qualification. No implicit Y/DY
  alias, curated dictionary, numerical generation or automatic mutation is added.

### Retain canonical-parent proof through ordinary preparation (C353)

- Bind explicit canonical input to original construction bytes, actions and
  passthrough policy; include only its declared models/dictionaries/proof in the
  ordinary lineage and complete-request copy. Missing or contradictory proof refuses.
- Use a distinct opt-in lineage policy. Historical records/default construction
  remain unchanged; cold relocation reconstructs the proof without native tools.
  This establishes provenance, not chemical qualification or automatic selection.

### Preserve inspection of an unlaunched generation timeout (C352)

- Read the original negative receipt when the allowance expires after capability
  checks but before builder launch. Verify matching stopped capability evidence
  and the absence of a candidate phase, output or chemical-success claim.
- Preserve the exact failure and all artifacts. This grants no native usability,
  plane support, fallback or retry authority; writers and historical workers stay
  unchanged. Relocated inspection launches nothing and writes nothing.

### Preserve single bridges between independently qualified rings (C350)

- Add separate opt-in representation and reader-input policies for supported
  isolated neutral C/N rings. Clear a contradictory aromatic flag only on a proven
  single bridge in a recorded reader copy; preserve original source, bond order,
  hydrogens, charge, stereo and coordinates.
- Require native readback to keep the bridge single. Existing policies/default
  bytes/native worker remain unchanged. Add the unmodified public PIM fixture;
  no automatic mutation or numerical-restraint change follows.

### Carry explicit canonical parents through ordinary Coot construction (C349)

- Let the existing constructor accept source/template choices for selected
  overlap sites. Freeze and validate a canonical input before its usual Coot call;
  original models/actions still own phosphate context and restoration.
- Save initial/final models, shared dictionary copies and per-site pure proofs.
  Cold readback reconstructs every step without native execution; corrupt evidence
  and in-place retry refuse. Default callers and historical receipts are unchanged.

### Build an explicit canonical parent from a modified DNA base (C348)

- Add a pure opt-in constructor that places a complete caller-supplied canonical
  base while retaining the input sugar, phosphate atom set and glycosidic anchor.
  Require a compatible source graph, sugar hand and complete coordinate frame.
- Return bytes and hash-bound provenance without editing inputs or choosing end
  chemistry. Ordinary mutation activation and native qualification stay separate;
  existing callers, numerical targets and frozen construction code are unchanged.

### Check that Coot actually made the requested canonical residue (C347)

- Read the actual residue identity after native canonical mutation, including
  the temporary parent used to place a modification. A success return code with
  an unchanged or missing residue now stops before that parent is used.
- Keep original models/partial evidence and historical script generation intact.
  This adds no reconstruction, chemistry change or mutation alias.

### Carry explicit chemistry rules into DNA classification for construction (C343)

- Forward the optional bond-representation policy through the existing DNA
  metadata adapter and both native checks. Explicit receipts record the choice;
  default callers and their receipt shape stay unchanged.
- Source DNA classification still owns the header. All chemical/numerical rows
  remain intact; aromatic equivalence cannot invent nucleotide chemistry.
  Internal DY Coot/Phenix mechanics pass assessable checks. Free-end DY,
  ReadySet/refinement and ordinary alias activation remain separate gates.

### Compose a custom base with an explicitly chosen DNA source (C342)

- Add a pure, opt-in source compositor: retain the complete reference base and
  the explicitly selected deoxy-DNA sugar/phosphate, including their declared
  hydrogens, charges, isotopes and stereochemistry. Record both source hashes and
  each atom's origin; refuse incompatible hands, unsupported links or ambiguity.
- Reuse established whole-base transport and connected atom ordering. Emit a new
  chemical source with constructed seed coordinates, never numerical restraints
  or a model mutation. Original sources and existing frozen policies stay intact.
- Linked/terminal preparation, native consumers and mutation activation remain
  separate gates; source OP3 is a declared leaving-group cap, not model authority.

### Recognize explicitly declared neutral five-membered aromatic rings (C340)

- Add an opt-in representation rule for isolated neutral C/N rings with two
  localized double bonds and one valence-complete pyrrolic nitrogen. Preserve
  source hydrogens, charges and single bridge substituents; reject incomplete
  conversions, fused rings and unrelated chemical changes.
- Reuse existing generation, qualification and cold-replay paths. Historical
  policies/defaults remain unchanged. This permits DY's declared triazole to reach
  isolated native qualification; it does not activate mutation or certify geometry.

### Read complete CCD model coordinates as a declared generation seed (C339)

- Accept the standard `model_Cartn_x/y/z` component-coordinate family when the
  previously supported ideal and plain Cartesian families are absent. Record
  that these coordinates are not independent ideal validation or final targets.
- Preserve old seed precedence and output bytes; partial preferred families,
  missing/nonfinite axes and ambiguous chemistry still refuse. Reuse the existing
  source-preserving generation owner without a DY-specific path or new defaults.

### Report selected chemistry from the actual refinement manager (C338)

- The explicit checked-plane-force route now observes source-declared triple-bond
  sites in the actual Phenix manager. Keep only selected heavy atoms, definitions
  and local restraint terms; bind full native precision and the exact written
  model to the existing round receipt. No extra native job or whole-model capture.
- Reuse the established triple-bond screen in ordinary AutoRefine reports and
  checkpoint metrics. A real concern keeps the output usable and requires review
  instead of automatic selection; an unavailable optional observation is explicit
  and does not discard usable refinement output. Existing thresholds are unchanged.
- Version the frozen helper to v3 while preserving cold v1/v2 readers and bytes.
  Exact-checkpoint readback automatically uses v3 evidence when present; an explicit
  separate interpretation remains separately labelled. No default activation,
  historical rewrite, new process owner or whole-ligand approval.

### Read achieved chemistry for an exact refinement checkpoint (C336)

- Add a read-only Python report using the chosen checkpoint's own checked
  preparation, declared site projections and exact final model/ordered restraints.
  Reuse existing native receipt and triple-bond screens; keep target quality and
  achieved coordinates separate. Missing evidence remains unassessed.
- Explicitly distinguish separate final-model interpretation from the actual
  refinement manager. No native job, adoption, checkpoint change, new chemical
  threshold or default activation. Registry callers retain their public contract;
  one read reuses its already validated preparation results.

### Package the retained-triazole DY chemical reference (C335)

- Ship a named CIF chemical definition/coordinate preview and hash-bound identity,
  stereo, SMILES and provenance record under `data/chemical_references`.
- Queue ordinary DY mutation and native/refinement qualification through existing
  source/context owners. This adds reusable reference data, not operational
  restraints, an enabled mutation alias or a ChemDraw importer.

### Carry discovered bond corrections through model preparation (C333)

- Add explicit `automatic_bond_targets=True` to checked Python preparation and
  its existing request owners. Source connectivity selects the neighborhoods;
  one captured native library supplies supported target proposals. Existing
  attribution, derivative checks, original fallback and ReadySet remain in charge.
- Freeze discovery intent and exact per-attempt decisions, revalidate them on
  offline read, and retain existing v4 capture limits. Conflicting manual choices
  refuse before work. Omitted choices, historical requests and CLI/campaign
  defaults remain unchanged; this does not approve achieved refinement geometry.

### Discover source-bound bond-target candidates (C332)

- Add read-only automatic proposal of differing supported targets from source
  connectivity and the exact captured Phenix library. Reuse existing reference
  qualification and preserve matching, unsupported and separate nuclear-target
  cases without assigning a new acceptance threshold or changing uncertainties.
- Emit bounded explicit pair choices for existing repair tools. Automatic request
  wiring/adoption remains separate; no default, native process or historical change.

### Guard live Phenix contact rules without changing them (C331)

- Add an explicit bounded, read-only snapshot/comparison API for the qualified
  native parameter tables, atom assignments, exclusion/symmetry inputs and actual
  evaluation settings. Preserve unused entries and exact symmetry multiplicity.
- Separate legitimate neighbour-cache rebuilding from fixed policy; reject
  unsupported settings/builds and malformed baselines. Ship the required native
  profile. No ordinary caller/default, chemistry, checkpoint or historical change.

### Deliver explicit bond choices from normal preparation (C328)

- Accept explicit source-neighborhood atom pairs through the checked PostMR Python
  entry and ordinary request constructors. Reuse the existing reference, repair,
  fallback and immutable request owners; selected lengths still come from the
  checked native library. Malformed choices fail before tool setup/source writes.
- These fresh requests use C327's v4 capture partition. Omitting the option keeps
  v3/default behavior; no CLI/campaign option, automatic target selection or
  historical migration. Recovery retains the saved choices.

### Carry explicit bond choices through complete preparation (C327)

- Freeze and revalidate the existing source-bound bond choices in complete
  requests, bind the prepared child to that choice and preserve it through
  continuation, archived readback and fresh attempts. Calls omitting the option
  retain their previous shape and behavior; no CLI/default activation.
- Add an explicit v4 artifact policy separating captured native states from
  derived repair evidence. Per-group/file and shared archive expansion bounds
  remain fixed; the permitted logical working footprint gains one bounded group.
  V3 remains the default, and old failed requests are never reinterpreted.

### Try explicit bond targets through the existing prepared repair owner (C326)

- Freeze explicit source-neighborhood bond choices in immutable prepared requests.
  Use one checked native library, target-only candidates, full native attribution
  and final derivative checks before existing whole-bundle selection/publication.
- Preserve exact inputs, bounded deadlines, stopped-process recovery, verified
  fallback and compact runtime evidence. Existing calls omit the new option and
  retain their previous behavior. No CLI/default activation or new process owner.

### Replay historical construction from an installed package (C325)

- Ship the exact public canonical scaffold needed by C62/C63 construction replay
  as dedicated package data, removing its accidental dependency on a Git checkout.
- Preserve explicit historical runtime inputs and all hash/size checks. Saved
  reports and scientific behavior are unchanged; ordinary MR catalogue packaging
  remains separate.

### Compose explicit reference-backed bond repairs with existing checks (C324)

- Add optional bond-target stages to the ordered repair chain, sharing one checked
  native energy library. Preserve exact model/PHIL/consumer context, dictionary
  order and component ownership through every transition.
- Reuse source qualification, full native identity, derivative checks and the
  verified original fallback. New bond chains use v2; historical linear/plane
  chains keep v1. No ordinary executor or automatic-selection change.

### Bind numerical references to the library Phenix actually opened (C323)

- Capture one bounded native energy-library lookup from the selected installation,
  retaining module/resource identities and agreement between native parsed tables
  and the frozen CIF. Cold readers need no installation or saved-code execution.
- Bind source-selected reference rows and durable bond attribution to the same
  complete native consumer. Preserve failed/uncertain attempts; do not substitute
  a guessed library, approve chemistry, recalibrate strengths or select repairs.

### Preserve replayable native bond-target evidence (C322)

- Add bounded owned execution and read-only relocation-safe replay of complete
  bond-target energy/force attribution. Freeze exact source, supplied reference,
  ordered native captures and maintained evaluator; retain failed attempts.
- Share the existing plane-attribution lifecycle, preserving historical plane
  worker identities, policy and report format. The bond adapter uses compact
  inventory references and never executes captured code during inspection.
- Reference authority, source chemical approval and automatic repair selection
  remain separate; no default route or native SDK change.

### Attribute bond-target changes to their actual native energy and forces (C321)

- Add a fixed-point gate that requires local native bond evaluations to explain
  the whole model's energy/gradient change while retaining all other terms/counts.
- Preserve actual native slack, limit and top-out options instead of assuming a
  harmonic bond. Kernel/reference authority, derivative validation and ordinary
  adoption remain separate; existing numerical tolerances are unchanged.

### Check target-only dictionary delivery across the full native model (C320)

- Add read-only qualification of exact source/reference bond-target candidates
  against complete before/after native captures, including every modeled copy.
  Preserve strengths, component origin, coordinates, phosphate/link terms and
  all other captured definitions/proxies; reject unexplained changes.
- Reuse existing candidate, capture and repair-context validation. This diagnostic
  does not approve a supplied parameter reference or change ordinary selection.

### Report malformed checked-refinement policies consistently (C319)

- Reject non-text policy identifiers through the existing checkpoint error path,
  preserving read-only inspection and the original evidence instead of leaking
  a Python type error. Valid v1/v2 records and native helpers are unchanged.

### Preserve current refined ADPs in checked final outputs (C318)

- New checked refinements synchronize the native output hierarchy with Phenix’s
  actual refined displacement parameters immediately before final export. Refuse
  non-ADP disagreement or changed scattering/geometry; preserve failed attempts.
- Version the frozen helper and require completed output-state evidence for new
  successful checkpoints. Retain exact v1 source identities and read-only legacy
  validation; historical models and checkpoints are not rewritten.
- Existing explicit checked-plane-force selection and ordinary process/checkpoint
  owners remain. No installed Phenix edit, new chemical target or default activation.

### Compare and isolate linear-neighborhood bond targets (C307)

- Add an explicit, coordinate-free comparison of source-declared triple bonds
  and their adjoining heavy-atom single bonds with supplied MMFF94s references
  or exact source-compatible energy-library rows. Missing/wildcard library
  matches remain unsupported; no atom type is silently assigned to the dictionary.
  Report target differences without assigning a new acceptance threshold.
- Prepare separate diagnostic candidates changing only explicitly selected
  equilibrium lengths. Preserve all existing ESDs, chemical declarations,
  coordinates and other restraints; reject changed source graphs, incomplete
  reference coverage and ambiguous edits. References are not authenticated or
  scientifically approved by this comparison, and ordinary repair is unchanged.

### Keep successful preparation cleanup connected to its storage policy (C304)

- Restore the existing storage-policy export used by ordinary post-publication
  cleanup, avoiding an import failure after a checked model has been saved.
- Keep automatic cleanup limited to the current layout. Historical layouts,
  explicit archive readers, exact-result validation and failure preservation
  retain their existing behavior; no chemistry, schema or allowance changes.

### Avoid duplicate final preparation validation (C303)

- Let the existing final sealing operation perform complete child/result validation
  once, then check the unchanged frozen deadline and artifact bounds before success.
- Reuse identical pure numerical calculations only within that seal, using the
  existing bounded inspection scope. Changed inputs still recalculate; file,
  ownership and checksum checks remain fresh. Failed attempts remain preserved.
- No schema, timeout allowance, chemistry or default-route changes. Fresh native
  PDU execution on this fix remains required before claiming refinement survival.

### Bound complete preparation by its actual child owners (C302)

- Fresh checked requests use artifact policy v3 to count the owned repair attempt
  separately from parent preparation. Preserve each part's existing file/byte
  limits and the shared archive expansion limit; no unlimited storage allowance.
- Archive and retention readers use the same boundaries and exact frozen policy.
  Existing v1/v2/absent-policy requests retain their meaning; older readers refuse
  v3. Preserve failed old attempts and retry through a fresh request/run.

### Restore mixed canonical/modified construction after Coot renumbering (C301)

- Include declared normal-base mutations in explicitly bound serial-only repair
  when Coot renumbers a mixed batch. Validate actual input/output identities;
  retain historical context behavior without the new policy.
- Keep graph transport, internal OP3 removal and final phosphate validation under
  their existing rules. Audit the separate serial scope; retain failed attempts
  and mark discarded scope as attempted after final-proof rollback.

### Carry checked plane forces through campaigns and Refine Doctor (C300)

- Schema-2 campaign presets may explicitly set `autorefine.checked_plane_forces`;
  preserve the frozen choice through planning, relocation and both refinement
  stages. Absent choices keep existing defaults and serialized policy identity.
- `refine-doctor --checked-plane-forces` and its API pass the same configured
  native Python to every trial. Reuse AutoRefine's ancestry/prerequisite checks
  before work allocation; preserve current selection and exact child evidence.
- Record the request in Doctor reports. Unsupported native implementations still
  refuse through the qualified runtime; no SDK or chemistry/default changes.

### Preserve checked plane forces through explicit CLI continuation (C299)

- `autorefine --checked-plane-forces` uses the configured Phenix Python and the
  qualified, frozen runtime. Defaults remain unchanged.
- Keep native zero-cycle setup files separate from refinement outputs. Retain
  older request formats for read-only inspection after relocation.
- Require explicit checked continuation from a corrected ancestor, including
  manual children; refuse before native work or a new round. Other branches are
  unaffected. No chemistry, selection threshold or installed Phenix edits.

### Bind explicit plane-force correction to refinement checkpoints (C298)

- AutoRefine's opt-in API freezes the qualified helper and ordered inputs under
  its existing numbered round. Build/check the native model at zero cycles before
  refinement; a zero exit without complete preflight evidence cannot proceed.
- Seal success/failure evidence and validate source, ancestry, parameters, usage,
  cycle count and files on read-only checkpoint inspection, including relocation.
  Preserve failed attempts/current selection and legacy checkpoint behavior.
- No CLI/default activation yet. Isolated preflight output naming and explicit
  corrected-parent continuation remain gates before exposing the command.

### Explicit qualified native refinement execution (C297)

- Add a maintained native-program helper for the tested parallelity correction.
  Verify the exact qualified native source/platform profile, retain failures and
  complete parameter/process usage observations, and restore the original binding.
- Deduplicate observations across repeated evaluations. Caller-owned processes,
  inputs, preflight and checkpoint publication remain outside this helper. No
  ordinary command/default activation, installed SDK edits or chemistry changes.

### Check complete plane parameters before native evaluation (C296)

- Explicit parallelity correction now rejects malformed memberships, missing
  settings and unsupported symmetry before calling compiled native code. Preserve
  all existing caller forces on refusal; apply the native constructor's bounds.
- Expose complete ordered parameter readback, including limit, origin and
  absent/empty symmetry, for source-bound consumer checks. No chemical target,
  default refinement, historical worker or installed SDK change.

### Explicitly compose corrected native plane forces (C291–C294)

- Add an opt-in callable preserving the native parallelity score and adding
  complete checked plane forces to the caller's existing force array. Reuse the
  established both-first-planes correction; failed checks leave earlier forces
  untouched. Energy-only calls and empty plane sets remain supported.
- The utility installs no hook and enables no ordinary refinement option. Native
  startup, one/five-cycle and replacement-manager controls qualify this bounded
  mechanism, including observed fork workers. Broader deployment and chemical
  survival remain separate. No installed SDK or historical worker changes.

### Probe complete native objectives without switching restraints (C289)

- Add a bounded diagnostic for one complete score/force callback. Keep actual
  normalization and all restraint families active; retain changing context as an
  observation separately from numerical agreement.
- Recompute saved directional arithmetic without native execution. This does not
  authenticate the producer, approve chemistry, alter installed software or change
  runtime refinement behavior. Historical numerical workers remain unchanged.

### Read complete printed parallelity observations (C287)

- Add a read-only observer for Phenix GEO parallelity groups after the installed
  parser dropped later groups and misassigned unequal-plane tail atoms. Preserve
  group counts, original plane columns and printed residual/angle/sigma values.
- Incomplete or unsupported evidence refuses; absent output is not a zero-restraint
  claim. No restraint reconstruction, chemistry approval, installed-tool changes
  or automatic runtime gate. Both saved native reports retain all 58 groups.

### Reuse numerical calculations during status and archive checks (C284)

- Complete-request status and archive-eligibility inspection now use the same
  bounded, per-read numerical reuse as exact-result inspection. File, ownership,
  archive and scientific evidence checks remain fresh; nothing is saved or trusted
  across reads. No chemistry, stored-format, retry or selection change.

### Avoid repeatedly reading unrelated campaign data (C283)

- Stage workers and their controller now verify the active dataset, its earlier
  results and all shared resources at each stage boundary. The entire frozen plan
  structure still validates; entry, exit and explicit status audit every dataset.
- A 100-dataset synthetic control reduces initial file-hash reads from 651,504
  to 13,104 with unchanged failure isolation, explicit retries and relocated
  results. No persistent file cache, saved-format or scientific-policy change.

### Preserve full-model interpretation policy in refinement (C278)

- Phenix refinement rejected the interpreter-only spelling of Cedar's retained
  full-model restraint policy. Write an exact, round-local `refinement` wrapper
  for that known generated input, preserving its value and ordered position.
- Keep all original preparation files, historical worker bytes and checkpoint
  restraints unchanged. Record the source/copy hashes and sizes in a small
  portable receipt; rederive it before/after native execution and on checkpoint
  reads. Changed evidence refuses adoption; partial output remains preserved.
- Unknown PHIL stays unchanged for normal preflight to diagnose. No chemistry,
  restraint target, numerical setting, executor or installed Phenix code changes.

### Admit checked preparation to its first campaign refinement (C277)

- A checked preparation's initial checkpoint registry no longer counts as a prior
  refinement attempt. Campaigns pass that exact saved choice to AutoRefine's
  existing scientific reader and preserve the complete ordered restraint set.
- Continue refusing previous/partial/unknown work, later checkpoints, symlinks,
  invalid preparation and prior report history even if its folder was removed.
  A changed registry before the engine read refuses without native launch; later
  saves retain the existing concurrent-update guard. No in-place retry or new schema.

### Carry source-preserving dictionary input through ordinary callers (C276)

- Ordinary PostMR, CIF Doctor prepare-run and schema-2 campaign recipes can now
  request `dictionary_input_policy = "source-preserving-v1"`. Previously the
  successful source-adapter controls needed lower-level Python options.
- Map that explicit choice to the existing source-reader preparation and declared
  neutral-purine representation policies. The same owner freezes/revalidates both;
  original chemistry remains authoritative. No new chemical inference or executor.
- Require checked preparation for ordinary PostMR/campaigns. Preserve absent
  fields/defaults and old plan identities; older readers reject the new optional
  campaign key. Continuation uses the frozen request, with no recipe override.

### Reuse a sealed result from the ordinary AutoSol command (C275)

- `nasolve autosol RUN` now checks for C274's sealed result before native-tool
  discovery. It completes or rereads that exact result through the same checks,
  stating that Phenix was not rerun. Explicit completion-only mode stays available.
- Missing receipts retain the previous fresh-launch/refusal behavior. Invalid,
  active or conflicting saved evidence stops the command; it never falls through
  to a native retry. Selection, scientific checks and immutable output stay intact.
- The execution API and campaign-stage caller are unchanged. No new schema,
  migration, native parameters or default checked-preparation activation.

### Finish a saved AutoSol result after interruption (C274)

- New checked AutoSol launches record their existing producer/process group and
  seal the completed result before saving the run report. Native commands and
  campaign process ownership remain unchanged.
- `nasolve autosol RUN --complete-publication` verifies that exact result and its
  original model/inputs, then finishes the save only after the recorded producer
  and entire group are known stopped. Preserve later checkpoint choices and newer
  run reports; repeating an already completed save is read-only.
- Reuse existing preparation, site/phase checks, locks and guarded publication.
  Completion needs no Phenix installation or native rerun. Two small versioned
  receipts are additive; old runs stay readable and are never retrofitted.
- Shared, foreign or uncertain live groups, incomplete native results and missing
  receipts remain preserved for diagnosis. This does not add standalone process
  isolation, automatic retry or campaign-stage receipt repair.

### Reuse identical numerical calculations within one inspection (C273)

- Exact complete-request reading can now reuse an identical captured derivative
  calculation within that inspection, keyed by complete inputs and validator. Every
  artifact, native source, worker, ownership and qualification binding still checks.
- Keep at most sixteen small verdicts in memory and discard them when the read
  finishes or fails. Changed inputs recalculate; exceptions are never cached;
  later inspections start afresh. Full capacity falls back to ordinary validation.
- No persistent cache, file/schema changes, native worker edits, acceptance changes
  or migration. Historical numerical evidence keeps its original meaning.

### Identify the saved checkpoint in AutoSol inspection (C271)

- Checked AutoSol views now populate the existing checkpoint ID field from their
  immutable comparison-model reference. Previously the correct model opened but
  the view and Coot launch record omitted its checkpoint identity.
- Coot session files for these views now live in the existing per-checkpoint
  workspace layout. Later selection does not relabel the AutoSol view; IDs pass
  the existing path-component validator. Legacy views keep their existing layout.
- No scientific result/schema changes, native rerun, checkpoint reselection or
  migration; old Coot workspaces remain untouched.

### Recognize observed native names for protected phosphate (C269)

- New checked requests with declared background terminal phosphates use native
  context v4: their model-to-dictionary atom names come from the actual Phenix
  capture. OP3 need not literally be called OP3 in the native definition.
- Require complete bound name evidence, unchanged background definitions and
  unchanged before/after name bindings; preserve every existing terminal graph,
  linkage, source and restraint check. No alias whitelist or chemical editing.
- Carry that observation through owned native capture, numerical reconstruction,
  plane attribution and endpoint readback. Existing mathematical workers and old
  v1/v2/v3 meanings stay unchanged. New requests need a current reader; historical
  failures remain preserved. No CLI default activation or automatic adoption.


### Observe native atom names alongside fixed energy evidence (C268)

- Compose the existing atom-name mapping, full-model identity and fixed-energy
  capture only when all three plus the explicit restraint-policy inventory are
  requested. Original worker variants and defaults stay unchanged; no chemical
  identity, coordinate, target, gradient or native-kernel changes.
- Exact receipt replay and stopped timeout evidence recognize that composition.
  Mapping with derivative/nonbonded augmentation remains unsupported. New combined
  captures require a current reader; partial timeout output never becomes proof.
- Actual Phenix 2.2.1-6174 capture of 853 atoms records nine aliases, including
  terminal OP3→O3T, with exactly unchanged prior energy/gradient/geometry and
  definitions. Cold relocated read passes. Integration into terminal qualification
  remains a separate step; observed aliases alone grant no chemical authority.

### Preserve declared background terminal phosphates during checked preparation (C266)

- Carry audited ordinary `allow_op3_sites` into native checking when a protected
  terminal phosphate belongs to an unchanged background component. Previously,
  only dictionary-replacement sites supplied terminal declarations, so valid
  background OP3 caused the combined preparation to be rejected.
- New explicit native context v3 binds site/component/outgoing link to the frozen
  model intent and requires the complete background native definition to remain
  identical. Existing coordinate, phosphate graph, linkage and restraint checks
  still apply; no phosphate deletion, charge change or permission by atom presence.
- Context v1/v2 meanings remain unchanged. Newly affected requests require a
  current reader and fresh attempt; no in-place migration or default CLI activation.

### Keep qualified legacy DNA headers through aromatic preparation (C264)

- A source that declares legacy monomer `group DNA` without a type can now use
  the same independently qualified linked-preparation bridge when an explicit
  aromatic representation policy is selected. Reuse the existing source
  classification check; never infer DNA from residue names or atoms.
- Conflicting/unknown declarations, unqualified sources and mismatched scientific
  evidence remain rejected. Typed DNA/L-DNA behavior and chemistry are unchanged.
  No new schema, numerical targets, default-route change or migration.

### Bind prepared native inputs to original chemical sources (C263)

- Add the explicit `cif-source-reader-preparation-v1` generation recipe. Reuse the
  existing graph/reader/phosphate-order adapters, preserving the original source
  and recording coordinate origin, derived bytes and the actual native dialect.
- The existing generation owner freezes and rederives those inputs. Native phases
  bind the derived file; cache identity, source authority and independent candidate
  qualification retain the original. Verified cache hits skip preparation/generation.
- Forward the choice through ordinary intake/resume, acquisition and owned plane
  support. Preserve fresh-attempt recovery, read-only evidence and all historical
  recipes. New prepared-input requests require a current reader; no migration or
  CLI-default change. Raw generation rejection remains distinct from independently
  qualified written output.

### Preserve declared phosphate bonds at monomer input (C262)

- Add an explicit native-input adapter that permutes complete bond rows so a
  source-declared terminal P=O is encountered before other terminal P–O bonds.
  This avoids an observed eLBOW monomer-reader order dependency without changing
  chemical declarations, coordinates, numerical targets, charge or hydrogens.
- Match source connectivity and elements rather than ligand/atom names. Ambiguous
  affected phosphorus states refuse; no resonance form or phosphate state is chosen.
- Original-source native qualification passes for a fresh 1AP control. This input
  adapter remains explicit; ordinary acquisition integration is separate. Historical
  generation policies and receipts are unchanged.

### Compact new checked preparation before campaign capture (C260)

- New ordinary checked preparation invokes the existing retirement owner after
  publishing its exact result. Successful known-stopped working duplicates are
  archived; public models/restraints and failed or uncertain work remain intact.
- Optional storage errors keep the result available only after its exact scientific
  evidence still validates. No unchecked fallback or native retry is introduced;
  publication/chemistry failures and user interruptions remain visible.
- Campaign artifact capture records the durable archive and retained files, excluding
  only transport-verified working duplicates. A later explicit completion of partial
  cleanup cannot invalidate those recorded artifacts. Historical publication and
  inspection never trigger cleanup; old unarchived campaigns are not migrated.
- Reuse the existing storage receipts and limits. No scientific schema, chemical
  permission, source precedence or checkpoint-selection change.

### Retire successful working duplicates with interruption recovery (C258)

- Add an explicit completed-attempt retirement API using the existing request lock,
  owner checks and archive-backed reader. Require a qualified runtime and successful
  stopped native phases; keep failed, active, unknown and unqualified work unpacked.
- Sync the exact archive and publish immutable retirement intent before removing
  checksum-matching working duplicates. Keep all public model/restraint paths and
  original scientific records. Recover partial cleanup without native retry;
  record completion only after verified removal. Changed evidence stops cleanup.
- Actual copied native preparation passes interruption after 17 removals, partial
  read, resumed completion and final read. Whole request: 181.6 MB → 33.7 MB;
  all originals unchanged. Ordinary/campaign automatic activation remains separate.
  New storage receipts require a current reader; no scientific schema migration.

### Read archived attempts through ordinary preparation (C257)

- Add explicit archive preparation under the existing request lock and an
  immutable `cif-complete-attempt-retention-v1` storage receipt. Reuse original
  owner/chemistry checks; preserve request, attempt and finished-record identities.
- Ordinary history and exact-result reads reconstruct archived working evidence
  while keeping public model, dictionary, restraint and manifest paths stable.
  Changed/missing public files, archive drift and unretained returned paths refuse.
  A complete unpublished archive can be recovered without repacking; partial
  archives remain preserved and do not change ordinary reads.
- A copied real C244 request reads normally after removal of redundant test-copy
  files: 181.6 MB becomes 33.7 MB, with the same selected model/five PHILs/two CIFs.
  All original scientific files remain unchanged. Product retirement/deletion is
  not yet implemented; this explicit API is not enabled automatically. Older
  readers reject the new retention folder; untouched requests keep their behavior.

### Reconstruct a complete attempt from its original inventory (C256)

- Add explicit partitioned complete-attempt archive transport for the existing v2
  owner layout. Preserve each owner's logical partition bounds and share the
  existing 128 MiB physical expansion allowance; repeated content is stored once.
- Bind the archive to the original finished-file checksum and sealed logical
  inventory. Rehashed replacement files, changed partitions and foreign seals
  refuse before exposing a view. Reuse archive/path/object validation and
  deterministic serialization; sync new archives before returning them.
- The actual C244 complete-attempt validator passes from a 15.5 MB archive of
  180.0 MB logical files, with original-attempt reads/native execution forbidden.
  All 659 source files remain unchanged and temporary copies are removed.
  This is transport/read validation, not ordinary-reader integration or deletion.

### Reconcile exact AutoSol phase labels from Alder (C255)

- Reuse Alder's reviewed complete-HL-quartet discovery and regression tests.
  New AutoSol phase references record HLAM/HLBM/HLCM/HLDM, HLA/HLB/HLC/HLD,
  or HL_A/HL_B/HL_C/HL_D, with the existing AutoRefine preference. Never mix
  coefficient families or label anomalous observations as experimental phases.
- Preserve Cedar's chosen-model reference/validation and native command arguments.
  Historical reports are not rewritten. Actual Phenix 2.2.1-6174 MTZ inspection
  confirms the documented completed DiU file contains HLAM/HLBM/HLCM/HLDM;
  its historical report had stored intensity labels. No phasing/refinement rerun.
- This is separate from the final AutoPhase naming task, which remains queued.

### Bound reconstruction of archived working evidence (C254)

- Add an explicit root-only working-evidence read scope around the existing two
  runtime-proof layers. Reuse one archive decoder, temporary-object pool and
  shared 128 MiB physical allowance; ordinary runtime depth remains two.
- Nested callers cannot open another working scope. Copy fallback still consumes
  the same byte allowance, and temporary views/budgets unwind on failure.
- The actual C244 ReadySet continuation, including ownership/inventory checks,
  replays from an 11.2 MB archive with original-request reads and native execution
  forbidden. All 116 source-file checksums are unchanged; temporary copies removed.
  This is the read-lifecycle prerequisite for working-file retirement, not a
  retirement policy or a change to existing saved requests/public references.

### Compare anomalous sites with the chosen model (C253)

- Checked AutoSol now rescans the selected preparation or manual/refined model
  for heavy-atom candidates and uses its unit cell. The original Phaser model
  remains the native phasing input; acceptance/review distances are unchanged.
- Before native launch, save a small immutable, run-relative site-reference
  receipt and advance that checked registry to schema 5. Preserve current choice,
  earlier preparation receipts and ordered restraints. A competing preflight
  selection prevents launch; a selection changed during execution is retained.
- Coot and refinement consumers verify the saved comparison model, candidates,
  original phasing input and site-result evidence. Explicit AutoSol inspection
  shows that saved model and its dictionaries even after another choice is selected.
- New checked AutoSol outputs use anchored references and an immutable result
  record; conflicting run-report publication preserves the other work and outputs.
  Qualified native failure retains MR continuation. Legacy histories keep their
  meanings; old readers refuse schema 5. No native AutoSol/refinement qualification
  or automatic interrupted-result adoption is claimed by the focused tests.

### Save later preparation alternatives without replacing earlier work (C251)

- Add explicit `cif-doctor publish-preparation RUN --attempt N --as-alternative`.
  A later checked attempt becomes an unselected REVIEW checkpoint from the same
  frozen construction. Preserve the initial run report, receipt, root and current
  selection; never claim that it derives from a selected refined model.
- New alternative receipts use checkpoint schema 4. Ordinary readers verify the
  root and exact alternatives through one complete-history replay. Coot uses the
  recorded ancestor map with an unrecalculated-map label; refinement inherits the
  selected model and ordered restraints. Legacy/initial-only runs keep their schema.
- Recover interrupted receipt/registry publication without rerunning tools or
  discarding intervening bookmarks/selections. Use the checked-registry conflict
  guard; older readers reject schema 4 rather than ignore its new authority.
- AutoSol deliberately phases with the original Phaser model. Its anomalous-site
  check still uses the initial preparation; refuse schema-4 non-root selections
  instead of silently using another validation reference. Connecting that check
  to later alternatives remains a separate step.
- Fix checked-observation relocation by using its already-sealed run/dataset/
  repository anchor and original checksum. Renamed datasets need no rewritten
  history; missing or changed anchors never fall back to an old host path.

### Preserve newer checked-checkpoint edits (C250)

- Checked registry saves now compare their original sealed identity under the
  existing kernel-lock implementation before replacing the registry. A stale
  edit refuses instead of erasing a newer checkpoint, selection or bookmark.
- Refresh the caller's live identity after a successful atomic save so serial
  updates remain possible. Missing identity, symbolic-link traversal and busy
  writers refuse. Scientific outputs and preparation receipts remain untouched.
- Legacy schema 1/2 semantics and checked schema 3 format remain unchanged.
  On conflict, reread/reconcile the pending metadata edit; do not rerun completed
  scientific work merely because its registry save conflicted.

### Distinguish generated support from selected dictionary planes (C249)

- Checked preparation notes now screen the exact selected dictionaries against
  frozen source graphs. Report explicit coverage, missing planes or unassessed
  definitions separately from generation outcomes, using the existing graph rule.
- Bind source/dictionary hashes and refuse changed evidence. Ambiguous definitions
  remain unassessed; do not guess native precedence or substitute library entries.
- Preserve selection, fallback rules, historical receipts and one complete proof
  read. This descriptive screen does not assess effective native modifications,
  alternative restraints, achieved geometry or diffraction refinement.

### Show checked preparation notes without repeating its proof read (C247)

- Ordinary PostMR and explicit publication expose generation/fallback notes from
  the same already-verified result. Keep the receipt-only API and all historical
  preparation/checkpoint messages unchanged; no second replay for formatting.
- New campaign PostMR receipts can carry validated optional `preparation_notes`;
  text/JSON status retains them through later stages without writes or changed
  scientific gates. Old receipts need no migration; older readers may omit notes.
- Distinguish generation outcomes from final selected-plane coverage/refinement.
  Historical results without recorded generation no longer suggest that the
  capability is unavailable globally. Existing proof/recovery requirements remain.


### Request plane support through ordinary PostMR and campaigns (C246)

- Add `postmr --checked-preparation --automatic-plane-support` and optional
  schema-2 `[postmr] automatic_plane_support`. Both reach the existing bounded
  request owner. Invalid types/combinations refuse before preparation or discovery.
- Campaign plans freeze the explicit choice; absent settings leave old policy
  hashes and request intent unchanged. Older readers reject the added optional
  preset field. Existing runs/checkpoints need no migration.
- Preserve partial work, exact-result publication, independently qualified
  fallback and existing recovery. No chemical/default/native-command changes;
  generation is not proof of final plane adoption or successful refinement.


### Request plane support through checked preparation and report its outcome (C245)

- `cif-doctor prepare-run RUN --automatic-plane-support` and the prepared/ordinary
  intake APIs freeze the existing bounded support-generation choice. Strict boolean
  validation precedes source freezing/tool setup. Continuation uses the saved choice;
  the new flag cannot override an existing request.
- Exact-result and continuation output describe generated support, no-needed-support
  and classified generation failure per component. They do not infer final plane
  adoption or refinement success. Saved publication messages remain unchanged, so
  richer display notes do not invalidate historical checkpoint receipts.
- Direct `postmr --checked-preparation` and campaign forwarding remain separate;
  defaults, request schemas, chemical criteria and time/storage bounds are unchanged.

### Obtain missing plane support through the existing complete-request owner (C244)

- Add explicit `automatic_plane_support=True` to the complete-request API. Screen
  exact acquired source graphs, create one owned multiple-plane generation child
  only for each needed type, and pass verified support into existing repair and
  ReadySet. No residue-name switch, new executor, raised bound or CLI/default change.
- Bind child source, recipe, parent, stopped state and shared deadline. Recompute
  outcome proofs on exact readback; preserve every prior/partial attempt. Known
  optional generation failure still requires independent qualification; corrupt or
  unknown evidence cannot grant fallback. Source correspondence remains strict.
- Freeze optional `plane_generation_policy` and record per-component outcomes in
  `plane_generation`. Absent settings and explicit supplied support keep their
  meaning; this mode needs a current reader, with no historical migration.
- Focused tests and actual Phenix success/stopped-generation controls pass through
  repair and ReadySet, then exact relocated readback. The stopped case retains its
  missing C5 coverage honestly. No full suite or diffraction refinement claim.

### Recognize completed but chemically rejected plane generation (C243)

- The existing read-only generation-failure API now distinguishes a normally
  completed build whose retained dictionary fails source-chemical assessment.
  Reuse full positive-build replay and exact request/worker ownership checks;
  return a distinct rejection proof, never usable support or retry/fallback authority.
- Retain the rechecked chemical diagnostic and rejected output. Malformed,
  unsealed or incomplete builds still refuse. Existing nonzero failure proofs and
  successful support keep their meaning; no saved-run rewrite or migration.
- Focused and relocated synthetic rejection controls pass; earlier actual Phenix
  success/timeout records remain readable unchanged. Automatic acquisition and
  broader prelaunch/native-exception handling remain separate work.

### Carry exact completed plane support through the complete dictionary request (C242)

- The existing complete-request API can freeze explicit completed source-owned
  plane support and pass the same choice into repair and ReadySet. Reuse the
  existing source/attempt validation, repair owner and chemical gates; no second
  executor, automatic support generation or latest-attempt lookup.
- Verify support bytes and exact child intent on initialization and readback,
  including relocation. Old requests without this optional field keep their
  meaning; the new mode requires a current reader. No migration or changed bounds.
- Actual Phenix linear/plane repair and ReadySet select the checked result with
  explicit C5 coverage and all five ordered NARestraints files. The complete result
  rereads without the old source/support/cache paths or SDK. This is preparation,
  not diffraction refinement or universal chemical support.

### Distinguish stopped plane-generation failure and preserve its requested recipe (C240–C241)

- Add read-only proof of an exact launched, stopped failed/timed-out plane
  generation. Reuse source/spec/worker and request/process validation. Keep partial
  CIF/JSON output unqualified; successful support still requires its complete
  chemical handoff. This proof alone authorizes neither fallback nor retry.
- Preserve the existing optional multiple-plane recipe flag when acquisition
  checks its generation child. Previously a correctly requested flag made the
  identities disagree and could prevent sealing. Added/dropped flags still fail.
- Historical request/receipt meanings and immutable attempts remain; no artifact
  migration or in-place recovery. Actual Phenix timeout and cold relocation pass.
  Complete-request automatic plane acquisition remains separate integration work.

### Reference retained native inventories and enforce aggregate support bounds (C238–C239)

- Compact plane jobs reference the exact already frozen native inventory by
  anchored path, size and checksum. Rebuild and compare the same complete inventory;
  preserve original worker output and historical embedded jobs. Reject altered
  references, controls, worker or inventory even after outer hashes are updated.
- The existing compact-evidence choice selects this representation. Its new
  optional plane-job control requires a current reader; old jobs need no migration.
- Check aggregate plane-support size/file limits as each component arrives, before
  reading further components. Keep all limits and scientific rules unchanged.
- The real repaired model, two CIFs and five PHILs remain byte-identical; request
  storage falls from 139.4 to 134.4 MB and publication from 4.9 to 4.5 MB. Cold
  relocation passes without native execution. Campaign resource safety remains open.

### Join source-supported planes to owned prepared repair (C234–C237)

- Accept explicit completed owned plane support in the existing immutable repair
  request. Preserve its exact source, attempt, files and process state. Run linear
  and plane checks through the same owner, full native/derivative gates, selector
  and publisher; preserve ordinary ordered NARestraints inputs.
- Classify an exact stopped plane-native failure through its reproducible source
  candidate. A separately qualified original can remain usable. Correct failure
  reading for plans containing canonical/library bystanders, preserving old scope.
  Malformed evidence and unknown processes still cannot authorize fallback/retry.
- Assemble the combined proof temporarily, then freeze it in the final publication.
  Preserve original/partial worker outputs; do not retain another large assembly
  copy. No old run is cleaned. New optional support/stage fields require a current
  reader; requests without them keep their earlier behavior and need no migration.
- Actual Phenix success and deliberate timeout controls pass relocated, read-only
  replay. Automatic acquisition by the complete outer request remains unfinished;
  this is preparation qualification, not diffraction refinement.

### Inventory saved preparation without loading every file at once (C233)

- Hash bounded evidence members one at a time in complete-request and ReadySet
  continuation inventories. Preserve the same saved hashes/sizes, path checks,
  independent partition limits and before/after mutation checks.
- Saved results require no migration. A relocated real request returns the exact
  previous result with lower measured peak memory; no scientific files are copied,
  removed or rewritten. Whole-campaign resource qualification remains open.

### Respect the time actually granted to plane generation (C232)

- Accept a completed owned generation when its parent granted less time than the
  frozen request maximum. Bind both native phases to that exact smaller allowance;
  reject changed ownership, contradictory context or jobs exceeding the grant.
- Keep old request/report formats and limits unchanged. This corrects evidence
  reading; it does not certify optimizer convergence or adopt a generated CIF.
- Include current plane-repair and compact-storage modules in the existing focused
  chemistry/workflow test profiles, retaining deduplication across profiles.

### Avoid repeating the same ReadySet parent checks (C230)

- Share one qualified parent view within a ReadySet publication read. Preserve
  exact native/observer checks and recheck the parent after comparison and input
  extraction. Every new read validates again; no stored verdict cache is added.
- Success and qualified-fallback decisions remain identical, including compact
  evidence. Real relocated readback matches the previous result byte-for-byte.

### Use compact evidence in new checked preparations (C229)

- New complete dictionary requests, including ordinary checked PostMR/campaign
  preparation, freeze compact evidence automatically. Pass that same choice through
  existing repair and ReadySet owners and verify the published representation.
- Saved requests without the field keep their old layout. Reject a changed storage
  choice on retry, mismatched child intent or an unbound execution report.
- No new owner, recovery protocol, chemical acceptance rule or default activation
  of the checked-preparation route. No old scientific outputs are rewritten.

### Save exact scientific evidence compactly (C228)

- Add optional schema-2 runtime evidence with deduplication and compression.
  Keep selected model/CIF/PHIL files directly usable; retain every scientific check.
  Existing schema-1 results remain readable; old readers refuse the new schema.
- Reconstruct evidence only for a scoped read, sharing identical temporary objects
  under an unchanged 128 MiB allowance and a two-view nesting limit. Refuse damaged,
  oversized or altered evidence; never execute saved programs.
- A complete Phenix 2.2.1 ReadySet continuation and relocated read pass. Its public
  result is 6.2 MB; the complete retained continuation is 43.1 MB. Existing runs are
  untouched. Safe retirement of redundant working outputs remains separate work.

### Keep source-qualified linear and plane repairs together (C227)

- Compose exact ordered linear-torsion and source-supported plane checks through
  the existing whole-bundle selector and runtime publisher. Preserve the same
  model, ordered dictionaries/PHIL, native identities and independently qualified
  starting fallback; reject broken joins or borrowed chemical sources.
- Introduce distinct composed-proof/selection/runtime policies. Existing linear
  proofs retain their old meaning. Public reads and ReadySet parent validation
  accept the new result without executing saved code.
- An ordinary 851-atom PDU/NAR control passes both repairs, complete derivative
  checks and relocated publication; all 58 parallelity restraints are retained.
  Automatic repair invocation and actual diffraction refinement remain separate.

### Preserve replayable whole-plane numerical evidence (C226)

- Join owned plane-generation support and exact before/after captures to one
  bounded native calculation using the existing process runner. Rebuild both
  managers, verify regenerated PHIL files and evaluate complete old/new planes.
- Recompute source, capture and numerical claims offline after relocation. Reject
  altered evidence, unsupported symmetry and uncertain process cleanup.
- Actual PDU/5PC checks pass with separate immutable outputs. No automatic repair
  adoption, new recovery owner, derivative or diffraction-refinement claim.

### Carry checked preparation through campaigns (C225)

- Schema-2 campaign presets may explicitly set `postmr.checked_preparation = true`.
  Freeze and validate that choice; omitted options retain legacy preparation and
  policy fingerprints. Reuse ordinary checked PostMR and its review checkpoint.
- Collect the genuine preparation receipt and evidence, reporting ReadySet's
  actual outcome even when a verified starting model is retained without a log.
- Preserve campaign interruption/retry rules and all partial outputs. No unchecked
  fallback, automatic in-place retry, new owner or broader chemical eligibility.

### Run checked preparation through ordinary PostMR (C224)

- `postmr RUN --checked-preparation` constructs once, executes the existing
  dictionary/ReadySet checks and saves the exact review checkpoint in one call.
  An independently verified retained model remains a usable result after an
  optional failure; unqualified results cannot trigger an unchecked retry.
- Report the actual ReadySet outcome and preparation receipt without fabricating
  a legacy log. Partial work continues through the existing exact attempt commands.
- Keep default PostMR, explicit executable paths and campaign behavior unchanged.
  No new saved schema or chemical acceptance thresholds.

### Keep a checked preparation together in normal use (C223)

- `cif-doctor publish-preparation RUN --attempt N` saves that exact model and
  ordered restraints as the initial review checkpoint, including a checked
  fallback after optional ReadySet failure. It does not run refinement.
- Resume an interrupted save of the same choice without rerunning preparation
  or replacing an existing choice. Ordinary inspection, refinement and AutoSol
  reads verify the original preparation evidence; child models retain its restraints
  and the originally checked phosphate connections.
- Use checkpoint schema 3 only for this explicit route, so older readers refuse
  an unfamiliar proof contract. Existing schema 1/2 runs retain their behavior.
- Reject malformed inherited restraint lists instead of silently omitting entries.

### Inspect an exact checked preparation, including a retained fallback (C222)

- `show RUN --preparation-attempt N` opens the named checked model and its matching
  ordered dictionaries through the existing evidence reader. An independently
  verified retained model remains inspectable after optional ReadySet failure.
- Identify the actual ReadySet outcome and original, unrecalculated MR map. Never
  switch to a newer checkpoint or silently use an unqualified model on failure.
- Keep Coot scratch output separate for each preparation attempt. Existing run,
  request and checkpoint records remain unchanged; default refinement is unchanged.

### Check the whole recorded restraint set before opening a checkpoint (C221)

- Coot inspection now refuses missing or changed base-pair/stacking PHIL files,
  and verifies modification-only CIFs even though they are not displayed.
- Reuse the existing checksum/path reader, preserving dictionary order, explicit
  checkpoint selection and legacy records. No saved schema or chemistry changes.

### Explain and resume checked model preparation (C220)

- Add explicit commands to prepare a run, read its recorded attempts, read one
  exact checked result, or continue saved preparation in a fresh attempt.
- Report the checked ReadySet result or independently checked retained model
  honestly, preserving its matching dictionaries and ordered restraints. Changed
  evidence cannot become a fallback; unqualified preparation exposes no model.
- Bind continuation to the exact previous attempt number under the existing
  execution lock. Preserve all partial work and frozen recipe/tool checks.
- Keep default PostMR/campaigns and checkpoint adoption unchanged. No saved
  artifact migration; real-refinement and general plane-repair integration remain open.
- Replace the accumulated handoff diary with current scientific-language
  orientation and immutable history links. Consolidate repeated delivery tests
  without losing distinct cases; retire audited local source-build copies only.

### Prepare ordinary inputs for the owned dictionary engine (C218)

- Add an explicit Python initializer sharing ordinary Coot/NAR preparation before
  legacy dictionary modification or ReadySet, then freezing the existing request.
- Preserve partial preparation and a durable request resume boundary. No default
  CLI/campaign behavior, artifact schema, chemistry policy or checkpoint adoption
  changes; preparation alone never claims refinement readiness.

### Preserve the selected Phenix installation through PostMR (C217)

- CLI/campaign preparation now carries its selected installation into the existing
  dictionary-cache consumer checks, avoiding redundant SDK discovery.
- Reject conflicting ReadySet paths/environments before preparation writes while
  keeping explicit-path API callers supported. No new artifact schema or automatic
  repair/adoption behavior is introduced.

### Measure modeled planarity from source chemistry (C216)

- Reuse the source graph/state rule to measure every supported modeled trigonal
  center, independent of residue and atom names. Retain missing/unsupported cases.
- Report actual angles/elevations alongside plane coverage; distinguish degenerate
  geometry from a planar group without introducing chemical acceptance cutoffs.
- Validate bounded native 5PC transfer and PDU/5PC cold replay. No automatic model
  editing, candidate adoption or complete-refinement claim is introduced.

### Attribute source-supported complete-plane mechanics (C215)

- Add a graph-selected plane candidate's fixed-point energy/force gate using
  complete old/new groups, preserving all other native contributions and counts.
- Refuse incomplete or symmetry-transformed evidence; retain separate execution,
  derivative, geometry and adoption scopes. No PDU-specific dispatch is added.
- Actual PDU/5PC native attribution and existing full-manager derivative controls
  pass, including cold replay. Achieved geometry and ordinary adoption remain open.

### Bind owned plane candidates to exact native captures (C214)

- Reuse maintained capture and ordered-input readers to qualify the plane-only
  change against the exact model, dictionary slot, PHIL order and captured producer.
- Refuse changed or unrelated native evidence while preserving separate support,
  inventory and scientific scopes. Saved and relocated PDU/5PC controls pass.
- Record fresh fixed-coordinate native energy inventories for subsequent mechanics
  checks; no optimizer, automatic adoption or current-consumer approval is implied.

### Bind plane-only candidates to selected owned native generation (C213)

- Replay completed multiple-plane evidence through the existing source reader,
  and bind an explicit stopped attempt, exact source, recipe, producer and phases.
- Reuse the graph-selected plane-only operation, preserving other terms and all
  partial output; refuse changed evidence and retain nonconvergence explicitly.
- Verify PDU/5PC replay from relocated checkout/evidence without the old SDK.
  No automatic adoption, native mechanics or achieved-geometry claim is added.

### Bind native multiple-plane generation to existing ownership (C212)

- Add an explicit installed-capability-checked multiple-plane choice to source-
  preserving generation, frozen attempts and acquisition/cache recipe identity.
- Preserve default behavior and immutable retry rules; refuse invalid choices,
  missing capabilities and phase evidence that drops the declared option.
- Actual owned PDU/5PC outputs support the exact plane-only candidates already
  qualified in native interpretation. Retain stopping limits; do not substitute
  full generated dictionaries or infer convergence/automatic adoption.

### Qualify exact native plane additions (C211)

- Rebuild source-supported candidates before allowing only their exact linked
  native plane-definition/proxy additions at every modeled occurrence.
- Preserve all other terms, atom metadata, links and NAR scope; reject incomplete
  or ambiguous membership. PDU and 5PC pass actual linked interpretation controls.
- Keep execution/generation provenance, energy/derivatives, achieved geometry and
  ordinary adoption separate from this read-only inventory gate.

### Recover identity-proven construction serials (C210)

- Handle Coot-wide serial collisions using exact immutable atom identity and
  unselected nonserial fields, refusing unsupported references and preserving TER.
- Keep historical default replay, phosphate chemistry and whole-base transport
  unchanged; independently audit every delta and retain raw context on failed proof.
- Carry explicit terminal/passthrough intent through the final construction audit;
  do not infer exceptions from a receipt. Fresh native PDU construction now reaches
  the same model as the earlier manual serial recovery.

### Prepare conservative source-supported plane additions (C209)

- Extend an unambiguous existing plane from source graph/state and a supplied
  covering plane, preserving old rows, ESD text and every other parsed category.
- Keep source ideal heavy-atom compatibility and unresolved cases explicit;
  preserve H/D rows without using their coordinates as authority for this rule.
- Generalized PDU native geometry/readback and 5PC candidate transfer pass at
  their stated scopes. Native provenance, full refinement and adoption stay separate.

### Screen source-supported trigonal plane coverage (C208)

- Add a read-only, connectivity-selected coverage API with exact source/dictionary
  graph/state agreement, explicit exclusions and retained alternative restraints.
- Detect the missing PDU exocyclic plane without component/atom-name switches;
  preserve tetrahedral/bridged sugar boundaries and historical assessment meaning.
  Coverage alone authorizes no chemical repair or ordinary adoption.

### Verify parent conformation during ordinary mutation (C207)

- Select native parent-chi matching from the supported source DNA graph and shared
  attachment frame; measure the result before and after overlap, refusing failures.
- Preserve direct canonical mutation, explicitly unassessed unsupported graphs
  and exact historical script replay. PDU and 5PC native controls pass; ambiguous
  DP matching is refused. Plane coverage and full geometry remain separate gates.

### Record PDU construction and plane-coverage evidence (C206)

- Trace imported mutation chi and missing exocyclic plane coverage separately.
  Record native diagnostic controls and a successful fixed-backbone geometry
  candidate, without changing production chemistry or claiming refinement support.
- Recalibrate the existing construction, recovery, adoption and refinement queue;
  source-state authority and previous scientific evidence retain their scope.

### Exact dictionary-result readback (C205)

- Reuse the selected result already validated during shared request inspection,
  removing its duplicate reconstruction while still validating completed history.
- Recheck child ownership, artifact inventory and request/completion bytes before
  return. Repeated reads do not share cached verdicts; old artifacts and outcomes
  need no migration. No execution, chemical or adoption policy changes.

### Ordinary literal-input source assembly (C204)

- Add a PostMR intake helper that preserves frozen component sources and selects
  additional graphs only for explicitly declared pair/stack sites.
- Reuse the maintained literal compiler and artifact format, with source-change,
  precedence and immutable partial-output checks. Existing explicit APIs remain.
- Exact connected artifacts and request settings match C203; no new native run or
  ordinary automatic invocation is claimed.

### Frozen symmetry-aware owned continuation (C203)

- Fresh diagnostic continuations freeze the maintained ASU capture policy across
  baseline, ReadySet endpoint and optional serialization-restored native phases.
- Enclosing requests bind that policy explicitly; historical absent settings
  preserve the original C127 behavior, including when new code executes them.
- The connected actual ReadySet control and cold old/new requests pass. Ordinary
  PostMR invocation, checkpoint adoption and refinement remain separate gates.

### Explicit compact native symmetry-pair attribution (C202)

- Add an opt-in ASU pair capture/reviewer that preserves directed image and
  self-image contributions, exact input/worker binding and two native observations.
- Compact lossless evidence fits existing receipt limits; pair/call work has an
  explicit separate bound. C127 default and old captures retain their meaning.
- Actual connected and cold legacy/new controls pass. Ordinary continuation,
  chemistry, optimization and refinement acceptance are unchanged.

### Record native symmetry proof evidence (C201)

- Document directed ASU nonbonded energy/gradient accounting, numerical controls
  and cold replay on the connected PDU input. This is research evidence only;
  production capture, limits, chemistry and continuation behavior are unchanged.

### Preserve bounded selected-runtime fallback publication (C200)

- Version the continuation working/runtime split and enclosing nested inventory,
  preserving independent artifact limits and historical configurations.
- Reserve exact completion-record space before sealing success; other process
  owners keep their existing behavior.
- A connected PDU request now returns its qualified parent after the unchanged
  unsupported symmetry-proof baseline. ReadySet and refinement did not run.
  New records require C200 readers; old failed attempts remain unchanged.


### Bound composed request evidence independently (C199)

- New requests record a versioned inventory policy separating retained working
  evidence from the exact published repair runtime and optional continuation.
  Each retains the existing file/byte limits; completion must fit before sealing.
- A real connected PDU request now completes and replays cold. Old requests keep
  their frozen policy and failures; older readers refuse new-mode records.
  Public/child artifact limits and all scientific/ownership gates are unchanged.


### Preserve complete model scope during dictionary repair (C198)

- Supply all modeled component codes to the existing repair planner, fixing a
  connected-model attribution refusal when only some types have acquired CIFs.
  Installed-only types remain unassessed and all native/chemical guards remain.
- No schema migration or retroactive success for old attempts. A real connected
  PDU child runtime passes; its outer publication limit remains separately open.


### Compile source-bound literal restraint intent before native capture (C197)

- Reuse the existing literal compiler and source-role checks to preserve explicit
  pair/stack intent, retained edits and planes even when source numerics prevent
  an initial native capture. The translation remains unqualified input evidence.
- Freeze original PHIL/source bytes and distinct PDB identity provenance through
  the existing request/recovery reader. Historical native-capture mode is unchanged.
- No default invocation, chemical-rule change, checkpoint adoption or migration;
  new source-mode artifacts require a C197 reader and later native qualification.


### Bind ordinary construction evidence to dictionary requests (C196)

- Record consumed model/dictionary identities and returned construction before
  ReadySet, retaining the record if later preparation fails. Completed PostMR
  reports expose its run-relative checksummed reference.
- Existing prepared/complete requests can freeze that declared evidence and
  verify exact model, overlapping source bytes and phosphate/backbone intent.
  Recovery and cold readback preserve it without copying unrelated run files.
- This additive provenance record is not chemical qualification or automatic
  adoption. Old absent-field requests/reports retain their meaning; no migration.


### Consume verified dictionary snapshots during ordinary construction (C195)

- Coot and shared PostMR context/restoration now consume the already verified
  mutation-source snapshots, so the recorded inputs are the files used.
- Extend the existing post-construction identity check to those frozen copies.
  Changed/missing snapshots and persistently changed original sources stop before
  ReadySet, preserving partial output. Source choices, chemical rules, schemas,
  explicit-path support and immutable runs remain unchanged; no migration.


### Explain no-candidate generation failures at acquisition (C193)

- Reuse the existing generation-stage diagnostic to identify the component,
  blocking reason and exact retained receipt when no candidate is available.
  Remove generic wording that implied recovery was required or authorized.
- Keep stopped-attempt/source validation first. Optional reporting failures cannot
  mask the primary rejection; interruptions propagate. No chemistry, ownership,
  retry, schema or successful-path change; no artifact migration.


### Distinguish native qualification failure from lost ownership (C192)

- Identify a failed source/candidate native seed by recorded status, return code
  and exact receipt instead of reporting an ownership/completion mismatch.
- Keep ownership/deadline validation first and preserve all acceptance criteria,
  both-seed execution, exception type, immutable failures and successful reports.
  No artifact migration, worker, timeout, chemistry or retry-policy change.


### Preserve atom scope in new explicit restraint requests (C190)

- Require parenthesized atom-name alternatives when deriving new restraint contexts,
  initializing context-bound requests or starting fresh attempts. Reject before
  destination/lock/attempt creation; do not silently change PHIL or native targets.
- Reuse the existing selector and remove the literal compiler's duplicate check.
  Historical v1/v2 records remain readable with their exact original meaning;
  grouped records and stored schemas stay unchanged. Ambiguous historical requests
  need corrected, intentionally scoped input in a new request before further work.
- Reproduce the concrete context/native discrepancy (3 versus 85 atoms per plane)
  with actual Phenix, and verify grouped agreement plus cold legacy replay.


### Consume frozen sources at prepared-model intake (C189)

- Let the existing prepared entry consume a previously frozen source selection
  without rediscovery; require exact component coverage and reject competing
  source discovery settings. Preserve source authority, bytes and provenance.
- Reuse existing source readers, contexts and complete-request ownership. Equivalent
  fresh/frozen inputs produce identical configurations; stored schemas need no migration.
- Validate actual original/repaired native controls, immutable recovery and cold
  old/new replay. Ordinary construction/producer lineage and adoption remain open.
- Reconcile the raw W-frame phosphate refusal with C80's existing explicit 5'-OH
  fixture preparation; retain the original refusal and avoid a duplicate chemistry task.


### Retain source-bound compiler evidence through owned requests (C188)

- Accept the existing C80 compiler artifact as an explicit alternative to original
  literal-input provenance. Reuse its reader and the existing request owner;
  preserve source graphs, pair choices, pinned NAR authority and nonactive controls.
- Require exact model/active PHIL and agreement with overlapping selected source
  bytes. Refuse competing compiler modes or diagnostic controls as active inputs.
- Retain one outer artifact and an optional anchored configuration/result reference.
  C188 readers are required for this mode; old literal/absent requests need no migration.
- Native public-frame membership, synthetic ownership/recovery and cold old/new
  replay pass. No new chemistry, ordinary default, recipe or refinement change.


### Bind original literal restraints to owned requests (C187)

- Freeze original ordered PHIL/native capture, model, compiled inputs and pinned
  NAR implementation/workbook authority; reconstruct them read-only after relocation.
- Reuse the C21 compiler without changing its recipes or dropping explicit planes.
  Reject unsupported/ambiguous intent and competing site modifiers.
- Bind optional original-input provenance to existing complete/prepared request
  APIs and result readback; catch concurrent original-PHIL changes while freezing.
  Preserve evidence once at the outer owner and immutable child attempts.
- Add schema-1 input policy and optional anchored request/result fields. Old modes
  need no migration. This opt-in bridge requires a completed native capture;
  ordinary orchestration, source-failure bootstrap and checkpoint adoption remain open.


### Preserve required planarity through dictionary-engine intake (C186)

- Accept bounded explicit NAR plane selections with exact atom membership and
  sigma-derived weights, using the existing parser and native validators.
- Require grouped, disjoint selection terms; reject ambiguous alternatives and
  duplicate planes. Retain supplied PHIL bytes and composer-only site modifiers.
- Plane-bearing context records use schema-1 policy v2; plane-free v1 records
  retain exact replay. Native realization remains an independent requirement;
  ordinary pair/stack integration and refinement defaults are unchanged.

### Clarify Cedar completion and documentation ownership

- Consolidate current pipeline status in the existing Q04–Q16 queue; distinguish
  explicit engine completion, ordinary integration and catalogue/release gates.
- Condense duplicate milestone summaries and identify historical next-step text.
  Preserve evidence, anchors, scientific verdicts and all runtime behavior.

### Preserve original errors when cleanup reporting fails (C185)

- Keep the original acquisition/qualification/repair/request/continuation failure
  when an exception note is unavailable, disabled or fails. Reuse one best-effort
  note helper, including construction-fixture reporting.
- Keep prepared-repair timeout/error identity if its failure-progress write fails.
  Preserve partial output and existing ownership/recovery decisions; diagnostic
  failures cannot manufacture success. No schema, chemistry or migration change.
- Exercise the declared Python 3.10 missing-note boundary synthetically on Python
  3.12.14. Actual Python 3.10 and full platform/release validation remain separate.

### Join continuation to existing request recovery (C184)

- Freeze optional ReadySet/serialization settings in the existing complete request
  and run the selected-runtime continuation under the same attempt and allowance.
  Bind exact repaired inputs and reciprocal process ownership; keep previous outputs
  immutable through interruption and fresh recovery. No-usable results skip the child.
- Preserve both evidence trees with separately capped partitions. Existing child,
  public-bundle and legacy-request limits are unchanged; no proof is discarded.
- Add optional configuration/result/binding fields and a composition inventory
  policy. Old requests need no migration; new-mode requests require the new reader.
  Actual original/repaired/recovery/timeout and new/legacy cold controls pass.
  Ordinary PostMR/checkpoint defaults and diffraction refinement remain separate.

### Own selected-runtime ReadySet/native execution (C183)

- Add one bounded, immutable continuation execution using the existing process
  protocol, strict observer/native checks and public runtime publisher. Known-stopped
  optional failure preserves the exact qualified parent; uncertain cleanup raises.
- Schedule at most one existing lossless serialization correction with fresh native
  proof. Preserve raw endpoints, explicit-H parents and all partial output.
- Add execution/process records and read-only cold replay. Existing runtime policies,
  ordinary observer calls and previous records need no migration. Existing-request
  recovery integration and automatic PostMR/checkpoint adoption remain separate.

### Derive dictionary-engine settings from selected Phenix (C182)

- Add a read-only configuration helper using existing source identities and recipe
  validators, so new requests need no consumer/generator settings from old test runs.
- Reject ambiguous or changed installations; keep live execution environment out
  of frozen requests. Existing explicit settings, attempt limits and artifact policies
  are unchanged. Native scientific qualification remains mandatory.
- Validate actual generation, repair, cache reuse and relocated replay. Ordinary
  PostMR/checkpoint adoption remains separate.

### Preserve selected repairs through ReadySet (C181)

- Add an explicit source-bound ReadySet continuation for qualified original and
  repaired runtimes. Reuse the existing observer, strict native checks and public
  publisher; missing/failed optional endpoints preserve the exact selected parent.
- Freeze complete parent and endpoint proof under an additive runtime policy,
  with read-only replay after relocation. Older policies are unchanged.
- Reject canonical output overlap before temporary publication, including paths
  with dot segments, so source evidence remains untouched.
- Validate actual original and losslessly restored repaired endpoints, explicit-H
  fallback, timeout and wrong-baseline refusal. No default PostMR/checkpoint or
  refinement adoption is enabled.

### Preserve native metadata in filtered CIFs (C180)

- Use the same native-readable list serializer when resolving generated/input
  component overrides down to one retained row. Preserve declared block names,
  missing fields, chemical values and existing precedence.
- Actual native before/after evidence isolates and fixes group metadata loss;
  all 28 final comparisons pass without changed coordinates, proxies or gradients.
- No schema/migration change, historical artifact rewrite or automatic adoption.

### Preserve native metadata in combined CIFs (C179)

- Share the existing native-readable component-list loop serializer between
  linked preparation and combination; singleton group metadata survives native
  consumption without changing chemical values or multi-component bytes.
- New component bundles declare their serialization policy. Replay older bundles
  with their original scalar layout; reject unknown policies and relabeled bytes.
  Existing artifacts need no migration; new receipts require the updated reader.
- Actual singleton ReadySet now passes all 28 endpoint checks. Keep missing/failed
  improvements on their verified fallback and preserve TER/chemistry guards.

### Single-component ReadySet consumption (C178)

- Accept one selected component through the existing bundle ReadySet observer,
  preserving exact coverage/argument/native checks and multiple sites per code.
- Retain the complete verified starting runtime when an optional endpoint fails
  or is unavailable. Actual singleton consumption passes, while a native metadata
  mismatch remains a correctly rejected improvement pending the combination fix.
- No new schema, migration, automatic adoption or changed scientific threshold.

### Prepared-PostMR request entry (C177)

- Add an opt-in initializer joining ordinary source precedence, derived model/
  ordered-PHIL proofs and the existing complete dictionary request. Preserve
  partial outputs and share the same cache, acquisition, repair and attempt owner.
- Keep independent original qualification, full-model native checks and classified
  optional-failure policy mandatory. Reject manual context overrides, unsupported
  gates/limits and overlapping destinations before native work.
- Reuse existing request schemas; no migration, legacy cache-filter change,
  automatic PostMR adoption or refinement-default change.

### Ordered explicit restraint context (C176)

- Bind exact ordered explicit bond/angle/parallelity inputs to prepared-model
  context, preserving every supplied byte and target. The composer owns site
  modifications; competing modifiers and unsupported PHIL refuse before work.
- Reconstruct optional schema-1 `configuration.restraint_context` on readback.
  Present-field requests need C176; legacy explicit requests and the C175 absent
  mode retain their semantics. Native realization remains independently required.
- Reject unmatched parentheses in the shared generated-selection resolver.
  No chemistry threshold, ordinary adoption or refinement default changes.

### Prepared-model context bridge (C175)

- Derive selected sites/end states and audited whole-model links from prepared
  coordinates and frozen phosphate/backbone intent. Reuse existing geometry and
  consent checks; reject unexplained contacts without editing model/source bytes.
- Freeze optional `configuration.model_context` with schema-1 policy
  `cif-prepared-model-context-v1` and rederive on readback. Present-field requests
  need C175 readers; legacy requests retain their original semantics.
- Initially require no supplementary PHIL and explicitly absent custom restraints.
  NAR/modifier ownership and ordinary integration remain open. No new chemical
  approval, adoption default or full-regression claim.

### Single-component complete requests (C174)

- Accept one to sixteen selected component types in the existing composer,
  exact-acquisition preparation and complete request. Preserve all declared sites,
  source/attempt lineage, full-model qualification and existing upper/work bounds.
- Keep existing schemas/layouts; singleton artifacts require C174 readers. Existing
  multi-component requests remain compatible. The separate ReadySet round-trip
  adapter and ordinary adoption defaults are unchanged.
- Verify real isolated 5PC original and PDU repair routes, linked-site synthetic
  ownership, cold legacy/new replay and focused tests. No full suite.
- Consolidate Q04's duplicated milestone narrative into current acceptance gates;
  retain exact historical methods/ledgers and keep unresolved chemistry explicit.

### Owned optional-native failure fallback (C173)

- New complete requests freeze an explicit failure policy. After an exact,
  known-stopped optional native timeout or valid worker refusal, independently
  qualify the original and publish it only if its own source/native/derivative
  proof passes. Preserve the failed job and skip later repair work.
- Keep interruptions, corrupt evidence, initial-stage failures, changed consumers
  and unknown cleanup blocking; do not renew time or retry in place. Historical
  absent-policy requests and standalone defaults retain their prior behavior.
- Share native artifact, ordered-input and repair-plan validators. Reject
  contradictory negative-report claims and normalize malformed-report objects to
  `ValueError`. Public failure review grants no usability or retry authority.
- Validate actual first/later-stage timeout, no-usable-original and normal repair
  controls, legacy/cold replay and focused tests. No full suite or adoption change.

### Independently qualified original bundles (C172)

- Qualify and publish exact prepared originals without a repair-attribution job,
  using the existing source/native, derivative and whole-bundle selection checks.
- New complete requests freeze a no-repair qualification mode by default. A clean
  graph now receives native checks; passing originals can continue diagnostically,
  while missing/failed proof remains unusable and malformed evidence still raises.
- Preserve historical request behavior when the optional mode is absent. Add a
  distinct original runtime policy with public readback; new artifacts require
  C172 readers. No automatic adoption or ordinary refinement claim is added.
- Validate actual positive/timeout PDU/5PC controls, legacy and relocated replay,
  and focused tests. No full suite this push.

### Complete frozen acquisition and repair requests (C171)

- Freeze the selected sources, model/site/native context, resources, recipes and
  limits before component work; execute explicit immutable numbered outer attempts.
- Keep operational component/generation histories shared across outer retries,
  validate reciprocal child ownership and preserve every partial output.
- Carry one cooperative allowance through acquisition, preparation, repair and
  final evidence checks; propagate unknown shared-generation ownership before
  another outer reservation. Add read-only inspection and exact-result replay.
- New opt-in request schema; existing scientific/cache formats and standalone APIs
  remain unchanged. Validate saved PDU/5PC expiry/recovery/repair and relocation.
  Broader fallback and ordinary PostMR adoption remain open; no full suite this push.

### Parent-bound acquisition and repair children (C170)

- Accept and validate optional enclosing attempt identities in component and
  prepared-repair intents while preserving legacy standalone requests.
- Pass a shrinking parent allowance through generation, qualification and repair
  without changing frozen child limits or resetting their attempt allowance.
- Prevent constant/increasing callbacks from renewing elapsed time; reject late
  enclosing success while retaining every partial child artifact.
- Add focused and real Phenix expiry/recovery/repair validation plus cold replay.
  Complete outer-request coordination and ordinary adoption remain open.

### Exact acquisitions into model/site preparation (C169)

- Join frozen source selection and exact successfully completed component attempts
  to the existing site/bundle preparer, requiring matching source, authority,
  consumer and complete component coverage.
- Freeze model/site/native context, ordered PHIL, terminal resources and acquisition
  evidence; preserve partial enclosing outputs and require a fresh destination.
- Add strict portable replay binding request/attempt identities to the prepared
  model and dictionaries. Copied requests are readback evidence, not new retries.
- New preparation schema; existing scientific/repair schemas and ordinary PostMR
  unchanged. Validate real PDU/5PC preparation-to-repair and focused tests;
  full regression remains pending after interruption and explicit user deferral.

### Frozen acquisition source selection (C168)

- Freeze explicit component sources through the existing curated/local/configured-
  Phenix selector, preserving precedence and missing-curated refusal.
- Detect source bytes or precedence changing across a batch; require fresh output
  and preserve interrupted copies. Publish source-selection completion last.
- Add strict portable readback with exact inventories, authority, typed claims and
  post-validation byte checks. Historical paths are provenance only.
- New source-selection schema, no migration or change to ordinary PostMR. Native
  usability, complete request ownership and multi-component repair remain separate.

### Durable explicit component acquisition (C167)

- Add a frozen component request with persistent locking, immutable bounded attempts,
  one shared generation allowance and parent-bound native qualification. Recover
  explicitly only after earlier owners and workers are known inactive.
- Share a cooperative elapsed allowance across lookup/generation/qualification;
  preserve every partial output and withhold late or incomplete success claims.
- Add read-only process inspection and exact-attempt portable scientific readback.
  Bind generation children by durable parent identity, including pre-reservation
  interruptions where a later attempt legitimately uses the same next slot.
- New request schema and optional nested parent binding; existing standalone
  generation, cache formats and chemistry remain compatible. No migration or
  ordinary adoption; discovery and whole-pipeline coordination remain separate.

### Maintained isolated candidate qualification (C166)

- Promote the two-coordinate-seed qualification protocol into a maintained owned
  executor and lazy callback for cache-first acquisition, preserving scientific
  validators, explicit representation permission and existing store qualification.
- Share a cooperative elapsed allowance across preflight, controls and readback;
  preserve partial failures and publish success only after both seeds qualify.
- Add strict portable scientific readback, frozen input/consumer/process bindings,
  and exact report-field validation. Extract the unchanged isolated model serializer
  for non-mutating replay; existing generated control bytes remain identical.
- New execution schema is separate from existing cache and C165 ownership formats.
  No migration, automatic retries, ordinary adoption or new chemistry support claim.

### Isolated qualification process ownership (C165)

- Reuse the prepared process backend with fixed operation-specific scopes, keeping
  existing repair record schemas and recovery bindings compatible.
- Add a distinct two-job isolated qualification owner and non-mutating reader,
  binding frozen inputs, invocation intent, child identity and verified cleanup.
  Missing identity and uncertain cleanup remain unknown; no saved command replay.
- Validate real PDU/5PC source/candidate seeds, legacy repair replay and relocation.
  This process layer does not qualify chemistry, own the full callback, provide a
  total acquisition budget or enable ordinary adoption. Focused tests only.

### Prepared-repair requests and fresh-attempt recovery (C164)

- Add an explicit request wrapper freezing prepared input bytes, phase/total
  limits and a finite attempt allowance. Reuse the campaign persistent lock;
  each call creates one fresh numbered directory and UUID, preserving prior work.
- Bind prepared process evidence to its exact request and attempt. Retry checks
  require known coordinator/worker inactivity; unknown identities, missing intent
  and publication gaps remain blocked. Readers only report advisory availability.
- Add diagnostic schema 1 / `cif-prepared-repair-request-v1` and optional parent
  ownership in C163 headers. Existing one-shot/scientific formats remain readable.
  No automatic retry loop, chemistry change, migration or ordinary adoption.
- Preserve original errors when sealing cannot finish, recheck source/consumer
  identity, and retain every failed or interrupted attempt. The per-execution
  total allowance remains cooperative; whole-acquisition ownership remains Q04.

### Prepared-repair process ownership (C163)

- Route prepared native capture, derivatives and attribution through campaign
  cleanup, preserving immutable prelaunch intent, child identities and verified
  stop records outside scientific evidence inventories.
- Add conservative read-only inspection of the execution and all its workers.
  Unsealed work requires coordinator and worker inactivity; publication gaps
  remain unknown. Observe coordinator exit before enumerating final workers.
  No reader signals saved processes, mutates records or authorizes a retry.
- Add diagnostic schema 1 / `cif-prepared-repair-process-v1` and an anchored header
  reference in the existing execution report. Prepared execution now requires
  POSIX ownership; standalone adapter defaults/scientific schemas stay unchanged.
- Preserve original failures when completion cannot be sealed. Unknown cleanup
  cannot masquerade as ordinary negative scientific evidence. Request locking,
  fresh-attempt recovery and whole-acquisition coordination remain Q04.

### Shared prepared-repair allowance (C162)

- Add optional `total_timeout_seconds` (integer 1–3600) to the explicit prepared
  repair executor. One monotonic allowance begins before preflight and limits
  each worker to the smaller of its phase limit and whole seconds remaining.
- Refuse later work and successful completion after the allowance expires,
  including an overrun during publication or the final recorded-time boundary.
  Preserve all partial files and grant no retry or fallback permission.
- Keep local Python preparation/publication and worker cleanup cooperative;
  this is not a hard wall-clock kill or whole-acquisition process ownership.
  Omitted total allowance preserves existing per-phase execution behavior.
- Add diagnostic configured/elapsed fields and distinguish no configured total
  from a cooperative allowance. Existing public runtime schemas and scientific
  gates remain unchanged; no migration or ordinary adoption is introduced.

### Curated CIF loop parsing (C161)

- Read curated bonds and ideal atom coordinates with existing CIF1 block/token
  parsing, independent of row wrapping, comments and blank lines. Preserve exact
  prime atom names, source chemistry and preferred coordinate values.
- Refuse repeated/ambiguous tables, conflicting declared components, incomplete
  rows, duplicate atom identities and nonfinite requested coordinates instead of
  silently selecting or truncating them. No source rewrite or schema migration.
- Close Q02 with all ten packaged curated sources, ordinary PostMR fixture
  preparation and the exact recorded C145 projected-DZ parser failure.

### Maintained prepared-bundle repair execution (C160)

- Add an explicit execution API composing graph repair planning, full native
  before/after capture, source/site checks, separate starting/repaired derivative
  checks, native attribution and existing whole-bundle selection/publication.
  Inputs are the existing prepared bundle containing qualified acquisitions.
- Select a qualified repair or an independently qualified starting bundle using
  the existing policy. Missing proof grants no fallback. Malformed evidence,
  changed source/plan/receipt bytes or adapter exceptions refuse and preserve
  partial outputs. A graph no-op launches no native job and grants no usability.
- Verify the selected installed consumer before reservation, require a fresh
  output separate from source/SDK, and bound each native phase. Append diagnostic
  progress and return exact relative evidence references; these records do not
  authorize recovery or imply whole-acquisition ownership/a total deadline.
- Reuse existing independent runtime publication/readers. No existing artifact
  migration, CLI/default PostMR, worker, numerical/chemistry threshold or installed
  SDK changes. Ordinary adoption and actual refinement remain separate.

### Exact-source retained dictionary fallback (C159)

- Extend explicit cache-first acquisition with an optional retained snapshot on
  a generation-recipe cache miss. Reuse independently qualified older-recipe
  numerics before spending a new generation attempt; preserve their exact original
  recipe, producer, stopping evidence and diagnostic notes.
- Require exact selected source bytes, authority and representation permission.
  Existing snapshot/store gates validate chemistry and native evidence. Changed
  consumers or supported stale native policies require qualification of disposable
  copies; no qualifier leaves a read-only requalification request. Failure never
  silently retries generation or treats the source itself as a usable dictionary.
- Keep current-generation-recipe cache precedence and original-recipe cache reuse.
  Preserve failed generation attempts and independently freeze the chosen entry
  for relocation. No schema migration, CLI/default PostMR, scientific threshold,
  source projection or automatic graph-repair change. Full acquisition ownership
  and budget remain separate.

### Cache-first owned source generation (C158)

- Add an explicit acquisition API composing qualified dictionary reuse with
  immutable source-generation attempts. A current hit skips generation and
  qualification; a changed consumer requalifies saved bytes before generation.
  Without a qualification adapter, misses remain non-mutating.
- Map the declared source authority, reader dialect, step budget, representation
  policy and producer family into a distinct reusable recipe. Native pins/version
  remain producer provenance; execution deadlines/attempt limits stay frozen in
  the generation request. Existing recipes/entries retain their meaning.
- Independently reassess retained candidate chemistry, then require complete
  current native evidence before publication. Qualification uses disposable
  copies and cannot silently change source/candidate/consumer inputs. Preserve
  every failed attempt; no automatic retry or unqualified source fallback.
- Preserve unknown convergence as unknown; a lack of a convergence claim is
  not evidence of nonconvergence. Freeze original stopping, execution and error
  diagnostics with the usable dictionary, including post-write failures.
- Store schema 1 and snapshot readers remain unchanged. New optional acquisition
  provenance records exact request/consumer and generation identities. This is
  an explicit component API, not ordinary PostMR adoption or whole-acquisition
  ownership/deadline/fallback. No CLI, dependency or chemistry threshold change.

### Durable source-generation requests and attempts (C157)

- Add an explicit request-owned generation API with an exact frozen source,
  recipe/native pins, persistent nonblocking lock, numbered immutable attempts
  and a fixed finite allowance. Each call performs at most one fresh attempt;
  prior output and incomplete records are never repaired or overwritten.
- Unsealed attempts require both coordinator inactivity and stopped known worker
  groups before another attempt. Missing ownership publication or foreign/unknown
  activity blocks recovery. Read-only inspection creates no lock and grants no
  retry authority. Completion evidence binds the phase records and candidate
  receipt; it does not grant chemical usability.
- Read completion records before their dependencies to avoid false corruption
  during concurrent publication. Normalize destination dot segments before
  installation containment checks, refusing aliases before creating request files.
- Normalize POSIX `ps` start identities to UTC/C locale. A timezone change must
  not make a live coordinator appear dead; older incomparable markers remain
  uncertain. Existing campaign worker-group liveness semantics are unchanged.
- Add schema 1 / `cif-source-generation-request-v1`. Legacy one-shot generation,
  chemistry/qualification, cache/checkpoint formats and CLI remain unchanged.
  Ordinary cache-first acquisition, other native adapters and adoption remain
  separate Q04/Q05 integration work. No automatic retry loop is enabled.

### Durable source-generation process evidence (C156)

- Source-preserving native generation now uses campaign-owned process cleanup
  for both the installed help probe and builder. SIGTERM, Ctrl-C, timeout and
  process-record publication failure stop the owned group when verifiable.
  Surviving or uncertain descendants cannot produce a stopped receipt.
- Add immutable schema-1 `cif-source-generation-process-v1` invocation records:
  prelaunch UUID/request context, live child identity and verified completion.
  Read-only inspection preserves missing/unknown state and never authorizes a
  retry or treats process completion as chemical qualification. Reusing a phase
  directory or log refuses; partial outputs remain intact.
- Help and builder share the existing generation timeout budget. Cleanup has
  its own bounded grace period. Existing candidate/representation chemistry,
  native worker bytes, cache policies and adoption gates retain their meaning.
  Automatic acquisition scheduling/retry and other native adapters remain Q04.

### Dictionary acquisition destination preflight (C155)

- Reject symlinked, dangling-symlink and regular-file snapshot ancestors before
  cache lookup or acquisition/requalification callbacks. A read-only miss keeps
  valid missing output parents absent; existing output is still refused.
- Recheck the destination when freezing the snapshot. Store/snapshot schemas,
  source/chemistry qualification and numerical selection are unchanged. This
  preflight does not reserve an attempt or establish process ownership.

### Captured derivatives with absent parallelity (C154)

- Qualify an authenticated zero-parallelity capture using the unchanged
  eight-family derivative audit. Require zero inventory, raw energy, sampled
  contribution and no unfulfilled parallelity request; plane-order testing is
  explicitly not applicable, never a fabricated pass.
- Add embedded `cif-captured-zero-parallelity-gradient-v1` and
  `cif-native-parallelity-absent-v1` evidence. Historical numerical cores and
  nonzero-plane capsules retain their bytes and meaning. Older readers refuse
  the new context; no stored entry, checkpoint or source migration is required.
- The exact-source PDU/5PC repaired control now selects and publishes with its
  original empty custom-restraint context. Ordinary recovery/adoption and
  zero-context geometry optimization remain separate work.
- Require a targeted prior-work review before solving problems in long-running
  or context-consolidated projects; record prior evidence and the remaining gap.

### Source-faithful repaired runtime bundles (C153)

- Freeze a verified repaired or independently qualified fallback bundle, including
  source/site preparation, complete native attribution and derivative evidence.
  Public bundle resolution/assessment replays that proof after relocation.
- Add schema-1 `cif-qualified-repaired-component-runtime-bundle-v1`; existing
  ReadySet bundle policies and callers retain their meaning. No automatic PostMR
  adoption, installed-dictionary edit or checkpoint migration is introduced.
- Exact-source saved PDU/5PC candidates preserve the retained phosphate H/charge
  state. Twelve graph-selected torsion omissions pass native attribution,
  derivatives and public replay in a separate complete-monomer NAR control.
  The current mixed scaffold's intended phosphate state remains a separate gate.

### Source-bound repaired-bundle decision (C152)

- Add a read-only composition gate binding independently source-qualified site
  preparation to the exact full-native repair chain and fixed-coordinate
  derivative evidence. Return the model, ordered dictionaries and PHIL together.
- Reuse the existing usable-candidate policy. A fallback requires its own passing
  derivative evidence; absent, failed or merely preserved input is not promoted.
  Malformed or mismatched evidence refuses instead of masquerading as failure.
- Q03 remains open for a positive native source/repair join and C141 publication.
  Retained PDU/5PC sources and current numerical dictionaries differ in phosphate
  H/charge state; torsion repair does not authorize resolving that difference.

### Full native identity through captured numerical jobs (C151)

- Accept the existing opt-in full-monomer capture contract in maintained repair
  attribution and derivative adapters. Validate the original request, worker and
  complete residue identities; preserve the same proof in fresh numerical jobs.
- Carry the explicit restraint-copying policy through geometry preparation and
  endpoint native readback. Missing, contradictory or downgraded evidence refuses;
  legacy captures retain their prior meaning and replay without migration.
- The 42-residue mixed scaffold passes full-identity capture, six-proxy attribution,
  sampled derivatives and a bounded geometry transfer control. This closes queue
  Q01; source-qualified repaired selection remains Q03, without automatic adoption.

### CIF Doctor completion queue and project continuity

- Reconcile C00–C150 evidence into one dependency-ordered completion queue,
  distinguishing implemented diagnostic components, unfinished ordinary integration,
  chemistry-transfer gaps and explicitly deferred extensions.
- Preserve stale ledger planning fields as historical metadata and point current
  status to C150 and the queue. Clarify implemented native diagnostics in the
  original methods blueprint; no scientific/runtime verdict or schema changes.
- Apply a project-wide policy to finish an active bounded checkpoint and queue
  new ideas unless an explicit switch is requested, with a clear choice and
  interruption handoff when priorities conflict.

### Maintained native attribution for linear-torsion repairs (C150)

- Add a bounded fresh native job around the exact ordered repair chain. Freeze
  the bundle and every native stage; bind repeated single-proxy references to
  maintained worker/core bytes, consumer identity and installed source hashes.
- Schema 1 `cif-captured-linear-torsion-attribution-v1` replays complete numerical
  attribution offline after relocation, without executing saved code or reading
  historical SDK paths. Failed attempts remain immutable and explicitly unqualified.
- The actual six-proxy 5PC/PDU mixed-scaffold result is reproduced exactly under
  Phenix 2.2.1-6174. Source-chemical qualification, derivative checks and coordinate
  adoption remain separate; ordinary workflows and ReadySet behavior are unchanged.

### Graph-selected linear-torsion bundle repair (C149)

- Add an explicit ordered-bundle planner that scans modeled component graphs
  and omits only torsions containing an already declared linear triple-bond
  angle. Freeze every intermediate candidate; no residue-name exceptions,
  coordinate-based permission or installed-library edits are introduced.
- Schema 1 `cif-declared-linear-torsion-bundle-v1` rederives every candidate
  offline. Separate staged gates authenticate exact native consumption and
  attribute all inventory, energy and gradient changes to planned omissions.
- In the mixed ATL scaffold, 5PC/PDU repairs pass complete derivative and bounded
  geometry mechanics checks. The trial reaches its iteration limit unconverged;
  improved local geometry does not authorize automatic adoption or refinement.

### Captured fixed-objective geometry trial (C148)

- Add a bounded geometry adapter consuming a qualified native-capture derivative
  capsule. Reuse the existing optimizer and numerical gates while preserving the
  exact captured definitions, input order, PHIL namespace and source pins.
- Schema 1 `cif-captured-fixed-geometry-trial-v1` owns its frozen proof and can
  replay endpoint eligibility offline. Mechanics never imply source-chemical
  approval or automatic adoption; input usability remains explicitly unassessed.
- The connected ATL scaffold trial is safely withheld after a dihedral derivative
  failure and optimizer line-search failure. A separate geometry-selected audit
  identifies near-linear PDU/5PC torsions consistent with the existing declared-
  triple-bond repair gate. No changed objective or production default is adopted.

### Captured complete-policy numerical qualification (C147)

- Add a reusable fixed-coordinate derivative audit consuming an authenticated
  native capture, without residue-code or historical recovery ancestry checks.
  Preserve exact ordered dictionaries, PHIL namespace, complete restraint policy,
  manager identity and source pins; reuse the unchanged parallelity-aware cores.
- Schema 1 `cif-captured-mixed-fixed-gradient-v1` freezes the capture and replays
  all sampled numerical evidence offline. Rehashed extra files/directories,
  altered source/worker/policy evidence and incomplete attempts are refused.
- The connected ATL scaffold and a separate 10C alpha-L-LNA numerical control
  pass. This is an additive Python diagnostic, without geometry optimization,
  ordinary-refinement qualification, automatic adoption or migration changes.

### Graph-bound connected furanose seed (C146)

- Generalize the existing FANA acyclic-arm/body fitter to source-graph roles,
  including bridged sugars, independent atom names and every declared centre.
  An explicit base-displacement limit rejects excessive motion before output.
  The immutable seed and all frozen inputs rederive offline under schema 1
  `cif-graph-furanose-bounded-bridge-seed-v1`.
- The mixed ATL control now has both native backbone bonds and all eight junction
  angles, with unchanged numerical definitions, bystanders and all 201 custom
  NARestraints requests/proxies. The outgoing bond and one base-pair contact still
  need geometry work; connectivity alone never authorizes adoption.
- Additive Python diagnostic only: no CLI/default, checkpoint migration, ReadySet
  replacement or automatic model adoption. Scientific artifacts stay local.

### Source-preserving base-anchored furanose placement (C145)

- Add an explicit diagnostic placement path using three graph-bound NARestraints
  base roles. It replaces host sugar geometry while preserving every target source
  stereocentre, internal distance and bystander record. The older compatible-sugar
  path retains its refusal of incompatible host hands.
- Freeze and rederive the exact selection, chemistry and model under schema 1
  `cif-base-anchored-whole-furanose-control-v1`. No CLI/default change, migration,
  automatic mutation or refinement adoption is introduced.
- Construct the requested eight-pair scaffold plus ATL as a diagnostic. Exact
  native definitions and regenerated NARestraints policy match, but the incoming
  backbone link is absent. Reusing the old DT policy loses C5M from three planes;
  the existing compiler restores complete membership. Connected geometry remains
  unqualified; raw models, dictionaries and native output remain local.

### Graph-bound native furanose reaction states (C144)

- Add an opt-in immutable adapter that derives per-site native modifiers from
  complete source-preserving numerics and explicit neutral furanose port states.
  It removes only the declared phosphate leaving oxygen/hydrogen or alcohol
  hydrogen, preserves every source configuration and retained protonation, and
  assigns outgoing oxygen OC2 typing under a named bounded native convention.
- Preserve source polymer classification: carry it into the runtime dictionary
  when numerical generation omitted it, and refuse contradictory supplied labels.
  Native group metadata remains unchanged; no DNA relabeling grants eligibility.
- Recompute exact dictionaries, modifiers and selectors from frozen inputs on
  every offline read. Source-terminal and internal sites sharing a component
  receive independent modifiers. Schema 1 `cif-graph-furanose-native-reaction-v1`;
  no existing schema migration, ordinary PostMR change or automatic adoption.
- Three complete Phenix controls match projected ATL definitions and declared
  links. This closes the observed ATL leaving-atom mismatch, not combined-scaffold
  construction, global linked numerical support or diffraction qualification.

### Graph-bound whole-furanose diagnostic placement (C143)

- Add an opt-in immutable whole-residue placement adapter for uniquely matched
  unbridged and 2′-O–4′-C-bridged furanose graphs. Bind host/target atom roles
  independently, preserve the complete numerical geometry and declared source
  stereocentres, and reuse explicit neutral attachment-port deletion rules.
- Refuse incompatible host hands, guessed leaving groups, stale coordinate
  references, changed source chemistry and forged/rehashed saved output. Offline
  readers recompute the result from frozen inputs after relocation. New schema 1
  `cif-rigid-whole-furanose-linked-control-v1`; no existing schema migration,
  ordinary PostMR mutation, installed-library change or automatic adoption.
- Actual ATL-to-DNA placement is refused on shared-role C3′/C4′ handedness.
  Fresh directional native controls recognize both declared links but retain
  unqualified reaction-state atoms. Neither result claims combined-scaffold or
  linked numerical support; the source chemistry is preserved for follow-up.

### Exact linked torsion energy attribution (C142)

- After the complete graph-qualified torsion-omission inventory gate, check
  that the full fixed-coordinate energy and gradient changes match the exact
  removed native proxies, including scattered indices and repeated evaluations.
- Preserve every other residual term and proxy count. Refuse changed chemistry,
  unbound coordinates, inconsistent native sources and incomplete evidence.
  The new schema-1 numerical report does not authorize model adoption or claim
  derivative, geometry or diffraction qualification. Existing policies and
  ordinary PostMR behavior are unchanged; no migration is required.

### Exact component selection in public bundle assessment (C141)

- Export a verified component selection as one model plus its exact ordered
  dictionaries/PHILs and frozen source/native evidence. Read it through the
  existing `cif-doctor assess --bundle` command; no new command is required.
- Recheck source qualification on every read, including selected ReadySet or
  order-restored output. Failed optional improvements retain the verified start
  with its own restraints. Reject damaged starts and changed saved exports.
- Preserve diagnostic-only scope and unavailable native evidence in the public
  summary. Use anchored portable errors and bounded immutable snapshots; no
  production adoption, checkpoint activation or chemistry change is introduced.

### Lossless ReadySet atom serialization (C140)

- Add an explicit source-bound heavy-PDB serialization before the existing
  strict final native check. Restore checked atom order, serials and name padding
  only when all scientific atom fields, residue boundaries and metadata agree.
- Freeze the raw/reference/output files in a fresh schema-1 anchored receipt;
  readback rederives the output. Unsupported record families and changed science
  refuse; missing or failed final evidence retains the verified starting model.
- Optional bundle roundtrip v2 records the serialization receipt and requires
  fresh exact final native evidence. Default v1 reports replay unchanged; no
  proxy-permutation tolerance, automatic adoption, CLI or checkpoint migration.

### Qualified component bundles and final ReadySet readback (C139)

- Compose two to sixteen explicit stored components under one frozen model,
  consumer, link/context and ordered CIF/PHIL contract. Reject duplicate codes,
  conflicting site/modifier ownership and undeclared supplementary inputs.
- Add an explicit source-named internal-phosphate adapter: unique OP1/O1P,
  OP2/O2P and OP3/O3P roles must match the source graph and qualified neutral
  reacting ports. Preserve literal names and retained source hydrogens. Aliased
  terminal-phosphate/free-5′-OH operations remain outside this adapter.
- Recheck the ordinary per-component ReadySet proof and its actual effective
  model/dictionaries with complete native readback. Failed or missing endpoint
  evidence retains a qualified diagnostic start; no automatic adoption follows.
- Add schema-1 bundle/roundtrip contracts and opt-in stored-site policy v4.
  Existing site policies and saved reports replay unchanged; no migration,
  ordinary PostMR default, CLI, run/checkpoint or installed-library change.

### Complete native monomer identities (C138)

- Add an opt-in full-model native capture contract. Use Phenix's existing
  `use_ncs_to_build_restraints = False` interpretation option to retain actual
  residue mappings for every chain; never reconstruct identities from a master.
- Freeze the explicit interpretation policy as the final ordered PHIL input.
  Require one complete literal monomer identity per interpreted residue and bind
  the request, maintained worker, receipt and recomputed identity proof.
- Add native-context v2 and stored-site v3 policies (schema 1). Default worker
  bytes and earlier site/context policies stay unchanged; existing saved reports
  replay exactly, including previously blocked attempts. No in-place migration.
- The four installed before/after controls preserve all recorded atoms and
  restraint families. This is opt-in diagnostic interpretation, not a change to
  production NCS refinement, ReadySet, NARestraints or automatic adoption.

### Explicit native end-state and restraint context (C137)

- Add an opt-in frozen native context for stored site preparations. Preserve
  explicitly declared terminal-phosphate OP3 while checking exact component,
  elements, connectivity and complete active phosphate bonds/angles. Internal
  OP3 and unsupported O3P remain forbidden.
- Distinguish required custom restraints from an explicitly restraint-free
  diagnostic. Check every requested bond, angle, dihedral, plane and parallelity
  against unique native edit proxies, including exact targets/weights, origins,
  selections and both planes. Missing, duplicate or unexpected edits block
  continuation; no restraint is invented to satisfy a coverage check.
- Add stored-site policy v2 and terminal-native-check policy v2, retaining schema
  1 and unchanged v1/default results. New bundles require the updated reader;
  existing captures, stored entries and runs are not rewritten.
- ReadySet remains the preparation consumer and NARestraints owns pair/stack
  intent. Formal-charge limitations and incomplete copied-chain native identities
  remain visible; no automatic adoption, CLI activation or refinement change.

### Stored dictionaries at explicit model sites (C136)

- Add an opt-in Python API that freezes a qualified dictionary, its stored
  representation policy, explicit site/end states and ordered model/CIF/PHIL
  inputs. Reuse the existing linked/terminal preparation and source guards.
- Recompute prepared files during readback; reject mismatched consumers,
  undeclared links, altered projections and unrequested artifacts. Frozen bundles
  replay after the original source, cache and checkout paths are removed.
- Bind saved native captures to the exact ordered inputs and implementation
  fingerprints. Check selected active restraints, unchanged cross-site mechanics
  and declared phosphate coverage; retain unsupported formal-charge findings.
  Reuse the existing diagnostic-only continuation policy without relabelling
  REVIEW as PASS or authorizing ordinary adoption.
- Add a separate schema-1 site receipt. Existing store/run/checkpoint formats,
  ordinary PostMR fallback and chemical-state authority remain unchanged.
  No automatic selection/adoption, CLI activation or in-place migration.

### Explicit chemistry policy in persistent dictionary reuse (C135)

- Bind supported opt-in bond representation policies in the immutable repair
  recipe, and use the existing source-bound native-evidence check for publication
  and frozen readback. Propagate the same policy through source requalification.
- Preserve default v2 request/entry serialization and unchanged numerical bytes
  across consumer upgrades. Unknown future policies cannot become cache hits or
  requalification candidates; mismatched source/policy evidence is refused.
- Keep explicit-policy entries out of automatic PostMR selection until the
  current-site route is qualified. No model adoption, phosphate-state inference,
  CLI change or run/checkpoint migration.

### Focused development validation and ordinary reuse coverage (C134)

- Add explicit smoke, chemistry, workflow, delivery and unfiltered full pytest
  profiles. Reject stale profile members, deduplicate combined selections and
  prevent inherited pytest filters from silently narrowing a named suite.
- Remove accidental repeat collection of five imported campaign tests; retain
  their original tests and all historical delivery/replay coverage.
- Exercise qualified storage through ordinary PostMR and relocated frozen output
  without replacing the cache APIs, including source/consumer/corruption fallback.
- Use focused development checks between full integration gates; preserve full
  regression for merges/releases and cross-cutting changes. No runtime chemistry,
  artifact schema, dependency, threshold or automatic adoption change.

### Source-bound linked and terminal preparation (C133)

- Propagate explicitly representation-qualified native evidence into linked and
  terminal preparation, including consistent source L-DNA declarations.
- Require exact qualification checks, graph/H/charge identity and preservation
  of every source-declared centre. Refuse projected loss of a retained centre's
  neighbours; retain explicit phosphate/end-state protections. Require conventional
  native port elements/bonds and the shared neutral-hydroxyl source-state rule.
- Add schema-1 preparation-qualification v1, linked v3 and terminal v2 opt-in
  policies. Legacy/default behavior and ordinary PostMR remain unchanged.
- Consolidate current chemistry/support summaries and roadmap; shorten the user
  and documentation entry points and regenerate the figure from its source.
  Historical scientific receipts and limitations remain preserved.

### Fixed-coordinate dictionary controls (C132)

- Add an optional read-only comparison of two complete native captures at the
  same model coordinates and declared topology. Require unchanged native context,
  ordered non-dictionary inputs and all definitions/proxies outside declared sites.
- Separate changed scalar targets and weights from observed geometry, including
  descriptive target-only and weight-only controls. Retain complete named proxy
  changes, missing atoms, hydrogen/charge inventories and deferred categories.
- Add schema-1 `cif-native-fixed-coordinate-target-comparison-v1`. Changed objectives
  never imply optimization, chemical qualification or automatic model adoption.
  No native worker, coordinate, CLI, checkpoint or production-default changes.

### Selection-aware environment review (C131)

- Add read-only partitioning of captured bond/angle/chirality measurements and
  verified native nonbonded residuals into selected-only, boundary and fixed-only
  dependencies. Retain unmeasurable rows and deferred proxy families explicitly.
- Report full-gradient norms separately for selected and held atoms. Preserve
  optimizer stopping evidence; descriptive scalar deviations never become native
  covalent energies, convergence criteria or chemical acceptance thresholds.
- Add schema-1 `cif-selected-environment-review-v1`, with a FANA entry point that
  composes the existing complete endpoint gates and exact artifact bindings.
  No new native execution, coordinate changes, CLI or checkpoint migration.

### Bounded selected-coordinate FANA geometry trial (C130)

- Add an opt-in native trial that optimizes an explicit atom subset while keeping
  the remaining coordinates exact and evaluating the complete fixed-policy
  environment. Preserve each owned attempt, raw numerical trace, stopping reason,
  source fingerprints and separate candidate; no in-place retry or adoption.
- Add read-only trial replay and a source-bound FANA endpoint review. Require
  unchanged native mechanics, exact declared topology, four source-relative sugar
  hands, sampled derivatives and explicit zero-contribution proof for any changed
  nonbonded neighbours between fixed and fresh endpoint evaluations.
- Introduce schema-1 `cif-selected-native-geometry-v1` and
  `cif-source-bound-fana-selected-geometry-v1`. Existing workers, numerical
  kernels, CLI, checkpoints and ordinary PostMR remain unchanged. No chemical
  qualification, diffraction refinement or installed-library changes.

### Replay fixed native derivatives before FANA geometry repair (C129)

- Add opt-in `gradient_indices` to native bundle inspection and read-only
  `review_native_gradients`. Reuse the maintained directional-difference audit
  and offline numerical replay, bound to exact coordinates, manager, energy,
  selected probes, static constraints and native numerical source fingerprints.
- Preserve raw disagreements as REVIEW; reject mismatched or malformed evidence.
  Restrict this initial ordinary-objective path to explicit fixed policy, no
  parallelity terms, special positions or nonidentity symmetry. No optimization,
  chemical acceptance, coordinate edit or automatic adoption is introduced.
- Add schema-1 `cif-native-fixed-gradient-inventory-v1` and recognize its exact
  maintained worker in capture readback. Default/legacy workers remain byte-identical;
  no CLI, run/checkpoint migration or installed-library modification.

### Gate FANA construction on exact declared native topology (C128)

- Add a read-only source-bound FANA topology report and strict prerequisite API.
  Reuse C109 capture/identity/proxy validation and C124 source projection checks;
  require both declared links and reject every additional inter-residue bond.
- Separate intentional NARestraints pairing bonds only through explicit frozen
  policy/PHIL, exact selections, native requests, targets, weights and edit origin.
  Origin labels alone cannot hide chemical links. Symmetry remains unsupported.
- Add schema-1 `cif-declared-native-topology-v1` and
  `cif-source-bound-fana-topology-v1`. Recognize maintained energy/nonbonded
  capture workers in the existing read-only auditor. Legacy mechanics packages,
  CLI/run/checkpoint schemas and installed libraries remain unchanged. Topology
  agreement does not grant chemical, numerical or geometry qualification.

### Attribute native nonbonded penalties to captured atom pairs (C127)

- Add opt-in `nonbonded_inventory` to linked native energy inspection. Reuse
  the actual native energy object's pair list and the existing bounded pair
  evaluator; preserve default and legacy worker bytes.
- Add read-only pair attribution with exact identity/coordinate binding,
  per-pair residual/gradient replay, container sums, manager agreement and fixed
  repeats. Retain zero-contribution pairs and group contributions by residue.
  Unsupported symmetry/functions and inconsistent evidence cannot pass readback.
- Add schema-1 `cif-native-nonbonded-attribution-v1`. This explains crowding in
  the L-FANA construction control without moving atoms, changing chemistry or
  granting geometry acceptance. Existing CLI/run/checkpoint contracts are unchanged.

### Fit a source-preserving FANA bridge seed (C126)

- Add a separate immutable construction seed using three graph-checked acyclic
  single-bond rotations and a proper rigid fit. Use the explicitly authorized
  leaving oxygen as a virtual incoming-partner target; never write it into the
  linked model. Preserve source definitions, internal heavy bond lengths/angles,
  all four sugar hands and exact flanking records.
- Bind this verified seed into the existing missing-angle adapter through an
  optional `bridge_seed` argument. Require both native links, outgoing template
  bond/angles and complete phosphate coverage; retain exact native delta checks.
- Add schema-1 seed and seeded-junction policies. Legacy C125 packages still
  replay. The L-FANA-C control now has both native links and six angles at each
  phosphate; it remains a construction diagnostic, with no chemistry/geometry
  acceptance, automatic adoption, production mutation or run/checkpoint migration.

### Restore source-named FANA junction angle coverage (C125)

- Add a separate immutable angle supplement for an already bonded three-site
  FANA control. Bind the exact model, source projection and frozen native link
  template; map each phosphate role independently without renaming source atoms.
- Add only absent incoming phosphate angles. Refuse missing bonds, conflicting
  targets, ambiguous names, incomplete captures and source/coordinate drift.
  Readback rederives the supplement; native qualification requires exactly its
  requested additions and all other captured covalent proxies unchanged.
- Add schema-1 `cif-source-bound-fana-junction-angles-v1`. The real L-FANA-C
  diagnostic gains both missing angles at the installed template's 108°/3°,
  while the original gapped placement is refused. Geometry repair, chemical
  qualification, production mutation and existing run/checkpoint schemas stay
  separate; no migration or installed-library change.

### Place a complete FANA residue in a separate linked control (C124)

- Add an immutable three-residue placement API and offline reader. Preserve the
  complete FANA geometry with a proper rigid transform, all four sugar hands,
  unchanged flanks and explicit source-named phosphate leaving-group authority.
- Use the bound NARestraints workbook for host atom roles; retain phosphate
  source names. Report both junction distances and withhold native/geometry
  qualification. Preserve incomplete attempts and rederive outputs on read.
- Add schema-1 `cif-rigid-whole-fana-linked-control-v1`. The real L-FANA-C control
  preserves its internal native definition/restraints but lacks its incoming
  native link. Existing PostMR/CLI, run/checkpoint schemas and adoption are unchanged.

### Bind explicit local FANA component identities (C123)

- Add an immutable, source-verified enantiomer package with a derived local
  NARestraints record, explicit CCD/workbook/run-code collision checks and fresh
  namespace checks when binding into consumer records. Preserve base roles and
  original workbook bytes; never alter the installed catalogue or global loader.
- Recompute package chemistry and mapping on read; reject changed records,
  incomplete receipts and occupied codes. Fold case explicitly across macOS/Linux
  and refuse CCD directory symlinks. Preserve iterator-supplied consumer records
  and retain interrupted partial outputs.
- Add schema-1 `cif-local-fana-enantiomer-component-v1`. The AAJ L-FANA-C control
  passes actual NAR pair/stack compilation and isolated Phenix generation/native
  checks. Existing CLI/model construction, run/checkpoint schemas and adoption
  are unchanged; namespace checks are not global code reservations.

### Verify explicit FANA enantiomer source intent (C122)

- Add read-only `inspect_fana_enantiomer`: require explicit whole-component
  inversion intent, a distinct target code, unchanged complete graph/H/charges,
  reversed sugar declarations and mirrored geometry in every supplied standard
  coordinate family. Reject partial mirrors, unknown/extra declared centres,
  inherited target descriptors, numerical targets and nonfinite derived geometry.
- One explicit local L-FANA-C source derived from CFL passes native generation
  and both isolated coordinate controls. Keep source intent, native usability,
  NAR registration and whole-model replacement separate.
- Add schema-1 `cif-explicit-fana-enantiomer-source-v1`; existing APIs, CLI,
  source dictionaries, mutation, run/checkpoint schemas and adoption are unchanged.

### Qualify source-declared 6-oxo purine representation (C121)

- Add an explicit structural policy for complete five-ring aromatic conversion
  beside a neutral 6-oxo purine ring. Preserve its nonshared bonds, carbonyl,
  full source H/charge/stereo state and independent native qualification.
- Carry the selected policy through generation contracts, standalone replay and
  FANA CLI inspection. Keep default and earlier whole-purine rules unchanged;
  no source rewriting, installed-library edits or run/checkpoint migration.
- GFL, L-DNA-G and PNA-G pass isolated native controls. DNA-G generates a complete
  candidate but native interpretation remains blocked by a HOP2/HOP3 naming
  assertion. Charged/8-oxo chemistry receives no new representation permission.

### Inspect FANA sources and complete candidates (C120)

- Add read-only `cif-doctor fana` and `inspect_fana` for graph-bound 2′ fluorine,
  source-declared beta-D/L arabino configuration and complete candidate retention.
  Exact source atoms, hydrogens, charge and all four sugar centres remain required;
  catalogue labels do not select chemistry. Missing coordinate hands stay unresolved.
- Ten frozen catalogue FANA sources match; three fluororibo controls are excluded,
  including OFC despite its descriptive L-FANA label. Four core FANA candidates
  pass isolated native checks; GFL remains blocked at the carbonyl-purine reader.
- Add schema-1 policy `cif-source-declared-fana-v1`; no ordinary mutation,
  phosphate/linkage changes, automatic adoption or run/checkpoint migration.

### Freeze explicit PNA source networks (C119)

- Add opt-in preparation/replay APIs for one connected, explicitly declared PNA
  source network. Preserve site-qualified atom identities and source chemistry;
  add only C114-authorized reciprocal amide bonds and exact leaving-group losses.
- Freeze manifest-declared inputs in a fresh directory and verify both hashes
  and recomputed source graph on replay. Refuse unresolved operations, mismatched
  projections, disconnected networks and overwrites; preserve partial attempts.
- Introduce schema-1 graph/package receipts under a distinct policy. No assigned
  coordinates, native types, numerical restraints, final CIP or automatic adoption.

### Generate under explicit purine representation authority (C118)

- Thread the explicit C117 policy through source-native generation using a
  separately versioned worker and receipt. Check reader, charge handoff, class
  conversion and finished graph; retain authorized native aromatic orders.
- Recompute stage evidence and complete candidate assessments during standalone
  replay. Canonical frozen source identity supports different original basenames.
  Preserve written candidates and errors independently, including partial attempts.
- Fresh 40A/APN/40C isolated generations pass independent native controls at both
  coordinate sets. Existing default worker/receipts and ordinary recovery stay
  unchanged; linked numerical qualification and convergence remain separate.

### Qualify declared neutral purine representations explicitly (C117)

- Add an opt-in assessment policy for complete source-declared neutral fused
  purine rings. Require exact atoms, hydrogen attachments and formal charges,
  a bounded valence pattern and unchanged single-bridge substituents.
- Preserve raw chemical differences and existing numerical, stereo and native
  checks. Exocyclic multiple bonds, charged rings and partial conversion remain
  unsupported. Six fresh native interpretations qualify preserved 40A/APN
  candidates and the 40C control at two coordinate sets each.
- Explicit reports use inspection-v5/usability-v3 policy IDs and fused-system
  evidence. Default reports/workers and ordinary generation remain unchanged;
  no new CLI, automatic adoption, linked PNA qualification or migration.

### Prepare connected source atom order explicitly (C116)

- Add an opt-in preparation API that orders complete atom rows through the
  declared heavy-atom graph and retains terminal H/D/T, coordinates, charges,
  stereo, original ordinals, all other tables and the source reader dialect.
- Refuse ambiguous, disconnected or unsupported inputs and existing outputs.
  Record hashes and the exact permutation in a new schema-1 diagnostic result.
- Trace 40A's extra bond to native promotion of a nonbonded coordinate reference;
  the bounded ordered-input diagnostic avoids it. Purine representation remains
  rejected; isolated ordered 40C passes native checks. Default generation,
  workers, chemical acceptance, CLI and run/checkpoint schemas are unchanged.

### Explain candidate-generation failures precisely (C115)

- Add a read-only diagnostic summary to complete source-native candidate receipts:
  distinguish source reading, graph/charge handoff, construction, execution and
  output assessment. Name actual changed identity fields and retain native errors.
- Report retained reviewable output alongside native exceptions or timeouts.
  The summary grants no chemical or native qualification; existing output
  preservation and decisions stay unchanged.
- Replay-check the optional schema-1 summary while accepting historical receipts.
  Native worker bytes, chemistry policies, run/checkpoint schemas and adoption stay
  unchanged. Record isolated 40C qualification and unresolved 40A/APN controls.

### Plan explicit neutral PNA amide source projections (C114)

- Add opt-in `neutral-pna-amide-v1` to PNA attachment contexts, requiring
  source-defined neutral reactive groups and an exact leaving atom at each end.
  Retain all other atoms, formal charges and source stereochemical declarations.
- Compose both operations through existing reciprocal-link contracts and exact
  candidate-table checks. Charged/unknown reaction states withhold the complete
  proposal; an untouched charged terminus remains in its original source state.
- Keep legacy contexts/reports unchanged. Extended schema-1 contexts use v2
  site/link policy IDs and an operation ledger; older readers reject new fields.
  No preparation, native typing, numerical targets, coordinates or adoption change.

### Distinguish bound hydrogen inventories from name differences (C113)

- Extend mapped source/native reports with hydrogen attachment, isotope/count
  and name inventories through observed heavy-atom bindings. Equal counts with
  different labels never invent individual hydrogen aliases or protonation.
- Expose moved hydrogens even when counts stay equal; withhold comparison for
  incomplete heavy-atom coverage or ambiguous hydrogen/bond graphs. The CLI
  distinguishes recorded differences from unavailable evidence.
- Preserve literal/mapped definition outcomes, charge review and old default
  captures. Additive schema-1 report fields only; no worker, run/checkpoint,
  chemistry, coordinate or adoption changes.

### Capture observed native atom-name bindings (C112)

- Add opt-in native capture of actual per-site model-to-dictionary atom bindings;
  validate indices, names, elements, coverage and contradictions before use.
- Preserve literal source comparisons and report a separate comparison using
  only observed aliases. Hydrogen, charge and adjacency differences remain
  visible; names absent from the model are never guessed.
- Keep historical base-worker bytes and receipts readable. New schema-1 fields
  are additive and explicitly policy-bound; older readers reject the new worker.
  No coordinate, chemistry, run/checkpoint or automatic-adoption change.

### Record sticky-end symmetry evidence (C111)

- Document L-3GBI complementary overhang geometry and exact crystal image,
  separating a selected G:C candidate from an A:T plane-angle rejection.
- Record installed native symmetry-interface and low-level energy controls;
  preserve the distinction between base-pair association, clash/exclusion
  qualification and covalent phosphate continuation. No runtime behavior,
  schema, chemistry, threshold or coordinate changes.

### Compile full-model NARestraints recipes and validate L-DNA (C110)

- Add opt-in `restraint_scope = all` to the dataset input card and
  `postmr --restraint-scope all` for an existing MR run. Freeze the choice
  through ordinary/campaign inputs; retain existing recipe defaults.
- Compile all detected NAR pairs and chain-order stacks with source-bound
  selectors, explicit unpaired-site coverage and native SS guessing disabled.
  Preserve TER boundaries; reject conflicting scope/forced-geometry requests.
- Separate registered source-dictionary lookup from Coot construction-parent
  selection, so L-DNA sources are readable without inventing a D-sugar route.
- Add L-3GBI live evidence: mirror round trip, TFZ 15.8, ordinary PostMR and
  exact native pair/stack membership pass. Phosphate chemical-state changes
  and symmetry end-pair coverage remain open; no coordinate refinement.
- Add schema-1 selection diagnostics and optional frozen scope fields; existing
  run/checkpoint schemas and crystallographic thresholds remain unchanged.
  Older releases reject the new input key; omission retains earlier behavior.

### Compare declared source links with native captures (C109)

- Add read-only `cif-doctor link-native MANIFEST --native-receipt FILE` to
  verify preserved capture inputs/outputs and compare exact source-defined
  endpoints with native bond membership, independent of native atom ordering.
- Separate link membership, effective source names/adjacency, unavailable formal
  charge readback and observed native types. Failed captures stay unassessed;
  wrong atoms, duplicate/extra links and altered evidence cannot become success.
- Record fresh DNA/ATL controls: DNA's bond matches but naming/hydrogen states
  require review; both installed-library ATL orientations fail on missing energy
  types. No automatic chemistry change or native type transfer follows.
- Additive diagnostic schema 1 leaves native capture/runtime/checkpoint schemas,
  preparation, dependencies and crystallographic thresholds unchanged.

### Require reciprocal source-bound attachment ports (C108)

- Add read-only `cif-doctor link-plan MANIFEST` to compose fresh site inspections
  into a closed declared link set. Both ends must identify complementary source
  ports and declare the same bond; element-only partner checks are insufficient.
- Bind relative source/model/workbook/context/candidate inputs by hash and size;
  reject ambiguous sources, escaping paths, contradictory or incomplete links,
  and changed evidence. Report unselected sites and partial candidate coverage.
- Withhold the joint proposal if any operation is unresolved or any supplied
  candidate mismatches. PNA protonation and native typing/linkage remain open.
  Additive schema-1 diagnostics leave existing preparation, chemistry thresholds,
  runtime schemas, checkpoints and dependencies unchanged; no migration.

### Bind explicit sites to exact source projections (C107)

- Add read-only `cif-doctor site-plan` with explicit source, workbook, PDB model
  and context inputs, plus optional projected-source comparison. Bind one site
  and report other occurrences without implying coverage of them.
- Require graph-checked leaving-oxygen selection and exact model inventories;
  retain terminal phosphate, other phosphate H/D, charge and stereo declarations.
  Reject hidden candidate blocks and ambiguous PDB identities/record boundaries.
- Keep PNA linkage/protonation, free-OH reconstruction, native typing/linkage and
  adoption unqualified. Exact retained-table matches remain review evidence.
  Additive schema-1 diagnostics introduce no runtime migration or dependency
  change. Existing preparation and scientific thresholds are unchanged.

### Inspect graph-bound attachment ports without changing chemistry (C106)

- Add read-only `cif-doctor profile SOURCE --code CODE --workbook FILE` with
  text/JSON evidence for single-phosphate furanose, O/C-bridged furanose and
  uncapped aminoethylglycine PNA cores. Select through explicit source topology
  and unambiguous NAR base membership, independent of codes and family labels.
- Preserve source charges, H/D, stereo declarations, phosphate oxygens and
  unclassified branches. Ambiguous/incomplete bounded searches cannot select a
  profile. Site context, leaving atoms and permitted chemical deltas remain open.
- Add schema-1 diagnostic reports with source/workbook/loader hashes and cold
  relocation checks. Existing chemistry, runtime schemas and checkpoints are
  unchanged; no migration, native execution or new dependency is introduced.

### Census the complete selected NARestraints catalogue (C105)

- Add read-only `cif-doctor catalogue --workbook FILE --ccd-root DIRECTORY`
  with text/JSON output. Audit every loader row and exact code against explicitly
  anchored CCD sources, preserving hashes, worksheet locations, duplicate-role
  conflicts, absent-role markers, source findings and exact sugar-label groups.
- Record graph checks and mapped-name coverage separately from chemical intent,
  linkage profiles and native qualification. Blank phosphate cells never imply
  phosphate absence; no OP3 removal, source repair, NAR edit or adoption occurs.
- Add schema-1 census evidence and the maintained generalizer milestones,
  including ATL and alternative backbones. Existing receipts and runtime schemas
  are unchanged; no migration or additional dependency is required.

### Qualify a complete linked PDU omission inventory (C104)

- Add a diagnostic gate that rebuilds the existing declaration-based candidate,
  verifies native triple/180° prerequisites and requires exactly its planned
  definition/proxy omissions across every modeled component occurrence.
- Two complete native interpretations remove six PDU definition rows and three
  active torsions while preserving all other inventory categories, including
  5PC, phosphate state, NAR targets, coordinates and parameter adaptations.
- Keep energy/gradient, derivative and scientific qualification separate. The
  result remains review-only; no optimizer, endpoint selection, runtime/CLI
  schema change, dependency or migration is introduced.

### Independently inspect recovered PDU torsion arithmetic (C103)

- Add a standard-library Decimal reference using exact binary coordinates,
  60/90-digit checks, automatic differentiation, independent finite differences
  and one-ULP input-sensitivity controls, without replacing a native evaluator.
- Bind the saved-data diagnostic to validated C102/C101/C100/C99/C98 lineage in
  schema-1 `recovered_precision_audit.json`; replay all arithmetic/declarations
  without Phenix, captured code, model changes or endpoint adoption.
- All 21 supported cases pass independent reference controls. The full-precision
  PDU row retains strict native/reference differences and pronounced input
  sensitivity. Three alternate-ideal cases remain unassessed. Six PDU/5PC rows
  match the existing triple/180° declaration prerequisites; no candidate is made.
- Preserve native thresholds, phosphate chemistry, NAR targets, selected models,
  historical artifacts and runtime behavior. No added dependency or migration.

### Audit numerical resolution without promoting a recovered endpoint (C102)

- Add a diagnostic adapter for the exact C101/C100/C99/C98 lineage, reusing the
  unchanged resolution-window worker, step grid, tolerances and prerequisites.
  Record fresh atom-order comparisons separately from individual sample passes.
- Save schema-1 `recovered_resolution_audit.json` with anchored resources,
  one bounded native job, read-only numerical replay and unchanged selection.
- The complete Mac audit passes 2/22 local and 4/10 broader direction rechecks.
  All six full-precision broader checks retain review, including apparent
  arithmetic agreements rejected by displacement-resolution guards. The PDU
  reversal discrepancy reproduces. C100 remains unqualified.
- Preserve previous evidence, scientific policies, CLI/runtime behavior and
  historical worker bytes. No optimizer, endpoint adoption or migration occurs.

### Diagnose recovered endpoints without changing their selection (C101)

- Add a fixed-coordinate torsion adapter bound to replayed C100/C99/C98 evidence.
  Reuse the existing geometry/force selector, native worker and numerical replay;
  preserve the prior coordinate decision even when finer samples agree.
- Save a separate schema-1 `recovered_torsion_audit.json` with anchored parent
  references, one bounded native call and read-only, SDK-free replay.
- The complete Mac audit localizes all 22 remaining local full-precision
  derivative reviews to one near-collinear PDU D:5 torsion. Other sampled local
  torsions and the remainder group pass; the same PDU torsion retains strict
  atom-order reversal review. Initial and rounded local/group checks pass at
  existing finer steps. This diagnoses evidence, not endpoint usability.
- Keep C100 unqualified and the verified recovered model selected. No numerical
  tolerances, source chemistry, NARestraints targets, runtime or CLI changes;
  historical reports need no migration.

### Bound geometry trials for recovered objectives (C100)

- Add an explicit geometry adapter bound to replayed C98 source/native evidence
  and C99's exact initial derivative proof. Reuse the unchanged geometry worker,
  optimizer, endpoint derivative thresholds, serializer and native qualifiers.
- Save a separate schema-1 `recovered_geometry_trial.json` with anchored parent
  references, a maximum of two native calls and a read-only decision replay.
  Keep the verified recovered model when optional endpoint checks fail.
- The complete Mac trial lowers the fixed target 12.54% but stops after 58
  iterations with a line-search rounding error. Six full-precision and four
  rounded sampled directions retain review; the endpoint is not selected and
  conditional native reread is skipped. Preserve all evidence and prior runs.
- Do not activate a runtime bundle, adopt a checkpoint, alter NARestraints or
  qualify ordinary refinement. Existing manifests and CLI need no migration.

### Qualify derivatives after source recovery (C99)

- Add a separate fixed-coordinate derivative audit bound to a fully replayed
  C98 recovery, its exact native manager, ordered resources and Phenix consumer.
  Reuse the unchanged corrected evaluator, numerical worker, tolerances and
  both-order plane controls; never inherit the previous objective's proof.
- Save schema-1 `recovered_mixed_gradients.json` with checksummed parent anchors,
  one bounded native process and read-only numerical replay after relocation.
  Failed and timed-out attempts retain their preparation and partial outputs.
- The complete Mac test passes all 168 sampled directions and both orders of
  58 planes plus six controls, preserving native energies and coordinates.
  This qualifies the explicit local evaluator at these inputs; no optimization,
  runtime activation, ordinary refinement qualification or migration is added.

### Requalify preserved source candidates in the current mixed model (C98)

- Add an explicit diagnostic that binds a preserved candidate and its source
  to exact manifest-owned archive members, replays the current endpoint lineage,
  and repeats isolated and full-model native checks at fixed coordinates.
- Recover DF in the current 863-atom fixture using the unchanged C18 candidate.
  Preserve source bond orders, hydrogens and formal declarations; apply explicit
  incoming/outgoing site preparation while retaining the OP2 hydrogen.
- Save a separate schema-1 recovery receipt with read-only, relocatable replay.
  Refuse prior selected-site modifiers and shared component containers in this
  bounded policy. Preserve unrelated resources, NAR policy and old runs.
- Do not transfer the prior objective's derivative or endpoint qualification,
  activate a runtime bundle, optimize coordinates or adopt a checkpoint.
  Existing runtime manifests, CLI behavior and C95 selections need no migration.

### Trace current component declarations to their sources (C97)

- Add a read-only source-to-current declaration inventory to mixed runtime
  bundle assessment. Report exact component references, changed declarations,
  declared site modifications and historical generation findings separately.
- Preserve unknown metadata and distinguish partial from formal charge. An
  internal OP3 deletion does not excuse OP2, hydrogen or sugar-bond changes;
  canonical graph-input agreement makes no claim about installed numerics.
- Add `solution_report.source_state_review` and a compact text summary after
  the existing saved-evidence replay. Original manifests and qualification,
  selection, stopping, exit codes and chemical/numerical policy remain unchanged.
  Existing C95 bundles need no migration; no repair or native execution is added.

### Make mixed-bundle qualification explicit (C96)

- Show the solution summary in plain-text CIF Doctor assessment, including the
  selected endpoint and original stopping note. Mixed-bundle text and additive
  JSON `qualification_scope` distinguish preserved source-chemistry findings,
  the explicit corrected evaluator and unqualified ordinary refinement.
- Record the actual Mac C95 handoff and consolidate the current capability map.
  Keep ATL independent and record future chemical-reference-to-restraints inputs,
  including possible ChemDraw exports, separately from drawing-to-model work.
- Canonicalize owned temporary paths in two test fixtures on macOS, avoiding
  `/var` versus `/private/var` false failures while retaining symlink guards.
  Give the fake optimizer timeout test a realistic interpreter/help startup
  window while retaining its descendant-cleanup assertions and production limits.
- Preserve bundle schemas, selection, exit codes, chemical/numerical policy,
  historical receipts and all scientific artifacts. No migration is required.

### Hand the qualified mixed endpoint to the ordinary bundle reader

- Add `cif-qualified-mixed-runtime-bundle-v1`: the exact selected PDB,
  ordered dictionaries and PHIL files are frozen with the complete source
  capsule once. The existing `cif-doctor assess --bundle` entry point resolves
  this policy as well as the earlier single-component runtime bundle.
- Reconstruct six bounded temporary data views and replay the maintained
  saved-evidence reader before consumption. Resource hashes and ordered bytes,
  selection, nonconvergence and source-chemistry notes must reproduce. A final
  hash check follows assessment without repeating the numerical replay.
- C95 supplies a source-bundled, saved-only handoff/relocation test. No new
  native process, optimization, diffraction data, checkpoint or scientific
  approval is introduced. Historical C90-C94 producers and evidence stay intact.
- Returned C94 and independent Linux replay both select the qualified endpoint:
  all five gates and all 693 staged scientific files reproduce with zero new
  native calls. Platform-local comparison counts remain observations, not gates.

- Frozen validation passes: 59 new cases, 1,577 focused tests, 5,524 full-suite
  tests (two skips, 276 subtests), and source-removed capsule-only public CLI
  readback. All selected inputs and original notes reproduce with zero processes.

### Replay saved endpoint reports across mathematical libraries

- Record returned C93 derivative and seventeen native mechanics passes, with
  automatic saved-endpoint selection and original nonconvergence preserved.
- Add a separate portable replay adapter without changing the C93 producer,
  worker, original reader or artifacts. A shared propagated roundoff comparison
  applies only to derived Cartesian measurements; captured chemistry, native
  proxies, derivative evidence, warning classes, signs and ranks remain exact.
- Add a saved-only C94 delivery that preserves the exact C93 ZIP once and
  verifies bounded opaque ancestry. It requests no native process, optimization,
  cache write, production adoption or student CIF review. Original local C93
  validation and all historical diagnostic results stay unchanged. All 79 new
  cases, 1,436 focused and 5,465 complete-suite tests pass (two skips, 276
  subtests), with frozen code/test/figure bytes and no later supplement.
  Source-removed real-parent execution and independent capsule-only replay pass
  with zero native calls and all 693 scientific files unchanged.

### Fill the saved-endpoint resolution window without relaxing qualification

- Record the exact returned C92 audit: all six local and five of six broader
  derivative rows pass. One global direction lacks adjacent resolved samples;
  the usable constructed fallback and original negative evidence remain intact.
- Add a separately versioned uniform 1-3-10 sampling grid with the missing
  3e-8 A step. Keep 1e-4 absolute/relative tolerances, two adjacent passing
  samples, floating-resolution screens, native kernels and optimizer fixed.
  Enforce exact recipe step/tolerance metadata in the new independent reader.
- Bound 120 rows within the unchanged 2,000-call budget; retain conditional
  identity/native-proxy readback and automatic usable fallback. The C93 ferry
  independently replays the exact C92 parent and preserves nested archives once.
  No new model optimization, cache write, production adoption or student CIF
  approval is added. Local validation: **PASS: 75 new cases; 1,357 focused tests; 5,386 full-suite tests; source-removed replay**. Actual Mac
  C93 native qualification was pending at that publication checkpoint; its
  returned result is recorded above. Full scientific structure approval remains open.


### Qualify saved endpoint derivatives with guarded finer samples

- Verify returned C91: all group attribution and finer group checks pass, while
  three local directions in both torsion orders lack an adjacent passing pair.
  Their smallest-step agreement and approximately quadratic error reduction
  support near-linear finite-step conditioning, without proving a native bug.
  Preserve the original local validation and actual C90/C91 verdicts separately.
- Add an evidence-selected fixed-coordinate recheck with unchanged tolerances,
  two adjacent passing new samples, actual displacement and floating-point
  resolution guards. Preserve all earlier positive proofs and recheck exact
  original failed whole-objective/family directions under the same manager.
- Require unchanged serialization, conditional native PDB identity/definition/
  proxy readback and a nonworse fixed objective before selecting the separate
  saved endpoint. Any optional failure retains the usable constructed model
  with notes. No optimizer, chemistry/mechanics edit, adoption, cache write,
  refinement or student CIF approval is added. All 149 final new cases are frozen
  before full collection: 61 module / 88 ferry cases and 1,282 broader focused
  tests across thirty-seven files pass. The same frozen checkpoint passes 5,311
  complete-suite tests (two skips, 276 subtests, 1,027.37 s), with no later source
  edits or test supplement. Source-removed inspect/standalone replay also passes
  with zero SDK/subprocess calls, exact C91/C90/C89 ancestry and unchanged source,
  path, configuration, edit and store checks. A documentation-only update records
  these final results without changing the delivered code. Actual Mac C92 native
  endpoint qualification remains pending.


### Isolate saved-endpoint torsion conditioning without optimization

- Verify returned C90 and retain its original local evidence. The fixed target
  falls 84.394% before a line-search rounding error; three full-precision global
  and dihedral directions retain review while rounded directions pass. Preserve
  the correct automatic usable-initial fallback and all separate source findings.
- Add a fixed-endpoint dihedral audit using generic geometry/gradient selection
  with recorded bond-path support; compare both orders, native single/container terms,
  finer finite-difference steps and full/selected/remainder arithmetic. Completed
  replay is evidence, not derivative approval or proof of a native bug.
- Bind four explicit parent views to the exact original C90 archive and preserve
  that compressed archive once. Keep native kernels, definitions and NARestraints
  policy unchanged. No optimizer, chemistry/mechanics edit, adoption, cache write,
  refinement or student CIF inspection is added. All 131 final new module/ferry
  cases are frozen before complete-suite collection; 1,133 focused tests across
  thirty-five files and actual-parent SDK-free preparation/readback pass. The full
  suite passes 5,162 tests (two skips, 276 subtests, 862.21 s) on the same frozen
  checkpoint, with no later source/script/test/figure changes or supplement.
  Source-removed inspect/standalone replay passes with zero SDK/subprocess launches,
  exact opaque C90 and embedded C89 archives preserved once, and unchanged outer
  archive bounds. Its actual Mac return is recorded separately in the next entry.


### Trial geometry from the freshly qualified mixed manager

- Verify returned C89: all eight sampled gradient families and both orders of
  all fifty-eight planes pass, including tilted/rotated controls. Preserve the
  native energy, coordinates, definitions, source fingerprints and exact C88
  parent; append the actual return without changing original local evidence.
- Add one bounded geometry-only trial through the unchanged native worker,
  corrected evaluator, optimizer and atom-identity serializer. A separate adapter
  binds genuine C89 initial-only evidence, then endpoint derivatives and fresh
  native PDB readback qualify a separate usable coordinate result automatically.
  Keep the verified initial model as fallback; nonconvergence becomes notes.
- Preserve the exact compressed parent ZIP once with declared temporary views,
  rather than expanding ancestry repeatedly. Keep archive bounds, NARestraints
  authority, source findings and existing mechanics unchanged. No student CIF
  gate, dictionary generation, adoption, cache publication or refinement is added.
  C90 validation passes 917 focused / 5,031 full tests (two skips, 276 subtests,
  718.58 s), with all 116 new cases frozen before full collection and no later
  source/script/test/figure changes or supplement. Real-parent SDK-free preparation
  and precondition-adapter checks pass. Source-removed inspect/standalone readback
  passes with zero SDK/subprocess launches and the exact opaque C89 ZIP preserved
  once. The actual C90 return and its usable fallback are recorded separately
  above, without changing the original local evidence.


### Audit fresh initial gradients in the exact qualified mixed model

- Verify returned C88 saved replay: all 869 payloads and 866 C87 members remain
  exact; all 315 checks, 297 scientific files and the original mechanics PASS
  reproduce with two saved and zero new native calls. Preserve previous local
  validation and the original failed C87 envelope.
- Add a separate initial-only corrected-gradient diagnostic for the exact active
  mixed manager, retaining coordinates, definitions, source authority and the
  NARestraints policy. Fresh global/category differences, both plane orders and
  tilted/rotated controls use the existing correction and native evaluator;
  the previous different manager's qualification is not reused as proof.
- Bind saved numerical evidence through explicit context/linked-parent anchors
  and preserve parent transport limits. No optimization, generation, adoption,
  refinement or student CIF approval is added. Focused validation passes 600
  tests across twenty-two files; all 106 final new cases are frozen before full
  collection. The full suite passes 4,915 tests (two skips, 276 subtests,
  694.66 s) with no later source/script/test/figure changes or test supplement.
  Source-removed cold inspect/readback passes with C88 preserved once, no new
  SDK process and unchanged archive limits. The actual Mac C89 derivative PASS
  is appended separately without changing this original local evidence.


### Replay completed native context checks by stable check identity

- Verify returned C87: both native context reads pass all membership and saved-
  parent equivalence checks. Preserve 291 PASS / 24 unsupported formal-charge
  checks, original report/qualification and failed envelope; only top-level
  check-row ordering differs after JSON key sorting.
- Deterministically order context checks by unique complete ID and accept only
  identical typed named rows under the unchanged formal-charge compatibility
  rule. Keep other nested order, statuses, shared C85 helpers, context policies,
  chemistry, native kernels and all scientific gates unchanged.
- Add `--saved-native-only` to the existing ferry for the exact C87 capsule.
  Preserve all payloads once; emit a compact hash-bound `saved_mixed_context.json`
  summary with two historical / zero new native calls. No SDK discovery,
  generation, optimization, adoption or scientific qualification is added.
  Local validation passes 512 focused / 4,809 full tests (two skips, 276 subtests,
  599.28 s), including all sixty-one new cases frozen before collection. Source-
  removed saved replay preserves the mechanics PASS with zero SDK processes.
  The actual C88 return is appended separately below its original local evidence.


### Preserve explicit native modifier loops at every row count

- Record C86's first worker stopping before model interpretation while loading
  a one-row OP3 modification serialized as scalar CIF items. Preserve its failed
  report, old parent/fallback and original local validation. All 697 payloads and
  exact C85 parent verify; maintained replay preserves all 110 context files.
- Write every nonempty modifier atom category as an explicit `loop_`, preserving
  parsed rows, IDs, chemistry and strict mechanics gates. Record context policy v2;
  the maintained reader replays legacy v1 with exact original scalar bytes.
- Retry the exact C86 capsule through the existing ferry with explicit
  `--delivery-prefix 87_Cedar`; retain builder default 86. Keep shared `_emit`,
  prior linked preparation and native kernels unchanged. At most two fixed native
  reads; no Coot/ReadySet, generation, optimization, store write or adoption.
  Local validation passes 451 focused / 4,748 full tests (two skips, 276 subtests,
  641.54 s), with all thirty-eight new cases frozen before collection. Source-
  removed grammar and exact legacy replay pass without SDK processes. Fresh Mac
  v2 modifier parsing/native qualification remains pending.


### Test source-declared DNA groups and explicit incoming OP3 contexts

- Verify returned C85 saved replay: all 584 payloads and exact C84 parent,
  zero new / two historical native calls, with all 132 scientific files and the
  same REVIEW/four coverage/group gates preserved.
- Select actual native findings generically, requiring explicit source DNA and
  strict graph eligibility. Prepare only DNA group metadata and site-specific
  incoming OP3/attached-H deletion; retain types, outgoing H/type, charges,
  surviving numerical/order/state fields, bystanders and source-state findings.
- Add the C86 explicit-parent-anchored context diagnostic and ferry. Two fresh
  fixed native reads must preserve all eight named-proxy families and old
  same-policy target/gradient values, then pass the unchanged full qualifier.
  No optimizer, generation, adoption or scientific approval is added. Final local
  checks pass 413 focused / 4,710 full tests (two skips, 276 subtests, 555.57 s),
  with all seventy-four final new cases frozen before collection. Source-removed
  preparation/readback preserves every parent payload without SDK processes.
  Actual Mac C86 fixed-native qualification remains pending.


### Replay saved linked-native evidence with deterministic formal-charge rows

- Verify returned C84: both native workers complete, and declared NAR, all
  thirty-eight backbone links, selected projections and triple targets pass.
  Preserve four coverage/written-group gate failures and the original REVIEW;
  actual native classification is DNA at all forty-two sites.
- Deterministically order formal-charge evidence only in the mixed-linked writer;
  keep the shared helper/other legacy consumers unchanged. Accept atom-keyed
  unavailable/contradiction-row permutations only with unique IDs and exact typed
  rows/statuses/other order, including valid insertion-coded sites.
- Add `--saved-native-only` to the existing linked-recovery ferry for the exact
  C84 archive. Preserve its failed receipt and all payloads; emit compact logical
  references to saved report/qualification instead of a copied scientific subtree.
  Historical native calls stay two, new calls zero. No chemistry, SDK execution,
  generation, optimization or adoption is added. Final checks pass 395 focused /
  4,636 full tests (two skips, 276 subtests, 627.18 s), including all thirty-eight
  final cases frozen before collection. Actual-C84 and source-removed replay
  preserve the REVIEW with zero processes. Returned Mac saved replay is pending.


### Test recovered component dictionaries in the fixed mixed-model context

- Verify returned C83: all 445 payloads and the exact C82 parent; source-native
  IGU generation preserves source graph, charges and finished sugar configuration.
  Both fixed isolated native cases pass twenty-one checks and repeat evaluations;
  select automatic continuation with notes while retaining unreported convergence.
- Add a generic C84 linked-context diagnostic using existing source-qualified
  preparation, selective component replacement and the unchanged mixed model
  and NARestraints policy. Keep unselected parsed rows and unrelated bytes intact;
  retain unrelated group/state findings and the existing full-model DNA gate.
- Compare the same prepared bundle with declared NA additions disabled and with
  the exact active policy; native secondary-structure guessing stays disabled.
  No Coot/ReadySet, generation, model optimization, cache publication, adoption or
  refinement is requested. Local validation passes 343 focused / 4,598 full tests
  (two skips, 276 subtests, 637.71 s), including all forty-five final new cases
  frozen before collection. Source-removed cold preparation/readback passes with
  every C83 payload preserved and no SDK process. Fresh Mac C84 remains pending. Source-state findings and scientific qualification stay separate.


### Recover hard-invalid generated component numerics from the frozen source

- Verify returned C82: one Phenix 2.2.1-6174 ReadySet call preserves constructed
  heavy coordinates but writes coincident IGU C2/N3 atoms and a 0.000 Å bond target.
  The existing numerical guard correctly stops before every fixed native read.
  Preserve the original REVIEW, all dictionaries and separate source-state findings.
- Add the C83 isolated recovery diagnostic for the saved numerically deficient
  component set, selected from actual hard capability failures independent of
  residue code. Renamed-component, multiple-failure and valid-bystander regressions
  protect the general rule. Reuse the source-native complete CCTBX builder with
  fresh installed source pins, bounded steps/time and retained written output
  and stopping evidence; conditionally apply existing isolated native usability
  and automatic decisions. No new Coot/ReadySet run or full-model substitution.
- Preserve source authority, native kernels, NARestraints and all previous local
  validation. Local C83 checks pass 242 focused / 4,553 full tests (two skips,
  276 subtests, 520.98 s), including all thirty-four final new cases. Source-removed
  cold preparation/readback passes with no SDK process. Fresh Mac recovery/native
  results remain pending.


### Read back the exact mixed-pair construction through ordinary numerical inputs

- Verify returned C81: all 175 payloads and the exact runtime/source bindings;
  fresh Coot 1.3.3 construction passes nine OP3 removals, ten graph transports,
  both curated rules and the complete twenty-pair policy with no raw fallback.
  Preserve original C80/C81 local evidence and historical review outcomes.
- Add an explicit C82 diagnostic using the exact C81 ZIP, fixed constructed model,
  sixteen separate original component sources and active NARestraints PHIL.
  Use one bounded ordinary ReadySet call and the existing effective selector;
  keep generated-state differences and raw output visible. Do not rerun Coot.
- When numerical coverage is complete, compare at most two fixed native managers
  with guessing disabled. Resolve PHIL selections against actual native atoms,
  require exact NAR additions and unaffected proxies, and check backbone links,
  site inventories, finite parameters/repeats and PDU/5PC triple targets.
- Keep the preserved construction available with notes. No student CIF approval,
  chemical-state repair, native-kernel change, model optimization, refinement,
  automatic adoption or production checkpoint is added. Final local validation
  passes 188 focused / 4,519 full tests (two skips, 276 subtests, 406.52 s), with
  all twenty-eight new cases collected before launch. Source-removed cold
  preparation/readback passes with exact C81 sources and no SDK process.
  Fresh Mac C82 and scientific qualification remain pending.


### Include source-validated curated DNA in phosphate context proof

- Verify returned C80 Coot 1.3.3 construction and its preserved context REVIEW:
  DF retains unproved internal OP3, eight generic sites retain raw coordinates,
  and the independent scaffold guard stops before constructed-policy compilation.
- Admit curated DNA only after the same source-graph and discarded frame preflight
  used for supported parent-overlap sites. Extend the discarded parent-scaffold
  shadow, then transfer only existing-sanitizer-proved OP3 deletions and authorized
  selected serial repairs to raw coordinates. Record additive `curated_context`
  source/parent bindings; preserve all passthrough, CONECT and chemical guards.
- Keep final curated placement, graph transport, source dictionaries, sanitizer,
  native mechanics and NARestraints unchanged. C81 repeats the fresh eight-pair
  construction using the existing builder/template and no historical ZIP input.
- Independently bind curated context source/parent hashes, sites and candidates;
  retain the scaffold guard and recheck all final removal sites with the existing
  phosphate auditor. Local evidence: 132 focused tests and exact saved-C80 replay
  pass (nine OP3 deletions, 267 serial repairs, ten graph/two curated outcomes,
  zero raw fallback and complete twenty-pair policy compilation). Source-removed
  cold replay with all sixteen real C80 sources passes; no synthetic DC or fresh
  SDK qualification. Maintained prior-lineage replay passes under current code.
  Full-suite validation passes 4,491 tests (two skips, 276 subtests, 424.25 s),
  with all fifteen new cases collected before launch. Fresh Mac C81 remains
  pending. No new public replay API, ReadySet, optimizer, refinement, checkpoint
  or NAR release.


### Construct the explicitly mapped eight-pair fixture

- Add independent C80 construction and PDB-selector compilation on the public W
  frame: eight requested pair families at sixteen sites, with twelve canonical
  background pairs retained. Freeze ordinary selected sources and exact identity.
- Audit global/context preservation, ten graph-selected fragments and two exact
  existing curated placement rules with their bond intent and occupancy/B transfer.
  Compile twenty declared NARestraints pairs and thirty-eight chain-adjacency
  stacks with native guessing disabled; keep sixteen orientation controls separate.
- Fix mixed graph/curated serial authority for explicitly mutated sites only.
  Frozen passthrough guards and graph/OP3 chemical scope remain unchanged; the
  new fail-before case and 53 combined context/construction tests pass afterward.
- Distinguish PDB selector binding from active native membership. Preserve errors,
  raw-fallback notes and portable source evidence; students do not approve CIFs.
- Validation: 154 focused tests, 4,475 full-suite tests (two skips, 276 subtests)
  and one integration test added after collection pass; all current cases are
  covered. Source-removed inspect-only checks pass with 162 runtime members/fifty
  payloads and an explicit nonnative DC fixture. Maintained prior-lineage replay
  also passes without subprocesses or captured-code execution.
- Returned Mac C80 completes Coot but retains context/audit REVIEW before
  constructed-policy compilation. No donor data, ReadySet, native worker,
  requested model optimizer, refinement, checkpoint or NAR release is added;
  Coot internals are not exhaustively observed.


### Use per-component ReadySet inputs in ordinary PostMR

- Verify returned C78: 8,741 payloads, the exact C76 parent, eight ReadySet
  checks and both native readbacks pass. Zero builder/template calls are observed;
  all 28 roundtrip checks preserve numerics, heavy sites, 38 links and 3,148 terms.
- Ordinary PostMR now passes every normalized component separately, including
  curated, cached and uncached fallback inputs. Keep the combined dictionary and
  legacy provenance reference; add ordered portable actual-input references.
- Source/cache priority, numerical checks, native mechanics and NARestraints stay
  unchanged. No student CIF gate or repeated Mac diagnostic is introduced.
- Validation: 139 focused / 4,408 full tests pass (two skips, 276 subtests),
  with five fail-before cases and source-removed cold ordinary-route checks. The
  intended eight-pair native membership and ordinary end-to-end run remain separate.


### Bound historical review paths and preserve failure diagnostics

- Record the C77 macOS path-limit failure before native execution; retain the
  original C76 input and all prior scientific qualifications.
- C78 opts into checked indexed staging with short physical object paths and a
  declared shallow prerequisite view. Export preserves original logical names,
  bytes and manifests; legacy staging and scientific-reference rules remain.
- Report the first error even when staging or archive collection fails. A clearly
  scoped failure ZIP can retain verified input members from memory; incomplete
  staging is never reported as preserved. Native mechanics and NAR are unchanged.
- Validation: 639 focused / 4,403 full tests pass (two skips, 276 subtests),
  including 23 new cases. Source-removed cold transport under a simulated macOS
  limit preserves every C76 payload/manifest; maximum observed path is 404 bytes.
  Fresh Mac C78 native consumption remains pending.


### Preserve component registration when supplying cached ReadySet dictionaries

- Verify returned C76 initial native mechanics and preserve its original
  three-builder ReadySet review and automatic verified-start choice.
- C77 supplies exact parameterized components separately to the ordinary helper;
  strict consumption/native gates remain unchanged. Retain v1 report compatibility
  for explicitly excluded opaque files and derived diagnostic roundoff only.
- Fresh Mac per-component consumption and whole-model endpoint readback remain
  pending; ordinary production orchestration and NARestraints are unchanged.
- Validation: 552 focused tests pass, including 57 new cases and two fail-before
  regressions. Cold source-removed transport preserves all 6,691 C76 payloads;
  component inputs resolve independently after relocation. Full suite: 4,380 pass,
  two skips and 276 passing subtests.


### Verify cached dictionaries through whole-model construction and ReadySet

- Verify returned C75 ordinary ReadySet cached-input consumption and effective
  native usability for DP/PDU/5PC: all 24 consumption and 63 native checks pass,
  with source-proved memory queries and exact frozen inputs.
- Add explicit C76 whole-model cached-dictionary readback around one ordinary
  ReadySet control. Preserve every named native restraint/link and automatically
  retain a verified constructed start on an optional roundtrip review. Existing
  single-component checks, native mechanics, cache identity and NARestraints stay
  unchanged; the eight-pair live run and scientific qualification remain separate.
- Validation: 495 focused / 4,323 full tests pass (two skips, 276 subtests),
  including 52 new tests. Cold source-removed transport preserves every C75
  payload and independently resolves the prepared whole-model bundle. Actual
  Mac C76 native/ReadySet qualification remains pending.

### Distinguish a checked native hardware query from chemistry subprocesses

- Verify returned C74: 5,304 payloads, exact C73 parent, runtime inventory and
  reported runner SHA. The sole child call in all three controls queries macOS
  memory during CCTBX neighbor-grid setup; original v1 reviews remain preserved.
- Add a v2 execution guard: classify only that exact command with fresh captured
  native source and a complete caller prefix whose call lines match AST spans.
  Keep raw counts, seven other checks and all scientific mechanics unchanged;
  unknown, modified or incompletely proven children retain review.
- Add C75 on exact C74 and retain v1 frozen-report compatibility. Passing controls
  receive unchanged fixed native checks. No dependency, NAR, cache, dictionary,
  coordinate or ordinary-argument change. Mac v2 qualification was pending at
  delivery; returned C75 is verified above.
- Validation: 365 focused / 4,271 full tests pass (two skips, 276 subtests),
  including 48 new tests and two fail-before cases. Cold relocated inspect-only
  transport preserves every C74 payload and resolves three control copies with
  original build-source reads and all subprocesses forbidden.

### Identify observed ReadySet subprocess calls without changing acceptance

- Verify returned C73: 4,830 payloads, exact C72 parent, pinned runtime inventory
  and reported runner SHA. All three ReadySet controls complete with exact cached
  numerics and unchanged heavy sites. Each has seven true checks and one false
  no-subprocess check; no fixed native readback runs. Child commands remain unknown.
- Add bounded literal args, executable/shell/cwd and caller frames to observed
  Popen constructor events, without capturing the environment or coercing opaque
  objects. Keep every child at review and preserve all eight acceptance checks.
- Add C74 on exact C73 with preserved prior evidence and no install, chemistry,
  native-mechanics, cache, ordinary-argument or NARestraints change. Distinguish
  new ReadySet-only receipts from fixed native readbacks; old receipts remain exact.
- Validation: 317 focused / 4,223 full tests pass (two skips, 276 subtests),
  including 27 new tests and five fail-before cases. Cold relocated inspect-only
  transport preserves all 4,830 C73 payloads and reads three independent controls
  with original build-source reads and all subprocesses forbidden.

### Capture indirect ReadySet observer sources before retry

- Verify the returned C72 prelaunch failure: 4,482 payloads, unchanged C71
  lineage, pinned runtime and reported runner SHA. No ReadySet/native readback
  launched; retain the original failed receipt and independently verified inputs.
- Explicitly freeze named observer modules missed by the bounded import scan,
  preserving selected-root, size/budget and hash checks. The real captured layout
  becomes 25 sources; indirect-import regressions cover both builder/no-builder
  paths and keep unsafe or changed sources blocked.
- Add C73 retry on exact C72 without altering chemistry, cache keys/numerics,
  ordinary arguments, observer gates, native mechanics, NARestraints or dependencies.
  Actual Mac consumption and current whole-model/full-run checks remain pending.
- Validation: 290 focused / 4,196 full tests pass (two skips, 276 subtests),
  including 22 new tests and both original fail-before cases. Cold source-removed,
  relocated inspect-only transport preserves every C72 payload and independently
  reads three controls with original build reads and all subprocesses forbidden.

### Observe ordinary ReadySet consumption of qualified cached dictionaries

- Add C72 on exact C71. Use ordinary ReadySet arguments through a selected
  literal Python entrypoint observer transport; the dispatcher shell is not
  executed. Record selected builder/template calls, Python child calls and
  effective actions without changing native functions or arguments.
- Require complete observation, unchanged heavy sites and exact cached numerics
  after existing effective-dictionary precedence. Passing isolated controls may
  receive one fixed native readback each on unchanged saved full-H seeds; no
  ReadySet hydrogen-placement claim. Cap three ReadySet calls at 180 seconds
  each and three fixed native reads at 60 seconds each; no retry.
- Preserve verified inputs, original stopping notes and independent frozen
  relative/hash-bound artifacts. Inspect-only uses no installed process/cache.
  Add an optional private process hook to `_run_readyset`; default execution,
  source chemistry, native mechanics, NARestraints and dependencies are unchanged.
  Actual Mac consumption and current whole-model/full-run qualification remain
  pending; no student CIF review gate is added.
- Validation: 268 focused / 4,174 full tests pass (two skips, 276 subtests),
  including 37 new tests; final scope/controller checks pass 37/37. Cold relocated
  inspect-only transport preserves all 4,231 C71 payloads, passes three independent
  control readbacks and forbids original build-source reads and all subprocesses.

### Record successful returned C71 ordinary PostMR cache handoff

- Verify all 4,231 payloads, unchanged C70 parent, 159 runtime members and the
  reported runner SHA. DP/PDU/5PC each reuse exact saved numerical bytes through
  the ordinary acquisition API; all 63 current native checks pass in three
  actual Phenix 2.2.1-6174 readbacks with matching recorded consumer identity.
- Reproduce normalization, the combined ReadySet input and six finite repeated
  energy/gradient evaluations. Three independent copies survive source/cache/
  evidence removal; original producer/stopping notes remain exact. No generator,
  optimizer, Coot, ReadySet or refinement process runs in this probe.
- Close the isolated cache gate. Ordinary ReadySet consumption/no-regeneration,
  whole-model linked/NARestraints membership and the eight-pair full run remain
  separate. This evidence-only update changes no runtime, chemistry, mechanics,
  schemas or dependencies and introduces no student CIF approval gate.

### Reuse qualified local numerics in ordinary PostMR

- Call a shared acquisition batch before ReadySet. Keep ordinary source
  chemistry for Coot/audits and feed eligible cached numerics through existing
  normalization/combination and parameterized-input precedence.
- Require exact source/authority/chemistry, supported repair/backend and current
  recorded Phenix identity: lazy version discovery, configured dispatcher and
  all eight API/three energy source hashes. Retain ordinary preparation for
  misses, corruption and changed/unverified consumers; missing curated sources
  retain their existing failure. No student CIF approval is introduced.
- Preserve read-only cache entries, original producer/stopping notes and
  independent relative run snapshots. Add PostMR reuse/fallback solution notes;
  no store migration, dependency, NAR release or scientific kernel change.
- Add C71 on exact C70: the ordinary API selects cached DP/PDU/5PC dictionaries,
  then at most three bounded fixed native reads check normalized inputs.
  ReadySet/Coot/generation/optimization and the full eight-pair run remain
  separate from this probe. All 231 focused / 4,137 full tests pass (two skips,
  276 subtests; 389.49 s). Cold source-removed/relocated inspect-only transport
  preserves all 4,008 parent payloads and independently resolves three fallbacks
  with every subprocess forbidden. The actual Mac C71 cache/native return now
  verifies all three reuses and 63 current native checks; see the returned-evidence
  entry above.

### Record successful returned C70 source-bound dictionary reuse

- Verify all 4,008 payloads, byte-identical C69 parent and 158 pinned runtime
  members. DP/PDU/5PC each save a source-bound entry and immediately reuse it.
- Reproduce 63 native checks, separate triple reports and 72 result artifacts
  with subprocesses forbidden; six independent copies resolve after removing
  their original source/cache/evidence. Retain original numerical bytes,
  authority, consumer identity and producer/stopping notes, including usable
  PDU nonconvergence. No native, generator or optimizer process runs.
- Close the saved-cache gate and identify ordinary PostMR cache consumption as
  the next integration boundary. Preserve C68/C69 failures and all existing
  chemistry, mechanics, tests, dependencies and schemas. Current installation,
  linked/model and full-run qualification remain separate; students do not
  inspect or approve CIFs.

### Finish source reuse from completed native qualification

- Verify all 3,849 returned C69 payloads, complete C68 lineage and 158 runtime
  members. Reproduce all 63 passing native usability checks and six fixed repeat
  evaluations. The fallback occurs after qualification in a reporting caller.
- Separate mutually exclusive dictionary/native triple reports; preserve active
  targets, torsion/bending findings and unchanged scientific mechanics.
- Add C70 saved replay: verify exact native worker/spec/input/output and consumer
  bindings, then publish/reuse exact C69 source-bound numerics with original
  producer/stopping notes. No new native, generator, optimizer or ReadySet call.
- All 201 focused / 4097 full tests pass (two skips, 276 subtests; 374.02 s),
  including the strengthened original caller regression. Reject 14 actual-return
  mutations. Cold relocated delivery publishes three entries and reuses all three
  with every subprocess forbidden; six independent copies survive cache/source
  removal. Preserve all 3,849 parent payloads in 4,008 output payloads.
  Source selection replays captured ordinary bytes/authority; current installation,
  site/model and full-run integration remain separate. No dependency, store
  migration, NAR release or student CIF approval change.

### Correct ordinary-source reuse probe layout and retry C68

- Verify all 3,766 returned payloads, preserved C67 parent and 158 runtime
  members. Reproduce three passing source projections and the exact prelaunch
  preservation refusal without native/captured execution. No native worker ran;
  the historical count of three describes adapter attempts.
- Put temporary model/PHIL inputs beside the readback directory, preserving the
  guard, definitions, qualification criteria, cache keys and scientific mechanics.
- C69 consumes the exact failed C68 capsule, retries up to three 60-second fixed
  readbacks and checks immediate reuse. Count attempts separately from native
  receipts; a prelaunch failure claims no native proxy validation.
- Add a regression through the real native preflight/freezing path with an
  explicit failed-worker stub. All 183 focused / 4079 full tests pass (two skips,
  276 subtests; 363.99 s). Relocated inspect-only transport preserves all 3,766
  parent payloads, replays three exact-source projections/failures and resolves
  standalone fallbacks, with every subprocess forbidden. Mac qualification is
  complete in returned C69; a later reporting call requires the C70 saved replay.
  No dependency, migration, NAR release, student gate or adoption change.

### Requalify saved numerics against ordinary selected sources

- Keep exact store keys and curated precedence; prove source projections and
  require current native evidence before a new source-bound numerical entry.
- Preserve old entries, numerical bytes, producer and stopping notes; reuse
  repeats and retain independent relative run copies. Failed candidates retain
  ordinary source preparation. Optional cache-write failure retains a qualified
  run copy. No student CIF gate, native mechanics or dependency change.
- Add C68 on exact C67: up to three fixed native readbacks, no generation,
  optimization, ReadySet or production adoption. Its return stopped before native
  launch; C69 completes native qualification and returned C70 completes source-bound
  publication/reuse. The original failure remains immutable.
- All 49 new / 160 focused / 4057 full tests pass (two skips, 276 subtests;
  full run 367.96 s). Saved-data replay passes 63 checks and six
  relocated qualified copies; cold inspect-only transport forbids subprocesses.
- Bind successful and failed native receipts to relative probe-directory anchors;
  no host-absolute path is their sole operational reference.
  Old store/run schemas remain valid; no migration or NAR release required.

### Record the verified C67 ordinary source/compiler return

- Verify all 3,713 payloads, unchanged C66 parent/manifest and 157 runtime
  members; reconstruct the reported runner using only recorded NAR dirty state.
- Independently reproduce ordinary source selection (15/15), all eight declared
  pair recipes and 16 stacking directions using returned installed CCD bytes
  and maintained code, with every subprocess forbidden. All 39 source/PHIL
  byte copies match and resolve independently after source-layout removal.
- Preserve six curated sources and expected DP/PDU/5PC source-bound cache
  misses, original entries and stopping notes. Close this source/compiler gate;
  automatic repair/adoption, current native/site qualification and full run
  remain separate. No runtime, dependency, schema or student-review change.

### Preflight ordinary sources and exact intended NARestraints pairs

- Share source selection metadata with the existing ordinary Path API; preserve
  curated/local/configured-Phenix priority and refuse missing curated fallback.
- Reconcile equivalent operational role aliases in ordinary lookup and the
  process-local NAR loader; retain conflicts and the unchanged workbook.
- Accept one exact scalar or loop CIF metadata identity; reject duplicate or
  contradictory component IDs without changing chemistry or numerical terms.
- Add C67 on exact C66: freeze 15 selected sources, check saved-repair source
  applicability and compile the exact eight pairs plus 16 stacking directions.
  No native process, source substitution, model change, optimizer or adoption.
- All 49 new / 141 focused / 4008 full tests pass (two skips, 276 subtests;
  full run 327.17 s). Relocated real-C66 transport passes with simulated
  installed sources and all subprocesses forbidden. The returned Mac source
  preflight now passes; ordinary automatic repair/adoption remains pending.
  No dependency/run migration.

### Record the verified C66 persistent-reuse return

- Verify all 3,659 payloads, the byte-identical C65 parent/manifest and all
  155 runtime members; reconstruct the reported runner using only its
  recorded NARestraints dirty-state metadata difference.
- Reproduce all 30 reuse/source/authority/consumer controls under maintained
  code and independently validate nine returned snapshots with exact source,
  numerical, qualification and original stopping/limitation evidence. All
  subprocesses and external scientific reads are forbidden during readback.
- Close the C66 reuse-transport gate. Ordinary automatic acquisition/adoption,
  intended pairing/stacking and the requested eight-pair live run remain
  separate; no student CIF gate, native process, optimization or adoption.
- Documentation/evidence only; no runtime, dependency or schema change.

### Persist qualified component numerics and reuse before generation

- Add a shared user-local dictionary store and acquisition resolver. Bind source,
  declared chemistry/authority, numerical recipe and backend family; preserve
  immutable producer/consumer/qualification/parameter hashes and stopping notes.
- Reuse before acquisition, including usable nonconverged candidates. Consumer,
  native-check-policy and combined Phenix upgrades requalify saved bytes before
  regeneration. Keep original producer attribution after requalification.
- Publish atomically, exclude corrupt/unusable or symlink-substituted entries,
  and freeze independent relative run snapshots. Optional cache-write failure
  still retains a verified run copy. No new package, daemon or external upload.
- Add C66 --local-dictionary-reuse-only on exact C65 for DP/PDU/5PC persistence,
  repeat reuse, source/authority/version invalidation and cache-removal/relocation
  controls. Zero new native/generator/optimizer processes; native evidence is
  inherited, not a fresh installed energy-library qualification.
- Ordinary automatic acquisition/adoption, intended-pair compilation, the full
  eight-pair run and PDF integration remain separate. Native mechanics, NAR
  authority/workbook, source chemistry and existing run schemas stay unchanged.
- All **76 new regressions**, **389 focused / 3959 full tests** pass
  (two skips, 276 subtests; full run 355.38 s). Relocated actual-C65 delivery
  passes all 30 controls and preserves every input payload with subprocesses
  forbidden. Nine frozen snapshots survive owned-cache removal and relocation.
  The returned Mac C66 transport also passes all 30 controls and nine independent
  snapshot reads; its complete C65 parent remains unchanged.

### Record the verified C65 construction-native return

- Verify all 3,587 returned payloads, complete byte-identical C64 parent and
  all 153 runtime members. Reconstruct the reported runner exactly using only
  its recorded NARestraints dirty-state metadata difference.
- Reproduce the maintained preparation and qualification with subprocesses
  forbidden: 93 PASS, zero REVIEW, three unsupported formal-charge readbacks;
  all 3,148 unaffected restraints and both active triple screens pass.
- Close this saved construction-native gate. Record that the construction-only
  DP:C fixture lacks declared supported pairing intent; use the requested
  Z:P combination for subsequent pairing integration. Persistent repair reuse
  and ordinary automatic adoption remain planned.
- Documentation and evidence only: no runtime/schema/dependency change, new
  native call, optimization, production checkpoint or student CIF gate.

### Compare native restraints by structured atom identity and replay C64

- Verify all 3,552 C64 payloads and unchanged C63 evidence. Both Phenix
  2.2.1-6174 workers complete; active PDU/5PC triple length and linear-angle
  targets pass. Six unaffected-proxy reviews arise from display-label padding.
- Bind proxy labels to their own manager indices, then compare named identities
  with field padding removed. Preserve ordered endpoints, elements, every target,
  weight, symmetry, origin and multiplicity. Reject ambiguous identities or
  inconsistent labels. All 3,148 unaffected terms match without changed physics.
- Add C65 `--saved-postmr-construction-native-only`: replay exact preparations,
  original workers/specifications, input/output/result bindings and implementation
  fingerprints as data. Record the corrected qualification separately and
  preserve every historical receipt. Zero new native calls, generation or
  optimization; scientific/full-run integration remains open. No student CIF gate.
- Record required persistent local reuse of usable numerical repairs, with
  source/state/provenance keys and separate site/geometry validation. The store
  remains pending automatic-repair integration; C65 does not implement caching.
- All **138 new regressions**, **347 focused / 3883 full tests** pass
  (two skips, 276 subtests; full run 353.98 s). Cold relocated delivery
  preserves all C64 payloads and passes with every native subprocess forbidden.

### Read back ordinary Coot construction with fixed native restraints

- Verify all 3,489 C63 payloads and unchanged C62 parent. Coot 1.3.3 completes
  all three whole-base transports after exactly three proved OP3 deletions and
  69 selected serial normalizations. The unchanged final sanitizer removes
  nothing; all unselected identities/elements/XYZ survive. No raw fallback.
- Extend maintained saved construction replay to every C63 context/transform
  stage; preserve historical C62 fallback and captured Python as data only.
- Add C64 --postmr-construction-native-only: exact canonical/constructed models,
  existing source-qualified modifiers, two bounded native interpretations,
  exact backbone/site/proxy/triple checks and fixed repeated evaluations.
  Disable native secondary-structure guessing; preserve NAR authority and all
  source numerical targets. Different-objective energies are not ranked.
- All **93 new regressions**, **362 focused / 3745 full tests** pass
  (two skips, 276 subtests; full run 344.88 s), including strict C63 replay and
  deleted-build/relocated delivery with every source payload preserved. Fresh
  Phenix 2.2.1-6174 readback remains pending on the Mac. No Coot rerun, ReadySet, optimizer, observations,
  production checkpoint/adoption or refinement. Generic NAR compilation and
  automatic acquisition/repair remain integration work before the eight-pair
  full run. No student CIF gate, new NAR release or ATL merge gate.

### Prepare verified internal-phosphate context before ordinary base restoration

- Verify returned C62: all 3,445 payloads preserve C61; Coot 1.3.3 completes
  three graph constructions. All three whole-raw-site fallbacks are correct for
  unmatched OP3; no rigid transport is exercised and raw/final bytes are exact.
- Add ordinary postmr-source-graph-internal-phosphate-context-v1: inherited
  CONECT/unchanged atom authority permits selected serial normalization; the
  existing sanitizer proves internal OP3 deletions in a discarded parent-frame
  shadow. Transfer only deletions to original raw coordinates, then use the
  existing proper whole-base transport and unchanged sanitizer recheck. Frozen
  phosphate intent, curated placements and unsupported-site fallback stay intact.
- Add C63 same-path fresh controls and independent context deltas. Report actual
  completed raw/context composition as OBSERVED, leaving inspect-only unobserved
  and old receipts unchanged. Preserve timestamped opaque Coot backup payloads
  through a narrow checked portable map; scientific paths remain strict.
- All **140 new regressions**, **290 focused / 3652 full tests** pass
  (two skips, 276 subtests), plus actual-C62 strict replay and deleted-build
  relocated transport. The everyday edit, all original payloads and narrow
  backup transport preserve their checked scope. Returned C63 closes fresh Coot construction; native readback remains separate. One fresh Coot construction process is bounded at
  600 seconds; no new optimizer, ReadySet, Phenix, NAR release/compilation,
  observations, fake checkpoint or refinement. General repair/adoption and the
  exact eight-pair full run remain separate; no student CIF gate.

### Preserve complete modified-base geometry in ordinary PostMR construction

- Verify all 3,406 C61 payloads, unchanged C60 evidence and the exact selected
  model/19 CIFs/14 PHILs. All 15 fresh staged native checks pass with two finite
  repeated evaluations; ordinary assessment remains REVIEW with solution notes.
- Replace partial same-name base copying in ordinary parent restoration with
  source-graph connected-base rigid transport. Restore parent DNA sugar/backbone
  while retaining the raw base's internal geometry and attachment hand within
  PDB rounding. Unsupported/bridged/ambiguous sites retain the whole raw site
  with nonfatal notes; canonical and explicit curated placements stay intact.
- Share `postmr.construct_postmr_model` between ordinary preparation and fresh
  MTZ-free C62 `--postmr-construction-only` controls. Bound control Coot execution
  at 600 seconds; leave ordinary default timing, source chemistry, NAR policy,
  native kernels and the qualified correction unchanged.
- Clarify bundle summary native_selection as VERIFIED_SOURCE_CAPTURE with
  native_selection_executed false; preserve historical C61 receipt bytes.
  All **118 new regressions**, **257 focused / 3512 full tests** pass (two skips,
  276 subtests). Actual-C61 strict replay, deleted-build/relocated transport,
  poisoned imports, aliased temporary roots and preserved everyday-edit checks
  pass. Returned Coot 1.3.3 completes construction with whole-raw-site fallback
  at all three controls; see the internal-phosphate context entry. No ReadySet,
  new NAR
  compilation, fake checkpoint, diffraction/refinement or further saved-geometry
  optimizer cycle. General repair/adoption and the exact eight-pair full run
  remain next integration work; no student CIF gate.

### Stage the qualified selection as a portable runtime bundle

- Verify all 3,300 C60 payloads and unchanged C59 parent. Fresh initial and both
  endpoint sampled derivatives pass, with all 17 native readback and eight
  selection checks. Retain the usable endpoint with notes and preserve
  NOT_CONVERGED_LIMIT at 1,000 iterations/1,033 calls; no further cycle required.
- Add cif-qualified-runtime-bundle-v1 and the public read-only
  `cif-doctor assess --bundle PATH` consumer. Stage the exact selected model,
  19 CIFs and 14 PHILs with ordered relative anchored hashes and activation
  evidence, preserving original resources and inherited limitations.
- Add C61 `--runtime-bundle-only` on exact C60. Perform one fresh native
  readback from the staged layout against C60's qualified rounded manager,
  preserving all identities, definitions, proxies/links and NARestraints policy.
- All **106 new regressions**, **215 focused / 3394 full tests** pass (two skips,
  276 subtests), plus actual-C60 relocated replay and standalone ordinary CLI
  assessment after the source capsule and build paths are gone. The everyday
  edit, poisoned-import and aliased-temporary-root checks pass. Returned staged
  native Mac execution passes all 15 checks. No generation,
  optimizer, new NAR policy compilation, diffraction/refinement, fake AutoMR or
  PostMR checkpoint, automated acquisition/adoption or PDF rendering. Curated
  precedence, NAR authority, ATL independent scope and the eight-pair plan stay fixed.

### Trial geometry under the qualified replacement manager

- Verify all 3,097 C59 payloads, both completed native workers and automatic
  selection of the qualified DP B:4 candidate with notes. The twelve baseline
  checks and 67 candidate checks pass; formal-charge readback remains unsupported
  without contradictions. All 877 atoms, 43 sites, 38 links and explicit
  NARestraints mechanics survive.
- Add C60 `--scaffold-geometry-only` on exact C59. Audit fresh initial corrected
  derivatives and bind the new manager's own constraint signature. Carry the
  C26 general plane proof only under exact plane/parallelity, named-atom and
  native API/source agreement; preserve the established correction and kernels.
- Use the existing geometry worker, L-BFGS and termination rules for one trial
  capped at 1,000 iterations. Require endpoint derivatives at full precision
  and PDB-rounded coordinates, exact native readback/serialization/source hashes,
  zero fixed-hand conflicts in both geometries and no worse full/serialized
  targets under the same new objective. The explicit geometry-choice adapter
  retains a usable endpoint or verified C59 start, including absent endpoints.
- Nonconvergence, pucker and residual outliers alone remain notes without
  mandatory continuation cycles.
  This is a new fixed objective, not a C28 continuation. All 82 new regressions,
  235 focused and 3288 full tests pass (two skips,
  276 subtests), plus actual-C59 deleted-build/relocated replay with preserved
  everyday edits, poisoned imports and aliased temporary roots. Returned native
  execution qualifies and selects the usable endpoint with notes; portable
  runtime-bundle integration follows the bounded trial. Scientific geometry, state/CIP, production adoption and PDF
  rendering remain separate. No student CIF gate or NARestraints policy change.

### Test a separate qualified dictionary in the full NARestraints scaffold

- Verify all 2,940 C58 payloads and four completed Phenix 2.2.1-6174 workers.
  All three linked controls pass their mechanics checks; eight finite fixed
  energy/gradient evaluations repeat exactly. Formal-charge readback remains
  unsupported without contradictions.
- Add C59 `--scaffold-candidate-only` on exact C58. Prepare a separate DP B:4
  bundle at the preserved full model's saved coordinates. Replace only the
  selected dictionary and site's old modifier requests; preserve shared
  definitions, other sites' requests and every unselected resource byte.
- Match a fresh original native manager before the candidate worker. Require
  all 38 backbone links, unselected definitions/proxies and every explicit
  NARestraints pairing/stacking request, with exact selected projected heavy
  restraints and finite repeatable fixed evaluations. Retain the verified
  original automatically if the candidate is unusable; no student CIF gate.
- All 73 new regressions, 137 focused and 3206 full tests pass (two skips,
  276 subtests), plus actual-C58 deleted-build/relocated preparation with poisoned
  imports, aliased temporary roots and everyday edits preserved. Returned native
  full-scaffold execution passes and selects the candidate with notes. No
  generation, optimizer, native kernel/target, production default/adoption,
  dependency, NAR release, eight-pair plan or PDF-rendering change.

### Test qualified candidates in separate DNA linkage controls

- Verify all 2,854 C57 payloads, six completed native equivalence passes and
  three source-declared DNA selections with notes. All twelve finite evaluations
  repeat exactly; complete worker/source/input/selection evidence replays.
- Add C58 `--linked-control-only` on exact C57. Prepare separate three-residue
  controls with fixed 5W6W backbone/flanks and a rigid graph-selected base graft.
  A passed, hash-bound isolated qualification explicitly bridges existing linked
  preparation to legacy DNA metadata and reassessed complete candidates; old
  callers retain their existing gates and raw findings remain visible.
- Use the existing graph-selected OP3/outgoing-H modifiers and PHIL namespace
  adapter. One canonical and three modified native workers must preserve exact
  links/targets, projected definitions/heavy proxies, phosphate tetrahedral
  coverage and flanking mechanics, with finite repeatable fixed evaluations.
- Returned native linked execution passes all three modified controls. No native
  kernel/target,
  optimizer, production adoption/default, dependency, NAR release or student
  approval change. Local validation and remaining scientific limits are in
  the native ledger; ATL and the eight-pair full-run plan stay unchanged.

### Preserve source-declared DNA metadata with verified fallback

- Verify the C56 return: 2,774 payloads, six saved native usability passes and
  three isolated CONTINUE_WITH_NOTES decisions, with zero new native calls.
- Add C57 `--source-dna-metadata-only` on exact C56. Translate only explicit
  consistent source DNA group/type metadata into separate candidates; preserve
  all other parsed fields, numerical rows, coordinates and original bytes.
  Old native classifications already say DNA despite generic written groups.
- Reuse two frozen coordinate cases per component in six bounded native
  interpretations. Require native DNA metadata, identical fixed covalent
  proxies and matching full targets/named gradients. Retain the independently
  verified original automatically if preparation or equivalence fails.
- No native kernel/target, optimizer, production pipeline/adoption, dependency,
  NARestraints release or student CIF-approval change. Actual linkage, pair
  identities, chemical-state/scientific qualification and PDF integration remain
  separate. Local validation and pending native Mac scope are in the ledger.

### Correct and replay saved native usability evidence

- Verify all 2,760 C55 payloads and six completed Phenix 2.2.1-6174 workers.
  Their twelve energy/gradient evaluations are finite and repeat exactly. Keep
  the original six audit failures and three isolated unselected decisions.
- Correct v2 native/hierarchy Cartesian comparison to a finite 1e-12 A bound.
  Match declared period-zero/zero-ESD torsions to exact native constant rows and
  weights; preserve positive-weight requirements for active terms. Canonicalize
  signed native torsion permutations, including alternate angles and periods.
- All six saved cases and three isolated decisions now pass with notes, including
  DP tetrahedral coverage. Add C56 --saved-native-usability-only to verify/pin
  captured inputs, receipts, workers and implementation sources before replay.
  Captured code is not executed; there are no new native calls or optimization.
- No CIF, native kernel/target, production adoption, dependency, NAR release or
  student approval change. Linked classification, state/stereo, geometry and
  convergence limits remain explicit. All 34 new regressions, 140 focused and
  3,026 full tests pass (two skips, 276 subtests), plus actual-C55 deleted-build/
  relocated replay with poisoned imports, aliased temp roots and everyday edits
  preserved. Exact validation is recorded in the native ledger.

### Qualify retained candidates for isolated native usability

- Verify all 2,677 C54 payloads and the unchanged parent. Three complete native
  builders finish, preserving explicit charges and all nine finished
  source-relative configurations. Retain PDU nonconvergence, DP/5PC unknown
  stopping, four DP geometry findings and the raw phosphate `both` rejection.
- Add C55 `--candidate-native-usability-only`, reusing saved dictionaries at
  source and generated coordinates. Six bounded native workers require exact
  effective definitions/covalent targets and finite repeatable native energies
  and gradients. Generation and optimization are not repeated.
- Distinguish unoriented `both` volume omission from loss of a fixed hand;
  require complete native four-bond/six-angle coverage while preserving the
  mechanical-difference note and legacy verdict. No component-name exception.
- Feed verified evidence into the existing automatic decision core for this
  isolated generated-candidate pool. Nonconvergence is a note; no student CIF
  inspection, linked adoption or ordinary pipeline change is introduced.
  Preserve ligand/non-polymer classification, formal-charge access limits and
  unresolved chemistry/geometry evidence for later linked integration.
- All 63 new regressions, 296 focused and 2,992 full tests pass (two skips,
  276 subtests), plus exact-C54 deleted-build/relocated replay with preserved
  everyday edits, poisoned imports and aliased temporary roots.
  Native Mac execution remains pending. Default native worker bytes, kernels,
  targets, dependencies and NARestraints release/workbook are unchanged.

### Generate complete source-native dictionary candidates

- Verify all 2,615 C53 payloads, six completed native setup/cache qualifications,
  123 observed calls and exact fresh comparisons. All nine native-basis source
  target signs agree; DP changes from its unprepared endpoint. Preserve local
  hand/marker warnings without declaring finished-molecule inversion.
- Add explicit C54 --source-candidate-generation-only on exact C53. Pass exact
  source-dialect native objects with declared charges into the selected existing
  full builder; native run owns Setup, construction, optimization and output.
- Request one 180-step optimization block per component within 600 seconds.
  Retain written candidates across nonconvergence and later errors; record exact
  chemical/charge/numerical comparisons and finished four-neighbor configuration.
  Missing stereo is a note; known unusable outputs remain excluded from future
  automatic selection. Students do not inspect CIFs.
- Keep native proxy usability, automatic adoption and solution PDF integration
  separate. ATL remains public source/compiler only. No dependency, NAR release,
  installed patch, changed kernel/target or ordinary PostMR behavior.
- All 41 new regressions, 469 focused and 2,929 full tests pass (two skips,
  276 subtests). Exact-C53 deleted-build/relocated transport passes with poisoned
  imports, aliased temp roots and everyday edits preserved.

### Test native source-coordinate setup before chiral construction

- Verify all 2,502 C52 payloads, six constructors, 120 observed calls and exact
  fresh/previous comparisons. All nine integer-key/name/link/vector proofs pass;
  eight source target signs agree. Preserve DP C1-prime and temporary hand/
  marker warnings without calling them assembled-molecule inversion.
- Add explicit C53 --source-constructor-setup-audit-only. Pin selected builder
  and original Setup sources, recognize normal preparation order and call Setup
  once per worker. Require unchanged component/format and exact input-coordinate
  caching; retain cached values again after construction.
- Compare separate fresh prepared controls/observers while reporting the old
  unprepared endpoint separately. Preserve original targets, weights, kernels,
  source chemistry, old qualifications and bounded six-worker scope. ATL remains
  a public control. Full builder/generation/CIP/adoption remain separate; native
  C53 results are pending. No new dependency, NAR release or installed patch.
- Centralize explicit action/input routing to keep C52 setup separate from
  C50/C51 index-only inputs. All 47 new regressions, 343 focused and 2,888 full
  tests pass (two skips, 276 subtests). Actual C52 deleted-build/relocated
  transport passes with all nine proofs and historical findings preserved.

### Add usable-fallback decisions and correct native integer-key observation

- Remove mandatory student CIF inspection from the product contract. Add a pure
  verified-evidence decision core: usable nonconvergence continues with notes;
  known broken alternatives trigger fallback; energies rank only the same fixed
  objective under declared source authority. Pucker is distinct from inversion.
- PostMR records additive plain-language solution_report summaries without a
  new readiness gate. Automatic acquisition/recovery, qualified bundle adoption
  and solution PDF rendering remain planned; the core alone does not deploy them.
- Verify all 2,395 C51 payloads, six qualifications and exact repeat comparisons.
  Nine empty atom-key records expose an observer mismatch, not proved chemistry
  failure. C52 records actual integer keys/link positions and index/unique_index
  identities under selected native source proofs, without extra native getters
  or changes to target mechanics. Old findings/worker pins remain replayable.
- Keep native constructors DP/PDU/5PC, ATL as a separate public control and all
  prior budgets, sources, NARestraints policy, runs and eight-pair plan intact.
  Native C52 proof remains pending; no new dependency or installed Phenix edit.
- All 41 new regressions, 296 focused and 2,841 full tests pass (two skips,
  276 subtests). Exact C51 deleted-build/relocated transport passes with old
  findings, everyday edits and the eight-pair plan preserved.

### Prove named native restraint index order and add an ATL source control

- Verify all 2,288 C50 payloads, six qualifications, 120 observed calls and
  exact fresh/previous comparisons. All getter/setter checks and nine sorted
  transfers pass; preserve source-hand, DP marker and local-order proxy reviews.
- Add opt-in C51 `--source-constructor-index-basis-audit-only` on exact C50.
  Record native named dictionary keys and original returned arrays, capture
  selected producer/factory sources, and distinguish proved restraint order
  from observed local getter order. Preserve both target views and old gates;
  no extra GetRestraints calls, native reindexing or chemical repair.
- Add hash-pinned public ATL as a separate bridged-sugar/four-centre and
  existing NARestraints pairing/stacking compiler control. Native baseline
  scope stays three components; ATL native construction is NOT_RUN. No table/
  release, dependency, production recipe, eight-pair plan or adoption change.
- Keep six owned 30 s workers/256-call bounds, 64-row sequences and 256-entry
  restraint dictionaries. Native named-order evidence awaits Mac; fake-worker
  tests and actual saved-data replay remain distinct from native physics.
- All 40 new regressions, 250 focused and 2,800 full tests pass (two skips,
  276 subtests). Actual C50 deleted-build/relocated transport passes, preserving
  all old findings and compiling ATL independently; native index proof is pending.

### Observe local coordinate and chirality proxy mapping

- Verify all 2,190 C49 payloads, six native qualifications, 84 observed calls
  and three exact fresh/previous endpoint comparisons. Preserve sugar-hand
  warnings and DP native-marker continuity review; temporary shared local
  frames do not establish a completed molecular configuration or causal bug.
- Add opt-in C50 `--source-constructor-mapping-audit-only` on exact C49.
  Observe unchanged native local getters/setters and manager chirality proxies;
  replay named vector order, exact writeback, ordered source/target volume signs
  and post-optimizer index transfers. Keep original chemistry/metadata gates.
- Bound six owned 30 s workers, 256 calls each and 64-row captures. Native
  mapping evidence awaits Mac; explicit fake-worker tests and saved offline
  replay remain distinct. No dependency, installed edit, chemistry/coordinate
  repair, full generation, production recipe, NARestraints release or adoption.
- All 43 new regressions, 222 focused and 2,760 full tests pass (two skips,
  276 subtests), with actual-input deleted-build/relocated transport and
  preserved everyday edits. Native mapping evidence remains pending.

### Observe local native chiral construction boundaries

- Verify all 2,092 C48 payloads and replay three completed constructors. All
  backend/chemical-inventory gates pass; source-relative sugar-hand reviews
  remain. Independent all-basis checks add DP C4-prime and mixed-basis 5PC
  C4-prime evidence without an absolute CIP or final-configuration claim.
- Add opt-in C49 `--source-constructor-trace-audit-only` on exact C48. Compare
  separate fresh unobserved/observed native constructors. Selected-source
  process-local wrappers forward original calls once, capture nested boundaries,
  full parent/local atom evidence and native returns/errors, then restore class
  methods. Recompute trace integrity and all neighbor-basis orientations.
- Preserve original warnings/inputs and native targets/arguments. Report first
  observed boundaries without a causal-defect claim. Native randomness, repeat
  disagreement and uninstrumented optimizer kernels remain explicit. Returned
  C49 matches all fresh/previous endpoints; hand and DP marker reviews remain. Limit six owned 30 s workers and 256 observed calls each.
  No dependency, installed-file, production recipe, NAR release, chemistry,
  full-builder/dictionary, scaffold or adoption changes.

### Preserve the native chiral constructor backend prerequisite

- Verify all 2,036 returned C47 payloads and reproduce all three recorded
  constructor exceptions. Source graphs, charges, promotion and markers pass;
  the diagnostic omitted native CCTBX backend selection. Keep failed local
  coordinates and missing after-format metadata as evidence, without treating
  them as completed candidates or proof of reader-route mutation.
- Add explicit C48 `--source-constructor-backend-audit-only` on exact C47.
  Follow the selected installed reader's `SetCCTBX(True)` preparation, verify
  bound native methods/source/signatures, and require unchanged chemistry,
  coordinates and format before the original constructor. Preserve all stereo
  gates, legacy defaults, prior failures and 60 s owned-worker bounds. Restart
  original source bytes; exception snapshots now retain after-format too.
- This is a diagnostic setup correction. Returned Mac construction completes;
  source-relative handedness remains REVIEW;
  local fake-API tests and offline replay do not qualify native chemistry.
  No installed Phenix patch, dependency, full builder/dictionary generation,
  source-state choice, production recipe, NARestraints release or adoption.

### Audit the source-native chiral construction handoff

- Add opt-in Cedar 47 `--source-constructor-audit-only`, gated on the exact
  completed C46 return. Recompute saved pair proofs and strict arithmetic,
  preserving historical count and chemistry reviews without executing old code.
- Test source reader, explicit declared-charge transfer, native class promotion
  and original `Chiralise` for DP plus PDU/5PC controls. Record full raw/after
  inventories and exceptions; check graph, charge, declared markers and source-
  relative handedness. Pin six prior modules, capture seven installed sources,
  isolate process arguments and cap each owned worker at 60 s.
- Native local chiral-template optimization may occur internally. No whole-
  molecule optimizer, full builder/dictionary generation, absolute CIP result,
  source-state choice, scaffold change, NARestraints release or adoption.
  Native results await Mac; explicit fake-worker and saved-replay checks remain
  distinct from native chemistry. Existing recipe and runtime defaults stay fixed.
- All 73 new regressions, 305 focused and 2,638 full tests pass (two skips,
  276 subtests), with actual-input deleted-build/relocated transport, poisoned
  imports, aliased temporary roots and preserved everyday-checkout edits.

### Record returned cache proof and the planned eight-pair live challenge

- Verify all 1,983 Cedar 46 payloads, the published build/runner and unchanged
  prior capsule. Both installed Phenix 2.2.1-6174 controls complete; all six
  cache preflights and strict numerical cases pass. Independently recompute
  48 raw pair-transition proofs and 246 strict derivative directions. Changed
  pairs have exactly zero energy/force; old count failures remain preserved.
- Record the requested post-build K:X, D:T, Z:P, B:S, PDU:A, 5PC:G, 5CM:Q and
  F:A integration test, retaining Q=S6G, F=DF and reviewed B:S=IGU:IMC.
  Its complete annotated sequence/site map is not yet staged; the earlier
  six-pair recipe and runs stay unchanged. Preserve NARestraints authority,
  donor observations/Free-R, separate chemistry/geometry gates and the pinned
  single-block `&&` delivery style.
- Documentation/evidence/figure only: no runtime behavior, dependency,
  dictionary/model, recipe default, optimization, NAR release or adoption change.

### Prove native neighbour-cache changes before strict numerical retry

- Verify all 1,910 Cedar 45 payloads and the published runner. Both native jobs
  complete; all 246 derivative arithmetic directions, omitted-term deltas and
  unrelated-family/additivity checks pass. Preserve two 5PC count-only reviews
  (71→75 and 70→67), with exactly unchanged repeated energies/gradients.
- Add opt-in Cedar 46 --nonbonded-cache-audit-only. Record actual native pair
  lists, parameters and single/container contributions without a rebuilding
  lookup. Added/removed pairs require exactly zero residual/gradient; common
  parameters/contributions stay fixed. Failed proof blocks retry. After a
  proved settled cache, rerun the unchanged strict C45 criteria and additionally
  track pair identities/function parameters. Preserve all old failed gates.
- Capture installed cache source text; pin numerical APIs and all input/static
  signatures. Limit each control to 2,000 manager energy calls plus 5,000 pair
  kernels/180 s. Support explicit prolsq simple identity-symmetry pairs only.
  Native proof awaits Mac; fake APIs and saved replay remain distinct evidence.
- No dependency, production recipe/default, source dictionary/model, generator,
  optimizer, charge/stereo choice, installed modification, NAR release or
  adoption change. Scientific geometry and whole-scaffold qualification stay open.
- All 38 new regressions, 246 focused and 2,565 full tests pass (two skips,
  276 subtests). Actual C45 replay passes after build deletion/relocation,
  poisoned imports and aliased temp paths, preserving all count failures and
  recomputing 246 derivative directions. Native pair proof remains pending.

### Compare numerical effects of qualified linear-torsion candidates

- Verify all 1,847 Cedar 44 payloads and the clean published runner. Four installed
  Phenix 2.2.1-6174 interpretations complete. Both exact native comparisons and
  triple-target screens PASS: six definition rows/three active dihedrals omitted,
  with dihedral counts 28→25 and every unrelated field preserved.
- Add opt-in Cedar 45 --linear-torsion-impact-only. Reproduce candidate bytes and
  all prior gates, then rebuild both exact managers under pinned numerical APIs.
  Compare full/family energies and gradients at identical saved coordinates;
  full/dihedral deltas must equal the saved omitted-torsion sum. Check unrelated
  families, additivity, repeats before/after and candidate full/dihedral finite
  differences. Preserve signatures/hashes and bound each control to 2,000 energy
  evaluations/180 s. Gradient norms are descriptive, not required to decrease.
- No dependency, production recipe/default, generator, optimizer, state choice,
  model/scaffold edit, installed modification, NAR release or adoption change.
  Native numerical impact awaits Mac; Linux uses an independent quadratic oracle,
  explicit fake APIs and actual saved-capsule replay. Chemical-state and 5PC
  angle/plane findings remain open.
- All 30 new regressions, 208 focused and 2,527 full tests pass (two skips,
  276 subtests). Actual C44 replay passes after build deletion/relocation,
  poisoned imports and aliased temp paths; candidate bytes, exact omissions
  and all earlier gates replay. Native numerical impact remains pending.

### Test separate candidates for graph-undefined linear torsions

- Verify all 1,794 Cedar 43 payloads and the clean published build. Both installed
  Phenix 2.2.1-6174 controls pass sampled derivatives; all 234 real-coordinate
  directions recompute offline. Near-collinear force growth and undefined exact
  controls retain REVIEW; correct derivatives do not establish conditioning.
- Add opt-in Cedar 44 --linear-torsion-candidate-only: select complete torsion
  rows from explicit triple graphs and unique declared 180° targets, without
  coordinate thresholds or component/atom-name lists. Prepare separate CIFs
  omitting six rows each and require exact preservation of every other parsed
  value. Fresh original/candidate native inventories may differ only in the six
  definition rows and three active heavy proxies/counts; triple targets and all
  unrelated terms stay intact. Each interpretation is bounded to 60 s.
- No new dependency, production repair recipe/default, model optimization,
  charge/stereo choice, installed Phenix change, scaffold edit, NAR release or
  adoption. Native candidate checks await Mac. Saved-capsule and synthetic
  inventory tests are explicitly separate from new installed execution.
- All 54 additional regressions, 178 focused and 2,497 full tests pass (two
  skips, 276 subtests). Actual C43 replay passes after build deletion/relocation
  with poisoned imports and an aliased temp path. Both separate candidates
  preserve parsed values and triple targets; native exact omission awaits Mac.

### Audit fixed native torsions around declared triple bonds

- Verify all 1,747 Cedar 42 payloads and the clean published runner. Both isolated
  ReadySet controls and native interpretations complete; PDU/5PC generated and
  active triple-target screens pass. Six dictionary/three active heavy-atom
  linear-axis torsions each, phosphate charge/H changes, source-relative stereo
  rejection and 5PC's angle/plane review remain explicit.
- Add Cedar 43's exact completed-return gate and --torsion-conditioning-audit-only.
  Rebuild captured managers and pin numerical sources before single/container
  kernels, six-step central differences, geometry/repeat/reversal checks and
  nonchemical collinear controls. Preserve signatures and all original inputs;
  cap each component at 3,000 paired evaluations / 180 s.
- No new dependency, generation, ReadySet run, optimizer, restraint removal,
  coordinate-model output, chemical-state selection, NARestraints recipe/table/
  release, production-default or adoption change. Installed Phenix 2.2.1-6174
  numerical results await Mac; Linux checks use explicit fake APIs and replay.
  All 32 new regressions, 124 focused and 2,443 full tests pass (two skips,
  276 subtests). Actual C42 replay passes after build deletion/relocation,
  poisoned imports and aliased temp paths; generated/native screens and all
  earlier failures remain preserved.

### Isolate ReadySet API arguments from nested eLBOW parsing

- Verify all 1,624 Cedar 41 payloads. Both receipt workers finish, but native
  ReadySet raises SystemExit 2 before numerical generation because the wrapper
  leaked PHIL options into eLBOW's process parser. Both surviving CIFs are
  unchanged public-source copies; native triple checks did not run.
- Cedar 42 passes ReadySet arguments only through its API, matching the captured
  native entrypoint. Original builder kwargs and chemistry remain unchanged.
  Record process argv and distinguish worker/native outcomes, source copies,
  partial files and completed output. Add exact failed-return and source-model/
  triple-screen replay, retaining all earlier review evidence.
- No dependency, NARestraints table/release, production default, scaffold,
  refinement or adoption change. Native retry under Phenix 2.2.1-6174 awaits Mac;
  Linux validation uses explicit fake APIs and saved-capsule replay. All 18 new
  regressions, 92 focused and 2,411 full tests pass (two skips, 276 subtests).
  Actual C41 replay passes after build deletion/relocation with poisoned imports
  and aliased temp paths; native retry remains pending.

### Observe isolated ReadySet generation and reconcile equivalent policy records

- Verify all 1,529 Cedar 40 payloads and the clean published runner. Both
  native accessors select CACTVS canonical SMILES; 24 static sources are
  captured. One source branch discards SMILES before CCD-component generation;
  the executed path remains unverified until the new native controls return.
- Add Cedar 41's exact gate and isolated heavy-atom ReadySet API generation,
  with original builder/template call observers, 180 s deadlines, explicit
  failures/fallbacks and independent candidate/native triple-term checks.
  Native internal geometry operations remain uninstrumented. No scaffold,
  refinement, production default, dependency or adoption changes.
- Fix the component auditor's false 5PC review: accept duplicate records only
  when all operational roles/context agree, retain raw aliases, exclude explicit
  modification-description columns, and prefer available canonical partners
  among registered recipes for synthetic compiler checks. Conflicting/missing
  mappings remain blocked. 5PC was already in the C sheet; NARestraints code,
  workbook and recipes remain unchanged, with no new release required.
- All 31 new tests, 74 focused and 2,393 full tests pass, with two skips and
  276 subtests. Actual C40 replay passes after build removal/relocation,
  poisoned imports and aliased temp paths; native generation awaits Mac.

### Bound ReadySet source and installed descriptor-selection evidence

- Verify all 1,486 Cedar 39 payloads and the clean published runner. Installed
  PDU/5PC CCD declarations, descriptor text and raw reader inventories pass;
  all four direct/wrapped numerical monomer lookups remain missing. DG/DC
  canonical controls resolve. No executed ReadySet route is established.
- Add the exact C39 gate and independent installed/public source and raw-reader
  replay, preserving every earlier missing-resource and torsion review.
- Add Cedar 40's literal dispatcher-target/import text capture and <=30 s pinned
  native CCD filename/SMILES selection worker. Dynamic/budget coverage limits
  are explicit; descriptor membership is separate from mapped graphs and
  numerical restraints. ReadySet modules and captured code never execute.
- Keep dependencies, chemistry, targets, coordinates, NARestraints policy and
  production defaults fixed. No ReadySet execution, generation, optimization,
  refinement or adoption is requested. All 33 new regressions, 85 focused and
  2,362 full tests pass, with two skips and 276 subtests. Actual C39 replay
  passes after build deletion/relocation, poisoned imports and aliased temp paths.
  Native selection results await Mac.

### Separate installed CCD chemistry from monomer geometry resources

- Verify all 1,446 Cedar 38 payloads. Both default monomer lookups are missing;
  their native cases stop on unknown energy types. The supplied PDU candidate
  loads with active triple/linear terms and six torsion reviews at fixed source
  seeds. No generated-coordinate repair or ReadySet behavior is established.
- Add Cedar 39's exact return gate and independent replay of source-seed models,
  offline screens and active native terms, preserving failed lookups. Float-only
  replay tolerance handles platform math rounding; state/identities/counts/hash
  and byte checks remain strict.
- Add exact anchored installed CCD snapshots, chemical/SMILES-text comparisons,
  fresh direct/wrapped and canonical monomer controls, static route-helper and
  dispatcher capture, and simple CCD reader checks. Descriptor equality is not
  mapped-graph proof. No constructor, generator, optimizer, ReadySet execution,
  new dependency, production/default policy change, model edit or adoption.
  All 34 new regressions, 68 focused and 2,329 full tests pass, with two skips
  and 276 subtests. Actual C38 replay passes after deleted/relocated builds,
  poisoned imports and aliased temp roots. Installed source results await Mac.

### Declared triple-bond screening and isolated installed-library controls

- Verify all 1,387 Cedar 37 payloads. DP now preserves declared bond orders;
  its separate explicit charge control passes while raw omitted charges remain
  recorded. PDU requires no assignment. No generation or optimization ran.
- Add a generic declared-triple-edge audit of target lengths, linear angles,
  positive ESDs/weights, exact native membership, measured bending and torsions
  through linear axes. Review thresholds never generate replacement targets.
- Add Cedar 38's exact installed monomer lookup/source capture and comparison
  with explicit installed-CIF replay and the saved PDU candidate, at identical
  fixed isolated seed coordinates. Empty explicit dictionaries require a new
  explicit installed-library-only opt-in; existing callers retain their guard.
- Match padded native PDB residue names during component selection, preserving
  literal labels. The same triple/proxy regressions exercise two-character IDs.
- Add the unchanged public 5PC CCD as an independent C7/C8 control. Preserve
  duplicate NARestraints records without selecting roles. Native SS inference
  is disabled; production defaults, dependencies and NARestraints policy stay
  fixed. No ReadySet, minimization, refinement or adoption is requested.
  All 95 new regressions, 159 focused and 2,295 full tests pass, with two skips
  and 276 subtests. Actual C37 replay passes after removed/relocated clean builds,
  with aliased temp paths, poisoned imports and the everyday edit preserved.
  Installed triple-bond qualification awaits the Mac return.

### Declared monomer order tokens and isolated formal-charge control

- Verify all 1,355 Cedar 36 payloads. Both installed readers complete; PDU
  passes raw inventory checks. DP retains route/atoms/coordinates/signed markers
  while five double orders become single and two declared -1 charges become zero.
- Translate declared bond-order aliases to the monomer reader's case-sensitive
  lowercase vocabulary in a separate consumer input. Preserve original source,
  graph, signed declarations and chemical order; leave CCD control bytes fixed.
- Add Cedar 37's explicit source-charge population control on a temporary native
  component. Require exact graph/coordinate preconditions and pinned charge-API
  source proofs; retain raw reader results, block conflicts and independently
  check post-population charges/total and unchanged recorded graph/stereo fields.
  No production default, dependency, generator, optimizer or adoption changes.
  All 48 new regressions, 180 focused and 2,200 full tests pass, with two skips
  and 276 subtests. Actual-capsule replay also passes after deleted/relocated
  builds, through an aliased temp root with poisoned ambient imports. Installed
  token/charge-control acceptance awaits the Mac return.

### Portable temporary graph checks and preserved failed preflight

- Verify all 1,327 Cedar 35 payloads. The audit stops before native parsing;
  source graphs, the PDU control and prior mechanics/rotation evidence survive.
- Resolve only the freshly created graph-check temporary directory, supporting
  aliased system temp roots while retaining strict caller-output symlink and
  overwrite checks. Both source dialects keep identical consumer bytes.
- Add Cedar 36's exact failed-capsule gate and parser retry. Preserve the full
  failed attempt and replay nested source/stereo evidence; no new chemistry,
  generation request, dependency or production-default change is introduced.
  All 16 new regressions, 132 focused and 2,152 full tests pass, with two skips
  and 276 subtests. Deleted-build, relocated-runner transport also passes with
  an aliased temp root and poisoned ambient imports. Native acceptance remains
  pending the Mac return.

### Preserved source reader dialect and accurate constructor scope

- Verify all 1,320 Cedar 34 payloads: DP's 35 unknown native markers reproduce
  the chirality assertion; PDU's known-marker constructor passes. Correct the
  scope record: that constructor internally minimizes local chiral templates.
  Historical NOT_RUN flags did not measure those operations; no whole-molecule
  dictionary trial or saved-model change occurred.
- Add an explicit source-dialect adapter preserving original comp_list monomer
  routing, signed declarations and exact coordinate aliases in a separate
  target-free input. Keep CCD controls unchanged; infer no N/R/S atom labels.
- Add Cedar 35 bounded installed parser/dispatch/readback controls and two exact
  parser snapshots, without a chiral-constructor or generation request. Keep
  raw disagreements, unqualified charge semantics and signed stereo visible.
  All 41 new regressions, 310 focused and 2,136 full tests pass, with two skips
  and 276 subtests. Deleted-source/poisoned-import transport and documentation
  checks pass; exact commands are recorded in the existing native ledger. Production defaults and dependencies stay unchanged;
  installed acceptance awaits the returned Mac evidence.

### Read-only source and native-reader stereochemistry evidence

- Verify all 1,288 Cedar 33 payloads and replay prior mechanics/rotation evidence.
  Both readers pass; DP stops before optimization in chirality handling. PDU
  writes a nonconverged candidate with omitted R/S labels and preserved graph,
  formal charges and source-relative signed sugar hands. Preserve both phases.
- Add an explicit Cedar 34 stereo action: replay saved chemical/numerical
  comparisons, compare labels and signed coordinate volumes, and retain the
  printed energy trajectory without inferring an optimum or convergence.
- Add bounded installation-bound reader/chiral-constructor controls and exact
  molecule/topology/chirality source snapshots. Preserve unknown declarations;
  no false nonchiral labels, independent CIP validation, whole-molecule trial, dictionary
  generation, captured-code execution, pickle loading or adoption is requested.
  This isolated reader constructor is not a full builder replay.
- Add 55 generic stereo, chemical-integrity, capsule and fake-native isolation
  regressions. All 269 focused and 2,095 full tests pass, with two skips and
  276 subtests; deleted-source/poisoned-import transport and documentation
  checks pass. Exact commands are recorded in the existing native ledger. No new dependency or production-default change;
  returned installed controls are recorded above with their corrected scope.

### Reader-dialect projection and explicit bounded eLBOW trial

- Verify all 1,229 Cedar 32 payloads and four installed source snapshots: PDU
  passes read-only input; DP needs a legacy-restraint/CCD format projection.
- Add a separate checked consumer adapter for declared charge, bond-order and
  aromatic/stereo aliases. Preserve unknown atom metadata, original fields and
  signed chiral volumes. Refuse conflicts and unsupported order localization.
  PDU consumer bytes remain unchanged; no chemistry or targets are inferred.
- Add opt-in, help-checked single-block step control, with actual installed
  options-parser proof of one block/requested steps before generation. Recheck
  installed/captured sources and unchanged default tolerance; avoid the captured
  failing macro-restart condition without patching Phenix or loading pickles.
- Preserve nonconvergence evidence independently of exit status/file creation,
  and retain original source/candidate/charge/numerical gates. All 39 new
  regressions, 214 focused and 2,040 full tests pass, with two skips and 276
  subtests; actual-input deleted-source transport passes. Returned native attempts
  retain DP preparation and PDU nonconvergence review. Production
  defaults, NARestraints policy, dependencies and adoption gates are unchanged.

### Installed eLBOW input contract and alias metadata

- Verify all 1,209 Cedar 31 payloads and distinguish DP's missing alias-field
  parser failure from PDU's optimizer/restart crash after nonconvergence.
  Neither attempt produces a dictionary or chemical rejection verdict.
- Supply exact primary atom IDs for an absent graph-source alt_atom_id column,
  preserving existing aliases and all chemical declarations. Record the added
  naming metadata; the rule has no component-code allowlist.
- Add an explicit --native-contract-only action: capture four anchored installed
  eLBOW source files and run bounded, help-verified read-only input checks.
  Preserve all prior evidence, reject changed/escaped source files and retain
  both failure phases. Captured code and serialized molecule objects are not
  executed; no optimizer setting, installed source or scientific gate is changed.
- All 29 new regressions, 175 focused and 2,001 full tests pass, with two skips
  and 276 subtests. Actual-input deleted-source/poisoned-import transport passes.
  Installed source capture/read-only checks await
  the user Mac. Numerical generation and native/scientific qualification remain
  open; production defaults, dependencies and NARestraints policy are unchanged.

### Canonical graph-source tags and explicit PDU control

- Verify Cedar 30's 1,185 payloads: installed eLBOW fails in the input parser
  before producing a dictionary. Preserve its complete failed attempt and
  distinguish absent numerical assessment from a zero-review count.
- Emit canonical mixed-case CCD Cartn coordinate tags for both source-coordinate
  families. The corrected DP export has exactly equal parsed fields/values;
  no chemical state or target is changed.
- Add explicit hash-pinned public PDU control bundling and source/NARestraints
  recipe-compiler tests, including full propynyl triple-bond preservation,
  source H/charge/stereo, mapped AT contacts and both stacking orders.
  The fixture is separate from the production curated library and old local
  18-component ZIP. No residue is inserted into the frozen scaffold.
- All 23 new regressions, 146 focused and 1,972 full tests pass, with two skips
  and 276 subtests. Actual-input deleted-source/poisoned-import transport passes.
- Cedar 31 retries DP and separately generates PDU using existing isolated
  generation/state/numerical gates. Installed generation remains pending;
  no native dictionary replacement, policy guessing, refinement or adoption.

### Source-graph numerical candidates and branch artifact storage

- Verify Cedar 29: all 1,173 payloads, 17 mechanics prerequisites and 96 sampled
  rotation directions pass. Each independent coarse grid favors the starting
  angle; nonzero slopes and the DP angle/plane conflict retain REVIEW.
- Add explicit Cedar 30 graph-only numerical recovery. Preserve exact declared
  chemistry, distinguish source-coordinate seed origin, remove old numerical
  targets/types from generator inputs and reuse isolated eLBOW guards. Compare
  candidates against the original source too; require complete formal-charge
  preservation. No model optimization or native dictionary replacement occurs.
- Put generated live-test runners in ignored `branch-artifacts/<branch>/runners/`.
  The optional builder checkout argument establishes the local ignore rule in
  older frozen checkouts without tracked edits. Record Cedar merge-time
  inventory/hash/archive cleanup; no laptop files have been moved or deleted.
- All 47 new regressions, 123 focused and 1,949 full tests pass, with two skips
  and 276 subtests. Actual-input transport passes after deleting both clean
  source copies, with poisoned ambient imports.
- Existing production defaults, dependencies and NARestraints intent remain
  fixed. Installed candidate generation/native qualification are pending;
  no modifier composition, ReadySet retry, refinement or adoption.

### Fixed-policy base-orientation diagnostic

- Add Cedar 29 from the verified Cedar 28 return. Select connected base groups
  from nominal geometry outliers through graph/context rules and retain all
  unsupported or unprobed sites. Temporary proper rotations preserve the
  scaffold and internal base geometry; no coordinate model is written.
- Require unchanged native inventory, qualified correction/source identities,
  complete corrected initial and endpoint-family snapshots before scanning.
  Nine angular samples at both precisions retain category contributions,
  four-step rotational derivatives, repeat/additivity/periodic controls and
  exact selected scalar/angle/plane source context. Cap total energy calls at
  3,000 and supported groups at six; keep all review outcomes.
- All 40 new regressions, 88 focused tests and 1,902 full tests pass, with two
  skips and 276 passing subtests. Actual-input offline inspection and synthetic
  deleted-build transport pass. Installed native orientation execution is
  pending. Existing defaults, dependencies and NARestraints policy remain
  fixed; no optimization, target tuning, refinement or adoption.

### Saved full-precision geometry continuation

- Add an explicit opt-in continuation for a completed corrected trial whose
  stopping remains limited and whose endpoint derivatives/native mechanics
  are qualified. Recompute prior raw derivative evidence and match native
  sources/static definitions, the saved target and the entire corrected
  gradient before optimization. Changed, rounded or reordered seeds refuse.
- Add Cedar 28 from the verified 980-payload Cedar 27 return. Continue saved
  coordinates with fresh L-BFGS history for at most 1,000 further iterations;
  retain prior/new stopping and cumulative optimizer counts independently.
- Repeat fresh endpoint derivative and all 17 native PDB mechanics checks;
  preserve NARestraints pairing/stacking policy, original energy/targets and
  exact source identities. Source-bundled offline and deleted-build inspection
  pass. The returned continuation verifies all 1,104 payloads, all 17 native
  mechanics checks and 336 sampled endpoint directions. Its target falls
  another 3.64%; stopping remains NOT_CONVERGED_LIMIT after 2,000 cumulative
  iterations. The same three distance/ten angle outliers persist; review
  exact remaining terms/sources before selecting another trial.
- Add 36 generic proof/seed/worker/capsule/transport regressions; 241 focused
  tests and all 1,862 full tests pass, with two skips and 276 subtests.
  Existing corrected/uncorrected defaults, production behavior and
  dependencies are unchanged. No target tuning, refinement or adoption.

### Bounded geometry trial with qualified native gradients

- Verify the 857-payload Cedar 26 return: all 504 sampled full/category and
  1,080 corrected per-plane directions pass, with unchanged native energies,
  both plane orders and three rigid-rotation controls. Retain all original
  native-kernel failures and historical Cedar 22 stopping evidence.
- Add Cedar 27 as an explicit bounded trial from the original initial
  coordinates under the exact qualified correction and fixed NARestraints
  policy. Recompute raw derivative evidence and match native source identities,
  static constraints and the entire corrected initial vector before optimization.
- Keep actual stopping, fresh endpoint derivative audits and 17-check native
  PDB mechanics as independent outcomes. Limits, errors and bad derivatives
  remain visible regardless of energy reduction. No native installation edits,
  target changes, policy guessing, refinement or adoption.
- All 1,826 tests pass, with two skips and 276 passing subtests, including 38
  new proof/source/worker/capsule regressions. Actual-input offline inspection
  and deleted-build source transport pass. The returned installed trial
  verifies all 980 payloads, 17 native mechanics checks and 336 sampled
  endpoint directions. Its target falls 28.72% with all accepted steps
  descending; stopping remains NOT_CONVERGED_LIMIT after 1,000 iterations.
  A bounded full-precision continuation is the next proposed test. No new
  dependencies, migration or production-default change.

### Both native first-plane roles for fixed gradients

- Verify the 794-payload Cedar 25 return and all 732 preserved prior payloads.
  Both endpoints pass every sampled derivative; initial coordinates retain six
  failures. An independent normal-orientation sign model reproduces the stored
  initial gradient and explains the remaining discrepancies without target edits.
- Add an explicit evaluator policy using each native first-plane derivative
  in original/swapped orders. Preserve manager membership, all copied parameters
  and native energies; retain the accumulation-only policy as the default.
- Add Cedar 26 with fresh per-plane and full-objective checks at all three
  coordinate cases. Exercise both orders and rigidly rotated equal/unequal
  tilted controls, preserving original kernel failures and numerical tolerances.
  All 1,788 tests pass, with two skips and 276 passing subtests, including 30
  new regressions and actual-input offline/deleted-build inspection. The
  returned installed audit passes every corrected sampled derivative while
  retaining original kernel failures. No optimization, production-default
  change, installed native edit, new dependency or adoption in Cedar 26.

### Explicit native plane-gradient accumulation correction

- Add an opt-in NASolve evaluator that retains native energies and replaces
  only the accumulated parallelity gradient with complete original i/j
  contributions. Preserve targets, weights, origin IDs and NARestraints policy;
  support shared atoms and already-correct native accumulation. Refuse
  symmetry-bearing planes and audit special positions explicitly.
- Add Cedar 25 from the verified 732-payload Cedar 24 return. Freshly check
  four-step derivatives at initial and both saved coordinate cases under the
  full objective and seven category controls, after exact raw-snapshot,
  source/static-constraint and 17-check mechanics prerequisites.
- All 1,758 tests pass, with two skips and 276 passing subtests. The 36 new
  regressions include independent analytic oracles, deliberately bad individual
  derivatives, source drift and deleted-build transport. Actual-input offline
  inspection passes. Returned installed execution passes both endpoints and
  retains six initial-coordinate directions; the next orientation correction
  audit is supplied by Cedar 26 before any new geometry trial. No
  production-default change, optimization, installed native file edit, new
  dependency, migration or automatic adoption.

### Installed plane-gradient accumulation diagnostic

- Add Cedar 24 from the exact verified 670-payload Cedar 23 return. Preserve
  earlier evidence and replay all 17 mechanics checks before native work.
- Compare complete single-restraint gradients with singleton/full-container
  accumulation and the fixed manager at both saved coordinate precisions.
  Repeat every plane in both orders and add tilted equal/unequal size controls;
  retain four numerical steps, repeated arrays and all disagreement.
- Record available installed C++ source bytes and pinned binary/API identities.
  No optimization, native patch, policy/target change or candidate adoption.
  All 1,722 tests pass; actual-input offline inspection and synthetic
  deleted-build transport pass. The returned 732-payload capsule completes
  native execution and reproduces omitted second-plane gradients in every
  captured/toy order. All 714 sampled individual-restraint directions agree.
  The installed loop-bound model exactly reproduces accumulation, and saved-data
  recombination explains every prior sampled discrepancy. The subsequent
  correction and fresh derivative audit are supplied by Cedar 25; no new
  dependencies or migration.

### Saved native gradient audit

- Add a separate Cedar 23 diagnostic from the verified Cedar 22 capsule.
  Rebuild and exactly match its initial manager, policy and numerical sources,
  then evaluate saved full-precision and rounded endpoints without optimization.
- Compare native directional gradients to four central-difference step sizes
  under the full objective and seven isolated category controls. Record repeat
  evaluations, target/gradient additivity, descent profiles and neighbour counts;
  retain every discrepancy without changing native mechanics gates.
- Reuse CIF Doctor's dictionary assessment and report all declared intersite
  distance groups. Select coordinate probes from ranked outlier endpoints,
  with no residue-code/site allowlist. Add source-bundled Git delivery and
  generic biased-gradient, drift, provenance, budget and deleted-build checks.
  All 1,691 tests pass. The returned 670-payload audit verifies 2,734 native
  evaluations and stable parallelity-gradient disagreement at both precisions;
  the other six families pass all sampled directions. Independent plane
  calculations and the public CCTBX accumulation-loop bounds reproduce the
  saved evidence, strongly indicating omitted second-plane gradient terms.
  Installed per-proxy/source confirmation remains open. No target edits,
  optimization, model writes or adoption.

### Bounded geometry trial under verified NARestraints policy

- Add Cedar 22 from the exact verified Cedar 21 endpoint, retaining all 19
  dictionaries and 13 compiled PHIL inputs. Replay both membership prerequisites
  offline; do not guess or compile relationships again on moved coordinates.
- Extend the existing fixed-definition engine with opt-in policy inventory
  matching. Require unchanged native controls, origin registry and APIs before
  optimization and after exact-identity PDB serialization, alongside every
  existing identity/definition/request/static-proxy check.
- Record one bounded trial's stopping, native gradients, full-precision and
  PDB-rounded objectives, displacement and separate readback evidence. Limits
  and warnings retain their actual classification; scientific approval remains
  REVIEW. All 1,669 tests and actual-input offline replay pass. The returned
  609-payload capsule verifies 17/17 native readback checks and a 24.26% objective
  decrease, while retaining NOT_CONVERGED_ERROR after a line-search stall.
  CGY–DX pairing and local angles remain strained. No new dependencies,
  diffraction/refinement or production integration.

### Explicit NARestraints pairing/stacking membership diagnostic

- Compile frozen generic pair/stack declarations with NARestraints recipes and
  mapped base planes; preserve existing explicit edits, component modifiers and
  source bytes. Reject ambiguous/unsupported intent or duplicate selections.
- Represent every requested generic stack explicitly before disabling competing
  secondary-structure construction in the separate bundle. Add opt-in native
  control/origin/source readback and exact membership/unaffected-proxy checks.
- Add a source-bundled Cedar 21 shuttle applying one policy to preserved initial
  and endpoint coordinates. Actual-input offline compilation and synthetic
  deleted-build transport pass. The returned 491-payload capsule verifies both
  native interpretations, each with 14/14 exact membership checks. All prior
  inputs and captured static proxies survive; geometry qualification stays open.
  No model edit, minimization, objective ranking, production change or adoption.


### Pairing and stacking authority for the next diagnostic

- Record NARestraints' existing permissive pair guesser, antiparallel-run rescue
  and recipe builder as inputs to the pending membership policy. Distinguish
  guessed pairs, reviewed/frame selections and native-generated proxies; retain
  score, warning and overlap evidence before freezing a trial. This is a
  source-verified documentation clarification, with no runtime or gate change.
- Record the accepted precedence: NARestraints pairing selections and recipe
  targets supersede automatic Phenix secondary-structure guesses. The pending
  explicit membership compiler must prevent competing inferred terms and
  distance-based loss of intended contacts; native enforcement remains planned.
- Apply the same authority to NARestraints' general stacking/plane mapping.
  Preserve its explicitly selected canonical native stacks and modified-base
  parallelities when suppressing competing inference; retain unknown-mapping
  warnings and verify actual coverage separately from base-pair plane terms.
  Eight existing upstream stacking/role tests pass; no runtime change.

### Cedar 20 native reread and conditional-restraint attribution

- Verify all 367 returned payloads and byte-exact serialization. Preserve the
  original 11 PASS/three REVIEW result: five new native hydrogen bonds and ten
  angles accompany unchanged input bytes, identities and component definitions.
- Add explicit-origin/cutoff read-only attribution. Require complete original
  proxy preservation, unambiguous cutoff crossings and two covalent-stem-linked
  endpoint angles per added bond; other changes remain unexplained. Explanations
  never pass or alter the original exact native comparison.
- Compare actual reread coordinates to the saved fixed-manager rounded vector,
  reporting PDB precision/float roundoff and preserving historical energy basis.
  Record the fixed-versus-fresh objective distinction and pending membership/
  convergence policy. All 1,628 full tests and actual-return replay pass. No new
  native run, optimization, target/dependency/production change or adoption.

### Native/PDB identity mapping and saved geometry continuation

- Verify Cedar 19's 310 payloads and completed fixed-manager optimization.
  Preserve its 500-iteration limit/false convergence criterion and stored final
  endpoints; record that serialization stopped before candidate/native postcheck.
- Replace positional PDB/native pairing with a checked one-to-one supported
  atom identity map. Preserve record order, headers and metadata; reject
  ambiguous/missing/changed correspondence. Actual saved-coordinate replay
  recovers all 877 atoms, including 157 reordered records.
- Add explicit Cedar 20 continuation from the exact completed capsule, without
  rerunning optimization. Verify hashes, inputs and manager evidence, then keep
  the unchanged native postcheck. Add generic order/identity, capsule, reuse and
  deleted-build regressions; the complete 1,612-test suite passes. Native
  postcheck/scientific approval stay pending.
  No new dependencies, target changes, production integration or adoption.

### Cedar 18 return and fixed-definition geometry trial

- Verify all 252 returned payloads, source-preserving DF generation, 68 passing
  dictionary checks/one unavailable charge readback and 14 fragment checks.
  Replay linked outputs and the nine-atom candidate byte for byte. Retain
  unresolved raw geometry and pairing evidence, source/charge reviews and REVIEW.
- Add an explicit one-pass native geometry-only trial after exact captured-manager
  matching. Hold definitions/flags fixed; record native terms/gradients, actual
  stopping/limit/error evidence and optimizer provenance. Preserve full precision
  separately from a new PDB's rounding, displacement and native proxy postcheck.
- Add the Cedar 19 pinned Git shuttle and generic synthetic/worker/transport
  regressions; the initial 1,598-test suite passes. Returned optimization and
  serialization continuation are recorded above.
  Production PostMR,
  qualification gates and existing schemas are unchanged; no target retuning,
  ReadySet retry, diffraction/refinement or adoption and no new dependencies.

### Cedar 17 return and explicit effective/source recovery

- Verify all 129 returned payloads and 14 native mechanics checks; reproduce
  the fragment candidate byte for byte. Preserve unchanged definitions,
  detailed proxies and source/charge reviews. Record remaining/worsened pair
  contacts separately from improved intrasite geometry; retain REVIEW.
- Select recovery by unsupported effective graphs and exact recorded original
  source hashes/content, with shared-context and modifier-composition guards.
  Reuse source-preserving whole-component generation and linked/native
  projection checks at fixed coordinates before a separate fragment trial.
  DF's frozen source has single sugar bonds; the aromatic declarations belong
  to the effective dictionary. No target is inferred from residual strain.
- Add the Cedar 18 shuttle, strict continuation/phase-order regressions and
  source-isolated actual-input planning. The 1,568-test suite passes. Native
  generation/interpretation is pending. Production PostMR and existing schemas/
  gates are unchanged; model minimization, ReadySet retry, refinement and
  adoption do not run, and no private scientific payload enters Git.

### Cedar 16 return and separate fragment-restoration candidate

- Verify all 74 returned payloads and replay the construction report. Record
  55 raw→restored crossings and a byte-exact legacy restoration replay from
  frozen inputs, reproducing the damaging coordinate-copy operation for those
  captured transitions. Preserve the original receipt and all earlier issues.
- Add an explicit DNA graph rule that transports a complete raw base through
  the preserved sugar frame. Keep backbone/unselected coordinates, atom
  identities and metadata; refuse unsupported graphs, attachments and frames.
  DF's aromatic sugar remains unchanged and under review. Eight supported
  contexts/84 base atoms form a separate candidate; descriptive bond/angle
  outliers decrease 50/107→34/72 without target changes or geometry approval.
- Add the Cedar 17 source-bundled runner and native identity/definition/full
  proxy comparison against the unchanged captured bundle. Preserve prior
  source/charge reviews and retain REVIEW. Generic regressions, the complete
  1,543-test suite and actual-input deleted-build transport pass; installed
  interpretation remains pending. Existing production PostMR and schemas/gates
  are unchanged; new schema-1 diagnostics add no dependencies or private data.

### Original construction provenance and Cedar 16 ferry

- Add an explicit read-only stage audit bound to the reviewed original model.
  Snapshot exact run artifacts and AST-declared Coot references, with anchored
  relocation, source/frozen hash checks and visible missing evidence. Never
  execute the saved script or collect outside-run paths.
- Compare captured intrasite bond/angle findings across exact PDB atom,
  component and element identities. Record observed threshold crossings only
  across adjacent comparable stages; retain the distinction between same-name
  parent coordinate matches, semantic correspondence and causal proof.
- Add the source-bundled Cedar 16 runner, regressions and partial-witness
  relocation validation. Full original Mac stage collection remains pending.
  No production PostMR, target, coordinate, native-tool, dependency or adoption
  change; new schema-1 diagnostic formats are separate from existing receipts.

### Cedar 15 return and coordinate provenance review

- Verify all 51 returned payloads and 47 unchanged frozen native members.
  Replay the captured geometry report, matching identities, targets, weights,
  statuses and counts with only computed-scalar platform roundoff at most
  7.11e-14. Confirm 50 bond/107 angle nominal deviations at least five and
  zero recorded chirality sign conflicts; aggregate REVIEW remains.
- Compare large intrasite deviations with declared dictionary coordinates and
  trace all 858 common atom identities unchanged from Cedar 05. Record earlier
  coordinate distortion and the next bounded construction/atom-correspondence
  audit. Root cause remains unestablished; no target, runtime, schema, coordinate,
  qualification-gate, optimization or adoption change. Native payloads stay
  outside Git.

### Captured Cartesian geometry review and Cedar 15 ferry

- Add a read-only diagnostic for Cartesian simple-bond distances, angles and
  ordered chirality volumes from a verified native inventory. Validate atom
  identities, indices, coordinate correspondence and detail counts; retain
  missing/zero-weight, degenerate, symmetry and deferred-category limitations.
  Nominal weighted deviations are descriptive rankings, not native residuals
  or scientific acceptance gates.
- Add the source-bundled Cedar 15 runner for the exact verified Cedar 14 ZIP,
  preserving all inputs and earlier qualification/source reviews. Write a fresh
  JSON report, short summary and review capsule. No new native execution,
  coordinate changes, target retuning, optimization, refinement or adoption;
  existing production paths and schemas remain unchanged. No new dependencies.
- Validate synthetic geometry/transport regressions, the full suite and actual
  captured-input relocation after deletion of both source-build fixtures.

### Cedar 14 native return and generality scope

- Verify all 141 returned payloads and completed baseline/candidate interpretation
  under Phenix 2.2.1-6174. Offline replay reproduces 138 PASS and nine unsupported
  formal-charge readbacks. All four outgoing-H findings clear; projected
  definitions, exact modifier IDs, captured-baseline replay and retained
  definitions/proxies pass. Aggregate REVIEW and source/geometry limits remain.
- Record the graph/context rule's existing synthetic `ZZZ`, misleading H-name,
  deuterium and true-end regression coverage. Distinguish the supported linkage
  motif from the hash-bound Cedar probe and source-specific reviewed corrections.
  Documentation/evidence only; no runtime, schema, gate, coordinate or adoption
  change. Private native payloads remain outside Git.

### Outgoing probe Phenix default and Cedar 14 retry

- Restore the versioned user-home Phenix default used by Cedar 12 when
  `--phenix-root` is omitted. Cedar 13 passed `None` to the explicit-installation
  loader after successful preparation, stopping before native execution.
  Explicit relocated installations and all captured-source hash checks remain
  supported; no scientific candidate, target, schema or gate changes.
- Add native-CLI regressions through the real installation loader and
  executable/version discovery, using explicit shell fixtures for external
  programs. Cover both the omitted option and an explicit path containing spaces.
- Verify all 58 returned Cedar 13 payloads, 35 unchanged frozen members and
  24 passing source/native projection checks. Deliver the corrected runner as
  Cedar 14 while preserving Cedar 13 and its capsule; installed qualification
  remains pending.

### Explicit outgoing-oxygen bundle validation

- Add a diagnostic preparation layer for graph-identified O3′ hydroxyl H/D at
  explicitly declared outgoing DNA links. Require all captured source/native
  rows to agree first, then use the captured canonical OC2 type. Add separate
  per-site modifiers while preserving existing modifiers, true free ends,
  retained formal/partial charges and every remaining numerical target.
- Add cumulative native qualification for exact projected definitions,
  modifier IDs, replay of the captured baseline and all existing link, custom
  proxy, unaffected-definition/proxy, reviewed-torsion and charge gates.
- Add the source-bundled Cedar 13 probe for the exact Cedar 12 return. Offline
  preparation validates all 116 payloads and reproduces the four bounded
  corrections without changing the 877-atom model or original dictionaries.
  Installed interpretation remains a separate validation. Existing source
  reviews and unavailable formal-charge readback remain visible; no production
  PostMR change, target retuning, optimization, refinement or adoption.

### Default conditional Git delivery and Cedar 12 return

- Make one pasteable subshell with `&&` the default for reviewed live-test
  handoffs: fetch, full-SHA detached worktree, build and run with explicit
  paths. Preserve the everyday checkout and old deliveries; keep required
  installation commands as separate one-liners. Agent instructions point to
  the existing collaboration contract; no private personality notes are added.
- Verify all 116 Cedar 12 payloads and completed baseline/candidate native
  interpretation under Phenix 2.2.1-6174. Record 95 passing checks, six
  unsupported formal-charge checks and four existing curated outgoing-O3′-H
  reviews. Terminal/5CM projected rows, corrected torsion/alternate proxy and
  unaffected definitions/proxies pass; the overall verdict remains REVIEW.
  Documentation/evidence only; no runtime, schema or qualification-gate change.

### Explicit modified-terminal and reviewed-bundle validation

- Add selected 5′-OH preparation from a successful captured native `5*END`
  control. Retain the shared base/internal contexts, copy exact hydroxyl
  numerical targets and types, and keep the new hydrogen's formal charge
  unassessed rather than substituting the native partial charge.
- Add exact projected native-definition, reviewed torsion/alternate-proxy and
  unaffected-proxy comparisons. Audit every declared outgoing O3′ endpoint by
  hydrogen adjacency, exposing pre-existing curated linked-state reviews.
  Preserve all existing qualification gates and distinguish these findings
  from the new selected candidate changes.
- Add the source-bundled Cedar 12 probe using the exact returned Cedar 09/11
  capsules. Reuse the 43-site shared-code model, apply the explicit reviewed
  5CM recipe, and compare baseline/candidate native interpretation with
  installation/source hashes checked before and after. Detailed schema-1
  inventories add neutron bond targets and torsion alternate readback.
  No model optimization, ReadySet retry, refinement or production adoption.

### Cedar 11 terminal-source return

- Verify all nine returned payloads, the exact reviewed 5CM candidate and
  successful installed Phenix 2.2.1-6174 canonical terminal control. Record
  native PDB-to-library identity resolution, hydroxyl atom/type/targets and
  unchanged unrelated restraint rows and source files.
- Record the canonical free-OH control's `undetermined` classification alongside
  retained DNA group and unavailable formal-charge readback. Classification
  alone does not distinguish the earlier modified-end defect. The actual
  missing modified-end hydroxyl treatment still requires implementation.
  This is evidence/documentation only; no runtime, schema or gate change.

### Native canonical residue-name resolution

- Resolve canonical terminal-resource controls through the installed native
  residue-name interpreter instead of sending a PDB name to the direct library
  lookup. Record requested/interpreted/resolved identities and the additional
  `iotbx.pdb` source hash under terminal-resource policy v2. Schema 1 remains
  additive; unavailable APIs or components remain unsupported.
- Record Cedar 10's exact reviewed 5CM preparation and captured installed
  `5*END` rows separately from its failed direct `DG` lookup. The Cedar 11
  retry preserves all prior runs and supplies one conditional command block.
  Terminal-recipe implementation, native candidate qualification and refinement
  remain separate work.

### Explicit terminal-source review delivery

- Add a reusable installed-resource inventory for exact native modification
  IDs and a canonical in-memory control. Record native CIF row fields,
  numerical values, module/source hashes and preservation; missing interfaces
  or modifications remain explicit. Formal and partial charge stay distinct.
- Add the source-bundled `10_Cedar` probe for the exact returned Cedar 09 ZIP.
  Verify all 207 payloads, prepare a separate 5CM candidate through the existing
  hash-scoped recipe, and collect installed `5*END` plus its DG control.
  The numerical-source evidence is for subsequent terminal-recipe review;
  no terminal recipe, model editing, minimization, refinement or adoption runs.
- Preserve all prior deliveries, explicit path overrides and inspect-only
  operation. The actual returned 09 source reproduces the reviewed 5CM candidate
  hash offline; installed terminal-resource capture remains the next live check.

### Cedar 09 returned native evidence

- Verify all 207 returned payloads. Installed Phenix 2.2.1-6174 now reads
  DNA group/classification for all four linked sites; 29 qualification checks
  pass and four formal-charge checks remain UNSUPPORTED. Preserve the REVIEW
  verdict and unchanged model, 38 links and exact custom proxy coverage.
- Record the separate read-only comparison: all 148 source/candidate formal
  charges agree, and 12 ordered sugar-centre signs agree with source ideal
  coordinates and native proxies. This does not replace absent native charge
  readback or establish independent absolute stereochemistry.
- Preserve remaining scientific reviews: synthetic E:1 demonstrates site
  isolation but not complete free-OH terminal chemistry; its classification
  is undetermined and O5′ retains O2 typing without an attached H. Existing
  plane/angle findings and the retained 5CM C2/C2′ torsion issue remain visible.
  This is evidence/documentation only; no runtime, gate or schema change.

### Native component-list metadata

- Preserve the singleton `_chem_comp` row as a loop in linked base and
  projected dictionaries. The native `comp_list` reader ignores scalar fields,
  leaving the declared DNA group absent. Parsed metadata, atom definitions,
  numerical targets, modifier bytes and PHIL selections remain unchanged.
- Add schema-1 `component_list_policy` provenance, detailed native
  classification readback, and separate atom-inventory/polymer-group checks.
  Missing or incorrect native DNA group still prevents complete qualification;
  unavailable formal charges remain explicitly unqualified.
- Record Cedar 08's completed baseline, linked and shared-code native
  interpretations. All 207 payloads verify; site atoms/H/types, 38 backbone
  links, custom proxies and unaffected definitions agree. Group metadata and
  charge readback keep that result at REVIEW. Cedar 09's returned installed
  check is recorded above; no optimization, refinement or adoption occurred.

### Native registration of site modifiers

- Fix linked preparation to emit one `data_mod_<requested ID>` block per
  site modifier. The native reader registers block suffixes; the previous
  shared `linked_sites` block ignored the distinct atom-loop IDs and collided
  across component files. Preserve the exact modifier IDs, PHIL selections,
  atom operations, base dictionaries and projected site chemistry.
- Add schema-1 preparation `modification_block_policy` evidence. Detailed
  native inventories record formal-charge attribute availability and null
  values; qualification separates unavailable readback from actual charge
  contradictions and never substitutes partial charges. Missing readback
  remains unqualified. Native failure summaries now show the recorded error.
- Record Cedar 07's successful source recovery and baseline interpretation,
  followed by the linked reader's missing-modifier failure. All 164 payloads
  verify. Exact returned-input replay preserves site plans and input bytes;
  the subsequent Cedar 08 native result is recorded above.

### Source-declared aromatic bond representation

- Correct the independent generation gate's false rejection of CGY's six
  source-declared aromatic ring bonds after eLBOW writes aromatic bond types.
  Generation-v4 admits only complete isolated alternating six-member C/N
  rings with explicit neutral ring charges, affirmative source bond flags,
  unchanged single-bond substituents and non-stereogenic ring bonds. No
  aromaticity perception, source rewriting or replacement targets are added.
- Preserve all raw comparison differences and numerical/stereochemical reviews;
  add policy-bound `bond_representation` evidence within schema-1 inspection
  receipts. Retain independent atom, hydrogen, charge and numerical rejection
  checks. The native diagnostic accepts completed source-retaining v3 and v4
  receipts and re-inspects their dictionaries under the current policy.
- Record Cedar 06's three completed source-retaining eLBOW executions and the
  CGY representation blocker separately from native bundle interpretation,
  which did not run. Offline replay prepares all four linked derivatives;
  Cedar 07 installed qualification remains pending. Source-recovery console
  output now identifies each blocked component and its recorded reasons.

### Source-preserving linked-state diagnostic

- Add explicit connectivity-selected DNA dictionary preparation, with source-
  preserving candidate requirements, graph-selected leaving atoms/hydrogens,
  source-derived DNA metadata, per-site modifiers and projected CIF Doctor
  audits. Require declarations for every same-code model site; retain OP2
  protonation and requested terminal phosphates. No PostMR adoption.
- Add opt-in detailed native monomer/proxy inventories and exact custom
  selection/target/weight coverage checks. Preserve the existing basic native
  inventory interface and schema-1 receipts; missing detail remains explicit.
- Add the source-bundled `06_Cedar` diagnostic for the exact returned 05 ZIP.
  Reuse existing whole-component generation when ReadySet lost source state,
  preserve all prior inputs, and test shared-code internal/free-OH contexts.
  Its returned generation-stage blocker and the next native retry are recorded
  in the source-declared aromatic representation entry above.
- Record Cedar 05's completed interpretation and the newly identified
  CGY/IMC/DX OP2-hydrogen loss separately from the four linked OP3 expectations.

### Explicit native bundle diagnostics

- Add a separate installation-bound `phenix.python` diagnostic for an exact
  model/CIF/PHIL bundle, with frozen input hashes, bounded execution and raw
  native-reader, atom-mapping and proxy evidence. Inventory successful native
  interpretation as REVIEW; unsupported APIs/parameters and failures stay
  explicit. No optimization, model replacement, ReadySet retry or adoption.
- Add a prefixed `05_Cedar` shuttle that binds an accepted generation receipt
  to the failed run's source audit and prepared PDB, preserves frozen runtime
  numerical precedence and ancillary parameters, and writes an external
  diagnostic bundle/receipt/review ZIP. Preserve explicit paths and offline
  inspect-only operation; refuse input/hash mismatches.
- Record the returned `04_Cedar` repeat: exact CIF values and all 37 PDB atom
  rows reproduce v3; only generation timestamps differ. Native interpretation
  and generic polymer-link qualification remain separate pending laptop checks.

### Visible shuttle identifiers and native source-retention evidence

- Prefix the CIF-generation shuttle, output session and review ZIP with a short
  delivery identifier; include the run token near the ZIP's beginning and print
  the delivery/policy in the console. Record the identifier additively in
  schema-1 metadata/receipts and preserve exact explicit builder output paths.
- Adopt leading identifiers for future user-facing ferries so truncated file
  cards do not hide the version. Preserve all older deliveries and runs.
- Record the v3 native IGU candidate: all 37 atoms, hydrogen attachments,
  normalized bond orders and formal charges retained, C2–N3 1.397 ± 0.030 Å.
  Numerical/metadata review and native polymer-link qualification remain
  separate; no dictionary was adopted or refinement rerun.

### eLBOW source-state retention and candidate review

- Require the installed valued `--pH` control and explicitly use its `low`
  input-chemistry retention mode. Record this as source-state preservation,
  with experimental pH and solution protonation unassessed. Preserve the
  hydrogen, charge, connectivity and declared-stereo rejection checks.
- Keep complete candidates with supported soft numerical findings at
  `CANDIDATE_REVIEW`; reject invalid/incomplete targets and unresolved plane
  compatibility. Preserve the assessor's findings without inventing strain
  thresholds or automatically adopting candidates.
- Record the completed Phenix 2.2.1-6174 RM1/GDIIS optimization separately from
  its chemical-state rejection: the collapsed IGU bond was restored, but default
  phosphate deprotonation changed the source. Update the human descriptor and
  machine-readable evidence; the source-preserving native retry remains pending.

### Installed eLBOW option compatibility

- Probe the selected eLBOW executable's help before numerical generation;
  select exact supported dashed/underscored aliases while preserving initial
  geometry, naming, hydrogen, chirality and optimization controls. Record help
  output, supported definitions, selected aliases and executable identity.
- Reject unavailable controls, failed help or capability races before chemistry;
  keep the source/frozen seed unchanged. Correct probe summaries so failed
  generation does not appear as a candidate awaiting review. Preserve the
  returned Phenix 2.2.1-6174 CLI failure as separate native evidence.

### General generated-dictionary quarantine and numerical candidates

- Generalize the returned IGU defect into exact coincident bonded-heavy-atom
  detection for numerical dictionaries, including positive-target collisions.
  Preserve graph-only source and achieved-model assessment boundaries; add atom
  identifiers to invalid bond findings and advance the assessor policy to v2.
- Diagnose and quarantine unusable generated generic components in PostMR,
  preserving trusted numerical inputs and native output. Emit an exclusive
  failure receipt; never fill in a zero bond with a guessed target.
- Add explicit whole-component eLBOW candidate generation from frozen chemical
  input and independently derived source ideal geometry, with bounded native
  execution and source/candidate graph, hydrogen, charge and numerical evidence.
  Discover eLBOW as an optional installation-bound capability. Candidates are
  not automatically adopted or used to retry ReadySet.
- Add a source-bundled native probe and returned-evidence record; update the
  human descriptor and editable figure. General source-state/native reader and
  polymer-link qualification remain pending the laptop candidate run.

### Fresh synthetic DNA mechanics recipe and shuttle

- Stage the exact 42-target combined K:X/B:S/Z:P/D:T DNA recipe from canonical
  W coordinates and copied donor files, including explicit full-chain sequence
  references, free 5′-OH preparation and exact input/edit receipts. Require all
  donor metadata before allocation; preserve originals and internal phosphates.
- Add a one-file source-bundled runner with isolated NASolve/NARestraints imports,
  configuration and fresh campaign outputs. Freeze AutoSol off, retain honest
  numerical/linkage blockers, and display space-group evidence in final output.
  Add opt-in native environment cleanup after campaign worker bootstrap.
- Document algorithm/tools, methods wording, evidence and limits; regression
  checks cover relocation and source preservation. Native execution is pending;
  generic automatic dictionary generation/adoption is not newly certified.

### Explicit campaign AutoSol opt-out

- Permit schema-2 recipes to set `autosol.policy = "disabled"` with a frozen,
  nonempty reason. Record the skip without invoking AutoSol; retain nucleotide
  anomalous classification, iodine diagnostics, observation arrays and Free-R.
- Refine the prepared PostMR model with experimental phases explicitly disabled
  and phase-free checkpoints for subsequent Doctor trials. Refuse reuse of an
  existing AutoSol execution/report. Keep schema-1 and conditional defaults
  unchanged; add relocated offline regressions and a human methods description.
  Native synthetic-model validation remains a separate live check.

### Human feature documentation and offline CCD shuttle

- Add a human/manuscript CIF Doctor overview with an adaptable methods
  paragraph, implemented-versus-planned scope, tools, references, and an editable
  SVG pipeline figure with its standard-library layout source.
- Require human feature descriptors to accompany substantial features and
  remain current with behavior, dependency and limitation changes; link this
  convention from the contributor contract and documentation map.
- Add a builder/template for a single-file, offline public CCD ZIP auditor.
  Embed the reviewed assessor and unchanged required reader definitions, verify
  all archive/source hashes, and write 36 audits into a fresh portable output
  folder without changing the laptop checkout. Graph-only source PASS and
  effective REVIEW remain distinct from native or scientific approval.
- Record the small reviewed upstream NARestraints metadata corrections and the
  subsequently authorized C5 whitespace cleanup. Keep frozen control provenance
  and downstream compatibility adapters; test both legacy and corrected DF data.

### CIF Doctor assessment and reviewed preparation

- Add deterministic offline component/restraint assessment and explicit
  `cif-doctor assess` commands for dictionaries or a frozen run/checkpoint.
  Inventory exact atom IDs, graphs, numeric terms, torsions, chirality and
  angle/plane compatibility; retain unassessed native/site/geometry layers.
  Compare explicitly selected same-code source/candidate declarations without
  guessing aliases, protonation or source authority. Preserve zero-sigma native
  constant-term conventions and signed torsion periodicities in the inventory.
- Record source screening before PostMR mutations, separate frozen source and
  runtime assessments before ReadySet, and the selected effective bundle after
  ReadySet. These receipts are report-only and do not add a campaign gate,
  change dictionary precedence or edit an existing run.
- Add explicit source-preserving preparation for supported torsion alternatives
  and the exact hash-scoped reviewed historical 5CM correction. Preserve original
  files, refuse overwrites and record before/after evidence; candidate creation
  does not adopt or qualify new chemistry.

### Machine-readable CIF Doctor implementation map

- Add the scientific/engineering blueprint covering exact chemical cases,
  deterministic assessment rules, bounded repair policy, ReadySet/PostMR hooks,
  site-linked chemistry, effective native proxies, geometry/stitching, caching
  and regression controls. Link it from the methods, documentation map and
  current handoff. Preserve snapshot hashes without duplicating active contracts.
- Keep collaboration/personality notes outside this repository document.
  Distinguish the 5CM C2/C2′ torsion defect from the 5IU C5/C5′ reader collision.
  This is implementation design, not a new runtime command, schema or repair.

### X11_18 alternative symmetry interpretation

- Record the user's analytical preference for X11_18 P4₃: inspection Rfree
  0.3418 versus 0.4859 in P2₁ (`P 1 21 1`). Preserve the two different
  processing datasets, frozen Free-R populations and existing Doctor review
  status; this comparison is not an automatic same-data winner selection.

### GeoTest campaign wrapped and coordinated Doctor scope

- Verify the corrected native laptop ferry: 462 included files, 138 declared
  compact omissions, nine completed workers and 14 successful native refinement
  processes. Six members are numerically ready, two remain Doctor reviews and
  one has no MR solution. The parser-only installation, original-code backup,
  free 5′-OH preparation, unchanged inputs and displayed space groups are verified.
- Close the GeoTest orchestration trial at the user's requested scope; retain
  provisional scientific status, X11_17's large Rwork/Rfree gap and the two
  X11_18 reviews. P4₃ selected models and P4₁ input headers remain separate.
- Plan one coordinated Doctor workflow for data/Free-R diagnostics, effective
  component/restraint assessment and model geometry/connectivity assessment,
  including guided sticky-end arm repair. Record the user's fractured-arm
  diagnosis as motivation; high Rwork alone does not establish its cause.
  Keep frozen Free-R flags, declared routing and true nicks/5′-OH ends intact.
  The deterministic restraint assessor remains the first implementation slice;
  geometry checking and stitching are planned modules, not current capability.

### GeoTest laptop rerun shuttle and space-group display

- Record the updated standalone shuttle's explicit `--install-parser-fix`:
  verify the returned laptop runtime, back up and atomically replace only the
  known Phaser parser source, then run a fresh batch. Unknown source changes
  block installation; the exact installed fix is a no-op on later launches.
  Preserve the laptop-specific curated-ligand source and existing runs.
- Add space group to the terminal final summary, CSV and Coot result menu.
  Prefer the displayed checkpoint/selected model's CRYST1, retain the exact
  input-MTZ space group separately, and label data-only fallback. Optional
  metadata failures do not change scientific verdicts; provenance carries
  declared artifact paths and hashes.
- Ninety-four adapter tests and 22 subtests pass; assembled installation,
  preparation and repeat staging pass with explicit offline fixtures. The
  subsequent corrected native rerun is verified above. Repo edits here are
  documentation; the standalone script remains the deliverable.

### Selected-model Phaser scores and GeoTest native results

- Fix MR gating to use the selected Phaser PDB's final TFZ-equivalent and LLG,
  rather than the first score in a solution-history line or an unrelated
  solution's score. Require its matching MTZ, record score-source provenance,
  and preserve failures when score association is ambiguous. Thresholds remain
  unchanged; existing reports and completed runs are not rewritten.
- Verify the returned 361-file full-auto GeoTest ferry: four ready refinements
  and one Doctor review. Both cohorts' selected outputs have seven final scores
  meeting the ≥8 gate, one borderline model and one no-solution case; three new
  candidates were stopped by the old score reader. Native continuation of those
  candidates remains pending.
- Record the two user-supplied Coot examples and planned guided arm connection
  under Scout/Topo Surgeon: declared strand routing, symmetry-aware preview,
  preserved true nicks/5′-OH termini and separately bounded geometry repair.
  This is distinct from the generalized CIF/restraint doctor and is not yet
  implemented. Coordinate, reflection and screenshot files are not committed.

### GeoTest declared-end preflight and full-auto adapter

- Verify the first ferry: eight placed models correspond to four MR passes,
  two borderline reviews and three failures. Four PostMR attempts stopped on
  undeclared terminal OP3; recorded placed-model groups are P2₁, P4₃ and P1.
- Record the user's linear 5′-OH chemistry and the updated standalone runner:
  audited terminal-phosphate removal before fresh native preflight/MR, eligible
  AutoRefine and bounded Refine Doctor, provisional checkpoint selection and
  exact Coot result viewing. Original inputs and the first cohort are preserved;
  no fake sequences or successful-status rewrites are used.
- Adapter receipt schema 2 and a frozen recipe describe this isolated workflow.
  Seventy-six offline tests and 20 subtests pass; native revised execution is
  pending. Native campaign input/recipe integration remains future work. These
  repo changes are documentation only; the runner is a separate deliverable.

### GeoTest first live report and continuation request

- Record the user's 8/9-good report across P2₁2₁2, P4₃ and P1, with exact
  member results/stopping points awaiting the ferry. Queue one-launch verified
  continuation through refinement, eligible bounded Refine Doctor and convenient
  result viewing; preserve completed MR and checkpoint lineage. This is a
  documentation-only plan, not an implemented extension or verified refinement.

### Generalized restraint doctor priority

- Queue the read-only assessor as the next development task using the returned
  5CM/DF/DP evidence, with historical 8RO/DE and failed 1AP challenge cases and
  valid controls before general repair claims. Retain the distinction between
  official 8RO, laboratory DE and the current curated 1AP source.
- Bound the remaining combined-model review and park optional further edits;
  keep GeoTest native execution/ferry pending. This documentation-only decision
  changes no runtime, schema, dictionary, scientific input or approval status.

### GeoTest exploratory batch adapter

- Record the optional standalone GeoTest script: isolated CIF/PDB intake,
  nested processing/model trials named from the outer folder, existing native
  stage gates, trust-model provenance and a compact review ferry. Native
  campaign CIF/no-sequence integration and live execution remain unvalidated.

### DP model base visual review

- Record user base visual PASS for the exact DP geometry output, with sugars
  explicitly unassessed by eye. Retain numerical sugar/termination review and
  full qualification as open; distinguish residual sugar torsions from the
  resolved N5 conflict and earlier checker-only failure.

### DP geometry trial returned

- Record the completed DP-specific bounded geometry run and verified 56-file
  bundle, with fixed within-trial manager and original inputs preserved.
  Record relief of the DP N5 conflict and preserved chirality/links, with modest
  residual strain. Queue Coot review of the exact new model; preserve the earlier
  visual PASS separately. The general read-only assessor remains unimplemented;
  no convergence, refinement or production full-auto claim is added.

### DP native interpretation passed

- Record returned DP native v2 PASS, verified 33-file evidence bundle, effective
  B:4 linkage/type and preserved original coordinates/other restraints. Queue a
  fresh 5×500 geometry trial with this manager from original pre-minimization
  coordinates; new geometry qualification remains pending. No native charge,
  convergence, refinement or production full-auto claim is added.

### DP native checker correction

- Preserve the blocked torsion-coverage receipt and partial checks. All 19 DP
  heavy torsions match after verified cctbx index/sign normalization; queue a
  checker-only v2 rerun with identical inputs/modifications. Record the lesson
  in `TOR-01`; no chemical change or native full PASS is claimed.

### DP candidate generated and reviewed

- Record successful v2 installed-reader preflight/generation and reviewed graph,
  H/charge/chirality preservation. Separate four aromatic annotation changes
  from unchanged explicit bond orders; audit broader numerical regeneration and
  retain dropped alias provenance.
  Queue native DP interpretation with complementary B:4 outgoing-link H/type
  handling; adoption and geometry qualification remain pending. Documentation only.

### DP seed-parser retry

- Record the blocked first DP generation: AceDRG misread single-quoted primed
  IDs, with source bytes unchanged and no candidate/adoption. Add consumer-parser
  agreement to `GRAPH-01` and queue a double-quoted seed plus installed-reader
  preflight before retry. The prior model's user visual PASS is preserved;
  numerical repair remains open. Documentation only.

### CIF/restraint audit methods

- Capture automatable audit methods, known 5CM/DF/DP cases and proposed evidence
  schema/review boundaries in one linked design document. This records the
  implementation plan; no runtime audit or automatic repair is added.

### Combined geometry trial completed

- Record returned bounded minimization, verified 57-file bundle, preserved
  manager/original inputs and before/after metrics. The geometry target fell
  97.45% and chirality signs were retained. Record the demonstrated DP angle/plane
  conflict. Record the user's Coot visual PASS for the exact relaxed model; next
  is a disposable DP candidate/audit before a clean rerun. Convergence and full
  numerical qualification remain open. No MTZ/Free-R
  refinement or production full-auto result is implied. Documentation only.

### Repaired native interpretation

- Record returned 5CM/DF repaired-native PASS, verified 34-file evidence bundle,
  preserved original inputs/custom restraints and unchanged 868-atom model.
  Next is disposable minimization with the same interpreted geometry manager;
  achieved geometry and MTZ/Free-R refinement are not claimed. Documentation only.

### Combined geometry recovery plan

- Record the checksum-verified linked geometry bundle, confirmed active 5CM
  atom-reference defect, defective effective ReadySet DF, and source-audited
  native-generated DF candidate. Neither candidate is yet adopted in a corrected
  native interpretation; geometry minimization remains pending. Define the
  fresh diagnostic, linkage/coverage checks and subsequent geometry trial.
- Preserve the verified local Cedar head and distinguish mixed source phosphate
  states from an inferred pH correction. Expand the post-geometry audit plan
  into staged deterministic assessment and separately validated, policy-bounded
  generation/continuation; no AI is required for ordinary passing cases.
- Documentation only: no runtime/schema, source CIF, frozen model, observation,
  Free-R or workbook change; no raw scientific bundle committed.

### Planned grouped processing inputs

- Record shared parent-folder models with separate processing subfolders,
  including alternative space-group solutions, as a future campaign capability.
  Distinguish current shallow discovery from grouped inventory, explicit model
  inheritance and separate MR comparison. Preserve per-candidate inputs and
  results; no parser, CLI/schema or runtime behavior changes in this update.
- Record the approved NARestraints documentation PR #5 merge; its released
  scientific source and workbook are unchanged.

### October 10 documentation reconciliation

- Record the returned combined W preflight/Phaser/PostMR, fresh IMC structural
  audit, generic linkage diagnostic and exact restraint-coverage results.
  Geometry qualification and a fresh ordinary full-auto run remain pending.
- Reconcile current source/ReadySet precedence and implemented recipe-controlled
  full-auto behavior across contracts; replace superseded live queues with
  authoritative pointers. Preserve shortened documents and development-intent
  records byte-for-byte in the dated history archive; older changelog entries
  below describe their original implementation checkpoints.
- Queue a SMILES-assisted molecular-graph audit after the combined geometry
  trial and before Topo/Scout. Record requested PDB/coordinate-mmCIF support and
  an explicit trusted-model/no-sequence mode before the blind AlphaFold trial;
  these are planned capabilities, with no new runtime option in this change.
- Documentation checks: active links, intent JSON and exact archive hashes pass.
  Isolated Linux/Python 3.12 regression returned **981 passed, 2 skipped,
  257 subtests passed (29.50 s)**; this is not a new Phenix/Coot native receipt.
- No source, dictionary, workbook, native run, reflection or Free-R changes.

### Cedar native probe scope

- Record successful installed-source lookup for IGU/IMC/CGY/DX and the native
  IGU construction result. Correct the ad hoc mutation-probe inventory to
  expect OP3 absence; preserve production phosphate cleanup and explicit
  terminal intent. Refresh the native ledger with the existing 983-test
  receipt and verified source hashes. ReadySet/native PostMR qualification
  remains pending. No runtime, dictionary, coordinate or schema changes.

### Phenix CCD symlink discovery

- Count unique resolved CCD paths in the configured Phenix installation.
  Phenix 2.2.1-6174 exposes its Python 3.11 library through a `python3.1`
  symlink; treating both paths as separate dictionaries falsely blocked
  generic lookup. Separate files still fail as ambiguous, even with identical
  bytes. Curated precedence, identity checks and numerical-generation gates
  are unchanged; no CIF, placement recipe or artifact schema changes.
- Record the user's exact installed-source hashes: bundled C38 and 5IU match
  Phenix byte-for-byte; S6G differs only in trailing whitespace, verified by
  reproducing the installed hash from normalized bundled bytes. DF/A1AAZ
  also matches after component-label and line-end normalization; preserve
  the short-label bridge and the user-reported DF-to-A1AAZ deposition history.
  The source audit is complete; DE geometry remains unresolved, and no CIF
  or placement rule is removed. Add a symlink regression and retain the
  genuine-ambiguity check. User-local validation at
  `1443979` passed **16 focused + 31 subtests (2.45 s)** and **983 full +
  257 subtests (80.81 s)**. Native preparation/geometry validation remains
  separate and pending.

### Cedar regression diagnostic alignment

- Update the construction-hop regression to expect the specific missing-curated-DZ
  diagnostic. It still requires `FileNotFoundError`; curated dictionary precedence,
  the no-fallback guard and runtime behavior are unchanged. The old expectation
  was the sole failure in the user-local full suite at `d1bf3ea`. The corrected
  `ccb7608` passed **982 tests + 257 subtests (75.90 s)** locally; native
  ReadySet and combined-family validation remain separate gates.

### Bundled ligand provenance audit

- Distinguish parameterized adaptations, identity/construction exceptions and
  unchanged supplier resources in the existing component guide. Confirm the
  unchanged 5CM source and 5IU parser defect; restore the unresolved DE geometry
  warning from the archived review. Dictionary bytes, lookup policy and runtime
  chemistry are unchanged; installed-source comparison remains pending.
- Clarify lab Q/DQ -> S6G and S/DS -> N-linked IMC intent, distinguishing the
  currently implemented Q alias from pending DQ/S/DS aliases and the different
  C-linked hachimoji S chemistry. Separate sulfur/iodine placement from CIF
  defects; record the duplicate-path diagnosis needed for installed CCD lookup.
  No alias, coordinate, dictionary or resolver implementation changes here.

### Contributor continuity and branch lifecycle

- Consult the existing documentation and validation history before inferring
  project intent. Prefer one active development branch and everyday checkout,
  integrate after scoped scientific gates pass, and promptly retire audited
  completed branches/worktrees. Runtime behavior and scientific gates are unchanged.

### Modified-base W Saenger overlays — isolated native integration PASS

- In new W PostMR derivatives, match actual prepared modified bases against
  the reviewed NARestraints v1.1.3 atom-role workbook and replace **only**
  incompatible legacy Saenger class blocks with one run-local explicit
  NARestraints pair input. Retain all unaffected canonical W pairs, normal
  stacking, input/model/Free-R provenance and D:1 phosphate protection.
- With B:S, K:X and D:T on three additional distinct W sites, the new
  workbook-backed regression exercises four named modified families
  **simultaneously**, including Z:P in the existing Std_padd range and the
  already tested 5CM:G / DF:A off-pair context. This extra regression still
  needs user-local execution on the integrated Pine head; no native
  mixed-family run or missing-CIF fabrication is claimed. The first local
  mixed-fixture run correctly **failed closed** for an incorrectly chosen
  `S6G` thioguanine (B:G instead of B:S): **39 passed, 1 failed,
  2 subtests passed**. The user's corrected Benner S candidate **IMC**
  replaces S6G in the still-unexecuted revised regression; the test now
  asserts the actual S workbook category and expected bond counts.
  `IMC.cif` remains absent from committed NASolve resources.
- The original isolated W Z:P+5CM:G+DF:A patch passed 34 focused and 961 full
  NASolve tests + 224 subtests, native Phenix numerical SOLVED/refine-001,
  frozen inputs OK, and user Coot visual inspection of bonds/planes PASS.
  Historical attempts, original W resource and upstream NARestraints workbook
  remain untouched. Experimental chemistry is not proven by the donor data.

### Pathless campaign result viewing — tested

- An **explicit single-dataset** `campaign run` now selects its verified,
  viewable numbered AutoMR run as the **machine-local active workspace run**
  on a successful/pause-for-review stage boundary. A following bare
  `nasolve show` opens that run's **current selected checkpoint**, not an old
  MR run, while still respecting the explicit `--checkpoint` and `--stage`
  overrides and not altering scientific checkpoint selection or user approval.
- `nasolve show` also works after `workspace use DATASET` (without an active
  run) by selecting the dataset's last numbered readable run. It never scans
  unrelated datasets or silently guesses a campaign target.
- Multi-dataset runs, blocked/drifted/unviewable stages and explicit
  `campaign run --no-activate` do **not** overwrite active workspace state.
  The activation is a convenience stored in user configuration only, not in
  the frozen plan, run directory, Free-R, Coot models or checkpoint registry.
- The earlier explicit `show RUN --checkpoint refine-001` printed
  `refined_001.pdb` and matching refined maps correctly. This patch addresses
  stale active-workspace selection, not an unverified corruption of Coot's
  actual loaded model or window focus. User-local focused 59 tests + 30 subtests and full 960 tests + 226 subtests passed.

### NARestraints 1.1.3 released dependency

- Use the immutable [NARestraints v1.1.3](https://github.com/vecchioni-lab/NARestraints/releases/tag/v1.1.3)
  Git tag as NASolve's declared Python dependency. It fixes upstream Z:P
  and K:X geometry-role orientation and modified-base stacking, preserves
  B:S and D:T roles, and retains the original committed Ligands.xlsx.
- The native W Z:P+5CM:G+DF:A integration path reached numerical SOLVED
  with a separate candidate NASolve Saenger overlay and user Coot visual PASS.
  Source-native 1W5/1WA alias conversion and independent B:S/K:X/D:T
  native matrix checks remain separately pending.
- Updating dependency metadata does not mutate the user's existing installed
  .venv, original dirty NARestraints source checkout, frozen inputs or
  completed scientific runs.

### Reviewed long deposition component names in annotated sequences

- Exact `(A1AAZ)` token remains frozen literally but becomes native PDB residue
  **DF** at PostMR preparation via the reviewed DF deposition-code mapping;
  requested/prepared provenance is explicit. Other long CCD tokens still stop
  rather than being truncated or chemically guessed. Added a W Z:P + modified
  off-pair-site paired W sequence regression (5CM:G, DF:A, C:G, Z:P). Native chemistry remains to be tested.

### Annotated CCD sequence tokens

- Chain-labelled FASTA, `CHAIN = SEQUENCE`, inline `[sequences]`, frozen campaign
  targets and sequence-family/thread overlays accept `(CCD)` as one residue.
  Validate literal modified-component tokens against the ligand registry;
  ordinary one-letter sequences retain their previous meaning and behavior.
- AutoMR sequence-length checks and PostMR target construction now count parsed
  residues rather than characters. Keep exact per-site chemistry and provenance;
  `[mutations]` retains its higher-precedence per-site declarations.
- Explicitly reject long CCD targets at the PDB-only native-emission boundary,
  rather than silently truncating or inventing equivalences. Dictionary, model,
  phosphate and experimental-evidence gates are unchanged; no historical runs
  are rewritten.

### Recipe-controlled autonomy and component lookup

- Added opt-in preset schema 2 full-auto workflow: preserve borderline MR REVIEW
  while trialling downstream refinement, optional unaccepted-phase fallback,
  recipe-owned Doctor endpoint and separately audited provisional selection of
  its verified passing recommendation. Schema-1/guarded behavior is unchanged.
  No automatic USER_APPROVED state, global Rfree search or old-plan upgrade.
- Fixed ideal-coordinate CIF atom parsing that confused C5' with C5 and produced
  DiU's false 8.843-A C5-I5 distance; supplied dictionary coordinates are unchanged.
- Added a pinned parameterized 5CM resource/DC route and connectivity-scoped
  phosphate handling; no NARestraints workbook or pair-class changes.
- Record iodine expectations and actual phasing/anomalous-refinement diagnostics
  for ordinary refinement and the presented Doctor trial. Insufficient anomalous
  data is flagged rather than fabricated.


### Fixed

- An explicit campaign `--through refine-doctor` now continues a newly
  encountered AutoRefine REVIEW into campaign-owned Doctor in the same
  invocation. Entry, resume and post-stage progression share the existing
  endpoint-aware eligibility rule. The default AutoRefine endpoint, other
  review/failure stops, receipt checks, pause handling and non-selection
  of Doctor recommendations are unchanged. No schema migration.

### Dictionary compatibility

- Generalized recognized CCP4 alternative-torsion conversion beyond 1AP,
  including the effective ReadySet bundle. Preserve primary sigma with explicit
  unequal-uncertainty provenance rather than claiming lossless weight conversion.
- Freeze parameterized input dictionary authority independently of phosphate
  profiles; retain construction-only CCD fallback to ReadySet and portable
  effective refinement/view references. Unknown representation conflicts warn
  and remain for native interpretation rather than receiving guessed repairs.
- Added a pinned parameterized DZ dictionary and its DC construction route,
  plus connectivity-selected DZ linked-phosphate handling without reinterpreting
  legacy 1AP profiles. Existing category intermediates are unchanged.
- Standing 1W5 -> DZ / 1WA -> DP conversions remain a separate pending slice.

### Changed

- Generic modified-component construction now selects temporary Coot parents by
  the user-reviewed sheet/category policy: Z/S/K/unique -> C, P/B/X -> G,
  D/I -> A, with C for an unclassified intermediate. A recognized Source sheet
  takes precedence; legacy records use Base Analog as the category. DNA/RNA
  selects the corresponding sugar form. Existing curated recipes retain priority.
  This replaces the proposed N9/purine-pyrimidine inference gate, without changing
  final component identity, NARestraints mappings/recipes, or frozen old runs.
  Final dictionary and geometry validation remain separate; no automatic bond
  repair, tautomer conversion, new dictionary or torsion policy is introduced.

- Added schema-1 semantic `terminal_geometry_protection` checkpoint provenance. Protected sites, sigma, Phenix-derived ideal source, mechanism, and the run-local protection restraint artifact now inherit with refinement/manual children; attempts to stack a second protection record fail closed.
- Generalized the OP3-specific policy into an explicit standard-phosphodiester backbone contract. `five_prime_phosphate_sites` is the preferred user-facing name (legacy `allow_op3_sites` remains readable). PostMR now treats a requested 5'-terminal phosphate as the complete P/OP1/OP2/OP3 group, preserving a complete group, completing missing OP3 from existing P/OP1/OP2, or seeding a whole missing group from O5'-C5' with recorded idealized starting geometry. Partial ambiguous groups still fail closed.
- Terminal-phosphate native geometry remains owned by Phenix. NASolve now audits declared terminal phosphates from Phenix geometry output and provides provenance-tracked local `action = change` protection using Phenix-derived ideals; NARestraints remains responsible for reviewed pairing/stacking geometry and does not duplicate native terminal-phosphate restraints. Automatic first-AutoRefine protection is now implemented and live-validated: NASolve obtains native ideals from a pre-refinement `phenix.pdb_interpretation` geometry snapshot, applies six local sigma=1-degree P-centered `action = change` restraints, freezes the source geometry/log/protection artifact into checkpoint provenance, and inherits that protection without duplicate stacking.
- Added site-scoped `experimental_passthrough` for explicitly declared non-standard backbones. Standard phosphate rules are skipped only at those sites; no custom linkage is inferred. Passthrough requires explicit user authorization, persists in run/campaign provenance, and has a two-step `backbone-review` Coot/confirmation workflow that records the inspected model hash without erasing provenance. Reviewed custom backbone recipes and 3'-phosphate construction remain future work.

- Added explicit `[chemistry] terminal_phosphate_sites` to recipe cards. The
  built-in W/5W6W card is now version 1.1.0 and declares D:1, confirmed by Simon
  as a designed 5-prime phosphate. Standalone W selection and campaign planning
  resolve this same card; custom cards declare their own lists. Dataset
  `allow_op3_sites` replaces recipe sites, including an explicit empty override.
- Freeze recipe phosphate origin/id/version/hashes beside the effective sites in
  AutoMR and campaign records. Report sites in AutoMR and campaign plan/status.
  Existing frozen runs/plans never gain permissions from a later recipe version.
  Fresh PostMR attempts may construct an explicitly requested 5-prime terminal
  phosphate under the current guarded chemistry contract; old runs remain immutable.

- OP3/O3P terminal intent is strictly explicit and is frozen into
  AutoMR/campaign provenance. For a requested 5-prime terminal site, PostMR may
  preserve a complete group, add missing OP3 to P/OP1/OP2, or construct a wholly
  missing P/OP1/OP2/OP3 group from the local sugar frame. Ambiguous partial
  groups, unrequested unlinked OP3, cyclic/incoming-link conflicts, and an extra
  oxygen on an internal phosphate still fail closed.
- Replaced the bundled raw 1AP CCD graph with the tested parameterized monomer
  library dictionary, preserving numerical values and adapting its group to
  DNA. New PostMR 1AP profiles generate residue-selected OP3 modifications and
  freeze checksummed refinement/view artifacts. ReadySet cannot supersede the
  reviewed 1AP definition or swallow modification files during checkpoint
  creation. Normal dictionaries and coordinate/raw run evidence remain intact.
- Added phosphate/profile gates to AutoRefine, Doctor triage and manual imports;
  retained inherited modifiers after relocation, with missing or changed
  artifacts failing closed. Combined dictionary inputs merge their component
  lists instead of concatenating conflicting data blocks.
- NASolve now installs the released NARestraints `v1.1.2` dependency. No DE,
  sulfur pair-target, observations, Free-R, or NARestraints workbook changes are
  implied by this backbone work. ReadySet/Phenix interpretation and live
  refinement of a wholly constructed terminal phosphate have now been exercised;
  the earlier 1AP integration diary is archived under `docs/history/`.

### Added

- Added an explicit sequence-reference target compiler with the reviewed
  W-scaffold reference, chain/residue correspondence, thread/dataset overlays,
  assignment provenance and read-only inventory comparison.
- Added opt-in standalone `[automr] sequence_reference` integration. Fresh
  AutoMR runs freeze exact reference bytes and effective targets; PostMR reuses
  existing mutation routes and audits complete prepared residue identities.
  Snapshot/intent drift fails closed. Ordinary W defaults and legacy runs are
  unchanged. Campaign planning now snapshots an explicitly selected per-dataset
  reference into content-addressed resources; campaign preflight consumes that
  frozen copy rather than reopening the installed or dataset source.
- Added explicit campaign sequence threads through root
  `nasolve-campaign.toml`. Threads freeze named dataset membership, inherit the
  reviewed W sequence reference plus shared chain/site overlays, and preserve
  provenance into run-local sequence-family targets. Dataset declarations remain
  more specific. Membership does not imply MR-model compatibility or reuse.
- Added explicit standard-frame model providers through `[automr] model`
  and `automr --model`. A forced PDB may come from the dataset or selected frame
  catalogue, is frozen with structured provider provenance, and retains the
  frame's symmetry/recipe/sequence context. Forced filenames never imply pair
  compatibility; required W PostMR sites are checked literally before MR.
  Campaign plans snapshot the exact model bytes and provider so execution remains
  portable after the original model/catalogue disappears.
- Added checksum-verified search-model mismatch provenance for runs with a
  complete explicit residue target. The frozen comparison records chain/site
  inventory, missing/unexpected sites, literal residue mismatches, and the target
  source layer for each expected PostMR correction. It is descriptive only:
  no compatibility score, mutation-route guarantee, donor eligibility, or
  automatic model reuse is inferred.
- Added checksum-verified model compatibility fact sheets for every fresh
  AutoMR run. They record provider/frame declarations, exact candidate
  chain/residue inventory, target-dependent site/identity relations when
  available, mirror-transform state, recipient terminal/backbone chemistry and
  recipient symmetry/copy-number evidence. Unknown dimensions remain explicitly
  unknown. Schema 1 forbids scores, overall compatibility verdicts, donor
  eligibility and automatic reuse authorization.
- Added explicit provider-side `[automr] model_family` declarations for named
  search models. The declaration is bound to the selected model, frozen through
  campaign relocation, and compared literally with an explicit recipient
  sequence-reference identifier when both exist. Frames, filenames, sequence
  threads and similarity never create family membership implicitly, and the
  resulting SAME/DIFFERENT fact still carries no donor-eligibility decision.
- Added read-only checkpoint model-candidate descriptors as a prerequisite for
  future Campaign Doctor rescue. Descriptors verify checkpoint lineage, model
  and source-observation checksums, literal residue inventory, frozen chemistry,
  source-provider provenance and complete sequence-family target context when
  available. Checkpoint models are compared afresh with the frozen target.
  Local checkpoint reusability is recorded separately from cross-dataset donor
  eligibility, which remains null; no model is selected, exported or reused.
- Added a read-only donor-checkpoint versus recipient-run comparison layer.
  It re-verifies Fern donor provenance, consumes only the recipient run's frozen
  AutoMR target/context, compares literal donor residue inventory to the
  recipient target, and records mode/frame/reference/mirror/symmetry context as
  separate descriptive dimensions. Scores, ranking, donor eligibility,
  recipient compatibility, rescue authorization and automatic reuse remain
  explicitly unset/false.
- Clarified that experimental-family membership and MR-model reuse eligibility
  are separate, and that a metal-adapted scaffold does not imply metal pairing.

- `show` now opens an additional anomalous difference map at 3 sigma when
  Coot finds `ANOM`/`PHANOM` in the selected map MTZ or that checkpoint's
  declared refinement MTZ. This also applies to Refine Doctor inspection and
  compatible manual-checkpoint ancestors, irrespective of whether f'' was
  refined. Existing overlays are reused; ordinary maps and their controls are
  preserved. Startup diagnostics record loaded, reused, absent, or error.
- Refine Doctor now tries a bounded mean-data recovery list including
  coordinate-only and group-B-only siblings. Anomalous trials explicitly fix
  wavelength-calculated scattering or refine f'' alone. `--max-trials` defaults
  to five; it and `--cycles` accept 1-10. Trials stop at the first numerical
  pass, technical failure, or budget. Additive reports preserve scattering
  provenance, skipped-recipe reasons, descriptive ranking and inspection steps.
- Unresolved Doctor inversions now remain `REFINE_DOCTOR_REVIEW` (exit 2), with
  a separate inspection candidate. They no longer endorse the source or choose
  a review branch by its R-factor gap. Unavailable Free-R audits stop trials;
  failed/incompatible outputs cannot win by favorable printed statistics.
- Documented the proposed Refine Doctor triage sequence for noisy mean-data
  refinement, conditional anomalous recipes, and campaign stop/inspection
  rules, distinguishing the implemented standalone options from future work.
- Added foreground sequential `campaign run`, stage boundaries, pause requests
  and explicit fresh-attempt retries for frozen schema-1 plans. Scientific
  stages retain their existing gates; blocked and review datasets stop locally
  while other selected datasets continue. Separate schema-1 execution records
  preserve attempt/run ownership, stage results, process identity and recovery
  diagnostics. Resume verifies completed artifacts, refuses to overwrite
  incomplete work, and preserves checkpoint lineage. Campaign status now shows
  exact runs, next stages and checkpoints; numerical success still requires
  model/map inspection. Execution initially supports macOS/Linux.
- Added schema-1 project presets and a built-in `5w6w` planning policy, with
  strict TOML validation and checksummed local resources. Added `preset check`,
  `campaign plan` and read-only `campaign status`: campaigns freeze dataset
  selection, configuration, input hashes and portable model/preset snapshots,
  retain blocked datasets with diagnostics, report duplicate observations and
  detect changed or missing inputs after relocation. These commands plan input
  and model selection; scientific preflight and execution remain separate
  commands. Existing stage and checkpoint schemas are unchanged.
- Published the DOHU input dataset (configuration, authoritative MTZ, autoPROC/STARANISO
  CIF, and summary) for collaborator reruns. Added `examples/README.md` and an
  eight-file SHA-256 manifest covering DOHU and the existing dated QiC example.
  The uploaded short-name QiC inputs match that existing example byte for byte;
  no duplicate dataset or new run history is added. Input bytes are preserved.
- Added local dictionary construction for modified-residue mutations with one
  unambiguous NARestraints record and a supported DNA/RNA construction parent.
  Included `OHU.cif` supports the D:OHU example. Curated overrides take priority;
  missing dictionaries are not downloaded automatically.
- Added Phenix 2.2.x to the file-scoped Data Manager selector policy, alongside
  2.1.x; 1.20.x retains legacy explicit selectors. Other version families still
  stop before allocating refinement state.
- Added a two-stage PostMR phosphate audit. Verified internal OP3/O3P leaving
  atoms are removed before NARestraints and after ReadySet, authorized terminal
  oxygens remain (see explicit recipe/dataset policy above), raw products are preserved, and measured geometry/removals are
  recorded under `phosphate_cleanup`. Ambiguous or damaged phosphates stop
  preparation instead of receiving guessed coordinate repairs.
- AutoSol reports now record an optional checksummed density-map reference,
  availability status, and diagnostic independently of phase acceptance.

- Added a tracked POSIX `./nasolve` source-checkout launcher. It resolves
  symbolic links, uses the checkout's `.venv` by default, accepts an explicit
  `NASOLVE_PYTHON`, and scopes `src` path injection to the launched process.
- Added portable run, dataset, and repository artifact anchors. Newly created
  checkpoint registries no longer depend on a collaborator's checkout path.
- Added compatibility rebasing for legacy run reports containing absolute
  paths from another computer.
- Added `nasolve workspace use`, `status`, and `clear`. An active dataset/run is
  stored in the existing user configuration, allowing stage commands to omit
  repeated paths.
- Added collaboration and AI-review guidance in `AGENTS.md`,
  `docs/collaboration.md`, and the pull-request template.
- Added a frozen SHA-256 for authoritative reflections to new AutoMR reports.
- Added a checksummed, run-local `Model/seq_base.txt` snapshot for new standard
  frame runs when the selected catalogue supplies it, so conditional AutoSol
  can continue without the source catalogue.
- Added SHA-256 values for AutoSol heavy-atom and refinement-phase outputs.

### Fixed

- Checkpoint listing now validates and displays an uninitialized PostMR root
  without creating a registry or directories; existing registries are read
  without migration. Modifying checkpoint operations still initialize normally.
- Standalone AutoRefine prints a shell-quoted inspection command for its exact
  result checkpoint when the existing `show` resolver can resolve its model and
  maps, including unselected results and recorded map fallbacks. Resolution
  failures are reported explicitly, and failed results no
  longer receive a generic suggestion to select them.

- ReadySet exit status 0 with the explicit `No unknown residues` result is now accepted as a successful no-op when Phenix writes no `*.updated.pdb`. NASolve preserves the already-prepared model, still runs its phosphate/atom-count audits, and records the no-op output mode; missing ReadySet output without that explicit success condition still fails closed.

- Refine Doctor's interactive `i` answer now opens the recommended checkpoint
  in Coot and returns to the same selection prompt. Answers take effect after
  Enter; only `y` selects a checkpoint. Declining, blank input, EOF or Ctrl-C
  preserves the current selection, and an inspection-launch error allows a
  retry. Printed inspection/selection commands now quote paths with spaces.
- AutoSol now uses fully qualified PHIL parameter paths, including nested
  phasing, model-building and general settings. This fixes Phenix 2.2 rejecting
  the ambiguous `data=` argument before reading inputs. Standalone and campaign
  AutoSol retain the same MR model, anomalous labels, wavelength and no-building
  policy. The external-tool fixture now rejects abbreviated parameter names.
- Campaign worker shutdown now recognizes macOS process groups containing only
  exited, unreaped workers when group probes return `EPERM`. Cleanup still
  requires verified inactivity, reaps its owned child and checks the group
  afterward; live or unidentified groups retain the existing error and retry
  safeguards.
- Curated residues already present in a model retain their dictionaries and
  component-identity records even when no mutation is needed, including
  nonstandard modified-pair preparation.
- PostMR phosphate cleanup now tolerates reused atom serials when full atom
  identities are unambiguous. Atom-associated records are removed by identity
  within their model/TER segment; unrelated atoms sharing a serial survive.
  Affected CONECT records still stop preparation if their endpoint serials
  cannot be resolved uniquely. Phosphate geometry guards are unchanged.

- Corrected view/AutoSol test expectations for canonical paths on macOS, where
  `/var` aliases `/private/var`. The affected tests now use an explicit symlink
  fixture on every host, preserving relocation and checksum assertions while
  checking resolved output paths. Runtime path resolution is unchanged.

- `show` now follows the selected current checkpoint, including manual and
  PostMR nodes. Newer unselected attempts do not replace that view. Manual
  models inherit clearly labelled ancestor maps only with matching observations.
- PostMR and AutoSol views now load the prepared model and ligand dictionaries.
  PostMR prefers accepted AutoSol density when available; AutoSol displays its
  density-modified map and separate heavy-atom overlay. Console and launch
  records identify the model and map sources, with missing/corrupt declared
  sources reported explicitly.

- AutoRefine now omits unsupported Phenix Data Manager Miller-array blocks on
  Phenix 1.20.x while retaining the exact observation, Free-R, and optional HL
  phase file/label selectors on the command line. Phenix 2.1.x keeps the
  file-scoped Data Manager block that prevents ambiguous MTZ-array selection.
- Refine Doctor now passes the same version-derived reflection-selector policy
  to every bounded AutoRefine branch.
- Fresh-terminal source launches no longer depend on macOS Python loading the
  editable-install `.pth` file; this avoids `ModuleNotFoundError: nasolve` when
  that metadata carries the hidden file flag. The launcher also places the
  checkout package ahead of the current directory, so an unrelated
  `nasolve.py` cannot shadow it.
- Bound AutoRefine observation, Free-R, and experimental-phase Miller arrays
  explicitly to their source MTZ files through the Phenix Data Manager. This
  fixes Phenix 2.1 preflight failures when an MTZ contains multiple equally
  suitable observation arrays, such as `IMEAN,SIGIMEAN` and anomalous
  intensities.
- Committed PostMR runs can now resolve their prepared model, authoritative
  observations, restraints, Phaser outputs, and optional AutoSol inputs after
  the repository is cloned or moved.
- Legacy paths now prefer the selected checkout even when the collaborator's
  old checkout still exists, understand Windows/POSIX path forms, and reject
  traversal or ambiguous rebases.
- AutoRefine recovers approved AutoSol phases after relocation when the root
  checkpoint was created before AutoSol completed.
- AutoRefine now fails closed when an approved phase source is unavailable,
  instead of silently continuing without the requested phases.
- Malformed saved workspace, run-report, and checkpoint JSON now produces a
  guarded NASolve error instead of an uncaught type exception.
- Coot views now fail closed when a reported map, primary refinement MTZ, or
  required ligand dictionary is missing or fails checksum validation.
- AutoSol and Coot now verify available frozen model/data checksums before
  consuming relocated artifacts.
- Legacy AutoSol runs recover the exact declared frame's `seq_base.txt` after
  relocation even when the historical pair-model filename no longer exists;
  the selected checkout wins while an older checkout is still present.
- Coot scratch creation rejects unsafe checkpoint path components and existing
  symlinks that could redirect logs, launch records, or backups outside a run.

### Changed

- Every AutoRefine checkpoint and round report now records the discovered
  Phenix version and the selected `legacy-explicit` or
  `data-manager-file-scoped` reflection-selector mode. Refine Doctor reports
  record the same provenance. Unknown, malformed, and unvalidated Phenix
  version families stop before allocating a refinement or Doctor directory.
- AutoRefine reuses the checksum produced by mandatory phase validation when
  writing the child checkpoint, avoiding a second full read of the AutoSol MTZ
  in each round. A stable file-identity check before and after Phenix rejects
  phase replacement, modification, or deletion during the external process.
- AutoRefine checkpoint serialization hashes each unique output file once, so
  legacy Phenix layouts that use one MTZ for maps and refinement reflections
  no longer read that potentially large file twice.
- AutoRefine now writes file-scoped Miller-array selections into
  `autorefine.params` while retaining the existing `xray_data` refinement
  parameters for compatibility.
- Separate AutoSol phase files receive their own file-scoped
  Hendrickson-Lattman label selection.
- `automr` uses the active workspace dataset when its dataset argument is
  omitted. `postmr`, `autosol`, `autorefine`, `refine-doctor`,
  `checkpoints list`, `checkpoints add`, `checkpoints use CHECKPOINT`, and
  `show` can use the active run.
- Checkpoint schema 2 uses `anchor` plus `relative_path` (or an explicit
  `absolute_path` fallback), SHA-256, and size. Refinement review outputs such
  as maps, reflection/mmCIF files, metrics, and logs use the same references.
- A newly allocated AutoMR run becomes active automatically. Explicit one-off
  paths passed to later stages do not silently change the active workspace.
- Machine-local Coot GUI scratch and PostMR Coot backup directories are ignored;
  portable stage artifacts remain visible for deliberate commits.

### Tests

- Doctor triage regression coverage includes the QiC inversion ranking case,
  ordinary IMEAN fallbacks, fixed and f''-only scattering, alternate selections,
  missing prerequisites, unavailable audits, failed external runs, budgets,
  immutable sibling lineage and inspection without selection. The complete
  local suite passes 393 tests and 129 subtests, with two existing platform
  skips. New Phenix recipes still require live validation on the user runtime.
- The assembled fixes pass 225 tests. The full local run with
  `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src` also passed 51 subtests; the user
  confirmed 225 passing tests on the Apple Silicon checkout.
- On 2026-09-09, DOHU `AutoMR/run_004` completed AutoMR, PostMR, and a full
  five-cycle AutoRefine execution with Phenix 2.2.1-6174 and Coot 1.3.3:
  TFZ 14.30, final Rwork/Rfree 0.147/0.209, and current checkpoint `refine-001`.
  The user confirmed successful Coot inspection. The
  [validation record](docs/validation-dohu.md) preserves the raw clashscore,
  lattice context, execution details, and limits of this check.
- Added coverage for current/manual checkpoint views, AutoSol map provenance,
  relocated and symlinked paths, and phosphate cleanup with duplicate serials
  and atom-associated records.
- Added Phenix 1.20.1-4487 compatibility regressions that emulate rejection of
  the Data Manager block and verify exact anomalous/mean observations, Free-R
  flags, separate HL phases, automatic target selection, Doctor propagation,
  and report/checkpoint provenance without production use of `--unused_ok`.
- Added fail-before-mutation coverage for unknown or unvalidated Phenix
  versions and retained the Phenix 2.1 file-to-array binding regressions.
- Revalidated the post-patch `data-manager-file-scoped` path from a relocated
  temporary Q:iC run with Phenix 2.1-6048. Dry-run preflight and a one-cycle
  refinement both exited successfully; the intentionally short refinement was
  retained as `AUTOREFINE_REVIEW` at Rwork/Rfree 0.177/0.160.
- Added source-launcher coverage for fresh terminals, symlink resolution,
  argument and working-directory preservation, `PYTHONPATH` scoping, explicit
  and default interpreters, current-directory import shadowing, and
  missing, directory-valued, and non-executable interpreter diagnostics.
- Added hash-call regression coverage for inherited/recovered AutoSol phases
  and shared AutoRefine MTZ outputs, plus phase drift during Phenix, immutable
  failed-attempt retention, and successful next-round recovery.
- Added relocation coverage for reports created beneath a collaborator's
  absolute directory.
- Added coverage for anchored run/dataset references and path-escape rejection.
- Added repository-anchor and exact frame-sequence relocation coverage,
  including old and current checkouts existing at the same time.
- Added same-machine-copy, cross-platform legacy-path, schema migration, and
  checksummed-reflection coverage.
- Added legacy AutoSol coverage for reports that predate frozen input hashes.
- Added workspace configuration and optional-target parser coverage.
- Added regression coverage for mean-intensity refinement without AutoSol.
- Expanded coverage for anomalous observations, Free-R flags, and a separate
  experimental-phase MTZ.
- Validated the AutoRefine selector patch with Phenix 2.1-6048 in both a
  `--dry_run` preflight and a complete five-cycle E:G refinement that reached
  `AUTOREFINE_READY`.
- Re-ran all four example workflows end to end with Phenix 2.1-6048 and Coot
  1.3.1. Fresh five-cycle refinements reached `AUTOREFINE_READY` for E:G
  (TFZ 11.80, Rwork/Rfree 0.127/0.168), the F:D synthetic integration fixture
  (TFZ 11.80, 0.131/0.171), Q:E (TFZ 10.80, 0.161/0.208), and Q:iC (TFZ
  10.80, 0.146/0.148). Q:iC retained the expected non-blocking AutoSol warning
  and refined its anomalous iodine without experimental phases.

### Migration

- New phosphate checks apply to newly prepared PostMR outputs; existing models
  and immutable runs are not rewritten. Use a new run to reproduce preparation
  with these checks. The new AutoSol map reference is optional for older reports.
- No configuration or artifact migration is required for the source launcher;
  the generated package entry point remains supported when its editable
  installation metadata loads normally.
- Existing absolute-path reports remain readable; they do not need to be
  rewritten before use.
- Existing checkpoint schema-1 registries are read in place and migrate to
  schema 2 on their next write. Older NASolve versions reject schema 2 instead
  of interpreting an anchor-relative path against the current directory.
- Portably resolvable legacy references are normalized during migration;
  unavailable or external-only legacy evidence is retained explicitly as
  non-operational provenance rather than remaining a raw schema-1 path in a
  schema-2 registry.
- Legacy AutoMR reports without `reflections_sha256` remain usable and are
  marked `legacy-unverified` when a root checkpoint is first initialized,
  rather than silently claiming observation checksum verification.
- Existing failed refinement rounds remain immutable. Running
  `nasolve autorefine RUN` again creates the next numbered checkpoint.
- Workspace state is machine-local and is not intended for Git.

### Known compatibility notes

- Phenix 1.20.x uses explicit file/label command selectors without the newer
  Data Manager block; Phenix 2.1.x and 2.2.x use both. User validation also
  completed Q:iC refinement and bounded Refine Doctor branches on 1.20.1-4487
  with `legacy-explicit` recorded in the refinement report.
- File-scoped Data Manager parameters remain validated with Phenix 2.1-6048
  in preflight and complete refinement runs.
- The new live Phenix 2.2.1-6174 check covers mean-intensity refinement with
  no experimental phases and anomalous refinement off. It does not constitute
  a new live AutoSol or anomalous-refinement validation for that version.
- Large MTZ/map histories may eventually warrant Git LFS; current fixtures are
  intentionally kept in ordinary Git until a repository-wide LFS policy is
  adopted.

## [0.1.0 development baseline] - 2026-08-28

### Added

- External Phenix and Coot discovery and saved runtime configuration.
- Guarded AutoMR with frozen inputs and TFZ classification.
- PostMR model preparation, curated modified nucleotides, NARestraints, and
  hydrogen-free ReadySet.
- Conditional AutoSol for supported nucleotide-bound I, Br, and Se atoms.
- Sequence mutation, modified-pair restraints, and model mirroring.
- Checkpointed AutoRefine and bounded Refine Doctor triage.
