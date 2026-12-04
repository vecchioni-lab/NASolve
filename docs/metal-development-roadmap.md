# Post-merge metal-coordination roadmap

Updated **1 December 2026** after matched base-rotation and attachment controls. Working
branch **Alder**; the earlier forward-queue audit is retained at `60a1f084`. The feature milestones
**A01–A09** below remain explicitly post-merge work; A09 follows the main build.
Merge qualification, scientific acceptance and feature completion are separate.

This is the single forward queue. The [metal handoff](metal-development-handoff.md)
retains experiment evidence and validation; the [anomalous workflow](metal-anomalous-doctor.md),
[restraint design](metal-restraint-builder.md) and [screen contract](metal-screen.md)
define behavior and intent. Earlier per-experiment roadmap paragraphs remain
recoverable in Git at `5d2eeed9`; their old “next” statements are not parallel tasks.
No experiment, checkpoint or science checkout was removed by this audit.

## Current integration gate — 30 November

The ordinary mixed dispatcher `dd5e8aed` and Cedar compatibility `7057a6ef`
join at `cee8eb42`, retaining historical native-worker identities. The public
entry reproduces its independently received FT result, and installed relocation
reopens that result with changed-input refusals. The coordinated unfiltered gate passes on `cee8eb42`: **15200 passed, 215 skipped, 351 subtests passed in 4294.88s (1:11:34)**.
Named Alder delivery is `845583ab`, including released-main `c438d8a0` ancestry
with the same qualified runtime/test files. This is a
development integration; A01 scientific acceptance and A02 quantitation remain
open. The [compatibility report](metal-release-compatibility.md) retains current
qualification and the earlier released-main `f7d8bc44` receiving evidence.

## Original aim and usable entry points

The aim remains a general metal-solution workflow: discover supported sites from
experimental data, construct and refine chemically declared alternatives, derive
metal B from each refined environment, compare frozen f″/Q responses and maps,
and let the user inspect and select plausible solutions across a campaign.
The supplied solved models are comparison references, not constructor inputs.
Timing and protection mechanisms enable that workflow; neither is its endpoint.

The following entry points exist on the audited branch. Availability here is
not a claim that an integrated automatic screen is released or that a generated
model is scientifically accepted. The [operating guide](../README.md#inspect-generated-models-for-metal-recipes)
and `src/nasolve/metal/cli.py` own their exact options.

| Intended step | Available now | Remaining delivery |
| --- | --- | --- |
| Build explicit metal hypotheses on generated DNA | `metal inspect`, `preview`, `build`, `geometry`, verification and legacy-restraint import; source-backed single-site placement API with bounded image choice | General construction across multiple site contexts; source-qualified chemistry and whole-model optimization. W A:12/B:4 is the current importer, not a universal site rule. A01/A03. |
| Discover sites from anomalous data and retain phases | Declared phase-restrained XYZ API and existing upstream AutoSol mechanisms | Integrated free-metal screen, covalent I/Br/Se anchors, coherent cluster image mapping, evidence-led count alternatives and explicit no-metal continuation. A03/A06/A07. |
| Obtain an open XYZ/B model | Existing XYZ API and historical returned controls; explicit mixed-scope writer/guard and timing | Current reciprocal XYZ/group-B route now returns checked output and paired maps with process closure; scientific geometry/fit and protected continuation remain. Historical controls do not qualify a later guard. A01. |
| Quantify anomalous response | `metal fdp`, explicit occupancy scans, comparisons and signed cluster atom-equivalent summaries | Scientifically qualified parents, response/convergence controls, adaptive branching and ambiguity handling. f″ fits hold Q fixed per point; sibling trials vary Q. A02/A03. |
| Inspect and choose | Verified saved-result catalog, `serve-workbench`, grouped reviews, map/Coot inspection | Dedicated user GUI session, editing, coupled execution/selection and side-by-side geometry decisions. A05/A06. |
| Run many datasets without excessive storage | Compact records, input/parent transport, owned child/session and budget mechanisms | Accepted scientific regeneration, safe output retirement and campaign-wide scheduling. Compression/readback alone does not authorize deletion. A04 before fan-out. |

## Current A01 evidence and protected-site boundary

**A01 remains partial; A02 scientific quantitation remains gated.** The genuine
ordinary FT construction has completed matched one/five-cycle reciprocal
XYZ/DNA group-B runs with both crystal links active. The exact returns are
unselected schema-7 REVIEW siblings `refine-003` and `refine-004` of the same
`metal-001 → postmr`, and reopen through the ordinary registry. The held input remains unusable; the
original selected model stays unchanged. This is a mechanical receiving
milestone. The public caller also reproduces the result as unselected
`refine-003`; neither checkpoint is scientifically accepted.

The completed cycle has 859 mobile XYZ atoms and 42 DNA B groups; Hg XYZ moves,
while Hg B=72.95 Å² and every Q/f′/f″ remain fixed. Original 1,151 observation/HL
rows and 59 Free-R assignments, restored force callbacks, exact written model,
paired work-only/nonfilled maps and stopped process are checked. The 6,037-byte
execution record refers to existing files. No additional native fit was needed
to publish the saved return.

Rwork/Rfree are **0.3274/0.3383**. Hg–N3 improves to **2.063/2.144 Å** and the
crystal P–O3′ distances become **1.527/1.620 Å**, but DF N1–C2 and C1′–N1 stretch
to **1.641/1.844 Å** against native targets 1.396/1.499 Å. Returned base-only and
donor-only B previews are **48.05/56.79 Å²**; neither is applied. The model cannot
be treated as a quantitative f″ parent merely because execution completed.

[Current methods, evidence and compatibility](metal-ordinary-receiving.md#numbered-mixed-return-and-ordinary-review--30-november).
Science checkout: `ScienceCheckouts/Hazel/2026-11-30_ft-numbered-mixed/`.
Earlier prerequisite details remain in the receiving descriptor and evidence
handoff; the superseded roadmap narrative is preserved in Git at `92f50067`.
A same-start five-cycle public sibling `refine-004` now closes that budget
comparison: exact input/worker/scope bytes, Rwork/Rfree 0.3102/0.3400, improved
DF C1′–N1 / N1–C2 at 1.697/1.492 Å, but Hg···O4 worsens to 1.288 Å and
the N3–Hg–N3 angle bends to 123.3°. Links are 1.635/1.630 Å. Both remain
unaccepted. More unchanged cycles are not the next hypothesis. Five-cycle base/
donor B previews are 58.75/67.49 Å², not applied; Hg B/Q/f′/f″ stay protected.
The matched-map checkout is `ScienceCheckouts/Hazel/2026-11-30_ft-cycle-count/`.
Earlier private five-cycle controls used different starting XYZ/B, 26 tighter DF
widths and four extra donor-direction angles; retain that scope distinction.

One separately declared one-cycle starting-B control is also complete. The source
graphs identify nine new DF base atoms and eleven retained scaffold atoms; only
the nine starting B fields change 20 → 42.25 Å². Rwork/Rfree are 0.3257/0.3383,
DF N1–C2 is 1.599 Å, but C1′–N1 stretches to 1.860 Å and Hg···O4 is 1.721 Å.
It does not repair the pocket and is not a new default or ordinary checkpoint.
The 0.88 MB matched-map checkout is `ScienceCheckouts/Hazel/2026-11-30_ft-starting-B/`.

## Immediate bridge from A01 to quantitative trials

1. **Connect preserved base shapes to diffraction-driven refinement.**
   A01 still lacks an accepted FT_Hg endpoint. Source-consistent DF and compatible
   observed DT cores can now move with sixty independent sugar/backbone atoms
   across the pair and four flanks. One bounded geometry optimization and its
   exact continuation retain eight original strand joins and all eighteen sugar
   stereocentres. The DF attachment stays 1.499 Å, Hg···O4 opens to 2.093 Å and
   the preceding-sugar contact improves to 3.297 Å, but nine active bounds, poor
   donor/sugar angles and frozen work ΔMLHL +0.009773 prevent acceptance.
   The [receiving descriptor](metal-ordinary-receiving.md#coupled-source-cores-and-neighbouring-backbone--1-december)
   retains complete controls and the budget stop; do not rerun their optimizations.

   The work-gradient delivery check now passes twenty direct-summation samples
   through ten allowed motions. All 1,092 work indices and 59 excluded free
   assignments are retained. Tiny-step FFT checks remain unqualified; a single
   larger-step geometry mismatch also stays visible, while smaller-step checks
   pass. No threshold is relaxed. Reuse this evidence and the prior FFT/direct
   distinction; another identical derivative panel is not the next step.

   The finite comparison and matched attachment response now close the small-
   rotation question. Two opposite 0.10 Å DT-core motions add 50.19/62.61 raw
   geometry units with the surrounding DNA fixed. Relaxing the same sixty
   sugar/backbone atoms under unchanged chemistry and weights reduces these to
   1.265/1.221, while direct work changes remain −0.0001344/+0.0001304. Eight
   joins and the intact cores survive. The inward data preference also worsens
   Hg···O4 and donor approach; it recovers only about 1.4% of the earlier work-
   score deficit. Neither arm is accepted. Do not refine this into a finer grid.

   The native target/weight audit is complete: the original run selected **5.0**,
   whereas **15.698** was its last evaluated trial. Selection subsequently
   restores a model and refreshes masks/target functors; the later returned
   likelihood core is another state. Native geometry uses its live normalization
   count, not the raw residual plotted in the diagnostic. A private selected-
   state reader passes fifteen fake-native checks without installing hooks or
   altering the ordinary runtime. No new native fit was needed for that audit.

   A subsequent no-motion check now qualifies installed target assembly at the
   same coupled pose: six scalar/gradient comparisons agree exactly for all
   859 versus the selected 80 atoms, and sixty 192-parameter direction readbacks
   agree within 4.13e-11. Explicit test coefficients are separate from historical
   selected weights. The 13.46 s diagnostic calls the installed target method,
   not the optimizer constructor; it is not a selected-stage receipt or a fit.

   A genuine native stage now supplies that missing selection receipt. Forty-
   eight internal DNA atoms refine for three iterations; Hg, both base cores,
   all eight join endpoints and other atoms remain fixed. Actual effective
   weight **9.322659** and selected-state target/gradient agree exactly. Native
   gap policy uses one trial, so multiple-trial selection remains a separate
   scope. Rwork 0.330517→0.330206, Rfree 0.340355→0.340504; no accepted solution.

   The selected-pose motion adapter now passes three native calls and twenty
   cold checks. Zero parameters reproduce the selected model, the original
   1.5 Å cap remains explicit and both injected failures restore the scientific
   state. Native cache reset/start-pose preparation preserves the witnessed
   normalization. This is a private evaluator, not an optimizer.

   The exact native storage and actual-site cap witness now passes three native
   calls and 29 cold checks; a 1.78e-15 Å representation difference is explicit.
   The corrected binding uses the saved native geometry cell, not the reflection
   array's last-bit-different cell. The refused first attempt remains retained.

   Six sampled nonzero-pose directions now pass at the declared 1e-8 limit
   (maximum 3.7941e-9). Fourteen native calls bind actual gradient order and
   post-target coordinates; 56 cold checks pass. This is sampled evidence,
   not a full optimizer or all-pose guarantee.

   Shared W347 package binding and the first native line search now pass.
   Eight line-search targets (plus two separate replay scalar checks) retain a
   0.00015625 Å numerical step; six larger score-lowering proposals fail the
   unchanged 1e-8 Å strand-join gate. Eleven focused tests and 111 cold checks
   pass. The tiny score/R changes do not resolve Hg geometry or qualify A01.

   Finite closure and native composition now pass: 26 pure construction cases,
   14 composition cases (all 192 derivative columns at two poses), four native
   derivative samples and 99 cold checks. The corrected 0.01000 Å proposal keeps
   all eight joins and original safeguards; target improves by 0.002011, while
   Hg···O4 slightly shortens from 2.093 to 2.091 Å. No chemical acceptance.

   The bounded iterative assay now returns ten accepted numerical steps using
   20 gradient-target calls plus two scalar replay checks. It stops by step
   limit, not convergence. Eight rank-aware metric controls, sixteen iteration
   controls and 216 cold checks pass. Frozen Rwork/Rfree improve to 0.3299/0.3397;
   intended N3 distances improve toward 2.100 Å. O4 shortens to 2.071 Å but stays
   above its exact current 2.016 Å nonbonded threshold. Neither that trend nor
   fractional angle changes establish a new chemical failure or justify an O4
   ideal/hold. No pose is adopted.

   **Next bounded step:** the planned common-start/common-witnessed-target
   comparison of Cartesian versus intact-core motion, with the same allowed
   sugar/flank response and explicit source/bound/scattering scope. Preserve
   the distinction between numerical stopping and scientific acceptance.
   Fix and qualify outer failure-finalization separately before claiming
   end-to-end durable recovery or ordinary runtime integration. Do not repeat
   the derivative panel or extend the same assay simply to lower its score.
   Reuse the genuine single-trial receipt; do not rerun it merely for a weight.
   Current ordinary mixed XYZ/B admits 3N Cartesian parameters, not the coupled
   192-parameter motion; its complete optimizer lifecycle still needs explicit
   qualification beyond the completed target assembly and selected-stage checks.
   Keep Hg, B/Q/f′/f″, original flags, bounds and component units explicit for
   that first comparison. No borrowed joint weight or relaxed source guard.

   Preserve source chemistry, explicit bounds and weights, original unrestrained
   returns and the distinction between construction and native refinement errors.
   Current DF source agreement is not independent Hg-bound chemical calibration;
   generic ideal DT is not native-compatible in this context. The earlier
   four-donor-angle fits did not retain DF; repeating them without the new source-
   shape boundary adds no evidence. No unchanged whole-model retry, finer grid,
   weaker dictionary or routine donor-state change is queued. Keep source HOP2/OP2,
   native DT and Hg(II); partial-base starting-B inheritance remains separate from
   post-refinement metal calibration. A privately constructed full-precision pose
   needs its own rounded-coordinate readback before any written seed is used.
   Rwork below 0.30 remains the target, with chemistry, maps and Rfree reviewed
   together. Straight and bent coordination remain hypotheses; human endpoints
   are comparisons, not constructor priors. This private geometry work does not
   broaden ordinary mixed-group-B admission.
2. **Only then prepare quantitative trials.** Derive metal B from the accepted
   open-XYZ/B base-only or donor environment, excluding sugar/backbone and retaining
   between-base mismatch. Freeze XYZ/B/f′ and demonstrate a small fixed-Q f″
   response set. The existing f″ worker uses model phases without external HL;
   phase lineage alone does not qualify a downstream MLHL policy. Establish A04
   regeneration/retirement authority before broad grids or campaigns.

Do not repeat completed construction, discovery, phase parsing, native input
capture, group membership or scale-normalization checks without a changed input
or unresolved question. Do not disable weight optimization, loosen protected-state
checks, clamp high B or change chemical state merely to obtain a pass. Routine
donor-state automation remains deferred; the known neutral N3–H declarations and
19 November neutral/anion comparison remain explicit. General free-metal screening,
mixed-species producers and no-metal continuation are later A03/A06/A07 work;
the standard I/Br/Se route does not already provide them. A09 hydration remains
post-development. Mixed Au/Ag, clusters and anomalous-background cases follow the
first qualified endpoint; cluster rotation and coupled DNA accommodation retain
their [explicit contract](metal-restraint-builder.md#cluster-placement-and-coupled-dna-accommodation-20-november-intent).

## Mixed FANA/DNA crystals with declared metal sites — queued 4 December

**A01 transfer audit; optional A07 reconstruction benchmark.** The near-term
paper task belongs to [Cedar Q09](https://github.com/vecchioni-lab/NASolve/blob/cedar/docs/cif-doctor-completion-queue.md#q09--complete-l-dna-and-fluorinated-sugar-workflow-transfer):
repair each nearly solved model against **that crystal's own marked diffraction**,
with its known metal site explicitly protected and audited. Alder supplies the
site/parameter audit; Willow supplies declared strand and symmetry continuity.
The later drawing-to-placement benchmark belongs to
[Birch's design-first search owner](https://github.com/vecchioni-lab/NASolve/blob/birch/docs/campaign-model-roadmap.md#design-first-triangle-search-bodies-and-the-locked-3t17-control).
It starts from the drawing, explicit FANA card and declared metal/donor information;
it must not quietly use the nearly solved coordinates as a search template.
This is queued scope, not a native run or a new supported-chemistry claim.

Minimum inputs are (1) a checksummed crystal-specific model/reflection pair with
cell, space group/setting, observation labels and original Free-R assignments;
(2) physical strand/site mapping and a FANA/DNA card declaring sugar hand,
fluorine stereochemistry, base identity, linked/terminal state and qualified
source dictionaries/atom maps; (3) metal element, proposed count, oxidation and
coordination state (unknowns explicit), metal/donor atom IDs including alternate
conformers, donor protonation/tautomer assumptions, intended pair/duplex and
relevant symmetry operators plus lattice translations; and (4) an explicit
protected/mobile XYZ, B, Q, f′ and f″ scope, intended bonds/angles with target,
width and source, and known experimental constraints. Wavelength/anomalous labels
and phase source/hash are required when anomalous evidence or phases are used;
absence is recorded, never filled by analogy with another crystal.

Keep a **declared coordination hypothesis** separate from **density evidence**.
The first specifies proposed donors/count/state and restraint targets. The second
records map coefficients and their exact model/data provenance, map levels,
local support/residuals, work fit and held-out evaluation; anomalous evidence is
reported only when present and qualified. A restrained bond agreeing with its
target is not independent evidence for that bond. A known site can constrain the
repair without proving count, occupancy or oxidation state. Do not optimize or
select alternatives against Free-R; reserve it for the declared evaluation.

Canonical versus chemistry-aware search siblings must retain the same physical
metal-bearing duplex, donor/base identities and intended pairing, chemical card,
site inventory, symmetry mates and strand connections, observation selection,
original Free-R membership, phase policy and scoring/refinement budget. Carry
stable physical IDs through any renumbering or crystal-image change. Any canonical
surrogate substitution must be explicitly mapped and declared; it cannot silently
replace a metal donor or change metal count. Restore the same target chemistry
before matched downstream refinement. Differences in initialization/representation
are the tested variable; additional chemical alternatives need separate labelled
hypotheses. A nearest-image choice cannot independently tear a coordinated site
or cluster across symmetry.

**Audit available now:** a bounded read-only comparison using Alder's existing
[protected-site and source/return owners](metal-ordinary-receiving.md#numbered-mixed-return-and-ordinary-review--30-november)
and Cedar's source/chemistry checks: input hashes, physical atom/donor mapping,
coordination distances/angles, base/sugar/link retention, symmetry context,
protected XYZ/B/Q/scattering changes, original reflection/Free-R membership and
matching model/map provenance. It can list preserved, changed, missing or
unqualified evidence before and after Cedar repair; it does not qualify a new
native consumer or accept a model. Capture-only evidence cannot establish protection
between checkpoints. No new FANA/metal dataset has been audited in this note.

Acceptance: one crystal-specific before/after report retains the declared metal
site and chemical/link identities, explains every permitted parameter change,
and exposes unresolved map/geometry disagreements. Broader reconstruction follows
only after A01 readiness and a predeclared A07 input/held-out-reference boundary.
Environmental B comes from the accepted open XYZ/B result; A02 quantitation remains
separately gated. Store models/maps and input manifests locally under their existing
owners; commit only generic planning text. Reuse compact records and shared pristine
parents before trial fan-out (A04).

Prior-work check: the existing A01 protection boundary, shared-owner table, A07
mechanics milestone and ordinary receiving descriptor already cover the reusable
pieces. Git history through `9cabca22` contains no FANA-specific entry in this
roadmap/handoff. The remaining gap is a case-bound transfer audit, not another
metal executor or a rerun of the FT qualification panels.

## Shared interfaces: reuse rather than parallel implementations

| Owner | Reuse boundary | Not conferred by that boundary |
| --- | --- | --- |
| Cedar preparation/refinement | `refinement_prepared_backbone`, `refinement_phosphate`, ordinary AutoRefine, registered physical phosphate/link chemistry, exclusions and native image forces; shared process/output/storage owners | A private successful fit is not an ordinary prepared parent. Reported target/weight diagnostics do not qualify metal chemistry or change frozen source-policy identity. |
| Willow topology/inspection | Logical site/image registration, representative transport, bounded placement, existing model/map readback; `topostitch_phased.NativePhasedGuard` and `topostitch_endpoint.audit_masked_endpoint` only at their qualified scopes | Six-atom coordinate-only receiving does not authorize whole-duplex/group-B/metal motion. W287 annotation replay is not prepared-input or chemistry authority; W288 local geometry is not an accepted diffraction endpoint. |
| Alder metal refinement | Explicit protected XYZ/B/Q/f′/f″ scope, live mixed-target checks, metal recipes, environmental B, frozen response/count comparisons and branch admission | Source/state protection and timing do not establish structural correctness, converged f″ or a selected solution. |

The [ordinary receiving contract](metal-ordinary-receiving.md#ordered-integration-steps)
owns the ordered integration boundary. Preserve historical native payloads and
receipts; use existing phase, symmetry, map and process owners instead of creating
a second executor, protection scheme or map parser. Upstream newer interfaces are
dependencies to receive, not evidence that they are already on this Alder base.

## Local storage audit — 26 November

At `5d2eeed9`, the clean worktree occupied 75.35 MiB allocated; branch-owned local
artifacts occupied 2.65 GiB across 236 immediate directories. The largest FT
foundation, triage, force and local-preparation directories remain referenced
scientific evidence, not disposable caches. They were retained along with all
unique runs, unrelated dirty work, collaboration notes and science checkouts.
Only the ignored pytest cache was retired: five reproducible cache files, 3,872
logical bytes / 20 KiB allocated; its failure cache was empty and exact-path
reference searches found none. This is small housekeeping, not bulk recovery.

The local audit receipt is `branch-artifacts/Alder/docs-audit-20261126-01/`
under the usual NASolve artifact anchor. Detailed per-experiment roadmap prose
was consolidated into this queue; its exact pre-audit content remains in Git and
the scientific handoff retains underlying evidence. No product code, tests, native
jobs, branch integration, artifact schema or deletion policy changed.

## Merge checkpoint

Shared source qualification and delivery are recorded in the
[root handoff](development-handoff.md) and [receiving compatibility report](metal-release-compatibility.md).
Earlier rehearsal conflicts and failed full-gate evidence remain in Git and the
immutable handoff archive; they are not the current integration state. Agree the
destination with project owners and preserve existing scientific records and
readers. Merge readiness does not close a scientific milestone or qualify a
complete automatic screen. Protected continuation and Willow schema-7 intake
still require explicit receiving work.

## Post-merge milestones

| Milestone | Current evidence | Post-merge completion gate | Dependencies |
| --- | --- | --- | --- |
| **A01 — Ligand geometry and open XYZ/B foundation** | PARTIAL; genuine public XYZ/group-B dispatch, ordinary REVIEW publication and installed relocation qualified; FT_Hg chemistry/fit and protected continuation remain | Qualify exact source chemistry, linkage/terminal context, all intended NARestraints and metal recipe terms; demonstrate open XYZ/B refinement, explicit phase/Free-R policy, active-state B export and inspectable maps. FT_Hg first, then mixed Au/Ag. | Merged development base |
| **A02 — Controlled f″/Q quantitation** | PARTIAL; frozen fits, B environments and matched comparisons implemented | Use qualified endpoints; freeze XYZ/all ADPs/f′, prepare metal B from the refined environment, and qualify Q/start/budget responses, mixed elements, cluster sums/cancellation and anomalous-background controls. | A01 |
| **A03 — Editable recipes and structural alternatives** | PARTIAL; recipe core and candidate comparisons implemented | Source-backed ligand/metal-state targets, saved editable recipes, count/identity alternatives, optional chi flips and multiple/adjacent sites; preserve ambiguity and human choice. | A01–A02 |
| **A04 — Lean storage and regeneration** | PARTIAL; [inventory/forecast, compact projection and exact input transport](metal-campaign-storage.md) implemented; explicit parent transport, retained execution/cold review and compact publication with declared protected references qualified on bounded controls; v1 one-shot admission and opt-in mixed-scope ledger admission qualified on small controls; ordinary parent closure and retained-child budget admission qualified; owned native preflight qualified; whole audited-session admission and successful/verified-stopped-failure settlement qualified; sealed partial-preflight settlement, read-only held-session diagnosis and forward session/reservation process binding qualified; unsealed-attempt recovery, accepted scientific regeneration, scheduler-wide accounting and pruning pending | Shared pristine parents, compact frozen-trial records, protected important nodes, size-capped map retention, cold native regeneration, crash-safe retirement and campaign disk reservations. | Qualified A01–A02 examples; before large fan-out |
| **A05 — Dedicated GUI co-design session** | OPEN; earlier sketches and inspection viewer are starting points | Scientist and developer jointly walk through real cases, debate navigation/controls, compare alternatives and agree a usable modular design with recorded decisions and usability checks. | Representative A02/A03 evidence; can run alongside A04 |
| **A06 — Campaign and GUI integration** | PARTIAL; identities, navigation and inspection mechanisms exist | Connect the agreed GUI to bounded multi-dataset execution, structures/sites, compact comparisons, branching history, maps/Coot, selection, reuse and recovery; include no-metal/empty-frame policy. | A02–A05 |
| **A07 — Reconstruct known metal solutions through the mechanics** | OPEN; solved references and diagnostic fixtures available | Reconstruct defensible solutions from declared experimental inputs and general NASolve mechanics, with reference models withheld from construction/search; record intervention and remaining ambiguity against predeclared criteria. | Mechanical rehearsals through A01–A03; campaign demonstration after A06 |
| **A08 — Supported feature completion and release** | OPEN | Complete end-to-end scientific/human review, independent/negative controls, installed/relocated/native integration, compatibility and release regression; publish the supported scope and remaining limits. | A01–A07 |

A01 includes saved-map, recipe/frame and scale controls, plus an exact stopping
replay of a longer geometry-only preparation. None supplies an accepted f″ parent.
The native stopping receipt is a reporting mechanism, not an automated repair or
new acceptance gate. Source-phosphate-state and open-fit geometry questions remain
with their owners. See the current handoff before extending these controls.

The 28 November replay audit adds one concrete **A04** requirement: regeneration
records must bind the compiler/workbook provider and establish that the recorded
provider remains available. Deduplicate those shared dependency resources across
trials and campaign nodes. A software upgrade that changes those fingerprints
requires an explicit new derivation; original evidence keeps its original meaning.
[Observed compiler boundary](metal-release-compatibility.md#two-distinct-frozen-reader-boundaries).

Statuses describe evidence already available, not completed post-merge work.
A01–A03 feed both the storage controls and GUI session. A04 must be qualified
before scaling native jobs; a large campaign is not the way to discover an
unbounded storage policy. A07's small mechanical rehearsals start early rather
than waiting until every interface is finished.

```mermaid
flowchart LR
    M[Merged development base] --> A[A01 Geometry and open XYZ/B]
    A --> B[A02 Frozen f-double-prime and Q]
    B --> C[A03 Recipes and alternatives]
    B --> D[A04 Storage and recovery]
    C --> E[A05 GUI co-design]
    C --> F[A06 Campaign and GUI integration]
    D --> F
    E --> F
    F --> G[A07 Experimental-input reconstruction]
    G --> H[A08 Supported feature release]
```

## Deferred donor-state research and post-build feature

The approved matched neutral/deprotonated DF–Hg–DT research comparison has
completed without closing A01. It is not routine donor-state integration. Preserve
the approved plane
policy and Hg restraint terms, qualify the compared sources and site/link
contexts, and disclose generation differences that confound attributing the
heavy-atom response to H loss. A model without H3 coordinates does not by itself
resolve the dictionary's chemical state. Reuse C409's isolated qualification and
site map rather than repeating them; they do not qualify a linked refinement.

Routine donor-state selection, generation and workflow integration are explicitly
post-build work, outside the current A01–A08 completion gates. The broader A03
recipe intent does not pull this deferred feature back into the immediate queue.
A01 remains partial and A02 remains gated on a qualified open XYZ/B endpoint;
no chemistry, geometry or scientific acceptance requirement is waived. No further
donor-state jobs or routine implementation are queued by this result.

## A05: a working GUI session, not only visual polish

A bounded 27 November improvement adds editable saved-map σ levels, exact map
source/labels in compact details and matching Coot levels. Defaults and science
remain unchanged; focused and real-map checks pass. Browser layout/usability still
needs user review, and this does not close A05.

Schedule a dedicated collaborative session using actual saved single-metal,
mixed-metal and cluster results. Earlier sketches are design evidence, not
validated scientific outputs. We should debate the workflow and test alternatives
before building another large layer of controls.

Walk through choosing a dataset/site, understanding the current geometry,
editing a recipe, requesting refinement or a Q/f″ comparison, inspecting maps,
backtracking to another geometry and pinning a solution. Ask what the user needs
to decide at each step; keep advanced chemistry, fit settings and provenance
compact until opened. Record agreed choices, rejected alternatives, unresolved
questions and a small set of tasks the final interface must support.

The 25 November parameter-protection checkout is an explicit visual reference
for this session: `ScienceCheckouts/Hazel/2026-11-25_parameter-protection/normalization-runtime-display-v2.html`
(PNG and editable SVG alongside it). Carry forward its compact evidence stages,
clear incomplete-state styling and readable metrics. The proposed interface must
let the user toggle which evidence is visible for **one solve or a whole campaign**,
while keeping dataset/site/geometry scope clear. This is a design requirement for
A05/A06, not an implemented GUI. Rwork display is capped at four significant figures;
full-precision source evidence remains available.

User-selected exemplars are collected locally in
`ScienceCheckouts/exemplary images/index.html`: the 24 November FT_Hg base-pair/
metal-pocket and phosphate figures (PNG/editable SVG), plus the original
parameter-protection HTML layout. The gallery preserves source links/checksums
and scientific caveats. Reuse the faint atom constellation, sparse labels, soft
map contours and matched comparison scale; a visual exemplar is not a selected
scientific solution. No crystallographic inputs are duplicated there.

Specific design topics include:

- Clear dataset/structure/site context and easy switching, with a sensible first
  selection and an explicit link between each result and its geometry branch.
- One compact trial row or small grouped row set for all its sites, expandable
  details, and side-by-side geometries. Prioritize Q (occ), fitted/expected f″,
  ratios and group/per-element responses; keep cancellation visible.
- Fit-to-atoms, understandable rotation/pan/zoom, light connectivity, distinct
  metal styling and non-overlapping labels that disappear at distant zoom.
- Recipe editing, metal state and ligand overrides without exposing unnecessary
  implementation details; reusable interface modules as the design evolves.
- Soft map controls for ordinary/difference/anomalous maps, direct Coot access,
  meaningful tree navigation and clear selected/pinned/recoverable states. Show
  editable contour levels and normalization: the retained FT pocket shares a
  negative region at −1.5σ but none of its three centres crosses −3σ. Empty display
  contours cannot mean a clean site or trigger atom/count decisions.

Close A05 when, in an agreed prototype, the user can follow where a row came
from, compare competing solutions, inspect their evidence and choose or defer
a branch without needing the CLI. This is a usability design gate; implementation and native correctness
remain A06/A08 work. A pretty mockup alone does not close it.

## A07: reconstruct solutions with limited prior knowledge

The test is more demanding than refining a supplied solved structure. Freeze
and record each request's allowed inputs before its run:

- Experimental reflections, original Free-R flags and wavelength metadata.
- Sequence and ligand identities from the experiment and authoritative chemistry
  definitions, plus a generic frame/model-search route appropriate to NASolve.
- Candidate elements and genuinely known experimental conditions, including
  whether reduction/clusters are plausible. Optional site or stronger chemical
  information must be explicit and reported as an additional prior.

Use the MR → PostMR/ligand preparation → AutoSol/phase/site mapping → restrained
open XYZ/B → frozen anomalous/Q → candidate-review mechanics. Preserve AutoSol
failures and the declared metal-free continuation policy. Do not seed from the
human-solved model, copy its metal coordinates/occupancies, use its final metal
count/identity as an unstated input, or encode dataset-name-specific answers.
General recipe families and chemical knowledge are allowed; reference-derived
case-specific geometry is not evidence of reconstruction with limited priors.

For A07 reconstruction qualification, keep human solutions for **endpoint comparison only**. Their XYZ/Q/B snapshots
may be useful, but their stored f″ values may be absent or reflect a later
refinement stage and must not be treated as fitted truth. Coordinate comparisons
must respect symmetry and atom correspondence. Compare local chemistry,
coordination, metal placement/count/identity where identifiable, Q/B plausibility,
f″ response, ordinary/anomalous maps and the recorded Rwork/Rfree context.
Rwork below 0.30 is the existing target, not sufficient scientific acceptance;
never change Free-R membership to improve a result.

A separate, explicitly reference-seeded cluster diagnostic may start from the
supplied solved structures to test rigid pocket rotations, a symmetry/permutation
null control and coupled DNA accommodation before re-evaluating f″. This is an
A03/A02 mechanics test, not A07 reconstruction evidence. The
[orientation-control contract](metal-restraint-builder.md#cluster-orientation-controls-and-exploratory-relaxation-22-november-intent)
records this distinction and a separate noncommitted MD/relaxation feasibility
question. De novo cluster qualification continues to withhold solved coordinates.

The panel starts with **FT_Hg** and **FF_AuAg**, then covers **7CCA_Ag4**,
**7CCA_Ag6**, **FF_3Ag**, **iCiU_Ag**, and **PP_Hg** when its PDU ligand gate is
qualified. Include unresolved cluster geometry, mixed identity, iodinated
background and two-Hg slip alternatives. Exact fixture inputs and numeric
outputs stay local. A separate campaign demonstration stages these cases together.

Predeclare the input contract, resource limits, generic search/recipe policy,
comparison criteria and expected level of human involvement. Record all manual
interventions and stronger-prior retries. An auto run, a guided recipe selection
and a manually rebuilt answer are different results; do not combine them into
one success claim. If development uses a reference to tune a rule, record that
and require independent or withheld controls before claiming generality.

For each known-positive case, report **reconstructed**, **plausible but ambiguous**,
or **unresolved**, with the actual supporting evidence. Honest failure handling
is necessary but does not count as reconstructing that positive case. The gate
remains open for missing demonstrations or unsupported claims. Where the data
cannot distinguish alternatives, recover and expose defensible candidates rather
than force a unique answer. Include negative/failed controls to test that the
mechanics do not manufacture metals merely because a screen was requested.

## Feature-completion finish line

After A01–A08, a user should be able to start a bounded single-wavelength metal
campaign from experimental inputs, obtain qualified geometry candidates, explore
controlled anomalous/occupancy evidence, inspect/select alternatives, and reopen
or regenerate results within a disk budget. No-metal, failure and ambiguity are
usable outcomes. A pilot must demonstrate the whole flow, including recovery,
not just separately passing components.

MAD, wider chemistry/oxidation-state coverage and additional search heuristics
remain later extensions. They are not hidden conditions for the initial
single-wavelength release or for the earlier integration merge.

## A09 — Post-development hydration shells and counterion coordination

**DEFERRED — after the main NASolve build and A01–A08 core feature work.**
This is not a current development priority, merge condition or initial-release
requirement. Recorded investigator intent: 19 November 2026.

Enable this mode when the reported resolution is **better than 3 Å**
(`d_min < 3.0 Å`) **or the user explicitly flags it**, including at lower
resolution. The trigger permits investigation; it does not establish that a
particular shell or ion is supported by the data.

Support water shells around metals and searches for candidate counterions such
as Mg. Represent the **coordination sphere explicitly**: metal identity/state,
coordination number and geometry, each ligand's chemical identity and donor atom,
water versus direct macromolecular coordination, and incomplete or alternative
shells. These choices must be GUI-editable and persist in recipes rather than
being inferred solely from a generic metal atom. Include six-coordinate Mg
hypotheses and intact CoHex complexes, without forcing every site to have six
resolved waters. CoHex's six ammine ligands are chemically distinct from a water
shell; retain that distinction in dictionaries and generated restraints
([RCSB CCD NCO](https://www.rcsb.org/ligand/NCO)).

Reuse the source-backed ligand/ion knowledge, editable distance/angle restraints,
expanded site view, map inspection and bounded XYZ/B refinement. Compare
supported complete, partial and absent shells and alternative ion assignments;
record unresolved coordination instead of filling every proposed position.
Qualify representative water-shell, Mg and CoHex cases, including negative or
ambiguous controls, before offering automatic adoption. Anomalous evidence may
contribute where informative; it must not be the only way to assess a counterion.

### A09 follow-on — water-placement inspector and recipe comparison

Prioritize a dedicated inspector for **sub-2 Å** data, with explicit user access
for borderline or noisier cases (including the motivating approximately 2 Å
CoHex environment). This is part of deferred A09, not an extra current milestone.
The recipe window should propose and compare placements in candidate density
features, exposing water/ligand distances, clashes, coordination geometry,
occupancy/B behavior and the matching model/map view. Distinguish surrounding
waters from the chemically defined ligands of an intact complex.

Use bounded batches analogous to the f″ search interface, but with declared
structural refinement: compare empty, partial and alternative placements, then
rank candidate models using recorded local density fit and residual density,
geometry and refinement stability. Preserve close or conflicting candidates for
review rather than forcing a winner from a noisy score. The purpose is to reduce
dependence on unaided visual intuition while keeping the numerical evidence
inspectable. A proposed water is not accepted solely because it fills a peak.

Before comparing scores, pin observations/Free-R flags, starting parent, restraint
and refinement policies, map coefficients/scattering policy, local masks and
normalization. Keep initial and post-refinement evidence distinct, and show when
map changes or an unsettled fit prevent a fair comparison. Treat model-assisted
map agreement as supporting evidence, not independent validation; define and
qualify score calibration and acceptance thresholds using representative known,
absent-water and ambiguous cases before automatic selection. No particular score
or numerical threshold is settled by this design request.

Retain the important starting/selected geometry nodes, compact per-candidate
measurements and exact reconstruction inputs. Apply task-specific A04 storage
rules to intermediate models/maps, with size assessment before any retirement;
water movement is not the frozen-coordinate cheap f″ case. Tie this inspector to
the later A05 GUI co-design and shared chemistry/map owners, rather than creating
an independent water dictionary or refinement executor now.

Adding or moving waters/ligands changes the structural model and creates a new
protected geometry parent under A04. It is not an expendable frozen-f″ parameter
point. Only subsequent trials that satisfy the existing freeze contract use the
lean incremental retention profile. No shell search, water placement, new GUI
control or native run is implemented by this planning entry.

## Existing implementation evidence (historical checkpoint IDs)

| Update | Scope | Status |
| --- | --- | --- |
| A37 | Fresh MR/PostMR/AutoSol and screenshot-settings rehearsal | Private diagnostic; chemistry and production protocol qualification open |
| A38 | Native trial map/Coot inspection and chemistry discrepancies | Mechanism tested; GUI inspection and target-library work remain |
| A39 | Matched signed cluster responses from saved frozen fits | Implemented and pushed; accounting/provenance evidence, not accepted atom counts |
| A40 | FT_Hg foundation plus storage/roadmap scoping | Preparatory A01 native comparisons; scientific gate open |

A40 resumed as preparatory A01 work. Source-preserving linked DF, explicit
NARestraints and actual-state B export have native evidence. Matched open XYZ/B
comparisons and a source-supported missing-plane derivative are recorded in the
[current handoff](metal-development-handoff.md). Supported mechanics checks pass;
formal-charge readback remains unsupported and scientific geometry/fit review
remains open. No new f″ fit or checkpoint adoption is implied.

## Handoff discipline

Update this queue, current handoff and scientific limitations together at each
substantial result. Use focused tests for affected behavior; broaden for changed
shared contracts or release integration. Record exact native/software versions,
complete versus dry execution, source revisions, input/output hashes and process
shutdown. Keep scientific artifacts local and immutable. Internal working names
are not scientific feature names.

Coordinate chemistry/native runtime and storage primitives with Cedar; coordinate
campaign ownership, navigation and shared budgets with Willow/Pine. Do not fork
shared validators or assume a peer's success qualifies this dataset. Retain
important tree nodes; incremental retention depends on the operation. A source
push is neither a merge nor scientific acceptance.
