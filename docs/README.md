# NASolve documentation map

Updated **20 December 2026**, unified NASolve. Start with the [user guide](../README.md)
for installed commands and the [current behavior JSON](current-behavior.json) for
command contracts. The [short handoff](development-handoff.md) records ownership,
evidence and the next bounded task. The [TopoStitch descriptor](topostitch.md)
explains the full path; the [audited roadmap](topostitch-roadmap.md) owns open gates.

[Inspect a winding or bend error](paired-motion.md) on saved maps, after
an AutoRefine round or with a separate matched P1 trial.

**Two ways to reach placement.** With a drawing, NASolve can
[build a model from the ordered strands](drawing-to-coot.md#start-a-two-crystal-experiment).
For the [899 training exercise](899-training.md), use `nasolve guide 899`.
For [ordinary checkpoints and end proposals](bench-commands.md), use
`nasolve guide --route bench`. With complete model inputs you can
[start a fresh full-auto campaign](campaign-full-auto.md#start-from-a-model-in-one-command).

With an independent model, [pause the campaign after Phaser](campaign-full-auto.md#review-one-dataset).
For a seven-strand DNA case, [compare the physical cuts](register-doctor.md#review-a-paused-campaign)
and check the ends before proceeding. A local repair stays outside the campaign.

[DOHU from diffraction to a density check](dohu-walkthrough.md) follows
a modified pair from the published W example into one refinement.
Use `nasolve guide --route dohu` for the commands and
[measure the same sugar angle on one map](dohu-walkthrough.md#compare-the-same-sites)
before inspecting the symmetry mates. The viewer uses the
[residue geometry reader](cif-doctor.md#checking-bonds-and-angles-in-the-refined-model)
to identify targets used in the refinement.

[Two 899 crystals, one drawing](../examples/899/README.md) follows the six crossings after an independent duplex search. [Check whether the path closes](duplex-register.md#does-the-path-close) or [count paired positions and make nine cuts](duplex-register.md) before repair. [Rotate their connections and replay the scores](duplex-register.md#which-trial-should-i-repair-first) without running another placement. [Limit the diffraction calculations](duplex-register.md#limit-diffraction-calculations) or [compare how many registers a repair budget covers](duplex-register.md#compare-repair-budgets).

[From a NAPrep drawing to a model in Coot](drawing-to-coot.md) follows the
installed commands from original working data through placement, crystal
contacts, physical strand assignment and a qualified PostMR refinement.
The worked 899 and threefold cases show where the route stops.

[Check a Birch source](birch-source-audit.md) before borrowing a bend.
A local review can withhold an entire family, including descendants.
For a new [restricted drawing campaign](birch-source-audit.md#restrict-a-new-drawing-campaign),
name the permitted originals at the start. Only declared ancestry can be checked.

[Compare a donor and recipient](pre-mr-models.md#compare-a-donor-and-recipient)
opens the side-by-side Birch arm chart from a drawing campaign or from two
named designs. It separates the molecular repeat from the observed crystal images.
Where both strands have an intact sequence match, [borrow a measured
bend](pre-mr-models.md#borrow-a-bend-from-a-measured-segment) and [compare
the complete arm with its straight parent](pre-mr-models.md#compare-two-repeat-searches)
on the same working reflections. After expansion, [compare a coordinate
edit with its numbered placement](pre-mr-models.md#review-a-placed-repeat-after-editing).
Rotate both copies together and follow a contact even after the atoms separate.
Preview [which O3′–P gaps are worth trying](pre-mr-models.md#which-gaps-are-worth-trying)
and see why a fully linked model can still fail before AutoRefine.
Check [how far a backbone atom must move](pre-mr-models.md#could-a-local-repair-reach-with-the-bases-held)
and [which strained bonds would stay fixed](pre-mr-models.md#which-strain-would-a-fixed-model-retain).

[Find a command offline](#find-a-command-offline) by purpose, tool or flag.

**Scientific outcomes.** [Where does the centre strand begin in a2T7?](a2t7-centre-register.md)
follows the strongest negative signal on an occupied phosphorus in 7U3O
across three physical assignments.

**14 December decisions.** [Preserve a tentative placement](drawing-to-coot.md#keep-a-tentative-placement-for-reconstruction),
[check whether a red phosphate belongs at an end](drawing-to-coot.md#decide-whether-a-phosphate-marks-a-cut)
and [inspect the sticky pairs across crystal mates](drawing-to-coot.md#check-the-ends-before-deposition).
[Compare three strand assignments](fixed-track-register.md#compare-all-three-assignments)
on the same placed sites. A [reviewed seed](fixed-track-register.md#use-a-reviewed-comparison)
retains the recorded protections. [Unequal rail lengths and physical
rotations](campaign-model-roadmap.md#rotate-the-strand-assignment-on-fixed-sites)
have separate requirements.

**Try a public case.** [Follow a phosphorus through three strand
assignments](p1-register-walkthrough.md). Reopen a 7U3O seed after moving
it and see why the unequal 9ZYW arms refuse the same operation. This starts
from deposited coordinates and map coefficients. For a search from a
drawing through cut selection for inspection, try [the two 899 crystals](../examples/899/README.md).
For a complete refinement and map inspection, follow [DOHU](dohu-walkthrough.md).
The [end-to-end triangle lesson](campaign-model-roadmap.md#report-style-cli-walkthroughs-queued)
still needs a reproducible repair and refinement step. The [documentation stability gate](collaboration.md#documentation-and-walkthrough-stability)
requires the README/GitHub entry points, guides and affected walkthrough reports
to be updated and tested together before a feature reaches main.

**Paired-end method:** [construction, restored nicks, automatic receiving and
retained alternatives](topostitch.md#paired-end-construction-with-restored-nicks).

W507 demonstrates a useful recovered paired seed. The installed
[W529 preparation and inspection command](topostitch.md#prepare-an-explicit-paired-end-alternative-w529)
reproduces saved 899/3T18 constructions from explicit reviewed windows. Automatic
routing and ordinary publication remain separate; source-bound native recovery
and matched diffraction controls are now recorded below.

The [physical-arm bend](pre-mr-models.md#bend-one-physical-drawing-arm) carries each duplex's register and end groups through a named search-body replacement and a written Phaser pose.
The [whole-body constructor](pre-mr-models.md#build-one-unplaced-triangle-from-its-ordered-strands)
turns an ordered triangle drawing into one unplaced seven-strand search
model and records the steric and covalent tests on its written coordinates.

The [design register plan](register-plan.md) enumerates the possible strand
assignments and centre cuts before a model or map is available.
The [nick and register comparison](nick-register.md) follows each suspect
phosphate through alternative ordered strand assignments in one local viewer.
Its packet includes the signed map samples, fixed-track previews, junctions
and any written seeds.

For a **continuous strand split between crystal copies**, [fit the registered
phosphate](cif-doctor.md#fit-a-verified-cut) with `nasolve autorefine --junctions`.
Use `nasolve guide junctions` to find the capture, fitting and readback steps.
If the link is already fitted but the angle is strained, [compare two
five-cycle fits](cif-doctor.md#regularize-junction-angles) from the same
checkpoint. Neither trial replaces the selected model.

The [phosphate nick catcher](nick-catcher.md) screens a supplied signed
difference map across all modeled nucleotide phosphorus sites. The
[fixed-track register preview](fixed-track-register.md) traces a proposed
5′ cut and duplex assignment against the ordered strands and author coordinates.
Its [coordinate seed](fixed-track-register.md#construct-the-coordinate-seed) carries measured
bases and phosphate bridges onto the proposed cyclic assignment.
The [standard-input constructor](fixed-track-ledger.md#construct-from-standard-inputs)
accepts an assembled model, the original NAPrep drawing or a NASolve layout,
and the target oligo order.
The [strand assessment](register-doctor.md) identifies incomplete paths, sequence
and end-chemistry discrepancies, and design-supported phosphate cuts. It
also checks the written geometry return before proposing the next experiment.

The [centre-recut receiver](centre-recut-recovery.md)
accommodates a changed phosphate bridge and rechecks the writer in Phenix.
The [matched diffraction handoff](centre-recut-diffraction.md) generates
the drawn forces and compares both connected models over four native cycles.
The same receiver can [refine an unchanged PostMR rank](centre-recut-diffraction.md#follow-one-accepted-postmr-placement) using only the stacks within each duplex.

**Unified CLI release:** [PR #33](https://github.com/vecchioni-lab/NASolve/pull/33)
joins the qualified compact worker, [paired-input authoring](topostitch-paired-inputs.md)
and [prepared-source review](prepared-source-review.md) on main. Both installed
command-only paths pass. The released prepared-source preflight runs zero cycles.

The follow-up [numbered REVIEW refinement](prepared-source-review.md#run-and-reopen-a-coordinate-refinement)
uses an admitted prepared-source preflight. [Inspect its final pairs and images](prepared-source-review.md#inspect-the-written-pairs)
without rerunning Phenix. Ordinary AutoRefine dispatch and
automatic transfer of a paired candidate have separate receiving contracts.

The [899-8N donor-shape comparison](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements) records complete matched refinement, the separate directional attenuation tests, local packing limits and the source of the work-only views.

**Density-path diagnostic:** [W544 phase and phosphorus-path controls](topostitch-periodic.md#w544--test-density-support-before-reconstructing-a-phosphate-path)
retain an ambiguous first interval and a conditional F3 direction. Three private
3D views preserve the exact work-only map and path comparisons; no atomic model
or new refinement follows from that diagnostic. The separate
[W545 complete-atom test](topostitch-periodic.md#w545--carry-one-density-informed-phosphate-hypothesis-through-refinement)
now shows partial F3 directional survival and cleared sugar strain through
the released XYZ path, with small mixed R changes and no model adoption.

**Earlier fixed-model normalization:** [W542 normalization and work-only map](topostitch-periodic.md#w542--test-working-observation-normalization-at-a-fixed-899-model)
reproduces the earlier unsaturated .5070 working residual. Normalization alone
adds no fit improvement. Its frozen prediction supplies a plain Fo−Fc map with
1,881 working coefficients and no test observations, loaded explicitly in Coot.
Coordinates and original flags are unchanged; model-derived phases remain a limit.

**Earlier 899 refinement:** [paired-end diffraction and matched phosphate correction](topostitch-periodic.md#w533--test-the-phosphate-repair-through-matched-diffraction)
preserve the first paired interface and recover its remaining cage; the complete
model remains REVIEW. Full ordinary ancestry and deposition qualification are open.
[Fixed-model scale and matched-hand diagnosis](topostitch-periodic.md#w538--compare-the-two-screw-hands-on-identical-working-data)
now separates a modest work/original-test scaling gain from unresolved shape and
processing. The matched fixed-body comparison favors P6₅; it does not prove the
space group or clear the two-lattice processing concern.

**Earlier donor controls:** [W539 solved-donor and whole-carry comparison](topostitch-periodic.md#w539--compare-solved-donors-and-carry-the-repaired-whole-model)
and [W540 archived AF-derived MR](topostitch-periodic.md#w540--place-the-archived-af-derived-shape-on-current-working-data)
retain stronger donor likelihood, incomplete interfaces and a native scale-cap
limit. The original 9N solution reports .1781/.1917; current 8N is a different
crystal. Hazel’s X11-12 P6₁/P6₅ comparison is complete: direct Rwork/Rfree
.2692/.5670 and .2766/.4920 leave both unsolved. Original flags, matched
absence handling, prior test exposure and end gaps remain explicit; the
21/21/12-bp fragment search stopped incomplete at its ten-minute cap.
X11 follow-ups remain queued; the next computational comparison uses existing pruning.

**3T18 finishing:** [all-atom accommodation and independent chemical audit](topostitch-periodic.md#w528--recover-named-phosphate-frames-and-audit-the-written-endpoint)
recover the covalent backbone while retaining the bend and real ends. Residual
paired-base packing and ordinary diffraction remain open; this is not deposition
acceptance or an automatic repair command.

## Current end-repair library

| Control | What the evidence establishes | What remains |
| --- | --- | --- |
| 889 | A paired sticky cap survives bounded native cleanup; a finite sugar/attachment step improves local chemistry while preserving fixed-scale work agreement. | Residual sugar strain and held contacts; ordinary matched refinement and general receiving. |
| 899 | First-interface/F21 repair survives matched diffraction; fixed-coordinate scaling improves the original-test residual. Matched fixed-body MR favors P6₅ over P6₁. | Other interfaces, high global R, processing/shape ambiguity, full prepared-model ancestry and deposition review. The 2↔3 recovery remains refused. |
| 2T7 → 7R96 | Source-defined end views and frame mismatch on a partial duplex placement. | Physical partner/register qualification before a large bend. |
| 2T3 → 7SPL | The shared source card resolves the apparent sequence discrepancy; original partial MR and image ambiguity remain. | A declared collective-rise/declutter construction with full physical coverage. |

The [end/frame report](topostitch-periodic.md#w491--distinguish-end-mismatch-repair-motion-and-complete-routing),
[889 work comparison](topostitch-periodic.md#w503--check-the-local-end-repair-against-one-frozen-working-scale)
and [899 receiving comparison](topostitch-periodic.md#w504--test-both-899-end-attachments-and-their-held-neighbours)
and [flexible return](topostitch-periodic.md#w505--allow-the-original-899-ends-to-accommodate-with-the-arms-held)
and [restored-nick construction](topostitch-periodic.md#w507--construct-a-paired-end-and-relax-the-restored-nicks)
bind their exact models and private illustrated checkouts. Earlier controls and refusals
stay in the evidence ledger, not in a second current queue.

## Mechanics and integration

- **Observe and route:** registered physical ends, exact images, full required-end
  matching and explicit no-connection alternatives. A self image may be a partner;
  duplicated labels do not establish additional physical capacity.
- **Construct and recover:** bounded paired-frame motion is distinct from local
  Phenix chemical recovery. Both retain source limits, all connections and neighbours.
  A strained but consistent construction can be a useful refinement input.
- **Assess and review:** bind the actual scored coordinates, working data and scale;
  compare matched ordinary siblings with original Free membership. Scientific
  adoption and a general unattended repair remain open.
- **Pine representation:** exact common-image gathering/recutting can clarify an
  interface. It cannot move atoms physically, create a nick or repair a gap.
  Installed cut inspection and saved review exist; persistent edit/adopt/refine
  integration remains a separate gate.

![Current Willow/Pine path](figures/willow-pine-timeline.svg)

The [periodic guide and immutable milestone ledger](topostitch-periodic.md),
[preview/API contracts](topostitch-preview.md) and [roadmap evidence](topostitch-roadmap.json)
retain implementation details. Historical dated “Next” paragraphs are not live instructions.

## Find a command offline

Start with `nasolve guide --help` in the intended environment. Earlier 0.2.0
builds can lack the guide. If the command is missing, use `./nasolve guide`
from the reviewed checkout or reinstall that revision and activate its
environment. No dataset or external calculation is needed for the guide.

```sh
nasolve guide
nasolve guide --route repeat
nasolve guide --route trace
nasolve guide --route full-auto
nasolve guide verify-bonds
nasolve guide rotate
nasolve guide workspace
nasolve guide --route bonds --html commands.html
```

Use `nasolve guide --route NAME` with a name from this table.
The guide prints commands and the decisions between them. Only running
the commands carries out the work.

| Route | Use it to |
| --- | --- |
| `dohu` | [Follow a public example](dohu-walkthrough.md) through refinement and a 3D density check. |
| `drawing` | [Build a triangle](pre-mr-models.md#build-one-unplaced-triangle-from-its-ordered-strands) from its physical strands. |
| `campaign` | [Run or reopen a drawing campaign](pre-mr-models.md#run-and-resume-a-drawing-campaign) and [prepare one arm](pre-mr-models.md#prepare-one-repeat-from-a-saved-search) if the crystal permits it. |
| `899` | [Fit the taught register or compare automatic offers](899-training.md). |
| `bench` | [Continue refinement and inspect sticky ends](bench-commands.md). |
| `full-auto` | [Plan with an existing model](campaign-full-auto.md#review-one-dataset) and inspect a paused placement. |
| `birch` | [Compare donor arms](pre-mr-models.md#compare-a-donor-and-recipient) or [test a measured bend](pre-mr-models.md#compare-two-repeat-searches). |
| `repeat` | [Expand a placed arm](pre-mr-models.md#follow-the-strands-across-three-crystal-images) and [check edits](pre-mr-models.md#review-a-placed-repeat-after-editing). |
| `trace` | [Follow six crossings](duplex-register.md#trace-a-written-rank), [check the return image](duplex-register.md#does-the-path-close) and [compare the proposed cuts](duplex-register.md#which-trial-should-i-repair-first) before repair. |
| `register` | [Compare strand assignments](fixed-track-register.md#compare-all-three-assignments) and inspect a phosphate. |
| `ends` | [Inspect sticky ends](sticky-end-chi.md) and review proposed connections. |
| `rank` | [Carry a chosen complete placement into PostMR](drawing-to-coot.md#carry-a-complete-rank-into-refinement). |
| `bonds` | [Check a final bond table or checkpoint](register-doctor.md#check-what-refinement-actually-bonded) or [review both CIFs from an unchanged rank](centre-recut-diffraction.md#review-the-local-files). |

Substitute your own paths and keep the run, rank and crystal image
printed by the live inspection together. The private donor switch
persists on future resumes. Reading or copying an example leaves that setting unchanged.

The guide uses the installed examples even without a source checkout.
To perform the structural checks, install `topology-fit` from the same
[reviewed source](pre-mr-models.md#review-a-placed-repeat-after-editing).
The repeat review needs Gemmi and SciPy. A proposal that invokes Coot or
Phenix also needs that external program. `nasolve check --offline` reports
external tools and can remember discovered paths. Read the Coot result
even if the command succeeds. This check does not test the Python extras.

Open the new HTML file locally. Use the task selector and jump links to
navigate. **Clear** shows the entire catalogue. **Copy** puts one command
on the clipboard or selects the text if local clipboard access is disabled.
The installed page carries the method paths as text. Generate a new page
after upgrading. Existing files are preserved.

Two of the comparison commands also save files directly. Use `--html --out
arms.html` for a local [strand viewer](fixed-track-register.md#compare-all-three-assignments)
or [Birch chart](pre-mr-models.md#compare-a-donor-and-recipient).
Use a separate `--json --out comparison.json` for the strand comparison
a seed can reopen. Keep experimental pages private.

For clickable local methods, run the same renderer inside a source checkout
with Python 3.10 or later.

```sh
mkdir -p branch-artifacts
python3 scripts/render_command_guide.py --out branch-artifacts/commands.html
```

Open the HTML file in a browser. Search for `sticky`, `verify-bonds` or an
input name. Filter by tool or mode to separate inspection from calculation.
Each result shows the example and any command for reopening the result.
Replace the example paths and check the experimental labels before use.
The page starts no scientific jobs.

The [renderer](../scripts/render_command_guide.py) reads the
[workflow list](current-behavior.json) tested by
[the release guide checks](../tests/test_release_guide.py).
It quotes each argument for a POSIX shell. Output paths inside the checkout
link back to the method guides. For a single file to take elsewhere, choose
an output path outside the checkout. It keeps the document names as text.
Give each export a fresh name. A parser check establishes command syntax.
Read the case evidence for the scientific limits of an operation.

## User and contributor reading

- [User guide](../README.md): installed commands, run/view workflows,
  outputs and safeguards.
- [Preparing an X-ray deposition for OneDep](pdb-deposition.md) covers the
  paired Phenix CIFs, Free-R checks, modified components and returned coordinates.
- [Architecture](architecture.md): stable MR, PostMR, refinement, checkpoint
  and provenance contracts.
- [Collaboration](collaboration.md) and [agent contract](../AGENTS.md):
  workspace, Git safety, artifact handling and one-change review; default
  [one-block conditional Git delivery](collaboration.md#git-delivery-and-terminal-handoffs)
  and separate install one-liners.
- [CIF Doctor completion queue](cif-doctor-completion-queue.md): dependency-ordered
  integration, chemistry-transfer, reporting and release jobs, with the C00–C150
  orphan-work audit and explicitly deferred extensions.
- [Development test profiles](collaboration.md#testing-cadence-and-development-profiles):
  focused smoke/chemistry/workflow checks, retained delivery compatibility and
  the unfiltered full gate for roughly weekly main integrations.
- [Changelog](../CHANGELOG.md): changes by implementation date; it does not
  independently authorize experimental chemistry or validate a live run.
- [CIF Doctor human/manuscript overview](cif-doctor-human-overview.md): purpose,
  algorithm/tools, pipeline placement, methods wording and an editable figure.
  Human feature descriptors and their figures are maintained alongside feature
  changes under the [documentation convention](collaboration.md#documentation-roles).

## Active subsystem contracts

| Work area | Read here |
| --- | --- |
| Modified residues, CCD aliases and terminal phosphate | [Modified-component preparation](modified-component-preparation.md), [backbone chemistry](backbone-chemistry.md), [sequence-family targets](sequence-family-targets.md) |
| CIF Doctor runtime and planned extensions | [Human/manuscript overview and figure](cif-doctor-human-overview.md), [commands and implemented scope](cif-doctor.md), [public CCD controls](cif-doctor-ccd-controls.json), [audit methods and review boundaries](cif-restraint-audit-methods.md), [machine-readable implementation map](cif-restraint-doctor-implementation.json) |
| Pair recipes, successful Z:P run, combined four-family native evidence | [Native modified-pair validation](native-modified-pair-live-validation.md) |
| Campaigns and stages | [Campaign architecture](campaigns.md), [planning](campaign-planning.md), [execution](campaign-execution.md), [full-auto recipe](campaign-full-auto.md) |
| Fresh synthetic DNA challenge | [Human overview, recipe, shuttle and evidence limits](synthetic-dna-mechanics-test.md) |
| Other-family model selection and proposed providers | [Campaign model roadmap](campaign-model-roadmap.md), [model compatibility facts](model-compatibility-facts.md) |
| Operational Scout and eventual ASU/Topo surgery | [Construct registration](construct-registration.md), [registration intent](construct-registration-intent.json), [Scout/Topo live checks](construct-registration-live-checks.md) |
| TopoStitch recut and connection repair | [Audited completion roadmap](topostitch-roadmap.md), [design contract](topostitch.md), [development intent](topostitch-intent.json) — [candidate screen](topostitch-backend.md) and [coordinate adapter](topostitch-coordinates.md), [periodic inspector, saved proposals and read-only representative views](topostitch-periodic.md) and [explicit bend previews and offline comparison](topostitch-preview.md); campaign inference, scheme transfer and repair remain planned |
| Future GUI and shared dynamic inspection | [GUI contract](gui.md), [shared 3D inspector](architecture.md#shared-in-app-modeldensity-inspector), [GUI live checks](gui-live-checks.md) |
| Metal-coordination design and intent (check Alder for implementation) | [Metal restraint builder](metal-restraint-builder.md), [development intent](metal-restraint-builder-intent.json) — branch-local design reference |

Implementation-intent JSON is **not** runtime registration authority. Check each subsystem’s audited status and owning branch before treating a design
as implemented or a diagnostic as production qualification.
The [command index](drawing-to-coot.md#find-the-next-command) connects
laboratory decisions to the entry points in this checkout. The
[checked examples](current-behavior.json) use its actual parsers. See each
branch guide for integration status and limits on scientific use. The
[completion queue](cif-doctor-completion-queue.md#pipeline-position) tracks the
remaining Cedar chemistry.

## Older evidence, not an action queue

- [Full-auto native validation checkpoint](full-auto-patch-handoff.md)
  preserves the earlier four-member real Phenix/Coot results. Its old
  implementation/recovery wording is **not** the current next step.
- [History index](history/README.md) preserves earlier failures, handoffs
  and provenance, including verified Git originals and local snapshots from October, and the full November 25 handoff and queue. Read these only for forensic questions.
- [October 1 compatibility redirect](development-handoff-2026-10-01-addendum.md),
  [old DOHU validation](history/validation-dohu.md),
  [old 1AP integration](1ap-phosphate-integration.md) and
  [old Refine Doctor triage](refine-doctor-triage.md) are archived pointers,
  not duplicate sources of live status.

**Status ownership:** completion queue = remaining priorities and acceptance;
handoff = current implementation/validation/publication edge; subsystem contract
and support matrix = actual behavior; evidence ledgers = exact results;
history/Git = how we arrived here. Dated milestone methods and old `Next` paragraphs
are evidence-time snapshots, not additional task queues. Documentation updates
change no scientific data, frozen inputs, user approvals or runtime capability.
