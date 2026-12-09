# C666 — Source-restraint repair and staged catalogue cohorts

9 December 2026. Q12 catalogue coverage / Q14 error detection. Hazel owns this
bounded diagnostic; Rowan coordinates Cedar. The aim is to generate usable
restraints from declared chemical sources without hand-editing each nucleotide.
These are **isolated dictionary checks**, not OneDep or diffraction acceptance.

## Current result

| Checkpoint | Qualified | Remaining | Interpretation |
|---|---:|---|---|
| Original fixed twenty | 19 | PDU held | Six also completed W construction/ReadySet; not nineteen linked passes. DU separately qualifies. |
| Original literal fifty, sealed | 38 | 10 review, DB source unavailable, PDU held | Original bytes/results unchanged. |
| Repaired fifty, reviewed preparation | 44 | 5 review, PDU held | 41 unchanged component identities and 3 explicit prepared identities. |
| Independent next fifty, partial | 6 | 1 blocked, 37 pending, 6 review | New codes fixed before outcomes; previous prepared identities excluded. |

The new first-fifty plan deliberately exercises **DB → IGU, 1WA → DP and
1W5 → DZ**. DB is the workbook's deoxy-isoguanine placeholder. The other two are
the existing reviewed `preferred-DZ-DP-v1` preparation, including a different
chemical state for DP. Raw 1WA remains an unresolved source representation;
substituting its reviewed prepared state is not repairing its raw source.
The screen qualifies the selected target dictionaries, not the model-coordinate
conversion itself. User input `DB` now resolves to IGU just as the existing `B`
alias does; source CIFs and completed model files are not renamed.

Both cohorts use the frozen NARestraints **1.2.0** workbook and Phenix
**2.2.1-6174**. No user's installed package or main checkout changed. The older
599-code 1.1.3 plan remains unused; no whole-library batch was run.

## What was repaired

Earlier C666 generic repairs cover the source-only curated-name exemption,
complete model-coordinate fallback when ideal coordinates are explicitly wholly
absent, connected-order recovery across native print precisions, and torsion
classification by uncertainty rather than period. Those controls and their
before/after results are retained in Git at `1fe5a9c1` and the immutable local
reports `report.html`, `after-repairs.html`, `cohort-001.html` and
`automatic-followup.html` under the same science-checkout folder. Their negative
results are evidence, not current instructions or permission to repeat the work.

Three chemical/identity cycles and one execution-boundary repair are now implemented:

1. **Source hydroxyl ribose.** MTU and N6G selected the installed 3′-endo table.
   Their adjustments were already explained in saved evidence. The new
   `source-ribose-hydroxyl-observed-puckers-v1` permission pins both installed
   tables and binds each seed to its actual choice. Two default reads and two
   separate literal-dictionary reads must agree with their own exact numerical
   targets and all unchanged chemistry. The separate qualification is
   `cif-isolated-hydroxyl-native-and-literal-puckers-v1`. Historical single-table
   and methyl-ether receipts retain their original permissions; missing or
   changed tables and incompatible chemical graphs still refuse.
2. **Declared thiophene.** A separately versioned
   `cif-source-declared-neutral-thiophene-aromatic-v1` rule permits only a complete
   declared neutral C4S five-ring: divalent sulfur, two localized C=C bonds,
   unchanged H/charge/stereo and single-bridge substituents. Partial conversion,
   changed sulfur valence, extra sulfur/nitrogen, exocyclic order changes or
   missing declarations refuse. Existing source selection dispatches this rule;
   it is not keyed to 18Q's name. Actual 18Q generation/native qualification passes.
3. **Catalogue/preparation bridge.** Opt-in `plan --reviewed-preparation`
   preserves the catalogue code, selected prepared code, policy and source hash.
   DB must match the workbook's explicit deoxy-isoguanine identity before IGU
   selection. 1WA/1W5 use the existing preferred-component owner. Ordinary user
   aliases are not applied indiscriminately to CCD rows: literal RNA C stays C.
   The default diagnostic remains literal source selection.
4. **Qualification preflight.** Isolated control-model serialization and pinned
   RNA table reads now precede output creation. Source bytes are checked again
   before freezing inputs. 31M's unsupported `H5`-backtick atom name still refuses;
   this repair prevents a fresh ownerless output, not a chemistry waiver or atom
   rename. A saved-input preflight check launched zero native jobs, created no
   directory and left all retained 31M files unchanged. Its old blocked attempt
   is not rewritten, pruned or retried.

All repairs are automatic within these checked families. Merely assigning an
unsupported family to a milestone does not make it repaired. Source chemistry,
generated numerical restraint quality, polymer construction and refinement are
separate acceptance gates. PDU remains explicitly parked under Q06.

## Open problem list

| Components | Saved finding | Existing owner | Next acceptance |
|---|---|---|---|
| 18M | Declared N3–H / 6-oxo tautomer outside the permitted ring family | Q13 / Q12 | Qualify the declared tautomer with exact H/charge and native controls; do not replace it with a different guanine state. |
| 1DP | Deaza ring and separate pairing-role disagreement | Q12 / Q13 | Qualify the source ring, then audit carbon versus nitrogen pairing roles separately. |
| 3ZO | Dioxo purine representation | Q13 / Q12 | Qualify one generic dioxo family against distinct sources, preserving both carbonyls, hydrogens and each sugar/backbone. |
| PDU | Explicitly parked; no native cohort job | Q06 | Retain the existing linked/refinement investigation; no duplicate cohort repair. |
| XTS | Dioxo purine representation | Q13 / Q12 | Qualify one generic dioxo family against distinct sources, preserving both carbonyls, hydrogens and each sugar/backbone. |
| XTY | Fused carbon/dioxo ring and separate C-linked pairing-role work | Q13 / Q12 | Preserve source carbonyls, H and C-linked sugar while qualifying the ring; do not infer pairing support from a dictionary pass. |
| 0R8 | Builder reached the 180-second deadline | Q14 / Q12 | One separately bounded longer execution may establish whether the retained source can finish; this is not a demonstrated chemistry error. |
| 1SC | Source declares fixed P hand; generated P restraint says both | Q13 / Q07 sulfur owner | Use source-defined phosphorus hand and the existing sulfur-restraint owner to qualify a signed term. Coordinates preserve hand; small angle notes did not cause this refusal. |
| 2JU | Fused carbon aromatic representation is outside the permitted families | Q13 / Q12 | Qualify complete source-declared fused aromatic systems with unchanged H/charge/substituents and negative controls. |
| 2JV | Fused carbon aromatic representation is outside the permitted families | Q13 / Q12 | Qualify complete source-declared fused aromatic systems with unchanged H/charge/substituents and negative controls. |
| 2LA | Deaza/fused heterocycle representation is outside the permitted families | Q13 / Q12 | Qualify the source-declared heterocycle without substituting ordinary purine nitrogen identities. |
| 2SA | Two ideal H coordinates missing; complete model coordinates available | Q14 / Q12 | Consider a versioned whole-family fallback for explicit missing-ideal flag Y plus incomplete ideal coordinates. Preserve the old refusal and prohibit mixed coordinate families. |
| 31M | Unsupported H5` control-PDB atom name; old partial qualification lacks owner record | Q14 execution / Q12 format support | Preflight now refuses before output creation. Preserve the old blocked attempt; qualify source-faithful atom-name transport separately before a fresh request. No renaming or chemistry pass is inferred. |

The machine-readable list retains each code, source/result hashes and archive
references at `NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/cycles-001/problem-list.json`.
The first cohort's 1DP/XTY pairing-role discrepancies remain separate from
dictionary representation: a deaza carbon cannot inherit nitrogen donor/acceptor
behavior. Source-defined tautomers do not require a new human chemistry choice
merely because the current representation family is incomplete.

## Methods, execution bounds and storage

The developer command `python -m nasolve.cif_catalogue_gauntlet` freezes selected
catalogue rows and exact component sources, then uses existing source-preserving
generation, connected-order recovery and independent native qualification. One
component runs at a time with two numerical threads; native stages have their own
deadlines. Wall-time/case/disk limits are checked between components, so an active
bounded case may finish after the outer window. Unknown process ownership blocks
continuation. The diagnostic never constructs an unsupported polymer or submits
deposition data as a side effect.

After a completed result, every ZIP member is hashed and verified before only
that case's expanded work tree is removed. Sources, compact results, failed
evidence and qualified dictionaries remain. Completed cases in the two new cohorts compress
231.6 MiB of expanded native work into
**26.2 MiB**, with **5,240 members verified**. All completed expanded
work is absent. The blocked 31M attempt remains expanded and inventoried.
The second cohort is **partial: 13 attempted, 37 unrun**. The 1 GiB root allowance
and 2 GiB free-disk floor are checked
between cases; they are not strict peak-memory or peak-disk guarantees.

Closing a laptop does not run computation during sleep. Reissue the same command
after waking: completed cases are read back and unfinished attempts go through
existing process-stop checks. This is a restartable CLI, not an installed service.
The new prepared fifty also reopened in 1.2 s with zero jobs and all 426 files
unchanged. The original completed fifty's prior 1.1 s restart launched no cases;
its original relocated 0AD capsule reopened after expanded work was
gone. An actual interrupted native-cohort restart remains a separate demonstration.

Use a new pass ID after runtime, source or native recipe changes. The pass binds
the runtime and native producer/consumer. New prepared plans carry
`input_mode=reviewed-preparation-v1` and optional per-row `prepared_component` /
`identity_policy`; old plans and receipts are not migrated. Older code does not
qualify the new permissions. No production numbered-run/checkpoint schema changed.

## Focused validation

- Hydroxyl permission: new regression cases failed before the extension;
  the affected set passed **394 tests**. Actual MTU/N6G each completed four native
  reads; their independent capsules verify all 117 members each.
- Thiophene: both positive controls failed before the rule. The ring/input
  set passed **144 tests**, including rejection controls. Actual 18Q passed and
  its 120-member capsule verified. An early synthetic fixture with coincident
  coordinates was corrected; the numerical-degeneracy guard was not relaxed.
- Preparation identities: three regressions failed before the change, then
  **32 catalogue/alias tests passed**. Actual IGU/DP acquisitions both passed;
  their two capsules contain 164 verified members in total.
- Before the fourth, execution-only fix, existing chemistry selection plus new ring/catalogue/alias regressions:
  **1936 passed, 10 subtests passed in 426.64s (0:07:06)**.
- Six affected preparation/acquisition caller modules outside that profile:
  **322 passed in 761.31s (0:12:41)**.
- After the preflight fix: **159 qualification/ownership/pucker tests passed**;
  **59 passed in 51.64s** enclosing acquisition tests.
  The two input-format regressions fail before the change. An intermediate run
  exposed deadline-test instrumentation tied to the old file-writing function;
  it now delays the serialization boundary and still asserts no late native job.
  The saved 31M proof is preflight only, not a native qualification.

Exact commands, log hashes and runtime hash are in the private
`cycles-001/validation.json` and `cycle4-validation.json`. The native cohort
receipts bind runtime `19508de2d93c`; the final preflight code binds
`e44a654052c5`. Those are distinct contexts, not inherited native results. Source patches and
regression modules are in
`cycles-001/source-state/` and `source-state-004/`. The focused commands used `PYTHONDONTWRITEBYTECODE=1`
and `PYTHONPATH=src` plus a regular-file copy of the already-qualified NARestraints
1.2.0 loader. Every copied file matches its original bytes. Three intermediate
caller failures correctly rejected that loader's old symlinked builder; using
verified regular files resolved the environment issue without weakening checks.
The selected profile and its test-selection code did not change.

No full suite was requested or run. The last historical unfiltered Cedar pass is
`70ce85721bf5050c4e48cbeba5d3f3c78c73d5f6`: 13,565 tests and 321 subtests, with two
opt-in native modules skipped. That revision does not validate this later patch;
integration/release still requires its own full gate. No new Coot, diffraction,
OneDep or model-coordinate acceptance was attempted in these cycles.

Changed owners: RNA pucker acquisition/qualification and its store/site readers;
source ring-representation selection; explicit residue aliases; the developer
catalogue runner; isolated-qualification preflight; corresponding regressions and these maintained documents.
Scientific inputs/native outputs remain private and deliberately excluded from Git.
Report: `ScienceCheckouts:Hazel/2026-12-09_du-recovery/cycles-001.html`.

## Resume order

1. Read the compact problem list and exact saved source/native evidence before
   diagnosing a refusal again. Preserve earlier pass IDs and receipts.
2. Choose one generic family repair with positive/negative controls. Reuse the
   appropriate Cedar Q12/Q13/Q14 owner; retain Q06's PDU hold.
3. Do not reopen `screen-001` using changed runtime or overwrite its 31M result.
   Finish source-faithful control-name transport or explicitly defer 31M; freeze
   a continuation of the 37 pending codes under a fresh pass/context. Reuse the
   twelve completed capsules as prior evidence, not as receipts for a new runtime.
   Repeat native chemistry only where a relevant change needs it.
4. Keep linked DU construction/refinement/OneDep as a separate acceptance step,
   preserving original Free-R flags and DY/DYI chemical intake. Isolated coverage
   cannot replace this model-level test.
