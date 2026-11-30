# NASolve development handoff — Willow

**W322 active compatibility checkpoint, 2026-11-30.** Integrating published
main `f7d8bc44b7c716402ab910a440be3adf3a592fcc` into Willow `6aef5b9e`.
Only the shared connection reader, sulfur inspector and main CLI change in
production; the current TopoStitch and frozen worker code are retained.
Saturday's combined rehearsal was focused, not a combined full gate. The actual
merged tree and installed package require validation before this checkpoint closes.
No new native run, overlap experiment, model edit or metal-child admission.

**Shared Cedar release context:** the new command reads an explicitly declared
phosphorothioate connection, its source roles and crystal image. Ambiguous or
undeclared links remain review findings. D:4 sulfur construction/refinement is
still a separate Q07 gate; the four-site parent remains the accepted selection.
Use the [Cedar completion queue](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run)
and [capability table](cif-doctor.md#current-capability-boundary) for current scope.
The complete [incoming release handoff](https://github.com/vecchioni-lab/NASolve/blob/f7d8bc44b7c716402ab910a440be3adf3a592fcc/docs/development-handoff.md)
is retained in Git rather than copied into this Willow queue.

**W321 explicit connection-scheme audit, 2026-11-28.** Two individually passing
connection pairs can reuse periodic atoms under different labels. The opt-in
`--audit-scheme` now checks chosen ends together using existing orbit/incidence
owners. The synthetic lattice-copy case exposes 84 coincidences; the distinct
control passes only its selected scope. No model moves and no connection is chosen.
Code `cacad3ab6c7dd341d4e467bd436903f510bd1e59` passes 219 source and 219 relocated-installed
checks; the complete suite passes **14,763 tests and 328 subtests**, with
18 scoped skips. F02/S03 remain partial.
[Method, exact validation and limits](topostitch-periodic.md#explicit-multi-edge-image-audit-w321).

**W319 installed refined-child inspection, 2026-11-28.**
`nasolve-topostitch-view` now opens the exact saved child refresh through installed
history/image owners. Supply `--run`, `--parent-preview` and `--refresh-sha256`,
plus optional alternatives and saved preference. Each cut shows the viewed child,
current model at creation and parent; opening it changes neither selection nor
review authority. Code `65765a4bdd6b3c0716c4cd68869304152a5c8621` passes 123 source
and 123 relocated-installed checks. The declared W316 real example passes 13
checks: two 862-atom cuts, identical HTML after relocation, `refine-004` viewed
while `postmr` stays current, wrong digest refused and all original inputs unchanged.
[Exact evidence and limits](topostitch-periodic.md#w319--reopen-cuts-of-the-refined-child-through-the-installed-command).

**W320 shared Alder boundary:** the real 858→859 Hg insertion is a separate
`BUILT_REVIEW` hypothesis, not refinement descent or a registry child. Seven
manifest files verify and the original DNA-only parent remains byte-identical
and current. [Responsibility handoff](topostitch-preview.md#metal-containing-parent-handoff-w320)
requires Alder/ordinary admission of the metal-containing parent before Willow
binds a fresh cut and follows its same-inventory child. No new code or refinement.

**W318 remains the release foundation:** published release `c9127dda` is integrated;
its full suite at `48319ea3` passes 14,738 tests and 328 subtests with 18
scoped skips. W319 is a focused read-only caller patch, not a new full-suite or
native-refinement qualification. This qualification is Willow-specific. Rowan owns
Cedar/Pine/main; Linden owns Willow.

The [0.2.0 public workflow guide](current-behavior.json) describes the commands
released on main; this branch retains its additional TopoStitch commands.
The final Cedar candidate also separates dictionary comparison from assessment
and recognizes three proven-equivalent historical assessor identities during
readback. Historical NARestraints/compiler and workbook pins still apply; see
[reopening old preparations](cif-doctor.md#reopening-older-checked-preparations).

**Prior science-support edge, W317/W316:** maintained receiver at W310
`29fded465e95878677670be15d3c8f4999224854`. Latest native movement/endpoint derivative diagnostic: **W315**; latest refinement:
**W304** (same genuine ordinary PDU parent as W300); latest density audit: **W304**.
W298 remains the separate endpoint-base/whole-model density audit; do not conflate sources.
The [audited roadmap](topostitch-roadmap.md) owns status and the next decision;
[periodic evidence](topostitch-periodic.md) and [API contracts](topostitch-preview.md)
own exact methods, commands, hashes and limitations. This handoff is not a run diary.

<a id="read-this-first-current-development-edge"></a>
## Current development edge

The original aims remain: TopoStitch should realize an intended periodic DNA
connection with supported chemistry and diffraction; Pine should offer a faithful
ASU cut with persistent human review and a reproducible refinement child. Both
must work without an AI service. A representation change does not repair a gap.

| Available on the Willow branch | Proven scope | Remaining gate |
| --- | --- | --- |
| Explicit end/image inspection and placement | Registered canonical ends, bounded paired-window proposals and saved previews | Arbitrary-model inference, physical partner capacity, general density-supported deformation |
| Local native phosphate receiving | Default six-atom route plus explicit unphased sugars or canonical endpoint bases; installed preflight and fit complete with original context/data | Wider paired/base motion, packing acceptance and ordinary campaign adoption |
| W297 endpoint-base experiment | 37 moving/825 held; join 1.60863 Å, pair angles 17.9→11.3° and 4.0→1.5°; all atoms, B/Q and six sugar hands preserved | Residual torsion 2.683σ, one stack angle worsens and both bases remain weak in maps; Rwork/Rfree 0.313/0.361, unselected |
| Whole-original-asym diagnostic CIF export | W272–278 preserve qualified source categories, images, tensors and backbone coverage; save/replay/inspect available | Mixed-fragment entity policy, native TLS restart, genuine source/parent join and persistent operation/refine loop |
| W299–W302 joint recut and restart | Exact-parent/direct-child refresh, saved readback and existing-inspector integration preserve both links and 862 atom identities; W300 ordinary restart verified | Installed read-only child/cut caller delivered in W319; integrated human review/edit/adoption and full seam acceptance remain open |
| W286/W287 connection review | Source/row/evidence-bound unapplied proposals and independent saved-report replay | Explicit metadata authority, application and separate chemistry/export/native admission |
| W290 endpoint-map comparison | Same 1,909 indices/124 Free-R; P near 2.52σ in both maps, weak fixed sugar support | Explicit coupled-window chemistry/packing before broader native motion; no map-based acceptance |
| W292–W296 coupled-sugar scope | Source geometry, native derivatives, actual live definitions, sugar hands/pucker and C1 plane tradeoff checked; no plane removed | Full returned packing-review intake, physical partner authority and whole-duplex motion remain open |
| W291 pre-motion scope review | Existing terminal/interior windows expose moving residues, fixed anchors/context and adjacent links without rendering | Genuine PDU has no declared duplex partners; wider chemistry/native motion remains gated |
| Offline model/density and cut inspection | Installed renderers, map/model roles, saved preference and trusted export views | General stage/campaign integration and supported human edit/re-enter/refine lifecycle |

**Availability is branch-specific.** Willow retains all five
`nasolve-topostitch-*` entry points alongside the published Cedar/Pine 0.2.0 code.
The default local Pine worktree has not been changed by this reconciliation.
Published-main ancestry and this Willow composition are verified; these checks
do not by themselves qualify another branch or a scientific repair.

The [W288 result](topostitch-periodic.md#w288--the-original-pose-catches-up-under-matched-coordinate-weights)
weakens the earlier unique-initialization/basin interpretation of W241: much of
the contrast disappears when coordinate coefficients match. Final endpoints
differ by max 0.06113 Å, RMS **0.03359 Å over the six movable atoms**. The smaller
all-atom RMS includes 856 unchanged atoms. Native bulk/scale and likelihood
nuisance state were not frozen. This local experimental receiver is not a new
maintained fixed-weight product mode or recommended production weight.

## Next decisions

**W322 acceptance:** reconcile the published-main source exactly, run affected
connection/CLI/TopoStitch tests and the smoke profile, then the unfiltered full
suite and a relocated installed check. Pin NARestraints 1.1.4 in a private test
environment; keep the older native captures' own reader pins. Retain exact source,
test, wheel and worker digests. Only after this closes, choose the smallest real
strand/register evidence gap from the existing registration/discovery contracts.

**W321 completed scope:** cross-edge capacity observation is installed and tested.
All 15 original image helper definitions and ten frozen worker policies are
unchanged. The initial full run incorrectly used NARestraints 1.1.3; untouched
`ad9addac` reproduces the UY1 role conflict. Matching W318's actual 1.1.4 pin fixes
the environment, with 85 affected/control checks passing and no product workaround.
The interrupted attempt and diagnosis remain in the existing W321 evidence anchor.
No native job was launched. Complete molecular identity, physical scheme selection
and broad geometry remain open; do not interpret a scoped audit as acceptance.

**Next-step reuse audit:** the registered inspector already composes declared
strand discovery/site mappings with W321 and retains incomplete registration
coverage in the top-level report. Inspect that existing composition before adding
an adapter. Registration proves declared correspondence, not physical copy
identity; a consumer must not promote the scoped partner count alone into
acceptance. Identify a concrete missing reviewed-copy declaration before new code;
do not create another strand-discovery or periodic-graph owner.

**Checkout queue, 28 November:** W319 delivers the installed P05 inspection
caller. W320 identifies the parent/atom-inventory boundary with Alder. Next,
receive an explicitly admitted metal-containing parent and genuine first child
before building one fresh cut; do not treat the hypothesis as a checkpoint. Preserve
W316 as the settled joint lifecycle experiment and park P02's browser exercise.
Before another D7/C8 fit, obtain discriminating spatial-density or chemistry-context
evidence. Broader motion and physical oligo/entity assignment still need reviewed
declarations. Do not repeat a fit, add a viewer or invent metadata authority to
fill the integration interval.

**P02 independent follow-up, W317:** actual-browser qualification of the existing
W316 two-cut page stopped before loading: the in-app browser rejected its local
file protocol and explicitly prohibited workarounds. No rotation, cut switching,
download or browser reopen was exercised. Keep P02 partial; W316's synthetic
preference remains installed-backend evidence only. No new viewer or repeat fit.
A later user-driven local interaction or independently authorized supported
environment can close this specific browser gap.

**P05 delivered read-only caller:** W319 connects W316's verified-child, alternative
cut and saved-preference lifecycle to the existing installed command. W318's
history/image owners remain unchanged, and `map_origin`/`preparation_attempt`
retain distinct meanings. Source and installed checks plus the declared real
saved-run replay pass. The scene explicitly separates viewed child, current
selection at creation, retained-parent cut and alternative cut. No selection,
review approval or chemistry authority is synthesized. [Contract](topostitch-preview.md#installed-refined-child-cut-inspection-w319).
The full GUI action/refine loop and actual browser interaction remain separate
open gates. W320 resolves responsibility for the next Alder seam: placement/admission remains
Alder/ordinary-owned; Willow waits for explicit qualified parent/child references
and keeps the complete-inventory descent checks. An unregistered metal retains
its source image; no coordination bond or anomalous-scattering claim is inferred.

1. **Stitching:** W297 is the new unselected endpoint-base comparison against
   W296's sugar-only control. It improves pair tilt but does not recover clear
   base density. [W298](topostitch-periodic.md#w298--audit-whole-model-density-before-wider-motion)
   finds weak base samples throughout the model and reproduces the cancellation
   already present in saved atomic/mask/scale components. This does not identify
   the correct B, solvent, placement or processing model. All parent B/Q stayed
   fixed. Do not widen motion, reset B values or tune to Free-R from this result.
   A matched fixed-XYZ grouped-B sensitivity is parked: Refine Doctor calls
   ordinary `execute_autorefine`, and these experimental outputs lack a registered
   checkpoint parent. Rowan confirmed that no independent owner was identified;
   do not manufacture ancestry. Continue an independent documented Willow/Pine gate.
   Native packing is now observed after hook restoration, with two extra calls
   per phase and fixed-policy/model/data checks. It remains raw evidence, not
   full-capture authentication or acceptance; post-release total energy is not
   the refinement objective.

   **Scope boundary:** only B1/B7 were released. Frozen registration still maps
   B1–B7 only, with no declared duplex pairs and two representation boundaries.
   A-chain partners and neighbouring junctions stayed held. Their observed native
   contacts/NARestraints guesses do not establish experimental oligos. Broader
   movement needs reviewed partner/image/mobility declarations; reuse existing
   window owners, which do not traverse changed images or representation seams.
   Source is the 5W6W-derived central-strand/PDU model, not FT or 8D93.

2. **Pine integration:** W300 completes a bounded ordinary `refine-003` →
   `refine-004` restart with both connections and a freshly checked whole-C cut.
   Child is unselected, preview unreviewed; Rwork/Rfree improve to 0.199/0.267 but
   local geometry is mixed. **W301** maintains the successful composition through
   existing checkpoint/descent/registration/preview owners. Exact lineage, input
   hashes and image/atom correspondence are required; changed child always gets
   a fresh unreviewed proposal. **W302** now rederives saved refreshes against the
   genuine run and parent/child packets before graphical consumption; a sidecar
   alone remains insufficient. The inspector separates physical movement from
   image shifts and requires fresh review. **W303** now presents the original
   ASU and retained whole-C cut of that exact child through the existing
   comparison/preference owner. A 32.15 Å display gap becomes a local 1.658 Å
   bond without physical motion; the B7→B1 cycle still needs an image edge.
   Neither preference nor approval is fabricated. **W304** adds the ordinary
   three-cycle sibling: Rwork/Rfree 0.1891/0.2660 versus 0.1989/0.2673, improved
   image distances and worst angles, mixed periodic torsions. D7→C8's period-one
   torsion remains at 99.7% barrier height; B1 P/OP1 density is weaker than C8.
   These results do not justify unbounded cycles or wider motion without partner
   authority. **W305** joins verified child inspection to same-child comparison
   and saved-preference intake, retaining exact context and distinguishing the
   parent's retained cut from alternatives. **W306** finds D7's exact torsion
   target passes radial reach with held sugar anchors, but requires a 2.788 Å P
   move. B7's exact target fails that stricter subproblem by 0.324 Å; part of its
   one-width range remains reachable. **W307/W308** find strong C4′ angle strain:
   four exact-target orientations, then 284 probes across a one-width ε grid,
   none passing the provisional C4′ screen. Fixed O3′ and exact bond/angle targets
   make this stricter than the existing six-atom soft-restraint route.
   **W309 stopped before fitting:** the masked capture does not retain the two
   registered phosphate force groups. **W310** now verifies a zero-step read on the actual ordinary preflight
   manager inside both image-force lifetimes. Raw/corrected full gradients differ
   on fixed bases but agree exactly on the five/six proposed backbone atoms;
   both groups, 8,069 directed contacts and source state persist. PDB coordinates
   and the MTZ-derived native cell are bound separately after an explicit frame
   audit; the first strict-cell failure is preserved. **W311** independently checks all variables in both masks at two steps:
   worst shared C8 C5′ y errors 4.912e-5 / 4.529e-7 against the existing 1e-3
   bound. All 142 full-native calls visit both groups; state, packing and hooks
   are preserved. **W312** now compares those masks under matched limits. Both shorten
   D7→C8 to about1.610 Å, preserve six sugar hands and the other junction, but
   stop at50 iterations without convergence. ε remains near its period-one
   maximum; the same existing OP2–image-C2′ contact tightens. A native term-only
   read shows other retained forces oppose ε improvement at both returned points.
   **W313** maps the existing19-atom scope onto this exact D7/C8 source:
   20 base atoms and six outer-phosphate atoms stay fixed; both C1′ atoms make
   two monomer/four pair-stack planes variable.36 scope/10 cold checks pass,
   with no movement or inherited B1/B7 admission. **W314** passes all57 derivatives, including both C1′ atoms, with both
   registered groups. The selected raw/corrected difference22.09996 at D7 C1′
   demonstrates why the plane correction must remain active.20 cold checks;
   no movement. **W315** completes that19-atom trial: bond1.60677 Å,
   max atom motion0.46310 Å, six hands/fixed bases/other seam preserved.
   It stops at50 iterations without convergence; ε circular error improves
   only0.03049°, failing the predeclared35° criterion. Five directed contacts
   become positive. Three endpoint derivative audits pass;751 full-native calls
   visit both groups.25 science checks plus a corrected receipt manifest;
   three-model/eight-control ChimeraX check. No diffraction or adoption.
   **W316** now passes the installed P05 review/reopen audit; the smallest
   production caller is the next proposal above. Review still cannot select a result.
   Pause D7/C8 fits until spatial density or independently qualified chemistry
   distinguishes a starting-conformer problem from target suitability.
   [Movement evidence](topostitch-periodic.md#w315--coupled-sugars-move-but-the-torsion-does-not-recover).
   W216's O5′/C5′-only shoulder proposal
   cannot change C4′–C3′–O3′–P when those four atoms are fixed. Separately, P05's
   remaining work is the shared GUI operation lifecycle, not another preview,
   preference or checkpoint registry. Existing same-source
   comparison restrictions remain unchanged. Do not build
   another refinement route. Use the genuine PDU ordinary parent with its proven data/thermal route.
   Use source-frame native refinement and
   derived views; keep physical strand/entity assignments unresolved without a
   designed-oligo source. Native soft pair restraints do not supply that authority.
   W291 confirms the concrete boundary: four routes, no declared duplex partners;
   the normal window inspector reports that absence without selecting a window.
   Whole paired-residue motion needs reviewed partner/image context. The W292
   narrower fixed-base proposal is a different source/model and does not fill
   that metadata gap or inherit this checkpoint’s admission. The 3LNA export remains
   the strong
   metadata/scattering control without a qualified ordinary parent/TLS restart.
   Whole-asym diagnostic export is not deposition readiness.

## Pine recuts and shared ownership

- **Willow/Pine:** logical construct/site/image correspondence, explicit cuts and
  bounded motion, inverse mapping, coordinate/ADP transport, review/inspection.
  Preserve true nicks and unknown partners; a displayed chain start is not a terminus.
- **Cedar:** prepared chemistry, component identities, native bond/angle/torsion
  forces and exclusions, ordinary checkpoint/process ownership and deposition
  readback. Keep P/OP1/OP2 for declared continuations; do not activate a bond alone.
- **Alder:** protected metal/cluster hypotheses and scoped B/Q/f′/f″ authority.
  Reuse the qualified `NativePhasedGuard` and `audit_masked_endpoint` interfaces;
  a six-atom mask or returned mapping does not authorize wider or metal motion.
- **Shared GUI:** reuse the W149/W154 density inspector and W277/W278 saved-export
  view. Scope approval, source-bound preference, model selection and native
  execution are distinct. No second map parser, symmetry engine or protection owner.

The [connectivity contract](construct-registration.md#shared-periodic-connectivity-intent-pine-topostitch-and-cedar)
and [pre-deformation contract](topostitch.md#preserve-chemistry-before-a-bend-w175-integration-contract)
remain authoritative. Re-entered edits require checked inverse mappings; identity,
intent or topology changes need fresh qualification. Deposition output additionally
needs sequence/entity provenance, truthful connection types, transformed annotation
references and thermal/TLS semantics. File readback alone cannot prove those.

<a id="validation-and-scientific-interpretation"></a>
## Validation and compatibility

**W311/W312:** complete native derivative and matched geometry diagnostics;
31/34 cold checks. W312 initial/full/rounded derivatives pass, but both trials
are iteration-limited, not accepted. Three inspection models/eight controls pass
ChimeraX1.12 headlessly; the figure was visually reviewed. Latest local checkout:
`GitHub/ScienceCheckouts/Linden/2026-11-27_local-closure-and-recovery/index.html`.
Raw models/maps remain uncommitted. No product changes or repeated full suite.


**W310:** 345 focused source/345 relocated-installed tests; full **3,148 tests
+238 subtests**, no skips. Exact target repeat and both mask projections pass
inside the two-group native preflight. All hooks restore; 26 cold checks pass.
Initial cell refusal, separate frame measurement and successful zero-step are
retained separately. No movement, optimizer admission or diffraction fit.


**W305:** 219 focused source/219 relocated-installed checks and installed CLI help
pass. Complete suite covers **3,135 tests +238 subtests**: 3,130 passed in the
sandbox, five existing process-management tests were blocked by `ps`/`killpg`
permissions and all five pass in an unrestricted targeted retry with unchanged
source. No repeated full suite. Real two-cut inspection passes against Rowan's
Cedar `e2147144`; its checkpoint/image readers are unchanged from the W300 pin.
This is read-only callback compatibility, not combined native-force admission.
[Exact commands and limits](topostitch-periodic.md#w305--keep-checkpoint-context-with-cut-choices).

**W304 scientific execution:** one complete three-cycle ordinary refinement with
Phenix 2.2.1-6174 and full pinned Cedar d3d71cde; 36 independent cold checks,
unchanged parent/source/Free membership, fresh recut/binding, saved-map checks and
ChimeraX 1.12 headless six-control comparison pass. No product change or repeated
suite/install. Browser interaction not newly executed. [Exact scope and commands](topostitch-periodic.md#w304--three-cycle-ordinary-recovery-with-map-review).

**W302:** 209 focused source/209 relocated-installed checks, installed CLI help,
changed HTML asset equality and full Willow suite **3,125 tests + 238 subtests**,
no skips, pass at `fe2d158192a7cd53705025fc2fc65078678975ff`. Exact W301 readback
and inspector preserve 862 atoms and all graph edges without a fit. Inline
JavaScript compiles with `node:vm.Script`; browser execution was not newly tested.
[Commands and limits](topostitch-periodic.md#w302--verify-saved-refreshes-before-inspection).

**W301:** 177 focused source/177 relocated-installed checks, installed CLI help
and full Willow suite **3,117 tests + 238 subtests**, no skips, pass at
`ac2d608688e4864810b84aabef4138c0b4db4571`. Build/original installation paths
are removed before relocated checks; tested source hashes remain exact. Read-only
Phenix 2.2.1-6174/Cedar `d3d71cde` composition reproduces W300's two links, 862 atoms
and exact displayed coordinates; no fit repeated. [Commands and limits](topostitch-periodic.md#w301--maintain-the-checkpoint-bound-child-recut).

**W300:** complete ordinary preflight/one-cycle Phenix 2.2.1-6174 refinement with
Cedar `d3d71cde66ca3fe953c182773672fd5d5dbd3a8a`; cold replay checks original inputs,
parent record, both groups, atom inventory and child preview. Same work/Free
membership; saved F/SIGF differ by one measured common scale. ChimeraX 1.12
headless comparison and visual figure inspection pass. No product code changes;
W299 tests/install remain current. [Exact commands, pins, failed attempts and
limits](topostitch-periodic.md#w300--restart-both-connections-and-refresh-the-child-cut).

**W299:** 111 focused source/111 relocated-installed checks, installed CLI help
and the complete Willow suite (**3,105 tests + 238 subtests**, no skips) pass for
code `42f9f7ea3d8e2921aab635e3e3af9fdccb8a1ede`. Fresh read-only Cedar inspection
and group checks use pinned `f72ed894a37c243ceed2fd1e45a660aa2f0df1f6` under
Phenix 2.2.1-6174; no native fit/capture. Original install/build paths are removed
before installed checks; tested source hashes remain exact. [Exact commands,
schema, files and limits](topostitch-periodic.md#w299--bind-both-phosphate-links-to-the-recut-preview).
The new correspondence report is additive and grants no runtime authority.

**W297:** 234 host focused tests + one native-only skip; **235 native-source and
235 relocated-installed focused checks**, CLI help, installed preflight and one
five-cycle/100-iteration-cap Phenix **2.2.1-6174** fit pass. Frozen Cedar
`2d6de758e40059c4346d9cb80354741bf5456313` preserves the W296 chemistry baseline.
All 225 source/test hashes remain exact; staging is removed. Forty cold output
checks pass. ChimeraX1.12 loads three models/five controls headlessly; the figure
was visually inspected. Interactive browser/GUI use was not newly tested.

A repository-wide run was interrupted at Rowan's focused-only coordination
request: 1,407 passed, five sandbox process-control failures, 238 subtests passed.
It is not a full-suite PASS. Preserved logs and final focused qualification are
linked in [W297 evidence](topostitch-periodic.md#w297--release-endpoint-bases-while-holding-their-partners).
W296's earlier full-suite result applies to its own source only.

The additive schema-1 `coupled-endpoints` option preserves six-atom and sugar-only
behavior. Complete canonical bases, retained native planes/proxies and original
masks/data/BQ remain required. Its raw post-exit packing report makes no full
capture/chemistry/acceptance claim. No new optimizer, force kernel, checkpoint
adoption or combined release; raw science stays local. Installation relocation
is not whole-scientific-run portability.

**Reused evidence:** W293's 19-atom derivative qualification and W294's explicit
frame policy were not rerun as new numerical research. W295's unchanged shared
source reader still owns phased source-array handling; its FT equivalence check
created no parent or fit. W288 remains the matched six-atom comparator. Historical
validation counts and exact receipts stay in the roadmap and periodic evidence,
not duplicated here as a second chronology. The earlier C374 joined-package receipt
is not a current merge or qualification of later branches.

## Local science checkout

Latest verified child inspector at NASolve anchor:
`branch-artifacts/willow/w302-refresh-readback/child-inspector.html`. It verifies
the W301 saved refresh before showing exact child lineage and fresh-review
status. Original/Proposed compare representations of the same child, not parent
versus child; W300 retains the separate physical-movement comparison.

Latest ordinary restart checkout, at the ScienceCheckouts anchor:
`Linden/2026-11-27_two-connection-restart/index.html`. Its Python-openable
ChimeraX comparison and fixed-frame phosphate drawing link checksummed science
under NASolve anchor `branch-artifacts/willow/w300-descendant-recut/`. Both native
and display operators are explicit; residual angle/torsion strain is shown.

W299's small correspondence report is at NASolve anchor
`branch-artifacts/willow/w299-joint-recut-binding/index.html`; it links the existing
3D recut preview and exact validation. No new coordinates were generated.

Latest read-only context is at NASolve anchor
`branch-artifacts/willow/w298-density-context/index.html`: whole-model density/B
figure, saved calculated-map decomposition, exact sources and cold verification.
Ten FFTs in completed reports; no new refinement, product tests or installation.
The figure was visually checked; interactive browser use was not newly tested.

Endpoint-base experiment checkout, at the ScienceCheckouts anchor:
`Linden/2026-11-27_endpoint-bases/index.html`. It links the offline 85-atom density
comparison, a Python-openable three-model ChimeraX comparison, native PDB, figure
and exact evidence under NASolve anchor
`branch-artifacts/willow/w297-endpoint-base-scope/`. The small checkout links large
artifacts instead of copying models/maps. All references are checksummed; previous
checkouts and failed attempts remain intact. `verification.json` owns the cold
checks. The browser view is filled output, not an unfilled developer template.

## Scientific limits and demonstration gates

A recovered phosphate junction is not a completed sticky-end duplex: oriented
base-pair/register assignment, planes, stacking and paired-window geometry remain
separate requirements. General straight→bent, bent→straight and redistributed-curvature recovery, internal
stacking, density calibration and campaign inference remain open. Useful local
recovery does not close those gates. The geotest altered-arm panel remains a final
end-to-end demonstration, including X11_18 in P4_3 with its original data/setting
lineage preserved. Blunt contacts, three post-first-refinement triangle orientations
and specified local helicity remain separately scoped plans.

Maximally fragmented ASU refinement stays behind mixed-image output, chemistry and
restart gates. LNA is a later chemistry extension. Metal B/Q/f″ recovery is tabled
until Alder has a qualified nonzero-f″ case and identifiable recovery tools; query
Hazel then. Neither a fixed-zero-f″ control nor another stress suite substitutes
for closing current scientific gates. See the [publication shortlist](campaign-model-roadmap.md#nasolve-publication-demonstrations).

## Earlier implementation and bounded controls

Use W-number entries in the [machine roadmap](topostitch-roadmap.json) and the
periodic/preview ledgers; do not repeat a closed probe because it was removed from
this summary. The complete pre-audit handoff and index are recoverable in Git at
`d30cd0e489898a1c434e7a87fe57fa27622e035e`. No scientific evidence was deleted.

## Historical Pine references

The inherited October queue is historical context for this branch, not a current
Willow action list. Main Pine's local handoff still carries that date; consolidation
requires its owners, not an implicit rewrite from Willow.

### Pine close-out

See the [archived Pine gates](history/development-handoff-2026-10-08-pre-consolidation.md#pine-close-out).
They do not establish current Cedar or Pine completion.

### Nine-member baseline results

See the [archived baseline](history/development-handoff-2026-10-08-pre-consolidation.md#nine-member-baseline-results).

### After Pine: blind AlphaFold geometry campaign, then Scout

See the [historical sequencing](history/development-handoff-2026-10-08-pre-consolidation.md#after-pine-blind-alphafold-geometry-campaign-then-scout)
and current [registration contract](construct-registration.md). Predictions remain
candidate models; preserve frozen sequence/data/Free-R and blind-selection policy.

## Work discipline and doc ownership

Follow [AGENTS.md](../AGENTS.md) and [collaboration.md](collaboration.md). Keep this
handoff short: update current decisions, link exact evidence, and avoid accumulating
another chronological ledger. Do not add guard/report layers without a concrete
missing boundary. Preserve original inputs, native failures and other authors'
dirty work; publish scientific payloads only with explicit project authorization.
