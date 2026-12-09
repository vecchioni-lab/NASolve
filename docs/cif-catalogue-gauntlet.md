# C666 — Source-restraint repair and staged catalogue cohorts

9 December 2026. **C666**, reserved with Rowan. Q12 catalogue coverage / Q14 error detection. Full-library execution remains held; the first fixed 50-member cohort is now authorized. These are restraint-preparation results, not a OneDep or diffraction-refinement pass.

## First fifty completed: scope and remaining work

The sealed `repaired-001` pass completed all **50 records: 38 isolated dictionaries
qualified, 10 review cases, one unavailable selected source (DB), and one explicit
hold (PDU)**. All nineteen repaired members of the original panel qualified again;
DU also qualified. This expands isolated dictionary coverage, not the six prior
construction/ReadySet observations or linked-model/refinement coverage.

| Remaining cases | Saved finding | Existing owner / next acceptance |
|---|---|---|
| MTU, N6G | Both native seeds selected `rna3p`; read-only replay explains every adjusted target. The hydroxyl recipe currently permits only `rna2p`. | Q14/Q12: qualify a versioned hydroxyl observed-state permission and separate literal native reads. Preserve historical single-table and methyl-ether recipes. |
| IG | Four period-zero base torsions appear in the native `dihedral` collection rather than `const_dihedral`; atom tuples, targets and weights match in both seeds. | Q14: qualify collection semantics with positive/negative controls before changing the comparison. Do not alter numerical targets to satisfy the check. |
| 18M | Source declares N3–H and N1=C2 beside C6=O6; it is outside the existing mono-oxo lactam pattern. | Q13/Q12: preserve the declared tautomer and qualify its representation, not an assumed guanine state. |
| 18Q | Source-declared thiophene becomes native aromatic bonds. | Q13/Q12: qualify the C/S ring family; the current neutral five-membered rule covers C/N. |
| 1DP | Deaza fused-ring pattern is outside current purine permission. | Q12/Q13: retain the pre-existing missing-role mapping task and qualify deaza chemistry. Carbon is not a nitrogen alias. |
| 1WA | Charged fused-ring system, source total charge +2. | Q13/Q12: qualify source charge/H and aromatic representation together. |
| 3ZO, XTS | Dioxo purines, each with its own source sugar/backbone. | Q13/Q12: qualify a shared dioxo family against both independent components. |
| XTY | A source-declared six-carbon aromatic ring fused to the dioxo nitrogen ring. | Q13/Q12: qualify that fused system while preserving carbonyls, hydrogens and the C-linked sugar. |
| DB | No source in the selected installed CCD. | Q12: existing C105 availability/mapping gap; no similar-name substitution. |
| PDU | Explicitly held by Simon. | Q06: retain the existing linked/refinement owner. No cohort native job. |

The seven aromatic-representation cases stop before optimization: atom identity,
connectivity and starting coordinates match, but the bond-order conversion is not
covered by an existing permission. These are not demonstrated erroneous source
chemistries. Those were the first-pass review statuses; assigning an owner did not turn them
into repaired or qualified residues. The separate IG follow-up below supersedes
its unresolved status without changing this sealed pass. Hazel retains this cohort's evidence, with
Rowan coordinating the existing Cedar queue. Cohort two is not started.

All **4,156 archive members** verified against their receipts. Expanded native
work occupied **175.1 MiB**; its verified archives occupy **20.2 MiB**, and the
entire cohort including sources, workbook, results and dictionary store occupies
**30.1 MiB**. No expanded completed work directories remain. Reissuing the same
completed command returned in **1.1 s**, started **zero cases**, and left the
entire cohort byte inventory unchanged. A separate 0AD archive was extracted to
a fresh temporary root and reopened with the existing acquisition reader after
its original expanded work directory was absent; all 82 member hashes matched.
This is evidence for that archived readback, not blanket portability of every run.

Frozen inputs and native outputs remain private under
`NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/`. Exact per-component
sources, changed bond orders, native checks, archive hashes and next acceptance
are in `cohort-triage.json`; saved IG/MTU/N6G target readback is in
`cohort-pucker-readback.json`; compression and no-duplicate restart are in
`cohort-verification.json`. Runtime was `08d45c28`; the later `f220cb87` commit
only assigned C666. The report is
`ScienceCheckouts:Hazel/2026-12-09_du-recovery/cohort-001.html`. Earlier panel
reports/manifests are retained unchanged. No new diffraction, OneDep, full suite,
main integration or whole-library qualification is implied.

## Automatic chemistry follow-up: what the exceptions actually require

C666 follow-up, 9 December. Simon asked for the chemical decisions to be automatic
where the existing sources and reviewed policies already settle them. The source
files describe the atoms, bond graph, hydrogens and charge in these cases; a missing
representation rule is not itself evidence that a scientist must choose a new state.
Do not mix the literal-source diagnostic with ordinary prepared-component policy.

**IG is now qualified in a separate follow-up.** Cedar incorrectly classified all
period-zero torsions as constant. The installed Phenix reader routes by torsion
uncertainty: zero ESD gives a zero-weight constant, while positive ESD gives an
active dihedral, including period zero. The generic comparison now follows that
rule while still requiring exact atom tuples, target, weight and periodicity.
No restraint target, source chemical graph or optimizer changed. Four new synthetic
controls include rejection of the wrong collection, changed target and changed
weight. Before the fix, two failed and two passed; the affected four-module set
then passed 202 tests. This also closes the converse error that could accept the
wrong constant collection for a positive-weight declaration.

Reused IG's original candidate and two saved default native reads. Added only the
two missing literal native reads, with Phenix **2.2.1-6174**. The existing paired
qualification passed; no geometry generation or diffraction ran. Thus **39 of the
50 codes now have isolated qualification evidence across the original pass and
this follow-up**; the sealed first pass remains 38/10/1/1. This is not a new complete
50-member run, linked-model validation, automatic adoption or OneDep acceptance.
The follow-up archive verified all 148 members before its expanded work was pruned.

| Case | Decision already available | Automatic work still needed |
|---|---|---|
| DB | Frozen workbook says deoxy-isoguanine, base analogue B, O2/N6, and explicitly calls DB a placeholder. Existing laboratory alias B resolves to IGU; RNA rB resolves to IG. | Add a catalogue-to-reviewed-source bridge with both identities and source hash recorded. Reuse checked IGU generation/qualification; never merely rename the historically problematic raw dictionary. Small integration task, not a new molecular identity decision. |
| 1WA | Ordinary preparation already applies the reviewed `preferred-DZ-DP-v1` conversion 1WA → DP. It deliberately changes the source +2/protonation/bond-order state to the lab's preferred DP state; this is not an alias. | Exercise that existing preparation path separately from literal 1WA. Do not claim raw 1WA passed or that this screen closed DP construction/refinement limitations. No new chemical choice is needed for the already reviewed lab policy. |
| MTU, N6G | Both saved seeds select installed `rna3p`; every adjustment is explained. Their hydroxyl chemistry is already known. | Qualify a versioned hydroxyl observed-state permission and the missing literal reads. Reuse the existing RNA machinery, retaining historical `rna2p` and methyl-ether recipes. Small/moderate extension, not an ad hoc target correction. |
| 18Q | Declared thiophene ring contains C/S. | Extend the source-bound five-membered aromatic-family check beyond its current C/N scope, with controls retaining sulfur valence and substituents. |
| 3ZO, XTS | Declared dioxopurine graphs and H states. | One checked dioxopurine representation family, qualified against both independent sugar/backbone sources. |
| 18M | Declared N3–H, N1=C2 and C6=O6 state. | Recognize this specified tautomer without substituting the usual N1–H guanine pattern. No pH inference. |
| 1DP, XTY | Declared deaza and fused C-linked graphs. | Extend representation checks, then handle source-to-NARestraints role disagreements separately. A source carbon replacing N cannot retain nitrogen donor/acceptor behavior. Dictionary qualification alone cannot close pairing/construction support. |
| PDU | Explicit existing hold. | Remains Q06; no new native job. |

The DB workbook note is `placeholder: IGU wrong in pdb`. The selected IGU source
hash is `1ddaaef74adafd0e989679ec9cf2197d7a8590002c472f8d6b764f52202e3a8f`, matching
the earlier reviewed source. This establishes the intended identity/available
source, not sound numerical targets in an unprocessed supplier file. Follow
[the IGU preparation evidence](native-modified-pair-live-validation.md) and the
existing checked dictionary-acquisition owner. The 1WA conversion is implemented
in `component_normalization.py` and documented in
[preferred-component preparation](modified-component-preparation.md#standing-preferred-component-preparation-p2).

Next bounded order: qualify the hydroxyl permission; bridge DB to its existing
reviewed route and distinguish preferred-component outcomes in the diagnostic;
then add source-preserving ring-family coverage with negative controls. Retain
1DP/XTY pairing-role work under Q12 and PDU under Q06. These remaining changes
are scoped, not implemented by this checkpoint. No second cohort or full-library
run has started. Rowan retains coordination and has no competing Cedar edit.

Private evidence: `NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/automatic-followup-001/`
contains the separate native result/archive; `ig_followup.py` is its reproduction
method. The native classification authority is the installed
`mmtbx/monomer_library/pdb_interpretation.py`, SHA-256
`6b9c8ad96e521b933d4bf02c626598378efe731542d4e34b8433b1af1e3c3235`.
The comparison changes qualification behavior only: no schema migration, no
rewriting old receipts and no source-identity substitution. New diagnostic passes
must use a new pass ID after this runtime change. Scientific files remain private.

### IG follow-up validation

The affected native-classification tests passed 202 cases (`ig-torsion-green.log`).
The final existing **chemistry** profile passed **1,884 tests and 10 subtests in
393.13 s**, with the already qualified NARestraints 1.2.0 loader and native worker
visibility. No full suite was run. Its selection is the existing
`scripts.run_tests.select_paths(['chemistry'])`; no profile or test selector changed.
From the Cedar root, using the existing Python environment and qualified loader:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="src:$NARESTRAINTS_120_ROOT" "$NASOLVE_TEST_PYTHON" -B - <<'PY'
import pytest
from scripts.run_tests import select_paths
raise SystemExit(pytest.main(['-q', '-p', 'no:cacheprovider', *select_paths(['chemistry'])]))
PY
```

The private `ig-chemistry-profile.log` and follow-up methods record the exact
interpreter/loader roots used. The convenience `scripts/run_tests.py` launcher
replaces `PYTHONPATH`; importing its unchanged selector in this process preserves
the independently qualified loader without changing the user's installation.
The source-classification regression alone uses
`tests/test_cif_native_usability_representation.py -k positive_esd_zero_period`:
it failed before the fix (2 failed / 2 passed) and passes in both reported green sets.
The native follow-up command, from the everyday NASolve root, was:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../NASolve-c96/src .venv/bin/python -B branch-artifacts/Alder/2026-12-09_du-recovery/ig_followup.py
```

That script creates a new follow-up directory and deliberately refuses to overwrite
it. Its two fresh literal reads completed; archived default reads are explicitly
marked reused. No native process remains. The last recorded unfiltered full-tested
Cedar revision stays `70ce85721bf5050c4e48cbeba5d3f3c78c73d5f6`; it is historical
and does not validate these changes. Branch integration still needs the full suite.

## Follow-up repair checkpoint and staged cohorts

9 December follow-up: all eight targeted non-PDU cases now qualify in isolation.
The fixed panel has **19 qualified dictionaries, with PDU held under Q06**. Six
of those nineteen also completed the original W construction/ReadySet checks;
this is not nineteen linked/refined-model passes. DU separately qualifies too.
The initial refusal table below is retained as the before-state.

- TAF/UFT/URX: existing source-bound connected-heavy-atom ordering recovered
  the failed builder output. No chemical graph or target was edited by hand.
- OHU/5EJ: fixed a generic recovery-selection bug. The exception prints bond
  length to two decimals and the table to three; overlap of their rounding
  intervals includes the observed 0.005 Å difference. The check still requires
  every declared source bond, one unique extra heavy bond, and no competing
  source row within the rounding interval. Both repaired dictionaries qualified.
- 5BU/OMU: source-declared RNA requires the existing installed pucker-table
  permission and separate literal-source/native-overlay qualifications. The
  isolated diagnostic now selects that permission from the actual hydroxyl or
  methoxy graph, never the residue name. No blind target substitution is used.
- 2ST: its ideal coordinate columns are all unknown and explicitly flagged
  missing, while the model-coordinate family is complete. A generic reader
  correction uses that whole family as a starting seed, not independent ideal
  geometry. Partial, nonfinite or unflagged unknown ideal families still refuse.
  The independent stereo/control reader agrees. After generation exposed an
  extra unlisted bond, the actual diagnostic's automatic recovery succeeded.
- PDU: explicitly parked by Simon. The prior stopped attempt remains preserved.

Ordinary checked `source-preserving-v2` preparation already selects source RNA
chemistry and connected-order recovery. These fixes serve that existing route;
they do not change global preparation defaults or declare new polymer support.
The new gauntlet now exercises those applicable repair paths automatically. No
user should hand-edit the residue's bond lengths to reproduce these results.

Validation: the two new defect families first produced **3 failures / 8 passes**
(`repair-red.log`); the input/rounding/stereo focused set then passed **133 tests**
(`repair-green.log`). The final affected acquisition, ordinary preparation, RNA,
guard, coordinate and diagnostic modules passed **345 tests in 45.97 s**, using
the already pinned NARestraints 1.2.0 loader and native worker visibility
(`repair-focused-final.log`). The later explicit cohort-hold tests passed
**21 tests** (`cohort-tests.log`). Exact command history is retained in the
local scripts/logs; no full suite or integration claim. The attempted recovery
with SDK version label `2.2.1` instead of the original `2.2.1-6174` was correctly
rejected before native work (`recovery-002`); the subsequent run retained the
original exact consumer label and binary/source pins. No identity check was relaxed.

### Cohort work order

Simon authorized the first smaller cohort after the repairs. The first **50**
are fixed before outcomes: original twenty + DU + twenty-nine additional codes
selected round-robin across sorted ordinary DNA/RNA base-analogue groups from
NARestraints 1.2.0. The original twenty source hashes are unchanged. Exact list
and selection receipt: `NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/cohort-001/cohort.json`.
PDU has an explicit owner/milestone/reason in that frozen plan. The earlier
599-code 1.1.3 plan remains unused. No full-library pass is authorized here.

Run the same cohort, classify causes, make generic bounded repairs and retest
that cohort. Completed cohorts remain regression controls for later shared
changes. A cohort closes with qualified results **plus explicitly assigned
Cedar exceptions**, not an inflated pass count. New regressions block closure;
already-owned Q06/Q07/Q09–Q14 work is returned to its owner with source-bound
receipts rather than duplicated. Do not force every unsupported sugar/backbone
through a native pass or quietly change a source definition. Keep dictionary,
linked construction and diffraction evidence as separate columns.

The runner's `plan --holds FILE.json` accepts a code-to-record mapping with
`owner`, `milestone` and `reason`. A held case is recorded as `HELD`, launches no
native job and remains visible in counts. Changing the plan requires a new
pass ID. The completed first pass is `repaired-001`, two threads, one component at
a time, 1800-second between-case window and 2 GiB audit-root allowance. Identical completed cases are skipped; all fifty records completed within this pass.
The first-pass outcome/report must be sealed before selecting cohort two.

## Initial protection checkpoint

Checked PostMR previously exempted source-only components with curated names from its generated-restraint admission check. It now applies the same check to all source-only components, including DF and 5IU. It refuses generated aromatic bonds or sufficiently tight planes that conflict with declared tetrahedral centres. The input dictionary is never rewritten by this check. Explicit numerical-input precedence is preserved. There is no DU-specific target, automatic new chemistry repair, change to the default preparation recipe, or main-branch delivery in this checkpoint.

DU's exact source separately passed the existing explicit `source-preserving-v2` component-acquisition machinery with Phenix 2.2.1-6174. Its rebuilt dictionary has no detected source-stereocentre conflicts. The C3′–C4′ target is 1.560 Å instead of the demonstrated bad raw target of 1.302 Å; the independent Coot/CCP4 reference is 1.528 Å. This does not establish that every numerical target is optimal. Linked delivery, ordinary refinement and a new OneDep validation remain separate acceptance gates. Use the supported `cif-doctor prepare-run --dictionary-input-policy source-preserving-v2` route for that next experiment; do not silently replace an old numbered run.

## Frozen twenty-component repeat

The unchanged panel/source bytes from 8 December were repeated using checked source-preserving generation, isolated native reads, and fresh A:12 W-frame Coot construction/ReadySet delivery where the original ordinary construction route supported it. No diffraction refinement was run. Phenix 2.2.1-6174; Coot 1.3.3. The saved script, commands and per-case logs are the execution evidence.

| Stage reached | Components | Count |
|---|---|---:|
| Constructed and delivered, without detected DU-type contradictions | 5HU, UFP, UCL, 5IU, 5DB, DF | 6 |
| Isolated dictionary qualified; polymer placement not tested | UF2, ATL, TLN, T49, 125 | 5 |
| Native builder stopped | OHU, 5EJ, TAF, UFT, URX | 5 |
| Native effective table mismatch (`rna2p`) | 5BU, OMU | 2 |
| Interrupted/ownership-inconclusive | PDU | 1 |
| No usable source coordinates | 2ST | 1 |

UFP was already the sound control; therefore these eleven passes include ten previously affected cases. Do not call all eleven newly repaired or twenty linked mutations. The original raw panel had eighteen affected of nineteen assessable cases. Results here concern one fixed source/recipe/consumer context, not all variants of these residues.

All five builder refusals report an excessively long bond during generation. Existing connected-order recovery recognizes a qualified retry basis for TAF, UFT and URX, **not** OHU or 5EJ. That recovery has not been executed in this checkpoint. Do not infer that OMU's refusal invalidates Cedar's earlier qualified RNA-pucker-aware OMU recipe. Reuse that owner's permissions/recipe rather than relax the literal native-table comparison.

PDU timed out under a sandbox that prevented worker-state checks. A subsequent unsandboxed read proves `STOPPED_UNFINISHED` and available for a bounded explicit retry; no panel worker remains active. This is an inconclusive execution, not evidence that PDU chemistry fails. Keep the first attempt intact. The panel took 733 s and currently retains approximately 56 MB expanded evidence plus 2.4 MB dictionary store. DU's separate acquisition took 24.5 s.

## Diagnostic runner and the unused full-catalogue plan

`python -m nasolve.cif_catalogue_gauntlet` is a developer diagnostic for isolated dictionaries. It does not construct every sugar, choose linked chemistry, run refinement, or expand Q07/Q09–Q12 support. The plan freezes the installed NARestraints workbook and selected component sources with checksums; catalogue rows sharing one component code remain recorded. Today's saved plan has 618 rows / 599 distinct codes from the installed 1.1.3 package. The package is unchanged. Before a full run, explicitly choose and freeze the current 1.2.0 catalogue in a new plan if that is the intended release; do not relabel the existing plan.

A pass runs one component at a time, defaults to two numerical threads, has native stage deadlines, stops between components at the wall-time/case/disk limits, and stops immediately on unresolved worker ownership. The wall-time allowance is not a hard outer kill: an already-started bounded component can finish after it. Identical completed cases are read back rather than rerun. An interrupted case resumes only through the existing stopped-process and attempt-budget checks. After code/native recipe changes, choose a new pass ID. The pass binds source, code and native producer/consumer context.

Closing a laptop does not make the computation run during sleep. Reissue the same command after waking; the runner preserves completed work and checks the unfinished attempt before proceeding. This is a restartable CLI, not an installed background service. Process visibility must permit the existing owned-worker checks; do not run native qualification inside a sandbox that blocks them.

Completed case evidence is compressed into a ZIP with every member checked before only that case's expanded work tree is pruned. Sources, compact results and the qualified dictionary store remain. Blocked/interrupted work is not pruned. Default total audit-root allowance is 2 GiB, with a 2 GiB free-disk floor, both checked between cases. Do not claim a strict peak-disk bound within one native case. No scientific inputs or native outputs are committed.

From an appropriate Cedar Python environment, after review (replace placeholders with explicit paths):

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m nasolve.cif_catalogue_gauntlet plan /absolute/private/audit --phenix-root /absolute/phenix
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m nasolve.cif_catalogue_gauntlet run /absolute/private/audit --pass-id cedar-revision --phenix-root /absolute/phenix --threads 2 --seconds 3600 --max-disk-mb 2048
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m nasolve.cif_catalogue_gauntlet status /absolute/private/audit --pass-id cedar-revision
```

The native context serializes successfully without launching a job. The runner's focused tests exercise resumability, duplicate-job prevention, interruption, completed-failure retention, source/result tampering, verified compression, interrupted deletion, relocation of completed results, and disk stopping. The first fifty now exercise native generation, recovery, qualification, compression and completed-pass restart. An actual interrupted native cohort/restart remains to be demonstrated; focused process tests cover the ownership rules. The full library remains held.

## Validation and evidence

Relative commands below were run from the everyday NASolve checkout; `../NASolve-c96` is the Cedar worktree. Evidence anchor: `NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/`. Original source panel: `NASolve:branch-artifacts/Alder/2026-12-08_du-ginkgo-main/screen-020/`. The new scientific summary is `ScienceCheckouts:Hazel/2026-12-09_du-recovery/report.html`. These are local references, not committed data or a portability claim for native acquisitions.

- Before the guard change, the eight selected new regressions gave **4 failures / 4 passes**; the failures were the DF/5IU curated exemptions (`guard-before.log`).
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../NASolve-c96/src .venv/bin/python -B -m pytest -q -p no:cacheprovider ../NASolve-c96/tests/test_postmr_generation_failure.py ../NASolve-c96/tests/test_cif_generation_input.py`: **63 passed** (`guard-after.log`).
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../NASolve-c96/src .venv/bin/python -B ../NASolve-c96/scripts/run_tests.py chemistry`: **1867 passed, 17 failed, 10 subtests passed** (`chemistry-profile-002.log`). Eleven failures were sandbox process-permission checks; six were the previously documented NARestraints 1.1.3 C5/N1 reader mismatch. Do not report this invocation as a passing profile.
- The four affected process test modules rerun with owned-process access: **210 passed** (`process-tests-unsandboxed.log`). Exact modules: `test_cif_candidate_qualification.py`, `test_cif_candidate_qualification_execution.py`, `test_cif_plane_generation.py`, `test_cif_repair_process.py`; same pytest flags as above.
- Guard, generation-input, gauntlet and furanose-reaction modules with the already qualified 1.2.0 loader: **131 passed** (`focused-final.log`). The additional import root was `/private/tmp/cedar-six-site-restart.54xuEvbR/uy1-dependency/released`, historical provenance only; no user's installation was changed. Its loader SHA256 is `95b094d671e881495f55a56a54950f0c224f643157d0ebafac81daa7bfc67870`. The earlier dependency comparison remains in `NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/ordinary-optout/uy1-dependency/manifest.json`.

No full suite, release/integration validation, new diffraction refinement or OneDep submission. The last recorded unfiltered Cedar pass is `70ce85721bf5050c4e48cbeba5d3f3c78c73d5f6`: 13,565 tests and 321 subtests with the NARestraints review wheel, two opt-in native modules skipped (7 December handoff). It does not validate these later changes. Changed production modules: `postmr.py`, `cif_connected_atom_order.py`, `cif_numerical_recovery.py` and `cif_stereochemistry_audit.py`; new developer runner: `cif_catalogue_gauntlet.py`; corresponding tests and documentation. Run the required integration gate before release. New private diagnostic records use `cif-catalogue-gauntlet-v1`; production numbered-run/checkpoint schemas are unchanged. Existing explicit numerical dictionaries retain precedence. Source-only curated inputs may now correctly stop where they previously escaped the guard.

### Exact affected-test commands

Run from the everyday checkout, using the already qualified dependency root
identified above (historical local provenance, not an installation command):

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../NASolve-c96/src:/private/tmp/cedar-six-site-restart.54xuEvbR/uy1-dependency/released .venv/bin/python -B -m pytest -q -p no:cacheprovider ../NASolve-c96/tests/test_cif_numerical_recovery.py ../NASolve-c96/tests/test_cif_connected_atom_order.py ../NASolve-c96/tests/test_cif_generation_input.py ../NASolve-c96/tests/test_cif_stereochemistry_audit.py ../NASolve-c96/tests/test_cif_catalogue_gauntlet.py ../NASolve-c96/tests/test_cif_rna_pucker.py ../NASolve-c96/tests/test_cif_acquisition_attempt.py ../NASolve-c96/tests/test_cif_ordinary_postmr.py ../NASolve-c96/tests/test_postmr_generation_failure.py
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../NASolve-c96/src .venv/bin/python -B -m pytest -q -p no:cacheprovider ../NASolve-c96/tests/test_cif_catalogue_gauntlet.py
```

The first command requires owned-process visibility and passed 345 tests. The
second passed 21 tests after explicit cohort holds were added. Do not rerun them
for this documentation-only outcome record; earlier logs are preserved.

## Resume order

1. Cohort 001 is sealed. Start with the bounded MTU/N6G hydroxyl-pucker permission and IG torsion-collection qualification, using the saved readback rather than repeating diagnosis.
2. Make generic repairs in a new pass, rerun this same fixed cohort, and retain earlier outcomes. The seven chemical-representation cases and DB remain with Q12/Q13; PDU remains Q06. Do not change a source to inflate coverage.
3. A native linked DU preparation/refinement still needs its own acceptance; preserve original Free-R flags and keep DY/DYI intake separate.
4. Only after cohort closure select the next fixed fifty. Keep the full library out of a single unattended discovery run.
