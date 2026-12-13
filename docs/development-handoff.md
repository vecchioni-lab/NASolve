# NASolve development handoff

Updated **13 December 2026**. Linden coordinates and owns Willow/Pine end
construction; Rowan owns the complete-force receiver and diffraction bridge;
Hazel independently audits actual written geometry. Scientific models remain
unselected. Current priorities come from the [audited roadmap](topostitch-roadmap.md).

The [nick/register workflow](nick-register.md) now compares supplied centre
cuts and fixed duplex assignments in one local, rotatable packet. Each
candidate preserves the source-to-target residue correspondence through its
geometry and sticky-end inspection.

The [terminal transfer check](register-doctor.md#when-two-strand-lengths-disagree) enumerates a displaced terminal block and one possible companion recut from the measured crystal and drawing.

The [strand assessment](register-doctor.md) now connects the drawing,
ordered material, signed-map comparison and returned geometry. The existing
full-auto campaign still needs a search model. Automatic construction of
an arbitrary connected target from independently placed fragments remains open.

The [whole-model pre-MR constructor](pre-mr-models.md#build-one-unplaced-triangle-from-its-ordered-strands)
now joins canonical Coot duplexes from the ordered design. Its checked output
is one unplaced molecule. Crystal ASU multiplicity remains a search input.

The [standard-input constructor](fixed-track-ledger.md#construct-from-standard-inputs)
now reproduces the earlier 899 recut and cyclic seed from the original
drawing and ordered material. The registered 3T18 SI construction also
replays on its native NASolve layout with the declared repeated copies.
The [matched diffraction comparison](centre-recut-diffraction.md) now generates the two physical numbering schemes’ DNA restraints from the construction and receives a verified recut for ordinary four-cycle refinement.
A single accepted PostMR rank can use the same four-cycle method with its own drawing and original measured intensities.

The [centre-recut receiver](centre-recut-recovery.md) runs a bounded local
geometry repair on a placed model and returns a checked writer or the observed
reason for a hold.

Willow's [phosphate nick catcher](nick-catcher.md) ranks modeled phosphates
in a signed difference map and reports nearby sugar and positive-lobe evidence.
The [fixed-track preview](fixed-track-register.md) follows these candidates
through the ordered strands. Its [seed writer](fixed-track-register.md#construct-the-coordinate-seed)
builds the proposed atoms, reports attachment strain and preserves each physical sugar C1′.

**Development cadence:** use affected tests and focused profiles between main
integrations. Batch stable work toward main about weekly, running the full
suite on that final candidate alongside the CLI and documentation gates.
Routine branch pushes and local integration do not require another full suite.

**Current 899 result.** The complete 9N donor shape rebuilt with the 8N nick gave native fixed-isotropic-B Rwork/Rfree 0.3784/0.3565, versus 0.5319/0.4762 from 18 landmarks and 0.5361/0.4679 for the unchanged repair. The phased density and packing still leave three incomplete end interfaces. The donor strongly prefers P6₅ in the matched comparison. A separate work-trained directional scale on fixed coordinates gave 0.3518/0.3205 on the original, previously inspected test assignment. One matched Phenix XYZ cycle gave native Rwork/Rfree 0.3361/0.3520 versus 0.3784/0.3565 from the same coordinates with isotropic B. All 2,562 fixed tensors survived native interpretation and writing. The two children differ by 0.119 Å RMS at C1′. The original 119 joins and seven 5′ hydroxyls were preserved. The first A/F graft preserved five contacts but retained F-side covalent strain, so its diffraction step stayed closed. In the A1 thymine frame, the F2 adenine differs by 93.29° between the earlier 8N repair and the donor-shaped child. Preserve the adjacent A2/F1 G:C pair while testing whether the F2/F3 sugars and bases can accommodate the intended A1/F2 edge. [Experiments and limits](topostitch-periodic.md#899-8n-donor-transfer-and-matched-refinements)

**Density diagnostic W544 is complete:** the fixed W542/W533 work-only
comparisons do not identify a new A2–A4 phosphorus site. F3 retains a small
forward cue after regional omission, with different point/path measures
preferring different distances. All original curves and elemental-P controls
remain in the [recorded diagnostic](topostitch-periodic.md#w544--test-density-support-before-reconstructing-a-phosphate-path).
No atomic model or new Rfree follows from W544; the report has three private
3D views and explicit model-phase/test-exposure limitations.

**W545 is complete:** one density-informed F3 hypothesis passed local
construction and the released installed XYZ path. F3 retains +0.285 Å along
the proposed direction with 0.260 Å orthogonal motion; the new sugar-angle
strain clears. Native Rwork/Rfree .5364/.4671 versus W543 .5361/.4679 is a small,
mixed change. No model is adopted and weak end interfaces remain. The
[recorded comparison](topostitch-periodic.md#w545--carry-one-density-informed-phosphate-hypothesis-through-refinement)
keeps actual written models, fixed old-map readings, original flags and two
private 3D views. All numerical jobs are stopped. Broader density-guided
proposals need their own working-data/control scope; group-B/scale, 3T18,
X11 and the user walkthroughs remain queued.

**12 December prepared-child delivery:** the installed implementation at
`fb2757626f126e05596e4c21e4a98a0b8e44afb9` completed one bounded Phenix XYZ
cycle from the exact prepared W533 source and wrote a portable REVIEW child.
Native Rwork/Rfree is **.5361/.4679**, with 1,881 work/88 original test rows,
119 links, 7,951 native definitions and 51 image additions preserved. All 49
original root/preflight files are unchanged; all 111 archive members and the
relocated cold inspection verify. Hazel independently confirms the repaired
phosphate and first interface survive; the other two interfaces remain open.
The source and child have a saved-ML density comparison, explicitly including
the 88 test rows. Browser interaction is unverified because local-file access
was blocked. No further scientific run is needed for this checkpoint.

The exact-candidate full suite passed **15,853 tests plus 330 subtests**, with
18 skips. The installed CLI, relocation, refusal and 448-file/13-worker checks
pass; documentation follow-ups leave the tested runtime unchanged. All native
and full-suite workers have stopped. [W543 evidence and limits](
topostitch-periodic.md#w543--return-a-prepared-model-to-phenix-through-the-installed-cli).
Current report/evidence: `NASolve:branch-artifacts/willow/2026-12-12-morning-push/`.

**Prior unified release:** [PR #33](https://github.com/vecchioni-lab/NASolve/pull/33)
merged at `55810696dff2de280d365bcd8565f67557a2464e`. Its tree is exactly the
tested `e8d3a63a242756badf86b3e539d2a8550a4b3584`: 15,847 tests plus 330
subtests passed, 18 skipped; 442 installed checks, both public CLI journeys,
448 package files and 13 launchable worker policies passed. The standing
[non-agentic CLI gate](collaboration.md#cli-usability-before-merging-to-main)
applies to subsequent merges. The first synthetic timeout refusal and its
fixture-only correction remain in the release evidence; production timing
and chemistry were unchanged.

The [paired input guide](topostitch-paired-inputs.md) now covers installed
example → reviewed request → paired preparation → relocated inspection.
The separate [prepared-source review CLI](prepared-source-review.md) binds a
complete supported model, original observations and explicit forces. On W533,
zero-cycle Phenix interpretation verified 119 backbone links and recorded
7,951 native definitions plus 51 image additions, with cold relocation checks.
These remain separate REVIEW paths: no automatic candidate transfer or ordinary
AutoRefine checkpoint/dispatch is implied.

**W542 closes the normalization control:** with all 899 coordinates/B/Q fixed,
one work-only native scale procedure reproduces W537's unsaturated result to
numerical precision (amplitude residual **.5070**, squared residual **.3989**).
No test amplitudes were read and no scale hit the numerical cap. A plain
work-only Fo−Fc map now uses those frozen predictions and model-derived phases;
its explicit columns loaded in a separate Coot 1.3.3 session. Earlier W533
ML maps still contain the 88 test reflections and remain descriptive inspection.
[Method, evidence and limits](topostitch-periodic.md#w542--test-working-observation-normalization-at-a-fixed-899-model).
The evening report is published at
`ScienceCheckouts:Linden/2026-12-11_evening-unified/index.html`. All numerical jobs
had completed at checkout; the separate work-map Coot session and prior display
windows were intentionally left open. [PR #35](https://github.com/vecchioni-lab/NASolve/pull/35)
publishes the walkthrough maintenance policy on main `107c68cb`; its eight-file
documentation delta leaves the qualified runtime unchanged.

<a id="read-this-first-current-development-edge"></a>
<a id="current-development-edge"></a>
## Current scientific and product edge

**Latest W539/540: donor shape and numerical conditioning are now distinct.**
Archived manual 899-9N reports .1781/.1917 at 5.85 Å in its own refinement.
In current 8N data (6.39 Å), manual MR gives TFZ19.9/LLG472; a2T7 is correctly
identified as 7U3O and gives 5.3/21. A whole repaired-W533 carry preserves target
chemistry but does not improve the matched current-model result. Four direct
covalent-only Phenix controls are complete; current/manual/carried scale factors
reach the native cap, so their reported R values are not physically qualified
scaling or deposition evidence. These controls do not inherit the earlier
counted pair/stack forces or create ordinary AutoRefine ancestry.

The separately authenticated archived AF-derived shape gives TFZ11.2/LLG79
on current work, but its primary has 97 external short contacts and an intended
18.94–20.93 Å gap. All four ranks remain; no AF refinement/Free read occurred.
The provider CIF is not separately authenticated. All donor/return graphs and
true nick/terminal differences are retained. [Donor/carry comparison](topostitch-periodic.md#w539--compare-solved-donors-and-carry-the-repaired-whole-model) ·
[AF-derived follow-through](topostitch-periodic.md#w540--place-the-archived-af-derived-shape-on-current-working-data).

**899 now has genuine matched diffraction returns.** The prepared first sticky
interface survives Phenix refinement. A source-qualified correction of its one
remaining phosphate cage also survives an equally matched continuation; further
refinement of the uncorrected sibling retains that defect.

| Exact 899 return | Rwork / Rfree | Covalent bonds / angles >4 native widths | P outside |
| --- | --- | ---: | ---: |
| W531 original MR start, refined | .5383 / .4884 | 0 / 8 | 0 |
| W531 paired-end start, refined | .5419 / .4735 | 0 / 3 | 1 |
| W533 uncorrected, continued | .5398 / .4717 | 0 / 3 | 1 |
| W533 corrected, continued | .5386 / .4689 | 0 / 0 | 0 |

W532 constructs only the two named F21 oxygens from the healthy same-site
original reference, then lets Phenix move 20 sugar/backbone atoms with bases
held. W533 confirms the bridge reaches 103.90° and all 119 phosphates remain
enclosed. All 119 links, seven actual OH ends, sugar hands and original atom/B/Q
inventories survive. Sticky contacts remain 2.87–3.12 Å. The exact corrected
return has no NA-Val bond/angle outer-interval excursions, but retains 48 Probe
contacts. High global R values, the other interfaces and full deposition
qualification remain open. No model is selected on the small Rfree difference.

These are complete native **one-cycle XYZ controls**, using existing counted v8
execution, 53 background pairs/113 stacks and six local pairs (51 additions).
All 1,881 work/88 original test reflections survive. No ordinary AutoMR/PostMR
history was invented. Native widths, independent population intervals and actual
OneDep validation are distinct. [W531](topostitch-periodic.md#w531--refine-the-899-paired-end-in-a-complete-physical-context) ·
[W532](topostitch-periodic.md#w532--repair-the-surviving-899-phosphate-cage) ·
[W533](topostitch-periodic.md#w533--test-the-phosphate-repair-through-matched-diffraction).

**899 global-fit diagnosis is now separate from local repair.** A single
corrected-shape P6₅ re-search returns near the present pose; a matched P6₁ search
has weaker leading likelihood (51 versus 63), worse common-scale work
(.5530 versus .5372) and large intended end gaps in all four ranks. This favors
P6₅ for the tested body/data, not a definitive symmetry or integration verdict.
At fixed W533 coordinates/B/Q, the unsaturated native scale procedure improves
work .5387→.5070 and the original-test residual .4685→.4397. The tensor/scale
were frozen before test amplitudes; the 88 flags were already exposed in prior
refinement. This is **not** a new ordinary Rwork/Rfree. The saturated alternative
and first formula refusal remain. The autoPROC report records two orientations
28.5° apart on final P6 indexing but lacks complete overlap handling; raw images are unavailable
locally. The only authenticated manual reference is a different 899-9N crystal.
[Matched hand and processing evidence](topostitch-periodic.md#w538--compare-the-two-screw-hands-on-identical-working-data).

**3T18 has complete active forces and a small working-data refinement diagnostic.**
Rowan's opt-in compact v15 worker preserves all 39,048 exclusion images and all
102 sticky additions; W528 has 96,425 actual terms. An eight-step joint
P1-geometry/coherent-P6₃-scattering trial changes atoms by at most 0.0135 Å and
slightly lowers work and geometry losses. It is not ordinary Rwork/Rfree.
The 358-link physical model retains zero native covalent bond/angle outliers,
but six long A:T contacts and Probe 55.16/543 remain.

A separate intact D19/G1 nucleoside move shortens one contact 3.989→3.582 Å,
but worsens its companion and some planes/stacks. Complete physical target
increases .174823→.175697, chiefly packing and parallelity; working agreement
is effectively tied. Keep it as a mechanically verified, unselected alternative,
not a successful final repair. The earlier linear/ring-distorting refusal and
fixed-glycosidic-axis reach limit remain evidence, not candidates to repeat.
[Current 3T18 readback](topostitch-periodic.md#dec11--complete-3t18-forces-and-retain-the-paired-motion-limits).

## Next bounded work and automation

1. **Use the qualified prepared-child path:** retain the distinct external
   REVIEW root and source lineage. W543 completes the installed execution and
   written-child check with the exact force policy and original observations;
   its full software gate passes on the exact runtime above. Each attempt starts from its frozen
   prepared source. Continuation from a written child needs a new source record
   and fresh preflight; ordinary AutoMR/PostMR ancestry is still not inferred.
2. **899 refinement and density.** Keep the fixed-coordinate directional and chemical-group comparisons distinct from the actual prepared-source XYZ children. Any future freely estimated group ADPs or weight search needs its own qualified scattering and force policy. Keep the 88 historical test reflections out of proposal generation. The two regional work-only omit maps are available for the G9–G10 join and the A/F crystal contact.
3. **Processing sensitivity:** authenticate a second measured table from the
   same sweep before a fixed-pose/common-index comparison. The retained summary
   alone is insufficient; keep the five strong l=3 families and original flags.
   Raw spot/overlap tests await the New York archive (RJS-004, slot 9, dataset 3).
   No extra hand search or reflection deletion follows from the current result.
4. **899 remaining interfaces:** installed W529 prepares 2↔3 and preserves 1↔6.
   W535 remains CAP_REFUSAL (B1 O5′ 5.231 Å versus 3.58 Å), with four held
   template glycosidic bonds outside native targets but inside broader NA-Val
   intervals. Reuse the existing membership classifier and add complete native
   covalent residual coverage before a new scope; that gate is not implemented.
   Then consider coupled source/work-defined motion with intact rings, pair/stack
   context and periodic packing. The 4↔5 interface stays separate.
5. **Transfer and review:** 3T18 still needs a legitimate physical-P1 / coherent-P6₃
   ordinary representation; its intact-nucleoside proposal remains unselected.
   Reuse 889, 899, 2T7→7R96, 2T3, 3T16 unbent and base-2T8/8DAG bend controls.
   Leave 9Y3B until the sticky mechanisms are assessed. Check prior source/consumer
   evidence before new runs; no second construction or symmetry engine is needed.
6. **X11-12 matched P6₁/P6₅ trial complete — neither solved:** Hazel’s
   separately requested P6₅ rank-two continuation uses the same three-cycle
   XYZ/individual-ADP settings. P6₁ ends at .2692/.5670; P6₅ at .2766/.4920.
   Both retain 1,279 work/48 original test rows after the same five measured
   screw-axis absences, the 101-link/real-end graph and unsaturated saved scale
   bins. P6₅ has lower observed Rfree but still lacks a connected end network;
   this comparison follows P6₁ test exposure and does not establish the hand.
   Exact reports are under the NASolve anchor at
   `branch-artifacts/Alder/2026-12-11_x11-12-solve/report.md` and
   `branch-artifacts/Alder/2026-12-11_x11-12-p65-comparison/report.md`.
   The separate two-21-bp plus one-12-bp ideal-duplex search reached its
   600-second cap during third-body rotation, without a complete model/maps.
   Partial two-body records remain in
   `NASolve:branch-artifacts/Alder/2026-12-11_x11-12-fragment-mr/report.md`.
   Four-result mode disables two existing pruning steps; a later declared
   ordinary-pruning comparison is the next computational test, not a repeat
   of a demonstrated geometric failure. These 54-pair probes are distinct from
   the target's 48 pairs plus 12 unpaired nucleotides. X11 follow-ups remain queued
   after the unified release. The additional whole-Birch-to-two-duplex
   proposal requires two authenticated placements from one coherent solution and
   one whole proper fit, with no independent arm fitting or Free tuning. No X11
   follow-up is running. The maintained state is
   `NASolve:branch-artifacts/Alder/geotest-queue.json`.

7. **Report-style CLI teaching examples, after this push:** Simon requests a
   manageable deposited case with its matching dataset, such as 3T16 or 7R96,
   through the installed workflow with pasteable commands, expected outputs,
   3D/density checkpoints and plain-language interpretation. Choose by actual
   end-to-end readiness; 3T16 currently has partial placement evidence and the
   cited 7R96 bend/work control is not an ordinary solve. Qualify the normal
   route first, then add optional Pine/repair chapters when the public handoffs
   are supported. No tutorial run has started. The maintained
   [walkthrough plan and acceptance criteria](campaign-model-roadmap.md#report-style-cli-walkthroughs-queued)
   require a fresh non-agentic installed replay, exact public input/flag
   provenance and no private glue. Simon's 12 December postmortem adds an ongoing
   [documentation stability gate](collaboration.md#documentation-and-walkthrough-stability):
   before an affected merge, update and test the README/GitHub entry points,
   guides and maintained walkthrough reports together, including returning-user
   reopening and relevant viewer steps. Historical sealed reports stay intact.

## Software and retained scientific evidence

The released main commit is `55810696dff2de280d365bcd8565f67557a2464e`.
Birch's maintained [search/template guide](pre-mr-models.md) covers drawing,
measured-donor and physical-strand workflows. Cedar's [completion queue](cif-doctor-completion-queue.md#pipeline-position)
retains the source-preserving chemistry and whole-crystal continuation limits:
QiC's C38/S6G raw sugar restraints remain quarantined; isolated and linked
source-preserving delivery does not qualify its missing crystal continuations.
Alder's [metal scope](metal-restraint-builder.md) remains separate. Preserve the
combined worker-source policies, replacement-base B initialization and explicit
secondary-site exclusions when integrating the next receiver.

The final unified release supersedes the separately qualified preparation and
compact-worker candidates while preserving their evidence. Full/installed and
publication receipts are under
`NASolve:branch-artifacts/cedar/2026-12-11-unified-cli-gate/`.
This W542 documentation follow-up changes no product runtime, schema or worker.
The exact last full-tested runtime is the release tree above.

W529 `nasolve-topostitch-prepare paired` / `inspect` remains preparation only.
The seven-page NASolve/Phenix methods PDF and editable workflow live in
`ScienceCheckouts:Linden/2026-12-10_evening/methods/phenix-interface-v3/`.
It distinguishes NASolve construction and image-aware energies/gradients from
Phenix geometry minimization; this afternoon adds actual 899 diffraction
controls without retroactively converting the earlier 3T18 work score to Rwork.
Today's four-page refinement addendum and model/density viewers are
`ScienceCheckouts:Linden/2026-12-11_refinement/index.html`; the older methods PDF
remains linked beside it. The three-page research addendum and common-frame rotator
are `ScienceCheckouts:Linden/2026-12-11_899-diagnosis/index.html`. All W531–538
native jobs are stopped. W539/540 add the local donor-control PDF and before/after
rotator at `ScienceCheckouts:Linden/2026-12-11_899-donor-control/index.html`;
their native jobs are also stopped and no model is adopted. Rowan's current report is
`ScienceCheckouts:Rowan/2026-12-11_3t18-diffraction/index.html`.

Exact private receipts are linked in the maintained periodic ledger. W507's
failed bounded trial and retained accepted optimizer state, W524's cap refusal,
W527/528 finishing, every alternative and all original data/Free assignments
remain immutable. No official OneDep submission, deposition or upload occurred.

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

- Current end views: `ScienceCheckouts:Linden/2026-12-09-end-views/index.html`.
- Frame/network measurements: `ScienceCheckouts:Linden/2026-12-09-end-metrics/index.html`.
- 889 chemistry/work: `ScienceCheckouts:Linden/2026-12-09-889-joint-step/index.html`
  and `Linden/2026-12-09-889-work-fit/index.html`.
- 899 controls: `ScienceCheckouts:Linden/2026-12-09-899-two-sided-ends/index.html`
  and `Linden/2026-12-09-899-local-accommodation-rotatable/index.html`;
  new construction: `Linden/2026-12-09-899-restored-nicks/index.html`.
- Exact methods, immutable manifests, refusals and earlier 3T18/7R96 trials:
  [periodic evidence](topostitch-periodic.md), [API contracts](topostitch-preview.md)
  and [roadmap evidence](topostitch-roadmap.json).

Last full Willow integration is W337 / `42a0d43f40ce24fef28c75f8625c34be8f08c5d4`:
15,083 passed, 18 skipped, 330 subtests. The separate combined Birch/Willow/Cedar
rehearsal `8c3aff885cec8d6c19aa4102a75369dada59552f` passed 15,487 / 18 / 330,
as authenticated in [W417](topostitch-periodic.md#w417--distinguish-supplied-strand-ends-from-display-seams).
Neither is a new full-suite pass on today's revision. Reuse them; run the
unfiltered suite for the eventual changed integration target.

W507 used Phenix 2.2.1-6174 with 149 preflight,
154 native and 18 written checks, plus all 594 derivatives at two
differences at source/full/written states. Its actual stopped outcome is retained.
W505 used the same version: 144 preflight / 149 native / 13 written checks,
all 288 derivatives at two differences at three coordinate states. Its actual
budget refusal and retained model are both qualified records. W509 authenticates the sealed packet and method without a native rerun.
Documentation-only validation uses `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -q
-p no:cacheprovider tests/test_topostitch_roadmap.py`, the roadmap `--check`,
history/links checks and `git diff --check`; a focused pass is not a full pass.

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
