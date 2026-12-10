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
| Independent next fifty, accounted for | 34 | 16 review | Original 12 completed entries + fresh 31M qualification + 37-entry continuation; original receipts retained. |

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

Three chemical/identity cycles and two execution/transport repairs are now implemented:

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
   before freezing inputs. At `c29917de`, 31M's backtick atom name still refused
   cleanly: zero native jobs and no new directory. That preflight evidence and
   its older blocked attempt remain unchanged.
5. **Literal atom-name transport.** The source's `H5` followed by a backtick is
   preserved in its four-column PDB field, matching the native writer's own
   saved output. No alias, prime conversion or chemical change is applied.
   Four new transport regressions fail before the change; 212 focused checks
   pass afterward. Fresh native qualification from the retained generated
   dictionary passes both seeds, preserving all 75 atom identities, the native
   effective terms and the prior chemical checks. This does not adopt a model
   or rewrite the old blocked attempt. Unsupported widths, whitespace and
   other unqualified characters remain refused. The fresh qualification
   archive reopened at a different path after its original expanded root was
   removed, with no native rerun.

All repairs are automatic within these checked families. Merely assigning an
unsupported family to a milestone does not make it repaired. Source chemistry,
generated numerical restraint quality, polymer construction and refinement are
separate acceptance gates. PDU remains explicitly parked under Q06.

## Linked DU follow-through

The next C666/Q06 control returned to DU in a strand, rather than opening a
third catalogue cohort. The initial checkpoint below established clean source-bound construction;
the later local refinement and B control are recorded separately below.
Cedar runtime at `1be79218` stayed unchanged.

- A fresh ordinary replay of the old DOHU DU:C placement reproduced all 856
  atoms, XYZ, occupancy and B exactly. Its DU had zero of 20 heavy bonds and
  zero of 28 angles beyond five installed Coot/CCP4 reference widths. Ordinary
  preparation refused B:1 and C:8 incoming phosphates without registered
  continuations. DU:C also lacks a specific pair recipe. No new dictionary
  generation, ReadySet or refinement ran.
- The archived six-site W lineage supplied DT A:9 with its retained DA B:7
  partner. Source-driven Coot construction produced DU A:9 with 862 atoms:
  all 843 other atoms and all 11 A:9 scaffold atoms retained exact XYZ/Q/B.
  All three declared sugar hands survived. DU had zero of 20 heavy bonds and
  zero of 28 angles beyond five Coot reference widths; maximum deviations
  were 2.664 and 3.105 widths. All 38 local O3′–P distances stayed unchanged,
  spanning 1.592–1.647 Å. The DU flanks were 1.619 and 1.614 Å.
- The ordinary manual-checkpoint owner correctly refused the changed A:9
  component/heavy-atom inventory against its checked DT preparation. The
  registry and selected checkpoint remain unchanged. C251 alternatives use
  the same frozen construction, so they cannot authorize this chemical edit.
  **Neither planned five-cycle sibling ran.** There are no new R values,
  active DU target measurements or OneDep results.

The two absent lattice-continuation phosphorus sites in the W host remain
outside this local scope. Its original 3,236 source indices / 178 test flags
are unchanged; the historical parent used 2,267 / 125. Do not relabel those as
new refinement evidence. The new base starts at Coot B=20 Å² while its restored
scaffold retains 211.8–280.2 Å². The future open-B run must account for that
initialization before any frozen-B interpretation.

**Local refinement completed, 9 December.** Simon explicitly narrowed the
test to DU A:9 and its covalent neighbours A:8/A:10. The full host supplies
diffraction context, with the other 802 atoms' XYZ/B and all occupancies held.
The existing source-preserving linked v3 owner prepared the exact DU dictionary
with both strand connections. No base-pair or stack restraints were required.
Two matched five-cycle Phenix 2.2.1-6174 jobs completed: the unchanged DT sibling
and the constructed DU. All 38 local backbone bonds and the original Free-R
assignments survived. Actual native usage was 2,272 indices / 127 test flags;
this is not the historical parent's 2,267 / 125 subset.

DT finished with 0/21 whole-residue bond and 0/30 angle findings beyond five
installed Coot/CCP4 reference widths. DU developed four uracil-ring bond findings:

| Bond | Refined (Å) | Active target ± width (Å) | Independent reference ± width (Å) |
|---|---:|---:|---:|
| N1–C2 | 1.449 | 1.422 ± 0.032 | 1.381 ± 0.009 |
| N1–C6 | 1.421 | 1.390 ± 0.031 | 1.375 ± 0.009 |
| C2–N3 | 1.449 | 1.397 ± 0.033 | 1.373 ± 0.007 |
| N3–C4 | 1.436 | 1.416 ± 0.032 | 1.380 ± 0.009 |

A separately frozen **single starting-B control** changed only the 19 DU A:9
B fields to the unchanged DT host's median, 218.03 Å². XYZ, Q, dictionary,
restraint means/widths, data, flags and five-cycle settings stayed identical.
All four ring-bond findings cleared. In Simon's base/sugar/attachment scope,
DU then has **0/17 bond and 0/24 angle findings**, maxima 4.72 and 4.55 reference
widths. All three source-relative sugar hands remain; the two flanking O3′–P
lengths are 1.608 and 1.607 Å. The written PDB was reopened and checked against
the full-precision native snapshot and independent reference. The two moving
neighbours also retain all six sugar hands in all three final models, with
0/44 bonds and 0/63 angles beyond five reference widths (`neighbor-readback.json`).

The complete result remains 1/20 bonds and 0/28 angles: P–OP2 is 1.578 Å, close
to its retained protonated source target 1.573 Å, against the comparison
dictionary's 1.485 Å. Keep this existing **Q13 phosphate-state question** separate;
do not delete HOP2 or change formal chemistry just to remove the flag. The scope
table retains all three excluded phosphate bonds and four phosphate angles.
No numerical target or Cedar runtime was patched in this experiment.

This is a private local chemistry control on unmodified host diffraction, not
evidence that the experimental crystal contains DU. Whole-host Rwork/Rfree were
0.2802/0.5449 for DT, 0.2819/0.5555 for mixed-B DU and 0.2810/0.5366 for host-B DU;
the high Rfree prevents a satisfactory whole-structure claim. The source and
active restraints are preserved, but passing five Coot reference widths is
**not an actual OneDep/Mogul return**. No data were uploaded.

**Current follow-through.** The supported fresh-base initialization is now
implemented and measured below. The earlier all-atom B control remains immutable;
the ordinary correction changes only the newly built base and retains the exact
restored scaffold B. Actual deposition acceptance and numerical-reference
suitability remain separate. No ring target was retuned to clear this screen.

**Earlier local execution evidence.** All inputs, plans, native receipts, final models
and methods are under
`NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/local-three-residue-003`.
The runners are in `NASolve:branch-artifacts/Alder/runners/`:
`dec09_du_local_dispatch.py` ran DT and DU sequentially (175.3 / 201.8 s);
`dec09_du_b_control_dispatch.py` ran the single B control (145.2 s). All passed
their actual five-cycle, selected-atom, outside-hold, link and Free-assignment
checks. Each used one CPU and a 900 s cap. Readback commands were
`phenix.python -B dec09_du_local_readback.py` and
`phenix.python -B dec09_du_b_control_readback.py`, with
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1` and the exact
2.2.1-6174 interpreter recorded in process receipts. Plan `004` is the original
pair; `B005` is the initialization-only extension. The earlier parser, explicit
ADP-group selection and float32-versus-decimal B check corrections are retained;
none ran refinement. The actual float32 B discrepancy was 1.465×10⁻⁵ Å²; the
larger bound in the frozen plan note was imprecise, not an acceptance change.
No new source regression/full suite was needed for these private assays; the
prior 212 focused checks and full-suite history remain unchanged. No main
integration, compatibility change or artifact-schema migration is claimed.
Science report: `ScienceCheckouts:Hazel/2026-12-09_du-recovery/local-three-residue/report.html`.

## Automatic starting B and the original twenty-member local panel

**C666, 9 December 2026.** Fresh ordinary PostMR now enables
`postmr-fresh-base-host-median-isotropic-b-v1` through the existing graph/scaffold
restoration. The source-derived base fragment must be complete, typed, fully
occupied and still carry one unchanged Coot seed B. Its canonical DNA host must
have a complete heavy-atom inventory, full occupancy and finite positive B values.
The new base receives the median of that host nucleotide's heavy-atom B values.
Exact sugar/phosphate B, XYZ, Q, source chemistry and numerical restraints stay
unchanged. This is a starting scale, not a statement of atom equivalence or a
fixed B during refinement. Ambiguous, partial, anisotropic or already varied
seeds are retained with a reason. Existing curated and whole-furanose policies
are reused; no production placement bound is enlarged.

**Automatic DU result.** Five local cycles give **0/17 base/sugar bond and 0/24
angle findings**, maxima 4.60 and 4.35 installed-reference widths. All three
source sugar hands survive. Flanks are 1.611/1.606 Å. Whole DU remains 1/20 bonds,
0/28 angles: P–OP2 is 1.571 Å against the protonated active target 1.573 Å and
comparison target 1.485 Å. Rwork/Rfree are 0.2802/0.5359. High whole-host Rfree
still precludes an experimental solution claim.

**Original denominator retained: 14/20 completed, plus DU control.** Every run
uses five Phenix 2.2.1-6174 cycles with A8/A9/A10 XYZ and three group-B selections
mobile, all Q and the other 802 atoms held, original Free assignments, 38 checked
local backbone bonds, and no pair/stack restraints. Two unregistered lattice
continuations are explicitly outside this assay. These are substitutions into
an ordinary-DNA experimental host, not evidence of their chemical presence.

| Completed cases | Preparation scope | Separate base/sugar reference result |
| --- | --- | --- |
| OHU, 5HU, UFP, 5DB, 5EJ | Fresh-base construction | 5HU/UFP clear; exact comparison entries absent for the other three |
| 5IU, DF | Existing curated placement | 5IU clear; exact DF comparison absent |
| 5BU | Existing whole-sugar placement, 2 Å bound | Clear |
| UF2, UFT, ATL, TLN, OMU, 2ST | Separate existing 5 Å diagnostic envelope; their ordinary 2 Å refusals remain | OMU/2ST clear; UF2 reference absent; UFT/ATL/TLN reviewed below |
| DU, additional control | New automatic fresh-base initialization | 0/17 bonds and 0/24 angles |

Across the fifteen returns, **0/328 active bonds and 0/472 active angles** exceed
five supplied widths; all 58 source-hand triples survive. The two moving
neighbours contribute **0/660 reference bonds and 0/945 reference angles**, with
all 90 sugar-hand checks retained. No active bond/angle targets changed from
preflight to return. Written PDB coordinates agree with native full precision
within 0.0005 Å per component. Supplied-restraint agreement alone is not an
independent chemistry pass. Exact installed comparison entries exist for nine
of the original fourteen returns: six clear this non-phosphate screen, three
have the following numerical-reference conflicts; five have no exact entry.

- UFT N3–C4: returned 1.446 Å, active 1.417 ± 0.032 Å, comparison
  1.337 ± 0.020 Å; source ideal 1.348 Å. Retain a ring-target review. Its second
  whole-residue flag is a separately counted phosphate-state discrepancy.
- ATL/TLN C2′–C3′–C4′: returned 88.79°/87.88°, active
  89.79 ± 2.274° / 89.58 ± 2.230°, comparison 111 ± 3° for both.
  Source ideal angles are 93.21°/93.18° and placed seeds 89.79°/89.61°.
  This is a locked-ring numerical-reference conflict already present before
  refinement, not evidence of a large refinement-induced angular departure.
  Do not transfer a generic target merely to clear the comparison screen.

**Six unrun cases remain explicit.** UCL/TAF require phosphate leaving-state
qualification (Q13); URX/T49 have no match in the currently used attachment
profile (Q07); 125 needs 5.934 Å base movement, beyond both the ordinary 2 Å
and diagnostic 5 Å bounds (Q07); PDU stays user-held (Q06). The early URX/T49
harness KeyError is preserved alongside an explicit profile readback showing
`NO_MATCH`; it is not a native failure. UCL's attempted preflight had no prepared
plan and never ran refinement. All earlier preparation refusals stay available.

**Methods and storage.** Source-bound plans, source snapshots, exact native
arguments/receipts, all final models, reference values and failed attempts live
at `NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/local-panel-020`.
Runners are `NASolve:branch-artifacts/Alder/runners/dec09_b_panel_*.py`.
The exact replay capsule `local-panel-020-capsule.zip` is 11.78 MiB with
1,130 individually hash-verified members; SHA-256
`af91e42f25e9a11608982ee4cdeb3027158c69ff15e3a82fd9745e9f801ac6e8`.
750 expanded copies were removed only after verification; selected final models,
maps, receipts and measurements remain inspectable. Restore absent archive
members at their declared repository anchor before replay, refusing divergent
existing files. `local-panel-020/archive-manifest.json` owns exact inventory and
restoration requirements. Inputs remain preserved in the capsule; no claim of
unqualified portability or public data inclusion is made.
`dec09_b_panel_native.py` is frozen in every run plan; dispatch uses at most two
one-CPU workers, 900 s per stage, and completed receipts prevent duplicate work.
The original source/restraint/Free inputs are reused from the preceding local
control. The wider whole-furanose assay strips only cached LINK records from a
bound host copy and supplies explicit local site contexts; all atomic/crystal
records and the 38 native local-link checks are preserved. This is a local
mechanics test, not ordinary whole-lattice qualification or OneDep/Mogul.
Science checkout:
`ScienceCheckouts:Hazel/2026-12-09_du-recovery/automatic-b-panel/report.html`.

**Implementation and compatibility.** `postmr_base_displacement.py` owns the
bounded median policy; `postmr.py` enables it for fresh ordinary construction.
An optional low-level `initialize_replacement_base_b` flag defaults false, so
historical direct callers and frozen seeds retain their prior behavior. The
existing coordinate-restoration diagnostics gain `replacement_base_displacement`;
no core artifact schema or migration is introduced. No main integration.

**Validation.** Six regression cases failed before implementation. With
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src`, run
`../NASolve/.venv/bin/python -m pytest -q tests/test_postmr_replacement_base_b.py tests/test_postmr_restoration.py tests/test_postmr_methylated_base_b.py tests/test_postmr_ribose_transport.py tests/test_postmr_context.py tests/test_cif_postmr_construction.py tests/test_postmr_canonical_lineage.py`:
**131 passed** (two sandbox cache-write warnings). The ordinary-dispatch dummy
DE fixture's unrelated acceptance failure reproduced on unchanged HEAD; the
test now isolates construction dispatch from separately tested CIF acceptance.
`PYTHONDONTWRITEBYTECODE=1 ../NASolve/.venv/bin/python -B scripts/run_tests.py chemistry`
gave **1,871 passed + 10 subtests, 17 failed**. Repeating the exact seventeen
failed selectors with process inspection/signalling permission cleared eleven;
six `test_methyl_ether_selection_requires_both_tables_and_exact_internal_chemistry`
fixtures still fail and reproduce with unchanged HEAD `postmr.py` and untouched
furanose owners. They are a separate Q07 fixture/state issue, not a new green
profile claim. Exact selectors, commands, logs and source hashes are in
`local-panel-020/validation/validation.json`. No full suite this change; last
recorded full revision is `70ce85721bf5050c4e48cbeba5d3f3c78c73d5f6`
(13,565 tests + 321 subtests, two opt-in native modules skipped, 7 December).

**Roadmap audit, 9 December 2026.** This is an extension of existing Cedar
work, not a second repair engine. The finish-line contract already requires quiet,
source-preserving recovery without manual CIF editing. C323–C324 bind numerical
library provenance and ordered repairs. C332 (`2d77cb6e`) discovers differing
supported targets by source chemistry, without residue-name rules. C333
(`340bda12`) carries those choices through opt-in fresh preparation, native
qualification, selection and ReadySet. C401 later completes ordinary execution
on that supported route. The current documented numerical discovery family is
neutral sp-carbon/sp3-carbon single bonds beside a triple bond; neither general
uracil ring bonds nor locked-sugar angle references are included. C449–C450's
mixed ring/plane work reuses two qualified bond corrections; it is not a general
ring-target transfer implementation. Exact contracts are in
[cif-doctor.md](cif-doctor.md#source-aware-bond-target-discovery-c332); evidence
keys `source_aware_bond_discovery_2026_11_16`,
`automatic_preparation_bond_discovery_2026_11_16` and
`qualified_rings_and_mixed_repairs_2026_11_20` retain original scope.

Existing owners: Q03/Q04 govern candidate qualification and recovery; Q06 actual
refinement and prospective deposition screening; Q08 distinguishes wrong targets
from competing forces; Q11 locked-sugar transfer; Q12 family/catalogue coverage;
Q13 chemical-state identity; Q14 valid-reference selection and false positives;
Q15/Q16 reporting/default exposure/release. The precise family-reference extension
is now cross-linked under Q14 rather than left implicit across those jobs. The
new design-intent paragraph below records Simon's request today, not evidence
that this exact extension was already scheduled or implemented.

The Q06 prospective wwPDB target assignment remains open despite successful
5LNA/3LNA controls. A generic comparator must distinguish standard-library and
component-specific targets, attachment/ring closure and both polymer neighbours.
The panel's URX `NO_MATCH` describes the unextended profile it called. Q07 already
has an optional carbon-bridge profile, two 3OZ4 source/data controls and C665's
bounded W-host feasibility result: change paired-base/flank freedom next, rather
than repeat fixed-frame trials. This audit does not erase that prior work or
promote the panel's unavailable-reference rows to passes. No native runs.

**Queued design intent: family-based numerical repair, not per-residue exceptions.**
Simon requests automatic correction without a manually maintained record for every
component. Reuse source graph/charge/H/stereo and fragment correspondence, plus
existing reference-query and candidate/qualification owners. The current linear-
bond target pathway is bounded to its declared neighborhoods; the existing
base-equivalence signature qualifies displacement transfer, not numerical ring
restraint transfer. Neither is authority for an immediate blanket ring repair.
First qualify uracil-base numerical transfer across changed sugars, retaining
complete substituent/tautomer and glycosidic-boundary context. Separately make
validation reference selection aware of bridged/locked sugar topology before
classifying a reference disagreement as a geometry defect. Select appropriate
bond/angle targets and widths from a versioned, qualified reference family;
chemical-name or atom-label equality alone is insufficient. Unknown or competing
states remain review. Acceptance includes renamed-code/atom positive controls,
changed H/charge/substituent/bridge negative controls, and the existing local
five-cycle assay. A generic rule may generate a compact per-run provenance/cache
record automatically; no hand-maintained residue-by-residue patch list is wanted.
This is queued scope, not newly implemented numerical correction or independent
deposition validation. No new native runs are needed to preserve this decision.

**Next acceptance.** Review UFT's source/active/reference ring term and the
locked-sugar comparison targets before interpreting flags as chemistry failure.
Keep the five absent reference entries explicit. Complete actual deposition
validation separately; no data were uploaded. Resume only a relevant Q07/Q13
held family with its original receipt, rather than rerunning the full twenty
or opening a new catalogue cohort. PDU and Ginkgo remain parked.

**Earlier construction checkpoint: reproduction and validation.** Source archive
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/ordinary-restart/six-site-ordinary-restart.zip`
is SHA-256 `4bb494121e32248298e6de4b47f0ff4b50308dc61178ca278622e576701f217a`.
The experiment and exact source/model/flag receipts are under
`NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/linked-du-002`.
`read_construction.py` passed with Phenix 2.2.1-6174 `phenix.python -B`, with
`OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1`.
Coot 1.3.3 construction completed; no native refinement, regression rerun or
full suite was needed for that initial construction checkpoint. Reopening the
archive required recorded NumPy 2.5.5 and the byte-verified NARestraints 1.2.0
source copy. The environment's older installed distribution metadata is
recorded separately. An initial harness mistake supplied the numerical CIF
to the source-graph constructor; its extra OP3 stopped the inventory assertion.
The refused intermediate and correction are retained, not overwritten.
The 65.35 MiB extracted lineage was reconstructed and verified from its
unchanged parent archive plus a 0.255 MiB additions ZIP (812 files), then only
the newly extracted copy was retired. Two small inspection models remain.
Use the saved `restore_lineage.py` with the exact parent archive to reopen;
this is verified byte recovery, not a new native or portability qualification.

The earlier construction-only report is
`ScienceCheckouts:Hazel/2026-12-09_du-recovery/linked-du.html`, with editable SVG,
full-precision JSON and methods. Scientific files remain outside Git. No
runtime/schema, migration, Ginkgo, main-integration or catalogue-count change.

## Open problem list

| Components | Saved finding | Existing owner | Next acceptance |
|---|---|---|---|
| 0R8 | Builder reached the 180-second deadline | Q14 / Q12 | One separately bounded longer execution may establish whether the retained source can finish; this is not a demonstrated chemistry error. |
| 18M | Declared N3–H / 6-oxo tautomer outside the permitted ring family | Q13 / Q12 | Qualify the declared tautomer with exact H/charge and native controls; do not replace it with a different guanine state. |
| 1DP | Deaza ring and separate pairing-role disagreement | Q12 / Q13 | Qualify the source ring, then audit carbon versus nitrogen pairing roles separately. |
| 1SC | Source declares fixed P hand; generated P restraint says both | Q13 / Q07 sulfur owner | Use source-defined phosphorus hand and the existing sulfur-restraint owner to qualify a signed term. Coordinates preserve hand; small angle notes did not cause this refusal. |
| 2JU | Fused carbon aromatic representation is outside the permitted families | Q13 / Q12 | Qualify complete source-declared fused aromatic systems with unchanged H/charge/substituents and negative controls. |
| 2JV | Fused carbon aromatic representation is outside the permitted families | Q13 / Q12 | Qualify complete source-declared fused aromatic systems with unchanged H/charge/substituents and negative controls. |
| 2LA | Deaza/fused heterocycle representation is outside the permitted families | Q13 / Q12 | Qualify the source-declared heterocycle without substituting ordinary purine nitrogen identities. |
| 2SA | Two ideal H coordinates missing; complete model coordinates available | Q14 / Q12 | Consider a versioned whole-family fallback for explicit missing-ideal flag Y plus incomplete ideal coordinates. Preserve the old refusal and prohibit mixed coordinate families. |
| 3ZO | Dioxo purine representation | Q13 / Q12 | Qualify one generic dioxo family against distinct sources, preserving both carbonyls, hydrogens and each sugar/backbone. |
| 4DU | Source-to-native ring representation remains outside qualified families | Q13 / Q12 | Qualify the declared graph with unchanged identity, H, charge and configuration; no chemistry replacement |
| 4E9 | Source-to-native ring representation remains outside qualified families | Q13 / Q12 | Qualify the declared graph with unchanged identity, H, charge and configuration; no chemistry replacement |
| 4EN | Source-to-native ring representation remains outside qualified families | Q13 / Q12 | Qualify the declared graph with unchanged identity, H, charge and configuration; no chemistry replacement |
| 56B | Source-to-native ring representation remains outside qualified families | Q13 / Q12 | Qualify the declared graph with unchanged identity, H, charge and configuration; no chemistry replacement |
| 5UD | Non-polymer fluorouridine receives native RNA-pucker adjustments | Q12 / Q14 RNA qualification | Check a source-bound isolated nucleoside permission and explain every native adjustment with paired literal controls; retain NON-POLYMER and do not infer linked construction. |
| 75B | Source-declared selenophene ring is outside the C4S permission | Q13 / Q12 | Qualify a separate source-bound selenium-ring representation with its own native numerical checks; preserve Se rather than treating it as S. |
| 77Y | Source-to-native ring representation remains outside qualified families | Q13 / Q12 | Qualify the declared graph with unchanged identity, H, charge and configuration; no chemistry replacement |
| 85Y | Source-to-native ring representation remains outside qualified families | Q13 / Q12 | Qualify the declared graph with unchanged identity, H, charge and configuration; no chemistry replacement |
| CJ1 | Source-to-native ring representation remains outside qualified families | Q13 / Q12 | Qualify the declared graph with unchanged identity, H, charge and configuration; no chemistry replacement |
| PDU | Explicitly parked; no native cohort job | Q06 | Retain the existing linked/refinement investigation; no duplicate cohort repair. |
| XCS | Source-to-native ring representation remains outside qualified families | Q13 / Q12 | Qualify the declared graph with unchanged identity, H, charge and configuration; no chemistry replacement |
| XTS | Dioxo purine representation | Q13 / Q12 | Qualify one generic dioxo family against distinct sources, preserving both carbonyls, hydrogens and each sugar/backbone. |
| XTY | Fused carbon/dioxo ring and separate C-linked pairing-role work | Q13 / Q12 | Preserve source carbonyls, H and C-linked sugar while qualifying the ring; do not infer pairing support from a dictionary pass. |

The machine-readable list retains each code, source/result hashes and archive
references at `NASolve:branch-artifacts/Alder/2026-12-09_du-recovery/cycles-002/aggregate.json`.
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
evidence and qualified dictionaries remain. Completed evidence across both panels
and the fresh 31M qualification compresses **367.7 MiB** into
**41.5 MiB**, with **8,397 members verified**.
Completed expanded work is absent; the old blocked 31M attempt remains intact
(2.9 MiB). The original second panel is now accounted for;
its earlier 13-entry stop and the 37-entry continuation retain distinct contexts.
The 1 GiB root allowance and 2 GiB free-disk floor are checked between cases;
they are not strict peak-memory or peak-disk guarantees.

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
- Later literal-name transport: four regressions failed before the change;
  **212 focused tests passed**. Actual 31M completed two fresh native reads
  without regenerating or changing its source/candidate. Each retained 75 atoms
  including the literal hydrogen name. All 37 previously unrun entries then
  completed once under runtime `ecb11a8515f8`; their numerical/source checks and
  recorded outcomes remain unchanged, including explicit reviews.


Exact commands, log hashes and runtime hash are in the private
`cycles-001/validation.json` and `cycle4-validation.json`. The native cohort
receipts bind runtime `19508de2d93c`; the intermediate preflight code binds
`e44a654052c5`. Those are distinct contexts, not inherited native results. Source patches and
regression modules are in
`cycles-001/source-state/` and `source-state-004/`. The focused commands used `PYTHONDONTWRITEBYTECODE=1`
and `PYTHONPATH=src` plus a regular-file copy of the already-qualified NARestraints
1.2.0 loader. Every copied file matches its original bytes. Three intermediate
caller failures correctly rejected that loader's old symlinked builder; using
verified regular files resolved the environment issue without weakening checks.
The selected profile and its test-selection code did not change.
The later atom-name repair and continuation have their exact command, logs,
source patch and context in `cycles-002/validation.json`, `source-state/`,
`continuation-plan.json` and `aggregate.json`. Latest evidence for the original
fifty is a labelled combination of checkpoints, not one new run or a transfer
of old native receipts to the new runtime.

No full suite was requested or run. The last historical unfiltered Cedar pass is
`70ce85721bf5050c4e48cbeba5d3f3c78c73d5f6`: 13,565 tests and 321 subtests, with two
opt-in native modules skipped. That revision does not validate this later patch;
integration/release still requires its own full gate. No new Coot, diffraction,
OneDep or model-coordinate acceptance was attempted in these cycles.

Changed owners: RNA pucker acquisition/qualification and its store/site readers;
source ring-representation selection; explicit residue aliases; the developer
catalogue runner; isolated-qualification preflight; corresponding regressions and these maintained documents.
Scientific inputs/native outputs remain private and deliberately excluded from Git.
Report: `ScienceCheckouts:Hazel/2026-12-09_du-recovery/cycles-002.html`.

## Resume order

1. Read the compact problem list and exact saved source/native evidence before
   diagnosing a refusal again. Preserve earlier pass IDs and receipts.
2. Choose one generic family repair with positive/negative controls. Reuse the
   appropriate Cedar Q12/Q13/Q14 owner; retain Q06's PDU hold.
3. Both original fifty-entry panels are now accounted for. Choose a shared
   unresolved source family from the saved problem list; repair and rerun only
   the affected fixed subset in a fresh context. Keep earlier results and the
   old blocked 31M attempt immutable. Do not repeat all 100 entries or open a
   third panel merely to avoid the current representation/coordinate questions.
4. Resume the linked DU question through the fresh DU-declared preparation
   described above, not the refused manual import or a repeated catalogue pass.
   Preserve original Free-R flags and DY/DYI chemical intake. Isolated coverage
   cannot replace linked native refinement or OneDep acceptance.
