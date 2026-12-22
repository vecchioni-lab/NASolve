# Campaign model, sequence, and recovery roadmap

Status: durable design addendum for the campaign architecture, broader than the
current W/5W6W execution slice. The [development handoff](development-handoff.md)
owns current ordering and validation status; this document is not a second
active work queue.

## Goal

Campaigns must support both closely related construct series and genuinely heterogeneous structure families. NASolve must not assume that every dataset in a campaign differs only by sequence or chemistry. A campaign may contain:

- one search scaffold with many sequence or modified-site variants;
- several related search models with small geometric changes;
- different space groups or copy-number expectations;
- per-dataset models generated externally from sequence/design and imported with
  explicit provider provenance;
- experimentally solved models that later become useful search models for unsolved siblings; or
- mixtures of these cases within one campaign.

The human-facing configuration should stay simple even when the frozen internal record is rich.

## Experimental families and scientific extension boundaries

A campaign groups related experiments; shared sequence is one possible family
relationship, not a required campaign property. Explicit design metadata may
instead identify shared geometry, topology or discrete construction parameters.
Different family types may coexist in a campaign under an applicable project
policy. The current sequential executor remains its narrower implemented slice.

Keep three responsibilities separate:

- experiment definition: declared invariants, variable parameters and explicit
  dataset/thread membership;
- model provision: how candidate coordinates are selected, generated or
  transformed for a member;
- reuse eligibility: what permits an artifact from one member to seed another.

Family membership is not evidence of MR-model compatibility. Sequence-defined
families use explicit chain/residue correspondence; geometry/topology-defined
families may use other reviewed providers and compatibility rules without a
shared sequence or coordinate template. Compact design metadata identifies
intent, not proof that generated coordinates satisfy it.

The immediate sequence-defined case is the W-scaffold chemistry series:
compile a reviewed scaffold sequence and dataset/thread site declarations into
one effective residue target. Using the metal-adapted W reference does not
request metal atoms or validate metal coordination. Watson-Crick-like
proof-of-principle restraint policies and explicit metal-pair hypotheses belong
to distinct reviewed project policies; component identity alone establishes
neither pairing geometry nor metal occupancy.

A separate metal-pair project can later add declared metal-site construction,
coordination candidates, restraints and evidence checks. Existing multi-candidate
budgets and inspection rules apply; the ordinary WC-like path must not silently
become a metal-site inference engine. Broader geometry/topology providers remain
later extensions, not prerequisites for the present sequence-family work.

[Sequence-family target assembly](sequence-family-targets.md) records the
compiler, explicit opt-in standalone AutoMR/PostMR integration, live validation,
dataset-level campaign reference snapshots, and explicit named sequence-thread
binding from root `nasolve-campaign.toml`. Thread sequence/site overlays are
frozen into dataset target intent with dataset overrides retaining higher
precedence. This binding still does not establish search-model compatibility or
cross-dataset model reuse; broader family/model orchestration remains separate.

## Three-orientation asymmetric-triangle check (W93; planned)

Simon requested an opt-in campaign check, tentatively `-checkasym` (spelling and
runtime schema are not implemented). Start strictly **after PostMR and the first
refinement**, from one usable placed, sequence-labelled triangle checkpoint;
compare Orientation 1/2/3: nominal 0, 120 and 240 degree rotations about a
**molecular approximate threefold axis** through a registered pivot. This is not
an assumed crystallographic operation: the public better-resolved control
[7U3O](https://www.rcsb.org/structure/7U3O) is P1 at 3.31 Angstrom. Infer/validate
the pivot and axis from labelled junction/arm correspondence; unequal shapes may
need fitted cyclic placements instead of literal exact 120-degree symmetry.
Preserve sequence labels, strand polarity and arm identity with each rotated
model. A base relabelling alone is not equivalent when shapes differ.

Keep observations, unit cell, indexing/origin and Free-R assignments stationary.
Rotate the molecular coordinates in the crystal Cartesian frame about the pivot,
not the cell origin, and retain exact transforms. Reconstruct a whole motif from
registered ASU pieces if needed before rotation and choose a valid representative
cut afterward. A Pine representative recut leaves the physical crystal unchanged;
this proposed sequence/shape reorientation deliberately tests a different model.
Exact crystallographic duplicates must collapse, but a cyclic sequence permutation
is not a duplicate just because its unlabeled scaffold is similar.

Use three independent immutable siblings from the same source, each with its own
sequence preparation, local placement adjustment, bending/relaxation and matched
refinement. Do not inherit the first candidate's optimized bend. An unrestricted
MR search on three merely pre-rotated input files can recover the same placement
three times. **Do not rerun MR in these siblings.** Retain the placed hypotheses
through bounded local adjustment and matched refinement, then classify converged
duplicates. Resolve independent ASU copies/NCS relationships before deciding
whether to rotate the whole assembly or individual motifs; do not silently turn
three tests into an unbounded 3^N search.

The data frame stays fixed, but model-derived maps must be recomputed per sibling
under matched coefficient/phase/scaling rules. A map phased by the first model is
not independent truth for all three. Freeze resolution/anisotropic selection,
reflection identities, Free-R membership, chemistry, occupancies/ADP policy and
compute budgets before comparison. Validate existing Free-R flags once; if absent,
create one shared audited assignment before branching. Use working-set evidence
for optimization, then one small predeclared Free-R comparison; avoid repeated
Rfree-guided parameter tuning. A tiny delta is not an automatic winner, especially
with a small/correlated test set. Calibrate uncertainty/repeatability on controls.

Campaign desk should show three sibling solutions in a common crystal frame,
arm/sequence labels, their actual per-branch bend, contacts/clashes, Rwork/Rfree,
reflection/test counts, common resolution/mask, local map evidence and all failure
states. Report **favored**, **indistinguishable**, **same final placement** or
**failed/incomparable**. A failed run is not evidence that its orientation is false.
Retain all alternatives for human selection; strong support can justify a ranked
recommendation, not an unconditional correctness claim. Export the matched table
and provenance for a paper, including all tested alternatives.

Pipeline order: existing shared native-policy guard first; S04/S05 geometry and
S06 density/matched-refinement qualification; then this bounded campaign branch
using existing campaign/checkpoint/sequence owners and S07/S08 review. An isolated
comparison can precede broad automatic connection inference but must not claim
S08 completion. No AI/agent runtime dependency is needed. Read-only inventory of
three user-supplied MegaAsym datasets is complete; local anchored hashes and
unresolved model mapping stay in ignored workspace evidence. Two top-level
AlphaFold-labelled models are present. Simon confirmed the available three
examples suffice: the absent third local AlphaFold model is optional follow-up,
not a prerequisite. Bind the actual selected examples and their sequence/motif
mapping before execution. No solve is launched by this planning update. User-authorized future copies
must preserve originals and checksums. Use 7U3O as a blinded known-answer control,
including degraded-resolution and true symmetry-equivalent controls, before the
unresolved data; deposited answers must not guide blind fitting.

### Physical nick as a register control (2 December clarification; planned)

This extends the existing W93 three-orientation feature, not a separate arm-swap
workflow. Simon requests a test of whether the **physical nick** distinguishes
nearly threefold cyclic registers. Rotate the whole chemically defined molecule:
all real strands, sequences, nick locations, terminal phosphates and chemical
identities travel with their atoms. Do not relabel atoms, reassign sequences,
move a nick by recutting, or independently exchange helical parts to create these
three starts. NAPrep remains upstream of the placed-model comparison.

Use one proper rigid rotation about the registered motif axis, together with an
explicit position/origin adjustment **within the measured unit cell**, for each
cyclic start. Keep the observed data and crystal setting fixed. Record rotation,
pivot, translation and source-to-candidate identities; reconstruct a chemically
whole motif first if its ASU representation is split. Resolve the transformed
model's crystal-image contacts in that fixed cell rather than blindly attaching
old image operators to new contacts. This does not invent a covalent bond across
a physical nick.

Create the baseline and two other cyclic starts as three immutable siblings of
the same post-first-refinement parent. Use identical observations, native
settings/restraints and original Free-R membership, with matched opportunities
for placement adjustment, bending and local relaxation. Assess nick-local density
and sugar-phosphate geometry, sticky-end and crossover contacts, packing, complete
geometry and global fit. Permit indistinguishable outcomes; a visually similar
outline or the lowest Rfree alone cannot promote a candidate without supported
chemical and map interpretation. Retain all attempted solutions and failures.

**9ZYW is the nominated upstream-qualified control**, pending binding of the
exact NAPrep source/search evidence before this test. Rowan reports that an
earlier one-body rigid refinement gave the wrong register the lowest Rfree.
In separate-parts trials, two outlines had plausible joins but labelled sugar
RMSDs of 28–29 Å; systematic reassignment gave 112 sugars at 2.10/2.66 Å, while
the highest fixed-coordinate work CC still preferred an incorrect assignment.
These are owner-reported starting-pose/assignment controls. Neither independently
swapped parts nor that earlier rigid fit demonstrates the required **whole-model,
three-orientation matched refinement**. Treat them as controls for false confidence,
not completed acceptance or a blind outcome. Bind their source receipts and
reference-use policy before reusing the reported figures.

**Crystal-frame controls (Rowan, 2 December; saved upstream evidence).** Keep
W93/B08 linked to the [W381 image plan](topostitch.md#independent-leg-assembly-handoff-planned).
A global 0.271 c shift in P6₅ preserves calculated amplitudes to numerical precision;
it cannot by itself identify a physical nick. In 8–8–9 RJS_04-05, the saved
space-group/lattice/polar-origin comparison remains at 39.98 Å labelled RMSD.
The separate proper transformation `(y, x, −z)`, with one common c adjustment,
gives 3.14 Å over 126 C1′ sites. A **true setting change** must re-express hkl and
Free-R assignments together; rotating only the coordinates against fixed hkl is
a **different placement hypothesis**. Preserve strand/nick labels in either case.
The shell-normalised work-CC near-tie (0.365/0.364) leaves that choice unresolved.

The separate 8–8–9 RJS_04-06 collection gives the frozen search model TFZ 14.7,
held-out shell-normalised CC 0.567 versus 0.018 after displacement, and positive
tracks in all three single-helix omit maps. That supports an overall placement,
not a unique nick or screw hand: its P6₁ alternative is within one LLG unit.
For both 8–9–9 collections, 004 has mean I/σ 4.05 and 5.11 despite extinction in
P6₅, but only one and two unmerged observations support those measurements.
Reinspect the spots before changing the group. **Space-group support, geometric
recovery, loop closure and nick/register assignment are separate decisions.**
These controls do not complete the three-sibling refinement benchmark.

**Search prior, not an assignment:** Simon reports similar overall packing for
sequence-symmetric P6₃ and asymmetric P6₁/P6₅ triangles, with both screw hands
observed in the lab. A symmetric neighbour can seed MR; when a junction bends,
a short duplex may be more useful than a complete motif. Preserve strand/nick
identities and require data-supported symmetry plus a common-image contact test
after search. This neither makes the arms equivalent nor establishes connectivity.
The source is the same checkout's `packing-context.html`, pinned in B08.

Local source: `ScienceCheckouts:Rowan/2026-12-02_899-search-model/own-diffraction.html`
and its linked archives; B08 pins the source bytes. Willow checked all 32 payload
hashes in `additional-collections.zip`, without repeating a native calculation.

No execution, CLI activation or ordinary-refinement change is authorized by this
queue entry. It remains behind the geometric/native and matched-refinement gates
above. The maintained machine queue is benchmark B08 in the TopoStitch roadmap;
keep its status planned until the exact three-sibling experiment is qualified.

The existing B08 physical-nick/register queue now also has the
[W393 saved refined-contact diagnostic](topostitch-periodic.md#w393--read-declared-sticky-contacts-on-three-refined-registers).
It reuses historical two-base end declarations, ranks the three saved placements
differently from Rfree, and leaves two sticky edges open even in the smallest
aggregate-distance result. This does not select a register or establish nick
causality. Authoritative overhang/interior-pair roles and local-map review remain
prerequisites; no new MR or refinement run was made.

<a id="rotate-the-strand-assignment-on-fixed-sites-b08-queued"></a>
### Rotate the strand assignment on fixed sites

The question is whether a different reading of the same placed duplexes
gives the intended molecule. The 0°, 120° and 240° labels mean three
cyclic assignments of the drawing to those sites. The parent coordinates
and displacement tensors stay fixed. This comparison is separate from
the matched whole-molecule orientations above. An opposite-face pose
requires a physical placement.

**Available in B08.** [Review all three assignments](fixed-track-register.md#compare-all-three-assignments)
on one complete set of physical sites. Campaign rank review invokes this
check on eligible unchanged assignments. The operator may [replay the
table](fixed-track-register.md#use-a-reviewed-comparison) when writing a
specific resequenced seed. A held fragment placement keeps its previous
decision. No automatic choice, movement or refinement follows.

**Qualification so far.** On 899 G19 the two shifted writers retained the
sugar positions but introduced serious attachment errors. 7U3O retains its
centre phosphate even when the physical cut changes. In expanded 3T16 and
3T18 the three strand graphs coincide only after ignoring the centre cut.
In 9ZYW each nonidentity shift lacks four slots across the unequal 20/21/22
arms. Report the missing addresses and hold. Allowing genuinely unequal
rails to exchange material still requires a coupled reconstruction.

Use these criteria to qualify any further rebuilding step.

1. Keep the identity as a control. Enumerate the two cyclic siblings,
   collapsing exact physical duplicates only after checking the unique
   nick, terminal chemistry and protected sites. A true threefold and
   three unequal P1 arms need different treatment.
2. Repartition both rails together. Account for every physical site once,
   carry 5′→3′ direction, arm lengths, overhangs, every internal junction,
   centre nick, sticky partner and reciprocal image together. Require
   real continuation around a periodic boundary. A missing slot, unmatched
   mate or ambiguous order needs an explicit explanation.
3. Preview every new and lost edge on the unchanged parent. Report retained
   pairs, substitutions, P additions/removals, new gaps, inter-image
   contacts and movement outside each proposed local window. If the cut
   cannot be made on the available sites, retain the placement for a
   separate rebuilding decision. Never stretch a strand to hide a gap.
4. Resequence an eligible child before phasing and qualify the written
   graph and chemistry. Use matched work-map comparisons at old and new
   sites, then equally refined controls with the original Free flags.
   A change of scatterers can change Rfree. Preserve the parent, rejected
   alternatives and the option to leave the register unresolved.

The [machine queue](topostitch-roadmap.json) tracks the remaining B08
work. Retain both unequal-arm and internally repeated controls when
changing the automatic comparison.

## NASolve publication demonstrations

**Requested by Simon, 2026-11-16; downstream planning, not completed results.**
The final NASolve demonstration should combine the following cases. This is the
shared publication shortlist; subsystem ledgers retain implementation and exact
validation authority. Audit this list when selecting final datasets and again
before preparing figures, so planned capabilities do not become reported results.

| ID | Demonstration | Scientific question and required comparison | Current planning state |
| --- | --- | --- | --- |
| PUB01 | **A2T7 rotation** | Can three intact orientations after MR and first refinement distinguish the sequence and shape placement? Retain 0°, 120° and 240°, with independent relaxation, matched observations and Free flags, and an explicit outcome for each hypothesis. Do not repeat MR for rotated siblings. | The [a2T7 result for 7U3O](a2t7-centre-register.md) tests reassignment on fixed sites from the known structure. The intact orientation control remains open. Bind an independent search body, first-refined parent, axis and motif correspondence before that experiment. |
| PUB02 | **ASU recuts combined with bending** | Demonstrate how Pine/TopoStitch chooses a useful representation across the periodic crystal and repairs physical misalignment. Prove the pure recut's coordinate/scattering equivalence separately, then assess bending against density, contacts, geometry and matched refinement. Show the original, proposed and completed states with immutable lineage in Campaign desk. | Development example: the [3T18 workflow and same-target geometry audit](topostitch-periodic.md#w528--recover-named-phosphate-frames-and-audit-the-written-endpoint), with an illustrated MR-to-recovery methods figure, and [W529 installed preparation](topostitch-periodic.md#w529--install-explicit-paired-template-preparation-and-cold-inspection). Retain as exemplary method figures; paired-base packing, ordinary diffraction and final publication qualification remain open under the [TopoStitch/Pine milestones](topostitch-roadmap.md). A representation change alone is not physical improvement. |
| PUB03 | **Standard test data, including DOHU** | Establish the ordinary end-to-end baseline across the existing test panel, with reproducible inputs, stage/checkpoint outcomes and final crystallographic evidence. | The [DOHU walkthrough](dohu-walkthrough.md) reaches a current refinement and local inspection. Reconcile it with prior tests and select the remaining panel before freezing comparisons. |
| PUB04 | **Metal data** | Demonstrate metal-aware chemistry/coordination and the supporting crystallographic evidence alongside the ordinary workflow. Keep component geometry, metal-site/occupancy hypotheses and evidence for the actual metal distinct. | Hazel supplied the seven-case shortlist below on 2026-11-16. These are known-positive examples with separate readiness gates; no current case is claimed as a publication-ready blind automated solve. |
| PUB05 | **Maximally fragmented ASU refinement** | Compare a readable ASU, predeclared 2-or-3-nucleotide blocks and one whole nucleotide per distinct symmetry/lattice image. Prove the same periodic structure before matched refinement; compare common-frame geometry, maps and R statistics. Distinguish preserved computational-frame operation from direct all-seam native refinement. | Planned, not run; requested 2026-11-25. B11 follows scoped P03 mixed-image output, P04 complete chemistry and P05 restart gates, with P06 comparative audit. Later [Hg-image and LNA extensions](topostitch.md#chemistry-extensions-hg-and-lna-planned) test Alder/Cedar chemistry. Metal recovery is deferred until Alder supports a nonzero-f″ case and qualified B/occupancy/f″ recovery/identifiability; query Hazel then. Fixed-zero-f″ FT_Hg is not selected; LNA readiness pending. [Protocol and figure plan](topostitch.md#maximally-fragmented-asu-refinement-stress-test-planned); no invented nicks, independent fragment TLS groups or displacement-recovery claim. |

### Report-style CLI walkthroughs (queued)

**Requested by Simon, 11 December 2026, after the unified release push.** Build
a small teaching series beyond the README, using the evening report's laboratory
explanations, pasteable commands, annotated outputs and linked 3D/density views.
The [P1 register exercise](p1-register-walkthrough.md) starts with two
public coordinate models and deposited coefficients. It covers the
installed strand, map and interface readers, a new seed, relocation and
a refusal. The [DOHU walkthrough](dohu-walkthrough.md)
now covers the ordinary path from raw example inputs through the
first saved refinement and its inspection.

**W575 · what the installed guide now covers.** Start with
[`nasolve guide`](README.md#find-a-command-offline). The repeat route
continues a saved rank through the full image and a strand review.
The [two bond readers](register-doctor.md#check-what-refinement-actually-bonded)
reopen either a standalone model, order and final geometry table or a
registered refinement child. These examples cover inspection and refusal.

**W576 · [a real threefold batch](pre-mr-models.md#prepare-one-repeat-from-a-saved-search).**
A zero search budget still let Coot build the 186-nucleotide 3T18 design.
Both manual commands ran from the prepared dataset. The new installed
command recovered all eight files for the 62-site repeat from the
relocated campaign alone. All 1,909 work rows and 99 measured test
assignments matched. Changing one working bin failed the optional source
check. Retain the explicit 899 negative and the older unmeasured record
as distinct controls. Neither 3T18 preparation ran a search.

**W577 · [one named refinement on its own map](dohu-walkthrough.md#compare-the-same-sites).**
`nasolve guide --route dohu` follows the four released inputs. The W
catalogue supplied C:G. The current installation built 1AP and OHU.
The known result supports the measurement and review path. The maps
include the original test observations. The sugar still needs inspection.
Keep this case separate from the threefold chemistry hold.

**W578 · [Measure both models](dohu-walkthrough.md#compare-the-same-sites).**
The same two or three atoms give a distance or angle in each model.
The final geometry table supplies the target when a residue matches.
Use the wider view for the flanking phosphates. A prepared-source
review still needs its own image and geometry records.

**W579 · [Inspect the written pairs](prepared-source-review.md#inspect-the-written-pairs).**
For a prepared refinement, `--pair-geometry` shows each declared pair,
the second site's crystal image and the deviation from its targets.
The 899 capture covers two A/F pairs and four flanking pairs.
Whole-model covalent geometry still requires a separate verified table.

**W580 · [Review a paused placement](register-doctor.md#review-a-paused-campaign).**
On 899-9N, both the four-cycle G19 model and the automatic Phaser
placement allowed a local G2 recut. Both recovered the G18→19 join.
All three sticky interfaces remained open. [Local inspection](centre-recut-diffraction.md#review-the-local-files)
also held the original G19 files for annotation review. Resolve the
sample order independently before attributing a cut to the mount.

**Later candidate examples include 3T16 and 7R96.** Review existing evidence before choosing.
The registered 3T16 measured-donor experiment currently ends at partial placement;
its full preparation/refinement comparison remains open. The 7R96 data and
reference are already inventoried, but W418/419's reference-guided bend and
work-only scores are not an ordinary end-to-end solve. Neither becomes an easy
teaching example solely from its name. Prefer the case that completes a modest,
repeatable installed workflow without agent-only glue or unresolved major repair.
Reuse [template/transfer evidence](#select-measured-mr-templates-from-a-drawing)
and [7R96 observation authority](topostitch-periodic.md#w419--compare-the-bent-seed-with-rigid-controls-on-working-amplitudes).

The [899 exercise](../examples/899/README.md) now takes a drawing through
placement, a comparison of physical strand assignments and inspection of
the unrefined cuts. The next step is to carry a chosen assignment through
repair, refinement and inspection using the installed commands.

The first triangle walkthrough should cover input acquisition and installation, design or
related-library search model, MR, supported PostMR/chemistry preparation,
refinement, and inspection of density, geometry and original Free-R results.
Each stop explains **what the user has, the command to run, what should appear,
what to inspect and how to proceed or understand a refusal**. State expected
runtime and numerical variability rather than promising identical R values.
Declare the search model and the role of the deposited solution: a known-solution
replay must not be described as an independent solve, and a held reference must
stay closed until the declared comparison.

Later chapters can introduce Pine image/ASU inspection and a bounded topology or
geometry repair using installed pieces where they are needed. Do not force an
unnecessary repair into the introductory example. A prepared-source zero-cycle
review is not yet an ordinary refinement child; any chapter crossing that
boundary waits for the actual public receiving/execution path to qualify.

Acceptance requires a fresh installed, command-only replay by someone without
chat context or private runners; documented Phenix/Coot dependencies; exact
public model/data provenance and original flags; complete input-authoring steps;
inspectable immutable outputs and at least one actionable refusal. Reopen any
claimed portable artifacts after relocation with their original location
unavailable. Keep the editable report/graphics beside the commands and show a
clear supported path through the installed components, with optional advanced
chapters separated. The [standing CLI gate](collaboration.md#cli-usability-before-merging-to-main)
applies. The first case is DOHU. The final clean-room replay, wider panel and publication scope remain open.

**Maintenance gate, clarified 12 December 2026:** once released, these walkthroughs
must stay in step with the README, GitHub landing-page links and documentation.
Every affected feature merge must update and test their installed commands,
expected outputs, rendered figures, links and viewer/reopening steps for new and
returning users. Record the checked release and walkthrough versions under the
[documentation stability gate](collaboration.md#documentation-and-walkthrough-stability).
Keep sealed historical results separate from the maintained teaching version.

#### Shorter commands with the same checks (planned)

Keep the full command available and show its resolved inputs. Distinguish
the [active run](collaboration.md#active-workspace) from the [saved drawing
folder](fixed-track-ledger.md#rotate-a-saved-assignment). The latter is
already supported by `nasolve-register-construct --current`.

First, print the next command for the verified campaign result and the
selected checkpoint. Then reduce repeated run and site arguments in
CIF Doctor, residue geometry and the density viewer. Resolve a literal
checkpoint ID and stop if a bookmark shadows it. A paused placement may
have a model but no refinement checkpoint. Keep that case separate.
For a register comparison, preserve protected sites, the chosen cut,
the exact writer and the verified image of the entire end. Never guess
from file age or silently replace a missing selection.

Test the concise and explicit forms on the same moved inputs. Require
identical scientific records, unchanged sources and the same refusals for
stale workspaces, ambiguous choices, protected sites and edited files.
No hidden launch, publication, dataset selection or activation.

#### A compact solve record (prototype)

The local teaching study maps 15 figures and 24 viewers to 13 questions.
Six examples cover the two 899 construction routes, persistence of
sticky contacts, a withheld terminal pair in 1BNA, DOHU density, ASU
junctions in 5LNA and an FT–Hg constellation. Keep the prototypes for a
later reporting pass as the solve logic develops. The ordinary reader
distinguishes the selected checkpoint from the refinement being inspected.
Automatic generation of all six studies is pending.

Use measured targets, refined values and signed discrepancies. Separate
a contact distance, a complete pair and a whole interface under one
image. For metal sites keep the ordered vertex of every angle and show
competing atoms. Use the same projection for constellations and the same
camera for 3D comparisons. A withheld-coordinate test cannot stand in for
a diffraction solution. Preserve gaps in the history and display an
unmeasured check explicitly.

A five-step strip can show input, search, assembly, refinement and
inspection. Keep each step to its chosen file, one recorded reason, a
metric with units and a link to alternatives. Show the original data
partition, source crystal and any exposure of test reflections. Compare
the same named sites across steps with a rotator and dotted distance
lines. Offer the full command and its evidence on demand.

Generate a short offline page from verified campaign and checkpoint
records. Lead with the last written model and its actual status. Step
through attempted models, skips, named decisions and before/after rotators
on the same sites and camera. Open maps and method details on demand.
Show missing evidence as unmeasured. Quote the recorded reason or the
scientist’s own note. Leave interpretation to the scientist. Test the
same page on a stopped campaign and a successful control after relocation.

### Metal-case shortlist

Hazel checked the local `examples/TestSets/Metals/` inventory and current metal
ledgers on 2026-11-16. These are logical dataset identifiers; bind the exact
observations, sequences, models and checksummed dataset anchors when freezing
the final demonstration. **F means 2-thio-dT (component DF), not fluorine.**

| Dataset ID | Demonstration role | Existing evidence and remaining gate |
| --- | --- | --- |
| **FT_Hg** | Single-Hg F:T coordination baseline and geometry/occupancy/anomalous-response comparison. | Fresh MR-to-refinement/f″ rehearsal exists. DF effective bond-order/chemistry discrepancies and the geometry/R trade-off remain; qualify source chemistry and rerun matched controls. |
| **FF_AuAg** | Mixed Au/Ag identity, alternative site counts/occupancies and ambiguous extra-site adjudication. | Fresh rehearsal exists. Four AutoSol sites do not establish four metals or their identities; compare fewer-site/alternate-occupancy recipes with matched maps/f″ and qualified DF chemistry. |
| **7CCA_Ag4** | Unresolved four-Ag cluster versus a single density proxy; explicit cluster topology and aggregate response. | Proxy/four-site diagnostic branches and map inspection exist, but no accepted cluster solve. Poor Rfree/mixed-sign f″ and a reference-versus-data wavelength/cell mismatch remain to resolve. |
| **7CCA_Ag6** | Nonplanar six-Ag cluster and aggregate counting when individual atoms are unresolved. | Reference inventory/geometry is inspected; no qualified end-to-end metal solve. Expected wavelength-dependent response is calculated, not a recovered fitted f″ result. |
| **FF_3Ag** | Three-metal F:F pair versus fewer-site or alternative geometry hypotheses. | Reflections and three-Ag reference are inventoried; qualified source chemistry and a matched fresh end-to-end demonstration remain pending. |
| **iCiU_Ag** | Covalent iodine anchors alongside free Ag, preserving background anomalous scatterers. | Two-I/one-Ag reference is inventoried; the full qualified pipeline remains pending. Preserve iodine in the model/scattering context when assessing the Ag site. |
| **PP_Hg** | Two-Hg PDU:PDU slip geometry, competing donor assignments and explicit ambiguous outcomes. | Metal-free PDU refinement/inspection exists. Component preparation advanced in Cedar C333; C334 retains terminal-angle REVIEW. No qualified two-Hg slip geometry or Hg occupancy/f″ result is established. |

The metal methods/evidence owners are Alder's
[metal screen](https://github.com/vecchioni-lab/NASolve/blob/9a1b2ceb9cceb667fcc6c7daf09914aa3782a53c/docs/metal-screen.md)
and [anomalous doctor](https://github.com/vecchioni-lab/NASolve/blob/9a1b2ceb9cceb667fcc6c7daf09914aa3782a53c/docs/metal-anomalous-doctor.md)
at the inspected `9a1b2ce` snapshot. The newer PDU component evidence is Cedar
[C333](https://github.com/vecchioni-lab/NASolve/commit/340bda128612836c2c8558f76ff62913fd4b2e60)
and [C334](https://github.com/vecchioni-lab/NASolve/commit/a79a5db0012eb53941bf1dc1d1101af9d305cce1),
which supersede the older component-preparation status without establishing Hg
inference. These cross-branch receipts are not a tested combined build.

Suggested figure progression is single metal → mixed identity/ambiguous sites →
covalent-heavy-atom control → unresolved clusters; FF_3Ag and PP_Hg add count and
geometry challenges. Final membership should follow qualified outcomes and
retain informative failures/ambiguity. Use held-out solved coordinates for
comparison rather than solution seeds. Qualify component chemistry first;
retain the metal contracts' B/occupancy/f″ calibration, actual wavelength,
original FreeR_flag, phase/stage provenance and competing recipes. Cluster
aggregate response is not automatically an integer atom count. These positive
examples need matched no-metal/incorrect-recipe controls before supporting
specificity or a reliable no-metal decision.

For each selected case, retain the dataset/model/sequence binding, software and
native-tool versions, numbered runs and checkpoints, the tested alternatives,
Rwork/Rfree with resolution and reflection/test counts, and the relevant local
map/geometry evidence and human interpretation. Use the same audited Free-R
assignment for matched alternatives; no repeated Rfree-guided tuning. Record
negative/ambiguous outcomes as well as improvements. Local numerical recovery
controls such as W98 are development evidence, not substitutes for these final
scientific demonstrations. This note starts no jobs and publishes no datasets.

## Three scientific state layers

For sequence and chemistry, NASolve should reason in three layers.

### 1. Search-model state

This is what the actual MR model contains. It is the lowest-authority starting state and must be recorded exactly. It may have a different sequence from the intended construct and may lack chemistry that PostMR is expected to install.

The search model is not silently edited before Phaser merely to resemble the target construct. Differences are recorded and reconciled after MR unless a reviewed MR-model-generation policy says otherwise.

### 2. Frame/reference state

A frame or model-family recipe may provide a reference sequence and other expected scaffold properties. This describes the baseline construct family, not necessarily the literal sequence of every search-model PDB.

For a shared family, the campaign may optionally provide a campaign-level reference sequence. A dataset may override it. Neither is mandatory for campaigns whose datasets use unrelated models.

Reference-sequence information is strongly recommended where available because it enables model validation, explicit mutation planning, and later deposition checks.

### 3. Dataset target state

This is the authoritative intended construct for one dataset. It may be assembled from:

- a dataset sequence;
- an inherited campaign/reference sequence;
- explicit site mutations;
- modified-residue identities;
- terminal chemistry such as 5-prime phosphate;
- backbone chemistry declarations; and
- other reviewed site-specific chemistry.

Ordinary sequence and explicit site chemistry are one authority layer. When both address the same site, the explicit site declaration wins because it contains more chemical information.

NASolve should compile these inputs into one effective target before PostMR and then execute only the delta between the actual MR model and that effective target. It should not blindly mutate through several intermediate sequence layers.

Every overridden value remains visible in provenance, for example:

```text
MR model: DA
frame/reference: DA
dataset sequence: DG
explicit site chemistry: 1AP
effective PostMR target: 1AP
```

## Simple human-facing sequence input

The common case should require almost no path configuration.

A dataset directory may contain a conventionally named sequence file, discovered automatically. A campaign may also declare a shared/reference sequence for a family of datasets. Dataset sequence input overrides the inherited campaign/reference sequence.

The exact filename and syntax remain to be finalized, but users should not normally need to point each campaign entry at a text file. Large campaigns can be organized by ordinary external scripting rather than turning NASolve into a file-management system.

Chain-labelled sequence is preferred in the durable schema. Existing unlabeled frame resources such as `MR_frames/5W6W/seq_base.txt` may remain provenance inputs, but a reviewed preset should resolve them to explicit chain identities before execution.

## Sequence comparison policy

Before Phaser, NASolve compares a selected search model against a complete
explicit residue target when one is available and records:

- chain inventory and residue IDs;
- literal residue identities;
- missing or unexpected sites;
- exact identity mismatches and the winning target source layer; and
- whether a mismatch is expected to be corrected after MR.

This comparison is now implemented for complete explicit targets and frozen as
run-local provenance. It deliberately does not infer a complete target from a
filename, an unlabeled frame sequence, family membership, or a related model.
A residue-identity mismatch is not automatically a bad MR model. A model may be
a valid scaffold with the wrong construct sequence. Missing/extra sites remain
a stronger correspondence error and are not silently aligned or renumbered.

`expected_postmr_correction` is descriptive target intent, not proof that the
mutation route is supported. PostMR continues to validate and apply the
authoritative target only after MR succeeds.

## Construct registration and ASU representation

Literal `CHAIN:RESID` correspondence is not sufficient for real crystallographic
models. Equivalent constructs may use different chain labels, numbering,
chain splits, ASU cuts, symmetry mates or copy counts. NASolve should therefore
reason in **logical construct coordinates** and register each coordinate
realization onto that construct.

The detailed design lives in
[construct registration and the Registration Net](construct-registration.md).

The planned flow deliberately avoids expensive coordinate surgery before it is
needed:

```text
logical construct manifest
        -> AutoMR Registration Scout (cheap, non-mutating)
        -> ordinary MR when the candidate is plausible
        -> authoritative ASU Registration on the MR solution
        -> PostMR logical-site chemistry
```

A successful MR solution is often the most useful coordinate registry. NASolve
should therefore try preserved plausible candidates before investing heavily in
recutting/mutating them.

If MR fails, or a reviewed representation problem is already known, MR
Doctor/AutoMR may create a bounded **Registration/Recut Rescue** candidate:
split/join/relabel chains, materialize an equivalent crystallographic cut,
adjust a reviewed sticky-end/boundary representation, or apply explicitly
reviewed boundary chemistry. The source model remains immutable and every
transform receives its own manifest/checksum.

A normal W run should take the fast path: identity-like registration, complete
single copy, no user interaction.

Guided mode becomes appropriate when registration itself is crystallographically
interesting: alternative cuts, unexpected multiplicity, partial copies, or
non-equivalent mappings. These decisions are frozen as provenance and rendered
through a simple interactive **Registration Net**, with Coot remaining the
coordinate editor.

For explicitly declared periodic self-assembling frameworks, a separate
**Topo Net** extension of Registration Net is planned. Topo Net reasons over a
periodic molecular graph and lets the user preview symmetry-aware ASU reslicing,
chain split/join/relabel/renumber operations, representation seams ("false
nicks"), true chemical nicks, and newly exposed sticky ends before any
coordinates are changed. Framework mode is opt-in user/campaign intent, never a
guess from coordinates.

A representation seam is not a chemical nick: the coordinate serialization may
break the chain at the ASU boundary while logical phosphodiester continuity
persists through a symmetry operation. Continuation-phosphate intent must remain
internal-backbone chemistry and must not be mistaken for an ordinary free
5-prime terminus merely because a new coordinate chain starts there.

Materialization remains downstream of the preview: exact symmetry transforms
and chain operations are recorded in an immutable manifest, Coot performs the
coordinate surgery/local repair, and Phenix audits the resulting geometry.
[Registered symmetry links](cif-doctor.md#fit-a-verified-cut) can carry full
phosphate restraints when explicitly requested on the correct checkpoint.
Automatic partner assignment and single-residue Coot RSR repair still
require separate validation.

### Topology-informed automation

The working umbrella for this future layer is **topology-informed automation**.
Topology may inform candidate generation, junction/net hypotheses, recutting,
repair choices, refinement diagnostics and branch comparison, but it does not
override chemistry, diffraction evidence, fail-closed registration policy or
expert review. This label is intentionally weaker than "topology-authoritative"
automation.

For the first Topo Net generation, model the problem explicitly as **3-D DNA
lattice tessellation under crystallographic symmetry**, rather than trying to
solve generic crystallographic topology. Keep four layers distinct:

```text
full input strands / synthesis intent
        -> tile hypothesis
        -> observed periodic crystal graph
        -> ASU serialization
```

The tile hypothesis is normally declared but may be reconstructed from full
strand lists and the solved periodic graph. It may also become `EMERGENT` when
the observed structure cannot be represented faithfully by the declared tile,
or `UNRESOLVED` when several non-equivalent finite decompositions remain. ASU
multiplicity must not redefine the tile: for example, a P4_132 ASU containing
two copies of a triangular tile should report two realized copies while
retaining the triangle as the tile hypothesis.

Full synthesized strand lists are higher-authority design evidence than ASU
chain fragments, but they are still experimental intent rather than a command
to nature. The periodic structure may omit a declared strand, use unexpected
copy numbers/stoichiometry, or realize a more abstract assembly. Those
disagreements must remain visible rather than being repaired by inference.

Tile sequence/design sheets should therefore preserve **intended per-strand
stoichiometry** explicitly. They should also support repeat-bearing/root
strands with an optional declared internal repeat order and repeated-domain
ranges. Intended strand copies per tile and internal repeat order are separate
dimensions and neither is an observed-crystal invariant.

The net finder should be repeat-aware. When a root/center strand with repeated
domains is declared, preserve that annotation directly. When it is not
declared, candidate repeats may be detected only as descriptive hypotheses and
must not force a mapping from low-complexity sequence alone. The periodic graph
should record residue/domain coverage, observed repeat phases when
distinguishable, and the number of crystallographic symmetry/unit-cell steps
needed for the repeat phase to return to itself.

This supports long-period/frustrated cases in which local lattice symmetry and
the designed repeat order do not coincide. A known lab-style fivefold
repeat-bearing object in a fourfold/screw lattice closed its repeat phase only
after twenty unit-cell steps; the correct description is a long topological
closure, not a stoichiometry error. Likewise, an intended incomplete triangle
may crystallize as a cuboctahedral emergent assembly whose root-strand use no
longer obeys the declared tile copy model. Partial use of one strand must also
be representable at residue/repeat-domain level rather than only as
present/absent.

Junctions should become explicit tile/topology records rather than being
reconstructed from incidental ASU chain adjacency. Their primitive identity is
a local directed-backbone passage/connection, not a fixed arm count; four-,
six- or eight-arm neighborhoods are derived context. A declared junction may
retain its strand/residue membership, routing, true nicks/termini, sticky ends,
optional coaxial pairing/stacking expectations and root/repeat roles even when
crystallographic symmetry slices that junction across ASU fragments. Undeclared
junctions may be proposed from the periodic graph only as provenance-rich
candidates until uniquely supported or user-confirmed; false/packing candidates
must remain rejectable.

Topo Net should also remain open as a persistent checkpoint workbench. Surgery,
optional Coot repair and a bounded Refine action should each create immutable
children and return their results to the same GUI rather than forcing the user
through repeated terminal/Coot setup cycles. The first refine action should
reuse a short ordinary audited AutoRefine path; local-selection refinement is a
later validation problem.

This reveals a broader GUI seam rather than a Topo-only one. NASolve already
has an immutable checkpoint graph; a generic **model-tree / checkpoint-tree
view** should render that lineage for ordinary work as well. It should show MR,
PostMR, AutoSol, refinement chains, Doctor siblings, manual imports, topology
surgery and later re-MR-from-refined-model branches in one traversable graph.
Important models can be pinned as comparison panels, long runs of repetitive
refines can collapse, and any eligible historical node can become an explicit
new branch source without deleting descendants. Topo Net should embed this same
graph component rather than inventing its own history model.

The full GUI shell is specified in [the GUI design contract](gui.md): one main
window with Navigator / Workspace / Inspector / Activity drawer, optional
Campaign -> Design -> Dataset -> Run scientific hierarchy, semantic
color+shape status tokens, root/recent-workspace selection, current-versus-viewed
separation, and a capability-driven action/Inspector/view registry. Existing CLI
operations should become GUI actions through backend descriptors so future
NASolve features normally register into the shell instead of forcing layout
redesign.

The GUI should keep diagnostics compact by default: current checkpoint,
Rwork/Rfree, refinement state and a local-warning indicator. Selecting a
residue, seam or junction should populate focused Phenix bond/angle outliers,
phosphate connectivity/clashes, base-plane and sugar/backbone geometry,
reviewed pairing/stacking deviations, mutation/registration state and later
reviewed residue-density metrics. Diagnostic selections should round-trip to
the same atoms in Coot.

A future bounded **Topo Surgeon/Doctor** should sit between Topo Net preview and
expert manual repair. It may try a small immutable budget of reviewed local
materialization/mutation/Coot-repair variants, compare local Phenix geometry,
phosphate/clash behavior, base planes, stacking/pair restraints and unintended
coordinate motion, and retain every attempt. If no candidate passes hard
chemical gates, the expected fallback is to open the exact seam in Coot for an
expert user, then import the manually repaired PDB as a provenance-rich
checkpoint.

## Mirroring

`mirror = true` remains the simple human-facing D/L chirality switch.

Mirroring is orthogonal to sequence and chemistry. It changes the chirality of the selected search scaffold before Phaser; it does not itself change the intended sequence, modified-residue identity, terminal chemistry, or dataset target.

Configuration precedence remains dataset-specific: a dataset may override a campaign or preset mirror default in either direction.

## Model-provider hierarchy

Campaigns must not assume one catalogue model for all datasets. A dataset may obtain its MR candidate from a reviewed model provider. The first provider seam is now implemented: standard-frame runs can use the ordinary reviewed catalogue selection or one explicit forced PDB from the dataset/frame catalogue while retaining the same frame policy.

Provider classes include:

- fixed reviewed catalogue model (implemented);
- explicit dataset/frame-catalogue model override (implemented);
- bounded catalogue/model library;
- campaign-shared model;
- externally generated/imported model with explicit provider provenance;
- model generated or transformed from a reviewed crystallographic template; and
- model promoted from a solved sibling dataset by Campaign Doctor.

The 3T18 one-base register controls retain all seven physical sequences. Three matched cycles give the same Rwork for the original and later stitch. The shifted model has lower Rfree on 99 test reflections and more local geometry outliers. Keep both in review and measure the proposed crossover in its actual crystal image. The reusable crossover trace, base reconstruction and checkpoint measurements belong in the common NASolve package. Pine and Willow can call the installed PreMR commands with their physical strands and register packet. [Register controls](pre-mr-models.md#resequence-a-moved-crossover).

NAPrep prepares AlphaFold inputs and verifies returned predictions. NASolve consumes the handoff and owns local construction or selection for diffraction. Birch reads the drawing register, resolves physical 5′ ends, builds duplexes, and can trim and resequence a fully measured canonical DNA neighbour. Whole-model searches on matched work reflections recovered the known strand register below rank one. Five-cycle refinement of a separate model assembled from duplexes retained six crossover bonds, while a substantial discrepancy remained within the duplexes. Birch keeps alternatives with their parent model and maps, derives a work set from original Free R flags, and measures individual body placements and their declared crossing endpoints in the written crystal image. The chosen whole-model rank now enters a fresh ordinary run with the original measured amplitudes and test-bin convention. In 9ZYW the two prediction ranks and three measured-neighbour ranks each received one matched refinement. The lowest Rfree marked the correct register in the prediction pair; the measured-neighbour trio gave its lowest Rfree to a different arm. Willow’s three controlled whole-model rotations and assessment of the physical nick remain a separate milestone. A separate coupled motion needs to retain the physical joins. Pine/Willow owns the independent review of contacts, register and crystal images after placement. Terminal extension needs its own measured-parent and end-chemistry controls. The available routes also work on linear strands and duplexes. [Model preparation and ownership](pre-mr-models.md).

Every provider must record the source model, any supplied sequence, provider
version or identity, transformation, checksums, and the exact model submitted
to Phaser. Missing independent sequence evidence must remain explicit.

Different datasets in one campaign may use different providers.

For a duplex-like arm, retain measured-neighbour and drawing-derived placement alternatives through the same working-data comparison. When a chemically accounted bend improves that fit, carry the repaired unperturbed control through the same ordinary treatment. Qualification of an automatic fallback still needs a transfer dataset, a verified physical route and a retained unresolved outcome when data or chemistry cannot distinguish the candidates. [Source choice and bend checks](pre-mr-models.md#choosing-a-duplex-and-testing-a-bend).

### Automatic MR recovery across a campaign

**Keep 899-9N first until the automated solve is reproducible.**
Use the [two-crystal example](../examples/899/README.md) to start from the drawing alone. The
two-dataset drawing campaign placed the 9N G2 duplexes on 2,228 working
reflections with 136 withheld. TFZ-equivalent 11.1 and LLG 164 left
12 chain labels, 13 continuous fragments and only 113 of 119 intended
steps. [Trace the junctions](duplex-register.md) on both rails with
`premr trace`. The installed command can now reconstruct 126 sites in
seven ordered strands, including all six crossovers. The two tied 9N
assignments need separate consideration. Pass the verified assignment,
both outer tips per arm and all six backbone connections to guided
repair of a complete target. Keep the source, its image and its physical
predecessor for each nucleotide. Test the new handoff against both
assignments, then run four or five matched Phenix cycles. Compare
common working reflections while keeping the original test assignments.
In this placement H22 follows L21. Do not join H4 to H22 across the
numbering gap. Preserve the physical nick. Require an independent
campaign replay through the end contacts, chemistry, maps and refinement
before calling this solved. The historical 8CS1 hand build is a comparison
only.

**Before repair.** [Limit work correlations](duplex-register.md#limit-diffraction-calculations)
only when prioritizing reach. Keep the full order as a control. Compare
the same number of actual repair offers, charging alternative labels
and ties. Track early misses separately for core placement, both directed
junctions, physical ends and chemical labels. Challenge the selected
order on a new design with its whole source family excluded. A sliding
junction fit on ideal duplexes still needs evidence of improvement on
actual placements before it can change the default.

**Test an early stop after repair.** Use `--score-work` and
[compare the versioned orders](duplex-register.md#which-trial-should-i-repair-first)
with the complete set of repaired trials. Record how many labelled assignments
each physical cut represents. Follow up disagreements between sequence labels
under matched treatment before testing a stopping rule. After
four or five matched Phenix cycles, Rwork below 0.30 prompts a pause
to inspect phosphate density, incoming bonds, angles and handedness.
Keep all remaining cuts available. Measure time to the first usable
construction and any better alternatives missed by stopping there.
The first nine put their eventual lowest Rwork seventh by initial
correlation. No trial reached 0.30 across the 31 distinct G2 assignments.
Keep a diverse order and test the stopping rule on another crystal before
saving compute by omitting alternatives.

**Inspect a difficult junction before escalating.** The [two-passage view](duplex-register.md#if-the-cut-is-ambiguous)
records the oxygen contacts before repair and shows which distinct assignments
lead on each measure. Next, follow those same sites from the ideal drawing
through regularization and matched fits. Check both backbone paths, the
physical nick, chirality and phosphate order. If density warrants a local
rebuild, mask the suspect centre and fit the flanking phosphates in a
single frame. Test a sham rebuild, release the temporary restraints and
compare scale and chemistry on matching work rows. Reserve a split and
restitch for an unresolved path. This rescue sequence is experimental.

**Test a bend after placement.** If two end interfaces have consistent
partners and crystal images, try bending the remaining arm while
preserving the supported contacts. Compare with the unchanged model
under matched repair and refinement. Release the trial contacts and
inspect all three interfaces, both rails, stacking, torsions, phosphate
geometry, difference density and common working amplitudes. Keep this
separate from bending an unplaced search model with `bend-body`.

**Control for a local repair.** A later drawing assignment had two whole
interfaces within 5.50 Å, with competing contacts. In a local trial,
adding the distant B2/C1 pair to the five nearer pairs gave 14/14
distances in range after release, compared with 12/14 for five pairs.
Rwork remained above 0.51 and C1 remained syn. This tested the tips only.
For a whole-arm test, verify the two proposed anchors against the drawing
and density, keep the unchanged and tip-only controls and release the
temporary restraints before comparing fit.

**Next integration priority · 17 December 2026.** Simon’s requested order
for triangle searches is below. Use the first compatible source. Record why
a source is missing, incompatible, already tried or unsuccessful, then move
on. Keep the original candidate and its result available for comparison.

| Try in this order | What changes |
| --- | --- |
| 1. AlphaFold | If available, try a compatible prediction first. Verify the ordered chains, ends, modifications, ASU content and parent. Distinguish confidence from displacement parameters. |
| 2. Birch model | Start with an eligible intact model of the target. A motif card alone supplies no coordinates. |
| 3. Birch duplexes | Separate a compatible model into registered arms. Keep each arm’s measured shape and record its parent. |
| 4. Ideal duplexes | Build independent canonical duplexes from the drawing and ordered strands in Coot. Try an identical set of arms only once. |
| 5. Bent duplexes | Test a bounded set of turns in both directions against the same working reflections. Keep the straight control. |
| 6. Related Birch structures | Use strand topology, paired tracts, junctions and end chemistry to shortlist measured neighbours. Try a compatible whole model, individual arms or just the shape on the target sequence. |
| 7. Another dataset in this campaign | Park the unsolved member, finish the others, and retry once per newly eligible, independent donor. A suitable refined checkpoint can precede deposition. |

**After a promising placement.** Preserve alternative written ranks and
the chosen hand. Check the physical ASU, complete strand order, crystal
mates and register. Allow a bounded Phenix trial on a plausible but strained
fit. The manual 899 route also motivates refining separate duplexes before
gathering their crystal copies, rethreading the physical strands and repairing
the crossovers. A drawing-built connected model is an additional control.
A local cut change can restore a bond without moving the sticky ends.

**Drawing-supported pairing.** The [χ reader](sticky-end-chi.md#which-drawn-pairs-are-worth-trying)
can flag a trial for a declared pair through 5.5 Å, or farther beside
a measured neighbour in the same image. Next connect the actual Birch
or TopoStitch drawing and ordered physical sites to the repair. Check the
installed NARestraints run guesser for context and use its canonical pair
recipes. Distinguish its base-centre search from individual donor–acceptor
distances. Inspect χ, competing faces and stacking on both rails. Carry
a strongly supported but poorly placed base into a separate bounded Cedar
and Phenix repair even if one distance is very long. Retain a control.

Release the temporary inter-image terms and compare the two results with
the same refinement settings, working reflections and original Free flags.
Finish four or five matched Phenix macrocycles with Cedar checks before
assessing an Rwork cost, including on the G1 rebuild. Its earlier four-cycle
release retained 13/14 end distances in range for each repair. Rwork
rose from 0.2978 in the untreated control to 0.3004 and 0.3011 on common
indices. Keep both for review. This comparison does not establish which
centre order was mounted.

Keep signed density and geometry before and after. Persistent negative
difference density after repair, damaged neighbours or a rise from a
previously good Rwork through 0.30 should keep the trial out of automatic
use. Report the change, common observations and scale warnings. A small
crossing warrants inspection. Preserve the trial for diagnosis. Never
choose the repair on Rfree or confuse this window with a backbone gap.

**When the repair crosses an ASU boundary.** Try the existing explicit
[P1 construction](pre-mr-models.md#which-strain-would-a-fixed-model-retain)
in the actual cell. Keep the true opening and label every site by its
source image. Compare geometry alone to the same movements guided by
working-data density. Keep all copies of one observation in the same
partition. Check the unaveraged cell first, then return through the actual
operators and check the written model against the original symmetry,
working data and all neighbours. Keep a divergent return for inspection.
An isolation box supplies no measured lattice evidence.

**When to stop.** Check installed Phenix capabilities first. Bound the
number of new searches, refinement cycles and retries. A tool failure or
unverified shutdown needs recovery. A failed fit can advance to the next
eligible method. Retain promising candidates with local defects for matched
refinement. Confirm the intended base edges and stacking, all true links,
packing, density and residuals on common data before acceptance. Keep
original Free flags out of search and selection and disclose prior exposure.

**First paired test.** Keep 899-9N and 899-8N independent initially.
Separate G1, G19 and G2 hypotheses from evidence of what was mounted.
Test any 9N → 8N rescue as a new search using the 8N order and observations.
Record donor provenance and any review needed for reuse. Exclude the same
crystal, reciprocal reuse of a descendant, or a hidden solution in a
library. Rwork can nominate a trial, but cannot authorize adoption.

**Current boundary.** [Full auto](campaign-full-auto.md) freezes a supplied
model. The [drawing workflow](drawing-to-coot.md) can already try a connected
model after its duplexes. [Donor suggestions](pre-mr-models.md#consider-a-reviewed-model-from-another-crystal)
require separate review. Combining these into one resumable search with
the order above remains planned. Preserve both existing workflows.

### Select measured MR templates from a drawing

**Current collection and transfer evidence.** Birch now reads the local 18-card tertiary-chirality collection. 3T17 and 2T7 can serve as measured donors for other targets. A straight, drawing-built duplex stays in each first comparison. In the 3T13 and 3T16 tests both target structures were excluded during selection and their coordinate files stayed closed until all 23 returned placements were frozen. At 3T13, straight-duplex rank 3 traced 168 sugars at 2.92 Å RMS in the crystal frame. The largest of six crossover gaps was 6.42 Å. At 3T16, rank 2 from the 3T17 donor reached 2.30 Å with a 7.18 Å gap. The closest drawing-only rank was 26.14 Å. These are partial placements. Those initial searches measured placement alone. Later 3T13 experiments compared matched complete and partial refinements. The 3T16 refinement comparison remains open. [Joining and recutting measured donors](pre-mr-models.md#join-and-recut-a-measured-donor-before-mr). The family shares ancestry. Add a separate DXL test after the triangle panel. [Library and lookup](pre-mr-models.md#look-up-a-local-triangle-template) · [DXL drawing](#a-double-crossover-search-model-from-a-drawing)

In the related base 2T8 control (8DAG), the drawing and both measured donors supplied the same 19 target pairs. The 2T7 donor placed 114 sugars within 3.22 Å RMS at rank 2. The closest straight-duplex rank was 9.17 Å away. The strongest native 2T6 rank was 43.11 Å away and its worst crossover gap was 41.73 Å. All 11 returned poses were frozen before this comparison. Prior curation had exposed 8DAG, so 2T8 is a known-reference control. The five deposited reflection blocks use three different test-bin labels; excluding the union left 880 measured work amplitudes. These comparisons concern the placed duplex. A subsequent 40-placement 2T8 comparison included donor twisting and prejoining. Ordinary refinement of these 2T8 siblings remains open.

In the 3T18 development experiment, the measured 20-pair stem with two four-pair wings and the equal-mass 28-pair duplex gave stem-axis discrepancies of 1.03° and 3.99° against 8SJS after the placements were frozen. The long duplex gave the lower squared working amplitude residual. The winged drawing-only model was much less accurate. Wing orientation therefore needs its own matched control before reuse elsewhere.

**Queued junction construction.** Start with both covalently closed, target-sequenced Birch crossover frames. Overlay the measured duplex, then compare the two labelled terminal pair frames after anchoring only one end. Separate axial phase, tilt, transverse displacement and rise. If the endpoints permit it, distribute deformation across complete internal base pairs while retaining both true crossover tetrahedra. Recut the same long duplex and wing, and compare against the untreated measured donor. A single rigid overlay and an unchanged cut would leave the search shape unchanged. A distinct local Coot pull followed by release and the existing pairing/stacking refinement could test a manually steered join. Both constructions await a separately bound experiment.

**Proposed experiment.** Can a target drawing identify a solved neighbour whose measured arm shape improves molecular replacement? In the 3T18 development case, 3T17 supplied the shape of a duplex whose bases were rebuilt for 3T18. On the same working data the measured rank 1 and drawing rank 3 gave squared amplitude residuals of 0.184 and 0.294. Their 186 labelled C1′ sites lay 3.69 and 6.65 Å RMS from deposited 3T18 in the crystal frame. The latter measurement is retrospective. The donor was already known to the investigators. [Measured and drawing-derived duplexes](pre-mr-models.md#choosing-a-duplex-and-testing-a-bend) · [3T17](https://www.rcsb.org/structure/8SJR) · [3T18](https://www.rcsb.org/structure/8SJS)

#### Place the intact 3T17 crossover in 3T18

**Measured crossover probe, 3T17 → 3T18.** The ordinary 62-nt donor X preserved the measured 1.61 Å crossover bonds. Rank one placed their two representative midpoints 1.60 and 0.93 Å from deposited 3T18 in one crystal-frame comparison on 60 conserved rod sugars. The two strands at the mid-duplex cut were 8.88 and 3.75 Å apart. A paired stitch and one geometry-only Phenix cycle closed them to 1.619 and 1.604 Å with every base and C1′ fixed. The complete-cell working amplitude residual improved from 0.5007 to 0.4880. The largest atom shift exceeded both declared limits and one held exterior contact remained at 0.73 Å. This is local closure of the **17-pair donor**.

**Transfer to the 18-pair target.** Keeping the junctions and actual centre nick fixed gave three sequence-optimal partial registers with identical scattering over 176 nt. A separate complete construction redistributed the donor frames over all 87 target pairs and rebuilt 52 bases. All six crossovers remained at 1.614–1.615 Å, while backbone joins elsewhere spanned 0.71–5.85 Å. A fresh search of one physical target X gave a 26.1° mismatch at the duplex cut and 7.41 / 2.16 Å strand gaps, compared with 36.8° for the donor. The two top MR orientations differ by only 1.44°. At the same scale on all 1,909 working reflections, the searched donor and target Xs gave amplitude residuals of 0.5006 and 0.5076. The three physical target Xs differ around the true nick. A single search body represents one of those geometries.

**Next repair.** Keep the measured crossover chemically intact while allowing the adjoining duplex frames to move in the crystal. Compare that construction with the untreated X using both strand attachments, true centre-strand nick, paired-base geometry and neighbouring molecules. The fixed endpoints of target D20–25 already span 23.38 Å over five steps. They require at least one 4.68 Å pair-centre separation along any connecting path. A new whole-triangle diffraction comparison needs a target-register model with credible backbone and packing. The local rotatable report, source models and complete measurement record are indexed under `NASolve:branch-artifacts/birch/2026-12-09-ordinary-donor-x`. [Cut and place a protected crossover](pre-mr-models.md#use-a-duplex-or-a-protected-crossover-slice-in-ordinary-automr)

**Local test at the centre-strand nick.** The D8–25 span measures 53.81 Å in the intact target rebuild and 55.15 Å in deposited 3T18. The midpoint of the two pairs flanking the real G54/G1 nick lies 8.38 Å closer to D8 along the rebuilt arm. Try allowing these two pairs and the adjoining sugars to redistribute the duplex length while the crossovers stay intact. Use the measured donor, target drawing and working data to construct the trial. Reserve the deposited separation for retrospective comparison.

**Crystallographer’s assessment.** Simon regards this as a successful placement experiment. Using a measured neighbouring duplex to establish the orientation and then accommodating the arms follows the approach he used to solve 3T18 by hand. The target crossover gives a credible anchor for repair. The target backbone and its packing still need testing.

**Which model to reopen.** Open `ScienceCheckouts:Rowan/2026-12-09_ordinary-donor-x/index.html`. **Ordinary X → After Phenix** follows the 17-pair 3T17 donor. **Target sequence → 186 nt · whole** shows all 87 target pairs. One position per arm moves from the short strand to the centre, changing 6/17/6 to 5/18/6 while the rods stay at 31 nt. **186 nt · X pieces** shows the target in the donor X placements. **Fresh X search** shows the placement from searching one rebuilt target X. The deposit overlays use crystal symmetry and a common polar origin. The 6.31 Å reference supplies a retrospective comparison.

**How to read the residual.** The donor’s 0.5007 → 0.4880 is the change in the working amplitude R factor with the same four resolution-shell scales, B = 20 Å² and occupancy 1. Phenix moved the backbone using geometry alone. All 143 original test reflections remained outside this comparison. A matched target refinement is still needed to measure Rfree.

**Where to resume.** In the whole target, G53→G54 is a 5.85 Å covalent join beside the intended G54/G1 break. At nine of ten joins across D20–25 and G49–54, the two sugar anchors are farther apart than the four reference bonds can reach. Give the nick-flanking pairs and their attached sugars room to move, then inspect both strand attachments, base pairing, phosphate geometry and crystal neighbours. For the external sticky ends, Linden’s 899 trial built both partners together, restored both real 5′ hydroxyls before Phenix and retained five pairing contacts at 2.71–2.87 Å. Transfer that approach after the 899 and related end tests. Its performance on the 3T18 ends remains open. The crossover measurements and exact models are indexed in `NASolve:branch-artifacts/birch/2026-12-09-ordinary-donor-x/README.md`. The end-repair control is in `ScienceCheckouts:Linden/2026-12-09-899-restored-nicks/index.html`.

#### Comparing measured templates

1. **Choose donors from the drawing.** Pair each solved entry with its drawing, physical 5′→3′ strands, crossover partners, true nicks and the crystal images needed to reconstruct the molecule. Compare the order and direction of crossings along corresponding arms, the base-pair counts between them, then the lengths out to the sticky ends. Preserve alternate arm assignments when the drawing permits them. Record handedness when known and allow a locally compatible duplex to contribute even if the whole donor differs. Sequence identity can wait during retrieval. Sugar chemistry, missing residues, lattice packing and sequence-dependent bending affect how much measured shape will transfer. Keep a small set of geometrically distinct donors and show the reasons for their ranking. [Drawing-campaign controls](#asymmetric-drawing-campaign-and-fana-controls)

2. **Compare shapes from the same parent.** Keep the drawing-built duplex as a control. Thread the target sequences onto the mapped sites and rebuild changed bases. From each chosen measured parent, compare a long duplex, a crossover X and a long duplex bearing short wings. A 24-bp duplex with two 4-bp wings is one proposed test where the drawing supports it. The wings might distinguish helix roll or polarity while preserving the long duplex signal. Errors in their angle could instead worsen placement. Count each included atom once and keep the same whole-target scattering composition. Try the intact triangle when its arm assignments and junction geometry can be carried through to the target. A Pine cut changes the search boundary. Moving a physical crossover also changes pairing partners. In the measured 3T18 construction, a donor short-strand site became centre-strand G30 in the target. Use Birch’s existing strand trace and Coot base reconstruction for a supported one-base change, and account explicitly for any missing or extra paired sites. Preserve the target’s true ends throughout. [Resequence a moved crossover](pre-mr-models.md#resequence-a-moved-crossover)

3. **Let the target crystal test the placement.** Remove the donor’s crystal pose. Search in the target cell or, for a coherent whole molecule, determine its orientation and position using target symmetry and working diffraction, then trim to one scattering ASU in place. Freeze the donor list, cuts, search budget and progression criteria before scoring. Compare written ranks by work fit, unique physical coverage and packing. Assess support for an omitted wing or neighbouring arm using the same omission and map treatment. Freeze a shortlist on working data. Give those models matched restrained refinement and compare them on the same original Free R set. Record junction geometry and sticky-end agreement separately. Several close junctions can merit refinement at 6.31 Å. Restraints can restore good bond lengths in different registers, so retain a tie when paired test residuals, partner geometry and map evidence cannot distinguish them. [Fixed-coordinate model phases](pre-mr-models.md#phase-a-triangle-that-is-already-placed) · [Matched register checks](pre-mr-models.md#resequence-a-moved-crossover)

**Transfer and distribution.** First test whether a frozen ranking retrieves a useful neighbour on another target, withholding its coordinates and all models derived from them until retrospective assessment. Compare against the drawing-only route at the same total search budget. Record failures and ties as well as successes. A subsequent family-withheld test measures how the method behaves without a close relative. F234 is a possible asymmetric challenge with two-, three- and four-turn edges in P1 at 7.24 Å. Judge any proposed change against its drawing and original diffraction. If no placement survives, record unresolved MR and consider independent phasing, including anomalous data from a suitable heavy-atom derivative. A distributable starting library could pair public, redistribution-cleared structures with reviewed design descriptions and citations. Private structures and drawings remain local. [F234 deposition](https://www.rcsb.org/structure/7U41)

A fixed-orientation test of every written placement measured how far one shared translation can bring all six crossover partners together. For the straight 3T13 rank 4, two slides of 3.46 and 2.24 Å put both symmetry-unique O3′–P distances at 1.61 Å. The fixed-scale working amplitude residual worsened from 0.4486 to 0.4908 and 0.4794 on the same 1,012 working reflections. The number of intramolecular contacts below 2.2 Å rose from 15 to 51 and 42, and every crossover phosphorus remained outside its four oxygens. This gives a direct reason to test local backbone repair with the supported arm held. The 84 original test indices stayed withheld. See the local Rowan checkout `2026-12-09_placed-duplex-translations/3t13` for both rotatable junctions and the study of all 34 placements.

#### Curate variants under each parent design

**Available in the local collection.** The original 18 drawings sit alongside 28 augmented records, 67 junction-shift designs, 26 blunt-end designs and 10 MegaAsym records. Use the symmetric and asymmetric tabs to distinguish molecular designs. The 2T8 parent keeps the base 8DAG and the distinct 4/7 Mg and Ca crystal forms 9NPV and 9OSM. In the augmented study, 7U43 and 7U45 are the measured hybrids H334 and H344. The linker-only attempts and the two unsuccessful H234 hybrid preparations have their own records. Base 2T5 (8SZ5) and 3T15 (8SJP) are open in the crystal and can still supply duplex fragments. [Augmented architectures](https://doi.org/10.1002/adma.202206876) · [Topology-based lattice engineering](https://doi.org/10.26434/chemrxiv-2025-r17k1/v2) · [Local Birch Design Library](pre-mr-models.md#look-up-a-local-triangle-template)

**Next curation pass.** Trace each newly proposed donor through its full paper strand register, ends, physical crossovers, and common crystal images. Attach further variants to their parent, distinguish aliases from independent crystal forms, and record which parts each preparation can donate. For an asymmetric model this includes the assignment of all three arms. Keep closure specific to the accession. A retrospective structure can reveal a useful duplex even when the full triangle remains unresolved. Freeze the transfer test with the target and all target-derived models excluded before searching.

### Design-first triangle search bodies and the locked 3T17 control

When a long duplex has credible support and its crossing appears displaced, compare a spatial move with a literal change of crossover register. The latter now has an experimental-strand trace, Coot reconstruction and local coordinate checks. In 3T18, held duplexes place different bases opposite one another after a one-step shift. The later stitch can reconnect in periodic geometry and enter ordinary refinement, while the earlier trial reverses named phosphate oxygens. Retain competing sequence-compatible models on another dataset when its working density supports them. Compare matched returns on the original Free R membership and inspect sugar attachments, base contacts and phosphate order before selecting a register. [Trace the strands and resequence them](pre-mr-models.md#resequence-a-moved-crossover).

The 3T18 development control now exercises three alternatives through Birch. Compare straight and explicitly pre-bent drawing slices at every written MR rank, calculate work-only model phases at an independently oriented ASU, or pass a placed molecule and a local bridge into matched ordinary refinement. Use the same work observations and scattering composition to compare searches. Keep the original Free R assignments for refinement. Rank placements using the measured diffraction and assess physical strand continuity, phosphate geometry and packing separately. A junction-centred cut or shorter duplex can also supply a complementary placement when the labelled overlap agrees and adds new physical sites in one crystal frame. For disjoint bodies compare the actual joint-placement register, packing and coverage. Use the native search-stage record to identify duplicated placements when Phaser permutes the submitted order. These outcomes are dataset-specific. A general work-map-guided bend or fragment-assembly policy still needs a control with independently located arm directions, followed by a second design and matched recovery. [Search and bridge controls](pre-mr-models.md#try-a-bend-before-searching)

**End-to-end benchmark from the paper drawing and mutation card to a refined locked triangle.** NAPrep reads the Figure 1 design and the verified experimental strands. PreMR starts with ideal duplex fragments built from sequence alone. Use the drawn pairing and junctions to choose search fragments, place them by molecular replacement, and use Pine's slicing or assembly where needed. Cedar supplies the locked-residue chemistry during construction and refinement. The final model must account for the intended strands, crossovers and physical ends, support the placement on the target diffraction data, and retain the requested locked sugars, base pairs, stacks and phosphate geometry through ordinary Phenix refinement. Assess local maps, geometry and the original Free R set together. Reserve the solved target coordinates for the final comparison. Start with 3LNA, then repeat with 5LNA. The historical Cedar work repaired already placed 3LNA and 5LNA coordinates through OneDep. Their original deposition files already contain ACL/A1C3T and ATL. No end-to-end search from unmodified 3T17 was demonstrated in that work. [Historical repair evidence](pdb-deposition.md#what-the-locked-dna-depositions-established).

**First completed stages.** The published drawing and target polymer declarations gave 186 physical sites, 87 Watson–Crick pairs and six covalent crossings between arms. Coot built the canonical duplexes. Before consulting the historical target coordinates, Birch searched one 62-site arm and measured all six crossings through one finite threefold generator. None of the three written ideal-arm ranks connected the strands. A separate trial could bring all six distances near a phosphodiester bond length while introducing severe inter-arm clashes. The historical structure independently supports the drawn topology. The private checkout keeps the coordinate-free searches, subsequent known-shape controls and original Free R indices distinct. [Current commands and limitations](pre-mr-models.md#follow-the-strands-across-three-crystal-images).

1. NAPrep exports the whole physical design and records the optional triangle mode. Verify the target oligos, real ends, interfaces and modification card. Figure 1 gives the design vocabulary. The archived supplement’s sequence table on page 3 lists the parent 14-, 31- and 51-nt oligos. In 8SJR, C and A followed by D match the two shorter oligos exactly. The 51-mer matches three copies of B at three equally good starts 17 nucleotides apart. The canonical sequences of the original locked targets differ from the parent at 3 sites on the 14-mer, 11 on the 31-mer and 8 per centre repeat even at the best corresponding phase. Use the experimental oligos and the modification card to build these targets. For a coordinate-free replay, the original polymer sequence declarations already identify the locked sites on the 31-mer. Their physical numbering is 4, 19 and 29 for 3LNA, with sites 14 and 22 added in 5LNA. Site 4 is ACL/A1C3T and the others are ATL. This assignment was extracted without reading atom positions. The local checkout at `ScienceCheckouts:Rowan/2026-12-03-ranked-refinement/locked-strand-intent.json` records the original chain addresses and source hashes. An independently supplied order provides a separate design-input control. The easier coordinate-start test belongs to [Cedar Q11](https://github.com/vecchioni-lab/NASolve/blob/cedar/docs/cif-doctor-completion-queue.md#mutate-the-measured-3t17-parent-to-locked-dna). Only that test takes 8SJR coordinates as input. Compare the target’s canonical bases as well as its locked sites. [Engineering tertiary chirality](https://doi.org/10.1073/pnas.2321992121) · [8SJR](https://www.rcsb.org/structure/8SJR).
2. Infer repeated regions from the design **before** supplying a crystal setting. Preserve the full strand graph. Apply Pine's reviewed cut to a distinct search PDB, binding every retained position and continuation to the parent and each intended copy. A representation boundary carries its internal phosphate chemistry. Re-expand the slice to verify site ownership, strand identity, crossover geometry and the mutation register. Reuse Pine and Willow’s planned blind [8D93/3GBI cut benchmark](construct-registration.md#blind-topology-surgery-validation) and [8D93](https://www.rcsb.org/structure/8D93) to test a sequence-symmetric centre with one physical nick whose crystal image can be unresolved. Retain all equivalent labels. A deliberately distinguished strand or modification supplies the negative control. The drawing can list three unique oligos with copy counts or seven physical strands. Explicitly expand the former before evaluating the current seven-strand handoff. Keep the identity of each physical copy. Willow B01 assessed real 8D93 phosphate geometry with native Phenix, B02 covered MR preflight, and B04 retains the blind recut and its same-crystal scattering check. [Willow benchmark register](https://github.com/vecchioni-lab/NASolve/blob/c0cfe1b288e0fda963573de1ee8e677451199ffc/docs/topostitch-roadmap.md#benchmark-register).
3. Vary the assumed lattice for the same drawing. The proposed repeat and mapping must stay identical. The diffraction setting governs placements, crystal mates and scattering per asymmetric unit. In 8SJR the 62 modelled sites generate a 186-site triangle under three deposited assembly operations. 9Y3B has two blunt interfaces and one sticky interface in C222₁. Its seven-strand deposited assembly uses the identity operator. Check its own drawing before treating search cores as interchangeable; preserve each interface and place as many independent bodies as the experiment requires. [9Y3B](https://www.rcsb.org/structure/9Y3B).
4. Carry the modification card by physical site to the chosen representation. Include separate Coot construction and Cedar/NARestraints/ReadySet checks for each locked cage, glycosidic attachment, base pair/stack and both flanking phosphodiesters. Compare a canonical-body-then-mutate control with the modified starting body when supported. Inspect both sides of each symmetry cut, including OP1/OP2 and the absence of OP3 on continuous phosphodiesters.
5. Search work reflections from each original experiment, preserve every Free R assignment and compare viable orientations with matched refinement. Keep the deposited LNA coordinates out of construction, selection and restraint tuning. At the end, compare them in one consistent crystal frame and assess each locked site, phosphate junction and the held-out fit. Score construction, placement and survival after refinement separately. The representative and paired-core searches and the whole-arm crossover measurements are implemented. In a separate local construction test, the explicitly rebuilt canonical molecule retained all six crossovers through a geometry-only Phenix cycle. The whole canonical molecule also retained all six crossovers in a local working-data diffraction cycle with the true strand ends. Comparing the returned models in the original R3 setting favoured the duplex orientation previously selected on working data. Birch has now carried all nine specified locks through a local geometry and working-diffraction cycle, checked both flanking links at each site and scored frozen coordinates on the original test set. The predicted-arm route separately distinguishes a strong but disconnected placement from a drawing-consistent one. Transfer to 5LNA has now been observed using the registered canonical prediction arm, the fifteen-lock mutation card and the second crystal’s original work and Free R flags. The six initially compressed or extended crossover bonds survived repair and one diffraction macrocycle. The refined candidate agrees with the observed 9ZS1 sugar trace to 1.20 Å. A separate 5LNA model built from the drawing and ideal duplexes retained all 179 phosphodiesters and fifteen locks after one diffraction cycle. Its sugar trace remained 5.16 Å from 9ZS1 in one rigid fit. Independent arm fits point to a whole-duplex rotation and would open all six crossovers. A coupled construction using the 5LNA working data to choose the arm rotation kept all six crossing bonds and improved the retrospective whole-molecule sugar fit to 3.52 Å. Its working diffraction residual changed little and 24 intended pair contacts remained longer than 3.6 Å. Ordinary AutoMR subsequently placed a balanced drawing-built crossover slice on the 5LNA working data. A more distant cut from the locks missed the crystal placement. Two explicit symmetry phosphodiesters remained active through three further ordinary canonical cycles. The next comparison asks whether the five actual locks retain their chemistry and gain local density through the same receiving path. Keep the original Free R flags and inspect both pair contacts and junctions. [Search and native refinement evidence](pre-mr-models.md#use-a-duplex-or-a-protected-crossover-slice-in-ordinary-automr). The chosen finite orbit can now be exported as explicitly numbered physical strands. The mmCIF keeps the measured coordinates and the report records the crossover gaps and removal of any extra phosphate at a physical 5′ hydroxyl. [Physical repeat export](pre-mr-models.md#inspect-one-placed-repeat-as-a-physical-molecule). More distant goals include recovering off-site 3LNA pairs and integrating joint placement into ordinary refinement. [5LNA comparison](pre-mr-models.md#can-the-registered-arm-transfer-to-the-independent-5lna-crystal). [Canonical diffraction controls](pre-mr-models.md#can-a-drawing-built-triangle-fit-the-working-diffraction-data) · [Locked model and Free R evidence](pre-mr-models.md#refining-the-drawing-built-locked-3t17-model).

**5LNA diffraction checkpoint, 4 December.** A drawing-derived crossover slice places in ordinary AutoMR. An installed run carried its two registered image bonds through an ordinary canonical refinement. A separately checked mixed mmCIF kept the five target locks per repeat through three diffraction cycles. For ordinary mixed-coordinate intake, use the 1,275-atom coordinate block, both ordered restraint dictionaries and the same experimentally flagged observations. Check the 62 target-site identities, including A1C3T in full, before and after native preparation. Require independent readback of the five cage-bearing residues, both actual symmetry bond forces and neighbouring contacts. Keep a dictionary-only file as the negative import control. Once this succeeds, run the matched three-cycle comparison and inspect the remaining local contacts and maps. The held reference is an assessment input. [Matched models, omit density and limitations](pre-mr-models.md#what-reaches-ordinary-refinement-and-how-well-do-the-locks-fit)

### Asymmetric drawing campaign and FANA controls

**Queue agreed 4 December 2026.** Finish the current locked-triangle handoff first. The following three experiments have different inputs and completion criteria. Record each in the lab experiment index by source drawing or crystal, physical card, model parent, exact program revision, settings, outcome and next unresolved question. Keep a failed attempt and its unmodified parent retrievable.

1. **Mixed FANA/DNA structures for the paper.** Inventory every nearly solved structure with its own placed model, measured reflections, original Free R assignments and refinement dictionaries. Mark each FANA sugar and each DNA metal pair on the actual strands. Start the repair in checked PostMR/Cedar. Verify fluorine attachment and sugar hand, incoming and outgoing phosphodiesters, neighbouring pair planes, stacking, close contacts and local density against the original. Alder owns the declared coordination model and donor geometry when present. Pine owns image placement and the protection of the metal-bearing duplex. Use the starting coordinate model and coordination geometry as a control and record justified changes. Deliver before/after coordinates, maps and fit per crystal. The paper can use this route independently of the drawing benchmark. [Cedar FANA queue](cif-doctor-completion-queue.md#experimental-fanadna-crystals)
2. **Design-first searches and the unsolved all-FANA dataset.** After a mixed crystal has a checked result, withhold that result and build siblings from its drawing, explicit FANA mutation card and any independently documented metal/donor assignment. Compare an intact canonical search body with one carrying supported shape-changing chemistry. Include a safe junction slice only where its physical flanks and paired neighbours permit it. Preserve which atoms, including a metal, actually contributed to each search. The all-FANA crystal is a separate blind test. Use its own sequence, sugar configuration, termini, diffraction data and Free R flags. A measured relevant duplex or a chemically qualified FANA duplex can seed the search. A single fluorinated substitution on a DNA host does not establish the geometry of an all-FANA helix. If the chemistry-aware model fails, reuse the frozen canonical body, restore the target chemistry after placement and run matched downstream recovery. Keep every result, including a partial placement or an unsolved crystal.
3. **Asymmetric 2026 drawing campaign, initially without diffraction.** NAPrep reads the private deck once and exports one register or a specific review reason for every motif. Use an independently checked subset spanning the 7U3O a2T7 reference geometry, several interjunction spacings, a nick/register variant and at least one ambiguous or incompatible control, where present. Hold the subset and its expected outcomes fixed before running the program. Birch enumerates compatible templates, including previously qualified library models and 7U3O where the geometry fits. Compare strand routing, handedness, arm correspondence, direction and ordered interjunction spacings first. Rank otherwise compatible bodies by differences in outer arm and overhang lengths, geometry at the crossovers and any supported bend or twist. Keep ties visible and record the geometric reasons for ranking. An identical sequence or an unordered list of three arm lengths cannot establish that the strands cross in the same places. Apply base substitutions after registration with the existing sequence-editing owner. Route unsupported terminal extension, a mismatched junction or uncertain topology to the parts builder or to review.

   Run the subset from a clean installation using only the deck, declared chemistry, documented overrides and the pinned template library. Verify strand counts/directions, nick and ends, pair register, crossover inventory, atom coverage, lengths, angles, stacking, handedness and clashes on the coordinates actually written. Check reuse on a same-spacing sequence variant and rejection of a wrong-spacing or swapped-arm control. Then process the full deck, accounting for every motif as built, reused, ambiguous, unsupported or failed. Preserve per-design reasons, template identity and transformation, and rerun after relocation. Manual coordinate fixes and ad hoc agent judgments go into a review queue. Without diffraction the deliverables are model files, quality reports and campaign coverage. Add a separate placement/refinement outcome only when a design has an independently identified measured crystal.

**Ownership.** NAPrep owns drawing interpretation, physical-strand and pairing provenance, prediction jobs and explicit review. Birch owns model provision and the canonical versus modified search experiment. The ordinary AutoMR data path owns Phaser placement. Cedar and PostMR own supported site construction, restraints and checked recovery. Pine/Willow owns crystal images, protected cuts and covalent continuation. Alder owns the metal-site hypothesis and its coordination checks. [Choosing PreMR or PostMR](pre-mr-models.md#choose-the-search-model-and-the-chemistry-stage)

### A double-crossover search model from a drawing

Planned after the triangle checkpoint. Offer DX and double-crossover-like (DXL) as explicit motif choices at the NAPrep-to-PreMR handoff. The first control is the asymmetric DXL in Figure 1a,d of *Chiroptical Imaging of Enantiomeric DNA Crystals* (page 3). Each of its two 16-nt strands contributes to two six-base-pair duplex segments and has two-nucleotide sticky ends. The panels specify the strand directions and the L- and D-DNA forms. [Published drawing](https://doi.org/10.1002/adom.71863).

Trace each continuous strand through the drawing. Build the paired segments with the specified sugar hand, place them together at the drawn crossovers and preserve the real termini and sticky ends. Check both crossover phosphodiesters, base pairs, stacking and handedness before searching. Test placement on the matching diffraction data with the original Free R set held out, then compare to the solved model. A conventional DX drawing needs its own routing control. The published DXL figure can serve as a reference by link.

### Planned coordinate mmCIF and trusted-model input

The requested MR input contract is **PDB or coordinate mmCIF**, including
externally generated AlphaFold models. This is a planned extension; the current
prepared-nonstandard campaign path still requires a PDB and an explicit complete
chain-labelled target. A coordinate mmCIF is a model input, distinct from a
chemical-component dictionary CIF or a diffraction/processing CIF.

Add an explicit **trust the supplied model without a sequence file** mode.
The option's CLI/config spelling is not yet fixed. In that mode, preserve and
record the supplied coordinate model's residue identities, chain identifiers,
numbering and atom inventory as the user's accepted starting model. If downstream
preparation derives a target inventory from those coordinates, label it
coordinate-derived. Neither the opt-in nor comparison with that same inventory
establishes independent sequence verification, complete construct coverage,
absolute chirality or experimentally validated chemistry. No separate sequence
file should be invented or required merely to enter MR in this mode.

Freeze the original bytes and format, trust-mode intent, available sequence
evidence, and exact submitted MR model. If an external stage needs a PDB
derivative, preserve a reversible identity mapping and checksum-bound conversion
provenance; do not truncate long chain/component identifiers or silently lose
atoms. If lossless representation is unavailable, report that specific stage
limitation. Keep the ordinary model, diffraction and Free-R checks, and apply
only explicitly supported post-MR chemistry. Trusting a search model does not
authorize guessed sequence repairs or make it an approved final structure.

## Geometry-rich campaigns

A future campaign may contain related assemblies whose differences are geometric rather than merely sequence-based. One planned example is a family of triangular DNA constructs with different shapes, space groups, and small geometric adjustments.

For such campaigns NASolve should support:

```text
sequence / construct specification
        -> model provider
        -> dataset-specific search model
        -> AutoMR
        -> PostMR target chemistry
```

The campaign may share design logic while each dataset has its own model, expected symmetry, and MR state. The campaign schema must therefore avoid encoding "one frame model plus mutations" as a universal assumption.

### Pine: executable geometry-diverse campaign slice

Pine now implements the deliberately conservative prepared-model slice for a
curated campaign in which each dataset already contains its own PDB search model
and associated sequence definition.

Implemented backend behavior:

- new plans use schema 2 while existing schema-1 W plans remain executable;
- one explicit or uniquely discovered nonstandard PDB provider may be frozen per
  dataset;
- exact provider-model bytes/checksum/provider provenance are frozen;
- both the original sequence-source bytes/checksum and parsed chain-labelled
  effective sequence target are frozen;
- nonstandard requests reconstruct AutoMR input only from campaign resources,
  without source-folder or catalogue rediscovery;
- standard W and nonstandard members may coexist under one sequential
  coordinator;
- nonstandard members do not inherit W frame/pair, W sequence-thread overlays or
  W recipe D:1 phosphate intent;
- fixture-backed execution reaches the existing
  AutoMR -> PostMR -> conditional AutoSol -> AutoRefine spine, including
  relocation; and
- one blocked/inspection dataset continues not to stop unrelated members.

The first slice still requires the prepared model to have an unambiguous
correspondence to its supplied sequence. Registration ambiguity, chain
splits/recuts, unexpected multiplicity or other nontrivial representation
problems stop that dataset for inspection rather than being guessed.

This milestone explicitly does **not** infer a shared geometry family from
campaign membership, rank models across datasets, transfer solved coordinates
between siblings, score topology/geometry similarity or authorize Campaign
Doctor rescue. Geometry-aware family reasoning and cross-dataset reuse remain
later reviewed layers.

The next Pine-specific live gate is a small real campaign of roughly 3-5
geometry-diverse datasets with curated per-dataset PDB + sequence inputs using
the user's actual Phenix/Coot installations.

The real W orchestration smoke test and campaign-owned explicit Refine Doctor
continuation have passed. A later schema-2 full-auto campaign also returned four
numerical SOLVED outcomes, including a recipe-authorized provisional Doctor
selection. These are distinct returned validations, preserved in the
[full-auto checkpoint](full-auto-patch-handoff.md); they do not close the real
prepared-nonstandard/geometry-diverse gate. The complete earlier roadmap wording
is [archived](history/campaign-model-roadmap-2026-10-10-pre-reconciliation.md.txt).

### CLI-first implementation runway and GUI fork point

Do not begin GUI implementation by compensating for missing campaign backend
semantics. The next campaign work should remain CLI-first until one real
geometry-diverse campaign can execute end-to-end from frozen per-dataset inputs.

The recommended sequence is:

1. **Completed:** Oak/PR #22 was merged to `main` with merge commit
   `fec66ebeddbd525684824576b705460324ec0a14`. Scout v2 remains
   backend-only/non-runtime. Pine then merged the new mainline history without
   changing its campaign tree, preserving a clean campaign branch above the
   merged registration baseline.
2. **Implemented on Pine:** backward-compatible schema-2 campaign plans admit
   one explicit or uniquely discovered nonstandard dataset PDB and freeze exact
   model/raw-sequence/parsed-target provenance while schema-1 W remains
   executable.
3. **Implemented on Pine:** frozen campaign preflight materialization now
   reconstructs standard W or nonstandard `ResolvedAutoMRInput` only from
   checksum-bound campaign resources, with no catalogue/source rediscovery.
4. **Implemented as the current guardrail:** the heterogeneous slice requires
   one prepared model with simple/unambiguous correspondence to its own target;
   nontrivial registration, recutting, multiplicity or topology remain local
   inspection stops. Scout v2 is still not runtime authority.
5. **Implemented in fixture-backed regression:** standard-W, nonstandard and
   mixed campaigns exercise relocation plus existing campaign failure/isolation
   semantics. The easier four-member real W campaign completed its unattended
   refinement path, and the later full-auto campaign completed separately.
6. **Campaign-owned Refine Doctor explicit path is now regression + live
   validated; bounded full-auto recipe policy is also implemented and live
   checked.** The explicit
   `AUTOREFINE_REVIEW -> refine-doctor` continuation now has its own immutable
   job/receipt/dependency provenance. Guarded execution preserves non-selection;
   schema-2 full auto may authorize bounded Doctor escalation and provisional
   selection under its frozen policy. A general configurable stage graph remains
   separate future work; see [the full-auto contract](campaign-full-auto.md).
7. **Next Pine-specific live gate: run a real 3-5 dataset geometry-diverse CLI
   campaign** through AutoMR -> PostMR -> conditional AutoSol -> AutoRefine.
   Inspect exact run ownership/checkpoints and at least one blocked/review case.
   This completes the first **basic heterogeneous campaign** milestone.
8. **Add minimal explicit Design identity/grouping.** Let a campaign manifest
   bind datasets to a stable `design_id` and optional shared design metadata;
   do not infer shared design from filenames, sequence similarity or campaign
   co-membership. This creates the backend object the future GUI Design level
   will display and gives later donor policy a reviewed relationship primitive.

**GUI branch point:** after steps 1-8 are green, the campaign is sufficiently
functional and semantically stable to begin the generic GUI shell without
making the GUI invent missing campaign concepts. GUI work may then proceed in
parallel with later Campaign Doctor backend work.

### Campaign Doctor-ready backend runway

Before broad automatic Campaign Doctor rescue, preserve these additional backend
milestones as a CLI/read-only progression:

9. **Campaign-wide donor/recipient candidate view.** Enumerate verified solved
   checkpoint candidates and compare each against explicitly related unsolved
   recipients using the already implemented descriptor/comparison primitives.
   Emit structured facts only—no rank, score or rescue authorization.
10. **Reviewed donor eligibility policy.** Define a conservative project/preset
   policy over explicit Design/family relationship, checkpoint status/review,
   target/site coverage, residue identity or explicitly supported
   transformation, mirror/chirality constraints, chemistry and rescue budget.
   Eligibility must be explainable as categorical gates rather than a hidden
   similarity score.
11. **Attempt-local derived-provider provenance.** A rescue candidate must be
    frozen beneath a new recipient attempt with donor dataset/checkpoint/model
    checksum, compatibility evidence, transformations and policy identity.
    Never rewrite the campaign plan, recipient observations/Free-R flags or the
    failed original attempt.
12. **First explicit-donor rescue CLI.** Require the user to name one eligible
    donor checkpoint and one recipient. Start with direct donor-model MR only
    under the strictest policy; do not rank several donors or mutate/ensemble
    them yet. Continue successful MR through the ordinary recipient PostMR /
    AutoSol / AutoRefine gates.
13. **Bounded Campaign Doctor mode.** Only after explicit-donor rescue is
    validated, allow the Doctor to enumerate a small policy-eligible donor set
    under a declared attempt budget. Preserve every rescue candidate/attempt and
    stop for inspection when alternatives imply materially different
    interpretations.
14. **Later expansions:** donor-to-recipient mutation, model libraries,
    ensembles, geometry/topology-aware provider transforms and cross-design
    rescue remain separate reviewed increments.

This sequence intentionally makes "Campaign Doctor" an orchestration layer over
validated campaign/provider/checkpoint primitives rather than a monolithic model
ranking system.

## Campaign Doctor: cross-dataset model rescue

The ordinary campaign now lists current, selected numerical checkpoints and
compares them with the completed runs of other members. Drawing campaigns
can check a local Birch collection and register reviewed models after the
first pass. Both default to private, local discovery and support personal
and per-campaign opt-outs. A failed experiment keeps its original result.
The future Campaign Doctor can use these records to choose and execute a
bounded second round of recipient-specific searches. [Ordinary campaign checks](campaign-execution.md) · [Drawing campaign workflow](drawing-to-coot.md)

Potential reviewed operations include:

- use a solved sibling structure directly as an MR model when construct compatibility permits;
- mutate a solved sibling toward the failed dataset's effective target before using it as a search model;
- use several solved siblings as a bounded MR library;
- build an ensemble from structurally related solved siblings;
- prefer a solved model with matching geometry, space group family, or construct class;
- feed a solved model back into a model-provider pipeline for a nearby design; and
- retry MR under a preset-declared budget.

This must be provenance-rich and bounded. Campaign Doctor must record which solved dataset supplied the parent model, what sequence/geometry transformations were applied, how many rescue candidates were tried, and why each candidate was eligible.

It must never silently treat one dataset's solution as ground truth for another.

A donor solution supplies a search candidate, not recipient evidence. A rescue
must record the exact donor dataset/checkpoint and model checksum, the recipient
identity, compatibility checks, transformations and search budget. The recipient
retains its own authoritative observations, Free-R flags, effective construct
target and scientific gates; donor occupancy, metal assignment or approval must
not be inherited as experimentally established facts about the recipient.

A solved related model may therefore prime a fresh MR attempt for a failed
dataset, but must not rewrite that failed branch or replace the recipient's
intended construct. Numerical success alone is not universal donor eligibility;
the applicable project rule determines which source checkpoints may be used.

The first donor-side prerequisite is now implemented as a **read-only checkpoint
candidate descriptor**. Given a checkpoint (or the current checkpoint), NASolve
can report its exact lineage, status/usability, verified model bytes, literal
polymer inventory, source-observation provenance, frozen run chemistry and
complete target comparison when available. It rechecks the checkpoint model
itself against the frozen target; it does not inherit target identity merely
from its parent. The descriptor does not choose a donor, compare against a
recipient dataset, authorize reuse or launch MR.

The second prerequisite is now implemented as a **read-only donor/recipient
comparison**. NASolve re-verifies the Fern checkpoint candidate, loads the
recipient run's own frozen target/provenance, and compares the donor model's
literal site/residue inventory directly against that recipient target. Source
mode/frame/target-reference/mirror facts are preserved as context rather than
converted into donor-family or chirality claims. Recipient symmetry/copy number
remains recipient evidence only. The comparison emits no score, rank,
eligibility verdict or rescue authorization.

## Cross-dataset compatibility

The first compatibility-fact layer is now implemented for fresh AutoMR runs.
It freezes named, provenance-bound dimensions without deciding whether a model
is reusable:

- exact candidate chain/residue inventory;
- provider/recipient frame declarations;
- complete-target site-set and residue-identity relations when available;
- explicit provider-side construct-family identity when a named model declares
  `model_family`, compared literally with an explicit recipient reference when
  both exist; missing declarations remain unknown;
- the explicit mirror-transform fact while absolute D/L chirality remains
  unknown;
- recipient terminal-phosphate and backbone intent; and
- recipient symmetry class and requested MR copy number while the coordinate
  model makes no symmetry claim.

The schema deliberately fixes score, overall compatibility and donor eligibility
to null and automatic reuse authorization to false. `SAME` and `DIFFERENT`
are literal per-dimension relations, not acceptance/rejection labels;
`UNKNOWN` is not permissive.

Before reusing a solved model for another dataset, Campaign Doctor still needs
a separate reviewed eligibility policy. Future dimensions may include explicit
absolute chirality, richer/possibly versioned construct-family metadata,
oligomeric or geometric class, candidate-coordinate chemistry evidence and
other project-specific relationships. The exact hard gates/ranking rules remain
deferred until a real heterogeneous campaign is available.

**W568 · donor comparison.** The drawing campaign shortlist now
[compares arm registers](pre-mr-models.md#compare-a-donor-and-recipient)
using the ordered return strands, overhangs and both centre ends. Each
eligible cyclic assignment is advisory. The chart separates observed
crystal images and bend windows from the drawing. The 3T17 to 3T18
and 2T7 to 3T18 examples distinguish a junction shift from a length
change. The 7U3O and 9ZYW catalogue comparison is limited to counts.

**W569 · measured shape on the recipient drawing.** The explicit
[transfer and matched reader](pre-mr-models.md#compare-two-repeat-searches)
compare the 3T18 drawing arm and its 3T16-guided alternative in the
same P6₃ experiment. The equivalent 3T17 transfer is held at a 1.131 Å
backbone step. The 3T16 transfer reduced first-rank paired-interior
contacts while concentrating new overlaps at the tips. All three
junctions require reconstruction. Campaign advice stays advisory.

**W570–573 · follow the same placement through an edit.** The installed
[repeat review](pre-mr-models.md#review-a-placed-repeat-after-editing)
can distinguish tip relief from actual junction closure. Uniform bends
left all three 3T18 junctions open. A [stationary control](pre-mr-models.md#which-strain-would-a-fixed-model-retain)
also found strained sugar attachments already present in the search arm.

**Next.** Check which anchors can stay fixed before testing motion on
either side of a junction. Declare the movement allowance and check
every intended link and the full packing of both physical molecules.
Use a held-back second drawing for transfer validation. A future
P2 or P4 case needs its own molecular correspondences and observed
crystallographic operators before equivalent arms can be grouped.
[Operator comparison and counting convention](drawing-to-coot.md#compare-the-duplexes-before-transferring-a-bend)

## DAG implications

The campaign execution graph must permit both shared and dataset-specific parents.

Examples:

```text
shared reference sequence
├── dataset A -> model A -> MR -> solved A
├── dataset B -> model B -> MR failed
└── dataset C -> model C -> MR -> solved C

Campaign Doctor:
solved A ----\
              -> bounded rescue candidates for B
solved C ----/
```

A successful upstream artifact may be shared only when scientifically compatible. Immutable run/checkpoint lineage remains mandatory.

## NAPrep handoff and collection hierarchy

### Pilot readiness audit — 1 December 2026

**Recommendation:** start a small, varied pilot on published main
`bbe2cc60b2ba37ff136a155fa3aa27879f85058d`. No Pine/Willow integration is a
prerequisite. Pine has no commits ahead of that main. Willow's deformation and
ASU-cut work remains experimental; its offline density inspector is a possible
later inspection-only extraction, not an import or automated-repair requirement.
This is a source/history audit, not a new campaign, native-capacity test or merge.

Published main already freezes prepared nonstandard PDB models and explicit
chain-labelled targets in schema-2 campaigns, runs one selected candidate per
dataset sequentially, and resumes verified checkpoints while isolating blockers.
Existing nonstandard/mixed-route tests exercise frozen inputs and relocation with
simulated external tools. They do not establish 200-dataset native throughput.

Before preparing the full collection, check one actual NAPrep export against
these executable boundaries:

- Use real direct-child dataset directories. Each currently needs a reflection
  MTZ, matching `Data_1*.cif` and literal `summary.html`. A STARANISO PDF alone
  is not accepted. Nested processing groups and parent-model inheritance are
  planned; inputs escaping their dataset anchor through symlinks are refused.
- Explicitly choose one dataset-contained PDB, set `mode = nonstandard` for a
  non-W construct, and supply the independent design target through `[sequences]`
  or a chain-labelled FASTA/text file. Coordinate mmCIF and sequence-free trust
  mode remain planned. Preserve original AlphaFold output, conversion mapping,
  provider/version and confidence provenance upstream; no automatic confidence/
  B-field treatment was found in the reviewed runtime.
- Review chain IDs, full target coverage, lengths, chemistry and termini. Current
  preflight checks supplied chain targets against the model; `DISCOVERED` is not
  proof of complete construct coverage or a solved structure. Chain splitting,
  unusual cuts and multiplicity must not be silently inferred.
- Nonstandard mode bypasses the W-specific H3/R3/P1 assessment. Phaser defaults
  to **one copy of the supplied ensemble** and model RMSD 1 Å. This is not
  general space-group/copy-count inference. Review the intended search unit and
  symmetry for each unusual case before execution.
- The published sticky-end inspector compares declared ends and crystal images
  without moving atoms. Model-bound end/registration declarations are required;
  neither automatic stitching nor operational Scout registration follows from
  importing a design. Keep those difficult cases as explicit review outcomes.

Sources at the audited main revision:
[discovery/model/sequence input](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/automr_input.py),
[campaign freezing](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/campaigns.py),
[preflight](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/automr.py),
[Phaser copy policy](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/phaser.py),
[inspector](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/topostitch_inspect.py),
and [simulated campaign controls](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/tests/test_campaign_pipeline.py).

**Prior work, not a ready merge:** Ginkgo commit
[`f3cfa902`](https://github.com/vecchioni-lab/NASolve/commit/f3cfa902f51fff28b11a5c2274ed414a47c5cc17)
already makes CIF/summary optional and reads symmetry/wavelength from MTZ headers.
It is absent from main/Pine/Willow. Its recorded validation used simulated Phenix
and reported 589 tests with four pre-existing failures. If companion metadata
blocks the pilot, review/rebase this existing work against current frozen-input,
report and AutoSol consumers; do not reimplement it or assume it is qualified now.

No actual NAPrep repository/export was available in this audit. The stable optional
handoff below remains planned. Request one representative export, preserve
`design → sample → collection → processing` identities and original observations/
Free-R, and translate explicitly to the supported dataset inputs. Do not treat
arbitrary NAPrep JSON as a NASolve manifest. A few pilot members should cover a
known W control, an AlphaFold/nonstandard model, unusual symmetry and an end/cut
review case. Inventory the full collection separately; measure pilot storage,
runtime and inspection burden before launching the remaining datasets.


NAPrep is a separate upstream design/data-management package, analogous in
separation to NARestraints. It may reconcile laboratory experiment-facing
records into curated dataset folders/manifests without rewriting the raw
archive.

NASolve remains the campaign manager and crystallographic decision engine.
Campaign planning imports the curated dataset/model/design intent from NAPrep
(or equivalent manually prepared inputs) and then owns the complete downstream
decision tree: AutoMR, registration, PostMR, AutoSol, refinement, Campaign
Doctor, reporting/curation and deposition.

NASolve must not require NAPrep; carefully prepared folders/manifests remain a
valid direct input path.

The input side may include:

- XRD spreadsheets containing sample, puck, pin, beam-date, sequence/design, anomalous, expected-space-group, and note fields;
- design slide decks or other design records that map construct names to sequences and modified sites;
- beamline/raw-data directories organized by date, puck, pin, and collection; and
- autoPROC outputs or other processing results.

NAPrep should create explicit provenance-rich relationships rather than assuming one folder equals one dataset. The core hierarchy is:

```text
design -> sequence/chemistry -> physical sample -> pin -> collection -> processing result
```

A single physical pin may have many collections: point collects, vector collects, weak or radiation-damaged collects, repeats, alternate wedges, and other attempts of very different quality. Therefore **sample, collection, processed dataset, and refinement result are distinct objects** in the durable campaign model.

NAPrep should preserve the original pin/puck/date organization as immutable source data and create only a curated handoff containing metadata, checksums, references/symlinks, generated inputs, and unresolved-match queues. Ambiguous sample/design/collection joins should go to an upstream NAPrep review queue rather than being guessed silently.

## Collection triage within a sample

One sample may legitimately enter NASolve through several processed collections. The default policy should be bounded rather than exhaustive:

1. begin with the most promising processed collection, usually the highest-resolution candidate that passes basic processing/statistical gates;
2. run the normal AutoMR/PostMR/AutoRefine path;
3. if refinement, validation, or map quality is unsatisfactory, consider alternate collections from the same physical sample;
4. compare resulting checkpoints using descriptive statistics and model-quality evidence; and
5. either select a preferred branch automatically under reviewed hard rules or place the shortlist into a human inspection queue.

Campaign execution must therefore allow multiple collection branches to share one sample/design parent while preserving immutable provenance. It should not assume that the first or nominally highest-resolution collection is scientifically best.

### Planned shared-model folders and processing alternatives

**Requested 2026-10-10; not implemented.** Support a parent folder containing
shared candidate PDB/coordinate-mmCIF models and one or more processing
subfolders, each with its own STARANISO MTZ, `Data_1*.cif` and `summary.html`.
The same layout should work as a campaign root or as a group within a larger
campaign. Example paths describe input ownership, not finalized config syntax:

| Path | Role |
| --- | --- |
| `sample/model_A.cif`, `sample/model_B.pdb` | Shared candidate models |
| `sample/processing_1/` | First complete processing input set |
| `sample/processing_2/` | Alternative processing input set, possibly another space group |

Current discovery already inventories direct-child dataset folders. This
extension adds nested group discovery, explicit parent-model scope and grouped
MR comparison; it must not be described as already supported by shallow
campaign discovery.

The parser should inventory each declared group and report total, usable and
blocked processing candidates before freezing the plan. With no usable dataset,
report the exact missing/ambiguous inputs for that group. With one, use the
ordinary dataset path. With several, schedule separate bounded MR trials for
all selected valid alternatives; incomplete siblings remain visible without
blocking the valid ones. Multiple shared models need an explicit model selection
or bounded trial set, not an arbitrary first-file choice.

Bind every candidate to a stable group ID, processing ID, exact relative input
paths and hashes, validated symmetry and its own outputs/checkpoints. Resolve
shared models only from the declared parent scope, with explicit per-candidate
overrides and recorded precedence; never search arbitrary ancestors. Keep each
MTZ/metadata/summary set together and preserve each dataset's observations and
Free-R. Do not mix identically named files across siblings, merge observations
or treat alternate processing results as independent experiments. Record known
sample/collection relationships explicitly; folder grouping alone does not prove
a shared physical collection. Existing stage/output/environment directories must
remain excluded, and new files cannot silently join a frozen campaign.

For alternative space-group processings, compare the MR outcomes for the
selected common model candidates, retaining TFZ, LLG, symmetry, observation/
resolution context, model/copy assumptions, completion status and diagnostics.
Show a preferred candidate only under a declared comparison policy; ambiguous
outcomes stay shortlisted. The largest TFZ or LLG alone must not silently
establish the correct space group or final structure. Preserve all trials and
allow reviewed downstream refinement/geometry evidence to inform selection.
Model-format/trust-mode support remains the
[separate planned input extension](#planned-coordinate-mmcif-and-trusted-model-input).
This discovery/comparison work follows the current geometry priority and does
not enlarge the bounded Cedar/Pine merge gates.

## autoPROC automation and Doctor

A future upstream autoPROC runner should read frozen experiment metadata and construct the appropriate processing intent, including reviewed settings such as anomalous handling, expected/candidate space group, global phasing-related options, and other beamline-specific flags.

The runner should be paired with an AutoProc Doctor that can recognize common technical/statistical failure modes and retry a bounded set of reviewed recipes. Every processing attempt should remain inspectable and attributable to its input collection and parameter set.

Processing automation should not silently reinterpret user-declared chemistry/symmetry intent; disagreements between metadata and processing evidence should be surfaced explicitly.

## Dataset merging / combination search

A later autoPROC-side feature should explore merging multiple equivalent or near-equivalent collections from the same sample/design family when a single collection is incomplete or statistically poor despite high nominal resolution.

This is intentionally a search problem. A collection reaching, for example, 0.7 A may still be unusable because completeness, redundancy, radiation damage, scaling consistency, or other statistics are poor. Combining several compatible collections may improve the usable dataset, but the best subset may not be obvious in advance.

The merger should therefore:

- define explicit compatibility gates before attempting a merge;
- generate bounded candidate subsets rather than blindly trying every power-set combination;
- run autoPROC/scaling on those candidates with frozen provenance;
- compare merged-data statistics to the best individual parent datasets;
- retain only scientifically meaningful improvements for downstream NASolve testing;
- permit Campaign/AutoProc Doctor to expand the search budget when early candidates fail; and
- preserve the exact parent collections and merge parameters for every derived dataset.

A successful merged dataset becomes another processed-dataset candidate under the same physical-sample parent, not a replacement for the original raw collections.

## Roadmap insertion

The existing campaign roadmap remains valid but should be interpreted with the
following additions. Current sequencing is owned by the
[development handoff](development-handoff.md): finish the combined modified-W
geometry test, then develop the assessment-only SMILES/CIF graph auditor before
the Topo slicer/operational Scout work. Preserve the post-Pine blind AlphaFold
geometry baseline before operational Scout. These future features do not add
Cedar or Pine merge gates.

### Near-term: before broad campaign Doctor work

1. Generalize sequence handling into search-model, reference, and dataset-target layers.
2. Add simple campaign/reference sequence inheritance plus dataset override.
3. **Implemented for complete explicit targets:** add search-model sequence comparison and mismatch provenance.
4. **Implemented as descriptive facts:** freeze compatibility dimensions without scoring or donor eligibility.
5. Keep `mirror` as an orthogonal inherited/overridable token.
6. **Implemented:** allow explicit forced search-model selection for validation and unusual datasets.
7. Preserve one effective PostMR target compiled from sequence plus site-specific chemistry.

### Multi-candidate / model-provider stage

8. **Partially implemented backend-only:** Construct Registration core, fast identity/renumbering Scout v1, frozen Scout provenance, registration transition facts, guided simple-chain resolution, and read-only multi-PDB candidate scouting exist. Authoritative post-MR registration, multiplicity inference, Registration Net UI, and live AutoMR/PostMR wiring remain future work.
9. **Merged backend-only Scout v2:** the design-aware proposal helper binds assessed provider identities and source-model hashes, and passed its scoped renamed-W shadow checks. It remains experimental/non-runtime; live AutoMR/PostMR authority is future work. Exact historical mappings and test counts are preserved in the [registration live checks](construct-registration-live-checks.md) and the archived roadmap above, rather than serving as today's regression receipt.
10. Add reviewed registration/cut recipes and bounded Registration/Recut Rescue for MR candidates, including opt-in Topo Net framework surgery. Before automation, validate symmetry-spanning phosphate bond/restraint behavior on a disposable ordinary PDB and establish a bounded repeatable Coot single-residue RSR repair primitive. The first blind end-to-end topology fixture is 8D93 -> 3GBI-style representation, with 3GBI coordinates withheld until post-transform validation.
11. **Partially implemented:** dataset PDB candidate inventory/scouting, provider provenance, explicit model-family declarations, and frozen model/target comparison hooks exist; broader multi-provider candidate generation/selection remains future work. External model generation (including AlphaFold) is upstream, not a NASolve provider-execution responsibility.
12. Extend the campaign DAG to represent shared references, per-dataset models, reusable solved sibling models, and [grouped processing alternatives with parent-folder models](#planned-shared-model-folders-and-processing-alternatives).

### Campaign Doctor stage

13. **Implemented as read-only provenance:** describe checkpoint models as immutable candidate inputs without donor eligibility.
14. **Implemented as descriptive comparison:** compare a verified checkpoint candidate with a recipient run's frozen target/context without scoring or rescue authorization.
15. Add bounded cross-dataset model rescue using solved siblings and explicit compatibility rules.
16. Add campaign-level model libraries/ensembles derived from solved structures under declared budgets.
17. Keep failed MR branches and every rescue attempt immutable and inspectable.

### Upstream NAPrep / processing boundary

18. Define a stable optional NAPrep -> NASolve handoff for design, sequence/chemistry, sample, pin, collection and externally generated candidate-model metadata. NAPrep remains a separate package.
19. Add autoPROC runner + AutoProc Doctor with frozen processing intent and bounded recovery recipes inside NASolve's crystallographic campaign workflow.
20. Add within-sample collection triage so a sample can try alternate processed collections when the leading candidate fails or refines poorly.
21. Add bounded multi-collection autoPROC merging/subset search, retaining only provenance-rich derived datasets that improve useful statistics.

### Later validation and curation

22. Reuse the effective target sequence/chemistry/registration record for Final Model Doctor, model completeness checks, curate/Table 1, and deposition sequence validation.

## Immediate validation fixture

`MR_frames/5W6W/5W6W_noPO4.pdb` is intended as a forced test model, not a default catalogue choice. It is the original 5W6W PDB sequence rather than the Lu-Vecchioni metal-pair scaffold sequence used by the current project models. It also lacks the designed D:1 5-prime phosphate.

This fixture now exercises the implemented explicit-provider seam:

1. forced alternate MR-model selection without changing the W default;
2. literal search-model versus frame/reference sequence comparison;
3. PostMR normalization to the effective dataset target;
4. explicit dataset/site chemistry overriding inherited sequence intent; and
5. whole D:1 5-prime-phosphate construction through the ordinary PostMR path.

The provider record deliberately does not infer compatibility from the
`5W6W_noPO4.pdb` filename. The model must not become the normal W catalogue
fallback merely because it exists in the frame directory. Automatic sibling
reuse and provider ranking remain Campaign Doctor work.

## Design rule

The campaign layer should know enough to answer five questions for every dataset:

1. **What construct did the user intend?**
2. **What search model did we actually use?**
3. **How did that model differ from the intended/reference construct?**
4. **What did PostMR change to reach the effective target?**
5. **If ordinary MR failed, what bounded related-model evidence was tried next, and why?**

For campaign preparation and processing, it must also be possible to answer:

- which physical sample/pin produced this collection;
- which raw collection(s) produced this processed dataset;
- whether this result came from one collection or a merge;
- which processing/Doctor parameters generated it; and
- which alternate collections or merged candidates were tested before selecting the downstream branch.

If those answers remain explicit, NASolve can grow from simple 5W6W sequence variants to heterogeneous geometric campaigns without changing its fundamental provenance model.
