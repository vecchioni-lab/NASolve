# NASolve development handoff — integrated development base

**A01 metal update — 1 December:** ordinary mixed XYZ/DNA group-B return is
qualified, but FT_Hg geometry remains under review and A02 quantitative f″ stays
gated. Both numbered REVIEW children remain unselected; current stays `postmr`.
The source-consistent base/sugar control is now extended to coupled base and
flank motion. One bounded native geometry optimization plus its exact saved-state
continuation closes eight strand joins and retains both base/C1′ shapes, all
18 sugar stereocentres and five named-atom phosphate signs. Hg···O4 opens to
2.093 Å; the preceding-sugar contact improves to 3.297 Å. Nine bounds and poor
sugar/donor angles remain; frozen work ΔMLHL is +0.009773, so this is not a joint
crystallographic solution. No model, new maps or f″ result is selected.
The small work-gradient check now passes **20/20 direct-summation** samples
across ten allowed motions. Tiny-step FFT differences remain unqualified (0/20),
and one larger-step geometry comparison narrowly fails while all smaller-step
checks pass. No tolerances change. The finite comparison and matched attachment
accommodation are now complete: two opposite 0.10 Å core motions initially add
50.19/62.61 raw geometry units; relaxing the same sixty sugar/backbone atoms
reduces these to 1.265/1.221. Direct work changes remain −0.0001344/+0.0001304.
The sugar attachment recovers, but prescribed Hg contact/donor geometry remains
unresolved. This closes the small-rotation series; no model or f″ parent is adopted.
The completed native target audit, selected-stage capture and geometry-cache
replay now provide a witnessed score for the next comparison. The genuine
three-iteration attachment stage selected weight **9.322659** and gave Rwork
0.330206 / Rfree 0.340504; these do not establish a better structure. Native
single-trial selection was observed; multiple-trial ambiguity remains outside
that execution.

The new private motion starts exactly at this selected pose. Three native score
calls map the 80-atom Cartesian force into 192 intact-core/backbone parameters;
the selected score and its original 48-atom gradient subset agree exactly.
Injected errors and interruptions restore coordinates, flags, diffraction and
the complete 11,170-term geometry context. The original **1.5 Å** cap remains;
a derived 3 Å envelope around the new anchor is only an arithmetic outer bound.
Twenty cold checks pass. No new optimizer, accepted model or f″ parent.

The native storage witness now checks assigned fractional and actual read-back
coordinates exactly, including the original physical cap. A 1.78e-15 Å
representation difference is explicit; 29 cold checks pass. The first attempt
used the reflection cell and refused; the corrected frame is the already saved
native geometry cell, without tolerance changes.

Six sampled directions at the rotated pose now pass (maximum discrepancy
3.7941e-9; declared limit 1e-8). Fourteen native calls bind actual gradient order
and post-target coordinates; 56 cold checks pass. The compact table is
`ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/native-gradient.html`.

The first bounded coupled native step now completes: **8 line-search target
calls**, separate from **2 scalar replay checks**, in Phenix 2.2.1-6174. Seven
halved proposals improve the frozen weighted score, but the first six exceed
the unchanged eight-join tolerance of 1e-8 Å. The retained numerical step is
only **0.00015625 Å**, score change **−4.06818e-5**, largest join error **6.323e-9 Å**.
All 23 signs, both base cores, held atoms, original physical cap and exact state
restoration pass. Rwork/Rfree change 0.330206265/0.340504279 to
0.330205776/0.340502411: this is not scientifically meaningful resolution of
Hg geometry. Eleven focused controls and **111 cold checks** pass; no model
is adopted and A02 remains gated.

Finite join-preserving motion now passes its native compatibility check. Four
mobile/mobile joins preserve their midpoint; four mobile/held joins retain the
held endpoint. Exact zero preserves the selected model. The actual **0.01000 Å**
proposal keeps all eight joins (largest error **5.269e-12 Å**), both cores,
23 signs and original physical limits. **26** construction tests and **14**
composition tests pass; the latter include all 192 derivative columns at two
poses. Ten native scores plus two separate scalar replay checks finish in
17.78 s; four native derivative samples pass (maximum **6.910e-9**, bound 1e-8).
Ninety-nine cold checks pass. A deliberately invalid move refuses before native
mutation or evaluation counters change. Baseline target and all 240 Cartesian
forces are exact; the corrected 192-parameter gradient explicitly changes and
matches an independent projection.

Frozen Rwork rounds **0.3302 → 0.3302**, Rfree **0.3405 → 0.3404**; target change
is **−0.002011**. Hg···O4 slightly shortens **2.093 → 2.091 Å**, so numerical
descent is not improved metal chemistry. No structure or f″ parent is selected.
The small report is `ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/finite-joins.html`.
Human-facing checkouts use four significant figures; full precision stays in
the underlying records.

The bounded ten-step assay is now complete: 20 gradient-target calls plus two
scalar replay checks, 30.75 s, 216 cold checks. Frozen Rwork/Rfree improve
0.3302/0.3405 → 0.3299/0.3397; total motion is 0.05081 Å. Both intended Hg–N3
contacts move toward their 2.100 Å targets. Hg···O4 shortens 2.093 → 2.071 Å but
stays above the exact current 2.016 Å repulsion threshold; no new clash or
chemical failure is inferred. The corrected report makes that distinction.
No convergence, accepted model, f″ result or public runtime change.

**Next:** the planned matched Cartesian/intact-core scientific comparison;
end-to-end failure-finalization remains unqualified. Latest direct wind-down
supersedes 23:00: finish by 16:08 London on 1 December, then await the later push.
Current compact checkout: `ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/iteration.html`.
[Methods and limits](metal-ordinary-receiving.md#selected-pose-motion-and-restoring-native-evaluation--1-december).
The existing constellation figure remains in
`ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/attachment-response.html`;
`selected-stage.html` records R/B/Q and `selected-motion.html` the latest mechanics.
Earlier figure and evidence files remain unchanged.

Public AutoRefine dispatch now reproduces the same model, geometry and numerical
map coefficients in a second unselected child. The 68-case installed dispatch
panel and genuine relocated ordinary read pass. The joined installed reader passes after source/transport relocation: 305 unchanged files, 468 installed objects, 26.64 s for the positive cold read. The 58.26 MB disposable package/transport tree is retired.
The coordinated unfiltered gate passes on `cee8eb42`: **15200 passed, 215 skipped, 351 subtests passed in 4294.88s (1:11:34)**. Shared Cedar/Alder owners coexist; the exact historical native payload and
`run_context` fingerprint remain. Registry schema 7 is opt-in; old readers and
generic mixed continuations explicitly refuse. No f″ parent is accepted.
The native-library supplement passes 213 cases / 52 subtests on the same source;
two unchanged explicit opt-in modules remain skipped. It is a separate focused
scope from the host full suite and original-provider native replay.

[Methods and remaining limits](metal-ordinary-receiving.md#numbered-mixed-return-and-ordinary-review--30-november).
The [roadmap](metal-development-roadmap.md) owns the next steps; the
[metal handoff](metal-development-handoff.md) records the current bounded state;
its linked archive retains the previous experiment history and failures.
Science checkouts: `ScienceCheckouts/Hazel/2026-11-30_ft-numbered-mixed/index.html`
and `ScienceCheckouts/Hazel/2026-11-30_ft-cycle-count/index.html`.
The separate B-only comparison is
`ScienceCheckouts/Hazel/2026-11-30_ft-starting-B/index.html`.
The 0.37 MB local-direction figure and report are
`ScienceCheckouts/Hazel/2026-11-30_ft-frozen-directions/index.html`.
The 0.94 MB paired final-XYZ comparison is
`ScienceCheckouts/Hazel/2026-11-30_ft-final-XYZ/index.html`.

**28 November evening integration:** Alder receives released main `f7d8bc44`
after its qualified native-input commit `4fa6630a`. Only the deposition-link
reader, new sulfur-link reader and CLI differ from the previous 451-object
runtime; metal readers, shared backbone owners and historical workers stay exact.
All 34 focused integration cases pass. A genuine cold review takes 17.68 s,
returns the identical scientific proof and preserves all 148 source files.
No native job or full suite. Both documentation streams are retained.
[Validation and retained harness failure](metal-release-compatibility.md#released-sulfur-inspector--28-november-evening).
Small checkout: `ScienceCheckouts/Hazel/2026-11-28_ft-metal-inputs/index.html`.

**Earlier 28 November integration:** Alder received actual released main `c9127dda`
after qualified Cedar `47caea97`, preserving its merge history. Focused source/installed checks pass, including the
relocated FT parent, phase binding and Coot profile with its original provider.
Cedar's reader fix preserves historical assessor identity; changed compiler
providers still refuse. The final main delta changes documentation only; all 448
installed objects remain exact, with 2 guide and 31 installed public-interface
tests passing. [Validation and delivery evidence](metal-release-compatibility.md).
A01 remains partial; no new fit or f″ result is implied.

Received Cedar chemistry checkpoint: Updated 30 November 2026. Five Q07 substitutions have completed five ordinary diffraction cycles from one mutation card.
Q06 keeps the PDU B:4 site under review. The aim is for a scientist to use a supported modified nucleotide without hand-editing a CIF. Coot builds the
residue, NARestraints supplies the intended pairs and stacks, and Cedar checks what
ReadySet and Phenix actually use. The [completion queue](cif-doctor-completion-queue.md#pipeline-position) owns the work order. The [capability table](cif-doctor.md#current-capability-boundary) owns the support
claims.

Updated **27 November 2026**. Active integration target: **Alder**. The everyday
Pine and the separate Cedar/Willow branches are not changed by this integration. This base
combines the existing metal feature with the qualified shared chemistry, native
observation and storage owners; it introduces no new scientific policy.

**Received Cedar release context — 28 November:**

NASolve 0.2.0 is tagged at `c9127dda`. C651 carried 2MG, 5MC, 6MZ, UY1 and the D:4 phosphorothioate through molecular replacement, checked preparation and five Phenix cycles. The five-site trial has its own selected checkpoint. The earlier four-site control remains available for comparison. Both use the diffraction from the original unmodified DNA crystal.

The sulfur retained its requested side and both strand bonds. All 19 monitored sugar configurations, 38 backbone links and 125 Free-R assignments survived. The D:4 sugar still crowds the next phosphate. ReadySet stopped while combining dictionaries with different component-list columns. The independently checked fallback supplied all 19 refinement files. C652 preserved the source’s DNA linking classification. ReadySet then wrote every component and Phenix accepted its combined output. The corrected and fallback routes returned byte-identical 860-atom models after fitting and again after five diffraction cycles. A separate ordinary run on released NARestraints 1.1.4 took D:4 alone from molecular replacement through one diffraction cycle with both links and the sulfur hand intact. The mixed test used the NARestraints 1.1.5 candidate for UY1. Current public 1.1.4 has an older UY1 pairing assignment. SJO, LCC and URX remain to be placed together with these five. At SJO, renaming the retained phosphate oxygens restored the angles on both flanks but changed the sugar restraints. The linked sugar and the two crowded methyl groups are the next checks. [Q07 measurements and limits](cif-doctor-completion-queue.md#q07--one-mixed-scaffold-ordinary-acceptance-run).

The six-entry public archive pilot found one short methyl bond that ordinary Phenix repaired and one fluorinated sugar whose density supported restraint review. Neither case established a diffraction advantage for adding a bespoke restraint. [Q14 pilot and proposed follow-up](cif-doctor-completion-queue.md#q14--recover-missing-challenges-and-calibrate-scientific-findings).

<a id="a01-requestruntime-agreement-and-readyset--27-november"></a>
<a id="a01-fresh-linked-runtime-and-compact-review--27-november"></a>
<a id="a01-genuine-ft-constructor-and-restrained-input--27-november"></a>
<a id="a01-registered-input-and-native-review--27-november"></a>
<a id="explicit-registered-preparation-context--27-november"></a>

<a id="current-a01-fresh-ft-construction-and-owned-preparation"></a>

<a id="current-a01-registered-ft-preparation-is-a-review-checkpoint"></a>

## Registered FT preparation — retained 27 November evidence

Fresh experimental-data MR/Coot construction and the completed original-only
request now publish through the ordinary checkpoint owner. All 858 DF:T atoms
retain their XYZ/B/Q values; 38 local links, both B:1/C:8 crystal partners and the
D:1 terminal phosphate remain explicit. Ordinary checkpoint, Coot-view and model
validators agree, including a relocated installed read with original paths denied.
The checkpoint is REVIEW. Its image O3′–P distances are still 3.241/3.081 Å; no
mercury, new coordinate fit or f″ measurement is implied.

The publication change passes **185 focused cases / 38 subtests** and **81 installed
cases**; all 14 new regressions fail at the previous candidate. The real cold
publication took 34.40 s; relocated readback 24.95 s. All 74 source dataset and
74 source request files remain exact. The 15.43 MB clone reuses compact archived
native evidence (Phenix 2.2.1-6174); packaging scratch retirement recovered 30.80 MB.
No full suite. This publication rehearsal preceded the final shared-owner
reconciliation and released-main receipt recorded above.

The retained Hg AutoSol inputs match the fresh original MR/data/sequence exactly,
so no repeat search is needed for this FT case. Explicit schema-2 external-phase
binding now passes with 858 atoms, 42 DNA B groups, 1,151 observation/HL rows and
59 original Free-R assignments. The parent stays unchanged and unphased; the
new request keeps experimental provenance and raw HA occupancy 1.6 as discovery
only. Source/installed panels each pass 130 cases plus 42 subtests. Genuine
binding takes 25.06 s; installed relocation takes 26.90 s with original paths
denied (223 installed modules). Three positive regressions fail at f7fdc559.
The order regression fixes a reader sorting 19 D:1 atoms; model bytes are unchanged.
Only 432,745 bytes of new input-review evidence are retained; 31.24 MB of owned
package scratch was removed. No optimizer or full suite.

**At that boundary:** Hg placement remained next; the 28 November result above
now completes it. A numbered XYZ/DNA group-B child with both image forces remains.
Freeze the new policy and output lineage through the existing execution owners.
A01 remains partial and A02 gated; starting B values cannot feed quantitation.
Do not repeat completed preparation, publication, phase binding or archive checks
without a changed input or unresolved question. New-dataset free-metal screening
and mixed-species external producers remain separate work.

[Exact evidence, changed APIs, compatibility and limits](metal-ordinary-receiving.md#current-a01-registered-original-publication--27-november-evening).
Prior checkout: `ScienceCheckouts/Hazel/2026-11-27_ft-registered-publication/index.html`
under the shared GitHub workspace: a constellation view of both
open junctions and compact measured/unchanged/not-measured fields. The earlier
ordinary-construction checkout remains available for the focal-base comparison.
The `phasing.html` addendum records the final input-binding result and its limits.

## Compact mixed worker qualification — 27 November

The detached receiving candidate now shares unchanged diffraction audit functions
and the ordinary source-bound guard with a compact native worker. A real relocated
FT dry initialization preserves all 1,151 observations, 59 free assignments and
1,151 phase rows; the 84,408-byte helper bundle is retired after verified process
closure. No cycles, numbered child, scientific fit or acceptance are claimed.
Final focused native-library checks pass 80 cases / 53 subtests; host audit/runtime
coverage and the fail-before small-bundle regression are recorded separately.
[Changed files, validation, compatibility and next A01 milestone](metal-ordinary-receiving.md#compact-source-bound-worker--27-november).

## Isolated ordinary-owner receiving rehearsal — 27 November

A detached rehearsal combines Alder `1efcd034` with the already-qualified Cedar
owner pin `3453a9f8`. It receives the complete prepared-backbone, registered
phosphate and V12 dependency chain. This working candidate is not a delivered
merge or a newly accepted scientific model. Existing ordinary readers, the
unselected source parent and every historical native policy retain their meaning.

The receiving boundary freezes the old native-recipe helper for V10–V12 as
well as V5–V8: the newer live helper is not the recorded worker. Six new cases
fail before that fix. The focused source panels pass 354 cases; 31 installed
cases pass after removal of the temporary build source. The combined owner reads
the genuine unselected PDU parent with seven inherited restraints and 11 source
input roles, preserving all 215 saved files. It still has no approved AutoSol HL.
These are receiving/software checks, not a new mixed executor or scientific fit.

Cedar's newer chemistry queue/evidence own their original scientific claims;
Alder's existing integration qualification below stays distinct. Exact commands,
the initial host-environment failure (35 cases lacked Gemmi), subsequent native
qualification and compatibility limits are retained under
`branch-artifacts/Alder/owner-integration-20261127-01/`. Phenix 2.2.1-6174 supplies
libraries only; no new scientific refinement, Coot launch or full suite. The
installed 183-module read uses its own copied package and retires the build files.

## Current metal-science edge

Five older FT anomalous/f″ trials replay successfully; their original observations
match, but earlier model/B states and model-assisted phases prevent current Q/count
inference. That decision is parked. A bounded inspection change now supplies
explicit per-map σ levels with old defaults, visible coefficient provenance and
scope-safe caching; 25 focused Python and 14 JavaScript checks plus one real saved
catalog's native previews pass. No new refinement or full suite.
[Evidence, compatibility and remaining GUI review](metal-development-handoff.md#a01-evidence-inventory-and-bounded-inspection-improvement--27-november).

The retained FT maps show a continuous negative difference signal across both
N3 donors and Hg, rather than singling out the metal. This fixed-map analysis
informs count/Q restraint: it does not justify deleting Hg or lowering Q by itself.
It also records why contour levels must remain visible/editable. No new fit,
model/coefficient change or scientific acceptance follows.
[Measurements, matched figure and exact limits](metal-development-handoff.md#a01-retained-ft-pocket-density-interpretation--late-26-november).

A read-only maintained-owner transfer now records the genuine PDU parent's input
roles without widening Alder's historical checkpoint reader: seven inherited
restraints, a separately generated symmetry bond, and distinct starting/returned
models. Eighteen new and 18 installed checks pass. This parent has no approved HL;
no native admission or FT science improvement is claimed.
[Transfer contract and limits](metal-ordinary-receiving.md#read-only-transfer-from-the-maintained-ordinary-owner).

The explicit ordinary-parent mixed binding now connects verified ancestry and
original amplitude/Free-R/AutoSol HL to the existing guard and declared child
policy/scope. **49 native-library / 35 installed cases pass**; no new native fit,
FT endpoint, ordinary numbered dispatch or scientific acceptance is claimed.
[Interface, validation and remaining owner integration](metal-ordinary-receiving.md#explicit-ordinary-parent-binding--26-november).

The new metal input owner now refuses observation/phase metadata conflicting with
the run's recorded original sources and records changing during import. The final
focused set passes 206 checks; historical replay and phase-free ordinary intake
remain supported. This is an input-consistency fix, not ordinary FT parent or
mixed-runtime qualification. [Supply steps and evidence](metal-ordinary-receiving.md#supply-an-ordinary-parent-for-metal-intake).

A01 remains partial; A02 stays gated. The current protected reciprocal XYZ/group-B
route completes one native macrocycle (573 XYZ / 81 group-B observations) with
both registered crystal links, exact original Free-R/HL and held Q/f′/f″/Hg B.
An output-only replay reproduces every full-precision atom and both R values,
then captures paired work-only MLHL maps without changing the active model.
Both process groups stop and hooks restore. Cold checks pass: model 72, paired
model/maps 93, existing written-phosphate reader 84 and environmental-B preview 28.
No new unit/full suite or scientific policy change; earlier focused qualification
is reused at unchanged source hashes.

Rwork/Rfree **0.3098/0.3422**, weak phosphate density and B1 OP2–P–O5′ **87.5°**
against its recorded 108° target keep scientific acceptance open. The PDB is
byte-identical to the older parameter-scope control, so this is execution/output
qualification rather than a new improved geometry. Next: a distinct coupled
sugar/backbone input and deliberate ordinary parent/mixed-policy admission.
The offline f″ boundary remains model-phase-only ML with original anomalous
data; inherited HL is provenance, not an applied restraint in that stage.
[Exact evidence, failures, commands and checkout](metal-development-handoff.md#current-a01--complete-protected-return-and-paired-maps).

The separate ordinary integration
dependency is [source-bound ordinary parent admission](metal-ordinary-receiving.md#current-admission-boundary-and-next-a01-subgoal).
A read-only trace confirms the private FT source chain has no ordinary registry;
no parent was invented. Existing input/parent refusals and two separate source/
label semantics are documented, with Cedar prepared-publication integration as
the explicit dependency. This boundary review changed no production behavior.

The latest passive
indexed diffraction observer passes 25 source/25 installed native cases and a
7.90-second zero-cycle source-to-active-manager/target handoff. It preserves all
1,151 observations, 59 original Free assignments and HL coefficients alongside
exact XYZ/B selections and protected Hg values. Focused tests give 100 passed,
11 native skips and 18 subtests; 117 cold evidence checks pass. No scientific fit
or ordinary parent adoption follows. See the [current metal handoff](metal-development-handoff.md#a01-parameter-scope-2026-11-25).

For NASolve 0.2.0, the current release interfaces are indexed in the
[workflow guide](current-behavior.json). A retained metal-site checkpoint exposed
a distinction between an update to dictionary comparison and a change in
the NARestraints compiler. Keep the recorded assessor identity and the
compiler's workbook and software pins when reopening old work.
[Historical replay requirements](cif-doctor.md#reopening-older-checked-preparations).


C623 passed 223 focused checks with each of NARestraints 1.1.4 and the 1.1.5
candidate. Both new package distributions passed 57 tests after relocation.
Native Phenix read both restraint sets on identical deposited coordinates.

The explicit
[mixed XYZ/group-B observer and scoped writer](metal-development-handoff.md#a01-parameter-scope-2026-11-25)
now carry exact source-bound coordinate/B selections into a dry initialized native
receiver. Thirty writer regressions, 126 native compiler/binding checks and 111
installed writer/observer/payload checks pass. Sixteen ordinary writer outputs
remain byte-identical. The dry receiver preserves original HL/Free-R/scattering,
both crystal links and protected Hg B/Q/f′/f″; it performs no optimization.
The failed whole-PHIL rounding attempt remains preserved alongside the corrected
literal-preserving composition. Earlier actual-cycle and endpoint evidence stays
at its original source hashes rather than being claimed for this writer.

Adjacent focused testing found a pre-existing historical helper mismatch after
`b0133082`. A packaged frozen native-recipe resource restores the exact old V5–V8
payload bytes while retaining the modern live helper. All 140 affected compatibility,
counted-caller and crystal-binding checks pass; the initial 35 failures/156 passes
remain recorded. No historical policy hashes or saved artifacts were changed.

The maintained native literal compositor additionally passes 15 source and 15
installed native cases, exact installed FT-policy replay and a 7.18-second
zero-cycle receiver. Fifty-five cold checks preserve the new source-bound
receipt, original HL/Free-R, protected metal values and both links. These are
mechanical qualifications, not another geometry fit. The
[ordinary receiving contract](metal-ordinary-receiving.md) now orders the remaining
source admission, versioned observation and output handoff. Reuse the existing
phase writer and original anomalous/experimental-phase ancestry owners. No CLI/default activation,
new native executor, ordinary checkpoint adoption, scientific selection or upload.
The last full integration qualification remains exactly as recorded below.

## Qualified integration checkpoint — test-only amendment

The integrated candidate `1acc7892d2bc19d5572d46f430b27515a7ea6301` combines
Alder `6dc98e28`, Cedar `f83562b0` and the exact W145 adaptation `ae092936`.
The full unfiltered run completed with **1 failed, 12,845 passed, 2 skipped,
298 subtests passed in 4582.29 seconds**. All 1,501 tracked files stayed exact,
the checkout stayed clean and the test process stopped. Preserve this failed
gate; it is not a combined full PASS.

The sole failure is the extra-restraint case of
`test_unsupported_scientific_scope_is_not_dropped`: its supposedly external file
was inside the repository when pytest scratch was located there. The real
resolver correctly accepted that portable reference. Test-only amendment
`834b6b94b3c34d973bfc18142bb9934ed413421c` declares a fixture-local repository
boundary and asserts that the negative input has an absolute reference. The
complete counted-autorefine module passes in both layouts: **35 tests in 48.77 s**
inside a repository and **35 in 26.58 s** outside. Both processes stopped;
source files stayed exact. Runtime behavior and scientific policy are unchanged.

The project cadence was clarified after this afternoon checkpoint: complete
suites for substantial cross-cutting changes, focused checks for bounded fixes.
The cross-cutting runtime already completed its full execution; the follow-up is
only the reviewed fixture correction and documentation. Both subsystem reviewers
accept qualification on the **completed full execution plus focused test-only
amendment**. Runtime, native workers and all package resources remain byte-exact.
This is an explicit development integration decision, **not a fresh all-green
full-suite result**. Preserve the original failed full and both focused receipts.
There is no reason to repeat unchanged scientific/native controls for this fix.

Delivery targets Alder only; Pine and scientific acceptance remain unchanged.
The current decision/delivery records are `qualification-decision.json` and
`delivery.json` under the established Alder artifact anchor
`integration-20261119-01/`. The earlier `plan.json`, held checkpoint bundle and
afternoon report retain their evidence-time state; they do not supersede this
decision. No replacement full suite or scientific refinement is active.

Installed qualification passes for all **344 packaged files**, with the build
source and old installation removed. Old compact FT_Hg/Ag4 records, C406/C407
raw/scalar readbacks and ViewProfile positional compatibility remain exact.
W145 real map-origin reads preserve all 130 source-run files. W145 records map
selection ancestry, not the coordinates that generated a map. The independent
delivery audit passes 402 checks; its documentation-index finding is corrected
here. Willow's later W146 inspection and W147 coefficient-reader/worker patch
remain separately qualified follow-ons, outside this candidate. Reuse them.

Exact full commands, log, XML, source manifest and result remain in `full-suite/`;
the two correction commands/results are in `fixture-correction/`; package
commands and probes are in `installed/`, all beneath the integration anchor.
Tests use `PYTHONDONTWRITEBYTECODE=1`, `PYTHONPATH=src` plus the explicit clean
NARestraints `a9264f9e` source, Python 3.12.14 and pytest 9.2.0. The two skipped
tests require explicit native opt-in. The source/installed gates do not execute
a new scientific Phenix refinement. These records remain distinct from separate
historical Alder and Cedar full passes.

The 22 November A01 final-state, contact-hold and split-base freedom comparisons
are complete. A small shared score improvement does not repair the stretched DF
attachment or inherited internal strain. Straight and bent FT_Hg remain competing
hypotheses; the human endpoint is a comparator, not ground truth. The
[current metal science record](metal-development-handoff.md#a01-current-science-coupled-placement-does-not-survive-open-refinement)
owns exact native evidence and the next internal-geometry retention contract.
A further bounded native diagnostic qualifies simultaneous source-targeted
attachment distance/angle correction under the existing nine first-order holds.
The minimum-motion direction improves geometry but worsens work MLHL; 11 internal
terms stay fixed. This does not rule out other directions or qualify finite
retention/internal repair. **54 derivative checks and 451 independent assertions**
pass, with no new refinement, maps or fitted structure. The handoff records the
report-only serialization correction and inherited console-label erratum.
A01 remains partial and A02 gated. The latest compact report is
`ScienceCheckouts/Hazel/2026-11-22_ft-joint-target/index.html`; earlier model/map
comparisons stay intact, with no generated science committed.

A04's latest bounded prerequisite binds newly admitted preflight/main process
owners to the complete session declaration and unique reservation before launch.
It rejects another identical-input trial's owner while retaining historical
unbound behavior; missing terminal/phase receipts remain held. **137 distinct
focused cases across bounded runs, nine relocated installed tests and four cold
readbacks** pass; **357 package members** match. Only three metal process/session
modules change; scientific/shared process owners are unchanged. The additive
metadata costs 590 bytes in a complete synthetic session. The
[current handoff](metal-development-handoff.md#a04-current-checkpoint-cooperative-storage-reservations)
records the test-only correction, exact commands, compatibility and next recovery
boundary. No migration, recovery, retirement, scientific acceptance or new full
suite is claimed.

A04 also has an additive read-only held-session diagnostic and explicit-path
CLI. It names missing receipts/phases and requires a separate failure pin before
reporting a ready route; no allowance is released. **117 focused / 19 relocated
installed tests** and two cold witnesses pass, with **357 package members** checked.
All prior runtime modules remain unchanged. The [current metal handoff](metal-development-handoff.md#a04-current-checkpoint-cooperative-storage-reservations)
owns exact commands, report and limitations; no unsealed recovery is claimed.

A04's underlying bounded runtime follow-up **`86d34a16`** is pushed on Alder: explicit
settlement now releases unused future allowance for a newly bound, sealed stopped
partial preflight with no main child/review. Files remain. **184 focused / 105
relocated installed tests** pass, with 356 package members checked. Earlier
native-failure formats retain their behavior; old readers refuse the new
preflight kind/version. See the [metal storage handoff](metal-development-handoff.md#a04-current-checkpoint-cooperative-storage-reservations)
for schemas, exact commands, measurements and limits. This focused qualification
does not relabel the preserved integration full-suite result above. Pruning,
scheduling, unsealed recovery and scientific acceptance remain open.

Today's scientific readback and small storage rehearsal are in the
[metal handoff](metal-development-handoff.md). A01 remains partial, A02 gated,
and A04 partial. The afternoon checkout at
`ScienceCheckouts/Hazel/2026-11-19_integration/review.html` beside the repositories
preserves the held stage and scientific tables. Its adjacent `delivery.html`
records the subsequent qualification decision, without rewriting that evidence.
Only owned test scratch may be retired after retaining diagnostic evidence;
scientific inputs, outputs, shared installations and parent checkpoints remain.

The 20 November A01 diagnostics, matched ordinary continuations and explicit
local angular alternative are complete and stopped. The stronger metal-centred
term opens the Hg bridge, but leaves a short Hg–O4 contact and stretched base
attachment, with worse R values than the unchanged continuation. Native delivery
and cold readback pass; no scientific endpoint, default recipe or f″ parent is
accepted. A01 remains partial, A02 gated. The subsequent read-only movement-region
inspector enumerates the explicit whole-residue/metal region, fixed flanks and
crossing captured bonded terms; it does not move coordinates or qualify closure.
The metal handoff owns the new API's focused tests, preserved sandbox-failed
chemistry profile and passing eleven-case process-permission recheck. A subsequent
private 25-case P–O3′ pivot study reuses shared arithmetic and preserves all four
flanking bond lengths, while retained attachment strain and limited donor span
prevent a solution claim. The current editable report is
`ScienceCheckouts/Hazel/2026-11-20_pivot-motion/review.html`; no candidate PDB,
new native fit or modified-metal admission follows. The preceding junction
figure and local-angle maps remain retained. A04's separate modern-parent recovery
proof
now passes 876 cold checks and 16 synthetic refusals with no native calls or
source changes. The subsequent additive parent-layout adapter passes 96 focused tests and an
installed 876-check recovery with all 346 package files exact. Only the new
transport API/schema changes; existing readers/native workers stay unchanged.
Scientific session, full software identity and retirement remain open; the
[storage contract](metal-campaign-storage.md#implemented-fourth-step-explicit-parent-layout-transport)
owns that boundary. No full-suite rerun or new scientific acceptance follows.
A09 remains deferred until after the main A01–A08 build.

## Scientific scope and owners

The additive A04 recorded-result inspector now reads existing input archives with
explicit archive/projection/trial/expected-parent pins and preserves the distinction
between recorded statistics and a fresh native audit. **117 focused tests** pass;
**718 installed assertions** cover exact historical Hg/Ag4 readback and refusal
without original source/data access. All 348 packaged files remain exact. No
persisted schema, native worker, cleanup policy or existing reader changes. The
[storage contract](metal-campaign-storage.md#implemented-result-inspection-from-the-input-archive)
owns the command/evidence and remaining scientific lifecycle boundary.

The parallel A04 recorded-execution proof now cross-binds a saved historical Hg
result, its exact legacy parent and inputs, and its recorded worker/native/resource
identity after relocation. The private read passes 213 assertions and 11 refusals
without a new native call. Complete environment identity, scientific acceptance,
reuse and pruning remain unqualified; see the
[storage contract](metal-campaign-storage.md#recorded-execution-and-parent-cross-binding).
This follow-on changes documentation only and does not repeat runtime tests.

The completed-batch `metal publish-fdp-inputs` path now issues an independently
pinned review receipt with shared parents and exact trial/result identities.
Existing archive/trial formats remain unchanged. Sixteen final focused tests and
installed two-trial synthetic readback cover completion/interruption; no native
fit, cleanup or extra parent replay occurs. See the metal storage contract.

The additive `metal inspect-recorded-fdp` CLI reads one explicitly pinned
historical attempt without original-run/native discovery. It passed 53 focused
tests and relocated installed Hg/Ag₄ readback; schemas/defaults and scientific
acceptance remain unchanged. See the metal handoff and storage contract for
the exact historical-evidence boundary. No full suite or native fit ran.

A later investigator clarification confirms the FT B:7 O3′→B:1 P symmetry
continuation and subsequently the C/D crossover, with A:1–A:21 verified in all
three pinned source stages. D:1 remains terminal. The metal handoff distinguishes this new chemical intent from
coordinate-derived operators and the still-unqualified native symmetry policy.

The independent FT declaration audit preserves all nine current input pins and
identifies B:1/C:8 cross-symmetry connection intent and an ordinary selected
checkpoint as missing admission inputs. It preserves phosphates and all 19 pair
planes; the native inventory is not used to invent intended links. The isolated
W173 synthetic endpoint consumer refuses modified/metal permissions. See the
[metal handoff](metal-development-handoff.md#independent-ft-declarations-and-remaining-symmetry-input)
for the 90 source checks, 13 scoped refusal checks and remaining scientific limits.
This follow-on changes documentation only; no refinement or full suite runs.

The later source-bound symmetry diagnostic supplies exact B:1/C:8 contact
hypotheses and compares selected MR, original PostMR and current coordinates.
It preserves unresolved chemistry, D:1 terminal intent and the absence of an FT
slicing packet. Independent enumeration and an existing non-FT synthetic
continuation reader pass 46 scoped checks; no native work or new engine follows.

The bounded A01 coordination-topology follow-on adds an exact metal declaration
adapter and optional shared-checker input. Ordinary schema-1 calls stay unchanged;
explicit typed calls return schema 2. **309 focused tests** and **269 saved-data
checks** pass, with stopped processes and unchanged scientific inputs. Native
workers/defaults stay unchanged; no new refinement or full-suite result follows.
The FT_Hg control retains all supplied terms and no extra inter-base covalent
bond, but legacy whole-topology authority remains REVIEW. The
[metal handoff](metal-development-handoff.md#a01-current-checkpoint-explicit-coordination-topology)
owns exact commands, source files, schema limits and the next retained-parent
boundary. Generated science and local checkouts remain excluded from Git.

The bounded A04 follow-on `26b0f41c02abb44317f8579e12b6b8782d572e68` adds
only the input-transport adapter, its tests and documentation. Existing runtime
owners/native workers remain unchanged. Its **86 focused tests pass in 51.35 s**;
all tracked files remain exact and the process stops. Source/data relocation is
covered. The source-free relocated installation has **345 exact packaged files**
and reproduces saved FT_Hg/Ag4 inputs plus complete compact records. Original
scientific runs stay unchanged, no native job runs, and temporary views close.
Exact plans/commands/results are under the local Alder artifact anchor at
`input-archive-20261119-01/focused/` and `input-archive-20261119-01/installed/`.
Focused cadence applies to this additive adapter; no new full-suite pass is claimed.
The last complete shared-runtime execution remains the explicitly recorded
`1acc7892` run and its test-only amendment above.

| Scope | Current boundary | Maintained handoff/queue |
| --- | --- | --- |
| Metal geometry | **A01 partial**: FT_Hg source terms reach the native manager, but open XYZ/B geometry is unresolved; A02 stays gated | [Metal handoff](metal-development-handoff.md), [A01–A09 roadmap](metal-development-roadmap.md) |
| Modified-residue construction/refinement | **Q06 open**: PDU/DF geometry survival remains unaccepted; C406 records declared local terms without changing the fit | [Chemistry handoff](chemistry-development-handoff.md), [completion queue](cif-doctor-completion-queue.md) |
| Lean metal storage | **A04 partial**: inventory, compact records and exact input transport exist; explicit parent transport qualified; scientific lifecycle, native regeneration and retirement remain next | [Storage contract](metal-campaign-storage.md) |
| Maps/campaign interaction | Willow retains its separate owner and qualification; no new map-generation or density-fitting policy enters here | [GUI contract](gui.md), [architecture](architecture.md) |

The two subsystem handoffs preserve their evidence-time branch statements and
commands. They are scoped implementation/scientific records, not competing root
integration queues. Update the relevant handoff and milestone together. Use
existing patches/readers before new diagnostics; no repeated weight, derivative
or native sweep is justified merely by this merge.

The A01 follow-up now binds a fresh fixed-coordinate FT_Hg interpretation to
the actual retained endpoint, after proving the old capture has stale XYZ/B.
Phenix 2.2.1-6174 completes in 2.25 s with unchanged inputs; 260 cold checks
retain all supplied contacts. The six-case intake diagnostic preserves canonical
movement restrictions and refuses stale parents, unwanted neighbors and B/Q
changes. Product sources stay exact; whole-parent authority and supported
modified/metal manager retention remain open. The metal handoff owns the numbers,
commands and parallel A04 next step; no new scientific acceptance follows.

## Compatibility and remaining limits

The package includes Cedar replay resources and Alder viewer resources. The
testing contract keeps focused development profiles and requires a full gate for
integration/cross-cutting changes; documentation-only work needs document checks.
Both science-checkout and evidence-retention policies survive unchanged.

Current artifact readers/defaults and fixed native worker bytes are preserved.
No old run is rewritten or admitted, no checkpoint selected and no scientific
data uploaded. New capabilities retain their existing explicit policies and
schema boundaries; integration itself introduces no new artifact schema.
Refine Doctor's declared-site continuation remains a separately qualified gap.
Receiving Pine, a release merge, scientific acceptance and completion of A01–A08
are separate decisions. The matched A01 continuation, donor-span/current-state
objective reviews and explicit angular alternative are complete. The metal
handoff owns the next linked base/metal pose scope and the withheld numerical
profile. No repeated unchanged controls are queued. A04 has explicit parent
transport; scientific session/software identity
and the compact child lifecycle still precede pruning.

## Received Cedar release evidence

The post-release sulfur-link code at `10caadc7` passed the unfiltered Cedar suite
on Python 3.12.14 with 13,186 tests, 319 subtests and two optional native modules
skipped. The installed reader reproduced seven deposited-model reports after relocation.
C611 passed 419 focused acquisition and linked-chemistry tests and another 108
focused preparation and sugar tests. C612–C613 used native Phenix 2.2.1-6174,
Coot 1.3.3 and NARestraints 1.1.4. The trial used the original scaffold observations
and Free-R flags.

The 0.2.0 release brought the full Cedar history through Pine to main. Its two
ordinary Phenix restarts retained both crystal junctions. The next small
integration adds read-only sulfur-link inspection. Cedar's Q07 work continues
with the unselected D:4 trial and the four-site parent.
[Archived commands and receipts](history/README.md#november-26-cedar-roadmap-audit) ·
[CIF Doctor evidence ledger](cif-linked-native-registration-evidence.json).
