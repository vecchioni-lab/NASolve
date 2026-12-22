# NASolve development handoff

Updated **21 December 2026**. The [audited roadmap](topostitch-roadmap.md)
is the decision queue. Linden coordinates the Willow/Pine work. Rowan
checks the native receiver and Hazel checks written chemistry independently.

**Release check · [899 exercise](899-training.md).** Rowan coordinates
the current release. Keep the taught G1 example distinct from its
reach-ranked automatic register comparison and the original straight G2
exercise. The [ordinary campaign](campaign-full-auto.md#start-from-a-model-in-one-command)
uses an actual supplied starting model. Reopen a plan with `campaign run`.
Do not turn a working residual into acceptance. Check the written geometry
and the provenance of the observations. New [bench commands](bench-commands.md)
leave the explicit commands available.

**[PreMR copy check](pre-mr-models.md#when-phaser-writes-extra-copies).**
The one-body +TNCS diagnostic is advisory. Inspect the repeated inventory
and crystal contacts before considering a separate matched control.

**B06 · [Paired motion](paired-motion.md).** AutoRefine and Refine Doctor
share whole-model and local map views with PNG export and 0.2× radius steps.
Click a site label to hide labels on both canvases before export. Wider
display sampling keeps some large low-resolution cells within the same
budget. Refine Doctor also offers a separate P1 work-only comparison.
An optional window follows a registered rail across its lattice repeat
and carries the opposite strand. The final release moves all sites.
One private replay recovered the ends. A different window improved the
working residual yet weakened support on the opposite rail. Review both
rails and any recorded rounding warning. Keep the screen advisory until
independent controls establish specificity. No automatic adoption.

**First open experiment · [899-9N](campaign-model-roadmap.md#automatic-mr-recovery-across-a-campaign).**
Keep this first until a repeatable automatic run reaches a checked solve.
[`premr trace`](duplex-register.md) constructs seven resequenced strands
and `--score-work` compares predicted sugar spans with working amplitudes.
[Rotate and replay](duplex-register.md#which-trial-should-i-repair-first)
the saved alternatives. Retain distinct labels within a shared register.
The best of nine after repair placed seventh by initial correlation.
The guided and automatic G1 trials now connect these assignments to
Cedar repair and five matched Phenix cycles. Check all six crossings, images, ends and
phosphates. In a separate test all 14 end distances recovered after
release but Rwork rose. The physical opening remains unresolved.
The taught route lowers Rwork but leaves severe base clashes. Check whether
those contacts persist after a matched, released repair across all registers.

**W582–583 · [Regularize registered image links](cif-doctor.md#regularize-junction-angles).**
Fit all declared Birch or Pine continuations first. On 5LNA a five-cycle
geometry-conservative restart brought the two O3′–P–O5′ angles to
104.48° and 105.48°. Keep both trials unselected. Rwork was 0.3384
against 0.2796 on the matched standard branch. Inspect the B9/G27 base
pair and density before considering a checkpoint. Keep genuine nicks open.

**W581 · [Try a strained end pair](sticky-end-chi.md#which-drawn-pairs-are-worth-trying).**
The 9N and 8N drawing searches each left 113/119 continuous steps.
The earlier G2 example at B2/C1 (5.536 Å) supports a trial beside an
intact pair. `--edge` gives advice only. Add `--drawn-edge off` to hide
suggestions and keep the measurements.

**Last main integration · W610.** The installed [899 exercise](../examples/899/README.md)
reaches the unrefined cut comparison. [DOHU](dohu-walkthrough.md)
reaches refinement and map inspection. The [P1 exercise](p1-register-walkthrough.md)
covers fixed sites, relocation and refusal. The automatic triangle
workflow still needs a checked repair and refinement.

**W613–614 · [Step a whole duplex at both junctions](duplex-register.md#step-one-duplex-at-both-junctions).**
On a verified three-duplex rank, use `premr trace --topology explore`.
For straight parts add `--all-paths --project-reach`. Use `--step-axis`
once per moving drawing axis. Check both crossings, the other steps,
the opening, support gaps and the full return. The default is unchanged.
Independent placements still need a common origin and distinct occupancy.

Rowan’s local `8c4f968c` passed 503 affected checks. Both 899 ranks
reopened after relocation, including earlier reports. See the local
`branch-artifacts/cedar/2026-12-21-unequal-001/README.md`. S03 keeps
the independent comparison open. Declare which axes to hold before
seeing the answer. Compare the same repair budget on an unseen family,
retaining tied labels, distinct paths and an open alternative. Full
validation is due before integration.

**W611–612 · Local comparison.** [Limit correlations by reach](duplex-register.md#limit-diffraction-calculations)
or compare repair budgets on a complete saved trace. The coverage order
remains experimental. Keep every tied label, count the cost and track a
single label separately from an actual contest. [Audit Birch sources](birch-source-audit.md)
before excluding families and their derivatives. Restricted new campaigns
keep the declared originals on resume. Regenerate draft audits to include
the occupied phosphate check. Corrections remain for inspection.
Next compare matched releases on an unused family. Require an independent
chemistry check before any corrected source can teach a new model.

W601–603 added [versioned inspection and replay](duplex-register.md).
W604–609 record research protocols only. Keep the two crossing paths
together, retain controls with identical cleanup, and time placement
and chemistry separately.

**Last full regression before W613.** Willow `bfa6104171aa318fd4307b59933444bb125e9aea`
passed 16,617 tests and 342 subtests with 18 skips on Python 3.12.14
and NARestraints 1.2.0. That full pass covers W611–612. Repeat it on the combined release candidate.
The local integration record is
`branch-artifacts/willow/2026-12-21-w611-score-001/validation.md`.
Use the project environment for pytest. The separate Phenix interpreter
loaded an older workbook reader and shadowed two test libraries on
both the baseline and the candidate.

**W580 · [899-9N after a pause](register-doctor.md#review-a-paused-campaign).**
Keep both placements on hold. Guided and automatic G19 each restored
drawing G18→19 in a separate G2 trial at 1.607 Å. Both hit the iteration
limit. The nearest intended sticky contact was still 27.49 Å away.
The guided [local review](centre-recut-diffraction.md#review-the-local-files)
confirmed 119/119 backbone links in both formats and flagged covalent
annotations and missing entity data. No OneDep action.
Private review at `NASolve:branch-artifacts/willow/2026-12-16-willow-merge-001/index.html`.

**W579 · [Read final pair geometry](prepared-source-review.md#inspect-the-written-pairs).**
`nasolve-prepared-review inspect PREPARED --refinement 1 --pair-geometry`
reports the saved pairs, images and restraint deviations. All six 899
pairs reopened. Keep the model under review. Private kit and checks at
`NASolve:branch-artifacts/willow/2026-12-16-prepared-pairs-001/README.md`.

**W577–578 · [DOHU from diffraction to density](dohu-walkthrough.md).**
`nasolve guide --route dohu` leads from the public W inputs to
[measurements on both models](dohu-walkthrough.md#compare-the-same-sites).
Rfree reached 0.2068 while the B4 sugar angle fell from 107.56° to
84.49° on the written atoms. Phenix printed 84.54°. Phaser and the
maps used all 76 measured Free rows. Keep chemistry under review.
Private offline viewer at
`NASolve:branch-artifacts/willow/2026-12-16-integration-check-001/reader-002/NASolve-inspection.html`.

**W575–576 · [installed commands](README.md#find-a-command-offline).**
The [drawing guide](drawing-to-coot.md) and [separate repeat](pre-mr-models.md#prepare-one-repeat-from-a-saved-search)
cover a moved campaign and both ASU choices. The 62-site repeat and
three-duplex 3T18 preparation are unplaced. Preserve the 899 negative
and the older unmeasured control. See `2026-12-16-repeat-campaign-001`
and `2026-12-16-operator-001` alongside the DOHU report.

**W570–574 · [3T18 still stops before AutoRefine](pre-mr-models.md#which-gaps-are-worth-trying).**
All eight unedited expansions have six open crossings at three junctions.
Flank and tip motion shortened the longest gap on the bent first rank
to 6.38 Å. A start through 4 Å is routine, then caution through
`--stitch-max` (default 6.5 Å). This screens potential repairs only.
The [local test](pre-mr-models.md#could-a-local-repair-reach-with-the-bases-held)
and [stationary check](pre-mr-models.md#which-strain-would-a-fixed-model-retain)
explain why the private trial freed C1′. Its written P1 cell reopened
at 3 Å with 358 intended links and no screened contact below 2.2 Å.
It still failed on 42 bonds and 108 angles beyond four widths, twelve
OP1/OP2 order mismatches and six terminal O3′ movements. See
`NASolve:branch-artifacts/willow/2026-12-15-3t18-stitch-001/report/index.html`.

**W568–569 · [compare donors](pre-mr-models.md#compare-a-donor-and-recipient)
and [test a local bend](pre-mr-models.md#compare-two-repeat-searches).**
The drawing supplied the 3T18 atoms. Seven pairs from 3T16 supplied
the shape. The 3T17 transfer stopped before search at a 1.131 Å bond.
Both held 899 cases reopened without a new search. See
`NASolve:branch-artifacts/willow/2026-12-15-donor-arms-001/accepted/index.html`.

**[W567 · a2T7](a2t7-centre-register.md)** follows M115
through three matched refinements. That P stays lowest after the 120°
recut. Rfree and original intensity error favour different starts.
Keep all three models for inspection. The
[density companion](nick-register.md#compare-density-at-one-physical-site)
is automatic. Refinements run separately. B08 still needs its independent
intact-body control.

**Willow → main · W580.** The tested runtime is
`41a9401498722f253e9d3ff92f02424f2c87b7d1`. The full suite passed 16,469 tests and
342 subtests with 18 skips. Rowan checked moved campaigns and donor
preferences. Hazel checked the atom labels, images and final files.
The installed [command guide](README.md#find-a-command-offline),
[public examples](p1-register-walkthrough.md) and returning-user
checks passed. See `validation.json` beside the review for the exact
commands, native coverage and earlier Refine Doctor failure.
The integration carries that runtime and the [current user routes](README.md#find-a-command-offline).
The scientific holds remain in force. See the local integration record at
`NASolve:branch-artifacts/willow/2026-12-16-willow-main-001/README.md`.

**Prior controls.** [W560–564](topostitch-roadmap.md) connect
[rank review](pre-mr-models.md) to a [three-way view and explicit seed](fixed-track-register.md#use-a-reviewed-comparison).
Installed source `0bc979e7` groups two strand crossings per junction
when the topology supports it. The checked reader reopened all three
9N G19 seeds after relocation. See the original controls at
`NASolve:branch-artifacts/willow/2026-12-14-cyclic-review-001/`.

<a id="read-this-first-current-development-edge"></a>
<a id="current-development-edge"></a>
## Current scientific and product edge

* **899-8N.** Retain donor-informed G10 inspection model 004, Rwork/Rfree
  .2063/.2531 with 85 previously seen original test rows. Simon inspected
  it in Coot. The [matched end trial](drawing-to-coot.md#check-the-ends-before-deposition)
  left all three edges incomplete. The separate Coot reconstruction
  and tighter A/F restraints put all five A/F distances in range while
  two A1 valence angles exceeded five dictionary widths. Releasing A1
  with the A2 linkage cleared those angles but shifted A2 P by 2.00 Å
  and created two modeled hydrogen clashes. Check local density.
  Keep the [bounded repair](topostitch.md#rebuild-an-oblique-sticky-end-with-both-bases-anti-queued) open.
  Check G18 under both angle references. Approval, deposition packaging
  and external validation are pending.
* **Drawing-only.** Keep the [three bent duplexes](drawing-to-coot.md#keep-a-tentative-placement-for-reconstruction)
  as a tentative placement. The fixed-site test requires new junctions.
  The independent whole-body 8N pose stopped at the MR decision. The
  alternative 9N centre passed to four PostMR cycles and fitted poorly.
  The successful donor came from the historical manual 9N refinement.
* **Transfer.** [Birch arm comparisons](pre-mr-models.md#look-up-a-local-triangle-template)
  show the repeat, lengths, junction partitions and observed bend windows.
  Use the exact drawing for each recipient. Megasym used its own seven
  sequences and 57 pairs. Its duplexes placed, while neither assembled
  whole search passed final packing.
* **Campaign privacy.** Both drawing and ordinary campaigns keep their
  first attempts and can name a local neighbour for review. Respect
  `nasolve configure private-donors off` and `--no-private-donors`.
  A candidate still needs its own recipient preparation and data.

## Next bounded work and automation

**Next integration push · [automatic MR recovery](campaign-model-roadmap.md#automatic-mr-recovery-across-a-campaign).**
W581 tested the ordinary two-dataset campaign and the independent rods,
recut, transfer and explicit-cell alternatives separately. No accepted
899 solution. Pass the traced fragments and their exact images into repair.
Compare all sticky interfaces in their actual crystal images. Preserve
promising local repairs through matched refinement. The [drawn-pair
check](sticky-end-chi.md#which-drawn-pairs-are-worth-trying) now reports
the 5.5 Å starting window and adjacent support on `--edge`. Automating
repair, release and map comparison remains open. Keep the seven-source
AlphaFold-first fallback and [compact solve record](campaign-model-roadmap.md#a-compact-solve-record-prototype)
as planned work. Scope the next [short forms](campaign-model-roadmap.md#shorter-commands-with-the-same-checks-planned)
against both operator audits. Reuse the [factor warning](centre-recut-diffraction.md#when-scaling-needs-review)
in ordinary Refine Doctor only after verifying its own matching outputs.
No automatic scaling or Free R changes.

1. For 899-9N, confirm which order was mounted. Linden to check
   a supported placement against all three interfaces before another
   fit. Keep the automatic search exposure of 136 test rows visible.
   For a changed 899 seam, establish all joins, correct base edges,
   periodic packing, local density and matched refinement using the
   original Free assignments. Keep the W535 displacement refusal and
   [W543 prepared child](prepared-source-review.md#run-and-reopen-a-coordinate-refinement)
   distinct. Further processing comparisons need an authenticated second
   measurement table from the same sweep. The summary alone cannot
   resolve the possible overlap at RJS-004, slot 9, dataset 3.
2. Linden to verify how to bind whole final geometry to a new
   prepared refinement. Keep the older 899 result limited to
   the saved pairs. Preserve the [installed walkthrough gate](campaign-model-roadmap.md#report-style-cli-walkthroughs-queued).
3. [B08 fixed-site review](campaign-model-roadmap.md#rotate-the-strand-assignment-on-fixed-sites)
   measures missing slots. Repartition and chemical recovery remain open.
   The [three intact orientations](campaign-model-roadmap.md#three-orientation-asymmetric-triangle-check-w93-planned)
   need their own post-refinement controls with the answer withheld.
   Keep the earlier 7U3O nondeposited register and unequal 9ZYW controls.
4. Keep [3T18](topostitch-periodic.md#w528--recover-named-phosphate-frames-and-audit-the-written-endpoint)
   physical P1 geometry and experimental P6₃ scattering separate.
   [Check prior controls](pre-mr-models.md#compare-two-repeat-searches).
   Linden to compare local rebuilding at the two crossing steps and
   the next centre residue with W574. Include terminal O3′ at position
   31 on B, D, F, I, K and M. Freezing these six atoms would preserve
   the movement failures. Keep the base frames and original 20 Å limit.
   Hazel to check phosphate naming, attachments, real openings, new
   strain and packing. Rowan to verify the written graph
   at ordinary recognition. Check the return to P6₃ before using working
   maps, residuals or a matched refinement. Keep Free out of selection.
   [S05](topostitch-roadmap.md#s05) still needs a native control with
   terms acting across a crystal image.
   The 7R96 occupied centre P, 7SPL missing sites and 9Y3B mixed ends constrain
   the use of the two-base end model. X11 remains parked after both screw
   hands and a timed-out fragment search. See
   `NASolve:branch-artifacts/Alder/geotest-queue.json`.

## Software and retained scientific evidence

After a reset, [check the earlier experiments and tool interfaces](collaboration.md#restart-and-review).
The local team pin is `collaboration-notes/NASolve-start-here.md` in the
GitHub workspace. [Check the NAPrep option](drawing-to-coot.md#check-the-triangle-exporter)
before a drawing campaign. NAPrep `c6d4acaf` reproduced both saved 899
layouts. The tag with the same version number lacks the triangle flag.

The W580 integration starts at main `1daaeb4b`. The reviewed evidence
at `4362f10b` adds only the ledger, roadmap, figure and handoff to the
tested runtime. The final guide changes are documentation only. Keep
[earlier comparisons](a2t7-centre-register.md) and the installed replay
in `NASolve:branch-artifacts/willow/2026-12-14-a2t7-centre-001/README.md`.

Birch's maintained [search/template guide](pre-mr-models.md) covers drawing,
measured-donor and physical-strand workflows. Cedar's [completion queue](cif-doctor-completion-queue.md#pipeline-position)
retains the source-preserving chemistry and whole-crystal continuation limits:
QiC's C38/S6G raw sugar restraints remain quarantined; isolated and linked
source-preserving delivery does not qualify its missing crystal continuations.
Alder's [metal scope](metal-restraint-builder.md) remains separate. Preserve the
combined worker-source policies, replacement-base B initialization and explicit
secondary-site exclusions when integrating the next receiver.

## Pine, GUI and Alder handoff

Explicit end/image inspection, paired-window arithmetic, common-image gathering,
saved cut previews and read-only child inspection exist. Native local recovery
components are qualified only in their recorded contexts. A general automatic
router/repair/adopt command remains open.

The W414/W417 offline browser controls passed cut switching, protected/end
focus, disposable preference export/reopen and mobile layout. Human recognition
of a real nick versus a display seam, unresolved physical-copy nick phase and
the persistent edit/recover/refine loop remain separate. No new human UI choice
blocks today's engineering; use an actual two-cut example for that later review.

Pine may gather a whole interacting section, bend/recover under explicit
authority and re-split through its inverse mapping. Coordinate/ADP transport,
complete orbit occupancy and all physical connections must survive. A protected
metal-bearing helix stays intact; local span display is not modification-clear
cut authorization. Metal B/Q/f′/f″ recovery still requires Alder's admitted
nonzero-f″ parent and genuine ordinary child.

<a id="validation-and-compatibility"></a>
<a id="validation-and-scientific-interpretation"></a>
## Evidence and checkout locations

Use repository anchors, not filename search. **NASolve** anchors ignored
`branch-artifacts/willow/`; **ScienceCheckouts** anchors the sibling workspace.
Private models, observations and runs are not committed or authorized for upload.

- [Current experiments](topostitch-roadmap.md#s08) and the next decision
  at `NASolve:branch-artifacts/willow/2026-12-15-3t18-stitch-001/`.
  Earlier controls and team links at `ScienceCheckouts:Linden/2026-12-15_evening/index.html`.
- Current end views: `ScienceCheckouts:Linden/2026-12-09-end-views/index.html`.
- Frame/network measurements: `ScienceCheckouts:Linden/2026-12-09-end-metrics/index.html`.
- 889 chemistry/work: `ScienceCheckouts:Linden/2026-12-09-889-joint-step/index.html`
  and `Linden/2026-12-09-889-work-fit/index.html`.
- 899 controls: `ScienceCheckouts:Linden/2026-12-09-899-two-sided-ends/index.html`
  and `Linden/2026-12-09-899-local-accommodation-rotatable/index.html`;
  new construction: `Linden/2026-12-09-899-restored-nicks/index.html`.
- View the [registered arm examples](pre-mr-models.md#bend-one-physical-drawing-arm)
  and [Pine previews](topostitch-preview.md) before planning a new trial.

The previous handoff at `893d1d1a8aeba174bbeb45b7573ac6cef05f09fe`
records the earlier experiments, controls, artifact locations and release
checks. Use the [periodic evidence](topostitch-periodic.md) for W507–554
and the [drawing-to-Coot guide](drawing-to-coot.md) for the new comparisons.
Keep the original run directories, maps, refusals and order provenance.
External uploads require explicit authorization.

## Remaining demonstrations and work discipline

9Y3B is the later mixed blunt/sticky transfer after the present repair lessons.
Base 2T8 is **8DAG in P6₃**, distinct from 7R96 and the cubic hypothesis.
Keep the 3T18/4T28 drawing-led bend controls, asymmetric 899 distributed motion,
three whole-triangle register siblings, LNA and metal cases in their existing
benchmark gates. No new experiment follows merely from a queued idea.

<a id="generalizer-milestones-and-interruption-boundary"></a>
<a id="restraint-doctor-and-subsequent-roadmap"></a>
<a id="roadmap-after-the-combined-geometry-test"></a>
<a id="optional-geotest-side-trial"></a>
<a id="c111-sticky-end-symmetry-evidence"></a>
Earlier cross-branch links resolve here for continuity: use the
[Cedar completion queue](cif-doctor-completion-queue.md), the
[construct-registration contract](construct-registration.md), or the
[historical source inventory](history/willow-2026-12-09-reassessment.json).
The previous long handoff and every milestone remain in Git at their recorded
source revision. Historical “Next” paragraphs are evidence-time notes; the
current roadmap is the action queue. Follow [collaboration](collaboration.md)
and [AGENTS.md](../AGENTS.md), preserve unrelated work, and stop at the declared
scientific/compute boundary.
