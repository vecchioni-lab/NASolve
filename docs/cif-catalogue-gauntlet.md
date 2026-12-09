# C666 — Source-restraint repair and staged catalogue cohorts

9 December 2026. **C666**, reserved with Rowan. Q12 catalogue coverage / Q14 error detection. Full-library execution remains held; the first fixed 50-member cohort is now authorized. These are restraint-preparation results, not a OneDep or diffraction-refinement pass.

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
pass ID. The active first pass is `repaired-001`, two threads, one component at
a time, 1800-second between-case window and 2 GiB audit-root allowance. It may
need continuation after that checkpoint; identical completed cases are skipped.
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

## Scripted gauntlet: prepared, not launched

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

The native context serializes successfully without launching a job. Fourteen focused runner tests exercise resumability, duplicate-job prevention, interruption, completed-failure retention, source/result tampering, verified compression, interrupted deletion, relocation of completed results, and disk stopping. A small native runner pilot with interruption/resume and release-catalogue selection remains before the full run. The twenty-panel script used the same existing acquisition owner but is not itself that pilot.

## Validation and evidence

Relative commands below were run from the everyday NASolve checkout; `../NASolve-c96` is the Cedar worktree. Evidence anchor: `NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/`. Original source panel: `NASolve:branch-artifacts/Alder/2026-12-08_du-ginkgo-main/screen-020/`. The new scientific summary is `ScienceCheckouts:Hazel/2026-12-09_du-recovery/report.html`. These are local references, not committed data or a portability claim for native acquisitions.

- Before the guard change, the eight selected new regressions gave **4 failures / 4 passes**; the failures were the DF/5IU curated exemptions (`guard-before.log`).
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../NASolve-c96/src .venv/bin/python -B -m pytest -q -p no:cacheprovider ../NASolve-c96/tests/test_postmr_generation_failure.py ../NASolve-c96/tests/test_cif_generation_input.py`: **63 passed** (`guard-after.log`).
- `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=../NASolve-c96/src .venv/bin/python -B ../NASolve-c96/scripts/run_tests.py chemistry`: **1867 passed, 17 failed, 10 subtests passed** (`chemistry-profile-002.log`). Eleven failures were sandbox process-permission checks; six were the previously documented NARestraints 1.1.3 C5/N1 reader mismatch. Do not report this invocation as a passing profile.
- The four affected process test modules rerun with owned-process access: **210 passed** (`process-tests-unsandboxed.log`). Exact modules: `test_cif_candidate_qualification.py`, `test_cif_candidate_qualification_execution.py`, `test_cif_plane_generation.py`, `test_cif_repair_process.py`; same pytest flags as above.
- Guard, generation-input, gauntlet and furanose-reaction modules with the already qualified 1.2.0 loader: **131 passed** (`focused-final.log`). The additional import root was `/private/tmp/cedar-six-site-restart.54xuEvbR/uy1-dependency/released`, historical provenance only; no user's installation was changed. Its loader SHA256 is `95b094d671e881495f55a56a54950f0c224f643157d0ebafac81daa7bfc67870`. The earlier dependency comparison remains in `NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/ordinary-optout/uy1-dependency/manifest.json`.

No full suite, release/integration validation, new diffraction refinement or OneDep submission. Last full-tested revision is not re-established by this patch; retain the existing integration ledger and run its required gate before integration. Changed runtime: `postmr.py`; new developer runner: `cif_catalogue_gauntlet.py`; tests and documentation only otherwise. New private diagnostic records use `cif-catalogue-gauntlet-v1`; production numbered-run/checkpoint schemas are unchanged. Existing explicit numerical dictionaries retain precedence. Source-only curated inputs may now correctly stop where they previously escaped the guard.

## Resume order

1. Finish and seal cohort 001; keep PDU held and classify new failures against existing Cedar milestones.
2. Make straightforward generic repairs, rerun the same cohort, and retain earlier outcomes. Source-definition/sugar-backbone work already owned by Cedar stays assigned there.
3. A native linked DU preparation/refinement still needs its own acceptance; preserve original Free-R flags and keep DY/DYI intake separate.
4. Only after cohort closure select the next fixed fifty. Keep the full library out of a single unattended discovery run.
