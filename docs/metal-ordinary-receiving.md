# Ordinary receiving for mixed XYZ/group-B refinement

Updated 30 November 2026. A01 mechanical integration; A01 science remains partial
and A02 quantitation is gated. A numbered mixed worker now returns the constructed
Hg model and both crystal links together. Its ordinary registry consumer now
reopens an actual REVIEW child; scientific acceptance remains separate.

## Numbered mixed return and ordinary review — 30 November

The opt-in `round-local-metal-mixed-execution-v1` policy freezes the previously
verified metal construction, original observations/Free-R/HL, ordered restraints,
explicit parameter scope and both crystal-link definitions inside an existing
`AutoRefine/round_NNN/mixed_runtime/` directory. The native worker uses the existing
source guard, native parallelity/output owner and grouped crystal-phosphate force
owner. It changes neither historical worker bytes nor the held construction.

The worker first performs a zero-cycle preflight. The host independently reads
the saved native evidence and seals its admission before returning a refinement
command. One to five explicitly requested cycles are supported. All 859 FT XYZ
positions, including Hg, are mobile; the 42 DNA group-B variables are active,
while Hg B and all Q/f′/f″ stay protected. Current scope is reciprocal XYZ,
single-process Phenix 2.2.1-6174 with MLHL and the declared original experiment.
Real-space and multiprocess refinement are not qualified by this policy.

`refinement_mixed_checkpoint.finish_execution` receives completed preflight and
refinement phases plus their original owned-process records. It verifies the
exact commands, process IDs, bounded durations, stopped groups, request/phase
identity, both restored force owners, original experiment and written outputs.
It seals a small immutable `execution.json`; it launches no process and changes
no selected model. A historical absolute command is provenance only: each full
input path must agree with its declared anchor, and operational reads resolve
the current run/dataset/repository references and checksums.

`publish_completed_execution` uses the existing guarded registry append to
receive that exact return as an unselected `refine-NNN` REVIEW child. Registry
**schema 7** distinguishes this meaning from the held-input schema 6; worker,
request and execution records retain their separate schema 1. The held input
remains unusable. The returned child is mechanically reusable, not scientifically
accepted. It retains original observations, explicitly declared external AutoSol
phases, ordered inherited/metal restraints and a `mixed_execution` output record.
Generic refinement or a manual descendant cannot discard the protected scope
and crystal links; continuation needs its own qualified explicit interface.
No automatic selection, schema rewrite of old registries, or f″ run follows.

The ordinary reader reuses its call-local verified registry while checking the
held input's native evidence. It does not recursively reopen the same child or
pin the whole mutable registry as scientific ancestry. Changed source/phase/
process/output files refuse. The guarded save preserves a competing newer
selection, and leaves the completed output available for reconciliation.

### Explicit ordinary AutoRefine dispatch

`execute_autorefine(..., metal_mixed_request=MixedRequest(reference))` joins
those existing owners for the first mixed child of a held construction. The caller
explicitly names the held checkpoint, its current registry **record** checksum,
Phenix Python/version, one to five cycles and `AutoRefine/metal-mixed-v1`. This
development path requires reciprocal XYZ, DNA group B, original experimental
phases, fixed Q/f′/f″ and one process. It rejects conflicting flags and late
restraint overrides; the checked input owns the scientific policy. The ordinary
CLI and campaign defaults are unchanged.

The call validates the input before allocating an immutable numbered round.
It then runs zero-cycle preflight, cold admission, refinement, saved-return
qualification and unselected ordinary publication. Default native deadlines are
120/600 seconds, with explicit positive limits no greater than 1,800 seconds per
phase. The existing process owner persists live identity, cleans up its own
process group on interruption, and requires verified closure. Saved PIDs are
never used to stop a later process.

An incomplete attempt retains its input, logs and process records. The next
explicit mixed attempt skips occupied round numbers without overwriting them;
generic AutoRefine retains its existing collision refusal. Competing registry
changes refuse publication and retain the completed result. A previous process
without verified closure holds a new launch; a saved PID is never treated as a
live handle. A verified interrupted owner may proceed to a new number. If publication
succeeds but report writing fails, `mixed-failure.json` says `REPORT_INCOMPLETE`
with `checkpoint_published=true`, so recovery does not repeat a fit. Process,
failure and anchored round reports use schema 1. Genuine public dispatch and
installed relocation are qualified below. Continuation of a mixed child remains
explicitly refused; neither execution nor portability accepts its chemistry.

### Genuine FT rehearsal and scientific limit

One zero-cycle phase completed in **11.27 s**, followed by one completed cycle
in **244.52 s**, with both owned processes stopped. Independent cold reads pass:
594 XYZ and 84 group-B observations, exact written PDB/mmCIF and paired map
coefficients. Rwork/Rfree are **0.3274/0.3383**, from the native starting scale
stage 0.3523/0.3740. Preflight values 0.3854/0.3836 describe initialization and
must not be relabelled as the fitted starting scale stage.

Hg–N3 distances improve 2.762/2.220 → 2.063/2.144 Å; the two crystal P–O3′
distances change 3.241/3.081 → 1.527/1.620 Å. However, DF N1–C2 stretches
1.388 → 1.641 Å against its actual native 1.396 Å target, and C1′–N1 reaches
1.844 Å against 1.499 Å. The saved native report contains those targets. This
is a returned-geometry problem, not evidence of a missing dictionary. Consult
the [sulfur-angle audit](metal-df-c2-angle-audit.md) and retained 23 November
base/attachment-weight and donor-approach controls before proposing another arm.

Returned equal-base/donor B previews are **48.05/56.79 Å²**, not applied. Hg B
remains 72.95 Å², Q=1 and f″=0 unmeasured. The ordinary and difference maps each
contain 1,092 work reflections, exclude all 59 original Free-R reflections and
do not fill missing data. These model-assisted MLHL maps do not independently
validate atom count or occupancy. All 148 original scientific source files remain
unchanged; no existing run is pruned.

The public caller then completed a matched preflight (11.09 s) and one-cycle
fit (240.94 s), with both processes stopped. Dispatch and cold registry read took
443.36 s. The new unselected `refine-003` reproduces `refine-002`: PDB, mmCIF and
final-geometry bytes match; all numerical MTZ columns, indices, cell, symmetry
and wavelengths match despite different binary MTZ hashes. This qualifies the
caller boundary, not a new scientific geometry hypothesis. All 254 prior files
outside the mutable report/registry stay exact; their earlier bytes are retained.

The printed bond RMS of 0.099 Å combines 958 covalent bonds (0.0223 Å RMS),
47 other supplied DNA distances (0.4455 Å RMS), two crystal connections and two
metal distances. The supplied DNA set contributes 95.0% of squared deviations.
These unweighted distance statistics do not attribute forces or target energy.
Local DF outliers remain unacceptable. Exact retrospective force attribution
also lacks the retained full masks/scales/likelihood core and unrounded atomic
state; capture a bounded same-state diagnostic during the next independently
justified native experiment. The [current roadmap](metal-development-roadmap.md)
owns its scope and the no-repeat boundary.

### Same-start cycle-budget comparison

The same ordinary construction then completed five cycles as sibling
`refine-004 → metal-001 → postmr`. The input binding, ordered scientific files,
worker bytes, 859 mobile XYZ atoms, 42 DNA B groups, fixed scattering scope and
both crystal links match the one-cycle request exactly; only the requested cycle
count changes. Preflight took 9.69 s, refinement 1,297.29 s within its 1,500 s cap,
and complete dispatch/cold read 1,592.52 s. Both processes stopped; 327 prior
files outside the mutable registry/report remain exact. It stays REVIEW and
unselected. This is a same-start budget comparison, not continuation or a claim
of convergence.

Rwork/Rfree change **0.3274/0.3383 → 0.3102/0.3400**. DF C1′–N1 improves
**1.844 → 1.697 Å** and N1–C2 **1.641 → 1.492 Å**, still above native targets.
Hg–N3 becomes 2.024/2.052 Å, but the bridge bends 142.9 → 123.3° and the
Hg···DT O4 contact contracts **1.753 → 1.288 Å**. Crystal P–O3′ distances are
1.635/1.630 Å. The short contact and local chemistry prevent scientific adoption;
Rwork alone cannot select the five-cycle return.

Five-cycle DF/DT base means are 32.48/85.03 Å². Equal-base/donor metal-B previews
are 58.75/67.49 Å², not applied; Hg B=72.95, Q=1 and unmeasured f″=0 remain
fixed. Each native map retains only 1,092 work coefficients and no Free-R data.
The new base's nine B=20 values and eleven inherited scaffold values share one
DF group: the observed group shifts are +10.24/+12.48 Å² after one/five cycles.
The starting-B provenance audit does not establish a cause or authorize a new
inheritance policy. Source-equivalent and whole-residue construction policies
have different prerequisites from this DA-to-DF partial-base replacement.

Methods A1002–A1011 retain the prior-control differences, exact execution,
geometry/B/map reads and three inspected paired figures. The 1.08 MB checkout
`ScienceCheckouts/Hazel/2026-11-30_ft-cycle-count/` has 23 verified local links
and points to the important 9.62 MB native attempt instead of copying it. Its
initial publication precheck failed on a not-yet-created destination path;
resolving that path fixed only the report caller, with no scientific rerun.
A01 stays partial and A02 quantitative f″ stays gated. No unchanged cycle,
weight or donor-angle grid follows this comparison.

### Private matched starting-B control

A separate input changes only the nine new DF base B fields from 20 to
42.25 Å², the original DA base median rounded from 42.245. The maintained
source-graph selector verifies complete 10/9-atom host/target bases and eleven
retained scaffold atoms. All other PDB bytes—including XYZ, Q and metal B—are
exact. This is an initialization hypothesis for a changed base, not chemical
atom correspondence or later metal environmental-B calibration.

Phenix 2.2.1-6174 completes a new source interpretation (2.40 s), guarded
preflight (6.49 s) and one-cycle fit (260.34 s including process ownership and
the optional post-fit diagnostic). It uses the same 859 XYZ/42 group-B scope,
three metal terms, original data/Free-R/HL and both registered crystal links as
`refine-003`. Automatic weights may respond under the same policy. The private
input/return uses existing numerical/force owners without ordinary admission,
parent replacement or registry selection. Processes stop and sources stay exact.

Rwork/Rfree are **0.3257/0.3383**, versus **0.3274/0.3383**. N1–C2 improves
1.641 → 1.599 Å, while C1′–N1 worsens 1.844 → 1.860 Å and Hg···O4 shortens
1.753 → 1.721 Å. The bridge remains about 143°. The B change alone does not
repair the pocket. DF/DT base means become 45.59/63.14 Å²; equal-base/donor
metal-B previews 54.36/63.10 Å² are not assigned. No default or f″ parent advances.

Methods A1015–A1025 and `a01-numbered-mixed-20261130-01/seed-b-only-01/`
retain exact source membership, input/command hashes, process closure, saved
measurements and two paired editable map figures. The 0.88 MB report
`ScienceCheckouts/Hazel/2026-11-30_ft-starting-B/` has 19 verified local links.
Native data remain local and are linked, not duplicated in the report.
The optional force probe fails before directional evaluations on a native
Miller-index array conversion. Its partial snapshot lacks partial-F arrays and
cannot establish exact retrospective forces. Native outputs are already written
and unchanged. A separate cold read verifies all 859 atoms within output
rounding, the original 1,151 F/HL rows and 59 free assignments, and both observed
F/sigma normalization events. It cannot supply the absent partial-F arrays,
explicit mask indexing, fresh-core targets or post-error flag-restoration proof.
The fit is not repeated to fix this diagnostic. A first preflight
output-directory failure and read-only caller errors are preserved separately.
Runtime code/tests are unchanged; no full suite is repeated for this evidence.

### Two local directions at a newly initialized frozen score

The optional post-fit capture failure is qualified separately on six small
native tests, including the original Miller-index failure and six early/late
restoration scenarios. No completed FT refinement is repeated for that repair.
One subsequent private diagnostic uses the saved unrounded 859-atom endpoint,
original observations/Free-R/HL and the same complete restraints, including
both crystal-phosphate corrections. Fresh solvent-mask and nuisance-scale
initialization changes no atomic parameter or observation. Its Rwork/Rfree
reproduce the saved values within 8e−16; saved mask values also match. Its new
MLHL core and explicit zero partial-F arrays are declared, not attributed to the
unrecorded historical optimizer state.

| Positive movement extends the bond | Complete geometry slope | Work-MLHL slope | Local preference |
| --- | ---: | ---: | --- |
| DF C1′–N1, 1.860 Å | +149.99 | +0.000040 | Both favour shortening |
| DF N1–C2, 1.599 Å | +58.86 | −0.000397 | Geometry favours shortening; work score favours extension |

Slopes are separate native units per Å, not a combined weighted objective.
Two central step sizes (0.0001/0.00001 Å) pass all eight component comparisons
using direct summation; native FFT gradient signs agree. Both image owners are
active, all 1,092 work rows exclude the 59 free rows, and atomic/scattering state,
fixed arrays and bindings restore exactly. Twelve target calls close in a
15.95 s owned process. A cold reader independently checks the saved observations,
indices, projections, derivative tests and source hashes without new evaluations.
The Hg contact and DNA strain remain unacceptable; no coordinate/model selection,
f″ parent, new map or historical force attribution follows.

The inspected six-file checkout is 0.37 MB with 15 local links:
`ScienceCheckouts/Hazel/2026-11-30_ft-frozen-directions/index.html`. Methods
A1023/A1027–A1035 and `a01-numbered-mixed-20261130-01/frozen-endpoint-01/`
retain the exact scope, commands, full state and cold checks. The native evidence
occupies about 3.56 MB. Environment-selection and phase-row caller errors are
recorded; no native execution was repeated for those readers. No maintained
runtime/schema/default change or new full suite. The following private control
addresses the final held-B coordinate question without adding ordinary admission.

### One final coordinate-only pass after group B

The written post-B child feeds one private XYZ-only cycle. Only the strategy
line changes from `individual_sites + group_adp` to `individual_sites`; all
859 B/Q/f′/f″, seven chemical files, two crystal connections and the original
F/HL/Free-R experiment remain protected. Native automatic XYZ weighting stays
enabled; one process, the native 25-iteration setting, a 3 Å displacement bound
and a 750 s process limit define this experiment. PDB rounding at the input is
explicit; this is not an exact unrounded continuation of a historical target.

The adapter reuses Alder's pinned callback/restoration and witnessed-normalization
owners with Willow W324's complete-state return and coordinate-mask checks from
its immutable 400-file installation at source `5b968e0b`. It supplies no forces
and is explicitly private; it neither relaxes `ParameterScope`'s active group-B
contract nor creates schema-7 continuation authority. Six synthetic tests check
fixed non-XYZ fields, identity, reflections, motion bounds and optimizer flags.
Fresh interpretation and independent native preflight pass before the fit.

One Phenix 2.2.1-6174 cycle closes in 195.11 s, with 563 XYZ target calls and no
group-B optimizer calls. C1′–N1 improves 1.860 → 1.730 Å, N1–C2 1.599 → 1.491 Å,
C2–S1 1.711 → 1.674 Å and Hg···O4 opens 1.721 → 1.779 Å. The bridge straightens
143.1 → 149.3°. Rwork/Rfree change 0.3257/0.3383 → 0.3280/0.3365. The two
P–O3′ links return 1.656/1.651 Å. These are partial improvements, not accepted
chemistry or demonstrated convergence. DF/DT base mean B stays 45.59/63.14 Å²;
Hg B=72.95 Å², Q=1 and f″=0 remain fixed, with f″ unmeasured.

Cold review verifies the complete 859-atom unrounded state, all 1,151 original
F/HL/Free-R rows through two witnessed common normalizations, both restored image
owners, exact written outputs and rounding. Each map still has 1,092 work-only,
nonfilled coefficients. The complete indexed return is 253,820 bytes. Methods
A1037–A1047 and `a01-numbered-mixed-20261130-01/fixed-b-xyz-01/` preserve commands,
inputs, source checks and results; the paired 0.94 MB report is
`ScienceCheckouts/Hazel/2026-11-30_ft-final-XYZ/index.html` with 23 checked links.
Native files are linked once. No product runtime/schema/default changes, repeated
full suite, selected endpoint or quantitative f″ fit follows. The following
audit closes the earlier retention/approach comparison before another physical
experiment is selected.

### Historical receiver and chemical-context audit

The combined tighter-base and four donor-approach restraints were already tested
on 24 November with 859 mobile XYZ atoms, 42 DNA B groups and both crystal links.
Those were five-cycle controls, with actual native maximum iterations 25 despite
an inherited descriptive field saying 60. The real-space stage processed no DNA
residues. They are not missing whole-model experiments to repeat.

The old original/constructed returns have bridges 174.0/173.7°, DF C1′–N1
1.536/1.543 Å and Rwork/Rfree 0.3066/0.3371 and 0.3059/0.3362. They remain
unaccepted: for example, the older original DT C1′–N1 is 1.421 Å and DT C4–N3
is 1.320 Å. Comparing only Hg geometry hides residual DNA strain.

Methods A1050/A1051 reuse A1002/A1003's original-data and recipe comparisons,
then read the saved written models, native geometry reports, interpreted monomer
definitions and actual fixed scattering states. Fifty input files are checked;
no native fit or target evaluation runs. Printed geometry is checked against model
rounding. Old final geometry reports are pinned at this audit, not retroactively
assigned an absent historical checksum.

| Assumption | Older combined control | Current source context |
| --- | --- | --- |
| Thymine restraints | Custom QT1 | Native DT; all 21 heavy-bond and 30 angle target/width pairs differ |
| Example C4–N3 target / width, Å | 1.414 / 0.033 | 1.382 / 0.008 |
| Example C2–N3–C4 target / width, degrees | 123.7 / 2.68 | 127.2 / 0.6 |
| Hg scattering type | Neutral Hg | Explicit Hg(II) |
| Background f′ | Fixed element-specific values | Fixed zero |
| DF base retention | Ten bond and sixteen angle widths halved | Prepared source widths |
| Donor approach | Four additional hypothetical angles | Two distances and the imported donor-vertex collinearity term |

Reflection bytes and phase numbers agree, but starting XYZ RMS differs by
0.581 Å and B values differ. Older maps included Free-R, whereas current maps are
work-only. These differences confound interpretation; none is proven to cause
the remaining short contact. Restoring a loose custom DT dictionary or neutral
Hg to recover the earlier picture is not justified. All f″ values here are zero
and unmeasured. The native Hg/O4 nonbonded threshold is 2.016 Å; that repulsion
parameter is not an ideal Hg–O coordination distance.

Current chemistry stays **explicit Hg(II), prepared source-faithful DF and native
DT**. DF's retained OP2/HOP2 state is deliberate, not a newly found repair bug.
The [current preparation owner](../src/nasolve/cif_preparation_qualification.py)
does not normalize nonreacting phosphate protonation. The
[16 November source record](history/metal-foundation-pause-2026-11-16.md)
preserves this exact state, and the
[Cedar completion queue](cif-doctor-completion-queue.md) assigns explicit
chemical-state transition authority to Q13. No such transition is introduced.
The metal recipe is an explicitly rebound N3/N3 proposal with its original
unqualified-chemistry warning. A neutral-source label describes its ligand
source history, not the current Hg scattering charge.

The donor trace reuses the already recorded investigator confirmation that Hg
replaces both N3 hydrogens and the completed 19 November neutral/anion comparison.
Routine donor-state automation remains deferred, not a new A01 prerequisite;
the retained neutral-source proposal is explicit. A prototype S/N drawing is not
donor authority, and a human endpoint remains comparison evidence. Do not repeat
the earlier chemical-state comparison or transplant its private aliases/targets.

Evidence is local under `branch-artifacts/Alder/a01-numbered-mixed-20261130-01/history-scope-01/`.
`audit.json` and `source-context.json` retain methods, hashes, native terms and
cross-references. The first bare-PHIL reader failed on list-valued scalars; its
correction is preserved. A1050's neutral-only Hg display selector was empty for
current Hg2+, while its complete scattering inventory was correct; A1051 repairs
that display by exact atom identity. Neither reader issue required a fit.
This documentation-only checkpoint changes no runtime, schema or defaults;
the 1,167 source/test pins remain at the fully tested `cee8eb42` scope.

### Geometry-only rotation about the two donor atoms

The exact saved unrounded final-XYZ endpoint defines a 0.552 Å-radius circle for
Hg around the fixed A:12 N3–B:4 N3 axis. Rotating on it preserves both Hg–N3
distances, 2.094/2.082 Å, the 149.35° bridge and the imported donor-vertex angle
to numerical precision. All DNA and B/Q/f′/f″ remain fixed. This is a distinct
azimuthal direction from the earlier toward-axis and along-axis force probes.
It does not add local approach angles, an O4 bond or a new chemical state.

| Geometry-only pose | Hg displacement, Å | Hg···O4 DT, Å | Hg···S1 DF, Å |
| --- | ---: | ---: | ---: |
| Current endpoint | 0 | 1.780 | 3.331 |
| −90° about the donor axis | 0.780 | 2.466 | 2.720 |
| Analytic maximum O4 clearance, −155.49° | 1.079 | 2.715 | 2.435 |

Eight predefined 45° positions and the analytic O4-distance maximum are inspected.
All nine crystal operators participate in a metric-bounded search for any atom
image within 3 Å over the entire circle; the nearest contacts are in the identity
copy. The two donor distances and triangle angles agree within 10⁻¹⁰, and a full
turn closes within 10⁻¹² Å. The repulsion threshold 2.016 Å is not an ideal Hg–O
bond length; new sulfur proximity is not a coordination assignment.

The existing, checksum-verified human endpoint has Hg–N3 2.109/2.104 Å,
Hg···O4 3.028 Å and Hg···S1 3.969 Å. It is not used as a seed or target, and its
stored f″ is ignored. No diffraction score, native fit, new map, scientific
selection or quantitative parent follows from this geometric construction.
The stretched DNA remains unchanged. The following frozen score tests whether
work diffraction and complete native geometry support another point on the
circle, retaining the exact experiment and both image owners.

Methods A1054–A1056 and `a01-numbered-mixed-20261130-01/hg-azimuth-01/` retain
the source checks, full contact inventory and analytic figure recipe. The initial
reader correctly stopped on different D:1 PDB/native ordering; complete atom-label
binding fixes that reader without changing the model. A temporary native-hierarchy
lifetime error stopped the first renderer before any figure; the corrected
renderer holds its hierarchy explicitly. Neither issue ran refinement.

The visually inspected, four-file 352 kB interim is
`ScienceCheckouts/Hazel/2026-11-30_ft-Hg-placement-freedom/index.html` with ten
checked links and editable SVG. Scientific inputs remain linked once. Runtime,
schemas and defaults are unchanged; no repeat of the full suite or prior fits.

### Frozen likelihood opposes the sampled Hg-only escape

One private scoring process reconstructs the saved final-XYZ diffraction state:
the complete indexed F/sigmas, original HL/Free-R assignments, masks, partial-F,
scale arrays and captured returned-manager likelihood parameters. New Fcalc from
the matching native atoms agrees exactly, as do Fmodel, MLHL and the baseline
Rwork/Rfree **0.3280/0.3365**. No scales, likelihood, masks or atoms are refined.
This replays the captured returned-manager core, not a historical optimizer
object or a standalone portable refinement checkpoint.

Eight predefined alternative positions plus the original are scored with native
FFT and separately labelled direct summation. Both favour the original among
these samples. At −90°, opening Hg···O4 to 2.466 Å costs **+0.01065 work MLHL**
and saves **0.3125 raw nonbonded units**. At the maximum-O4 position the work cost
is +0.01520. Only nonbonded geometry energy changes: both Hg–N3 distances, the
existing angle, all DNA and other restraint families remain invariant. Raw
restraint and likelihood units are kept separate. Native neighbour-list counts
vary 11,164–11,169; no fixed normalized-geometry score or combined weight is
inferred. No Free-R ranking, new map, confidence interval or selected pose follows.

Four central-derivative comparisons pass at 10⁻⁴ and 10⁻⁵ radians. The work
derivative at the starting point is slightly negative for positive rotation,
whereas the raw geometry derivative is positive. The finite result therefore
does not prove a continuous optimum at exactly zero; a finer Hg-only search is
not justified as a cure for the DNA/contact problem. Both registered image
owners remain active; their gradients are observed four times each. All fixed
arrays, atomic parameters/flags, algorithm and callbacks restore exactly.

The first initialization stops before pose scoring because the default native
cell constructor changes the last floating-point digits of γ. A corrected
reader preserves the recorded cell without disabling compatibility checks.
**Seven native synthetic tests pass in 0.200 s** (rounded); the trigonal case
fails with the earlier reader and passes with the correction. The same panel
checks complete nonzero-partial-F replay and changed index, flag, atom, target,
scale and array refusals. A new live geometry owner then completes the bounded
diagnostic in **14.08 s**. There are **24 position/algorithm evaluations, 49
counted probe likelihood calls and two replay likelihood calls**, with zero
atomic optimizations. The earlier stopped initialization is preserved.

Cold review independently reconstructs all 24 pose hashes using the captured
native **model cell**, retains its last-bit distinction from the observation
cell, and verifies the complete frozen source and process closure. The first
cold reader used the observation cell for that Cartesian round-trip and was
correctly refused; rereading the saved result fixed it without another native
process. These are numerical provenance distinctions with no physical angle
interpretation. A future standalone snapshot needs its native model-frame
context explicitly; the private replay already requires that qualified owner.

Methods A1059–A1072 and `a01-numbered-mixed-20261130-01/hg-azimuth-01/` retain
both reader generations, focused commands/results, failures and the successful
`native-score-02/cold-review.json`. The complete successful diagnostic occupies
4.47 MB; the stopped first initialization 3.02 MB. Important scientific inputs
are not pruned. The visually inspected four-file report is 387 kB with twelve
checked links at `ScienceCheckouts/Hazel/2026-11-30_ft-Hg-frozen-score/index.html`.
Its editable figure displays geometry and data costs on separate axes. No
production source, schema or default change and no repeated full suite.

The current stretched DNA is unchanged; A01 remains partial and A02 is gated.

### Intact thymine roll cannot clear the contact on its own

The prior P–O3′ whole-nucleotide grid and DF N1-pivot profiles are different
controls. A new geometry-only question keeps Hg, both N3 donors and thymine C1′
fixed, then rotates its intact source-defined base about C1′–N3. The maintained
source-graph cut selects nine base atoms from the installed DT dictionary;
eight move and N3 stays exactly fixed. Pinned Willow W324 `TaperedMotion` and
`CoordinateMask` supply existing degree-based rotation and a 1.5 Å displacement
bound. No new motion engine or chemical-state definition is introduced.

Five prospective poses at −20, −10, 0, +10 and +20° preserve all internal base
pairwise distances, the glycosidic length, both metal distances and the existing
metal angle. Hg···O4 changes from 1.780 Å to a sampled maximum of **1.837 Å**,
while the outermost base atom moves **1.305 Å**. The two sugar-side junction
angles change from 109.02/116.94° to 103.84/122.66° in that opening direction;
source handedness remains, but neither sign retention nor small numerical
invariance proves chemical acceptance. Stacking plane and centroid observations
against B:3/B:5 and a full nine-operator 3 Å proximity listing remain in the
record. The proximity list is descriptive, not a replacement nonbonded energy.

An independent cold calculation gives a stronger stopping rule. O4 and Hg lie
1.612524 and 0.221491 Å from the rotation axis, with 0.485396 Å axial separation.
Thus even unrestricted 360° rotation has maximum separation
`sqrt(axial² + (radius_O4 + radius_Hg)²)` = **1.897161 Å**. That is below the
observed native ordinary 1–4 nonbonded threshold **2.016 Å**, which is not an
ideal Hg–O coordination distance. Sugar/stacking and the displacement bound can
only reduce attainable clearance. This rules out this isolated roll as the sole
contact remedy; it does not rule out coupled donor, sugar, flank or Hg movement.
No native score, optimization, new map, selected model or finer grid follows.

Methods `A1075_base_roll_geometry.py` and `A1076_review_base_roll.py` run with
`PYTHONDONTWRITEBYTECODE=1`, Phenix **2.2.1-6174** Python and the declared Alder
source. Geometry completes in **1.17 s**; five pose hashes/independent rotation
identities pass, and changed displacement, angle and contact records are all
refused. The first reader supplied NumPy scalar types to a strict shared API;
conversion to built-in floats corrects the caller only. The initial ±30° plan
then stopped before its first pose because it exceeded 1.5 Å. The range was
reduced prospectively to ±20°, preserving the guard; the analytic safe bound is
23.026°. Both stops and their methods remain under
`a01-numbered-mixed-20261130-01/base-roll-reader-01/` and `base-roll-01/`;
`base-roll-02/` holds the successful geometry and cold review. No production
source/schema/default change, migration, pruning or repeated scientific suite.

### Whole-nucleotide motion opens the pocket but strains the joins

This distinct private question lets the sugar follow its base. W196–197 supplies
an existing interior-window scope/protection precedent on synthetic 5W6W data;
it is not FT_Hg validation. The completed A571–582 seed moved the different
A11/B5 canonical flank and largely relaxed back. A690–706 used earlier custom
thymine/Hg chemistry. None is relabelled as the present comparison.

The complete source-defined DT base establishes a least-squares plane normal.
Intact B:4 rotates about N3 along that normal; B:3/B:5 receive two-thirds of the
angle and B:2/B:6 one-third. B:1/B:7, the other strands, both donors and Hg remain
fixed. Axis sign is chosen from the geometric O4-clearance derivative before
any diffraction score. Existing pinned Willow W324 arithmetic moves **100 atoms**
and preserves **759** exactly. Every nucleotide retains its internal distances,
angles, chirality and plane geometry. Six ordinary inter-residue bonds and their
angles are measured explicitly; both registered crystal connections remain fixed.
This tests one prescribed taper, not an optimized closure path or generalized
coupled-pair constructor.

The initial prospective ±10° range would move an atom 1.535 Å and is refused
before emitting a pose. Retaining the 1.5 Å guard gives declared 0/±5/±9° samples,
with maximum motion **1.382 Å**. A system-Python planner attempt also stops before
plan/native execution because Bio is absent; the existing environment succeeds
with the unchanged planner. These observations remain recorded.

| Central DT rotation | Hg···O4, Å | Longest crossed backbone bond, Å | Δ work MLHL, native FFT | Δ raw geometry |
| --- | ---: | ---: | ---: | ---: |
| −9° | 1.469 | 1.719 | +0.008005 | +1771.9 |
| −5° | 1.608 | 1.660 | +0.002853 | +530.4 |
| 0° | 1.780 | 1.618 | 0 | 0 |
| +5° | 1.948 | 1.783 | +0.001489 | +696.6 |
| +9° | 2.081 | 1.922 | +0.005685 | +2221.0 |

The exact saved Fcalc/Fmodel, indexed original F/HL/Free-R, captured masks/scales
and MLHL core replay without fitting those quantities for the scored poses.
Native FFT and direct summation agree on the finite direction of change; at +9°
direct ΔMLHL is +0.005627. The infinitesimal direct likelihood derivative is
−0.0001434 per degree, so the finite result does not prove that exactly zero is
a continuous optimum. The raw geometry derivative is +12.8977 per degree.
No finer grid, Free-R ranking, new maps, atomic optimization or selected pose
follows. Rwork/Rfree remain the source **0.3280/0.3365**; Hg B/Q/f′/f″ remain
protected, and f″=0 is unmeasured.

Cold attribution reconstructs the actual native simple bond and angle objects
for every term touching the motion. At +9°, backbone bond terms add **1535.00**
and backbone angles **636.09** raw units; other inter-residue DNA bonds/angles
add 17.66/47.96. Internal nucleotide contributions remain unchanged. B:3 O3′–B:4 P
stretches 1.618 → **1.922 Å** and B:1 O3′–B:2 P 1.616 → **1.905 Å**; their observed
native target is 1.607 Å. Nonbonded improves **14.31** raw units, but does not
compensate for the backbone cost in the complete geometry sum. Likelihood and
geometry units remain separate; no combined weight is inferred.

Native nonbonded observations include both strands and all crystal images in
the active manager. Within the reported contact range, both source and +9° have
five proxies touching A, 98 touching B and one touching Hg; categories can overlap
and these are proxy counts, not unique physical interactions. C/D have no contact
in that listed range, but stay in the full calculation. Native total restraint
counts vary **11,159–11,179** with neighbour refresh. All static chemical/image
terms remain exact, as do all fixed fractional and Cartesian coordinates.

The owned process completes and stops in **18.11 s** using Phenix **2.2.1-6174**:
**16** position/algorithm evaluations, **33** probe likelihood calls and two replay
calls, zero atomic optimizations. Four central derivative checks pass at 10⁻³
and 10⁻⁴ degrees. Both crystal-image gradient owners run four times; full atomic,
array and callback restoration passes. Independent cold read reconstructs all
16 poses and the exact summed bond/angle changes. The seven-case saved-state
reader panel is reused, not rerun. No full suite is repeated for private evidence
and documentation; all 1,167 runtime/test pins remain at the full-tested source.

Methods A1079–A1087 and `a01-numbered-mixed-20261130-01/coupled-flank-01/` retain
geometry, commands, protected inputs, full scoring evidence, cold attribution,
contact observations and reader notes. The four-file **687 kB** appendix is
`ScienceCheckouts/Hazel/2026-11-30_ft-Hg-frozen-score/coupled-flank.html` with
**17** checked links. It appends to the existing checkout without modifying its
original files or duplicating models/maps. Its editable SVG preserves the
constellation style and separates raw geometry from work likelihood.

### Intact nucleotide with both backbone lengths closed

The next bounded calculation preserves both actual B:3 O3′–B:4 P and
B:4 O3′–B:5 P lengths from the outset. They are held at their measured source
values **1.618323/1.602994 Å**, not reset to the native 1.607 Å ideal or given
weaker restraint weights. The whole B:4 nucleotide moves rigidly about fixed
N3; Hg, the other donor, B:3/B:5 anchors, 840 atoms and both crystal connections
remain exact. Nineteen atoms can move within the same 1.5 Å cap. Internal base,
sugar and glycosidic geometry therefore remain unchanged.

**Methods.** P lies on the intersection circle of spheres around N3 and the
fixed incoming O3′. The moving O3′ lies on spheres around N3, P and the held
outgoing P. The two intersection signs give proper rigid frames reconstructed
through the pinned W324 motion arithmetic. The local two-constraint Jacobian
has rank two, leaving one tangent; its estimated 2.01 Å movement requirement
exceeds the cap but is not itself a finite exclusion. A first finite domain
estimate crosses an intersection endpoint and stops before generating a pose.
The corrected calculation explicitly derives the feasible branch endpoints
before evaluation. All source and failed-attempt evidence is preserved.

Twenty-one finite geometry evaluations take **0.23 s**. The best found
source-sign pose reaches Hg···O4 **1.815874 Å** with **0.555932 Å** maximum atom
motion and closure residuals no greater than 1.2×10⁻¹⁵ Å. Both branch folds
remain within the cap, so this single-sign search is not treated as a global
exclusion. A separate conservative interval calculation encloses **both signs**
over the complete necessary P≤1.5 Å domain. Ignoring the other atoms' caps makes
that domain larger than the admissible whole-nucleotide family. The largest
upper enclosure is **1.899844 Å**, below the predeclared 1.900 Å goal and the
observed **2.016 Å** native ordinary 1–4 threshold; the latter is not an ideal
Hg–O coordination distance.

The interval calculation processes **666** boxes and retains **334** covering
leaves with no unresolved gaps. Arithmetic is outward rounded; derived source
constants have 10⁻¹⁰ padding and trigonometric values 2×10⁻¹⁴ padding. An
independent **55-digit Decimal** implementation derives dot/cross expressions
from the exact binary source coordinates and checks **1,002** leaf endpoints
and midpoints (812 real intersections), plus all recorded finite evaluations.
Altered endpoint displacement and missing-leaf controls both refuse. This is
a conservatively padded numerical enclosure, **not a formal proof from an
interval-certified library**. It applies only to this source, rigid nucleotide,
fixed Hg/N3 and B3/B5 anchors, and retained cap; flexible sugar/backbone and
neighbour motion remain outside the exclusion.

At the illustrated closed pose, DT C1′–N1 stays **1.471 Å** and its two sugar
attachment angles remain unchanged. C4–N3–Hg changes only **76.11 → 77.24°**.
Incoming O3′–P–OP2 instead changes **113.07 → 91.23°**, and the outgoing
C3′–O3′–P angle **120.29 → 125.57°**. Length closure alone is not chemical
qualification. No native geometry/diffraction score, optimizer, refinement,
model/map output or selected checkpoint follows from this calculation.

Methods **A1090–A1096**, `rigid-closure-01/` and `rigid-closure-02/` under the
existing local numbered-mixed evidence root retain exact source/method pins,
the first stopped attempt, prospective plans, finite displacements, complete
intervals and cold review. Geometry generation uses the Phenix **2.2.1-6174**
Python environment; no Phenix refinement worker is executed. The four-file
**313 kB** appendix is
`ScienceCheckouts/Hazel/2026-11-30_ft-Hg-frozen-score/rigid-closure.html`, with
**15** checked links and all eight earlier files unchanged. No models/maps are
duplicated. All 1,167 runtime/test pins remain at the full-tested source; only
private evidence and documentation change, so no full suite is repeated.

### Matched flexible-sugar accommodation

The next comparison now allows the sugar/backbone to accommodate the prescribed
base opening. The source graph selects the complete nine-atom DT base plus
C1′ as a rigid core. N3 is the exact rotation origin and is excluded from the
nine moving core atoms; translation stays zero. No atom is snapped back after
rotation. The ten remaining B4 atoms supply 30 flexible Cartesian parameters.
All **840** other coordinates, including Hg, both donors and both crystal-link
endpoints, remain exact. This reuses the pinned W334 `PartitionedMotion`
arithmetic (401-file manifest), without importing its phosphate-only native
qualification as metal-site authority.

**Methods.** Two SLSQP geometry-only optimizations use the predeclared **0/+9°**
core orientations. The complete current Phenix geometry and both image-force
owners stay active. Two equality constraints preserve the measured outgoing
source bond lengths; the C1′–N1 bond stays rigid. All four flexible-to-core/held
covalent connections are inventoried. The original native targets and weights
are unchanged. Each flexible Cartesian component is bounded by
0.95×1.5/√3 Å, a conservative box inside the existing displacement cap. One
constant divisor of 100 conditions the complete raw geometry objective; no
relative family weights or variable normalization are introduced. The saved
work likelihood is observed at each pose with exact source masks/scales/MLHL
core, and is never optimized or used to select an angle.

| Prescribed base orientation | Hg···O4 (Å) | Δ raw geometry | Δ work MLHL, FFT | Active Cartesian bounds |
| --- | ---: | ---: | ---: | ---: |
| Saved source | 1.780 | 0 | 0 | — |
| 0° with flexible sugar | 1.780 | −61.963 | +0.003159 | 2 |
| +9° with flexible sugar | 2.081 | +35.914 | +0.003479 | 0 |

Both controls converge: **53/51** iterations and **105/99** objective calls for
0/+9°. The positive opening removes 2940.736 raw units from its initially
strained sugar configuration. Both source outgoing lengths remain within
6.96×10⁻¹³ Å, C1′–N1 stays **1.471 Å**, and all four recorded chirality signs
survive. The +9° maximum movement is **0.962 Å**. Native direct-summation work
changes are +0.003165/+0.003481. The +9° minus 0° FFT difference is +0.000320;
no statistical significance is assigned. The 0° box boundary prevents treating
that control as an unrestricted optimum.

Length accommodation is now demonstrated, but geometry and diffraction are
not accepted. The +9° C4–N3–Hg approach is **85.07°**, incoming O3′–P–O5′
**115.51°** against its existing **104°** target, and B3 C2′···B4 O5′ is
**2.737 Å** against the native **3.440 Å** ordinary nonbonded threshold.
Raw nonbonded cost rises 14.812 despite clearing the Hg oxygen contact.
Neighbouring-base centroid/plane observations remain separate from the native
geometry totals. The source DF geometry and all held neighbouring residues
are outside this repair scope.

**Validation and storage.** Phenix **2.2.1-6174**, one owned **74.96 s** process,
stopped with full source/scattering/callback restoration. Six **sampled** native
directional derivatives qualify selected core/flexible directions, not every
possible flexible variable. All **225** poses cold-reconstruct exactly in the
native model cell and independently agree with Rodrigues rotations. An altered
parameter record refuses; the source-only partition check also rejects a
translated core with held N3. Both registered image-gradient owners run
**208** times. Exact source Fcalc/MLHL and Rwork/Rfree replay succeeds; raw
bond/angle changes independently reconstruct from retained native terms.
There are **451** probe likelihood calls plus two source replay calls, zero
native diffraction-refinement cycles, and two private geometry optimizations.

Methods **A1099–A1108** and `flexible-sugar-01/` retain the contract, prospective
plan, exact command/process, compact parameters/displacements, source-pinned
native inventories, cold geometry and full-model packing observations. Native
evidence is about **4.2 MB** before presentation files. The four-file **330 kB**
appendix is `ScienceCheckouts/Hazel/2026-11-30_ft-Hg-frozen-score/flexible-sugar.html`
with **18** checked links; the twelve preceding files remain unchanged.
There are no new model/map exports or dataset copies. Full-precision feasibility
does not establish rounded-PDB preservation; any exported-model handoff must
separately check the written Hg/N3 positions, lengths, contact and handedness.
All 1,167 product runtime/test pins remain unchanged from the full-tested source;
no full suite is repeated for this private scientific diagnostic.

### Matched current-chemistry donor directions

**Purpose and prior-work boundary.** Test whether missing metal approach angles
explain the short oxygen contact, while retaining the current chemical inputs.
The 23/24 November controls already tested four angles, but used custom QT1,
neutral Hg, tighter DF widths and other starting XYZ/B. Those results cannot
supply this matched comparison. No earlier control is rerun unchanged.

**Methods.** Both arms begin from the same written final fixed-B XYZ endpoint
(`fixed-b-xyz-01/refined_001.pdb`, SHA-256 prefix `c43ca40c`). Each uses native DT,
source-faithful DF/HOP2, Hg(II), original base widths, the two Hg–N3 distances,
existing donor-vertex collinearity term and both physical crystal connections.
The treatment adds only C2/C4–N3–Hg direction hypotheses at each donor. They
substitute Hg for H3 in the recorded source angle terms: DF **115.9 ± 2.72°**
and **119.52 ± 1.945°**; DT **116.5 ± 3°** for each. These are declared
hypotheses, not independently calibrated Hg coordination ideals. No O4 bond,
nonbonded exclusion, sulfur change or chemical-state transition is introduced.

Native preparation verifies identical 859-atom XYZ/ADP/Q/f′/f″, monomer targets,
source widths, diffraction and links; exactly four added angle proxies and all
other proxy details match. Two genuine dry preflights return the identical full
initialized state hash (`f8f83f73…`), Rwork/Rfree **0.3564/0.3386**. These fresh
initialization scores are distinct from the earlier saved final score. Both
complete Phenix **2.2.1-6174** executions use one XYZ cycle, maximum 25 iterations,
one processor, and all B/Q/f′/f″ fixed. Existing automatic XYZ weighting remains
active; selected wx values are **30.469/31.821**, wx_scale 0.5. The intervention
is an added restraint recipe under this policy, not a fixed-weight force test.

| Written-model measurement | Existing recipe | Four added angles |
| --- | ---: | ---: |
| Rwork / Rfree | 0.3156 / 0.3379 | 0.3164 / 0.3388 |
| Hg···O4 DT, Å | 1.425 | 1.802 |
| Hg–N3 DF / DT, Å | 2.036 / 2.038 | 2.027 / 1.985 |
| N3–Hg–N3, degrees | 135.4 | 147.6 |
| DF C1′–N1, Å | 1.774 | 1.789 |
| DF N1–C2 / N3–C2, Å | 1.527 / 1.346 | 1.536 / 1.435 |
| DF N1/N3–C2–S1, degrees | 139.5 / 103.4 | 139.2 / 104.8 |
| DT C1′–N1, Å | 1.504 | 1.504 |
| B3→B4 / B4→B5, Å | 1.620 / 1.607 | 1.618 / 1.607 |
| B7→B1 / D7→C8 crystal links, Å | 1.634 / 1.616 | 1.642 / 1.637 |
| Owned native fit duration, s | 30.25 | 30.37 |

**Interpretation.** The four angles partly relieve the unwanted contact and
straighten the bridge, without preserving the DF base and attachment. Its
C1′–N1 remains too long, sulfur directions are distorted and the DT approach
angles remain far from the proposed targets. Neither model meets acceptance;
Rwork remains above 0.30. Completion of this bounded cycle is not convergence.
Mean DF/DT base B remains **45.59/63.14 Å²**, Hg B **72.95 Å²**, Q **1**, and
f″ **0, unmeasured**. This private comparison neither selects an ordinary
checkpoint nor authorizes environmental-B assignment or quantitative f″.

**Validation.** Cold review checks all 859 non-XYZ states and the original
**1,151** observations, **59** Free-R assignments and HL values after witnessed
common F/sigma normalization. Both crystal-image owners and hooks restore.
All written Cartesian coordinates agree with the complete unrounded return
within **0.000501 Å** per component. Each 2Fo−Fc/Fo−Fc map has **1,092 work-only**
coefficients, no free reflections or missing-data filling. These are
model-assisted MLHL maps, not independent atom-count evidence. The two
preparations, two dry preflights and two complete fits are verified stopped.
The unchanged six-check fixed-XYZ guard qualification is reused; no full suite
or product test is repeated for this docs/private-experiment change. All
1,167 runtime/test pins remain identical to full-tested `cee8eb42`.

**Retained failures and reproduction.** The first treatment layout is refused
before native preparation because its output lies under a source-input parent.
A sibling `inputs/` layout preserves the exact recipe bytes; the successful
control preparation is reused. A first cold comparator incorrectly required the
two distinct native-receipt hashes to match. Its corrected reader verifies each
receipt against its own pinned input, then compares the physical inventories;
only the receipt identity is exempted. Both failed helpers remain preserved,
with no repeated fit. Methods **A1111–A1125**, `approach-current-01/` and
`approach-current-02/` retain plans, exact argv/environment/version, source hashes,
phase results, full native outputs, cold measurements and process closure.
The latter `plan.json` explicitly points to the reused `-01/control` and new
`-02/approach` arms; do not discover them by basename. Invoke the retained
A1118 owner with `<control|approach> <prepare|preflight|refine>` only as a new
numbered experiment, never to overwrite these completed outputs.

The four-file **531 kB** paired-map appendix is
`ScienceCheckouts/Hazel/2026-11-30_ft-Hg-frozen-score/current-approach.html`,
with editable SVG, exact rendering metadata and **22** checked links. All sixteen
earlier report files remain exact. No dataset/model/map copies are added to the
report or Git. The two coordinate-changing evidence nodes occupy about **38.8 MB**,
mostly native receipts/validation and geometry outputs. Preserve these important
source-pinned nodes pending shared storage-owner compaction; their retention is
different from regenerable fixed-XYZ f″ trial output.

**Next boundary:** define a general base-shape-preserving coupled pair/sugar/flank
construction/refinement comparison with the existing Cedar/Willow owners.
First establish chemically qualified source base shapes; freezing this already
distorted DF would preserve the problem. Hold explicit external boundaries and
both crystal links, then evaluate sugar handedness, attachment, donor geometry,
packing, maps and R statistics together. This is planned work, not an implemented
new constructor. No unchanged fit, angle/weight grid, weaker chemical dictionary
or new state transition is queued. A01 stays partial and A02 gated. No product
runtime, schema, compatibility, default or migration change follows.

### Source-consistent cores with flexible sugars — 1 December

**Purpose and pipeline role.** Preserve the declared base shape during placement
rather than allowing DF's distorted attachment to survive as an implicit rigid
reference. This is a private A01 construction control before open XYZ/B
acceptance and A02 f″ quantitation. Source agreement is not independent chemical
calibration; no new Hg-bound target, protonation, charge or ordinary default is
established. The selected ordinary `postmr` checkpoint remains unchanged.

**Prior work and sources.** The November 30 rigid-closure, flexible-sugar and
four-donor-angle comparisons already locate the coupled base/attachment problem.
Cedar's graph-derived base fragment and source frame are reused; two independent
graph cuts agree on each nine-heavy-atom base, with C1′ retained in its core.
The current DF dictionary (SHA-256 `11bbe89831ad762573bd220b7b05679c7bdecaafcd0f401808c28c673fb96f81`)
agrees with its exact native core terms to 0.018 widths. Its C2–S1 target is
1.638 Å and its declared sulfur angles are 126.83°/115.92°; this is not the older
QF1 reference. The original DF endpoint reaches 6.10 widths. The generic CCD
ideal DT reaches 6.17 widths against this native DT context, while the observed
DT core reaches only 0.99. Therefore use source-consistent DF and observed DT,
not both generic ideal templates. The existing DF chemical-source uncertainty
and HOP2/OP2 declaration remain explicit.

**Method.** The unchanged W334 partition owner combines two rigid ten-atom
base/C1′ cores with twenty independent Cartesian sugar/backbone atoms. Hg and
both N3 donors are held; 38 atoms can move and 821 stay fixed. Each of three
controls has a prescribed core orientation: original cores, restored DF at 0°,
and restored DF with DT opened 9°. SLSQP minimizes the same full raw native
geometry cost (divided by the constant 100 solely for numerical scale), with
four exact original polymer-length equalities, the same Cartesian bounds and
1.5 Å whole-atom cap. Both crystal-link owners stay active. All B/Q/f′/f″,
original observations/Free-R/HL, masks, scales and MLHL core remain frozen.
Work likelihood is observed, not optimized; no diffraction cycles run.

| Control | Iterations / objective calls | Δ raw geometry | Δ frozen work MLHL, FFT / direct |
| --- | --- | --- | --- |
| Original cores | 80 / 176 | −82.4060 | +0.00300206 / +0.00299533 |
| Source DF / observed DT | 79 / 173 | +2.6514 | +0.00413607 / +0.00413236 |
| Source DF / DT +9° | 75 / 169 | +100.5580 | +0.00446658 / +0.00445752 |

Both source-DF controls retain C1′–N1 at **1.49928 Å** versus original 1.73070;
DT stays 1.47132 Å. The +9° case opens Hg···O4 from **1.77956 to 2.08123 Å**.
All four original polymer lengths survive within 10⁻⁷ Å, all seven monitored signed-volume
signs survive, and core terms retain their exact source widths. Nevertheless,
DF C7···A:11 C2′ is **2.97069 Å** against the native ordinary nonbonded threshold
3.860 Å; that threshold is not a metal coordination target. DF C1′–C2′ and
C1′–O4′ remain 1.59740/1.47531 Å, its C4′–C5′–O5′ angle reaches **125.917°**
against 109.72°, and C5′ y reaches its Cartesian bound. The +9° DT also retains
B:3 C2′···B:4 O5′ at 2.73677 Å against 3.44 Å. This locates residual packing
and attachment strain, not an accepted structure or grounds to widen a box
without changing the coupled placement question.

**Validation and evidence.** Phenix **2.2.1-6174** completes the three controls
in one owned **189.29 s** process, then stops. Thirty finite-difference
comparisons over fifteen sampled directions pass at two step sizes. An
independent Rodrigues reconstruction verifies all **590** recorded poses and
rejects a changed parameter record. Original diffraction replay is exact, the
constant native restraint inventory is checked, all non-XYZ scattering values
survive and both image/scoring owners restore. The first pure partition check
refused NumPy scalars; A1130 converts the caller's values to builtin floats,
without relaxing the shared guard. A1129's refusal remains retained.

Evidence root: `branch-artifacts/Alder/a01-base-shape-20261201-01/`.
`source-core-audit.json`, `partition.json` and `native-01/plan.json` declare
source/consumer/context. `native-01/cold-review.json` and `packing-review.json`
retain exact measurements and input hashes. The process receipt pins every
method and command. From the active source checkout, the completed commands are:

```bash
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1128_audit_source_cores.py"
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1130_pair_core_contract.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1132_plan_pair_core.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1134_run_pair_core.py"
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1135_review_pair_core.py"
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1136_review_pair_contacts.py"
```

`ALDER_RUNNERS` denotes the everyday checkout's ignored
`branch-artifacts/Alder/runners`; it is a task-specific path substitution, not
basename discovery. These immutable controls refuse existing outputs. Consult
their retained evidence rather than rerunning them. The 519 kB four-file figure
and report is `ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/index.html`, with
19 checked links, editable SVG and rendering provenance. Original endpoint maps
are reused unchanged at 2mFo−DFc 1σ/2σ and mFo−DFc ±3σ; they are not newly refined
candidate maps. No model/map copies or scientific data enter Git. Native
evidence is about 6.03 MB before the report. All 1,167 runtime/test pins remain
identical to full-tested `cee8eb42`; documentation/link checks replace another
unchanged suite. No schema, compatibility or migration change.

**Next boundary.** Allow one coupled core orientation/placement and attachment
comparison with the same source shapes, data and weights. Measure the crowded
base and its neighbouring sugar explicitly; merely expanding the sugar box
cannot move the held core or neighbour. Qualify work gradients separately if a
later objective includes diffraction. Full open XYZ/B acceptance, environmental
metal B and fixed-XYZ/B/f′ f″ trials remain downstream; A01 is partial and A02
gated. No pose from this geometry-only comparison is exported or selected.

### Coupled source cores and neighbouring backbone — 1 December

**Question and prior work.** The preceding held-core control repairs DF shape
but crowds A:11 C2′ and strains the sugar. The new comparison lets both intact
base/C1′ cores rotate/translate while the pair and four neighbouring sugar/
backbone fragments accommodate. It reuses the exact completed `source_df_0`
control rather than repeating that optimization. Earlier November 22 split-base
motion kept internally distorted bases and a different native context; November
30 tapered rigid flanks lacked these independent Cartesian freedoms.

The same W334 partition owner now has **80 moving / 779 held atoms**, sixty
flexible sugar/backbone atoms and **192 parameters**. Hg stays fixed. Neighbour
base/C1′ frames stay held. Native covalent graphs, bound to interpreted atom
identities, define the flanks; no guessed C5M/C7 alias is used. Four original
pair joins plus four outer flank joins retain their original lengths. Both
physical crystal connections and all native geometry targets/weights remain
active. Conservative boxes guarantee the original 1.5 Å displacement limit;
DF already uses 0.876 Å of that allowance to restore its source shape.

**Completed native comparison.** SLSQP minimizes the same full raw geometry
objective as before (constant numerical divisor 100). The first owned process
stops at 350 objective evaluations after 120 iterations; all 424 poses and full
restoration are reviewed. The one declared continuation starts at exactly that
accepted iterate, retaining its source hashes, bounds and weights. It converges
in 183 further iterations / 486 calls. The 565 continuation poses independently
reconstruct, including proper core rotations and exact native cell conversion.
Phenix **2.2.1-6174** process times are **161.86 / 289.66 s**. Both groups stop,
all image/parallelity/scattering owners restore, and all non-XYZ state is fixed.
This is zero diffraction-refinement cycles; no candidate map or PDB is written.

| Measurement | Held-base source-DF control | Coupled final |
| --- | --- | --- |
| DF / DT C1′–N1 (Å) | 1.49928 / 1.47132 | 1.49928 / 1.47132 |
| Hg–N3, DF / DT (Å) | 2.09440 / 2.08229 | 2.11957 / 2.11328 |
| Hg···DT O4 (Å) | 1.77956 | 2.09323 |
| N3–Hg–N3 (°) | 149.353 | 155.587 |
| DF C7···A:11 C2′ (Å) | 2.97069 | 3.29661 |
| DF C4′–C5′–O5′ (°) | 125.917 | 122.192 |
| Raw geometry change vs original endpoint | +2.65142 | −218.73098 |
| Frozen work MLHL change vs original endpoint | +0.00413607 | +0.00977295 |

The direct structure-factor work change is **+0.00973095**. Geometry improves,
but diffraction does not. DT's C4–N3–Hg approach remains **85.115°**, and DF's
sugar angle is still far from its 109.72° source target. A:11 C2′···DF OP1 remains
**2.74459 Å** against native 3.440 Å, while the C7 contact threshold is 3.860 Å.
These ordinary nonbonded thresholds are not coordination ideals. Nine bounds
remain active: three DF rotation components, DF y/z translations, DT z
translation, DF C5′ y, DT O5′ y and A:13 OP2 y. Therefore this is one bounded
local geometry solution, not an unrestricted packing result or accepted model.

All eight joins close within **5.27e-12 Å** numerically. That is a constraint-
solver check, not experimental distance precision. **18 actual sugar centres**
and five additional **named-atom phosphate signed volumes** retain their signs.
The earlier seven-term control is six sugar centres plus one phosphate volume;
its earlier sugar-only shorthand was imprecise, while all numerical checks
remain valid. Source DF core terms remain within 0.018 widths; current DT stays
within 0.99. Neither changes chemical state or establishes an independent metal-
bound reference geometry. Source B/Q/f′/f″ and original observations, Free-R/HL,
masks/scales and MLHL core are unchanged; f″=0 stays unmeasured.

**Validation and reproducibility.** The pure closure Jacobian checks all 192
columns; eighteen kinematic pullbacks are sampled separately. At each native
start, **36** finite differences sample **18** directions at two step sizes.
This does not qualify every native derivative or the work-score gradient. Cold
readers independently reconstruct all 424 + 565 recorded poses, reject altered
parameters and reconcile native bond/angle costs. Final packing is read from
its own retained full native inventory; the budget-stop reader did not invent
an absent final inventory. The continuation supplies that missing readback.

Evidence is under `branch-artifacts/Alder/a01-base-shape-20261201-01/`:
`coupled-01/partition.json`, `plan.json`, `process.json` and `partial-review.json`;
`coupled-02/plan.json`, `process.json`, `cold-review.json` and retained probes.
Methods A1142–A1160 preserve the import/identity/cell-conversion refusals and
final caller corrections. Using the same `ALDER_RUNNERS` convention above, the
completed commands were:

```bash
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1145_coupled_core_flank_contract.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1147_plan_coupled_core_flanks.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1149_run_coupled_core_flanks.py"
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1151_review_coupled_partial.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1152_plan_coupled_continuation.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1154_run_coupled_continuation.py"
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1155_review_coupled_continuation.py"
```

A1149's recorded nonzero exit is the declared objective-budget stop, with full
restoration; the continuation completes. Reuse the exact evidence, not another
unchanged run. No product/runtime/schema/compatibility/migration change occurs;
all 1,167 pins match full-tested `cee8eb42`. The **548 kB** four-file appendix is
`ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/coupled-placement.html`, with SVG,
rendering metadata and **20** checked links. All four preceding report files
remain exact. Original endpoint contours remain unchanged at 1σ/2σ and ±3σ;
there are no newly refined candidate maps. About **22 MB** of local evidence,
including controls and private figure drafts, is retained without model/map
copies in the report or scientific data in Git.

**Next boundary.** A small work-reflection directional-derivative check through
these same allowed motions precedes any new search. Keep the fixed Hg control,
original flags and both image owners. The current ordinary parameter guard
expects Cartesian XYZ and group B, not arbitrary rigid moving cores. Static
inspection of Phenix's rigid-body minimizer is recorded in
`retention-boundary.json`; it does not establish participation of the coupled
attachment/coordination restraint objective. Coordinate that retention interface
with the existing owners rather than replacing the optimizer by default.
A01 stays partial; A02 and environmental-B quantitation remain downstream of
an accepted open XYZ/B endpoint. No scientific selection changes.

### Work-reflection derivatives through coupled motion — 1 December

The next check asks whether native work-reflection gradients reach the same
nonzero-angle rigid-core/Cartesian partition. It does not optimize coordinates
or B. Prior A1029/A1062 work checked other Cartesian/Hg directions; the earlier
November 21–22 strict FFT failures already establish why native FFT baselines
and direct-summation derivative diagnostics must stay separate. This new context
is not grounds to repeat that earlier diagnosis or describe a new Phenix bug.

Ten directions cover inward rotations/translations of both bases and six
sugar/backbone tangents. All eight polymer joins are retained to first order;
second-order forward samples stay inside every recorded box and the whole-atom
cap. Steps are **1e-4 / 1e-5 Å** of maximum first-order atom motion. The largest
finite join drift is 1.12e-8 Å; these probes are not adopted finite placements.
Fixed Hg, source B/Q/f′/f″, original observations/Free-R/HL, masks/scales/MLHL
core and both crystal-image owners remain unchanged.

| Component | Direct summation | Native FFT |
| --- | --- | --- |
| Work gradient vs numerical difference | **20/20 pass**, max error 3.65e-9 | **0/20 pass**, max error 0.02204 |
| Raw geometry vs numerical difference | **19/20 pass** | Same **19/20 pass** |
| Raw geometry at the smaller step alone | **10/10 pass** | Same **10/10 pass** |

Work tolerance was declared as 2e-6 absolute plus 2e-5 relative; geometry as
1e-3 absolute plus 3e-5 relative. No threshold changes. The B:5 tangent at 1e-4 Å
has geometry error **0.00101415** against **0.00100004**; its smaller step passes.
That finite-step limitation stays visible. Work checks are separately qualified
for direct summation, not converted into a blanket algorithm-level pass.
Parameter-space and Cartesian work derivatives agree within **1.54e-11**.
All native work derivative indices match the original **1,092** work rows and
exclude the **59** free assignments. A deliberately altered pose refuses;
setting every work gradient to zero would fail all forty work comparisons.

Phenix **2.2.1-6174** completes the owned diagnostic in **47.54 s** and restores
all callbacks/scattering state. A cold reader independently reconstructs **86**
poses and recomputes all **80** derivative comparisons. There are zero searches,
refinement cycles, new maps or model exports. Evidence is
`a01-base-shape-20261201-01/work-gradient-02/` under the Alder artifact anchor.
`work-gradient-01/` retains a preparation refusal: interpretation text occupied
the reserved source-qualification reference field. The corrected sibling plan
uses a separate text field, with identical directions/steps/tolerances; the
first process stopped before Phenix initialization.

Methods A1163/A1168 declare the plan, A1164 evaluates it, A1170 owns the process,
and A1171 performs the cold read. Exact completed commands, using the earlier
`ALDER_RUNNERS` anchor convention, are:

```bash
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1163_plan_coupled_work_derivatives.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1168_restage_coupled_work_plan.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1170_run_coupled_work.py"
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1171_review_coupled_work.py"
```

The compact two-file numerical appendix is
`ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/work-gradient.html`, **8,427 bytes**
and **12** checked links; all eight earlier report files remain exact. No
scientific payload enters Git. All 1,167 runtime/test pins still match the
recorded full-tested source. No new full suite, runtime/schema/default change
or migration. The current checkpoint remains `postmr`, with no accepted f″ parent.

The finite comparison and matched attachment response below now close that
small-rotation question. Derivative agreement remains separate from admission
of an ordinary moving-core XYZ/B caller. The roadmap owns the next queue.

### Finite base rotation and matched attachment response — 1 December

**Purpose and behavior.** A fixed-sugar rotation can overstate the cost of moving
an intact base. This comparison first measures two prescribed opposite DT-core
rotations, then lets exactly the same sixty sugar/backbone atoms accommodate
each position. It tests whether the small direct work-score preference survives
recovery of the attachment. It does not select a metal geometry or optimize
diffraction. Previous held-orientation controls used different core positions
and only twenty flexible atoms; their completed results are not rerun here.

The qualified nonzero-angle DT rotation direction is sampled at **±0.10 Å** of
maximum first-order core motion (actual maximum 0.099997 Å). Hg and both N3
donor positions stay fixed. Two source-compatible base/C1′ cores, the original
conservative boxes and 1.5 Å original displacement cap remain in force. A
larger 0.25 Å inward proposal is refused before native scoring: Hg···O4 would
be 1.968 Å, below its existing native ordinary nonbonded floor of 2.016 Å.
As established in the earlier contact audit, this is a clash guard, not a
calibrated Hg–O coordination target.

| Prescribed DT pose | Δ raw geometry, fixed surroundings | Δ raw geometry, accommodated DNA | Δ direct work, fixed surroundings | Δ direct work, accommodated DNA |
| --- | --- | --- | --- | --- |
| Inward, 0.10 Å maximum core motion | +50.19286 | +1.26482 | −0.00015584 | −0.00013438 |
| Outward, 0.10 Å maximum core motion | +62.60576 | +1.22146 | +0.00015180 | +0.00013037 |

All changes are relative to the same unrotated coupled endpoint. Raw geometry
and frozen direct work MLHL have separate units; no joint score is inferred.
The inward response recovers **97.48%** of the added geometry penalty and most
of its small work-score gain. However, the preceding coupled endpoint was
already worse than the original by +0.00973095 direct work MLHL: this inward
gain recovers only about **1.4%** of that deficit, not a whole-model solution.

| Returned attachment/metal measure | Unrotated coupled | Inward, accommodated | Outward, accommodated |
| --- | --- | --- | --- |
| DT O4′–C1′ (Å), native 1.420 ± 0.011 | 1.41489 | 1.41402 | 1.41577 |
| DT C2′–C1′ (Å), native 1.518 ± 0.010 | 1.51444 | 1.51383 | 1.51503 |
| O4′–C1′–N1 (°), native 108.0 | 108.01 | 108.18 | 107.86 |
| O4′–C1′–C2′ (°), native 105.9 | 105.10 | 104.96 | 105.24 |
| C2′–C1′–N1 (°), native 114.3 | 115.07 | 115.52 | 114.66 |
| Hg···O4 (Å) | 2.09323 | 2.04321 | 2.14293 |
| C4–N3–Hg (°) | 85.11 | 83.63 | 86.60 |

These angles describe the restrained model, not experimental fractional-degree
accuracy. The base shapes and their C1′–N1 bonds remain exact. Sugar recovery
does not change the prescribed metal geometry: the inward direction still
shortens Hg···O4 and worsens the donor approach. Neither arm is accepted.

**Methods and evidence.** The finite comparison uses six native scoring poses,
independently reconstructed, and completes in **24.40 s**. The accommodation
uses the existing native full-geometry objective and SLSQP loop, with exactly
the same terms, weights, constant numerical scale, limits and closure Jacobian
as the completed coupled control. Only the **180 Cartesian sugar/backbone
parameters** are optimized; all twelve core-motion parameters are prescribed.
Both arms start from the same saved attachment state and converge in **144
iterations**, with **403 / 401** objective calls. Their complete owned Phenix
**2.2.1-6174** execution takes **301.90 s**; **813** scoring poses independently
reconstruct. This is actual geometry minimization, with zero diffraction cycles.

Eight original polymer joins, eighteen sugar stereocentres and five additional
named-atom phosphate signed volumes survive. Final join residuals are below
2.4e-12 Å, a solver/reconstruction check rather than chemical precision. All
nine original active-bound entries persist (six core parameters now prescribed,
three free Cartesian coordinates at their bounds). Hg, original B/Q/f′/f″,
1,092 work rows, 59 excluded free assignments, AutoSol HL, masks/scales/MLHL
core and both registered crystal links remain fixed. Native state and callbacks
restore and both processes stop. Source Rwork/Rfree stay 0.32797/0.33653; no new
R statistics, maps or anomalous response are claimed.

Evidence lives under `a01-base-shape-20261201-01/finite-dt-01/` and
`attachment-response-01/` at the Alder artifact anchor. Plans, process receipts,
exact inputs/method pins, compressed scoring records and cold reviews are kept.
The initial accommodation cold reader expected a summary field present only in
the derivative probe; its refusal is retained. A1188 reads the original indexed
reflection capture directly. No native fit or derivative sweep was repeated.
Completed commands, using the declared `ALDER_RUNNERS` convention, are:

```bash
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1176_plan_finite_dt_rotation.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1179_run_finite_dt.py"
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1180_review_finite_dt.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1181_plan_attachment_accommodation.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 "$ALDER_RUNNERS/A1184_run_attachment_response.py"
env PYTHONDONTWRITEBYTECODE=1 /Users/svecchio/Applications/phenix-2.2.1-6174/bin/phenix.python "$ALDER_RUNNERS/A1188_review_attachment_response.py"
```

The inspected four-file appendix is
`ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/attachment-response.html`,
**153,326 bytes**, with editable SVG, PNG, exact summary and **16** checked links.
All ten preceding files are unchanged; models/maps are linked, not copied.
No runtime, schema, compatibility, defaults or migration change; all 1,167
runtime/test pins match the recorded full-tested source. No full suite is rerun.
No scientific payload is committed or checkpoint selected. A01 remains partial;
A02 environmental-B/f″ quantitation remains gated.

The following source/weight audit uses this completed attachment evidence; no
finer small-rotation grid is queued.

### Selected native weight and scoring-state boundary — 1 December

The original fixed-B XYZ run selected **5.0**. Its saved
`last_observed_xyz_weights.wx` is **15.6979307619**, the final trial evaluated,
not the chosen result. The exact owner-declared `refine-native.log` records
the **Best weight** row at line **8467**, followed by 25 selected iterations /
27 function evaluations. This is a read-only finding in the completed run;
no fit was repeated and no preceding diagnostic combined scores with that value.

Installed Phenix `xyz_reciprocal_space.run_all` tries weights, uses its scorer
to select one, restores that trial's coordinates, force-updates masks and
recreates target functors. A callback on the last XYZ target evaluation therefore
cannot stand for the subsequent selection. The original capture also explicitly
identifies a fresh returned-manager MLHL core after output, not a preserved
optimizer core. Even the correct printed weight does not by itself bind the
later combined objective.

The native consumer forms
`T = (wx × wx_scale) × work target + w × normalized geometry target`.
With native normalization enabled, geometry is the raw residual divided by
`max(1, live restraint count)`. The attachment-response records contain counts
from **11,162 to 11,179**. They used a deliberately different geometry-only
objective, raw residual divided by the constant numerical scale 100, with the
work score reported separately. Do not substitute that raw residual into the
native weighted target. The native weight generator can also copy/shake/filter
coordinates and gradients and update masks; it is not the frozen diagnostic
context merely because the same reflections are involved.

**Private reader and qualification.** A1193's `observe_selected_xyz` reads the
native-shaped scorer selection and live weight object separately from an
optional same-stage last-trial observation. Missing trial information remains
unknown. It checks caller-supplied scientific-state fingerprints before/after
capture, detects weight/selection changes, detaches the compact result and
rejects invalid captures. It installs no hooks, changes no native fields, supplies
no optimizer and admits no checkpoint. The future caller must authenticate the
actual Phenix object and bind its fingerprint/capture to full model/data/flags/
HL/masks/scales/core and geometry state. Those actual native bindings are not yet
qualified by the fake-native tests.

The focused **15-case** panel passes in **0.11 s** under Python **3.12.14**.
It covers selected-versus-last-tried values, unknown trial, wrong-stage trial,
invalid weights, detached evidence, mutations during capture and exceptions.
Before the reader existed, collection refused with ModuleNotFoundError; the
record distinguishes that collection failure from failing behavioral cases.
The exact completed command is:

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" -m pytest -q -p no:cacheprovider "$ALDER_RUNNERS/A1192_test_selected_xyz_receipt.py" --junitxml="$ALDER_ARTIFACTS/a01-base-shape-20261201-01/target-weight-boundary-01/reader-tests.xml"
```

`NASOLVE_ROOT` is the declared everyday checkout; `ALDER_ARTIFACTS` its ignored
`branch-artifacts/Alder` anchor and `ALDER_RUNNERS` that anchor's `runners/`.
The recorded command runs from the active Alder source with `PYTHONPATH=src`.
Methods A1191/A1194 validate the source audit and test/publication evidence.
`target-weight-boundary-01/audit.json` binds thirteen installed/project method
boundaries and the original owner/log/returned-state lineage through declared
anchors/checksums. No new native target evaluation occurs.

The two-file **6,747-byte** appendix is
`ScienceCheckouts/Hazel/2026-12-01_ft-core-sugar/selected-weight.html`, with
**9** checked links and all fourteen earlier files unchanged. The prototype,
tests and scientific evidence remain local in the ignored Alder artifact tree;
public runtime/test pins and schemas are unchanged, so the recorded full gate
still applies. No full suite, new refinement, model/map output or f″ parent.

**Next boundary:** bind the reader at actual native XYZ selection using the
existing source/lifecycle owners, then qualify the retained-core parameter
consumer. The smallest scientific comparison is a common start and witnessed
target/weight context for Cartesian versus preserved-base motion, with the same
allowed attachment/flank atoms and fixed B/Q/f′/f″. Current ordinary admission
requires 3N Cartesian parameters (240 for eighty atoms), not 192 coupled
parameters. Do not weaken that existing contract. Capture a genuine selected-
stage receipt on the next justified experiment, not an unchanged rerun solely
to recover the already printed weight. A01 remains partial and A02 gated.

### Native weighted target at identical coordinates — 1 December

**Purpose and pipeline role.** Before fitting intact bases and neighbouring DNA
against diffraction, verify that the installed native weighted scalar and
Cartesian gradients survive atom selection and the coupled-motion conversion.
This is one no-motion diagnostic at the retained coupled pose, not another
geometry search or a scientific candidate ranking.

**Method.** A1198–A1202 reuse source-qualified native initialization, both crystal-
phosphate owners, the parallelity kernel, exact indexed returned-manager replay,
and the installed W334 motion partition. The installed
`mmtbx.refinement.minimization.lbfgs.compute_target` consumes a real native
`fmodels` container with its target functor explicitly rebound to the witnessed
replay core. It is called on a minimal diagnostic context; the LBFGS constructor,
automatic weight selector and complete optimizer lifecycle are not invoked.
No replacement force or objective is installed.

The one full-precision pose, original 1,092 work/59 free assignments, AutoSol HL,
masks/scales/core, B/Q/f′/f″ and full geometry stay fixed. Direct summation is
explicitly selected, reusing A1171's derivative evidence. Work-only, geometry-
only and combined profiles use declared test coefficients `wx=2.75`,
`wx_scale=0.4`, `w=0.6`, with the absent component set to zero. These are not
automatically selected weights. Historical weight 5.0 remains linked to its
original stage and is not used here.

**Results.** All six scalar and packed-gradient comparisons agree exactly with
the independently read component calculation: three profiles with gradients for
all 859 atoms (2,577 entries), then the selected 80 (240 entries). The selected
gradient equals the corresponding entries of the all-atom gradient. Sixty
direction readbacks through the 192-parameter transform agree within
**4.13e-11**. This is packing/weighted assembly qualification, not sixty new
finite-difference derivative tests. The native normalized geometry is
**4827.390640968 / 11170 = 0.432174632**. Negative controls detect omitted
diffraction scaling and substitution of the raw geometry residual.

The owned Phenix **2.2.1-6174** diagnostic completes in **13.46 s**, with six
installed target calls, 21 counted target-functor calls inside the probe and
zero optimizations. Independent cold review uses retained arrays and makes no
native calls. Scattering coordinates/flags, Fcalc, fixed arrays, algorithm and
cache identity restore exactly; both crystal owners and parallelity callback
restore, and the process is verified stopped. Exact commands:

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" "$ALDER_RUNNERS/A1201_run_native_target_readback.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" "$ALDER_RUNNERS/A1202_review_native_target_readback.py"
```

The existing anchors above apply. The owner records the actual Phenix Python
argument vector, source/method pins, timeouts and process identity in
`native-target-readback-01/process.json`. Plan, complete compressed components/
gradients, original source references and cold review remain local. A1203/A1204
publish the **10,054-byte**, two-file `native-target.html` table with eight
checked links, preserving all sixteen earlier checkout files. No model/map copy.

**Limits of that no-motion check.** Actual native selected-stage capture, a complete
192-parameter optimizer and its restoration/exception behavior are still
unqualified. Reuse this completed assembly check before the next justified
common-start Cartesian/preserved-core comparison; do not transplant an old
weight or broaden the ordinary 3N guard. No runtime/test, schema, compatibility
or migration change, new fit or accepted f″ parent. The 1,167 pins remain at the
recorded full-tested revision; no full suite is repeated. A01 stays partial.

### Genuine selected-stage receipt with protected cores — 1 December

**Purpose.** Move beyond simulated selection objects and a no-motion target
test by returning one real installed Phenix XYZ-stage object. This is a new
attachment-only refinement from the retained coupled pose; it does not repeat
the old fixed-B run to recover its printed weight.

**Method.** A1207–A1211 reuse authenticated native preparation, both registered
crystal-phosphate owners, the parallelity kernel and the exact full-precision
coupled pose. Forty-eight internal sugar/backbone atoms receive ordinary
Cartesian XYZ parameters. Excluding every endpoint of the eight retained strand
joins holds those joins exactly. Hg, both base/C1′ cores and all other atoms are
fixed, as are B/Q/f′/f″. No rounded PDB seed is written. The installed native
weight generator and `xyz_reciprocal_space.run_all` constructor execute directly,
without a new selection hook, subclass or replacement force. Native XYZ weight
optimization remains enabled; forced optimization remains off. The diagnostic
explicitly uses direct summation, one process, macrocycle index 1 and a bound of
three XYZ iterations per weight trial; it does not execute a whole macrocycle.

Unlike the preceding frozen-core diagnostics, native masks and target cores
refresh during this genuine stage. The actual returned object's finalized
scorer, live weight fields, selected coordinates, indexed observations/Free-R/
AutoSol HL and selected target are captured together. The same installed
`compute_target` method is then read at that selected state. Reading its packed
gradient preserves the actual 48-site selection; the convenience
`d_target_d_site_cart()` helper would reset all site-gradient flags and is not
used for this selected-state readback.

| Measure | Starting coupled pose | Selected native state |
| --- | --- | --- |
| Rwork | 0.330517255 | 0.330206265 |
| Rfree | 0.340354584 | 0.340504279 |
| Hg B (Å²), Q | 72.95, 1.00 | 72.95, 1.00 — fixed |
| Hg f″ | 0 stored, unmeasured | 0 stored, unmeasured — fixed |
| Largest change from this start | — | 0.0658593 Å |
| Protected atoms | 811 | All fractional coordinates exact |

**Selected weight and score.** Native `wx=18.645318872493043`, `wx_scale=0.5`
and geometry coefficient `w=1` give effective weight **9.322659436246521**.
The native policy uses a single trial because the starting Rfree−Rwork gap is
**0.0098373 < 0.01**. No forced sweep or supplied weight is substituted. The
actual selected-state target is **−66.5879015059**; scalar and 144-entry gradient
agree exactly with separately evaluated contributions at that same state.
The live geometry normalization count is **11,170**. Last-evaluated weight stays
explicitly unobserved; it is not inferred from the selected value or log order.

**Validation and limits.** One complete reciprocal-space stage takes **22.80 s**
in Phenix **2.2.1-6174**, with **3 iterations / 5 function evaluations**.
All 1,092 work and 59 free assignments and HL remain exact. Eight joins retain
their original lengths within **5.27e-12 Å**; all eighteen sugar centres and
five named-atom phosphate signed volumes survive. Endpoint review verifies the
declared 0.25 Å new-movement and 1.5 Å original-movement limits; this does not
claim box constraints on native LBFGS intermediate trials. The original model,
scattering, refinement flags and callbacks restore, and the owned process stops.
Diagnostic native masks/core are new evidence, not claimed restored.

Cold review reconstructs the target scalar from captured state, coefficients and
normalization and checks the retained gradient pair and source/coordinate
protections without native calls. Raw component gradients were compared during
execution but are not separately retained for cold recalculation. This qualifies
the actual single-trial selection scope. Multiple-trial ambiguity and a complete
192-parameter retained-core optimizer remain unqualified. The small Rwork gain
with slightly worse Rfree is not scientific acceptance; Rwork remains above 0.30.

Completed commands, with the declared anchors above:

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" "$ALDER_RUNNERS/A1210_run_selected_native_stage.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" "$ALDER_RUNNERS/A1211_review_selected_native_stage.py"
```

The private `selected-native-stage-01/` evidence occupies about **3.8 MB**,
including compressed starting/selected states and geometry inventories. The
two-file **10,417-byte** `selected-stage.html` checkout has ten checked links and
preserves all eighteen earlier files. No output model/map, full macrocycle,
registry change, runtime/schema migration or scientific payload commit. Reuse
the unchanged 1,167 source/test pins and prior full gate. The next scope is the
complete retained-core optimizer contract before a matched diffraction
comparison. A01 stays partial; environmental B and A02 f″ remain gated.

### Exact selected-state replay and motion bounds — 1 December

The actual selected MLHL arrays/core replay exactly, but fresh native geometry
at that selected pose initially yields **11,169** restraints versus **11,170**
in the completed stage. Static chemistry and the raw geometry residual
**4877.503515432338** are identical. Four inactive nonbonded pairs leave the
neighbour list and three enter; their net count changes the normalized target
by **3.90958e-5** and the largest gradient component by **2.23420e-6**. This is
a cache/normalization reproducibility distinction, not a chemical improvement.

The completed native stage's starting and selected inventories are identical.
One geometry evaluation at its already saved starting pose, followed by exact
restoration of selected fractional coordinates before diffraction evaluation,
reproduces all **11,170** terms. Selected target **−66.58790150592624** and all
**144** gradients match exactly. No count, proxy, cutoff, coefficient or tolerance
is changed; no optimization is repeated. The native pair-proxy build-site hash
matches the recorded stage-start coordinates. This context belongs with the
selected-state capture before a paired optimizer comparison.

Methods A1216–A1229 retain three bounded readbacks. The first **18.98 s** attempt
stopped because live tuple-valued registered indices were compared directly with
JSON lists. Existing canonicalization corrects that reader; the **8.53 s** cold
comparison then records the real count difference. The **8.57 s** prepared-cache
readback recovers exact score/gradient with one installed target call. Source
callbacks and processes restore in all attempts. Cold reviews independently
check the saved inventories, normalization arithmetic, gradients and source
references without native calls. Commands for the successful recovery:

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" "$ALDER_RUNNERS/A1228_run_selected_state_replay.py"
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" "$ALDER_RUNNERS/A1229_review_exact_selected_replay.py"
```

The three immutable `selected-state-replay-01/02/03` directories preserve failed
and successful evidence. The two-file **8,195-byte** `selected-replay.html` table
has seven checked links and twenty preceding report files remain exact. Runtime/
schemas and 1,167 full-tested pins are unchanged. No new fit, model or maps.

The selected pose also maps to flexible components **0.84380675 / 0.85743090 Å**
outside the old ±0.82272413 Å parameter box, although its original physical
displacement is only 1.0724 Å, below the 1.5 Å cap. The next parameterization
must explicitly anchor at this selected pose and retain the physical cap; neither
clipping the pose nor silently widening the older box is authorized by replay.
The complete retained-core optimizer and paired scientific comparison remain
next. A01 is partial and A02 quantitative f″ remains gated.

### Selected-pose motion and restoring native evaluation — 1 December

Methods A1238–A1243 anchor the existing W334 partition at the genuinely selected
pose: two intact base/C1′ cores and sixty flexible atoms give 192 variables.
All 779 other atoms remain fixed. The old conservative component box is not
reused. An explicit original-frame 1.5 Å bound remains; the 3 Å envelope around
the new reference follows the triangle inequality and only permits coordinate
construction before that stricter check. A negative control passes this local
envelope but is refused by the original-frame bound before a native target call.

The private evaluator uses the already witnessed effective weight **9.322659**
and direct MLHL arrays/core. Each query and restoration calls installed native
`reset_internals`, prepares geometry at the recorded native stage start, then
returns to the selected or proposed coordinates. It edits no proxy, count,
cutoff, weight or chemical target. The selected score **−66.58790150592624**
and the original 144-entry gradient subset match exactly. The complete native
240-entry force maps to 192 mixed parameters; independent cold torque,
translation and flexible-force arithmetic agrees within **2.04e-19**.

Three real target calls test the reference, one 0.0001 Å internal sugar move
and the reference again. Two additional attempts inject RuntimeError and
KeyboardInterrupt after coordinate/Fcalc mutation. All five restore exact
scattering, gradient flags, likelihood-core identity and the full 11,170-term
geometry inventory. Four bad-domain/budget controls refuse before evaluation.
The owned Phenix **2.2.1-6174** process completes in **20.01 s**; twenty cold
checks use no native calls. The existing source guard, registered-image owners
and process lifecycle remain unchanged. Commands:

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" "$ALDER_RUNNERS/A1242_run_selected_motion_adapter.py"
python3 "$ALDER_RUNNERS/A1243_review_selected_motion_adapter.py"
```

This is not an optimizer, scientific improvement or ordinary 192-parameter
admission. The submitted Cartesian pose undergoes native fractional storage;
a separately verified representation witness and actual-native-site cap check
are required before binding Willow W344's exact returned-point contract. Use
one source-consistent package for its strict motion types. Join equalities and
signed volumes qualify a returned candidate; they may vary in exploratory calls.
The complete optimizer and matched diffraction comparison remain open.
Local evidence is `a01-base-shape-20261201-01/selected-motion-adapter-01/`;
`selected-motion.html` adds a compact table without copying models or maps.
Runtime/test pins remain identical to the recorded full-tested `cee8eb42`.

Separately, A1234–A1237 checked Cedar `b6bcfdf29d855c124e79f021dfd43954f3198cef`
against Alder `b4f2c13b2755d9e7c63720ffefcfc1e32c556d18` in a detached copy.
Three text overlaps were resolved additively. The shared ordinary registered-
source forwarding test and its construction/request mutation refusals passed:
**3 passed, 0 skipped, 11.69 s**, Python 3.11.15 / Gemmi 0.7.5 in Phenix 2.2.1-6174.
This uses synthetic external-tool fixtures, not a native refinement. The first
host attempt skipped all three for missing Gemmi and is not passing evidence.
Exact command, XML, patch and closure are in `a01-cedar-integration-20261201-01/`.
Candidate tree `f188c719ddaac5687a3b960d0138e32a817741e6` is not an integration
approval. No branch ref or `run_context.py` changed; the temporary checkout was
audited and retired. No full suite or scientific inputs were used.


### Native coordinate representation witness — 1 December

A1248–A1258 separately bind the requested Cartesian proposal, assigned fractional
sites and actual read-back Cartesian sites. Native frame identity comes from the
selected geometry inventory. The first 24.61 s attempt mistakenly used the
reflection cell and refused before target evaluation: gamma is
120.00000000000001° there versus native 119.99999999999999°. This is the previously
recorded representation distinction; the correction changes no tolerance or cell.
Its stopped process and restored callbacks remain recorded.

The corrected 12.61 s Phenix 2.2.1-6174 diagnostic makes three native target calls
with a combined 0.01° core rotation and 0.0001 Å sugar probe. Exact native storage,
held sites and the actual-site 1.5 Å cap pass. Maximum submitted/native coordinate
difference is **1.7763568394002505e-15 Å**, reported separately rather than hidden
by relabelling points. Changed frame, stored-site and native-cap controls refuse;
exception/interruption recovery and the repeated selected score/gradient remain
exact. Twenty-nine cold checks reconstruct the retained poses, hashes and cap.
No optimizer or scientific model is accepted.

Local evidence `native-pose-witness-01/02/` includes the refused attempt, complete
source pins and `consumer-manifest.json`. Methods A1257 (owned native execution)
and A1258 (cold review) use the same commands/interpreters as A1242/A1243 above.
The remaining gate is conversion-aware nonzero-pose gradient delivery, explicit
post-call native index order and binding the post-target pose to its witness.
Willow's consumer audit retains these as pending; its separate atom count and
radius are not qualified by this FT_Hg test. Product runtime and schemas remain
unchanged, and the existing full-tested revision is reused.


### Sampled nonzero-pose native gradient delivery — 1 December

A1262–A1266 extend the witness at the same small combined base-rotation/sugar
pose. Every target call reads the actual site-gradient selection after native
execution and requires the ordered 80 indices; its 240 Cartesian gradient values
remain distinct from the baseline 48/144 comparison. Post-target fractional and
Cartesian coordinates must match the same pre-target witness exactly.

Six directions cover each core's rotation/translation and two flexible regions.
Their Cartesian maximum atom speeds normalize a ±0.0001 Å central comparison;
rotation parameters retain degree units. All six derivatives pass the fixed
**1e-8** absolute limit, maximum **3.79413681028673e-9**. Fourteen target calls
complete in **27.32 s** in Phenix **2.2.1-6174**, with no optimizer. Geometry keeps
11,170 terms, actual native sites remain within 1.5 Å, every attempt restores,
and both the repeated score/gradient and the earlier rotated-pose result agree
exactly. Fifty-six cold checks reconstruct the finite differences, index/pose
binding, source pins and replay without further native calls.

Commands use the existing interpreter/environment and process owner:

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src "$NASOLVE_ROOT/.venv/bin/python" "$ALDER_RUNNERS/A1265_run_native_gradient_witness.py"
python3 "$ALDER_RUNNERS/A1266_review_native_gradient_witness.py"
```

Evidence is `a01-base-shape-20261201-01/native-gradient-witness-01/`, with an
anchored/checksummed consumer manifest. `native-gradient.html` adds a compact
six-row response table; earlier constellation figures are unchanged. This
qualifies sampled delivery at one pose, not all parameters, future poses,
iterative native admission or convergence. The shared consumer/source-package
boundary and bounded motion remain next. Public runtime/schema and 1,167
previously full-tested pins stay unchanged; no model, maps or f″ result is adopted.

### First bounded coupled native step — 1 December

**Purpose and behavior.** The qualified selected-state adapter now makes one
fixed-direction native line search through Willow's W347 private package. The
80 moving atoms comprise two intact base/C1′ cores plus sixty flexible atoms;
Hg and all scattering parameters stay fixed. Ordinary package identities and
public 3N admission are unchanged. This diagnostic does not select a structure.

**Methods.** A1271 projects a physical-metric descent direction onto the eight
linearized join constraints. A1273/A1274 bind the request, actual native sites,
force order, fixed weight/cache and restoration. A1279–A1281 test an initial
0.01 Å step with up to eight halvings, retaining the last valid state. Actual
native coordinates must meet eight join residuals ≤1e-8 Å, 23 orientation signs,
both rigid cores, 779 held atoms, the original 1.5 Å cap and 1.499 Å reserve.
The package is W347 (manifest `0fd93f304acf953accb72690884caa2593916f1b4f4d52e279ee8bdbfc0297e6`);
Rowan reviewed all ten pins in `preexecution-review-v2.json` before execution.
The v2 reader correction permits historical references without an optional size
field while always verifying their declared SHA. No basename lookup is used.

**Result.** Eight line-search target calls (baseline plus seven proposals),
separate from two scalar replay checks, finish in **15.90 s** in Phenix
**2.2.1-6174**. All proposals lower the score, but six fail the join gate.
The retained step is **0.00015625 Å**, target change **−4.06817787e-5**,
maximum join error **6.323154e-9 Å**. Rwork changes **0.3302062646 →
0.3302057760**, Rfree **0.3405042789 → 0.3405024110**, using frozen scales,
likelihood and scattering terms. Hg···O4 changes **2.09323162 → 2.09319757 Å**;
N3–Hg–N3 changes **155.586964 → 155.586618°**. This tiny motion does not resolve
the chemistry. All state restores, the process group stops, and no model/maps
are exported or adopted. f″=0 remains unmeasured.

**Validation and reproducibility.** A1275 gives **11 passed in 0.42 s** on
saved-data consumer/failure controls, not a full suite. A1283 independently
checks 111 conditions without native calls, including the archived baseline
record by exact values and canonical SHA
`53f6b25daba4b32bf4f9a04aeaa7dc86c85349a524488ed5a2159cb2ebfbe2f9`.
A1282's exact cross-runtime NumPy join arithmetic comparison refused at baseline;
its preserved successor allows only 1e-13 Å arithmetic discrepancy and separately
requires identical decisions at the original 1e-8 Å scientific gate. Neither
the native gate nor its tolerance changes. Commands, from the everyday checkout:

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider branch-artifacts/Alder/runners/A1275_test_native_step_contract.py
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python branch-artifacts/Alder/runners/A1281_run_coupled_native_step.py
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python branch-artifacts/Alder/runners/A1283_review_coupled_native_step.py
```

The numbered native output is immutable: these are recorded commands, not a
request to rerun it. Evidence lives in
`branch-artifacts/Alder/a01-base-shape-20261201-01/native-coupled-step-01/`.
`coupled-step.html` and its JSON table add **17,418 bytes**, preserving all 26
older checkout files. Private generated evidence remains excluded from Git.
All 1,167 public runtime/test pins still match `cee8eb42`; reuse its full suite
and Phenix supplement. No schema, public interface, compatibility or migration
change. These local diagnostic runners retain explicit development paths and
are not advertised as portable campaign artifacts.

**Limitation and next experiment.** The tangent direction preserves joins only
to first order. Finite second-order drift forces negligible motion despite a
favorable score. Qualify a finite join-preserving construction from retained
coordinates, with pure derivative/negative controls and peer review before
another native comparison. Keep the original tolerance and source chemistry;
no repeated tiny-step optimization, model selection or A02 admission follows.

### Finite polymer-join retraction and native compatibility — 1 December

**Purpose and prior work.** The preceding tangent step was limited by finite
join drift. A463's older rigid-residue/Hg nearest-seed SLSQP closure and A1146's
current equality-constrained geometry solve do not provide a reusable
analytic finite retraction. Their different states/consumers were inspected;
neither experiment was rerun. W344/W345 explicitly exclude equality retraction.

**Construction.** A1288 normalizes each of eight disjoint O3′–P vectors to its
selected-reference length. Four joins preserve a moving midpoint; four keep
one external endpoint fixed. Reference-unit-vector subtraction makes zero
exactly the selected coordinates; selected lengths must independently satisfy
the original 1e-8 Å gate. The analytic Cartesian pullback uses the transverse
projector and midpoint derivative. Overlap, collapse, invalid values and changed
held endpoints refuse. This is explicit current topology, not an inference of
arbitrary polymer chemistry. It preserves lengths, not all adjacent angles.

A1291 composes this correction with the unchanged W347 private package. Its
explicit Domain subclass retains the original concrete type checks and bounded
restoration, then checks corrected coordinates against the original cap/reserve.
The raw pose must also remain inside the old reserve: a conservative restriction,
not a claim that every feasible corrected pose is admitted. Native coordinates
are separately witnessed after storage and target evaluation. Eight radial
coordinates become redundant; the tangent dimension is 184, not an invertible
192-dimensional Cartesian metric. Public 3N runtime is unchanged.

**Validation.** A1289 gives **26 passed in 0.36 s**, covering saved finite poses,
all 36 mobile endpoint columns at two poses, eight random adjoints and eight
refusal cases. The composition tests initially refused host collection without
cctbx; the Phenix run then correctly refused two test-generated NumPy scalar
parameter tuples. A1294 converts only those test inputs to built-in floats,
retaining W347's strict numeric types. A1295 records **14 passed in 1.03 s**
under Phenix imports, including all 192 composed derivative columns at two
poses, exact zero, reserve/restoration and invalid input tests. No native score
is called by those test panels.

A1298–A1300 perform the reviewed native comparison in **Phenix 2.2.1-6174**:
**10 target calls plus 2 separate scalar replay checks**, owned process **17.78 s**.
The selected baseline matches the previous target and all 240 Cartesian forces
exactly; the 192-parameter gradient changes as required and matches an independent
join projection with zero discrepancy. One finite corrected proposal and four
central derivatives follow. All four pass the unchanged 1e-8 bound, maximum
**6.910e-9**. A deliberately out-of-cap 10 Å request refuses before native
mutation, receipts or evaluation counters change. Every scored pose keeps
all eight joins, 23 signs, both cores, held atoms and original bounds; exact
scattering/cache restoration and process closure pass.

**Science readback.** Actual movement is **0.01000 Å**, maximum original join
residual **5.269e-12 Å**, frozen weighted target change **−0.002011**.
Rwork **0.3302 → 0.3302**, Rfree **0.3405 → 0.3404** at four significant figures.
Hg···O4 B:4 slightly shortens **2.093 → 2.091 Å**; Hg–N3 A:12 changes
**2.120 → 2.118 Å**. N3–Hg–N3 rounds to **155.6°** before and after. These
are frozen-scattering/likelihood comparisons, not a macrocycle or chemical
acceptance. No model, maps, f″ parent or ordinary continuation is adopted.

A1302 cold review passes **99 checks** with no native calls, including the
baseline Cartesian record digest and independently recomputed derivative/gate
values. A1301 had a Path-joining typo and refused before reading references;
only that reviewer was corrected. Evidence and full precision are under
`a01-base-shape-20261201-01/finite-join-retraction-01/` and
`finite-join-native-01/`, with anchored checksums in the consumer manifest.
Recorded commands (do not rerun immutable outputs):

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider branch-artifacts/Alder/runners/A1289_test_join_retraction.py
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python branch-artifacts/Alder/runners/A1295_run_retracted_motion_tests.py
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python branch-artifacts/Alder/runners/A1300_run_retracted_native.py
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python branch-artifacts/Alder/runners/A1302_review_retracted_native.py
```

`finite-joins.html` and its JSON add **22,557 bytes**, preserving 28 earlier
report files after Simon's explicit four-significant-figure update to
`coupled-step.html`. Raw numerical evidence remains unchanged. Local links were
checked; attempted browser visual inspection was blocked for the local file URL,
so no automated visual-verification claim is made. The report contains tables
using the existing style, with no new image/model/map copies.

**Compatibility and next scope.** All 1,167 runtime/test pins remain identical to
full-tested `cee8eb42`; reuse its full gate and Phenix supplement. No public
schema, dependency, interface or migration change. Generated scientific data
and private diagnostic methods stay out of Git; their explicit development
paths are not presented as portable campaign references. Next qualify bounded
iterative retracted motion, its rank-deficient tangent metric, and recovery of
the last valid state; then compare Cartesian versus retained-core refinement
from the same source. Do not repeat derivative panels or infer improved Hg
chemistry merely from decreasing aggregate score.

### Bounded retracted refinement assay and contact context — 1 December

**Purpose.** Move intact source bases and their flexible surroundings through
one witnessed native target, with finite strand closure and bounded numerical
steps. This is a private comparison tool, not a public refinement mode or a
scientifically accepted FT_Hg solution.

**Rank-aware direction.** A1308 obtains the physical-metric descent from the
Cartesian Jacobian's SVD. The declared topology has 184 tangent directions and
eight radial nulls; unexpected rank or gradient outside that tangent space
refuses. A zero resolved force does not claim convergence. Eight controls pass
in 0.14 s, including a singular direct-inverse counterexample, coordinate-unit
invariance and invalid-input refusals. A1310 checks two saved native poses:
rank 184, nonzero condition 49.46, independent Cartesian projection agreement
within 6.614e-17 Å. No new native calls are used for these checks.

**Iteration and peer review.** W345 provides fixed-direction recovery evidence,
not an inherited optimizer. The separate A1317 loop recomputes direction at each
accepted pose, evaluates bounded Armijo trials and independently checks requested
and actual-native finite displacement. Chemistry gates must pass even if the
score improves. Linden found an initial-call budget bypass for reused evaluators;
the successor requires a fresh zero-call objective before any target. Sixteen
controls pass in 0.15 s, including late error/interruption, finite geometry and
step refusal, reused budget refusal, and preservation of the primary error if
writing its failure checkpoint also fails. The first plan remains unexecuted.

The reviewed successor `retracted-iteration-02` uses at most ten accepted steps,
36 gradient-target calls, eight candidates per step, 0.02 Å tangent proposals,
0.025 Å actual steps and a 180 s owned timeout. Original 1.5 Å cap, 1.499 Å
reserve, 1e-8 Å joins, 3e-12 Å rigid-core check, 23 signs, held atoms, source
chemistry and witnessed weight remain. A1320–A1322 execute **20 gradient-target
calls plus 2 separate scalar replay checks** in **Phenix 2.2.1-6174**, **30.75 s**.
Ten numerical steps are accepted, then the declared step limit stops the assay.
No convergence, model selection or extra anomalous/ADP/occupancy fit is claimed.
All calls restore the native state and the process group is verified stopped.

**Results.** Total movement is **0.05081 Å**; weighted target change **−0.009468**.
Frozen Rwork/Rfree change **0.3302/0.3405 → 0.3299/0.3397**. Geometry normalization
remains 11,170 terms. A1323 cold review independently binds all accepted receipts,
actual step/slope decisions, final state, joins, signs, cores, bounds and source
pins: **216 checks**, no further native calls.

The current native geometry source is the declared
`selected-native-stage-01/probe/geometry-inventories.json.gz` (SHA
`503a9833ce44c901ebf1fbe4e39db63c0fab825815a48b794d1bf1a3bb756e1c`). Its selected
simple nonbonded pair [504,858] has `vdw_distance=2.016 Å`; intended Hg–N3 bonds
[235,858] and [502,858] have 2.100 Å targets, weight 2500 and origin 4. A1327 binds
those exact terms to the accepted sequence. Hg–N3 A:12 improves **2.120 → 2.100 Å**;
B:4 improves **2.113 → 2.108 Å**. Hg···O4 shortens **2.093 → 2.071 Å** but remains
above its repulsion threshold throughout, ending **0.05509 Å** above it. The
threshold is not an ideal coordination length. Neither shortening nor the small
angle changes proves a new clash, coordination failure or alternative donor state.
The provisional report's stronger “worsening contact” wording is explicitly
corrected; original figure/report source and all numerical evidence remain.
No new O4 restraint or straightness acceptance rule follows.

**Commands and evidence.** From the everyday checkout, recorded executions were:

```bash
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider branch-artifacts/Alder/runners/A1309_test_tangent_metric.py
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python -m pytest -q -p no:cacheprovider branch-artifacts/Alder/runners/A1318_test_bounded_retracted_iteration.py
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python branch-artifacts/Alder/runners/A1322_run_retracted_iteration.py
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python branch-artifacts/Alder/runners/A1323_review_retracted_iteration.py
env PYTHONDONTWRITEBYTECODE=1 .venv/bin/python branch-artifacts/Alder/runners/A1327_audit_iteration_contacts.py
```

Do not rerun immutable native outputs. `tangent-metric-01/review.json`,
`retracted-iteration-02/consumer-manifest.json` and `contact-context.json` retain
explicit anchors/checksums. The contact audit SHA is
`371cdd8fcb226232e42a841d3da33211efb6e32f50686153a5e7e8f09c3a43e4`.
The current six-file `iteration.html` checkout is **319,404 bytes**, with six
checked links and an inspected PNG/editable SVG in the established constellation
style. A1328 records the coordinate frame, sources and plotting method; no new
maps or exaggerated displacement. Host plotting first lacked matplotlib; the
installed Phenix Python rendered it without new target calls. Report metrics use
four significant figures; raw JSON remains full precision. Thirty earlier files
are preserved, with the explicit current-report interpretation correction tracked
by `checkout-publication-v2.json`.

**Limits and next gate.** Only the last successfully committed atomic checkpoint
is assured. A1317 preserves the primary helper error if failure-checkpoint writing
fails, but A1320's outer `finally` writes can still mask it; no end-to-end durable
crash recovery is qualified. The inherited A1321 initialization docstring says
“no-motion”; the actual bounded moving scope is the explicit reviewed plan above.
No runtime/schema/default, dependency or migration change; all 1,167 runtime/test
pins remain at full-tested `cee8eb42`. Generated runs/models and private diagnostics
stay out of Git. Next is the planned matched Cartesian/intact-core comparison
and separate outer failure-finalization qualification, not an automatic extension
or a new O4 restraint. A01 remains partial; A02 quantitative f″ remains gated.

### Delivery qualification and reproducibility

The coordinated unfiltered gate passes on `cee8eb42`: **15200 passed, 215 skipped, 351 subtests passed in 4294.88s (1:11:34)**.
The joined candidate has parents `dd5e8aed` (ordinary mixed dispatch) and
`7057a6ef` (Cedar compatibility). Cedar's prepublication recovery lives with the
checkpoint publisher, preserving the exact `run_context.py` fingerprint required
by frozen metal workers. Historical data and native payloads are not rewritten.
Named Alder was pushed at `845583ab`, incorporating released-main `c438d8a0`
ancestry without changing the qualified runtime/test files.

A focused Phenix supplement passes the 213 native-library cases skipped by the host: **213 passed / 52 subtests, 210.32 s** on the same frozen source. Two unchanged historical opt-in modules remain skipped (counted-owner and pinned live-nonbonded controls). This supplement uses Phenix 2.2.1-6174 / NARestraints 1.1.4 and performs no scientific dataset fit. The full host result and native supplement are separate scopes,
not a claim that every native opt-in control has been rerun.

The source receiver panel passes 261 tests / 14 subtests (207.65 s); its workflow
profile passes 2,529 / 45 (1,333.48 s) on `2178ce2b`. Dispatch adds 135 affected
host tests / 65 subtests (55.66 s), 113 native cases (105.96 s), and a final
33-case process-closure panel (2.60 s). New positives fail on the earlier source;
three additional cases fail before the unresolved-owner guard.

The installed dispatcher panel passes **68 tests in 78.63 s** on `dd5e8aed`.
The original package read qualifies 305 transported files and retires 79.17 MB
of scratch. The joined installed reader passes after source/transport relocation: 305 unchanged files, 468 installed objects, 26.64 s for the positive cold read. The 58.26 MB disposable package/transport tree is retired. Original source/build paths are unavailable or denied;
the real model/maps and ordinary Coot profile reopen. Changed maps, changed
phases and a generic continuation refuse. No optimizer runs during relocation.

Native execution and cold replay use Phenix **2.2.1-6174**, Python 3.11.15,
Gemmi 0.7.5 and the original **NARestraints 1.1.3**. The unfiltered host suite
uses Python 3.12.14 / NARestraints 1.1.4. Native-library evidence is recorded
separately from host environment skips. The installed merged package contains
468 source/data objects; no source-tree import fallback is allowed.

Methods A972–A1003 and `branch-artifacts/Alder/a01-numbered-mixed-20261130-01/`
retain exact commands, hashes, output/process identities and failed harnesses.
A984 supplied a file SHA instead of the internal registry checksum; A985 fixed
only that caller. A991 completed the cold registry read but passed a node ID
where a node record was required; A992/A993 corrected only the harness and reused
its existing installed package. Both failures are preserved without repeating a
fit. The execution capsule is **6,037 bytes**, referring to 13 proof/output files.

The local science checkout is
`ScienceCheckouts/Hazel/2026-11-30_ft-numbered-mixed/`: three matched editable
constellation/map figures and compact measurements. Earlier report versions are
preserved, all six figure files remain exact, and the geometry update checks 25
links. Generated observations, coordinates, maps and native captures are excluded
from Git. No scientific source or numbered run is pruned.

## Held metal construction in the ordinary registry

`nasolve.metal_checkpoint.publish_metal_checkpoint` saves a metal model together
with the evidence needed to refine it later. Previously, generic manual import
kept the model but inherited only the DNA restraints and absent parent phases;
the metal recipe, discovery and native receipt were not attached. The new
explicit input keeps all those roles together without selecting the model or
describing it as refined.

The API takes `run`, `hypothesis`, `native_receipt`, `selectors` and `label`.
The hypothesis directory supplies its exact checked ordinary parent and the
schema-2 source-backed discovery declaration. The caller supplies the complete
native preparation receipt and explicit original data/Free-R/HL selectors.
No input is discovered by basename. `inspect_metal_checkpoint(run, checkpoint)`
reopens the saved evidence without selecting or executing it. This is an opt-in
Python interface; no CLI or campaign default changes.

Publication reuses the existing hypothesis replay, external AutoSol source
review, indexed diffraction reader, native-capture reader, phosphate validator
and guarded registry writer. The native check binds the model and ordered
inherited dictionaries/PHIL plus metal recipe to the completed preparation
capture. It does not qualify the final ordinary PHIL adaptation or image forces.
The original Free-R assignments and HL quartet are joined numerically. Raw
AutoSol occupancy remains discovery evidence, never quantitative Q. Scientific
files are rechecked after native review and before registry publication.

Each new `metal-NNN` node has kind `metal-construction`, status `REVIEW`,
`usable=False`, absent ordinary phases and a reference to
`AutoRefine/Checkpoints/metal-NNN/input.json`. That record freezes the exact
ordinary parent payload, hypothesis/native references, selectors, experimental
review and preparation evidence. It records `execution_ready=False`,
`refinement=NOT_RUN` and `scientific_acceptance=NOT_ASSESSED`. The existing model,
reflections and native capture are referenced, not duplicated. This is a retained
geometry input; it is not a new record for every future occupancy trial.

Explicit publication advances the checkpoint registry to **schema 6**; input
records use schema 1 and policy `source-backed-metal-checkpoint-v1`. Readers for
schemas 1–5 refuse the new registry rather than ignoring its meaning. Historical
registries and workers are unchanged. New readers preserve existing preparation
alternatives and ordinary AutoSol site-reference validation. No automatic
migration or historical rewrite occurs. Schema-6 source-backed reads require the
**Phenix Python environment**, as does existing schema-2 discovery replay; a
missing library produces an explicit error. Cold review runs no Phenix job.

The ordinary parent remains current and byte-identical. Selection, manual
descendants and a rehashed attempt to make the held node current refuse.
Competing registry changes preserve the newer writer and a failed numbered
bundle. Frozen parent/input evidence survives unrelated later report updates or
bookmarks; it does not pin the mutable whole registry as scientific ancestry.
Relocation uses declared run/dataset/repository anchors and checksums.

**Validation:** 162 focused source cases and 18 subtests pass; 29 installed cases
pass after build-source removal. The source panel is `tests/test_metal_checkpoint.py
tests/test_checkpoints.py tests/test_cif_postmr_publication.py
tests/test_registered_postmr_publication.py tests/test_autosol_selected_reference.py
tests/test_refinement_external_autosol.py`, run with `pytest -q -p no:cacheprovider`
and `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src`. The exact Phenix Python bootstrap,
dependency path, commands, source hashes, failures and logs are retained in
`branch-artifacts/Alder/a01-metal-input-20261128-01/`. Two positive cases fail
before the new API; a separate late-phase-change regression fails before its
final source recheck. No full suite. The four changed runtime objects are
`metal_checkpoint.py`, `checkpoints.py`, `cif_postmr_publication.py` and
`autosol_reference.py`; all other installed objects and historical workers remain
exact. New tests are in `test_metal_checkpoint.py`; the existing selected-AutoSol
test also exercises schema-6 preservation.

The genuine isolated FT publication retains 859 atoms, six restraints, 1,151
matched F/HL rows and 59 original Free-R flags. Its input record is **8,980 bytes**,
with no copied model, reflections or native capture. The ordinary parent's
payload and current selection remain exact. Publication/readback/refusal checks
take 78.84 s; saved-state review takes 15.19 s. The installed relocated read takes
**15.89 s**, loading 226 NASolve modules from the 450-object package, with all
166 transported files unchanged and original code/science paths denied. This is
cold verification using **Phenix 2.2.1-6174**, Python 3.11.15, Gemmi 0.7.5 and
NARestraints 1.1.3; no native optimization or new crystallographic result.

Methods A952–A955 retain the real-source and installed checks. Two local harness
failures are preserved: the initial native import needed system-memory discovery
before subprocess denial, and the publication inventory initially omitted the
existing registry owner's empty lock file. The saved successful publication was
reopened rather than repeated. The original 146 science files stay unchanged;
55.03 MB of package/transport scratch was removed, separately from the first
failed import's accounted scratch. After qualification, A956 publishes the same
held input on the genuine run in **44.95 s**: 145 of 146 existing files remain
exact; only the mutable checkpoint registry changes, with one 8,980-byte input
and the existing owner's empty lock added. The original parent remains current.
Generated science and test captures are local and excluded from Git.

The final adapted input capture below is consumed by the qualified numbered
route above. Its preparation-only receipt remains distinct from the execution
evidence and cannot authorize a different worker or continuation. Keep the
859-atom XYZ/42 DNA group-B scope explicit, Hg B and all Q/f′/f″ protected, and
external phases labelled as experimental rather than ordinary AutoSol approval.
A01 scientific acceptance and A02 quantitation remain separate.

## Final native inputs for the declared metal construction

`nasolve.metal_native_input.review_metal_native_input(run, checkpoint=...,
native_receipt=..., supplementary_phils=[...])` is a read-only metal-specific
join. Supply an exact held checkpoint, the completed final native capture and
every additional PHIL in order. The current policy requires its checked parent
to be byte-identical to the recorded Coot construction. A changed prepared parent
needs a separately qualified policy; no filename search or implicit ancestor is
used. The result is schema 1, policy `source-backed-metal-native-input-v1`.

Three roles stay distinct: the ordinary parent and construction record, the
verified hypothesis that adds Hg without changing any parent atom, and the native
capture of that constructed model. The existing generic backbone reader expects
registration on the Coot model itself and a candidate with the same inventory.
The genuine FT registration instead names an earlier source, and its metal
hypothesis adds one atom. Both generic refusals are retained and remain correct;
this change does not weaken those owners or rewrite registration checksums.

The new reader reopens the held checkpoint/hypothesis, checks all five original
registered-source references and transfers their named atoms into the constructed
model. It independently checks the complete local/open-end inventory, unchanged
DNA connectivity, registered partner coverage and terminal intent. Only then does
it compare the constructed model with its own native capture to qualify native
inputs and reference terms. This same-model stage is explicitly **not** proof of
generic Coot descent, an accepted Hg parent or a refined return. The input order
must match the existing ordinary namespace adapter plus exactly the supplied
supplements. Supplement matching does not itself authorize a scientific policy.

The receipt names the parent, hypothesis, model, native capture, registered
sources, frame transfers and supplements separately. `execution_ready`,
`ordinary_refinement_admission`, `generic_coot_descent` and `image_forces_applied`
remain false; refinement is `NOT_RUN` and science is `NOT_ASSESSED`. The reader
runs no native process and writes no registry or artifact. Existing schemas,
shared backbone owners, workers and command defaults remain unchanged.

For genuine FT, the ordinary terminal-phosphate harvester supplies six D:1
P-centred angles at sigma 1°. One **Phenix 2.2.1-6174** input interpretation then
completes in **1.559 s**, with the final 76-byte NCS policy and exact inherited
restraints/metal recipe/terminal supplement. A 300 s owned outer process bounds
the harvester and review; native capture has its own 120 s budget. The two
2.1 Å / sigma 0.02 Hg–N3 terms and the unchanged terminal angle at A:12 N3 are
present. The capture is reused for subsequent reviews; there is no second native
interpretation after the source/inventory refusals.

The typed cold review completes in **17.99 s**, preserving all 148 source files.
It accounts for 38 local DNA links, both B:1/C:8 registered partners and D:1
terminal intent, with native reference terms for each crystal connection. These
are input/reference checks; applied image forces remain unqualified on a new
ordinary mixed child. The Hg model's XYZ/B/Q and all R/f″ values are unchanged.
Methods A957–A962 and `branch-artifacts/Alder/a01-metal-execution-inputs-20261128-01/`
retain exact commands, capture, two generic-reader refusals, source pins and tests.

**Validation:** 75 focused cases pass in 13.35 s with `PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=src` and `pytest -q -p no:cacheprovider`, selecting
`tests/test_metal_native_input.py tests/test_metal_checkpoint.py
tests/test_prepared_crystal_backbone.py tests/test_refinement_prepared_backbone.py`.
Eight installed cases pass after build-source removal. One positive case fails
before the API exists. The first focused panel's two fixture errors assumed DNA
records used ATOM; the fixture uses HETATM. Those errors and the corrected final
panel are retained. Unit tests control native geometry at its existing owner
boundary; the genuine capture checks use no mocked scientific owner.

Installed relocated review passes in **17.23 s**, using 232 installed modules
with the original code/science paths denied. Four subsequent real-copy negative
cases reject an extra atom, a moved DNA atom, a substituted registered source and
the valid older preparation capture with its incompatible ordered input prefix.
All 187 transported files are restored and exact; **64.08 MB** of owned
package/transport scratch is removed. The 451-object package adds only
`metal_native_input.py`; all 450 previous objects, shared owners and historical
workers are unchanged. Exact bootstrap/commands and library versions are in
`validation.json` and `package/commands.json`; native libraries are Phenix
2.2.1-6174 / Python 3.11.15 / Gemmi 0.7.5 / NARestraints 1.1.3. No full suite,
additional native interpretation, optimization or f″ trial. Generated evidence
is retained locally and excluded from Git; no migration is required.

**Subsequent step, now implemented above:** bind this metal-specific proof and the held experiment to a versioned
numbered mixed consumer. Qualify both image-force constructions, zero-cycle
transfer and then one bounded reciprocal XYZ/DNA group-B cycle with exact written
state and process closure. Preserve the held input and its original selected
parent; do not fabricate a usable intermediate checkpoint. A01 remains partial
and A02 quantitative f″ remains gated.

## Mixed input binding for the held construction

`nasolve.metal_mixed_input.bind_metal_mixed_input(run, request_reference=...)`
now joins the verified construction to the existing mixed numerical owners. The
ordinary mixed-parent reader remains unchanged: a held metal input cannot become
a usable same-model parent by changing a flag. This separate opt-in interface
returns call-local inputs and a guard factory; it allocates no numbered round,
starts no native job and applies no forces.

The checksummed request has schema 1 and policy
`source-backed-metal-mixed-input-v1`. Fields are `checkpoint_id`, `held_input`,
`native_receipt`, ordered `supplementary_phils`, `scope`, `policy` (source plus
original data/phase bindings) and `runtime` (cell-roundoff and normalization-witness
options), together with the schema/policy fields. All file references use the
declared run/dataset/repository anchors and checksums. Selectors and external
phase identity come from the verified held input, not another caller override.
The child policy is a separate artifact; original models/restraints are not edited.

The reader reopens both input proofs, binds the constructed model's exact native
atom order to `ParameterScope`, and requires every declared added metal to be
mobile in XYZ and excluded from B groups. Existing scope/PHIL checks protect all
Q/f′/f″, explicit reciprocal XYZ/group-B, one process, original Free-R assignments
and merged MLHL observations. Original-source numerical owners generate the
diffraction reference; there is no new phase parser. Registered phosphate
inspections transfer directly from the declared original registration into the
constructed model and require complete partner coverage. Existing owners derive
the image-bond PHIL and eight reference terms per ordinary connection.

`BoundMetalInput.policy` is the composed policy; `receipt()` returns a detached
copy and `guard()` creates the existing source-bound mixed checks with a distinct
metal-input summary. Source proofs and call-local metadata are rechecked before
return and before callbacks. The generic ordinary-parent return observer does
not accept this guard. The numbered mixed executor still needs its own explicit
return/write/process contract. `ordinary_refinement_admission` and
`image_forces_applied` stay false; refinement is `NOT_RUN`. No fixed metal count,
chain, residue or FT-specific index is hardcoded in the binder; existing upstream
single-site discovery and unchanged-Coot-parent limits still apply.

The genuine FT request binds **859 XYZ atoms, 42 DNA B groups / 858 atoms** and
protected Hg B. It preserves all 148 science files and the selected `postmr`
parent, with 1,151 F/HL rows and 59 original Free-R test assignments. The cold bind
takes **39.75 s**. A local Sasaki table at 0.920085 Å supplies fixed Hg
f′ **−8.100144 e**; geometry f″ remains zero for the merged MLHL step. Calculated
f″ **8.678488 e** is a table value, not a refined anomalous measurement. The prior
DNA scope/policy supplies explicit parameter proposals, which the new binder
checks against this constructed model. The held input and all XYZ/B/Q remain exact.

**Validation:** one positive case fails before the API exists. The focused panel
passes **45 cases plus 34 subtests** in 33.37 s, selecting
`test_metal_mixed_input.py`, `test_refinement_mixed_parent.py` and
`test_refinement_external_autosol.py` with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src`
and `pytest -q -p no:cacheprovider`. Fourteen installed cases pass in 10.92 s.
An installed relocated genuine bind passes in **35.34 s**, loading 236 installed
modules with all 189 transported files exact and original source locations denied.
Subsequent changes to the child policy, request and original phases refuse before
callbacks. The 453-object package adds only `metal_mixed_input.py` above the
received release; all 452 previous objects and frozen workers remain exact.

Methods A966–A969 and local ignored
`branch-artifacts/Alder/a01-metal-mixed-binding-20261128-01/` retain source pins,
commands, tests, real binding, relocation and report receipts. Libraries are
Phenix 2.2.1-6174 / Python 3.11.15 / Gemmi 0.7.5 / NARestraints 1.1.3. These are
library/input checks, not Phenix refinement or a dry initialization. The explicit
request and policy use **261,249 bytes**, reference existing source files and are
retained as one geometry input. **64.75 MB** of owned package/transport scratch
was retired. Generated data and captures remain local and excluded from Git.
There is no registry migration or change to CLI/campaign defaults. No full suite.

**Next execution boundary:** freeze this typed binding in the numbered owner,
derive the versioned worker with both existing image-force owners active, and
qualify zero-cycle transfer before one bounded reciprocal XYZ/DNA group-B cycle.
Bind exact returned/written state, original diffraction assignments, maps and
known-stopped process evidence to that new child. Do not use generic prepared
ancestry, a V12 coordinate-only policy or a private fitted model as substitutes.
This input result does not reopen earlier source/phase/discovery questions;
A01 science stays partial and A02 quantitation gated.

## Current A01: source-backed Hg placement — 28 November

The existing materializer accepted manually declared positions but did not
derive them from retained discovery evidence. The new
`nasolve.metal.discovery.plan_autosol_site` returns an explicit schema-2
`metal-placement-plan`, consumed by the existing `build_hypothesis` and
`verify_hypothesis` owners. It reuses `review_external_autosol` for the seven
declared producer/input/output roles and `closest_atom_images` for bounded
crystal-image search. It does not launch AutoSol, choose a chemical geometry,
register a refinement checkpoint or select a result.

The caller supplies the existing `MetalContext` and `Recipe`, external AutoSol
declaration, one to eight distinct `anchor_nodes`, optional concrete `atoms`, and
one `site` declaring node/key/Q/B/charge/source note. Coordinates come from the
verified discovery image. Exactly one recipe metal and one discovered site must
agree in element; every resolved anchor must independently prefer the same
unambiguous full symmetry operator. The default per-anchor image budget is
100,000 and image-gap ambiguity tolerance is 0.01 Å. This is an image-choice
tolerance, not a chemical bond-length or angle acceptance criterion. An ambiguous
image, conflicting frame, extra discovered site, changed source or forged parent
inventory refuses. The raw discovery occupancy is never clamped into quantitative Q.

The genuine FT result is `Metal/hypothesis_001` under the retained ordinary
run (`a01-registered-publication-20261127-01/FT_Hg/AutoMR/run_001` under the
local Alder artifact anchor). Its Hg at **−12.512, 0.552, 8.228 Å** retains
the identity image: both A:12 DF N3 and B:4 DT N3 choose it independently.
Their distances are **2.76159 and 2.21990 Å**, with N3–Hg–N3 **163.899°**.
The next images are 19.164 and 23.388 Å away. These are measurements of the
starting model, not restraints or a scientific endpoint.

One 81-byte Hg record adds the 859th atom; removing it reproduces the entire
70,150-byte original model. All original XYZ/B/Q/order and all 130 preexisting
files remain exact. The new 70,231-byte model has SHA-256
`60304d8063c977573148aa52d5f1bc4aa2ff36491468cf7f77bc0f1a17287ac8`.
The manifest is **BUILT_REVIEW**, `native_ready=False`, and declares `m1`
unrestrained. Q=1, B=72.95 Å² and Hg(II) are explicit starting hypotheses;
raw AutoSol occupancy 1.6 remains discovery provenance. No refined R, B, Q,
f″ or map values follow. The ordinary parent remains unphased and selected as
before; the external phase binding retains its experimental scope separately.

The declared full-model compiler sources confirm known neutral DF/DT N3–H3,
and the compiler lists A:12/B:4 as unpaired (18 other detected pairs, 38 stacks).
This is not a new donor-state blocker. The investigator confirmed substitution
of both N3 hydrogens and the 19 November matched neutral/anion comparison is
already complete. [Prior intent, evidence and deferral](metal-development-handoff.md#new-readbacks-and-declared-donor-state)
remain authoritative: routine donor-state automation is deferred, not an A01
prerequisite. Do not repeat that comparison or silently transplant its private
aliases/targets into this fresh ordinary parent.

### Compatibility, validation and next boundary

Changed runtime files are `metal/discovery.py` and `metal/materialize.py`;
regression coverage is `tests/test_metal_discovery.py`. Manual placement schema 1,
outer hypothesis schema 1 and historical workers remain unchanged. Older readers
refuse placement schema 2. Its replay additionally needs native crystallographic
libraries and the declared AutoSol source closure. No migration or historical
artifact rewrite occurs. Rechecks before allocation and immediately before
manifest publication reject source changes; a failed write retains its numbered
failure bundle without publishing a completed manifest.

**83 focused source cases pass in 8.394 s; 28 installed cases pass in 2.325 s.**
Two positive cases fail against `37c158f6` for the absent discovery API. Two
later source-window/inventory cases also fail before their guards are added.
The initial two baseline fixture attempts failed too early (legacy report fields
were supplied references instead of strings); these are retained as harness
failures, not regression proof. The first 80-case panel had one public-error-type
failure, corrected before final validation. Exact commands and logs are retained.

Commands, run with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src`, are captured by
methods **A939**, **A941–A942** in `branch-artifacts/Alder/runners/`. Final source
selection is `tests/test_metal_discovery.py tests/test_metal_materialize.py
tests/test_refinement_external_autosol.py`, with `pytest -q -p no:cacheprovider`.
Installed selection is all 26 discovery cases plus two existing positive
materialization/lineage cases, with build source removed. The exact native Python
bootstrap and dependency path are retained in `focused-final-result.json` and
`package-final/commands.json`; only the declared native libraries provide cctbx.
The 449-object installed inventory differs from released Alder only in the two
runtime files above; all other objects and historical workers remain exact.

The genuine build/replay took **13.54 s**. Final installed relocation replay
took **0.55 s**, with 79 NASolve modules from the wheel, original paths denied,
the original transport removed and all 138 transported files unchanged. This is
cold verification, not native refinement: Phenix **2.2.1-6174**, Python 3.11.15,
Gemmi 0.7.5 and original NARestraints 1.1.3. No full suite or new native process.
Evidence is `a01-hg-placement-20261128-01/` under the local Alder artifact
anchor; methods A938–A944 retain the image review, genuine construction,
declared-source chemistry and reproducible figure. The 1,170,309-byte hypothesis
is a retained geometry node; 9,100 bytes hold the discovery plan. Reproducible
package scratch is removed and separately accounted for. Raw models, reflections,
test captures and checkouts remain local and are excluded from Git.

**Next after placement:** the following native check now delivers one explicit
existing Hg recipe on this exact parent. Implement/admit the numbered mixed XYZ/DNA group-B child with both
crystal links and retained AutoSol phase binding. A neutral baseline must be
labelled as such; a different donor state requires its separate explicit source
declaration. Willow's same-inventory descent cannot treat this 858→859 placement
as an ordinary refined return. Its next intake is an explicitly qualified Hg
parent and genuinely matched child; no proximity-derived metal edge is implied.
A01 remains partial and A02 gated.

Checkout: `ScienceCheckouts/Hazel/2026-11-28_ft-hg-placement/index.html`, under
the shared GitHub workspace. The two panels share one projection and preserve
the DNA constellation; source component graphs supply the light covalent lines.

### Retained Hg recipe reaches the fresh native manager

One additional bounded check reuses the original DF/DT PHIL pinned by the
19 November comparison plan, SHA-256
`87b16de358f76667d98e085f571ba69e8a65225f284ae8235f3c3820630ceb00`.
The strict existing PHIL importer maps all three exact selectors to logical Hg,
first-N3 and second-N3 nodes. Targets, widths and atom order are unchanged. The
later comparison's QF1/QT1 selectors are not copied. No donor-state derivation,
parameter grid or repeat refinement is needed.

`Metal/hypothesis_002` is a separate sibling on the same 858-atom ordinary
parent. Its 859-atom model is byte-identical to hypothesis 001, with the recipe
attached. It has no unrestrained metal nodes, but remains BUILT_REVIEW and
`native_ready=False`; the independent native receipt does not rewrite its status
or promote it into an ordinary checkpoint.

| Term in the retained proposal | Target / sigma | Fresh starting measurement |
| --- | --- | --- |
| Hg–A:12 DF N3 | 2.10 / 0.02 Å | 2.76159 Å |
| Hg–B:4 DT N3 | 2.10 / 0.02 Å | 2.21990 Å |
| Hg–A:12 N3–B:4 N3, **vertex A:12 N3** | 0 / 2° | **7.16935°** |
| A:12 N3–Hg–B:4 N3, **vertex Hg** | No direct angle term in this recipe | **163.89902°** |

The terminal zero-degree restraint is not replaced by a mercury-centred
180-degree restraint; their mechanical responses away from collinearity differ.
This check establishes delivery of the existing proposal, not its chemical
suitability or superiority to another geometry.

The maintained `inspect_native_bundle` executes once with the exact inherited
two dictionaries/three PHIL inputs plus the new exported recipe. Phenix
**2.2.1-6174** finishes native interpretation in **1.698 s**. It records 859 atoms,
exactly the two requested Hg contacts and one terminal-angle proxy, with edit
origin 4, bond weights 2,500 and angle weight 0.25. No additional Hg simple/ASU
bond or angle appears. The existing typed coordination adapter binds both contacts
and their unique native requests. Whole native counts include 1,007 simple bonds,
1,552 angles, 42 planes and 56 parallelities; these counts do not prove image
forces or complete physical topology. No optimization or diffraction run occurs.

The first review harness incorrectly required bit-identical Cartesian floats
after native fractional/Cartesian conversion. Its maximum displacement is
**1.24345×10⁻¹⁴ Å**. The saved capture passes the maintained atom/coordinate
checker and full input/worker checksum reader in a **1.184 s cold review**;
no native rerun or product tolerance change occurs. All 138 preexisting files
remain exact. The second hypothesis occupies **1,182,549 bytes** and its complete
native evidence **9,959,279 bytes**, retained as a geometry-input node. This is
not authorization for f″-trial retention or deletion.

Methods **A945–A946** and `a01-hg-recipe-native-20261128-01/` under the same local
artifact anchor retain the exact command, input pins, first harness failure,
native completion and cold review. No product code or test changed for this
follow-up; no full suite or repeated test panel. Generated science is excluded
from Git. The 28 November checkout includes the term table and native result.

### Next ordinary-child implementation boundary

**The public manual-checkpoint route accepts the new Hg model.** A bounded
28 November diagnostic invokes `add_checkpoint` on a disposable copy of the real
FT dataset, importing hypothesis 002 as a distinct, unselected `manual-001`
REVIEW child of `postmr`. It retains the exact 859-atom model, observations and
five inherited DNA restraints; phases remain absent and validation remains false.
An unchanged-DNA import and explicit selection/restoration control also pass.
Thus the added Hg does not trigger a registered-DNA topology refusal. No record
was added to the original science run, and selection is not scientific admission.

The missing part is **explicit metal-construction evidence in ordinary intake**.
`add_checkpoint(run_directory, name, model, reflections, parent)` has no inputs
for the hypothesis manifest, discovery declaration, Hg recipe or native receipt;
none is present in the resulting manual node. Its generic registry writer is not
an alternative scientific producer. Do not fabricate an accepted Hg predecessor
or change the original 858-atom checkpoint in place.

A direct call to the existing `refinement_prepared_backbone.supplemental_inputs`
also exposes the exact execution-input boundary. The saved preparation capture
has the original 61-byte full-model NCS PHIL. Ordinary refinement's existing
`refinement-full-model-namespace-v1` adapter wraps that exact policy in
`refinement` scope, producing 76 bytes. This is the **only mismatched prefix row**;
the model, two dictionaries, other two PHIL inputs and 1,240-byte Hg recipe tail
are exact. The helper correctly refuses that preparation-only capture. Reuse the
existing adapter; do not rewrite the saved capture, relax its prefix check, or
create a second PHIL parser. This does not invalidate the completed recipe
interpretation. It requires a capture of the final ordinary execution inputs.

The next opt-in producer/consumer must freeze ordinary preparation and original
diffraction ancestry together with the verified construction delta, recipe and
native evidence. Retain the original checkpoint and both numbered hypotheses.
The prepared-backbone owner additionally requires qualified Coot/registered
candidate ancestry; a copied model or exact supplemental PHIL alone cannot
supply that proof. Define this metal extension explicitly with the shared owner.

Then reuse numbered execution, exact input adaptation, source guards, phosphate
image-force and output/process owners. Freeze the 859-atom XYZ/DNA group-B scope,
retained AutoSol/Free-R binding and ordered inherited-plus-metal restraints in the
new request, with both crystal-link force constructions. Freeze input/report
ancestry at allocation so legitimate later registry updates do not invalidate a
completed child. Qualify that final input capture, then zero-cycle transfer and
one bounded cycle with exact written-state/process evidence and inspectable maps.
No further discovery, donor comparison or unchanged private fit is needed.
Ordinary admission and scientific A01 acceptance remain separate; A02 stays gated.

**Evidence and validation:** method A948 completes the public-owner diagnostic
in **98.124 s**; A950 reviews its saved registry and the exact transfer boundary
in **0.057 s**. Both use `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src` with the
recorded Phenix 2.2.1-6174 Python 3.11.15 environment, Gemmi 0.7.5 and NARestraints
1.1.3. These are cold diagnostics, with subprocess creation denied; no Phenix/Coot
execution, native optimization or pytest panel. Exact commands, owner hashes,
receipts and the failed A949 transfer assumption are retained in
`a01-hg-admission-20261128-01/{commands,cold-review,result}.json` under the local
Alder artifact anchor. A950 explicitly corrects A948's provisional topology-gap
wording. All **146 source files remain byte-exact**; all original-path accesses
were denied during copied-run owner calls. The **18,361,748-byte** disposable
copy was removed. No runtime/schema/default or migration change, no accepted
science checkpoint, and no generated model/data committed. The existing checkout
has a compact admission table; no new scientific figure or R/f″ value is implied.

<a id="current-a01-registered-original-publication--27-november-evening"></a>

## Registered original publication — 27 November evening

The completed original request/runtime below was reused for this publication
check. Before this change, local-only publication required `model_context`, which
registered requests deliberately do not carry, and its phosphate consumer could
not account for the two image ends. The new distinct anchored topology policy
reuses the registered context and named-atom frame-transfer owners. It preserves
original-only selection and REVIEW status without repeating preparation,
changing image partners, or implying applied image forces. Rowan
owns a separate fitted-sugar publication route; reconcile the shared payload
hook before integration.

**The real FT preparation now publishes and rereads as an ordinary REVIEW
checkpoint.** Its 858 atoms retain exactly the same XYZ/B/Q values. The 38 local
links, B:7→B:1 and D:7→C:8 crystal links, and D:1 terminal phosphate remain explicit.
The two O3′–P separations are still **3.241 and 3.081 Å**: these are open junctions
awaiting coordinate refinement, not completed phosphodiester geometry. No Hg was
added, no refinement ran and no f″ was measured. A01 is partial; A02 remains gated.

The new `registered-prepared-model-topology-v1` record retains identity/link roles
plus five checksummed, run-relative input references. Publication admits only the
existing explicitly qualified original selection and joins it to the complete
owner's registered native review. Later model validation reconstructs the frozen
registration and uses the existing same-frame atom transfer; it never chooses a
new nearest partner. Changed/missing sources, image or endpoint identities,
crystal frame and conflicting terminal intent require review. Small coordinate
changes are allowed. New alternatives and repeated publication preserve the
chosen checkpoint. Applied image forces and geometry acceptance remain separate.

The shared owner hook is `cif_postmr_publication._payload`: registered requests
choose `cif_registered_topology.publication_topology`; local requests keep
`prepared_model_topology`. Rowan's optional fitted evidence belongs to
`checked_preparation` and does not choose topology. The existing phosphate,
checkpoint, AutoRefine and Refine Doctor validators now accept/pass an optional
run anchor. Registered records require it; older callers retain local behavior.
No checkpoint schema number changes; the distinct topology policy is refused by
older software. No historical request or publication is upgraded in place.

Validation: **14 new cases fail at 0ff79b82**, **185 focused cases / 38 subtests
pass in 25.30 s**, and **81 installed cases pass in 11.01 s** after build-source
removal (203 modules from the wheel). The genuine cold publication/checkpoint/
Coot-view/model-read chain passes in **34.40 s**, without a native process. All
74 original dataset and 74 original request files remain exact. A relocated
installed read passes in **24.95 s**, with original project/science paths denied,
no process launch and 202 modules from the wheel. The carried native evidence is
Phenix **2.2.1-6174**; this step is a cold read, not a new native execution.
No full suite; the prior full integration result below remains unchanged.

Evidence and commands: methods **A913–A915** under the usual runner anchor;
`a01-ordinary-construction-20261127-01/publication-{baseline,focused}.*` and
`a01-registered-publication-20261127-01/{publication-result,package-result}.json`.
The 15.43 MB publication clone deliberately reuses the archived request; its
source intake-only request stays untouched. Installed-test/transport scratch
retirement recovered **30.80 MB**. Generated structures, reflections, native
evidence, test captures and checkouts are local-only and excluded from Git.

### Retained Hg phasing has the same input origin

The subsequent prior-work check (A917) establishes exact agreement between the
new parent's original Phaser model and the retained Hg AutoSol producer input:
model `604d480d…b0df5`, observations `500eceff…740a2`, and canonical sequence
`ecf7fe3c…444d`. Hg identity, wavelength **0.920085 Å**, recorded command and native
effective settings agree; no site count was supplied. Output checksums match the
original receipt, including its one discovered Hg. The selected HLAM/HLBM/HLCM/HLDM
quartet covers exactly **1,151** merged amplitude rows; **59** original FreeR_flag
test-0 assignments remain authoritative. No flags are imported from AutoSol.
The native libraries are Phenix 2.2.1-6174; no process or new phase file was needed.
Evidence: `a01-registered-publication-20261127-01/autosol-source-agreement.json`.

This retires an identical AutoSol repeat. It does not upgrade the old
`EXPERIMENT_ONLY` result into an ordinary approved run. Its raw HA occupancy
**1.6** remains discovery provenance and must not initialize quantitative Q as an
occupancy fraction. MR-assisted phases are not independent anomalous validation.
The first comparison scripts needed corrections to sequence-origin metadata,
untyped PHIL scalar extraction and JSON tuple/list normalization; their logs are
retained and no scientific files were changed.

### Explicit external AutoSol binding — 27 November late evening

The external-phase consumer now implements the previously documented route:
mixed-parent request schema **2**, policy
`ordinary-mixed-external-autosol-binding-v2`, with source declaration
`external-autosol-rehearsal-source-v1`. Schema 1 still requires the parent's
approved phases. Schema 2 instead requires an unphased parent and seven explicit
checksummed source roles: producer, effective parameters, original MR model,
observations, sequence, phases and heavy atoms. Historical command paths remain
text, never input lookup locations. Conflicting parent phases, changed source
hashes/Free-R, wrong labels, species, wavelength or native controls refuse.

The genuine 858-atom FT parent now binds its 42 DNA B groups and all
1,151 observations/HL rows with 59 original free assignments in **25.06 s**.
The parent report, registry, preparation and request remain byte-identical and
unphased. Only the new mixed request declares external phases. Its receipt keeps
`EXPERIMENT_ONLY`, raw HA occupancy 1.6 and unassessed scientific acceptance.
No Hg was inserted; no optimizer or numbered refinement was run. The new input
review occupies **432,745 bytes** and reuses the existing parent instead of
cloning another dataset.

This real read exposed an inspection defect: `construct_hierarchy()` sorted
19 D:1 atoms while the native x-ray structure and writer preserve source order.
Both source-inspection readers now use `sort_atoms=False`. A deliberately
unsorted nucleotide regression fails before and passes after; no stored model
or atom was changed. Three positive binding/relocation/order regressions fail
at `f7fdc559`; the focused source and installed panels each pass **130 cases
plus 42 subtests**. Exact final portability results and commands are retained in
`a01-external-phasing-20261127-01/package-result.json` and
`package-commands.json`; methods **A918–A920**. Native libraries are Phenix
**2.2.1-6174**. Library import makes a macOS memory probe; subprocess access is
denied during binding. This is input validation, not scientific execution.
The installed genuine read passes in **26.90 s**, with 223 NASolve modules from
the wheel, original science/source paths denied and the old transport removed.
All source dataset files remain exact. The 15.86 MB temporary transport and
package scratch were removed after verification, retiring **31.24 MB** in total.

Changed code: the new `refinement_external_autosol` reader, the versioned
`refinement_mixed_parent` join and two native atom-order readers. New regression
modules cover external source binding and native order; the existing scope mock
also asserts unsorted construction. No checkpoint schema or default changes;
old readers refuse the explicit new mixed-request policy, while v1 requests
retain their behavior. No historical producer is upgraded. Generated science,
requests, logs, package captures and checkouts remain local and excluded from Git.
The original failed harness logs are retained: source atom order, then a blocked
library-import memory probe. Neither failure changed scientific files.

**Next:** use the retained Hg discovery and selected-model/image owners to make
an explicit metal-placement hypothesis, then freeze a versioned numbered mixed
child with both image forces, open XYZ/DNA group-B and protected Hg B/Q/f′/f″.
Its execution/output/process closure and scientific geometry acceptance remain
open. Do not repeat AutoSol with identical inputs or reread these bindings merely
to fill time. Mixed-species producer receipts need a later explicit extension.
Integrated free-metal screening is still needed for new datasets; the standard
I/Br/Se gate is not broadened by reusing this exact retained source.

<a id="current-a01-owned-registered-preparation--27-november-checkout"></a>

## Owned registered preparation — 27 November afternoon

The fresh DF:T frame now completes one **enclosing preparation request**, using
`registered_execution_policy="registered-original-preparation-execution-v1"` at
the existing complete/prepared Python entry. The policy is opt-in for a new
request; old registered requests remain intake-only and BLOCKED. It requires
independent original qualification and excludes ReadySet continuation. Existing
acquisition, repair, process, timeout, attempt and retention owners remain in
charge. No new executor, CLI/campaign default or checkpoint publication is added.

The complete result still checks every acquired source/attempt and exact model,
dictionary and ordered restraint input. Its separately frozen registered role
stays with the outer request; a usable runtime must additionally pass the existing
original-selection and registered native-input reader. The result exposes that
review, including unavailable native observations and unassessed image forces.
No-usable results remain no-usable. Changed-model, repaired or ReadySet selections
refuse under this policy. Existing explicit acquisition/retained-source semantics
remain with the complete owner; the narrower separate-diagnostic source-matching
reader below does not replace that enclosing acquisition proof.

### Actual FT result

- New request: `registered-owned/request/`, attempt 1, **RETURNED**, stopped verified.
  Exact DF cache hit; no repeated dictionary generation. Total method **126.98 s**,
  outer process **128.26 s**, Phenix **2.2.1-6174**.
- Selected `verified_prepared_bundle`: the same 858-atom constructor, genuine C196
  lineage and C80 full-model restraints, 38 local links, two declared crystal
  links and D:1 terminal phosphate. Formal-charge observation stays unsupported.
  These are checked preparation inputs, not applied symmetry forces or good geometry.
- All 310 prior files stay exact. The earlier ordinary intake request remains
  BLOCKED with zero attempts; no historical run was upgraded in place.
- Existing archive/retirement APIs reduced this new request from **47,792,193** to
  **10,495,763 bytes**, recovering **37,296,430 bytes**. All 31 public artifact
  files and 26 request/input files remained exact. Native working evidence is
  recoverable from its durable archive; only exact stopped duplicates were removed.
- The archived request rereads with the same registered review. Installed relocated
  replay also passes with its original locations denied, no process launch and
  187 NASolve modules from the wheel (**21.77 s**, 10,508,085-byte transport).
  Package/test/transport scratch retirement recovered another 25,843,165 bytes.

Twelve regressions fail before the execution policy; **223 focused cases pass in
348.18 s** across registered execution/intake and complete/prepared request owners.
The installed execution/ordinary-entry panel passes **37 in 17.96 s**, with 191
modules loaded only from the wheel after build-source removal. No full suite.
Exact commands, environment, hashes and outcomes are retained in
`registered-execution-validation.json` and `owned-request-package.json`; the latter
includes the installed/relocated commands. Methods **A906–A911** and all logs live
under `branch-artifacts/Alder/a01-ordinary-construction-20261127-01/` (runners in the
shared `branch-artifacts/Alder/runners/`). Native runs were complete; package and
relocation checks were cold reads. No scientific data, captures or figures enter Git.

Changed source: `cif_complete_request.py`, `cif_postmr_request.py` and
`cif_registered_execution.py`; new regressions in
`test_registered_preparation_execution.py`. The new optional configuration/result
policy field is explicit. Old defaults and saved requests keep their behavior;
older software must refuse this unfamiliar request rather than silently execute it.
The change remains on the isolated receiving candidate; active Alder delivery is
separate. Ordinary publication, mixed numbered refinement and science acceptance
remain open. A01 is partial; A02 stays gated.

The six-file, 371 KB science checkout is
`ScienceCheckouts/Hazel/2026-11-27_ft-ordinary-construction/index.html` under the
shared GitHub workspace. It shows the fresh neutral pair beside the retained Hg
control, reports B/Q/R/f″ with fixed/unmeasured values labelled, and records the
storage effect. All 19 source references and five local links validate. The SVG
and PNG retain the constellation style and common projection. They compare
preparation stages, not a matched refinement experiment.

**Next:** qualify an original-only registered publication/topology consumer, then
explicit fresh phasing/metal placement and the versioned mixed child. The ordinary
I/Br/Se AutoSol gate is not an integrated free-metal screen; that distinct request
and phase/site binding must be supplied deliberately. No earlier private HL file
is automatically evidence for the new MR origin. ReadySet/changed-model publication
requires its own selected-model rule and must not hold up the already qualified
original-only path unnecessarily. Preserve the old scientific endpoint and do not
repeat unchanged fits merely to obtain another figure.

## Frozen request and original runtime agree — 27 November afternoon

`review_registered_request_runtime(directory, runtime=...)` now binds the genuine
construction and compiled-restraint request to the separate original diagnostic.
It reuses the complete-request reader, the original-runtime reviewer and embedded
bundle/site readers. The selected model, complete component coverage, source bytes,
source authority, acquisition recipe/generator/consumer, site/phosphate contexts,
native context, local links and ordered shared restraints must all agree. The
request's C196 and C80/literal-compiler provenance are validated by their existing
owners. This is **input agreement, not enclosing execution ancestry**: the returned
record explicitly says `SEPARATE_DIAGNOSTIC`, and no attempt or checkpoint is made.

The initial policy is original-selection only. Retained overrides, component-local
terminal resources, furanose changes, extra interpretation controls and plane/bond
additions require their own qualified binding and refuse. This restriction does
not discard the fresh model's D:1 terminal phosphate: its existing full-model
native context and source protections remain checked. Historical requests keep
their BLOCKED/zero-attempt meaning. No public schema migration or default changes.

Validation distinguishes source, recipe, consumer, model, PHIL order, site context,
phosphate policy, component coverage and link mismatches. **21 cases fail before**;
the three-module focused panel passes **41 in 5.50 s**. Installed request/original
runtime cases pass **30 in 4.19 s**, all 183 NASolve modules from the wheel, after
build-source removal. The **real fresh FT request/runtime** then passes in **10.77 s**,
with 187 installed modules, process launches forbidden and original scientific/code
paths denied. Its transported closure is **3,831,284 bytes**; the temporary original
location is gone. The registered native review exactly matches the prior result.
All original request/runtime files stay exact; 19,155,926 scratch bytes are retired.
These are cold reads, not repeated native chemistry or refinement experiments.

Evidence: `branch-artifacts/Alder/a01-ordinary-construction-20261127-01/`,
`request-runtime-before.log`, `request-runtime-focused.log/xml`,
`request-runtime-package.json` and its exact command/log records. Methods A904/A905
own the installed/relocated check. Focused command, from the receiving checkout:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src PHENIX_PYTHON -c \
'import gemmi,site,sys;site.addsitedir(TEST_DEPENDENCIES);sys.path.insert(0,SOURCE_DIRECTORY);import pytest;raise SystemExit(pytest.main(["-q","-p","no:cacheprovider","tests/test_registered_request_runtime.py","tests/test_registered_original_runtime.py","tests/test_registered_preparation_native.py","--junitxml=RESULT_XML"]))'
```

`PHENIX_PYTHON`, `TEST_DEPENDENCIES`, `SOURCE_DIRECTORY` and `RESULT_XML` above denote
the explicit local values recorded in `request-runtime-validation.json`, rather
than operational committed host paths. Phenix installation **2.2.1-6174**, Python
3.11.15. No full suite. Changed code: `cif_registered_request_review.py`, the shared
original-selection helper in `cif_registered_preparation_native.py`, and binding
regressions. Generated models, captures, maps and figures are excluded from Git.

The separate ReadySet owner also completed successfully in **159.48 s** (160.72 s
outer time; stopped verified). It selected `readyset_checked_model`, with native
formal-charge observation still unsupported. Its file digest differs from the
constructor, but all **858 named atom identities, XYZ, B and Q values are identical**.
This is a serialization difference, not geometry improvement. The original runtime
and held request are unchanged. Methods A902/A903 and `readyset-result.json` retain
that result; the original-only request reader does not silently admit ReadySet.

### Remaining publication and selection boundaries

1. The new original-only execution policy above closes the enclosing-owner gate.
   Keep that policy separate from the old intake-only request and the separate
   diagnostic proof. Its real cache-hit execution and archive replay need not be
   repeated without a changed input or relevant code.
2. Define the selected-model rule, including ReadySet serialization-only changes
   or repaired coordinates, with fresh registered frame transfer and exact input
   closure. Reuse the existing native/ReadySet owners; do not invent bond partners.
3. Extend the existing publication topology contract deliberately. `_payload`
   currently requires `model_context` and `prepared_model_topology` accepts the
   local-only context. A registered result must retain both image links, source
   frame and terminal decisions in an anchored/checksummed representation, with
   relocation and old-schema compatibility checks. No fake local context.
4. Only then run the fresh metal-screen AutoSol/phasing path and a numbered mixed
   XYZ/group-B child. Previously retained HL data do not automatically establish
   the new MR phase origin. Preserve original Free-R, fixed f′ and explicit Hg
   state; compare geometry/maps before estimating metal B or starting f″ trials.

These are the next A01 steps. A01 remains partial and A02 remains gated. The
ordinary request has zero attempts; no new Rwork/Rfree or f″ estimate exists.

## Compact fresh-runtime review — 27 November afternoon

The fresh ordinary DF:T frame now has an independently qualified **original
prepared runtime**, using the existing acquired-bundle and bounded native-repair
owners. It retains all 858 coordinates unchanged, its source chemistry, 38 local
links, declared D:1 terminal phosphate and compiled full-model restraints. Native
source/site checks and fixed-coordinate derivative checks pass. Effective native
formal-charge observation remains unsupported; the declared source state is
preserved and the decision remains `CONTINUE_WITH_NOTES`, diagnostic only.
The complete registered request remains untouched with zero attempts.

The selected native capture also passes the registered input reader: both named
crystal junctions retain eight reference terms per matched local link. This still
does not assert that image forces were applied or that the open junction geometry
is acceptable. DF targets are C1′–N1 1.499 Å, C2=S1 1.638 Å and sulfur angles
126.83°/115.92°; the new acquisition did not produce symmetric sulfur targets.

`review_registered_original_runtime` now reuses `resolve_runtime_bundle` and its
bounded evidence-view owner to reach the **declared embedded candidate capture**.
It requires the original independently qualified selection and exact frozen model
bytes, then calls the registered native-input reader with the selected ordered
CIF/PHIL list. No basename search or old unpacked-capture dependency is introduced.
The result uses `runtime_directory` and `runtime_evidence` anchors, retains
unavailable native checks, and contains no expired extraction paths. Changed-model,
ReadySet and repaired selections deliberately need separate qualification.
Constructor ancestry and ordinary admission remain unassessed by this API.

Nine regressions fail before implementation; the focused native/original-runtime
panel passes **41 cases in 6.36 s**. Nine installed cases pass in 4.50 s after the
build source is removed. A real relocated FT check then passes in 8.31 s with
155 NASolve modules loaded only from that wheel. Its 2,587,996-byte transport holds
only the registered input closure and compact runtime. The temporary original
data path is gone; an audit hook refuses reads from the original scientific or
working-source trees, and subprocess launch is forbidden. The review exactly
reproduces the earlier direct native result. Original runtime files remain exact;
17,903,449 package/test/transport scratch bytes are retired after success.

Native execution used Phenix 2.2.1-6174: the existing diagnostic owner completed
in 80.78 s (82.17 s including the outer process wrapper), with stopped children.
The subsequent runtime review is a **cold read**, not another native run or fit.
Methods A894–A901, including the retained bootstrap/caller failures before corrected
checks, live beside the fresh-construction evidence. No generated science is
committed. A01 remains partial, A02 gated. The later request binding and owned execution above complete those mechanical
joins. Ordinary publication and a new phased refinement remain separate.

## Genuine ordinary FT construction — 27 November afternoon

The declared FT reflections and 5W6W frame produced a new MR solution (TFZ 10.8),
then Coot 1.3.3 built **DF A:12 / DT B:4** through the ordinary owner. It wrote its
own `PostMR/Coot/construction.json` before dictionary execution. This is a new
neutral frame with 858 heavy atoms and **no inserted Hg**, not retrospective
ancestry for the private QF1/QT1 metal control. The source DF and private neutral
QF1 have matching named heavy-atom graphs and declared N3–H bonds; formal-charge
representation and numerical targets must still be distinguished. Metal donor
state remains an explicit later hypothesis.

The fresh MR source is registered to the user-declared B:7→B:1 and D:7→C:8
crystal operators. Both are measurable; their source distances are 3.241 and
3.081 Å, not accepted bond lengths. Full-model NARestraints compiled 18 detected
pairs and 38 stacks over 42 nucleotides: 47 bond, 80 angle and 56 parallelity
requests. A:12/B:4 remains unpaired at this frame stage. The other unpaired
sites are A:1, A:5, C:11 and D:1; every residue participates in a pairing or
stacking relationship. Symmetry **base pairing** was not searched. Those facts
do not replace the separate registered covalent backbone declarations.

The first ordinary call correctly stopped when its callback tried to recompile
the already compiled C80 PHIL (`secondary_structure.enabled=False`). Cedar had
already fixed this in **025561e1daf4f7e03a81268151ad3f237ed1ea15**. Its exact
source/test patch was received instead of writing another compiler. A fresh
complete request then consumed the genuine retained construction, frozen DF
source and existing C80 artifact through `initialize_postmr_dictionary_request`.
All 44 prior run files remained unchanged; Coot/MR were not repeated. The repaired
whole entry is covered separately by Cedar's forwarding regression. There is no
claim that the original failed top-level invocation returned successfully.

The ordinary Python initializer now explicitly accepts `registered_preparation`
with four source paths. It validates their graph before tool configuration and
checks their bytes again across construction/request freezing; redirected,
changed or malformed sources refuse. No CLI or saved schema changes were made.
The existing registered role remains **BLOCKED, zero attempts** pending its
qualified native/result consumer. The current native-input review does not alone
establish repair/ReadySet output identity, full chemical qualification, applied
image forces or ordinary publication.

Validation: four fail-before entry regressions; 37 initial focused passes;
71 combined source cases in 61.34 s; the final ordinary-entry/runtime panel passes
54 cases in 2.24 s. The first installed check exposed a repository-relative test
fixture, not missing package data. Its helper now uses the package resource
owner. The final relocated wheel check passes **25 cases in 3.22 s**, with build
source removed and all 170 imported NASolve modules coming from the wheel. Exact
commands, failures, package hashes and cleanup receipts are retained; no full
suite was run. No generated models, reflections, native captures or figures are
included in Git.

Evidence: `branch-artifacts/Alder/a01-ordinary-construction-20261127-01/`, methods
A881–A893. Source acquisition is a separate diagnostic: exact source/recipe/
consumer lookup missed; one existing bounded acquisition completed in 32.38 s,
retaining entry `37fe2c7b…` with isolated native usability. It proves neither the
linked model nor a metal donor state. Do not regenerate it without a changed
scientific or runtime input.

The checkout compares the fresh frame with the earlier retained Hg control in a
common projection. Fresh DF C2–S1 is 1.813 Å and C1′–N1 is 1.602 Å; sulfur angles
are 123.6°/122.1°. These are constructor measurements, not targets or improved
refinement. Its base B values (20.0/47.91 Å²) are **not** an environmental estimate
for f″: that must follow open XYZ/B refinement. A01 remains partial, A02 gated.

**Next:** qualify the acquired DF in the actual linked frame, retain the exact
native outputs and both registered image roles, then qualify result/publication
consumers. External AutoSol HL admission and the numbered mixed child follow.
The complete-request hold must remain until those consumers are exercised.

## Native review of the frozen registered input — 27 November

The next read-only consumer, `review_registered_native_input` in
`cif_registered_preparation_native`, joins the explicit frozen role to an existing
native interpretation. It reconstructs registration and local context, uses the
existing named-atom transfer and `_native_candidate` owner, and requires exact
ordered model/dictionary/PHIL bytes. Input changes during the read refuse. There
is no normalization, discovery, process launch or automatic adoption.

The `registered-native-input-review-v1` result keeps the registered-source to
prepared-model transfer separate from the native model identity. It reports the
native receipt and its relative `native_directory` input references, both image
links, local component contexts and declared terminal phosphates. Callers must
retain the receipt's explicit anchored closure. The reviewed model is exactly the
frozen input, not a newly returned ReadySet or refined model. This is **native
input review**, not source-chemical qualification or a complete repair result.

On the retained neutral FT control, the exact nine model/CIF/ordered PHIL inputs
match capture `753d2d78…`. Both image junctions have eight measurable reference
terms per local link, from independently matching native residue definitions:

| Registered junction | Matched native local links | Native O3′–P target / sigma |
| --- | --- | --- |
| B:7 → B:1 | A:16→A:17; B:5→B:6 | 1.607 / 0.012 Å |
| D:7 → C:8 | A:9→A:10; C:11→C:12; D:2→D:3; D:5→D:6 | 1.607 / 0.012 Å |

These are recorded local reference terms, **not proof of applied crystal-image
forces** or acceptance of the input's approximately 3.0–3.1 Å open junctions.
No neutral dictionary was changed or replaced by the deprotonated hypothesis.
The retained native receipt reports Phenix 2.2.1; the reader checks used Phenix
2.2.1-6174 libraries (Python 3.11.15 / Gemmi 0.7.5). No new native interpretation,
Coot, optimization, f″ scan or full suite was run.

Eight initial regressions fail for the absent reader. The final focused panel
passes **68 cases in 8.00 s**, including 11 new cases; 11 installed cases pass
with build source removed and 182 NASolve modules loaded solely from the wheel.
Real-data checks preserve the original files, refuse a repeated dictionary input
and reordered PHIL list, and retire 170,363 scratch bytes. Package/test scratch
of 15,276,126 bytes is retired. Methods A877–A879 and exact receipts live in
`branch-artifacts/Alder/a01-registered-native-20261127-01/`. Scientific inputs and
native captures remain local and excluded from Git. No schema migration or
historical worker changes are required; this reader is a new opt-in API.

**Next:** use declared source inputs through the ordinary `prepare_postmr` owner
so it writes genuine `construction.json` before ReadySet. No current ordinary
producer receipt exists for the exact private neutral QF1/QT1 model, so it must
not gain one retrospectively. Identify any single missing capability needed to
preserve that chemical choice. Complete-request execution stays held until the
actual native/result and publication consumers support the separate image role.
External AutoSol-phase admission and the numbered mixed child remain subsequent.

## Frozen registered input at complete-request intake — 27 November

**Purpose and placement:** preserve the declared crystal-backbone context while
preparing local modified components, before native chemistry or refinement. The
explicit `registered_preparation` argument on the prepared PostMR initializer
names `registration_model`, `registration`, `discovery` and `continuations`; the
ordinary report supplies terminal/backbone intent. No default caller enables it.
The complete initializer additionally requires that report in the declaration.

**Behavior:** the existing complete-request owner freezes those four files and
minimal `intent.json` in `inputs/registered_backbone`. Its optional
`registered_backbone` configuration reference uses the request-directory anchor,
fixed relative path, `registered-local-component-intake-v1` policy and derived
context checksum. Reads reconstruct the graph, named-atom frame transfer and
local contexts from the frozen files. Local links remain distinct from registered
image links. Missing/changed/extra inputs refuse; no basename search is introduced.
The old `model_context` and new role are mutually exclusive.

This first consumer supports selected components whose neighbors are local and
requires canonical DNA residues at every image endpoint. Modified image endpoints
remain review-held. FT QF1 A:12 and QT1 B:4 meet that local-neighbor condition;
B:1/C:8 stay registered backbone sites, not free termini. Existing constructor
binding is preserved when supplied, but this intake supplies no missing producer.
Existing local-only request meaning and execution remain unchanged.

**Execution is deliberately unavailable:** inspection returns `BLOCKED` with an
explicit native/result-consumer reason; execution refuses before allocating any
child. The complete request cannot be used as ordinary publication authority.
Native linked chemistry, actual image forces and output/publication consumers
must support the role before this restriction can be removed.

The real FT check freezes and rereads the separate role, reproducing the earlier
38 local and two image links, both selected local contexts, and D:1's retained
terminal declaration. It retires 170,363 bytes of scratch; the additional role is
89,391 bytes. This is **not a complete FT request**, constructor qualification,
native interpretation or new refinement. Experimental sources remain exact.
Synthetic complete requests independently exercise intake and relocation with
original inputs removed. The focused request, native-context and constructor-
provenance panel passes **269 cases in 343.55 seconds**. Installed-wheel checks pass six cases after build-source
removal (185 application modules from the wheel; 15,263,541 bytes retired).

Methods A874–A875, exact commands, source pins and retained failed setup attempts
live under `branch-artifacts/Alder/a01-preparation-admission-20261127-01/` in
`request-*` / `ft-request-role*` receipts. The meaningful before-control fails at
the old prepared entry's unsupported-input check. Earlier failures were fixture
construction errors, not evidence of a product regression. The first real-role
probe refused the macOS temporary-path symlink; resolving the scratch root fixed
the probe without changing the reader. Phenix 2.2.1-6174 supplies libraries only;
no Coot, optimization, f″ scan or full suite. Generated science remains excluded
from Git; old requests require no migration and old readers reject this new role.

**Next bounded step:** qualify the native preparation/result consumer with these
explicit canonical image endpoints and local modified components, retaining
actual constructor evidence. The later numbered refinement must prove image
forces were applied; intake alone cannot do so. The existing repair dispatch and
result reader currently bind local `expected_links`/`native_context`; they do not
consume this separate image role. `cif_postmr_publication` still reads the old
`model_context` directly. Those explicit boundaries must be qualified rather than
merely removing the intake execution hold. External AutoSol-phase admission,
versioned mixed execution and scientific acceptance remain separate gates.

## Registered phosphate context before preparation — 27 November

The next concrete FT preparation gap is now localized. The unchanged ordinary
`derive_prepared_model_context` refuses the exact current input at **B:1 and C:8**:
both lack OP3 and their incoming covalent partners lie across crystal symmetry.
They are not free termini. The explicit D:1 terminal declaration remains separate.
The previous general missing-parent finding was therefore incomplete: copying a
report or phase file cannot supply this missing preparation context.

`cif_registered_preparation_context.derive_registered_preparation_context` now
provides a **read-only, opt-in** description from an explicitly supplied model,
registered source model, report intent, selected components and the existing three
registration files. It calls the existing local phosphate audit in review mode,
registered graph reader, source-to-descendant named-atom frame transfer and
`_registered_partners`. Every ASU-open phosphorus needs one registered incoming
partner; reused oxygens, terminal conflicts, changed sources and changed/ambiguous
crystal frames refuse. No new partner search, coordinates or numerical restraint
terms are introduced.

The schema-1 policy `registered-preparation-context-v1` separates `local_links`
from `image_links`; `site_contexts` gives each incoming/outgoing relation and its
explicit image direction. Image-linked sites are not labelled free hydroxyls or
unconnected terminal phosphates. The old `contexts`/`expected_links` shape is
intentionally absent, and the old validator refuses the new policy. Input hashes,
original graph identity, measured geometry and any frame transfer are retained.
The caller supplies explicit files again for reconstruction; this module does not
persist references, discover files or establish ordinary ancestry. New consumers
must freeze their complete anchored input closure through the existing owner.

**Real-source check:** the exact FT input `7aade3c…` and registered source
`d69966b…` produce **38 local links and two image links**. Directions, distances,
angles and frame transfers equal the earlier saved inspections exactly:

| Source O3′ → target P | O3′ image in phosphorus frame | Phosphorus image in O3′ frame | Input distance (Å) |
| --- | --- | --- | --- |
| B:7 → B:1 | `-y,x-y,z` | `-x+y,-x,z` | 3.0285332032 |
| D:7 → C:8 | `-x+y,-x,z` | `-y,x-y,z` | 3.1105338558 |

These are the **input's open junctions**, not newly refined or accepted bonds.
The model, source report and graph inputs remain unchanged. The old report supplies
only its frozen backbone/terminal intent; it is not retroactively made the producer
of this private model. Current QF1/QT1 dictionaries remain the documented neutral
matched control; this adapter does not declare or apply metal-bound proton loss.

**Validation:** seven initial cases fail for the missing adapter. An initial
terminal-conflict fixture reached the existing missing-OP3 refusal earlier than
intended; it was corrected to retain the declared terminal OP3, then qualified the
registered-partner conflict itself. Final native-library focused tests pass **88**
cases across the new adapter and existing local context, continuation and prepared-
backbone boundaries. A copied wheel passes all **eight** new cases after its
build source is removed, including relocation of the complete declared inputs;
all 135 loaded NASolve modules come from that installation. Its 15,247,057 bytes of
scratch package/test files are retired. This qualifies the tested record, not all
historical runs. Phenix 2.2.1-6174 supplies Python 3.11.15 / Gemmi 0.7.5 libraries;
there is no refinement, native interpretation, Coot launch or full suite.

Methods A869–A871, exact commands, retained failures, hashes and the real FT
comparison are under `branch-artifacts/Alder/a01-preparation-admission-20261127-01/`.
Only the new module, regression tests and documentation are committed. Generated
models/graphs and private evidence remain local; no migration or historical worker
change. Rowan confirmed the existing registration/partner owners and the absence
of a pre-preparation admission switch; Willow's PDU restart provides no FT authority.

**Consumer progress:** the explicit complete-request intake is now frozen and
readable as described above, with execution held. Next support every
chemistry/native/publication consumer,
keeping local and image bonds distinct. Account for linked chemical state at image
endpoints and verify native terms before any publication. Preserve the actual
constructor or explicitly declared external-model origin. Do not make the old
local-only validator accept a new policy, turn image links into local pairs, or
claim this read-only derivation has published the missing FT parent. External
AutoSol-phase admission and versioned mixed execution remain subsequent boundaries.


## Compact source-bound worker — 27 November

The mixed guard previously pulled the metal orchestration/checkpoint imports into
its native helper closure. Reflection and HL audit bodies now live unchanged in
`metal/_diffraction_audit.py`; `metal.fdp.audit_reflections` and
`metal.xyz.audit_phases` remain available. An AST comparison against `0c1c0b98`
confirms both function bodies are identical. No normalization rule or tolerance
changed. `SourceMixedGuard` extracts the ordinary parent's existing initial-atom,
source-crystal and before/after input checks; `_ParentGuard` still adds ordinary
ancestry and the same parent-binding summary. Exact model bytes and a callable
owning recheck are required before native hooks install.

The new small-bundle regression fails before extraction because
`native_worker.metal.fdp` is absent, then passes with only declared helpers.
Focused host checks pass **133 tests / 18 subtests (15 native skips)**. Following
the source-guard extraction, **80 native-library tests / 53 subtests** pass;
the final small-bundle case also passes. Earlier 30-case native checks are retained
as intermediate evidence, not added to these totals. Commands, source hashes,
logs, XML and the initial failure live in
`branch-artifacts/Alder/mixed-worker-20261127-01/`.

A separate complete **dry initialization** uses Phenix **2.2.1-6174**, Python
**3.11.15**, the declared FT inputs, and existing frozen registered-phosphate
forces. The copied helper package is **15 files / 84,408 bytes**, runs after its
original bundle location is gone, and imports no full metal orchestration modules.
It preserves **1,151 observations, 59 Free-R assignments and 1,151 HL quartets**,
with 859 XYZ atoms / 42 DNA group-B groups and held Hg B/Q/f′/f″. Both crystal-link
bindings and mixed callbacks restore; all source inputs remain exact and the
process owner verifies the child stopped. The disposable bundle is then removed.
There are **zero optimization cycles**, no new maps, no numbered checkpoint and
no new scientific endpoint. Methods A865–A866 and `thin-execution.json` retain the
bounded execution and relocation evidence; this does not certify every historical
run as portable.

Compatibility: public audit imports, historical V3–V12 worker bytes, accepted
parameter policies and stored schemas keep their meaning; no migration is needed.
New files are the shared audit/guard and focused tests; existing audit consumers
and ordinary-parent guard use them. Generated FT inputs, runtime outputs and logs
remain local, deliberately excluded from Git. No Coot launch or full suite.

### Next A01 milestone: an ordinary FT metal-site child

Success means one immutable, **unselected** numbered child with a genuinely
admitted FT model, its own original observations/Free-R and explicitly sourced
AutoSol HL, inherited prepared restraints and both registered crystal links.
The existing owner must execute reciprocal XYZ plus DNA group B while holding
Hg B and all Q/f′/f″, validate the exact written return and process closure, and
provide inspectable maps and a geometry/R assessment. This is mechanical transfer;
scientific A01 acceptance still needs acceptable geometry and fit. A02 remains gated.

Two implementation boundaries remain: explicit admission of externally produced
AutoSol phases, and a separately versioned mixed numbered policy. The existing
owned AutoSol publication cannot be impersonated by changing a legacy report.
The genuine PDU parent has different observations and no HL; it is an inheritance
control only. The FT source MTZ/HL equivalence is already established below; do not
regenerate phases or rerun unchanged fits to compensate for missing metadata.

The numbered child must freeze the input declaration and original ancestry at
allocation, while retaining ordinary owner validation. Its cold reader must not
require mutable registry/report bytes to remain at their pre-child hashes after
legitimate child publication. Resolve that ownership boundary before dispatch;
do not weaken source checks or make another stand-alone refinement executor.

For historical worker replay, audit the **full transitive helper closure**. The
morning receiving audit covered named owner files, not all later dependencies.
Linden identified a later live explicit-NA helper change conflicting with V12;
Rowan owns that compatibility fix. This candidate uses the exact older Cedar pin
and is unaffected; do not update historical helper hashes to match new code.

### Stable crystal provenance

A follow-up regression caught `str(cctbx.space_group())` storing an object address
in `source_space_group`. New mixed-parent receipts use the stable native
`space_group_info()` name. Their existing exact operator/cell checks are unchanged.
Two independent bindings now return identical complete receipts. The new native
case fails before correction; the final parent/return panel passes **31 tests /
30 subtests** under Phenix 2.2.1-6174. No refinement was run. Before/after logs and
XML are retained with the compact-worker evidence. This corrects a provenance
string, keeps the schema and leaves old receipts untouched.

### Proposed external-phase boundary and delivery order

**Design only; not implemented.** Prefer an explicit child phase-source declaration
in a new mixed-policy version over a global rewrite of the parent's AutoSol report.
The ordinary parent keeps its original phase state; the new experiment separately
names its exact external AutoSol MTZ, ordered HL labels, original observations and
producer evidence using checksummed anchors. Reuse the indexed source-array reader
for numerical admission. An externally declared origin must remain distinguishable
from NASolve-owned site validation/publication. Do not infer provenance from a
filename, matching cell, or matching reflection count.

1. Obtain a genuinely prepared FT ordinary parent with the current ligand and
   topology inputs through the existing preparation owner. The private control
   remains evidence, not an ordinary predecessor manufactured by metadata editing.
2. Extend only the new mixed request with an explicit external phase origin and
   provenance. Keep v1's approved-parent-phase contract and all historical readers
   intact. Test absent/mutated producer evidence, wrong observations/HL/index join,
   conflicting parent phases and relocation before dispatch.
3. Freeze the new child declaration in the existing numbered owner, including
   exact model, complete inherited restraints, regenerated image forces, scope,
   original Free-R and explicitly selected amplitude/HL arrays. Resolve report/
   registry publication timing without requiring mutable files to remain unchanged
   forever or accepting changed scientific inputs.
4. Carry that origin into the returned checkpoint through checked execution
   evidence; never hardcode external phases as `validated-autosol`. Cold readers
   must follow the child's explicit source authority rather than silently checking
   only the run's AutoSol field. Existing ordinary owned-source behavior stays exact.
5. Exercise zero-cycle transfer first, then one bounded native cycle with the same
   declared inputs and existing writer/process closure. Compare coordination,
   environment B, both symmetry links, maps and R statistics before A02.

The affected integration points are `refinement_mixed_parent`, the numbered
`refinement_parallelity`/`autorefine` owner, checkpoint phase inheritance and the
metal source consistency reader. Coordinate those shared changes with Cedar;
no new registry or executor is needed. Genuine FT preparation and external origin
are prerequisite inputs, not items a synthetic fixture can certify.

## Read-only transfer from the maintained ordinary owner

`refinement_parent_transfer.inspect_parent_transfer` reviews a serializable input
capture obtained through a separately pinned installed ordinary owner. The caller
supplies the capture's independently recorded SHA-256 and exact owner revision.
The schema-1 result, `ordinary-parent-transfer-review-v1`, always says
`INPUT_ROLES_REVIEWED_NOT_ADMITTED`; `native_ready`, `checkpoint_adoption` and
`source_owner_replayed` are false. It cannot serve as mixed-runtime admission.

The receiver checks current report/registry and selected endpoint identities,
original observation/approved-phase lineage, ordered inherited restraints, source
execution outcome/request references, complete declared command selectors and the
runtime-generated crystal-bond role through anchored checksums. It rechecks source
bytes after classification. It executes no captured command, changes no files and
does not widen Alder's checkpoint reader to accept V12. Runtime/force replay and
numerical diffraction admission still belong to the existing owners.

The genuine PDU `refine-002` control was first reread with installed Cedar
`3453a9f89248381503bda0107b7d28fe35a24feb`, using `read_registry`,
`resolve_checkpoint`, `inherited_paths`, `validate_checkpoint_execution` and
`read_execution_request`. Its V12 request has **11 ordered inputs: original
observations, source starting model, seven inherited restraints, one generated
crystal-bond file, and policy**. Its returned endpoint is a different model from
that source starting model. The bond and its registration/discovery/continuation
intent stay under the source owner: a new child must regenerate them deliberately,
not flatten the previous runtime file into generic inherited restraints.

This real parent declares `IMEAN,SIGIMEAN`, `FreeR_flag`, test value 0 and **no
approved AutoSol HL**. The review does not convert intensities, classify numerical
arrays or imply that this PDU model supplies FT chemistry. It returns explicit
holds for source-owner replay, numerical admission, a new mixed-child policy and
missing approved phases. The genuine phased FT parent remains unavailable.

Validation: **18 new synthetic metadata cases pass**, including changed input/
record refusals and relocation after the original dataset location is gone.
Together with existing source-intake and command tests: **38 pass, 14 native-only
skips** on host Python 3.12.14. The same 18 cases and genuine parent review pass
from an installed wheel after its temporary source copy is removed; all 178 loaded
NASolve modules come from that wheel. The source-owner read uses Phenix
2.2.1-6174 / Python 3.11.15 / Gemmi 0.7.5, with child launch denied. **Neither
stage runs a refinement.** Relocation coverage qualifies the synthetic transfer,
not every historical run's portability. No full suite was run.

Evidence: `branch-artifacts/Alder/a01-ordinary-transfer-20261126-01/`, methods
A852–A854. Preserve the missing-module fail-before, initial phase-fixture metadata
mistake, corrected ReflectionPlan field names and installed-probe newline failure.
The failures concern harness/API development, not native diffraction results.
Checkout: `ScienceCheckouts/Hazel/2026-11-26_metal-intake/ordinary-transfer.html`.
No scientific inputs, captures, wheel or generated crystallographic output are
committed. Existing policies/defaults and historical records need no migration.

## Explicit ordinary-parent binding — 26 November

`refinement_mixed_parent.bind_mixed_parent(run, request_reference=...)` now joins
ordinary ancestry to the existing mixed runtime. It is an explicit Python input
and guard interface, **not ordinary numbered dispatch or an integrated metal
screen**. A valid controlled parent reaches the existing guard; incomplete or
inconsistent provenance refuses before callback installation. Historical readers,
workers, policies and selected checkpoints retain their meaning.

The checksummed schema-1 request uses policy ID `ordinary-mixed-parent-binding-v1`:

| Field | Meaning |
| --- | --- |
| `checkpoint_id` | Exact usable ordinary checkpoint ID; no moving bookmark alias. |
| `parent` | Checksummed portable `report`, optional `registry`, `model`, original `observations`, approved AutoSol `phases`, and ordered `restraints` references. Absence of a registry is allowed only for an ordinary-owner-derived valid PostMR root. |
| `selectors` | Explicit `data_labels`, `free_label`, integer `test_flag_value`, and ordered four `phase_labels`. SAflags refuses. |
| `scope` | Existing complete `ParameterScope` record, bound to exact parent model bytes. |
| `policy` | A separately declared source PHIL reference and two ordered `bindings`, each with an explicit `historical_file` and portable `source_reference` for observations then phases. |
| `runtime` | Explicit existing `cell_roundoff_ulps` and `witness_native_normalization` options. No new normalization or tolerance permission. |

The ordinary reader verifies preparation/checkpoint/execution ancestry. New intake
also compares report and checkpoint source identities, not merely equal bytes at
another path. The shared `refinement_diffraction_source.read_source_arrays` is
extracted from the already-qualified phased owner: exact selected amplitude/Free-R/
HL arrays, explicit Bijvoet averaging, indexed joins and source crystal agreement.
HL covers exactly the observations; original integer flags may be a superset.
No source filtering, invented phase values or intensity conversion is introduced.

The existing file-selector owner rebinds only declared paths; the existing literal
compositor changes only its eight owned XYZ/B/protection fields. Native admission
requires MLHL, experimental phases, one process, complete merged observations,
original Free-R test assignment, and complete disjoint fixed scattering groups
with f″ = 0 for this geometry stage. It authenticates all initial source atom
identities, elements, XYZ/B/Q and scattering values. There is no B-range heuristic.

The returned object's `policy` contains the derived bytes; `receipt()` returns
compact detached provenance; `guard()` supplies the existing runtime lifecycle.
The guard rechecks ancestry/files before entry and at explicit finish, binds
initial native model identity to the admitted PDB, and checks the active target's
full space group and cell against the independently read source. Existing runtime
parameter, Free-R/HL, target, normalization and hook-restoration checks stay active.
The execution owner still must freeze the exact derived policy and ordered inputs,
supply the admitted chemistry/image forces, and close written output and processes.
No command override or historical counted runtime is repurposed to bypass this.

**Qualification:** 20 new native-library parent cases, together with 14 existing
command-binding and 15 shared-reader cases: **49 pass** with Phenix 2.2.1-6174,
Python 3.11.15. The valid case uses synthetic ordinary metadata and tiny real MTZ
arrays with a controlled dry dispatcher; it is not an external Phenix refinement.
A relocated wheel passes **35 cases**, with its temporary source copy removed
and all 179 loaded NASolve modules confirmed inside the installed package. The
parent relocation case moves its complete synthetic dataset and verifies declared
references after the original location is gone. This does not certify portability
of every historical run. Focused host coverage is recorded separately; no full suite.

The extraction also exactly matches the pinned existing owner on the retained FT
source: **1,151 observations, 59 Free-R assignments, 1,151 HL quartets and the full
crystal**. Keep this real-source read comparison distinct from the synthetic
ordinary-parent dry-entry test. Neither is a new fit or a new f″ measurement.
A genuine ordinary phased FT endpoint is still not available. The named October
ordinary root lacks approved AutoSol lineage and uses older ligand inputs; do not
wrap a private fit in a fabricated report/registry. Next connect this receiving API
to the maintained ordinary execution owner, then obtain a matched parent through
its existing preparation/AutoSol workflow. Scientific A01 remains partial.

Local evidence: `branch-artifacts/Alder/a01-mixed-parent-20261126-01/`; methods
A848–A850. Retain the missing-module fail-before record, the initial missing
`openpyxl` harness failure, the corrected existing checkpoint-error expectations
and bookmark fixture, and the host build-backend failure. Native checks use the
established supplemental pure-Python site directory with native Gemmi loaded first;
wheel build uses existing native setuptools 84.0.0. No dependency was installed.

### Post-exit returned-state observation

`bound.observe_return(driver, guard=guard)` now checks the call-local return
**after** the exact parent-bound guard has completed and restored its callbacks.
The driver must be the same object observed by that guard, in the same process.
Current source files/ordinary ancestry, native callback/source integrity, execution
mode and compiled parameter permissions are checked again. The complete returned
atomic state must equal the guard's final digest exactly; permission to move XYZ/B
during optimization does not authorize movement after completion. Existing source,
Free-R/HL, target-crystal and optional normalization-witness checks remain active.
No observer counters, model values, files or historical guard receipt are changed.

The compact schema-1 `ordinary-mixed-return-observation-v1` receipt says
`OBSERVED_NOT_ADOPTED`. It links the parent request/sources, child policy digest,
guard digest, exact native state and diffraction observation. It explicitly leaves
**written output and process closure to their existing owners**. Reuse Cedar's
`WrittenModelObservation` / `validate_written_model` and the numbered execution
owner for those proofs; do not discover a candidate PDB by filename or interpret
this in-memory observation as serialized output or a selected checkpoint.
Willow's coordinate-only, held-B/Q return checker is not relaxed for mixed B work.

Nine new focused native-library cases pass, including a controlled explicit
normalization callback, rejection of post-exit XYZ/B/HL/flag changes, different
parent/driver, unfinished/failed guards, changed callbacks and altered source
files. Eight initial cases fail before the new API exists. The first integration
run also passes the 20 parent cases (28 total); the added normalization case then
passes in the nine-case return module. The same nine cases pass from a relocated installed wheel after removal of its
temporary source copy; 38 host checks pass with nine native-only skips. Disposable
build/install files are removed after verification. These are synthetic ordinary metadata, tiny real
MTZ arrays and a controlled dispatcher, **not an external native fit** or genuine
FT child. The original FT source equivalence remains a separate earlier result.

Evidence/commands: `branch-artifacts/Alder/a01-mixed-return-20261126-01/`, method
A851. Checkout: `ScienceCheckouts/Hazel/2026-11-26_metal-intake/returned-state.html`.
A01 remains partial; the next integration must freeze the exact command/inputs,
invoke the maintained native owner, and bind its synchronized written return and
stopped process to an ordinary child. No genuine phased FT parent was invented.

### AutoSol phase-source convention

Experimental phase evidence comes from the recorded AutoSol result, normally
`overall_best_refine_data.mtz`; that basename is descriptive, never a discovery
rule. Resolve the declared source, verify its checksum and selected HL columns,
and retain original observation/Free-R ownership independently. Dataset-specific
phase files may be generated/extracted and retained with test inputs when needed,
with exact source lineage, column mapping, checksums and method recorded. Such a
copy does not itself create an ordinary approved parent or authorize changing HL.
No new phase file was needed for the checks above.

The 27 November comparison follows explicit saved references to the FT AutoSol
output and the current private phased-control input. Their byte hashes differ
(`b072dc27…` and `ffb8f116…`), but all 1,151 indexed HL quartets and the complete
crystal operators agree exactly. Replacing only the 22 recorded column-source
creation timestamps in memory makes the entire MTZ byte stream identical. No
file was rewritten. Original observation/Free-R ownership remains separate.
This closes the phase-value ambiguity without generating another test MTZ.
It does not create an ordinary approved AutoSol publication: the maintained
publication owner requires its own sealed result, and has no external-phase
import route. Evidence: `branch-artifacts/Alder/owner-integration-20261127-01/phase-equivalence.json`
(method A863; Phenix 2.2.1-6174 libraries, no refinement). The initial comparison
incorrectly compared string representations of native group objects; the retained
corrected check compares every crystallographic operator explicitly.

The next bounded implementation must keep two cases distinct. Synthetic accepted
ordinary parents can qualify the new numbered mixed child and its failure paths.
The real FT source can be tested as explicitly recorded external AutoSol evidence;
it must not acquire a fabricated historical approval. Any ordinary admission of
that external source needs an explicit new owner contract or a fresh owned AutoSol
result. Copying a phase file into a dataset is not that contract.

## What is qualified

The explicit scope, passive native observer, source-bound writer and literal
compositor preserve independently selected XYZ atoms and ordered disjoint B
groups while protecting Q/f′/f″ and nonselected B/XYZ. Existing evidence includes
one observed native cycle, exact selection compiler checks and zero-cycle source/
installed composition. Each receipt retains its own code pins; do not relabel old
cycles as qualification of later code. See the [handoff](metal-development-handoff.md#a01-parameter-scope-2026-11-25).

The compositor consumes exact policy bytes and expected SHA-256, `ParameterScope`
and its PDB source bytes. Its schema-1 `source-literal-parameter-composition-v1`
receipt pins source policy/model/scope/result and retained non-owned literals.
It removes all existing definitions for exactly eight strategy/XYZ/B/protection
fields before inserting replacements. It preserves scientific scalar literals,
including fixed f′, instead of whole-object PHIL float formatting. No operational
paths or execution/admission authority are introduced by this receipt.

## New source-to-target handoff qualification

The passive `refinement_diffraction_observation` helper now reuses existing metal
signatures/audits. Its schema-1 `exact-merged-hl-observation-v1` reference pins
independently admitted merged observations, boolean Free-R and HL captures, plus
original data/phase-file hashes. It reads no files and supplies no ancestry.
The old common amplitude-scaling allowance is explicitly disallowed for this
scope. Native arrays must be aligned, positive, crystal-consistent and bound to
the actual MLHL target manager. Parameter strategy stays independently protected.

25 source and 25 installed native cases pass. One 7.90-second dry handoff retains
1,151 observations, 59 Free assignments and 1,151 HL coefficients at three complete
model/target observations alongside the unchanged parameter observer. Zero cycles,
zero optimizer evaluations, both links and all protected Hg values retained. This
closes source-capture comparison through the private receiving control; **step 2's
ordinary ancestry/admission and steps 3–5's integration remain open**. Do not rerun
the qualified dry control merely because this prospective checklist remains open.

## Current admission boundary and next A01 subgoal

The FT private source chain is pinned, but **is not an ordinary parent**. The
W252 source plan pins the W250 request (`79159dd316d25d2ef1da82e26fb7af89855b082047a5d7a2305b16c25c6b331e`),
whose model/data/phase references resolve to
`a01-donor-continuation-20261123-01/pair_flanks/AutoRefine/round_001/`
under the local Alder artifact anchor. The containing `pair_flanks` directory has
neither an ordinary `report.json` nor `AutoRefine/checkpoints.json`. The current
private dry receiver also lacks both. Existing `read_registry` refuses each;
round-like directory names do not establish checkpoint lineage.

| Pinned private input | SHA-256 |
| --- | --- |
| Model referenced by the W250 request | `7aade3c43099cb67cf218120b62bbcb3ab9273e813de9ce92e9c178f24dd40e8` |
| Original observations | `500eceff5acb0ddae49ba1316da4074c36498a7c64e2cb20ff202193d9f740a2` |
| Original HL source | `ffb8f116dd597f2347f2a8150d7343b3ada2911b694e24ddebfa79cf530cd4c0` |
| Retained original scientific parameter text | `a88f8e32f2ec4789f10a342944ace45949a9bce5454d78a6e8ebb574423961d3` |
| Qualified composed parameter text | `fc36a2e02e85323a4356d66b0b3a1b0a95d83dfedea7746f07689f4d3dbcd812` |

A read-only boundary review (20 checks) also exercises the existing ordinary
reader through its **synthetic fake-executable fixture**, not a genuine scientific
parent. It refuses changed parameter bytes, changed HL bytes, a conflicting parent
ID and a different declared phase path even when that path has identical bytes.
Checked ordinary execution already binds the exact `autorefine.params` through
its ordered, checksummed request. An uncorrected `round.json` absolute parameter
path alone supplies no equivalent proof.

Two synthetic cases remain readable by the general file/registry owner: reordered
phase-label metadata and a run-report observation source conflicting with the
saved registry. This does not establish exact merged-HL admission. The new metal
handoff must compare declared original source identity and actual selected
Free-R/HL values independently. Do not loosen the native checks to accept these
cases, or treat generic registry readability as their scientific validation.

**Historical 25 November admission checklist, superseded by the explicit binding
and maintained-owner transfer review above.** The planned interface consumes the
existing preparation/registry reader's verified run, report, registry and exact
parent, plus the checked execution request where present. The interface must:

- Resolve model, ordered restraints, original observations, approved HL source and
  literal policy through declared anchors/checksums; pin report/registry state
  across the read. Refuse missing or conflicting original provenance explicitly.
- Match original observation bytes to the parent and frozen report source. Bind
  original Free-R column/test value and HL quartet through the source reader,
  checking actual indexed values using the already-qualified passive observer.
  Metadata-only label agreement is insufficient.
- Bind parameter bytes to the exact checked request; use the literal compositor
  only after this admission. A new child policy must have its own declared
  provenance; do not relabel private parameter text as an ordinary parent policy.
- Return the resolved input bundle and compact provenance to the existing
  numbered-run owner. It must not create a second executor or bypass source
  REVIEW, chemistry, topology, frozen-runtime or output/stopping checks.

At that review, Cedar's `PreparedBackbone`, `PhosphateRequest` and associated
prepared PostMR publication path were not present on the Alder base. The current
read-only installed-owner transfer above now establishes their input roles on a
genuine PDU parent; it does not integrate the execution policy. Receive those existing interfaces deliberately; do not create a synthetic
ordinary FT parent. A genuine ordinary PDU example may test general provenance,
but cannot establish FT chemistry. The native zero-cycle control is already
qualified; no repeat is needed to prove this filesystem/lineage boundary.

Evidence: `branch-artifacts/Alder/a01-ordinary-admission-20261125-02/review.json`,
runner A759. A758's initial synthetic harness used an unresolved macOS temporary
path in a direct owner call; the existing owner correctly refused the alias.
The failure is preserved in `a01-ordinary-admission-20261125-01/failure.json`;
the corrected control uses the normalized path returned by `read_registry`.
No production code, native execution or real run changed in this boundary review.

### Genuine ordinary control, with an explicit missing-phase limit

A separately supplied, checksummed PDU run was read successfully through Cedar
`42da4bb1697eb6278fc3a74fc305b0a798d7b9fc` using Phenix Python 3.11.15 and native
Gemmi 0.7.5. `refine-001` has parent `postmr`, V12 checked execution and prepared-
backbone provenance; `refine-002` is its direct child. Both resolve the original
observations and exact literal parameter requests. Neither records experimental
HL. This is positive **ordinary source-family** evidence, not a positive phased
metal admission, FT chemistry result or new refinement.

| Recorded source family | Verified value |
| --- | --- |
| Report SHA-256 | `4221289c6f89b8cf4502dc4523423e146631c1a1d8f6af52504ce27f5a46726f` |
| Registry SHA-256 | `ba86c80e80fa727b7359796d55af1dd1e0d2d569283b86b69262e13a26fc4f76` |
| Original observation SHA-256, both parents and report | `12e384b148c823ac19d37efb2c7dad3e4d2eb69c07b10c5fdb9ea0c6a52a8691` |
| `refine-001` literal parameter SHA-256 | `6ab8f90f5b524c4038833bc895114f5c1da7f5183244184c48109c39b629a213` |
| `refine-002` literal parameter SHA-256 | `bb3c583c3af52f47e497b54c544d4535da359b4946540f8608d6f7e19d9ce583` |
| Experimental HL | Absent; phased admission remains unproved |

Exact local commands and run-anchor provenance remain in A760–A763 and
`a01-ordinary-admission-20261125-02/`. The run/report/registry/model/execution pins
remain unchanged. Read-only process guards prohibit launching a refinement.
The Python 3.12.14/Gemmi 0.7.5 read independently refused a last-bit phosphate-angle
comparison; the coordinating chemistry branch reproduced the difference as
108.74217535393781° versus 108.74217535393782°. Preserve that cross-environment
refusal and its separate Cedar compatibility follow-up. Bare Phenix Python first
lacked `openpyxl`; the successful read uses the established supplemental pure-
Python site directory, retaining native Gemmi first. Alder's older runtime reader
separately refuses the newer V12 source. None of these outcomes is silently
substituted for another environment's qualification.

The saved PDU PHIL retains its **historical DataManager source path**. The exact
bytes establish policy provenance; they are not a portable executable input by
themselves. A receiving child must use the existing file-selector/input owner to
rebind declared, checksummed original files and freeze its own policy. The literal
compositor does not perform path rebasing. No basename lookup, arbitrary path
replacement or reuse of a historical host path as sole authority is allowed.

## Declared source-to-child file selectors

The next bounded mechanism is now qualified without executing a child.
`refinement_parameter_files.rebind_miller_files` accepts the original policy
bytes/checksum and exact source-owner mappings: historical filename, resolved
execution spelling, source checksum and portable source reference. Native PHIL
literal-node translation changes only DataManager Miller-array `file` fields.
All labels, ordering and non-file literals/effective settings remain exact.
Missing/unused/ambiguous mappings, unknown native definitions and unanchored or
conflicting checksums refuse. This adapter neither reads crystallographic inputs
nor establishes parent ancestry; existing owners authenticate those mappings.

A genuine PDU `refine-001` control uses Cedar
`3453a9f89248381503bda0107b7d28fe35a24feb` to validate the ordinary parent, checked
request and original observations. The historical filename comes from the exact
recorded input argument; its resolved path comes from that argument's declared
checksummed reference. Exactly one selector changes. `IMEAN,SIGIMEAN`, `FreeR_flag`
and every other scientific setting remain unchanged. Two conflicting mappings
refuse. Experimental HL remains absent. Source/result policy hashes and portable
context are retained in the compact receipt. Nothing is written into the PDU run.

**Qualification:** 15 source and 15 installed native cases, exact installed replay
of the genuine derivative, and 26 cold checks. The installed relocation control
removes the original synthetic input path and resolves the new copy through the
existing declared-reference owner. It is file-selector qualification, not proof
that the entire run relocates. The owned build/install trees are removed; the
same wheel is reused for the added relocation check. Local evidence is 1.79 MiB.

Two initial native tests used invalid legacy field names and correctly refused;
the final non-Miller-path case uses the existing valid output prefix. An initial
read-only harness blocked CCTBX's lazy hardware-memory query. Preloading the native
Program before that guard corrected the harness; no refinement was launched and
no validation tolerance changed. Evidence and exact commands are under
`branch-artifacts/Alder/a01-parameter-files-20261125-01/`, runners A765–A770.

**Remaining A01 boundary:** assemble the complete child command and all file
references through the existing numbered owner, preserving the admitted source
packet and literal policy derivation. Other PHIL paths and command arguments are
not rebound by this helper. Continue to withhold phased admission without genuine
HL, and receive Cedar's existing prepared/runtime interfaces before ordinary FT
adoption. No second executor, new checkpoint, default callsite or historical
payload change was introduced here.

## Complete command binding, without execution

`refinement_command_binding.bind_command` now consumes the existing checked
request, exact anchored input references, an explicitly admitted returned-model
reference and the saved file-selector derivative. It replays that derivative,
checks its receipt and bytes, and calls the existing ordinary command builder.
The child command uses the returned endpoint rather than replaying the parent's
starting model. It preserves every ordered dictionary/restraint, original data,
Free-R selector/test value, optional separate HL source/quartet and non-file
command argument. Native typed PHIL verifies selector agreement. Additional
arguments, duplicate overrides, hidden policy file dependencies, changed science,
SAflags and unsupported command layouts refuse instead of being guessed.

This Python interface returns argv, ordered resolved paths and a schema-1
`declared-refinement-command-binding-v1` receipt. References own provenance;
absolute argv paths are execution spellings. The source owner must independently
admit parent/endpoint chemistry and original diffraction meaning. The adapter
performs no allocation, file write, process launch or checkpoint selection.
Opaque inherited restraint content stays with its existing source/input owners.
The current executable still requires caller qualification. Supported policies
use ordinary DataManager selectors and separate optional HL; shared-file HL,
legacy selectors, changed scientific recipes and custom command shapes need
separate qualification. There is no new default caller or artifact migration.

Fourteen native source and fourteen installed checks pass under Phenix
2.2.1-6174/Python 3.11.15. They include actual existing numbered-request freezing
without execution and a complete synthetic command rebuilt after the original
input path is removed. Focused neighbouring checks: 34 passed, 2 native skips,
32 deselected and 21 subtests passed. The installed build source and installation
are removed; all NASolve imports resolve inside that temporary installation.

The genuine PDU parent is admitted through the current Cedar reader, then this
Alder adapter prepares a nonexecuted command: **11 ordered inputs, eight restraint
files**, returned model SHA
`a6abf2bb9e2a2281feec4ca4eaa0d1fc7d56644a68a6c8c09fdd010b22c71ece`, original
`IMEAN,SIGIMEAN` and `FreeR_flag`, no experimental HL. Its old starting model SHA
is `d0769bf55a82893a86dd5b1673a189a988bb6c54f2798fe03b234ab8f262c801`.
A tiny generated policy beside the immutable run is removed after capture;
no model/map/data is copied, and original report/registry pins remain unchanged.
The captured command is a planning receipt, not a live executable checkpoint.
This combined reader/adapter control is not an Alder/Cedar branch merge.

Evidence: `branch-artifacts/Alder/a01-command-binding-20261125-01/`, runners
A772–A774. Preserve the expected pre-implementation import failure, the initial
Phenix launcher path failure, and the first native pass's failures: raw untyped
PHIL extraction lost repeated label groups, while two tests expected the wrong
existing-owner exception class. Native typed extraction fixes the production
selector comparison; tests now preserve existing CheckpointError semantics.
No full suite or native refinement ran. Checkout:
`ScienceCheckouts/Hazel/2026-11-25_parameter-protection/command-binding.html`.

**Next A01 boundary:** receive the newer prepared/backbone/runtime interfaces
and introduce the explicitly versioned mixed XYZ/group-B policy under the
existing numbered owner. Compose scoped policy, source admission and continuous
parameter/diffraction observers before a native run; preserve output/process
closure. The new adapter deliberately permits only a file-rebound scientific
policy, so it must not be used to smuggle a changed scope into V11/V12. The FT
private chain still lacks ordinary ancestry. A01 partial; A02 remains gated.

## Explicit reciprocal XYZ/group-B runtime guard

`refinement_mixed_runtime.MixedRuntimeGuard` adds the separate
`native-reciprocal-xyz-group-b-guard-v1` observation contract. It surrounds the
existing native execution owner, reusing `ParameterScope` and
`DiffractionReference` at initialization, enabled macro-stage boundaries and
before/after actual reciprocal XYZ and group-B target calls. It checks exact
compiled selections, fixed atom fields and original merged observations/Free-R/HL.
`finish` must receive the same initialized driver returned by the existing owner.
A caught callback error stays latched; missing completion or changed bindings
cannot yield a successful receipt. Callback sources are pinned for the installed
Phenix 2.2.1-6174 Darwin/arm64 profile. Nested/reused guards refuse. Hook restoration
runs on success, exceptions and interruption; foreign replacement code is reported
rather than overwritten. Summaries retain counters and initial/final receipts,
not one full snapshot per target evaluation.

**Explicit scope:** reciprocal XYZ plus ordered isotropic B groups, fixed Q/f′/f″,
exact merged MLHL data and one process. Real-space/sliced-model refinement is
refused at declaration; it is not silently removed from a requested recipe. The
caller still authenticates source/endpoint and full native runtime, installs the
existing restraint/image and output owners, persists failure evidence and verifies
external process closure. The guard supplies no forces, executor, input discovery,
numbered dispatch or model selection. Its receipt is not a scientific pass.
Historic V11/V12 workers and every existing native payload remain unchanged.

**Qualification:** 17 source and 17 installed controlled-dispatch tests pass,
including protected XYZ/B/Q/f′/f″, Free-R/HL and selection failures, caught-error
latching, interruption, native-hook replacement, dry-versus-fit distinctions and
bounded summary size after 100 target pairs. The dispatch fixtures are synthetic
and exercise the existing scientific checkers; they are not native optimizer
qualification. An installed check separately replaces/restores the actual native
hooks around an intentional failure, without invoking a driver.

One **8.99-second owned native initialization** through the existing frozen
execution and registered-phosphate owners gives three complete model observations,
859 XYZ atoms, 42 B groups and two retained crystal links. Original diffraction/
Free-R/HL and protected atom state match; all hooks restore. The test explicitly
derives `real_space=False` from the retained private FT scope and records that
change. Zero cycles and zero optimizer evaluations; no prior FT fitted result is
requalified, and no ordinary FT ancestry is invented. The outer process stops
successfully. No source model, map or diffraction input is copied or changed.

65 cold checks bind source, loaded modules, installed wheel and final evidence.
Temporary build/install trees are removed; local evidence is about 5.1 MB and the
guard summary is 2,593 bytes. Exact commands and failures are in
`branch-artifacts/Alder/a01-mixed-runtime-guard-20261125-01/`, runners A776–A780.
Checkout: `ScienceCheckouts/Hazel/2026-11-25_parameter-protection/runtime-guard.html`.
No full suite or new fitted endpoint.

### Explicit cell representation and native normalization boundary

`cell_roundoff_ulps=4` opts into `native-reciprocal-xyz-group-b-guard-v2` and
records `unit_cell_roundoff_ulps: 4`. The default zero keeps v1 behavior/receipt.
Only integer 0 or 4 is valid. Finite cell parameters may differ by at most four
times their larger machine ULP; full space-group operators remain exact. This
rule does not change reflection values, indexing, Free-R or HL permissions.
Same-number R3:H/R3:R and materially different cells explicitly refuse.

33 focused tests/15 native skips, 29 source-native and 29 installed-native cases,
19 installed controlled-dispatch cases and actual-hook restoration pass under
Phenix2.2.1-6174. Fresh zero-cycle initialization passes in8.11s. The one-cycle
attempt stops after22.79s during initial bulk-solvent scaling, before optimizer
calls, on the unchanged exact-source observation rule. An additional7.48s passive
diagnostic observes `apply_scale_k1_to_f_obs`: sc=0.003927205514531679, so both
F and sigma multiply254.63398752617874–254.6339875261788. All1151 indices,59 Free
members and HL remain exact; Rwork0.33878222692706655→0.3387822269270665. The native
routine is a normalization, but v2 does not authorize it. No cycle completes.

Failed attempts remain immutable. Source/loaded/wheel, full-operator and external
stop checks are in `a01-mixed-runtime-roundoff-20261125-01/review.json`; diagnostic
receipts in `a01-mixed-runtime-cycle-20261125-04`. Runners A781–A795 and compact
checkout `ScienceCheckouts/Hazel/2026-11-25_parameter-protection/scale-boundary.html`.
No native installation, historical payload or original observation file changes.

### Witnessed native normalization and actual XYZ calls

`witness_native_normalization=True` with explicit `cell_roundoff_ulps=4` selects
`native-reciprocal-xyz-group-b-guard-v3`. Its additional pinned hook observes
`mmtbx.f_model.f_model.manager.apply_scale_k1_to_f_obs`; it does not replace the
normalization algorithm or disable numerical conditioning. The source reference
remains immutable. `NativeScaleWitness` reuses `audit_reflections`, additionally
requiring **exact** division by the observed positive divisor (or the native
0.9–1.1 no-op), exact original flags/HL, unchanged bound index order and invariant
Rwork/Rfree (1e-12 relative/absolute). Only the checked active manager is admitted;
twins refuse. A target's values must equal the last witnessed state exactly.
Changed single observations, unequal F/sigma scaling, stale/unwitnessed states,
changed source/HL, reordered indices and foreign managers refuse. The default
strict v1/v2 observers and their receipts do not change.

The schema-1 guard v3 receipt adds `native_normalization`, with separate
`witnessed-native-common-scale-v1` policy, source/current/order hashes, at most 128
small event records and cumulative numerical multiplier. Live memory holds one
current array capture; no target-by-target snapshots are stored. This is numerical
source continuity, not an f″ calibration or checkpoint/geometry approval.

**Qualification:** 52 focused tests/17 native skips; 38 installed controlled tests;
two source/two installed actual native hook cases and restoration. A fresh 8.19 s
zero-cycle initialization passes. One bounded cycle produces 464 successful XYZ
target observations, 13 model checks and 5 completed stages. It is deliberately
interrupted at 179.39 s near its 180 s bound in native weight-search clash scoring/
Reduce. The saved stack identifies the interruption site, not where all time was
spent. All hooks restore; no process remains in its owned group. Group B and
written output are not reached; no cycle completes. Source F/sigma are unchanged
on disk; one witnessed native multiplier 254.633987526 preserves Rwork and Rfree.
No new endpoint statistics, maps, model selection or f″ result are claimed.

133 cold checks pin exact source/input/wheel/runtime evidence under
`a01-witnessed-normalization-20261125-01/` and cycle05; runners A796–A804.
Checkout `ScienceCheckouts/Hazel/2026-11-25_parameter-protection/normalization-runtime.html`
includes visually reviewed PNG/editable SVG. About 8.1 MB local evidence, temporary
package staging removed. No full suite or generated science files in Git.

**Current boundary (26 November return):** the v3 route now completes a private
one-cycle reciprocal XYZ/group-B fit with exact returned/written state, paired
work-only MLHL maps, restored hooks and process closure. The output replay is
atom-/residual-exact. Its PDB also reproduces the older parameter-scope result;
Rwork 0.3098 and strained/weakly supported phosphate geometry remain unaccepted.
See the [complete evidence](metal-development-handoff.md#current-a01--complete-protected-return-and-paired-maps).
This closes actual execution coverage, not source-bound ordinary receiving.
Command-binding v1 permits only file changes; mixed-policy receiving, real-space
identity and FT ordinary ancestry remain separate. Reuse the existing admission,
command and phase owners; no repeat initialization is required.

The offline downstream audit confirms that the private result is refused by the
existing f″ `_input_bundle`. Keep that boundary. Existing `metal-frozen-fdp-v1`
uses the original anomalous quartet with model-phase-only ML, fixed XYZ/ADP/Q/f′
per point and profiled bulk-solvent/overall scales. External HL survives as source
lineage but is not applied in that worker. Do not feed the geometry's normalized
merged array or map coefficients into the anomalous stage, imply applied HL from
provenance alone, or silently switch phase policy. The existing child-input owner
already verifies derivation from an admitted parent; extend its supported endpoint
only after deliberate mixed/ordinary admission. A scientifically matched phase-
sensitivity comparison remains separate from this source audit.

The subsequent read-only saved-protocol audit confirms optimized XYZ/ADP weights
remain requested in the actual EFF. Native compilation proves unchanged XYZ/B
memberships despite selection-string reformatting. The explicit reciprocal-only,
one-cycle, non-dry declaration is retained. That earlier receipt contains only total runtime/counters and the
interrupted stack; it cannot inherit the time split measured in the later
193-call diagnostic. A fixed-weight control changes the scientific protocol and requires its
own declaration/limits; it cannot substitute for completion of the optimized
recipe. See `saved-protocol-audit.json` in the same evidence directory. No new fit.

## Returned-parent evidence: use the existing owners

The ordinary reader and the metal reader answer different questions. A readable
ordinary ML checkpoint may legitimately have no external HL; a declared B `keep`
policy need not infer donors. Neither is missing evidence for its own policy.
Do not impose the phased metal contract globally or silently turn `keep` into
environmental calibration.

| Required evidence | Existing owner | Boundary |
| --- | --- | --- |
| Ordinary model, observations, ordered restraints, optional phases and exact request/written model | `checkpoints.read_registry` / `inherited_paths`, `refinement_parallelity.validate_checkpoint_execution`; Cedar `refinement_prepared_backbone.validate_trial` for prepared inputs | General ancestry and prepared chemistry; not an implicit metal protected-state certificate. |
| Declared metal/donor identities and recipe bytes | `metal.materialize.verify_hypothesis` | Replays the captured context/recipe/placement; no inferred missing donors. |
| Native and serialized ADP/Q/scattering plus original indexed HL/Free-R | `metal.xyz.verify_xyz` / `audit_result` | Qualified `metal-phased-xyz-v1` individual ADP only; not the mixed group-B control. |
| Refined base/donor B and explicit alternative policy | `metal.environment.calibrate_b` | Required donors and graph membership must resolve for averaging; explicit `keep` remains distinct. |
| Derived frozen-child inputs joined to the ordinary source | `metal.child_inputs.verify_child_inputs` / `_derive` | Already composes supported endpoint replay, exact ordinary root and byte derivation; grants no scientific acceptance. |
| Mixed protected fields and phase/target scope | `ParameterScope`, `DiffractionReference`, `MixedRuntimeGuard` | Complete source-bound records and actual execution checks; not ordinary parent admission on their own. |

**Smallest missing source for the current FT route:** a legitimate ordinary
parent/request reference with approved original HL and exact recipe/donor bindings.
The private FT chain lacks a report/registry; the genuine ordinary PDU control
has no HL. Neither can be relabelled to fill the gap. The subsequent product work
is a versioned mixed-policy binding joining those existing references to complete
runtime/written-state/stopping proof. It is not a one-field generic-reader fix.

Existing negative cases already cover required B policy, unresolved donors,
source/phase tampering and native/serialized state disagreement. A future mixed
ordinary-entry regression must refuse missing required donor, ADP/group or phase
evidence before allocation/launch, including rehashed conflicts, while retaining
valid ordinary ML and explicit `keep`. No new fit or duplicate reader is justified
by this audit. Source/test pins and reviewed owners are retained locally at
`a01-ordinary-record-boundary-20261126-01/review.json`; no tests were rerun.

## Supply an ordinary parent for metal intake

The existing `metal inspect`, `preview` and `build` input owner now refuses a
checkpoint whose observation file differs from the run's recorded original
source (including a different declared path with identical bytes), whose saved
phase source/label order conflicts with approved AutoSol metadata, or whose
records/inputs change during import. It reuses the ordinary source readers; no
new registry, executor or parent schema is introduced. The general registry
reader's historical behavior is unchanged. These checks close the **new metal
import** metadata gaps documented above, not the entire mixed-policy admission.

Ordinary ML with no approved experimental phases remains valid. Legacy absent
observation checksums are not retrospectively verified. Existing hypothesis
replay uses its saved context and retains its historical contract. The new
check compares declared file/metadata ownership; actual indexed Free-R/HL,
`ParameterScope`, original recipe/donor provenance and qualified mixed output
still need their existing scientific/runtime checks.

**What the operator can supply:** an actual ordinary W `AutoMR/run_NNN`
directory, its exact preparation attempt or checkpoint identifier, and that
run's unchanged original reflection and approved AutoSol files. A PDB, a private
`round_001` directory, or an independently copied HL file is insufficient. The
original Free-R flags must remain with the diffraction data; SAflags are not a
substitute. A phase-free parent may be inspected but does not establish phased
FT refinement. No new user action is required merely to read this note.

For an already completed checked preparation, replace the run path and attempt
number below with its recorded values, then use the existing commands one at a
time. The first reads the exact result; the second explicitly publishes that
completed result as the initial ordinary **REVIEW** parent; the third imports it.

```sh
nasolve cif-doctor prepared-result /path/to/dataset/AutoMR/run_001 --attempt 1
```

```sh
nasolve cif-doctor publish-preparation /path/to/dataset/AutoMR/run_001 --attempt 1
```

```sh
nasolve metal inspect /path/to/dataset/AutoMR/run_001 --checkpoint postmr --element Hg
```

Publication cannot replace an existing choice. If a parent is already published,
inspect its exact checkpoint instead of republishing a different result. An
interrupted preparation uses `cif-doctor preparation-status` and the existing
[continuation owner](cif-doctor.md#checked-preparation-and-honest-recovery-c220).
If no source-backed ordinary run exists, start from the original data through
normal MR and checked preparation/AutoSol; do not fabricate reports around the
private fitted model. These steps demonstrate the supported route, not a claim
that a qualified ordinary FT parent is already available.

**Evidence, 26 November:** 11 fail-before regressions; final focused set **206
passed in 15.60 s** (Python 3.12.14, pytest 9.1.1). Positive controls include
phase-free/phased imports, relocation after the old directory is gone, historical
hypothesis replay, and the existing checked-publication fixture feeding metal
intake while retaining REVIEW. That publication fixture stubs its lower chemistry
result; it is not a real FT preparation or numerical HL proof. The actual pinned
FT private ancestor still refuses in normal CLI with exit 2 for its missing run
report; original model/data/phase hashes remain unchanged and no registry is
created. No Phenix/Coot execution, native fit, full suite or scientific acceptance.

Exact commands, logs, source hashes and the unchanged real-source refusal:
`branch-artifacts/Alder/a01-metal-intake-20261126-01/`, runners A843–A844.
The stale temporary test environment lacked pytest; the established workspace
Python ran the checks. A843's unnecessary Gemmi package-metadata lookup failed
after the expected refusal; A844 records the result without that dependency.
Both failures are retained. No dependency installation or raw scientific output
was needed. The compact checkout is
`ScienceCheckouts/Hazel/2026-11-26_metal-intake/index.html`.

## Indexed phase evidence: reuse the numerical owners

The numerical join already belongs to `NativePhasedGuard` (the pinned installed
W252 source reader), followed by `DiffractionReference` and the explicit
`NativeScaleWitness` runtime policy. Do not add another HL parser or infer phase
meaning from matching filenames/labels alone. The source reader checks full
crystal operators/cell, maps to the ASU, explicitly averages Bijvoet amplitudes
when required, and looks up each complete HL quartet by its Miller index. It
requires complete phase coverage of the observation set and retains original
Free-R membership. The exact observation/HL signatures then bind numerical values.

A read-only native-library control on the pinned FT originals reproduces all
**1,151 observations, 59 Free assignments and 1,151 HL quartets** from the retained
reference. Fourteen discriminating cases pass (five accepted, nine refused):

| Controlled change | Existing owner's outcome |
| --- | --- |
| Reverse whole HL source rows, keeping each index/quartet together | Same indexed reference. |
| Reorder all aligned native arrays before binding runtime order | Same reference; permitted initial ordering. |
| Reorder only native HL rows | Refuses array misalignment. |
| Replace one phase index, even with a newly computed signature | Refuses incomplete/different index coverage. |
| Swap quartets between two indices, or A/B within one quartet | Refuses changed phase coefficients. |
| Put the HL array in a different cell | Refuses crystal-frame disagreement. |
| Reorder all arrays after runtime order was bound | Refuses changed native order. |
| Divide F and σ uniformly without a witnessed event | Strict source owner refuses. |
| Exercise a permitted F/σ event while retaining original HL | Witness owner accepts; swapped or scaled HL still refuses. |

The normalization case uses an explicit controlled divisor of 2 and synthetic
invariant R values; it is **not a newly witnessed native scaling event**. Existing
actual-hook/cycle evidence remains separate. The already-qualified four-ULP cell
option is explicit: initial strict controls encountered CCTBX copy roundoff, so
the corrected cases additionally assert the intended phase-specific refusal
reason. No source tolerance or scientific policy changed. The source crystal
check remains independently required; `DiffractionReference` itself does not
encode crystal provenance or ordinary ancestry.

Phenix **2.2.1-6174**, Python **3.11.15**; controlled block **0.84 s**. No refinement,
Fmodel/target calculation, optimizer, model/MTZ write or repeated FT fit. All
original and loaded source/native pins remain exact. This exercises existing
owners; the new ordinary metal importer still performs file/metadata checks,
not this numerical runtime admission. The ordinary parent and versioned mixed
binding remain missing. Symmetry/phase-origin transformations beyond the existing
source reader's ASU mapping are not newly authorized.

Evidence: `branch-artifacts/Alder/a01-phase-index-20261126-02/review.json` and
`cold-review.json`, runner A847. Preserve `a01-phase-index-20261126-01/`: A845
refused an outdated owner-code pin from the pre-roundoff capture; A846 retained
the strict-cell refusal. Current owner hashes are recorded separately from the
historical source capture; no old qualification was relabelled. No product-code
change or full/unit-suite repetition. Checkout:
`ScienceCheckouts/Hazel/2026-11-26_metal-intake/phase-indices.html`.

Before any coupled sugar/phosphate fit, coordinate with the topology owner.
Willow W293's 19-atom B1/B7 derivative check uses a different source: Cedar remains
the sole image-force and complete-parallelity owner. Its namespace/ordinary
preflight and complete packing-capture boundaries remain separate from this FT
phase control. Neither result authorizes a repeated unchanged FT fit.

## Ordered integration steps

1. **Admit a legitimate prepared parent.** Reuse Cedar's `PreparedBackbone`,
   phosphate request, declared-site and numbered-round owners. Retain ordered
   inherited dictionary/restraint inputs, chemistry/terminal decisions, registered
   crystal-image bonds, source REVIEW status and run-context/checksum references.
   A private successful control is not permission to invent parent ancestry.
2. **Bind diffraction and phase sources independently.** Declare original
   anomalous amplitudes/sigmas, original Free-R column/test value and original HL
   quartet. Require indexed coverage, crystal agreement and explicit Bijvoet
   averaging for merged MLHL geometry. SAflags cannot substitute for Free-R.
   Retain exact amplitude/sigma/flag/HL values and actual target use. The current
   dry receipt covers these checks privately; ordinary admission is still open.
3. **Compose one policy under a new version.** Use the existing phase/fixed-
   scattering writer plus the maintained literal compositor. Preserve frozen
   V11/V12 code and every earlier payload digest; introduce a distinct runtime
   policy only when its dependencies and controls are complete. No new executor.
   Fixed anomalous-data refinement and merged MLHL geometry are different
   contracts. Do not weaken one to make the other pass.
4. **Observe throughout the existing owner.** Bind exact initial atoms and
   scattering; check model and diffraction state at initialization/stage/output,
   actual XYZ minimizer flags/parameters and group-B membership/shifts. Preserve
   phase/Free-R/target and registered-link checks. Final state alone cannot prove
   intervening protection. Restore callbacks on failure and success.
5. **Close output and process evidence.** Reuse existing native runtime output
   synchronization and outer process-stopping owner. Match full-precision native
   state before a separate format-aware serialized-model comparison. Never apply
   full-precision guards to rounded PDBs. Retain explicit failure/timeout outputs;
   no checkpoint selection on an incomplete receipt.
6. **Only then connect the scientific endpoint.** Independently qualify geometry,
   maps and fit. Estimate metal B from accepted refined base-only/donor environments
   (not starting model, sugar or backbone), then freeze XYZ/B/Q per f″ trial with
   fixed f′. Preserve ambiguity and human selection. No B=25 default or endpoint
   acceptance follows from this integration.

## Existing owners and reuse boundaries

- `refinement_prepared_backbone`, `refinement_phosphate` and `autorefine` in Cedar
  own parent/input preparation and ordinary dispatch. `cif_phosphate_phase` and
  `cif_refinement_runtime` own the native call, registered links and output state;
  the outer existing runner owns process termination.
- `refinement_parameter_scope`, `refinement_parameter_native`,
  `refinement_parameter_text` and `refinement_parameter_composition` own mixed
  parameter membership and protection. They do not own phases or execution.
- Willow's `topostitch_phased.policy_text` already preserves full-precision
  scattering literals. Its `NativePhasedGuard` independently reads observations,
  flags and HL, but its complete execution contract is coordinate-only/fixed-B.
  Factor/reuse independent source checks under a new mixed policy; never loosen
  or relabel the old guard. Reviewed file SHA-256:
  `2fa0fd29b2ca808e8be4ecfc40d6203ee3ab22ca8e2f8ded1ddcfcf3e3419138`
  at Willow `a8a96c1b40c48baab8c161b5ad17d0de24e5da62`.
- Existing `metal.xyz.audit_phases` and native reflection/phase signatures provide
  indexed capture checks. `metal-phased-xyz-v1` uses individual ADP and retains its
  original protocol; mixed group-B cannot be relabelled as that result.

No branch merge, CLI/campaign activation, full-suite qualification or scientific
selection is implied. Before each next change, inspect the current owner receipts
and branch state; check already-qualified steps rather than rerunning controls.

## Storage and compatibility

Keep one protected policy/scope/source bundle per important geometry parent.
Cheap f″ siblings retain input variables, source links, compact stats and bounded
maps until selection. No cleanup in this contract authorizes deleting immutable
runs or evidence. Paths must use declared anchors plus checksums. Existing
checkpoints and historical runtime bytes remain readable; there is no migration.
Generated crystallographic files and machine-local evidence remain outside Git.
