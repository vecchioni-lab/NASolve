# CIF Doctor completion queue

Reviewed 14 December 2026 through C666, including the
[local DU return and catalogue controls](cif-catalogue-gauntlet.md#automatic-starting-b-and-the-original-twenty-member-local-panel).
Use this queue to choose the next experiment, the [handoff](development-handoff.md)
to resume it, and the [capability table](cif-doctor.md#current-capability-boundary) for supported chemistry. The [historical index](history/README.md#november-26-cedar-roadmap-audit) preserves the exact earlier
queue, measurements and decisions.

## Pipeline position

The original aim was to catch discrepancies between the intended molecule, the dictionary
selected after ReadySet, and what Phenix actually refines. The ordinary checked route now
delivers the chosen model and restraints. The main scientific gap is deciding when a
corrected chemical definition gives acceptable geometry in the returned structure. In the
PDU controls, switching the diffraction score reversed the local pull on the methyl tip.
Six substitutions from one mutation card have completed ordinary five-cycle refinement against the unmodified host data. The D:4 phosphorothioate retained its sulfur side and both backbone links. A contact with the D:5 phosphate persists. ReadySet now writes the complete five-component dictionary using the linking class from the chemical source. The selected ReadySet route and the checked fallback returned identical coordinates after five cycles. SJO's original phosphate names lose the native angles and torsions at both strand junctions. Mapping the two retained oxygens restores those forces and changes the sugar restraints. Its local placement and sugar geometry remain under review. Preserve the prior four-site control. [Original blueprint](https://github.com/vecchioni-lab/NASolve/blob/ef83f1b3741f8de2ad074114183ec243ab9b3d2a/docs/cif-restraint-audit-methods.md).

| Job | In laboratory terms | What still closes it |
| --- | --- | --- |
| **Q04 — prepare safely and recover interrupted work** | Coot builds the requested residues; NARestraints supplies their relationships; Doctor checks the dictionaries and ReadySet result. | Complete for the explicit supported route through C284, including repeated native failure, archived-first continuation and serial coordinator controls. Preserve unknown/failed work; broader default activation, migration and deployment capacity remain Q16. |
| **Q05 — give every program the same chosen result** | Coot inspection and Phenix refinement must receive the same chosen model and chemical/restraint meaning. | Complete for recorded alternatives, selected-model phasing, Coot, cold inspection and the ordinary five-cycle refinement handoff. Actual chemical survival/effective restraint behavior is Q06; no default activation or historical migration. |
| **Q06 — show what survives real refinement** | Inspect the whole substituent, sugar, backbone and pair in the returned Phenix model. | The PDU/5PC terminal targets, neutral DF–adenine chemistry and both registered crystal links reached native refinement. The fixed-state PDU test identified opposing local diffraction forces. Keep B:4 in review at 4.19 Å. Sugar/phosphate tradeoffs and endpoint density remain site-specific. Routine metal donor-state integration is deferred under Q13. |
| **Q07 — prove the pieces work together** | Refine the eight named pairs with ATL alongside, including PDU and DF/A1AAZ. | The known thirteen-change scaffold completed two ordinary five-cycle rounds (C497/C505). Both retained all 38 backbone links, 211 frame restraints, protected phosphate angles and original Free-R flags. Two close ATL contacts remain. The separate closure test uses eight unfamiliar catalogue substitutions, including compatible modified backbones and a chemically specified phosphorothioate where supported. |
| **Q08 — explain stubborn distortions** | Find out why a pair or substituent remains strained. | Separate wrong targets, missing restraints, model geometry and packing; do not just optimize longer. Retain the CGY–DX and PDU questions. |
| **Q09 — preserve the correct sugar hand and fluorine geometry** | Carry the L-DNA, FANA, L-FANA and L-FDNA learning into ordinary model building/refinement. | Use atom connectivity and stereochemistry, not lists of residue names; complete linked and held-out controls. |
| **Q10 — handle PNA as PNA** | Respect its backbone and attachments instead of pretending it has a DNA phosphate. | Validate connected construction, native restraints and numerical behavior. |
| **Q11 — transfer the locked-sugar fixes** | Check another alpha-L-LNA example beyond ATL. | Phenix reads both native junctions for 9V9 and TLN in four-residue tests. Find a source-preserving pose that also holds the pair in the complete duplex, then test it against diffraction. 10C still needs a chemically supported leaving group. |
| **Q12 — know the catalogue's actual coverage** | Account for every NARestraints ligand entry. | Turn the 599-code/618-row census into supported, repairable or specifically unresolved cases. A family example does not prove every member. |
| **Q13 — preserve chemical identity** | Keep hydrogens, charge, phosphates and attachment changes chemically justified. | Resolve ambiguous source states explicitly; a prettier geometry cannot authorize different chemistry. |
| **Q14 — make sure Doctor catches real errors** | Test broken examples and sound examples that should be left alone. | Retain reproducible challenge inputs and false-alarm controls, with unavailable historical inputs stated honestly. |
| **Q15 — tell the scientist what happened** | Explain what was repaired or retained, what remains uncertain and exactly what to inspect. | Refresh the ordinary result report and user PDF. Deliver the shared [regional helix analysis](#regional-helix-analysis-for-publication) before NASolve completion. |
| **Q16 — finish the branch cleanly** | Finish with the AutoPhase naming/compatibility change, then check Cedar as part of NASolve and review integration into pine/main. | The shared 0.2.0 baseline shipped before final chemistry closure. Preserve Phenix AutoSol calls and historical runs. Follow the [machine-readable rename audit](autophase-rename-plan.json), complete the release tests and review the remaining branch scope. |

### The next small steps

1. **Q06, PDU checkpoint.** C590 completed the comparison on the same molecular
   state. In both native five-cycle controls, least squares pulled the B:4 tip inward
   at the cycle boundary and maximum likelihood pulled it outward. A direct scattering
   calculation confirmed both directions. The chemical plane stayed active. Keep the
   qualified parent and mark this site for review. Reopen this experiment if new
   evidence can distinguish a better local model. [Fixed-state evidence](backbone-chemistry.md#two-diffraction-scores-on-the-same-pdu-model).
2. **Q06 into Q07, transfer to an independent case.** Reuse the neutral DF–adenine fit and
   the mixed scaffold's two existing five-cycle rounds. Classify the remaining close ATL
   contacts. C591 can retain every printed pair above an explicit overlap cutoff,
   including a second partner at the same atom. Check the existing mixed-scaffold
   evidence described below. The eight-residue design and its sulfur side are now fixed.
   Three modified riboses kept their hand in a five-cycle coordinate fit. Two completed
   ordinary preparation and refinement from a fresh Phaser run. C616 isolated the
   effect of starting all newly placed base atoms at B = 20 Å². C617 now inherits
   verified starting values during ordinary construction. Two sites passed a fresh
   five-cycle run with three of 50 pair distances still outside three widths.
   Resolve the linked OP2 chemistry separately before promoting the panel.
   C618–C619 completed ordinary three-site construction with and without a saved 6MZ dictionary and checked the five-cycle return. C624 placed the fourth substitution with a different sugar attachment. Five cycles retained its pairing edge, both phosphate links and appropriate ring geometry. C637–C640 repeated ordinary construction from a cold start, fitted the fourth sugar, checked the effective restraints, and carried the fitted checkpoint through ordinary diffraction refinement. C641 automated acquisition of the fitted candidate’s native reading. C642 combined the stages in ordinary checked PostMR and reproduced the exact refinement inputs. C645–C650 measured the fifth sulfur site, bound its two link definitions and checked the active forces before and after refinement. A source-built sulfur model completed five diagnostic cycles beside its unchanged DA control. C651 carried the same declaration through ordinary construction and five diffraction cycles. The corrected ReadySet and checked fallback routes returned the same five-site coordinates. SJO remains an open addition to the original panel. Six-site refinement retained LCC and its partner. Rebuilding five atoms of the following phosphate improved the local clearance through matched five-cycle runs. Both starts remain available. At the remaining URX site, a rigid carbon-bridged sugar cannot close the outgoing strand bond with the base and following phosphate fixed. The source profile now distinguishes its saturated branch from the UVX double bond. Test bounded flank motion. The four pseudouridine attachment corrections ship in NARestraints 1.1.4. Record what was constructed, what Phenix kept after
   refinement, and which sites require review. The known 13-change scaffold and the
   unfamiliar panel answer different questions. [Mixed-scaffold criteria](#q07--one-mixed-scaffold-ordinary-acceptance-run).
3. **Join the branches on a returned molecule.** Willow/Pine owns strand identity, residue
   numbering, crystal image and recut equivalence. Cedar owns chemical identity and the
   physical bonds, angles and forces. Alder owns metal coordination intent and protected
   atoms, occupancies, displacement and anomalous-scattering settings. Combine them on one
   declared parent with the same Free-R assignments, density provenance, effective
   dictionaries, ordered restraints and returned atom identities. Check that an unselected
   child reopens after relocation. Source the final diffraction statistics and checkpoint
   from the existing workflow. Keep a hydrogen-bond restraint and a real covalent link
   distinct when writing deposition metadata. [Q06 crystal links](#crystal-phosphates-after-an-asymmetric-unit-recut) · [OneDep verification](pdb-deposition.md).
4. **Q08–Q16, qualify and deliver.** Carry the family-specific evidence forward using
   graph, attachment and stereochemistry. Report each unresolved catalogue case explicitly.
   The regional twist/radius readings belong in the shared post-processing work. Choose the
   supported release scope, complete the compatible AutoPhase rename last, and qualify the
   combined source before merge review. [Transfer gates](#chemistry-transfer-and-coverage-packages) · [Release gates](#q16--final-integration-portability-and-retained-artifact-closure).

Use the same prepared checkpoint, map sampler, protected-atom definitions and reflection
selection wherever the branches ask the same question. A working-only reflection list does
not by itself establish which reflections estimated an upstream map's weights. Record that
provenance before using a density result to choose a pose. Keep negative and ambiguous
results linked to their original experiments.

## Finish line and ordering

CIF Doctor should work quietly behind NASolve: preserve the intended chemistry,
catch bad dictionaries, repair what can be repaired, and give Phenix a model and
restraints that agree. Routine users should not have to edit CIFs. ReadySet and
NARestraints remain the tools that supply chemistry/numerical parameters and the
intended base-pair/stacking restraints; Doctor checks and connects their results.

Q01–Q03 are complete within their recorded diagnostic scope. Q04/Q05 have
completed the supported explicit-route preparation, recovery and chosen-input
handoff acceptance through C284. Q06 is next and must pass before we claim that
the combined chemical examples refine correctly. Q08–Q14 retain the chemistry
learned along the way; they are not a reason to keep rebuilding Q04.

## Q04/Q05 acceptance and supported boundary at C285

**Complete for the explicit checked route and recorded controls.** This closes
preparation/recovery and delivery of the chosen model/restraints; it does not
approve every modified chemistry, enable defaults or authorize a merge. C276's
normal campaign runs preflight, Phaser, Coot/NAR and checked ReadySet. C277/C278
close first-refinement admission and the full-model interpretation setting;
C279 completes AutoSol and five actual refinement cycles, then reads its chosen
endpoint after relocation. Its original Free-R source, seven restraint inputs
and explicit D:1 terminal-phosphate protection remain intact.

| Acceptance | Evidence |
| --- | --- |
| Preserve the intended molecule and independent fallback | Existing C184/C219 complete owner; C244 owned source-supported plane acquisition; C248 mixed child outcomes and uncertain-process refusal; C252 native optional failure followed by fresh success. |
| Recover without overwriting earlier work | C258/C260 interrupted retirement; C274/C275 exact sealed AutoSol save after verified process/group stop; old attempts and newer choices remain intact. |
| Account for repeated failures | C280 executes the second native attempt under unchanged frozen allowance; both unqualified results stay preserved, a third refuses exhausted allowance, and publication/retirement refuse. Moved cold reads retain every original and failed file. |
| Continue after successful working files were archived | C282 executes a second preparation after an archived first, publishes it unselected and retires only eligible new duplicates. All 207 earlier campaign references remain valid; current choice stays postmr. |
| Deliver exactly the chosen result | C251/C252 alternatives; C270–C272 selected-model anomalous comparison/Coot; C276–C279 ordinary preparation through actual first refinement and relocated endpoint inspection. Broader chemistry is Q06. |
| Keep serial campaign bookkeeping practical | C281/C283 run 100 synthetic datasets, preserve 50 failures, prepare 50, and allocate two explicit fresh retries without changing earlier runs. Stage-scoped checks reduce initial hash reads from 651,504 to 13,104. C273/C284 reuse only identical pure calculations within one read. |

**Supported recovery scope.** Use explicit checked PostMR/prepare-run/schema-2
campaign policy, frozen requests and exact numbered results. New attempts require
known-stopped previous ownership and remaining frozen allowance. A qualified
fallback may continue useful work; an unqualified result blocks its dependent
stage, not unrelated campaign datasets. Sealed AutoSol save completion is supported
only after the recorded producer and group are known stopped. No default-route
activation or historical migration follows from these controls.

Pre-seal/unfinished AutoSol work, unknown/shared/foreign groups, missing outer
campaign receipts and old unarchived campaign references are preserved and not
automatically adopted. Standalone AutoSol has no isolated child owner; campaign
supervision remains the supported owned path. These explicit limits remain in
Q16's release decision; do not silently retrofit receipts, retry in place or add a
second process/chemistry owner. Future broader recovery is a separately reviewed
extension, not an excuse to repeat this completed integration.

**Laptop operating envelope.** Keep campaign execution serial and use one expensive
scientific reader at a time. Independent developer Phenix CLI jobs may overlap
when inputs, working/output folders and process records are isolated; coordinate
CPU/RAM and deadlines across agents. This does not enable concurrent campaigns.
Current whole requests measure 35.1 MB for one archived
success, 65.7 MB for two archived successes, and 70.7 MB for two preserved native
failures. A historical unretired PDU two-attempt request retains 315.3 MB. Shared
acquisitions, failures and continuation are included. C282's request falls from
191.9 MB to 65.7 MB; all original/failed science remains local and preserved.

For scale only, 100 copies of the measured one-success or two-failure requests
would be about 3.5 GB or 7.1 GB. These are arithmetic estimates, excluding raw
inputs, other stages and peak native scratch—not a 100-native-dataset experiment
or guaranteed capacity. C281/C283's 100-dataset test uses tiny synthetic stage
outputs. C282's sampled descendant RSS peaks around 635 MB; sampled/shared-page
counts are not an upper memory bound. Retain existing 128 MiB physical replay
expansion limits. No automatic failed-output deletion or new storage allowance.
Explicit campaign retry deliberately creates a new run/request allowance; there
is no fixed campaign-wide retry or byte cap. Deployment capacity remains Q16.

Exact controls and commands live in the existing evidence ledger:
`repeated_failure_resource_acceptance_2026_11_14`,
`retained_first_attempt_native_continuation_2026_11_14`,
`serial_campaign_resource_acceptance_2026_11_14`,
`campaign_stage_integrity_scope_2026_11_14`,
`owner_inspection_numerical_reuse_2026_11_14`, and
`q04_q05_supported_scope_2026_11_14`. C391/8ccec55b's historical full result is
11,983 passed, 2 existing native opt-in skips and 292 subtests. Current qualified
source and pending candidates are recorded once in the maintained handoff; this
historical result is not their qualification. Final combined integration still
needs its own full regression.

Q06 still owns effective native membership, known parallelity-gradient behavior,
scientific targets and achieved geometry. Simon’s report of distorted PDU prompted the matched controls above.
The original collaborator files are parked by agreement. The evidence for Q06
comes from refining the prepared molecule and measuring its final geometry. Keep ordinary bond edits distinct
from additive contact energy over an unchanged native manager: Linden's reported
Willow evidence shows changed exclusions from symmetry distance edits. Willow
W38/W39 are context, not a combined Cedar validation or a phosphodiester-link grant.
**Shared live-policy guard implemented (C331); optional consumers qualified on Willow:**
The opt-in read-only owner now guards complete supported tables, assignments,
exclusion shells, exact symmetry and evaluation settings under the pinned native
API. Actual native tests catch copy loss and permit legitimate movement/reset
rebuilds; installed-package checks include its profile. See the
[guard contract](architecture.md#live-nonbonded-policy-guard-c331) and ledger
`live_nonbonded_policy_guard_2026_11_16`. No ordinary worker/default or chemical
target changes. Linden reports W96/c6549408 qualifies the direct optional caller,
keeping actual flags, source/ASU/bonded owners and original errors. W97 also reports captured-
worker closure/installed relocation qualification; no combined-source merge. This does
not approve native copies, neighbour completeness or Q06 geometry. Return to
automatic request delivery of source-aware proposals and honest remaining-geometry
reporting; preserve C329's corrected-CIF evidence rather than rerunning it without a new hypothesis.

**Source-aware discovery and request delivery (C332/C333):** read-only source/
library discovery identifies supported differing targets; explicitly opted-in
Python preparation now freezes that intent and the exact per-attempt proposals.
It reuses attribution/selection/ReadySet, immutable recovery and v4 storage. Empty,
matching, unsupported and nuclear-reference cases stay honest; no proposal is not
chemical acceptance. Installed PDU delivery/ReadySet and archived cold relocation pass; exact
native/focused/installed validation is in the handoff and existing evidence ledger. No new executor, reference model, ESD change, CLI flag
or ordinary default. Do not rebuild this path to add a residue-specific fix.

**Next Q06 boundary:** report what remains distorted after the chosen dictionaries
reach refinement, preserving the C329 finding that a correct target can coexist
with PDU's residual bend. Reuse its exact model/restraint/force evidence before a
new experiment; distinguish wrong targets, effective restraints and competing
forces. C421 completes the held-out 5PC example. Judge the wider whole-substituent claim using scientifically
justified criteria, not stronger restraints chosen to force a pass. Prior-work check found that `cif_construction_native._triple_readback` already
scopes a declared heavy-atom projection to one native site (introduced at
`94ababa1`, with PDU/5PC/Q17 and duplicate-site controls). C334 replays C329 using the frozen linked B:4 projection instead of the full
runtime CIF: all 22 heavy atoms match, the isolated-versus-linked OP3 warning
clears, and the genuine terminal-side bend remains REVIEW with identical
measurements. All 190 old files are unchanged; no native rerun. C338 completed
ordinary final-refinement reporting through the existing compact
actual-manager observation and projection binding; its separate five-cycle control
still reports the genuine PDU bend as REVIEW. Reuse that completed report, rather
than rebuilding it or pruning atoms to match observations. The new counted route's
whole-model publication binding remains a distinct prerequisite above.
Later ordinary CLI/campaign exposure and default/release scope belong with Q15/Q16; a numerical
repair or delivery pass does not close Q06. See the
[request contract](cif-doctor.md#automatic-bond-discovery-in-fresh-preparation-c333).

**Queued representative-boundary alternative (Linden W79/W80):** W79 reports
that outlier callbacks can mix source and displayed coordinate frames even when
scalar energies agree; W80 qualifies tensor transport in its own Willow controls.
A narrower possible integration is to retain one complete computational native
model and derive the displayed/exported representative only at the workflow
boundary. Require exact per-atom operators/identity and tensor bindings, immutable
source/derived artifacts in checkpoint lineage, and traceable scientific reports.
Manual edits to a derived Coot model need checked inverse mapping; new/deleted or
renamed atoms and changed intent cannot borrow the old map. This is a design
alternative, not an activated route, a standalone recut-PDB qualification or a
solution to missing-link/winding-seam chemistry. Keep its evidence in Willow and
compare it with in-engine adapters before choosing an integration. Do not derail
the current target-repair work or rebuild completed Q04/Q05 owners.

Q07 retains mixed and held-out tests; Q08–Q14 retain chemistry learning, followed
by Q15 reporting and Q16 integration/AutoPhase/release. No automatic merge.

## Integration packages

### Q01 — Compose full native capture and numerical attribution

**Complete at C151: native identity/capture compatibility. Dependencies: none.**
C133–C141 require complete full-model monomer identities for source-qualified
selection. C147–C150 initially rejected this richer capture. C151 validates the
existing full-monomer request/worker/proof, retains it in fresh derivative and
geometry jobs, and requires it in endpoint readback. Maintained attribution now
consumes the same full capture without stripping metadata. Three fresh native
stages preserve all 42 residue identities/865 atoms and C150 numerical inventories;
six-proxy attribution, derivatives and bounded geometry mechanics pass. Legacy,
copied-chain, rehashed tamper and cold-relocation controls pass. No independent
source-chemical approval or automatic selection is claimed; that remains Q03.
See the [C151 contract](cif-doctor.md#full-native-capture-bridge-c151).
Relevant seams: [captured gradients](../src/nasolve/cif_captured_mixed_gradients.py),
[maintained attribution](../src/nasolve/cif_captured_linear_attribution.py) and
[component runtime](../src/nasolve/cif_component_runtime.py).

Acceptance retained: one exact full-model bundle passes captured source/site identity and maintained
repair-attribution replay together, including unchanged sites, ordered CIF/PHIL
inputs and native source pins. Test legacy captures, extra/contradictory monomer
data, copied-chain identities, tampering and cold relocation. Old capture schemas
must retain their existing meaning; no fabricated missing evidence.

### Q02 — Read curated CIF loops independently of line wrapping

**Complete at C161.** C145 exposed a valid projected-DZ dictionary that the
physical-line bond reader rejected. Both curated bond and ideal-coordinate
readers now reuse existing CIF1 block/token parsing, preserve exact identifiers
and coordinate preference, and refuse incomplete/ambiguous/conflicting tables.
All ten curated resources retain topology under token-per-line and mixed-width
layouts; ordinary PostMR fixture preparation accepts wrapped DZ. The exact C145
input now validates all 35 bonds and its C-glycosidic distance, without changing
parent bytes/timestamps. 42 new cases and affected/focused workflow checks pass;
no native run or full regression is claimed. See the
[C161 contract](cif-doctor.md#curated-cif-loop-parsing-c161).

### Q03 — Qualify repaired dictionaries and select a usable bundle

**Complete at C153: diagnostic source/repair selection and publication.**
C152 implements the read-only source/preparation → repair-attribution → derivative
decision. C153 supplies a positive matching native chain and freezes its complete
proof under a distinct public runtime policy. Exact-source saved PDU/5PC candidates
retain phosphate H/charge and sugar configuration. Two complete separated monomers
(77 atoms, one explicit NAR numerical parallelity request) pass source/site/full
native gates, twelve declared-linear torsion omissions, exact attribution and fresh
derivatives. Public API/CLI rederive the repaired choice after relocation without
original inputs, cache, SDK or execution. A separately qualified original remains
the fallback; absent or malformed proof never grants usability.

The demonstrated control is not the 42-residue mixed scaffold, a physical pair,
ordinary refinement or a new experimental phosphate-state choice. The retained C98
source and C151 numerical bases still differ in HOP2/HOP3 and OP2/OP3 charge; Q13
owns explicit authority for that state transition and Q07 its ordinary integration.
No old evidence is upgraded. See the
[C153 contract](cif-doctor.md#source-faithful-repaired-runtime-publication-c153).

Acceptance met for this package: source-qualified repaired dictionaries can be
selected and immutably published with exact source/native/derivative proof,
without adopting an unconverged coordinate trial. Cold native replay, synthetic
fallback/refusal controls, rehashed tampering, altered order/resources, missing
proof and concurrent-source changes are tested. Automatic acquisition is Q04;
ordinary adoption is Q05 and the actual refinement consumer is Q06.

### Q04 — Bounded automatic recovery and durable attempts

**Accepted for the explicit supported route through C284.** C220–C225 provide
preparation, publication and ordinary entry; C244–C249 connect owned plane support;
C258/C260 retain successful evidence; C274–C278 close the exposed caller/recovery
gaps. C280–C284 supply repeated-failure, archived-first continuation and serial
resource controls. The supported boundary above is authoritative. Default
activation has not been authorized and is not silently implied by a native control.
In lab terms: preserve the intended molecule, get a checked model/restraint set,
and resume interrupted preparation without rebuilding or damaging earlier work.

Already implemented and to be reused:

- Coot construction preserves the recorded source and requested sites. The
  prepared model and chemical intent travel together into the request
  ([construction record](cif-doctor.md#ordinary-construction-lineage-and-request-binding-c196)).
  C218 shares this normal construction/NAR route instead of repeating it in a
  diagnostic script. C217 preserves the selected Phenix installation.
- The existing request handles local dictionary reuse, generation when needed,
  native checks, repair and ReadySet. It freezes the source/recipe/tool evidence,
  uses one bounded allowance and preserves every partial output. A fresh attempt
  requires all earlier processes to be known stopped. Unknown ownership blocks
  further work; it is not a chemical verdict.
- The supplied NARestraints relationships, exact selected atoms, weights and input
  order are retained. Source-bound literal intake and an existing compiled policy
  are alternatives through the same compiler/owner, not permission to invent
  another compiler or infer missing pair relationships. Unsupported inputs refuse.
- Optional failure can retain a starting model only after independent checks of
  that model and its matching restraints. Corrupt evidence, initial qualification
  failure or uncertain cleanup never becomes permission to use it.
- C219 executes C218's ordinary PDU request through fresh generation, connected
  repair and ReadySet, and rereads the exact result after relocation without the
  original paths/SDK. This is complete preparation evidence, not diffraction
  refinement. C220 exposes [plain-language commands](cif-doctor.md#checked-preparation-and-honest-recovery-c220)
  for fresh preparation, status, exact result and fresh-attempt continuation.
  It reuses the same reader once, preserves ordered model/CIF/PHIL inputs, and
  checks the expected prior attempt number under the existing lock.

Acceptance evidence is summarized once above. The durable contracts remain:

- Reuse initial/later checkpoint publication and ordinary/schema-2 campaign entry;
  a checked fallback carries its genuine preparation receipt, without fabricated
  ReadySet success. Preserve old request meanings and exact replay.
- Source-supported plane completion reuses the existing generation and repair
  owners, exact child identity and shared allowance. Completed chemical rejection,
  stopped optional failure and uncertain ownership remain distinct. Corrupt or
  unknown evidence never authorizes fallback. Do not infer new chemical authority
  from a native exit code or a prettier model.
- Retire only eligible, independently qualified successful working duplicates
  after exact reread and durable archive/intent. Keep public models, ordered CIF/
  PHIL inputs, shared acquisitions and every failed/active/unknown attempt.
  Historical campaign references to working files require separate migration.
- Reconstruct archived evidence within the existing 128 MiB physical expansion
  and nesting/file limits. Revalidate all history on reads; scope numerical reuse
  to identical input bytes within that read. No persistent scientific trust cache.
- Preserve fresh immutable attempts, frozen allowance and known-stopped ownership.
  C280 refuses a third request attempt; explicit campaign retry instead creates
  a new numbered run with its own request, preserving the old run completely.

Earlier C228–C278 acceptance chronology and measurements remain in Git history,
the methods and exact ledger records; they are not new unfinished tasks.

**Chemical-plane holdover — implementation connected; consumer acceptance is Q06.**
C208–C216's checked plane-completion machinery now has C226 maintained numerical
execution and C227 source-bound composition. C234–C239 now invoke these through
explicit owned support in the same immutable repair request. C242 freezes supplied
completed support in the outer request and passes actual ReadySet/cold readback.
C244 adds explicit automatic acquisition inside the outer request: exact
source/recipe/child identity, one numbered generation attempt per needed type,
shared time/attempt allowances and separately qualified handling of classified
optional failure. Unknown/malformed ownership cannot authorize that fallback.
C245 freezes/forwards the option through prepared/ordinary intake and prepare-run.
C246 connects explicit checked PostMR/campaign entry; C247 carries generation notes
through publication and campaign status. C249 reports scoped explicit selected-CIF
planes without claiming effective native adoption; absent intent keeps its meaning.
Recovery/storage acceptance is recorded above; native consumer chemistry remains Q06.
C248 adds mixed sibling controls: support/rejection in either component, a stopped
interruption retried in a fresh outer attempt, and an unknown partial reservation
that blocks retry while preserving the successful sibling. These pass through
existing production ownership; the generation/repair transport is synthetic.
They do not establish native mixed-chemistry or diffraction-refinement support.
C232 already permits an actual parent grant below the frozen generation maximum.
C240 proves exact launched negative generation; C241 removes the acquisition
recipe-identity mismatch; C243 proves completed source-chemical rejection through
full replay. These readers classify outcomes; C244 invokes the existing owner
and consumes their proofs, which still do not authorize fallback by themselves.
Use that existing owner; do not raise bounds or alter historical requests.
Then demonstrate the resulting restraints in Q06; a flat
starting PDU substituent does not prove that refinement will keep it flat.

**NARestraints stacking and Cedar chemical planes have different jobs.** The
installed NARestraints v1.1.3 (`a9264f9eb4ec6071a4b4cd5356bec2b8b58b5691`),
`restraints/stacking.py` and `restraints/phenix.py`, uses reviewed base-role atom
sets resolved through workbook mappings for modified-base stacking parallelity.
These sets include some mapped exocyclic atoms, not just ring atoms. Canonical
neighbors use Phenix's ordinary stacking path. Keep those reviewed selections;
Cedar's plane completion must not automatically enlarge the stacking selections.

Cedar repairs intramolecular dictionary planes: preserve each existing ring plane
and add only chemically supported missing members, with supplied restraint weights
and the existing source/native/numerical checks. The current rule covers explicit
neutral three-heavy-neighbor carbon with one double and two single bonds; it is
not a universal aromaticity or appendage-flattening rule. Do not flatten flexible
or tetrahedral groups, merge distinct planes, or infer chemical authority from
coordinates alone. The native inventory check must preserve NAR parallelity and
all unrelated restraints while allowing only the declared component-plane change.
See [coverage](../src/nasolve/cif_plane_coverage.py),
[candidate construction](../src/nasolve/cif_plane_candidate.py) and
[native comparison](../src/nasolve/cif_plane_native.py).

An unfamiliar base still needs correctly mapped, present, non-collinear atoms
that represent its intended base plane. NAR's selector requires at least three
mapped names; that count alone does not prove model presence or geometric rank.
Its warning plus generic stacking fallback is not proof of a working modified-base
stack. Retain those checks in Q06/Q07/Q12 rather than making plane repair a second
stacking generator. Existing reviewed atom sets need no automatic expansion just
because Cedar repairs a substituent's chemical restraints.

Known scientific limits stay in the existing jobs: DP correspondence is ambiguous;
nonstandard backbone/site adapters and H/charge/attachment authority need their
own evidence. PDU C5 plane completeness, its numerical target and 5PC source-H
questions are distinct. The full-model controls use different frozen pair/stack
intent and cannot substitute for one another. C191's isolated eight-DA refusal is
not a blanket Phenix/DA verdict; C198/C203/C219 establish other exact contexts.

Detailed C155–C219 evidence and resolved intermediate refusals remain in the
[methods](cif-doctor.md#complete-frozen-dictionary-requests-c171),
[ledger](cif-linked-native-registration-evidence.json) and
[prior queue at its exact commit](https://github.com/vecchioni-lab/NASolve/blob/654328105f193f25011fe927dc1db860cb82bca0/docs/cif-doctor-completion-queue.md#q04--bounded-automatic-recovery-and-durable-attempts).
Do not reopen completed intake/compiler/process work merely because an old note
called it the next step.

### Q05 — Ordinary PostMR continuation and immutable adoption

**Accepted for the explicit route and recorded controls through C284.** C221 checks
the complete restraint set before inspection; C222 opens an exact checked preparation without adoption. C223 now
publishes that exact choice as the initial REVIEW checkpoint, including a verified
fallback. Ordinary inspection, refinement and AutoSol readers validate the saved
producer/compiler/result binding. New manual/refined models preserve its ordered
restraints and checked phosphate connectivity. Malformed entries cannot silently
disappear; movement cannot silently sever a recorded phosphate connection.

Interrupted publication resumes under the existing request lock using the same
sealed receipt and exact attempt; no native rerun, newer-file guess or reselection
occurs. C223's initial schema-3 command was explicit; C224/C225 later connected
that publication to explicitly configured ordinary/campaign preparation. C278 now
has one actual refinement control. These later checks do not retroactively change
old receipt meanings or migrate legacy registries.

**C224:** `postmr --checked-preparation` now composes construction, one existing
owned attempt and exact publication, with honest fallback reporting and one proof
read at publication. Default preparation and campaigns remain unchanged.

**C225:** schema-2 campaigns can freeze `postmr.checked_preparation = true`.
The stage reuses ordinary checked preparation and records its actual ReadySet
outcome and genuine evidence. Campaign retry still starts a fresh run; standalone
recovery does not manufacture an interrupted campaign stage receipt.

C231 verifies that a real new compact request can use the same initial checkpoint
publisher and ordinary inspection/refinement-input readers after relocation.
Synthetic observation/map path fixtures test this handoff, not native MTZ reading
or diffraction refinement. Reuse that result rather than repeating construction.

C250 first protects checked-registry writes against stale snapshots: compare the
sealed registry identity under the existing kernel lock, preserve newer work on
conflict and refresh the live identity after success. This fixes an observed
lost-update risk and supplies the guarded save used by C251 alternatives.

C251 implements explicit later alternatives from the same frozen construction,
with schema-4 receipts and exact Coot/refinement readers. These are not claimed
coordinate descendants of a selected refined model. Interrupted saves preserve
intervening bookmarks/selection, and the sealed observation anchor now survives
dataset renaming. A single history replay supplies all published choices.
C252 executes actual stopped optional generation followed by a fresh successful
attempt, then publishes both choices without replacing the initial one. Relocated
Coot and AutoRefine input reads retain the exact selected model, five PHIL files
and two CIFs. Manual import/explicit selection and repeat publication preserve
the subsequent choice and all preparation files. A second relocation after manual
import also resolves the current child with its historical source path absent.
No native Coot edit or diffraction refinement is claimed; observation/map paths
are synthetic fixtures.
C253 retains the original Phaser model as phasing input and binds anomalous-site
validation to the chosen model's candidates/unit cell. Schema 5 and an immutable
site-reference/result let ordinary phase/map consumers verify that comparison
without changing the initial preparation or later selections. Focused controls
cover alternatives, manual choice, relocation, native failure and conflicting
publication. No automatic campaign continuation or native refinement claim follows.

**Native acceptance:** C270–C272 complete selected-model native AutoSol,
later-selection/relocated inspection and final native Coot loading for the explicit
A:5IU fixture. C273 reduces duplicate numerical work within exact inspection.
C274 closes **explicit completion of a sealed phasing result save**: new checked
launches observe their existing producer/group, bind the completed result and
intended report, and finish only after both are known stopped. A fresh complete
Phenix run, deliberate save interruption, relocation and repeat completion pass;
later selection survives. No new executor, child group or scientific validator.

Remaining recovery scope must stay visible: an interruption before the publication
receipt, unfinished native work, a shared/foreign/unknown group and a missing outer
campaign-stage receipt are not automatically adopted. Direct AutoSol still lacks
standalone isolated child ownership; inherited campaign supervision is unchanged.
Old unowned partial directories remain visible and unadopted. No guessed process
death, in-place native retry or fabricated campaign success. These are the explicit
supported-route exclusions above and Q16 release limits; reuse these owners rather
than starting another recovery stack.
C255 has separately reconciled Alder's exact HL phase-label fix into Cedar, with
unchanged native arguments and a real read of the documented DiU MTZ. This closes
the known phase-label correctness discrepancy on Cedar; C270 now supplies native
selected-model acceptance. The final AutoPhase naming task remains Q16.
For the anomalous-site connection, preserve these distinctions:

- The original Phaser model remains the phasing input; changing it to the
  modified preparation would alter the scientific protocol.
- Candidate heavy-atom coordinates and unit-cell context must come from the exact
  chosen model. Replacing only the model path would leave the old coordinate list.
- Save the chosen checkpoint/model identity and checksums through declared anchors;
  verify them when phases/maps are later consumed. A newly written field that no
  reader checks is not provenance. Preserve legacy meanings and refuse unsupported
  authority rather than silently ignoring it.
- Keep acceptance/review distances, source chemistry and Free-R rules unchanged.
  A later manual/refined descendant needs its own exact-model validation; do not
  relabel it as a fresh preparation from frozen construction.

Reuse the existing request owner and publication path;
do not build another recovery or chemistry framework. Preserve normalization and
anomalous metadata where actually available, without inventing ReadySet success.
Exercise cache reuse, missing/stale entries, repair, usable fallback, unqualified
failure and interruption through the real callers. C225 tests establish campaign
handoff/frozen intent, not fresh native execution of every chemistry outcome.
Reuse the existing constructor/continuation/publisher without rerunning Coot on
partial work. No default activation or broader chemical eligibility follows.

Optional failure should preserve a trustworthy model/restraint set and allow
useful work to continue. If no safe set remains, block only its dependent scientific
step while retaining reporting and recovery. Actual complete-restraint refinement
remains Q06; initial publication does not close that job.


The combined metadata writer now shares C09's native loop policy (C179), with
strict fresh endpoint acceptance and preserved legacy outcomes. C180 extends the
same writer to both partial-filter precedence directions, with actual native
before/after isolation and cold replay. C181 closes the explicit **selected
original/repaired runtime → ReadySet → exact native → public bundle** bridge.
Actual original and C140-restored repaired controls pass. Raw display-padding
mismatch, explicit-H change, missing evidence and timeout retain the exact selected
parent; a pre-repair baseline cannot authorize an endpoint. All historical choices
remain unchanged after relocation.

C182 derives current-installation settings without borrowing old test configuration.
C183 owns one immutable continuation execution and schedules at most one existing
lossless C140 correction, qualified by a fresh native endpoint. All five live controls
and complete cold replays pass. C184 binds it to the existing complete-request owner,
including interrupted/unknown child recovery, shared elapsed allowance and immutable
previous outputs; actual fresh recovery and optional repaired fallback pass.
C223–C225 and C276–C278 subsequently connect ordinary callers/checkpoint publication
and the recorded normal native refinement control. Do not reopen that completed
integration because an earlier milestone called it the next step.
Preserve pre-construction source/producer lineage and exact NAR intent. No second
recovery owner or unqualified pre-repair fallback should be introduced.

Done when recipes/models containing modified components reach final ReadySet
consumption and exact native qualification through ordinary entry points, then
publish one internally consistent selected model/CIF/PHIL/checkpoint. Cover newly
mutated and already-present residues, partial failure, valid fallback, latest
versus selected inspection and replay without historical host paths. Do not mix
an older model with newer dictionaries, rewrite a prior checkpoint, or promote
report-only findings into unreviewed universal gates.

### Q06 — Qualify the actual refinement consumer

**Measured 7 December 2026.** The native Phenix A:T hydrogen bonds and
adjoining angles opened the short 5LNA contact from 2.018 to 2.405 Å across
matched three-cycle refinements. Most of the opening followed the tighter
distance widths. Ordinary pairing edits and native hydrogen bonds removed
the same three local steric contacts. The reviewed NARestraints option now
generates the declared native pairs. The six-site ordinary AutoRefine restart
retained the chosen recipe, all 50 pair distances, all 92 adjoining angles
and all 57 pair/stack planes. Its two sulfur links belong to the same ASU.
The remaining combined check is to choose one coherent recipe during checked
PostMR and reopen it with the original dictionaries and registered
crystal-image phosphate continuations. The original 5LNA manual checkpoint
supplies the exact observed MTZ from that native experiment. Its 1,265-atom
canonical model also matches the Coot construction. The image registration
uses a later protected cut, and the five-lock input has 1,275 atoms. Both
coordinate sources still need their own ordinary lineage. The historical
parent also carries 73 explicit pair bonds, 124 angles and 86 relative
planes under the original atom labels, with automatic secondary structure
disabled. A manual child inherits that file. Choose the pair recipe before
starting the recut refinement so both policies are not applied together.
The read-only comparison is at
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/geometry-weight/five-lock-lineage/manifest.json`.
AutoRefine appends extra restraints to the inherited set.
[Six-site restart and matched opt-out](#restarting-the-six-site-pair-restraints). On public 1BNA, the current PostMR builder honored
an explicit A:T geometry choice exactly once. A test-only blanket switch
to native pairs bypassed the explicit-recipe hook, and the existing
once-only check correctly refused the output. The future option needs to
retain explicit user choices and the source-bound chemistry of working
aliases.
[5LNA geometry, controls and software](#native-hydrogen-bonds-angles-and-planes-in-5lna).

The [next comparison](#the-next-small-steps) uses the completed C586–C589 observations. The dated entries below preserve the scope of individual controls. [PDU chemistry and cycle-by-cycle evidence](backbone-chemistry.md#when-the-b4-tip-left-the-ring-plane).

#### Crystal phosphates after an asymmetric-unit recut

**The first ordinary numbered restart is complete (C548).** On a separate copy
of the PDU:PDU run, ordinary AutoRefine fitted the named manual child for five
cycles. The B7 O3′–B1 P bond finished at 1.638 Å in its registered image.
The seven inherited restraints, eight native linkage terms and original
work/free assignments were verified. The fitted child is available for review.
The previous selection and earlier checkpoints were preserved.

**The relocated second fit is complete (C549).** The saved construct
declaration and fresh native capture of refine-006 produced refine-007.
After five cycles the bond measures 1.642 Å, with O3′–P–OP1/OP2 at
104.90°/114.12°. All 124 original free flags survived. The saved-continuation
inspection reads each child's own applied forces and final coordinates.
A missing declaration or a different starting model's receipt stopped before
creating the next round.

**Extend the joint checks to other cuts.** The [ordinary PDU restart](backbone-chemistry.md#two-crossovers-in-the-pdupdu-test-scaffold)
already carried two registered groups through consecutive fits.
[Birch and Pine inputs](cif-doctor.md#fit-a-verified-cut) keep the original
crystal images for the native constructor, even if the display moves a cut.
Before fitting any new coordinate representation, verify equivalent
scattering, strand chemistry and pair assignments. Extend the controls to
other screw operations, translations and displaced junctions. A true nick stays
open. An ambiguous partner requires review. Check both nonbridging oxygens,
nearby clashes, handedness and the original free set after motion.
Willow's [coordinated roadmap](https://github.com/vecchioni-lab/NASolve/blob/willow/docs/topostitch.md#coordinated-phosphate-recut-follow-up)
owns placement and recutting. Space group alone cannot establish bond intent.

**Check phosphate direction before and after stitching.** The 5LNA
source already had an inward-facing A111→A112 phosphate before the
sequence-contiguous recut. Both newly chosen crystal boundaries pointed
outward. Cedar owns the chemistry reading and a bounded comparison of
alternative backbone poses. Pine/Willow owns the same-image comparison
across a change of representative. Check both ester bonds, local sugar
geometry, nonbridging oxygen directions, clashes and handedness after a
real refinement. Include a true nick, a crossover, a labelled-oxygen
swap and a stereospecific substitution among the controls. A physical
repair and a change of labels require different evidence. [Scientific
scope](backbone-chemistry.md#checking-the-direction-of-a-repaired-phosphate).
Use deposited 5W6W and the six standard W templates as the inward/outward
A12 controls. The archived DF–Hg–DT and PDU:PDU inputs inherited different
poses. Two matched five-cycle metal refinements retained the two opposite
A12 directions. Correcting the local sugar angle also compressed the
neighbouring pair and increased final free R. Keep the outward child as
a comparison. `phosphate-image --duplex-partners` can now measure each
model and named checkpoint. The future automatic intake needs an assigned
continuous duplex arm and a separate chemical and diffraction comparison
before adopting any repaired metal model.

**Read the processed deposition separately.** A returned model preserved all
ordinary steps while omitting the two declared crystal links. Its validation
report assigned those two covalent distances to symmetry contacts. Compare
the uploaded and processed coordinates using the existing deposition reader.
Carry the missing records to biocuration and check the next returned model.
Routine adoption awaits that external outcome and the scientific stress tests.

C573 now reads the written final PDB and the actual Phenix bond and angle
targets for any named residue or the whole model. The PDU test covered
924 bonds and 1,323 angles across 42 residues. An independent FT–Hg fit
exposed a starting-versus-final GEO mix-up and verified the final table
across its 42 nucleotide residues. Empirical wwPDB targets and reslice
correspondence remain separate work. [Native geometry screen](cif-doctor.md#checking-bonds-and-angles-in-the-refined-model)

**Queued for Cedar and Willow · check ordinary DNA geometry before upload.**
Cedar should screen every standard nucleotide in the final coordinate mmCIF,
including atoms held fixed during refinement. Use the applicable wwPDB reference
for bond lengths and angles. Report the residue, atoms, observed value, target,
standard deviation and Z score. Willow should run the same check before and
after reslicing, matching the same physical atoms across crystal copies so an
inherited outlier can be distinguished from one introduced by the move.

The first control is the saved 5LNA OneDep return. Recover its three long sugar
bonds and three angles (two thymine N3–C4–O4 angles and one O5′–C5′–C4′ angle)
across four ordinary residues. The corrected A112 sugar angle should clear.
The installed deposition reader reproduced all six historical 5LNA findings.
The revised file cleared all six against the reported ideals and widths.
A limited local scan using published base, sugar and phosphate references
found the same six candidates. Three sugar-bond classifications depended on
which pucker reference applied. The published-reference screen covered 1,524
terms in revised 5LNA and 1,572 in the accepted 3LNA coordinate control,
with zero flags in either. This qualifies the named control and leaves the
general prospective assignment of all deposition targets open.
Use the existing [deposition checks](pdb-deposition.md) for the two genuine
symmetry phosphodiesters. This item is a read-only audit before submission.

Use the passed 3LNA and 5LNA entries as paired controls for this Cedar/Willow
milestone. The [deposition guide](pdb-deposition.md#what-the-locked-dna-depositions-established)
records the observed outcome and the distinction between local candidates and
an identified submission. Extend the same read-only check to modified sites
using their actual component, stereocentres, base attachment, ring closure and
both polymer neighbours. Report standard-library and component-specific
targets separately. Preserve the source and parameters of each target.

The downstream constructor should first try the supplied definition on the
existing scaffold. Where local refinement leaves a cage distorted, compare
a reference-supported connected pose with the unchanged parent. Verify the
two sugar–phosphate joins, chirality, nearby pairs, stacking, displacement
and the same free reflections after releasing any temporary coordinate holds.
Record which improvements survive release. Leave selection with the operator
where the maps allow multiple poses. Willow owns the identity and images
across a recut. Cedar owns the chemistry checks on the written model.

**Alder final-stage reporting holdover (2026-11-17, `ccb5e769`):** a passive exact-
endpoint replay localizes one DF child's final R/B shift inside native
`update_all_scales`. XYZ, occupancy, fp/fdp, phase probabilities and F_mask remain
unchanged; scales/F_calc/B and scaled observations change. The final synchronized
model is not the earlier cycle's printed R/B state. Reuse Hazel's compact staged
receipt before attribution; no isolated backtrace/mask/scaling cause or native bug
is established. Do not alter weights/targets or promote the endpoint to hide it.

**Current consumer route through C307:** `autorefine --checked-plane-forces`
explicitly uses the qualified local Phenix implementation, complete ordered plane
parameters and the existing immutable AutoRefine/checkpoint owners. Actual
zero-cycle model setup precedes refinement and has separate outputs. Corrected
ancestry, including manual children, cannot silently drop the correction. C298
passes five cycles and relocated cold reads; C299 passes actual CLI continuation
for one cycle and relocated inspection of both old/new request formats. No native
code is executed during inspection. All defaults and chemical targets are fixed.

The evidence chain remains in the existing ledger: C286/C287 printed 45 planes
and 58 parallelities; C289 ordinary raw full-objective forces fail 17/20 sampled
directions and correction passes 20/20 at the same score; C291–C294 qualify
five-cycle/fork/replacement-manager mechanics; C296 checks all constructor
parameters; C297 checks exact native source/platform and restores bindings.
C293's diagnostic normalized-score assertion, C298's argument-only preflight
failure and C299's incorrect outer preflight-PDB assertion remain preserved.
The latter happened after a successful CLI refinement; separate readback completed
without rerunning it. None of these observations diagnoses the collaborator's PDU.

C300 carries the explicit choice through schema-2 campaign recipes and Doctor
API/CLI. C301 corrected canonical/modified serial authority; C302 separated owned
repair storage; C303 removed repeated pure validation within a frozen allowance.
C304 then completed A:PDU preparation and five-cycle refinement, and C305 completed
the related G:5PC campaign. Both relocated cold reads pass. All 45 planes and 58
parallelity groups survive with their recorded strengths and all three local sugar
signs are retained. These are mechanics controls on substituted scaffold data, not
modified-crystal structure solutions.

C304's PDU triple bends beyond the unchanged coordinate screen. C306 identifies
wrong-looking adjacent single-bond targets in both controls, including 5PC despite
its scoped triple PASS. C307 adds source-typed comparisons and isolated numerical
candidates; the exact native interpretation of MMFF candidates changes only the
selected distance. The detailed current numerical gap and next experiment are
recorded once in **Pipeline position** above. Reuse those completed construction,
recovery, delivery and force checks; do not start another identical campaign to
rediscover them.

**Historical C317 next step is complete:** C318/C319 qualified final output-state
synchronization; C333 delivers the chosen numerical target through the existing
owners. Do not reopen those tasks. The current Q06 work order is recorded once
under **Pipeline position** above. Remaining bending still requires evidence from
the whole neighborhood and effective refinement forces; a diagnostic PHIL override
or corrected target alone is insufficient. Original selected results and the
PDU:PDU symmetry-linked B:1 case remain separate. No SDK edits, default activation,
broad platform qualification or complete scientific acceptance.

C290 separately checks the current ordinary PDU A:12/B:4 construction against the
original accepted MR. Parent-chi deviations are 0.027°/0.006°, closing this control's
old construction flip. It stops before dictionary repair at the previously known
raw-W B:1 incomplete-phosphate ambiguity. C295 records Simon's correction:
B:1 is intended to continue covalently through symmetry, retaining P/OP1/OP2
without OP3; his earlier free-OH answer is superseded. The nearest observed
candidate in that experiment was B:7 O3′ under `-x+y,-x,z`, 3.34019 Å
in the original/prepared models. Simon subsequently confirmed B:7 and B:1
as the covalent endpoints on the retained central strand. The
[scaffold convention](backbone-chemistry.md#the-central-strand-in-the-5w6w-scaffold)
records that decision and the independent image check. C290 itself made
no atom edit or native link.

**Pine/Cedar convergence (Simon and Linden, 2026-11-14):** Pine owns editable
declared topology beyond the asymmetric unit: atom identities, exact operators
and lattice shifts, continuation versus terminus/nick, uncertainty and edits.
TopoStitch is the front-end preview; Cedar reports whether effective dictionaries
and native restraints enforce that intent. Carry declared intent, coordinate
support and consumer capability separately. Changes/reslicing retain prior choices
and map both endpoints/images explicitly, flagging unresolved mappings instead of
silently dephosphorylating, adding OP3 or guessing a new partner. D:1's existing
complete terminal-phosphate authority remains separate. Reuse W48/W49/W50 owners;
do not create a second Cedar topology registry. This is a planned shared contract,
not implemented symmetry-link support. C111 already demonstrated low-level angle/
plane energy agreement for two image operations, but PHIL exposure, force mapping,
manager integration and nonbonded exclusions remain unqualified. Do not activate
a lone symmetry bond without those surrounding terms. Finish the bounded
native-consumer work; track this integration dependency without silently bypassing
the B:1 guard or reopening the whole symmetry-restraint project.


**Open chemical-survival gate; the explicit consumer mechanics above are already
qualified for the recorded build.** C206 adds an explicit achieved-geometry
requirement: check parent-to-mutant
orientation, local trigonal geometry, retained ring planes and exocyclic coverage,
alongside triple-axis terms. Keep native membership, numerical consistency,
chemical target plausibility and achieved geometry distinct. Its successful
fixed-backbone diagnostic does not close this package.
C23–C26 identified the parallelity-gradient accumulation defect; C147–C150
proved diagnostic corrections, and C291–C300 subsequently qualified the explicit
ordinary route described above. Unmodified/default Phenix is not covered by that
qualified route.

Record exact installed capabilities/source/version and test the actual supported
refinement path with complete NAR pair/stack restraints. Decide an explicit,
reviewed compatible route or report an unsupported consumer; never silently patch
an installed SDK or drop restraints. Done when the selected repaired bundle is
consumed by ordinary refinement with preserved observations and Free-R authority,
source hands, terminal intent and exact custom membership. A bounded mechanics
success need not solve the test structure, but must establish the advertised
consumer behavior. Document unavailable formal-charge APIs honestly.

**Explicit post-refinement survival check (Simon, 2026-11-14):** Simon reports
that an earlier Cedar-built PDU sent to a collaborator looked well formed before
refinement but distorted afterward. The exact files, Cedar revision, native
version, settings and before/after coordinates are not yet identified; this is a
reported downstream failure, not a diagnosed mechanism. Keep it in Q06, then
reuse the control in Q07. Q04/Q05 handoff is already complete for its supported route;
this downstream chemistry question does not reopen it.

Run the actual supported Phenix refinement with the selected complete bundle.
Compare the built model, ReadySet output and final refined model: ring geometry,
C5 trigonal geometry, the ring–C5–propyne plane, propyne internal geometry and
intended glycosidic/base orientation; retain sugar stereochemistry, phosphate
intent, base-pair/stacking membership and Free-R authority. Inspect effective
native proxies/targets/weights as well as final coordinates, so a beautiful input
or a CIF plane listing cannot masquerade as successful restraint application.
Distinguish wrong/missing/dropped restraints, atom-name remapping, weighting,
native-consumer defects and ordinary data-driven movement. Use source connectivity
and geometry rules, with PDU and a held-out related substituent as controls—not a
PDU-name repair switch. Chemical survival across the advertised supported
chemistry remains unproven until these checks pass; completed explicit consumer mechanics alone do not
establish that result. On 19 November Simon chose to test the patch with the
retained matched controls. The original collaborator refinement remains undiagnosed
and is not a closure prerequisite.

### Q07 — One mixed-scaffold ordinary acceptance run

**Open. Depends on Q02–Q06.** Retain all eight original pairs on one scaffold: K:X, D:T, Z:P, B:S, PDU:A,
5PC:G, 5CM:Q and DF:A, with **ATL alongside the existing pairs**, not PDU paired
to ATL.
Use explicit recorded identities (DF is the laboratory alias for A1AAZ), broken
PDU and source-changing DF inputs, and the same generalized recovery rules.
C146–C150 establish connected ATL, exact 201 custom restraints, repaired PDU/5PC
numerics and endpoint mechanics; they do not close ordinary adoption/refinement.
C416 reconfirmed all nine site pairs on one 42-site model and all 201 native
custom restraints by atom identities, targets, weights, origin and multiplicity.
No diffraction data entered that geometry-only calculation, which reached its
iteration budget. Its older PDU attachment target and plane membership differ
from the current ordinary dictionary. Both numerical dictionaries already
contained their respective sugar–base targets before Phenix applied them.
Their heavy-atom connectivity agrees, while the bond orders for P–OP1, P–OP2
and P–OP3 differ between the isolated definitions. The newer dictionary also
has two additional phosphate hydrogens. Read the linked model and declared
end intent before assigning a phosphate state. Retain the mixed recipe and this prior
evidence when qualifying Q07 with current sources. The nonmetal DF:A endpoint
also provides a separate geometry control. Several conditions differ from the
DF–Hg–DT refinement, so the two endpoints cannot isolate the role of mercury.

**First ordinary experiments.** C422 compared all 42 site identifiers with the
current host. The actual catalogue and ordinary input reader resolve all 13
changes. Without ATL, the other 12 plan normally. Neither planning check builds a
model or establishes pair restraints.

1. Reuse the existing W-frame restraints. On the archived model, current
   NARestraints and the ordinary W-frame preparation regenerate all 201 earlier
   requests with the same atoms, targets, weights and multiplicity. They also
   request one shared plane for each of the nine named pairs and the canonical
   A:13/B:3 flank. Appending the old restraints would duplicate the originals.
   C427 subsequently confirmed every request against the native restraints on
   a fresh mixed model, including each plane member and weight. Preserve the ends on that model.
   The archived mixed D:1 has O5′ alone among the phosphate-end atoms. The
   proposed G:5PC fixture explicitly allows OP3 at its phosphorylated D:1.
   Both fixtures have O5′ without P at B:1. The separate symmetry-linked PDU:PDU
   B:1 requires P/OP1/OP2 with no OP3. Preserve each experiment’s own intent.
2. Connect the existing source-bound locked-sugar placement and bridge to the
   ordinary A:11 mutation. Reuse C143’s opposite C3′/C4′ hands as a refusal
   control and C145/C146’s base anchors and two native junctions as positive
   controls. Check all four source hands, both O3′–P lengths, all eight junction
   angles, both ATL:A contacts and unaffected sites. Recompile pair/stack atom
   selections against the constructed model. C149 already measured the two
   junctions at 1.606 and 1.610 Å after geometry-only optimization. It exhausted
   its iteration budget and kept the input selected.
   C425 recovers the measured DP and IMC orientation errors in ordinary Coot.
   C426/C427 built all nine pairs through explicit locked-sugar placement.
   The fresh native manager received both backbone bonds (1.607 Å targets) and
   all eight chemical angles. The outgoing bond and angle begin at 1.839 Å and
   141.55° (119.7° target). The seed assigns B=20 Å² on a 166–320 Å² host
   site. Establish how to carry host displacement through mutation and handle
   the initial strain before ordinary mixed refinement. Keep the seed itself
   as an immutable construction control. C428 found 110 B resets among 132
   coordinate-identical scaffold atoms. C429 tested a host-based alternative
   on a 5PC site whose original base had a single recorded B. Eight of the
   ten generic host bases had nonuniform B values. C433 now transfers measured host B values for
   unchanged sugar and phosphate atoms. A defensible initial B for new base
   atoms on a nonuniform host is still open when the base differs. C465 can
   transfer all nine measured B values across an exactly graph- and role-matched
   base even with a different sugar. The two original ATL junction lengths remain
   1.595 and 1.839 Å. Historical coordinate-only
   restorations keep their recorded interpretation. C318/C319 already handle the separate issue
   of writing consistent B values at the end of native refinement.
3. C430 transferred three ordinary component dictionaries onto the nine-pair
   scaffold with freshly derived site modifications. Phenix applied 1.470 Å
   terminal targets at both PDU and 5PC, and the ordinary DF thione target at
   1.638 Å. All three sites reproduced their ordinary covalent and local plane
   restraints. The ten remaining components in that native comparison still
   use the older definitions. C431 then froze and reopened one pending request
   with all thirteen current sources, every selected site, all 38 backbone
   links and all 211 frame terms. C432 executed it once and stopped at 5CM’s aromatic annotations. C434/C435
   qualified three original exact bond representations and one source-declared
   five-ring beside C=S. C436 then acquired all thirteen in isolation with eight
   matching snapshots reused. Linked preparation stopped at singly bonded
   anionic OP3 in 1AP. C438–C439 qualified this same-ASU leaving group.
   C444–C448 resolved the source-ring plane screen and followed two contrasting
   single-site controls through diffraction refinement. C449 combined all
   thirteen current definitions with the proven numerical repairs. C450 then
   obtained those same three sites' local terms ordinarily on the twelve-component
   DNA route. Seven stages recorded three supported plane changes, two bond-target
   changes and two explicit findings of no supported plane completion.
   Packaging the combined evidence stopped before the ordinary endpoint.

   C455 verified each of those seven transitions, selected the combined
   dictionaries after an independent native derivative check, and reopened the
   compact publication after moving it. C457 qualified the new outer owner
   against the original partial files, known-stopped recovery and fresh completion.
   C458 completed the actual twelve-component ReadySet round trip. C460
   separately reproduced the selected endpoint on relocation; its original
   attempt has a verified failed publication. C461 registered a fresh twelve-change
   parent. C466 completed its five-cycle diffraction child. C463 binds the
   two-ended ATL reaction to the complete request for separately placed atoms.
   C464 and C467 retain the old stopped attempt and its independently relocated
   fallback. C468 completed the fresh request and C471 reopened the new
   named-atom alternative on the exact checked endpoint. C472 tested isolated
   rigid motion and phosphate torsions against both junctions and the two pair
   distances. The outgoing link shortened as the pair contacts worsened.
   C478–C480 tested that neighbouring flexibility with a fresh crystal-image
   contact search. A single extra receiving-phosphate rotation kept the two
   central links at 1.610 and 1.603 Å, retained the source hands and brought
   the paired contacts to 2.873 and 3.171 Å against 2.8 Å. A fresh Phenix
   reading preserved the eight covalent and plane categories, all 211 frame
   requests and the nine measured base B values. The two neighbours were
   allowed to move, so check both outer junctions and all three pairs as well.
   C481 independently recompiled all 211 frame requests on the moved model
   and preserved all 869 named atoms through ReadySet. C483 tested that
   placement against diffraction before changing ordinary construction. All
   four sugar centres survived, both pair contacts shortened and the outgoing
   O3′–P–OP2 angle ended at 112.5° against 108°. Two overlaps exceed 0.4 Å,
   one with the preceding sugar and one within ATL. C494–C497 then built
   all thirteen substitutions through the ordinary owner, checked cache reuse
   and changed-source rejection, and registered a five-cycle child against
   the host observations. The compact ledger records the native pair/stack
   membership, unchanged intensities and flags, four source sugar centres and
   final geometry at PDU, 5PC, DF and ATL. The local contacts and unfamiliar
   eight-residue challenge remain open.

C591 distinguished the local contacts in two different locked-sugar experiments.
The earlier placement control (C483) ended with DG A:10 C2′ close to ATL A:11 O4′,
and an internal ATL C6–C6′ contact. In the registered thirteen-change model (C497),
the two contacts instead involved the preceding sugar **A:10 C2′ to ATL A:11 C6**
(0.572 Å overlap) and the following backbone **ATL A:11 C2′ to A:12 O5′** (0.557 Å).
Both are between neighbors in the same crystal copy. Through the second five-cycle
round, the largest printed overlaps on ATL C6 and C2′ changed to 0.586 and 0.528 Å.
The compact second-round record names the two ATL atoms. It lacks the opposite
endpoints, so those measurements alone cannot show that the partners were identical.
The original temporary model and GEO at the declared C505 location have expired.
The pair distances, both covalent junctions and the four sugar stereocentres
have their own retained measurements.
Use `--contacts-at A:11 --min-contact-overlap 0.4 --json` on the next native
return to save both endpoints, crystal operator and van der Waals reference in a
small record. A new fit is only warranted by a distinct chemical or placement test.

Done when an ordinary invocation acquires or repairs the necessary dictionaries,
qualifies the selected state and produces inspectable refinement artifacts with
all intended pair/stack membership, source centres, phosphate/H state and unaffected
sites checked. Include cache reuse and one changed-source rejection. Report
nonconvergence, residual strain and scientific uncertainty separately. A one-off
runner that chooses its repair from an ATL/PDU name does not satisfy this package.

**Queued closure challenge — held-out mixed modifications (Simon, 2026-11-03):**

C592 fixed the eight sites before construction. Four pairs on the original
42-site W frame are A:4 LCC / C:12 2MG, A:7 5MC / C:9 SJO, A:11 URX /
B:5 6MZ and A:19 UY1 / D:4 AS. LCC has the oxygen-bridged locked sugar.
URX has a different carbon bridge. UY1 is a C-nucleoside. The design asks for
one sulfur on the original D:4 OP2 side and an internal monoanionic linkage
from D:3 O3′. The free AS source is neutral and supplies no absolute phosphorus
stereo assignment. A compatible amide-linked PNA segment remains a separate job.

The ordinary recipe reader accepted all eight codes. NARestraints 1.1.3 wrote
ten Watson–Crick bonds, sixteen angles, four paired-base planes and four
parallel groups. Phenix 2.2.1-6174 bound every selection against the eight
separate source atom inventories. All sixteen flanking backbone links in the
unmodified host measured 1.596–1.629 Å in the same crystal copy. Five sources
matched an existing strict attachment pattern. UY1 exposed the earlier PSU
workbook assumption in this new design. URX's bridge and AS's sulfur remained
outside the ordinary oxygen-phosphate patterns. The default all-eight
construction plan stopped at LCC. The explicit single locked-sugar route has
a separate source-state gate. These results establish that Phenix can resolve the
requested atoms. C623 subsequently identified an incorrect oxygen on UY1.
The eight-site constructed and refined models remain outstanding.

C593 compared the complete named atom and bond graphs in wwPDB and Phenix
2.2.1-6174 for PSU, P2U, B8H and UY1. Each sugar C1′ bonds to C5. NARestraints
had inferred N1 and mapped C1′ to the thymine methyl role. The upstream correction
names both ends separately and keeps N1 in the base. All 614 other records read
back identically. Across the eight separate monomer inventories, native Phenix
bound the same ten bonds, sixteen angles, four planes and four parallel groups.
Only UY1's sugar C1′ left its pair plane and parallel group. Six of the eight
source graphs now match an existing attachment pattern. An old loader paired
with the corrected workbook is reported as an explicit conflict. [Upstream
workbook, loader and exact source comparison](https://github.com/vecchioni-lab/NARestraints/pull/6).

In the four independently admitted substitutions, Coot 1.3.3 first received
C:12 DG → RNA G as the parent for 2MG. It returned success from the mutation
call and then read the residue back as DG. Construction stopped before writing
the model. In a separate D:4-only construction, Coot wrote AS with P–S at
2.130 Å and an internal OP3 at 1.623 Å. The two adjacent O3′–P links changed
from 1.612/1.602 Å to 1.865/1.338 Å. Ordinary phosphate preparation refused
the missing OP2 and produced no prepared model. Retain that check. A valid
return needs the sulfur on the specified side, the linked charge and leaving
group, and acceptable flank geometry. The neutral isolated AS dictionary alone
does not establish those facts. Neither control reached diffraction refinement.

C594 now reports the requested and returned residue when Coot's own script
sees an identity mismatch. An independent C:12-only control gave RNA G
requested and DG returned. The raw sulfur control and ordinary preparation
refusal remain separate. In the C105 archive, 31 of 596 checked component
sources contain a P–S bond. Of those, 22 contain one terminal sulfur, six
two terminal sulfurs and three a sulfur bridge. Another 44 contain sulfur
without a P–S bond. Qualify each source and the intended side of the bond.
Typical phosphodiester OP2 rules cannot select a phosphorothioate configuration.

C643 tested this on six actual sulfur linkages in the 2.17 Å 1D97 crystal duplex. ReadySet preserved the 312 coordinates, occupancies and B values. Without its dictionary, Phenix treated all six P–S pairs as nonbonded. With the dictionary it installed the six P–S bonds, but at each phosphorus it supplied only three of the six angles and no signed phosphorus chirality restraint. All 18 missing angles involved the preceding O3′. The nonbridging P–O target was 1.653 Å, compared with 1.468–1.490 Å in the deposit. Changing only the component group from `non-polymer` to `DNA` left all 18,394 printed geometry lines identical. ReadySet 2.2.1-6174 completed using the coordinate-equivalent PDB. Its two mmCIF input forms failed in their readers. This trial used fixed coordinates throughout. [Cruse and colleagues, crystal structure](https://pubmed.ncbi.nlm.nih.gov/3108513/).

A separate comparison identified the sulfur side from the component bonds, the documented preceding O3′ and the deposited coordinates. Both sites in the known Rp crystal 5JLW agreed with the design. Both sites in its Sp partner 5JLX gave the opposite hand. The seven sulfur sites in the minimized NMR model 8PSH agreed with the intended side, including the exact AS at A:6. Its P–S distance was 2.130 Å, while the two Rp crystal sites in 5JLW were 1.950 and 1.959 Å. Keep the source of a starting length explicit. These structures establish a geometric comparison and supply no universal force constant or atom charge. Dithio and bridging-sulfur sources were excluded by connectivity. [Matched crystal structures](https://pmc.ncbi.nlm.nih.gov/articles/PMC5096788/). [NMR duplex](https://www.nature.com/articles/nsb0498-271).

C644 made the isolated-source distinction available through `cif-doctor catalogue --sulfur-phosphates`. The current workbook supplied 618 records and 599 distinct codes. Of 596 available sources, 31 have phosphorus bonded to sulfur. Twenty-one centres have one carbon-linked oxygen, one retained terminal oxygen, one declared leaving oxygen and one terminal sulfur. Six centres carry multiple sulfurs, three have a bridging sulfur and VSN has an oxygen bridge to another phosphorus. PST names its leaving oxygen OP2 and AS names it OP3. These roles matched the separate source and coordinate comparison for AS, SC, GS and PST. Source formal charges and P–S orders are recorded as written. A clean wheel reproduced all 31 readings after relocation, with the product checkouts unavailable. Omitting the optional fields recovered the entire ordinary catalogue report exactly.

In Phenix 2.2.1-6174 the standard DNA detector requires the two nonbridging oxygen names before it examines the backbone bonds. Both SC input dictionaries stopped at that check. An ordinary DG from the same deposit passed. The existing D:4 DA has all six phosphate angles within the ranges measured across the six 1D97 sites, using the intended OP2 side for the comparison. Preserve the starting frame as a control. At C644 the next test was the explicit linked definition. The 5JLW/5JLX angles were reserved for comparison after specifying the diagnostic targets.


C645 added the optional [coordinate measurement](cif-doctor.md#measure-a-declared-phosphorothioate-link). An installed copy measured 17 sites in four public structures before and after moving both inputs and installation. In fixed-coordinate Phenix 2.2.1-6174 the six 1D97 sites initially had only automatic incoming bonds. Explicitly applying the link produced six bonds, 18 missing angles and six signed phosphorus restraints. Merely supplying the same CIF kept the original result. Reversing the prescribed hand reversed the signed target. All 312 coordinates and 4,294 unrelated printed entries agreed.

At the four reserved 5JLW/5JLX crystal sites, the angle between sulfur and the nonbridging oxygen was 124.0–124.8°. The angles to the ester oxygens were 106.1–108.2°. Two representations of the same capped monoanion gave 124.5° and 125.3° in Phenix eLBOW’s RM1 calculation. Their P–S lengths were 1.902–1.904 Å, compared with 1.950–1.964 Å in the crystals. The geometry supports treating the oxygen roles differently. These equilibrium calculations and related observations supply no empirical restraint widths. [Paired crystal structures](https://pmc.ncbi.nlm.nih.gov/articles/PMC5096788/) · [Independent parameter study and supplementary tables S2–S3](https://doi.org/10.1093/nargab/lqae058).

C646 placed sulfur on D:4’s original OP2 side in a copy of the four-site parent. The other 859 atoms, all occupancies and all B factors stayed fixed. Both O3′–P distances remained 1.61 Å and 1.60 Å. The five input dictionaries and six restraint files were identical to the parent. Without an explicit nucleotide dictionary, this Phenix treated AS as arsenic. Its analogous 1D97 control treated SC as scandium. ReadySet supplied the intended nucleotide but gave an eight-atom sugar plane, a C2′–C3′ bond of 1.223 Å and no signed sugar centres. An explicit incoming link restores four angles and the phosphorus hand. The outgoing link recovers the parent bond, four angles and three torsions.

Two independent numerical definitions now distinguish the sugar problem from the phosphate problem. Transferring the unchanged DA sugar and adenine recovered all 61 positive-weight native terms, including the three signed sugar centres. The current CCP4 AS dictionary independently targets C2′–C3′ at 1.526 Å, P–S at 1.949 Å and P–OP1 at 1.509 Å. Removing its declared leaving oxygen and the outgoing O3′ hydrogen gives an internal formal total of −1. The written charge and native charge readback are separate. With one signed link owning phosphorus, all 193 original user restraints and all 3,598 bonded and plane entries without D:4 were retained. Geometry minimization requires the existing alternative-torsion conversion for the CCP4 sugar. The four-site result remains the accepted diffraction evidence. [CCP4 AS source at the tested revision](https://github.com/MonomerLibrary/monomers/blob/0af022bf6f7c401d59c7bf106e6709fc5f57c3d4/a/AS.cif).

When only the 21 D:4 atoms could move, the raw ReadySet dictionary drove C2′–C3′ to 1.237 Å and the UY1 O2···N6 contact to 2.188 Å. C1′ retained its chiral sign as its volume fell from 2.41 to 0.05 Å³. Using the linked CCP4 phosphate with the source-matched DA bonded terms recovered 1.514 Å, 2.745 Å and 2.42 Å³. Changing the N9 nonbonded type alone had no measurable effect in either matched comparison. Restoring the three ordinary oxygen-backbone torsions gave a modest shift in the CCP4-only control. Weights for genuinely sulfur-dependent torsions remain open.

Two matched, unselected one-cycle Phenix refinements used the same 2,267 host observations and 125 original free reflections. With ordinary DA at D:4, Rwork/Rfree were 0.2270/0.2311. With sulfur they were 0.2330/0.2638. The sulfur model retained C2′–C3′ at 1.513 Å, P–S at 1.934 Å, its signed phosphorus restraint, both flanks at 1.582 and 1.605 Å and the UY1 O2···N6 contact at 2.802 Å. Both arms retained the 16 other modified-sugar hands, 50 pairing distances, 86 angles, 57 plane parallels and six protected terminal phosphate angles. Three D:4 contacts in the sulfur return exceeded the 0.4 Å overlap screen. Phenix printed 36 ordinary backbone links and two from the explicit link CIFs. Independent comparison with the two site selections and their source definitions accounts for all 38. The ordinary reader requests review for those two. Its next qualification needs the source identity, selected endpoints, targets and uncertainties together. The host data establish how these models behaved under refinement. Sulfur occupancy at D:4 and five-site ordinary preparation remain open.

The two public crystals provide a check on real sulfur. We omitted the nonbridging sulfur and oxygen together at each of two sites in each crystal, held all other atoms fixed and calculated difference maps from working reflections only. In 5JLW (2.09 Å), density at the deposited sulfur exceeded density at its oxygen partner by 6.64 and 5.09 map standard deviations. In 5JLX (2.75 Å) those differences were 1.43 and 3.24. Each difference is expressed in units of the whole-map standard deviation. The 1,300 and 456 respective free reflections were excluded before scaling and map calculation. Only 32 usable anomalous differences were available across the entire 5JLX crystal. The model-phased omit readings support the known sulfur side in these examples. They supply no general hand-assignment threshold. [5JLW](https://www.rcsb.org/structure/5JLW) · [5JLX](https://www.rcsb.org/structure/5JLX).

C647 reopened the actual AS ReadySet output through the existing PostMR check. Both the single-component and combined dictionaries were quarantined. They put C1′, C3′ and C4′ under a tight plane and labelled three sugar bonds aromatic. The ordinary source-preserving builder qualified an isolated AS in one fresh attempt. Phenix verified its declared geometry in two fixed-coordinate reads. On the 860-atom scaffold with the two explicit links, that dictionary restored signed restraints at all three sugar centres and targeted C2′–C3′ at 1.529 Å. It still expected OP3 and targeted P–S at 1.868 Å and P–OP1 at 1.572 Å. The linked monoanion comparison targeted 1.949 and 1.509 Å respectively. All 193 supplied restraints and all 3,598 geometry terms outside D:4 were identical. Ordinary linked preparation correctly requested a standard nonbridging oxygen at OP2. Reuse the working sugar check and acquisition. The missing operation is to describe the sulfur side, retained oxygen, leaving oxygen and internal phosphate charge from the source and site, then verify both explicit links in Phenix. This comparison kept all coordinates fixed.

C648–C650 carried the internal sulfur through explicit site preparation and tested it on the four-site host. AS and PST have different leaving-oxygen labels. Both are resolved from the source, preserving three sugar hands, the ordinary internucleotide bonds and the minus-one internal charge. GS has different sulfur chemistry. SC's numerical dictionary names an unbonded base C2 in a sugar torsion. Both require review. On the saved faulty AS fit, C1′ retained the expected sign with only 2.2% of its reference volume. The site check caught the flattened sugar. Its current screening floor is half the source-matched volume for this deoxy reaction.

The five-component, 860-atom preparation bound both named flanks of D:4 and reopened after relocation. Phenix 2.2.1-6174 passed 80 native mechanics checks. Across the baseline and internal dictionaries, its intended phosphorus volume changed from 3.160 to 3.242 Å³. Each value follows independently from the three bonded lengths and three intervening angles; the sulfur side and restraint weight stayed the same. Phenix read the numerical component as NON-POLYMER with undetermined native class. The source specifies DNA LINKING and the two links carry strand connectivity. All five native formal-charge readings were unavailable. The existing policy permits a separate diagnostic refinement with those readings explicitly unresolved.

One diagnostic macrocycle using the whole internal AS dictionary preserved the 38 backbone connections, 50 pair distances and all 14 applied link forces at entrance and return. D:4 finished with P–S 1.930 Å, O3′–P bonds of 1.584 and 1.602 Å, sugar C2′–C3′ 1.519 Å, and paired-base contacts of 2.92 and 2.79 Å. Rwork/Rfree were 0.2275/0.2325; unmodified DA on the same host data gave 0.2270/0.2311. All 125 held-out reflections kept their original assignment. These are host-data mechanics controls. The ordinary mutation card still needs to declare and construct the fifth sulfur site and carry its exact links through five cycles.

A separate five-cycle test built the sulfur position directly from the four-site parent. On the two nonbridging P–O directions, only one placement gave the signed hand specified by the incoming link. Extending that direction to the sourced P–S target of 1.949 Å preserved all 839 atoms outside D:4, the rest of its sugar and base, and all starting occupancies and B factors. Swapping the host OP1 and OP2 names gave the identical output file. Selecting the opposite hand moved sulfur to the other side and the positive-hand link correctly rejected it.

In five complete Phenix 2.2.1-6174 cycles, P–S finished at 1.946 Å and the flanking O3′–P bonds at 1.610 and 1.613 Å. The D:4 sugar C2′–C3′ finished at 1.528 Å and the two base-pair distances at 2.91 and 2.80 Å. All 19 monitored sugar centres kept their hand and at least 90% of their starting chiral volume. Both arms retained 38 backbone bonds, 50 supplied distances, six protected D:1 phosphate angles and 57 plane parallels. The sulfur model retained both explicit bonds, eight angles, three torsions and one signed phosphorus restraint at entrance and return. One contact between D:4 C2′ and D:5 OP2 remained in both final models. Against the original host data, Rwork/Rfree were 0.2307/0.2379 with sulfur and 0.2334/0.2388 with DA. All 2,267 work/test assignments agreed, including the 125 held out. The data contain ordinary DNA at this site. Keep the existing four-site checkpoint selected.

A comparison with the previously measured crystals leaves one numerical question open. Phenix kept the nonbridging O–P–S target at 116.65° with a width of 1.50°. The angle measured 118.94° at entrance and 117.49° in the returned coordinates. At the four 5JLW/5JLX sites from one study it measures 124.0–124.8°. At six sites in the independent 1D97 duplex it spans 110.5–121.7°. The successful hand and backbone tests qualify the mechanics. Establishing a transferable angle or restraint width still needs independent sulfur data.

C651 ran the five-site mutation card through fresh molecular replacement (TFZ 17.1, LLG 359), checked PostMR and five Phenix 2.2.1-6174 diffraction cycles. A local sugar fit moved 21 UY1 atoms and held 839 other atoms fixed. ReadySet's combined dictionary writer stopped on a missing component type. Independent fixed-coordinate Phenix interpretation verified the fallback files before refinement. The resulting D:4 P–S measured 1.939 Å and its two O3′–P links measured 1.601 and 1.612 Å. The nonbridging O–P–S angle was 117.5°. Both geometry files contained the two specified link bonds, eight angles, three torsions and one signed phosphorus term, alongside 38 backbone links, 50 supplied distances and 57 pair-plane parallels. The returned model retained all 19 monitored sugar hands and the six protected D:1 angles. Rwork/Rfree were 0.2282/0.2346 on the same 2,267 reflections, including all 125 original test assignments. D:4 C2′ remained 2.895 Å from D:5 OP2. The host experiment contains ordinary DNA at D:4. Sulfur at a symmetry cut, a transferable sulfur angle or torsion weight, and automatic absolute Rp/Sp assignment remain open.

With released NARestraints 1.1.4, a separate cold run used only D:4 phosphorothioate on the 42-residue DNA host. Molecular replacement, checked ReadySet and one Phenix diffraction cycle returned the requested phosphorus hand and all 14 sulfur-link restraints. All 38 backbone links, 50 pair distances, 57 pairs of planes and the 125 test reflections survived. P–S finished at 1.909 Å against 1.949 ± 0.020 Å. Three local contacts still exceed 0.4 Å of overlap. This qualifies the ordinary single-substitution path on the released compiler.

The optional [catalogue oxygen audit](cif-doctor.md#catalogue-coverage-census-c105)
now identifies SJO’s marked O1P and its collision with retained O1. The required
linked-state chemistry and placement checks follow.

The proposed sixth substitution is SJO at C:9, opposite 5MC A:7. Three native readings compared an ordinary DG control and two spellings of SJO on fixed coordinates. Both SJO dictionaries preserved the same atoms, SJO sugar hand and three base-pair contacts. With source names O1 and O2P, Phenix found both O3′–P bonds but supplied zero cross-link angles or torsions. Assigning OP1 and OP2 to those same two retained atoms restored four angles and three torsions at each junction and changed the native monomer assignment to RNA with the 3′-endo table. One phosphate oxygen explicitly retains its proton in this source projection. The two methyl carbons approach the neighbours at 2.35 and 2.37 Å. Four local geometry fits left a methyl collision. Revisit the placement when a different starting conformation or a justified change in flank motion can be tested. The other 41 residues kept all 3,590 bystander geometry restraints in the three readings.

A separate two-site W card tested LCC A:4 opposite 2MG C:12 using released NARestraints 1.1.4, Coot 1.3.3 and Phenix 2.2.1-6174. Ordinary preparation built both complete components. In one diffraction cycle Phenix retained the restraints on all three requested pair distances, six angles and one plane parallelity. All 38 backbone links and the 125 original free assignments survived. Ring tilt fell from 30.3° to 21.0°. O2–N2, N3–N1 and N4–O6 finished at 3.69, 3.24 and 2.55 Å against 2.80 ± 0.20 Å. The child was selected at Rwork/Rfree 0.2240/0.2291 on the unmodified host diffraction. Nine local overlaps of at least 0.4 Å remain.

The starting LCC O2′ sat 1.72 Å from the A:5 OP1. In refinement OP1 moved 1.21 Å and OP1–P–OP2 closed to 96.0° against 120 ± 3°. The ordinary DG partner gave 95.6°. Keeping the neighboring phosphate fixed improved the pair but left A:4 C6′ 2.60 Å from OP1. Moving a rigid phosphate around the line through its two bridging oxygens can preserve all six O–P–O angles while bending the adjoining sugars. The optional phosphate-image inspection now reports C3′–O3′–P and P–O5′–C5′ with their actual Phenix targets.

C658 compared two starts with exactly the same local degrees of freedom and refinement inputs. Moving LCC and five atoms at A:5 from the ordinary start left C6′–OP1 at 2.92 Å in geometry minimization. A second start used the outgoing conformation of locked duplex 2X2Q, rotating its exocyclic bonds to meet the existing sugars. A proper rotation carried the host's two named P–O vectors into the new backbone frame. The same 27-atom fit left the other 831 atoms fixed and opened C6′–OP1 to 4.88 Å. After five Phenix diffraction cycles it remained 4.91 Å, compared with 2.86 Å from the direct fit. The locked sugar O3′–C3′–C2′ was 115.1° versus 124.2°, and the three requested base-pair contacts were 2.73–2.87 Å in the reference-derived model. Its outgoing O3′–P–OP2 angle remained 3.05 restraint widths from target. Both arms used the same 2,267 reflections and 125 free assignments. Rwork/Rfree were 0.2174/0.2397 for the reference-derived start and 0.2113/0.2281 for the direct start. The W crystal contains ordinary DNA.

In a separate test using 2X2Q's own diffraction, omit maps excluded six locked-sugar/phosphate junctions and all 341 free reflections. The opposite locked strand gave a positive phosphate control. At the two sequence-matched sites the two disjoint working halves ranked the transferred phosphate starts in opposite orders, at both 1.90 and 4.02 Å. The base, sugar and scaffold supplied the remaining phases, and 2X2Q also supplied the reference conformation. These observations support treating the reference-derived start as an alternative. Before ordinary use, test transfer to another sugar setting, verify both adjoining sugar angles and keep the original checkpoint available. [2X2Q structure and diffraction](https://www.rcsb.org/structure/2X2Q) · [Original study](https://doi.org/10.1093/nar/gkq505).

The first independent X-ray crystal in the public LCC census with a fully occupied following ordinary DNA residue was 6LBW. Both sites have locked cytidine followed by ordinary DT. Against A:6 and B:6, the predicted OP1/OP2 positions differed from the deposited oxygens by 0.50 and 0.29 Å RMS for the reference-derived start, versus 2.35 and 2.04 Å for the direct start. Both candidates used the same base and sugar anchors and excluded the measured atoms from alignment. This crystal supplies anomalous intensities. We withheld every original free or unobserved reflection orbit before merging the measured mates and applying the French–Wilson conversion separately to each working set. Omit maps excluded the six target atoms at both junctions. At 1.50 Å the reference-derived phosphate gained 3.60 and 3.44 whole-map rms units in the full-work difference map and won in both working halves at both sites. Truncation to 4.02 Å reversed one half-map preference at A:6. Both sites are in the same crystal. The result supports offering the second starting shape for LCC followed by ordinary DNA. Transfer to a different modified sugar and routine controlled construction remain open. [6LBW structure and diffraction](https://www.rcsb.org/structure/6LBW) · [Original study](https://doi.org/10.1002/chem.202004819).

C659 tested how little of the LCC junction needs to move at construction. Five atoms of the following DA received a starting position from 2X2Q while the two sugar rings, bases and named host P–OP vectors were preserved. At construction the receiving C4′–C5′ bond stretched to 1.739 Å. A matched local Phenix fit of 27 atoms recovered 1.513 Å with 831 atoms fixed. Five ordinary diffraction cycles then gave C6′···OP1 of 4.90 Å, Rwork/Rfree 0.2317/0.2303 and pairing distances 2.94–3.15 Å. All 38 links and the original 125 free reflections survived. The whole-sugar reference start gave 4.91 Å and 2.73–2.87 Å pairing distances. Both are review alternatives on unmodified host diffraction. Qualify the receiving-sugar bends and run a different locked identity before ordinary adoption.

C660 exposes the five-atom start as an explicitly chosen construction alternative. Its PDB matched the input of the five-cycle experiment above byte for byte. A separate blind forecast also transferred donor O3′ because its position was withheld. Articulating the reference arm increased the named-oxygen errors at both TLN sites in the 1I5W crystal (0.31 to 0.49 Å and 0.25 to 0.58 Å), but improved the median in the ATL 1OKF and TLN 1H0Q NMR samples (1.72 to 0.58 Å and 0.54 to 0.34 Å). Grafting the forecast donor back into its sugar could shorten C3′–O3′. The construction command keeps the known host O3′ fixed. Preserve the original as a candidate. These three independent constructs do not establish an automatic method-selection threshold. [1I5W](https://www.rcsb.org/structure/1I5W) · [1OKF](https://www.rcsb.org/structure/1OKF) · [1H0Q](https://www.rcsb.org/structure/1H0Q).

C661 added A:4 LCC to the five-site W mutation card. The previous constructor stopped before Coot when one card requested both LCC and the C-linked UY1 sugar. The new ordinary preparation records the complete model passed from each site to the next. A fresh Phaser run gave TFZ 17.1 and LLG 359. ReadySet accepted the six components together. Phenix fitted A:19 UY1 with 21 moving and 842 fixed atoms, then reread the fitted 863-atom checkpoint. The two UY1–AS contacts were 2.88 and 3.00 Å. The three LCC–2MG contacts spanned 2.77–4.81 Å, and LCC O2′ lay 1.72 Å from A:5 OP1. Those starting measurements motivated the matched refinement below. Adjacent locked-sugar substitutions that change a recorded partner identity still require their own test. Numerical inputs were Phenix 2.2.1-6174, the reviewed wwPDB LCC source with OP3 marked for departure and the NARestraints 1.1.5 candidate.

Five ordinary Phenix 2.2.1-6174 cycles returned Rwork/Rfree 0.2311/0.2364. The LCC–2MG base planes closed from 29.5° to 7.5° and the longest of their three contacts from 4.81 to 3.60 Å. All 23 modified-sugar and 108 ordinary-sugar stereochemical checks, the D:4 sulfur hand, both sulfur link definitions, 38 strand bonds and all 125 test assignments survived. Phenix read all 50 supplied base distances, 86 base angles, six separate terminal phosphate angles and 57 paired-plane terms before and after refinement.

Two separate siblings of the same checked parent tested the following A:5 phosphate. Both received the same 27-atom local fit, with 836 atoms fixed, then five single-processor diffraction cycles. The usual and five-atom reference starts returned C6′···OP1 of 2.85 and 4.82 Å respectively. The three LCC–2MG contacts were 3.04, 2.87, 2.74 Å and 2.99, 2.87, 2.80 Å. Ring tilts were 8.4° and 9.2°. Rwork/Rfree were 0.2129/0.2360 and 0.2140/0.2376. The original intensities, their uncertainties and every original free flag agree by reflection index. The exported amplitudes differ by a common scale. Phenix optimized its geometry weight independently on each path. The local contacts support offering both starts on this unmodified host. Each remains a separate checkpoint.

Allowing the opposite 5MC to move in the SJO local geometry fit gave 2.933 Å from SJO C8A to the preceding C3′, versus 2.948 Å with the partner fixed. All eight sugar hands survived and the same 3,386 bonded and plane terms were present. Two 0.4 Å overlaps became three. The source-primary reaction recovers the declared leaving hydroxyl. Its retained O1 and protonated O2P occupied host OP2 and OP1 respectively, and Phenix required the written names OP1 and OP2 respectively for the complete linkage terms. The source-derived reaction also retained isolated partial charges totaling +0.292 e on the projected component. The native test omitted that column. Keep these assignments distinct when qualifying routine preparation.

The public carbocyclic URX duplex provides diffraction from an actual modified crystal. A chemically constrained reconstruction from the uracil bases and flanks retained all five sugar stereocentres at both 3OZ4 sites. Both initial phosphate choices clashed across crystal symmetry. Screening the alternatives left two contact-clear positions per site. With both sugars and phosphates omitted, the 1.59 Å difference maps favored the more accurate named oxygen arrangement at both sites. Both disjoint working halves gave the same ordering. At 4.017 Å only 474 working reflections remained and the halves chose different positions at each site. All 559 original free reflections were excluded throughout. A different chemical component could also place its phosphate in density. Preserve the source stereochemistry and carry unresolved low-resolution positions as alternatives. Both sites belong to one crystal and the work halves share fixed phases. [Original study](https://doi.org/10.1021/ja105875e) · [3OZ4](https://www.rcsb.org/structure/3OZ4).

At A:11 opposite B:5 6MZ, the 3OZ4 reconstruction retained all five URX sugar configurations. The modeled strand bonds were 2.27 and 2.83 Å, with four contacts below 2.2 Å. With the paired base and following P fixed, three source sugar shapes gave a shortest attainable outgoing O3′–P distance of 2.10–2.20 Å. The native target is 1.60 Å. The read-only [source profile](cif-doctor.md#source-attachment-topology-and-ports-c106) distinguishes the saturated carbon bridge in URX from the terminal double bond in UVX independently of the residue code.

C665 freed the exocyclic arms on both sides while retaining the flanking sugar frames and the A:11 base. The O3′–P bond, P–O5′ bond and included angle set a permitted O3′···O5′ distance on either side. Each URX sugar could span either distance separately. The allowed rotations about N1–C1′ did not overlap. Even at three Phenix restraint widths, at least one crossing distance missed its band by 0.70–0.76 Å on the starting W host or 0.55–0.62 Å on the host after five cycles. The calculation bounded the gaps between sampled rotations. Both URX sites in 3OZ4 and W's own thymidine passed the same necessary test. Test a change in the paired-base position or flanking sugar frames, then check both strands, pairing, stereochemistry and crystal contacts. Six substitutions remain qualified through diffraction together. No URX-substituted W model has reached that milestone.

C595 uses the published NARestraints workbook and loader together. A fresh
Cedar installation follows the latest stable package. The environment check
can compare versions or run offline. Numbered release archives and workbook
fingerprints remain available for historical replay. [NARestraints v1.1.4](https://github.com/vecchioni-lab/NARestraints/releases/tag/v1.1.4).

C596 supplied real G, C and A parents for C:12, A:7 and B:5 on the same
42-site frame. The canonical parents added three correctly oriented 2′ oxygens
and preserved all six neighboring O3′–P distances. Coot subsequently built
2MG, 5MC and 6MZ with an extra OP3 at each site and displaced the flanks.
The ordinary phosphate check refused the result. C597 then matched the native base
orientation to the parent and restored the verified ribose. All six flanking bonds
and all 791 unselected atoms were preserved. The internal OP3 proof passed at all
three sites. C598 used the same rule from a normal input card on a fresh Phaser
solution (TFZ 17.1). All 791 unselected atoms and the six links were preserved.
NARestraints compiled 19 pairs and 38 stacks. The checked request then tried to
interpret those already compiled restraints as new instructions and stopped at
the disabled secondary-structure setting. C599 reused its verified compiler receipt
on a second fresh Phaser solution with the same input card. The checked request
bound the 50 pair bonds, 86 angles and 57 parallelity restraints. The two isolated
2MG models both received Phenix’s native `rna2p` sugar adjustment. Native
interpretation finished, but the isolated exact-target check stopped. Inspect the
installed sugar targets and their active restraints before advancing. The other
five sites still need their own evidence.

C600 compared the same three sites through conventional native Phenix. ReadySet
used its installed 2MG and 5MC entries and wrote a dictionary for 6MZ. The
ordinary generic preparation correctly recorded the two absent output CIFs. A
separate one-cycle coordinate refinement using those named installed entries,
the 6MZ output and the full compiled restraints returned all 859 atoms and the
original hand of all twelve sugar centres. The six links ended at 1.561–1.607 Å.
The B:5 6MZ base rotated 38.6° and one Watson–Crick distance opened to 4.128 Å.
The closest C:12 2MG pair contact shortened to 2.215 Å. Neither result is a
qualified pair. ReadySet called the 6MZ C4′–C3′ sugar bond aromatic and put
nine atoms, including four sugar stereocentres, under a common plane. That plane
was active in the final Phenix geometry file. The starting 6MZ methyl already
pointed away from its Watson–Crick partner. These are hypothetical substitutions
in an existing dataset.

C602 compared each effective plane with the same component's frozen source.
A four-single-bond carbon with a declared R or S hand needs three independently
mapped heavy neighbors in that plane for this warning. Ordinary PostMR quarantines
the generated component when all four plane widths are as tight as the three
bond widths. Wider planes stay visible for review. Replaying ReadySet's three-site
return identified C1′, C2′, C3′ and C4′ of 6MZ, each under a 0.020 Å plane.
The existing source-derived replacement passed this check. This is a check on
restraint targets. Returned coordinates are measured separately. C603 also finds each
aromatic bond incident on the same source-declared tetrahedral carbon. It found
three such sugar bonds, distinct from the legitimate aromatic base. For C2′–C3′,
ReadySet wrote 1.292 Å, but Phenix applied a 1.525 Å target in both one-cycle
runs. The incorrect sugar plane did survive. The independent 6MZ two-seed controls
matched the actual installed pucker table at 11 bonds, 18 angles and six torsions.
All four chiral signs held. Keep the two kinds of disagreement distinct.

C604 adds `nasolve cif-doctor explain-pucker QUALIFICATION` for an already
stopped pair of isolated native reads. It binds the original models, candidate
and consumer, applies only the three numerical change categories in the selected
installation's `rna2p` table, and checks every effective definition and active
restraint again. Across both coordinate seeds, 2MG and 5MC each matched 11 bond,
18 angle and two torsion rows. 6MZ matched 11, 18 and six. This replay leaves the
existing stored verdict intact. The table fingerprint identifies the installation
used for the explanation.

C605 adds `nasolve cif-doctor verify-pucker DEFAULT_JOB NEW_LITERAL_JOB` and
`--replay`. Once the selected installed table explains the ordinary native
adjustment, both original coordinate seeds are run separately with just that
adjustment disabled. Replay verifies the same source, generated dictionary,
consumer, native targets and four records. 2MG, 5MC and 6MZ each passed.
The original qualification and ordinary dictionary-cache rules retain their
prior meaning. The paired proof is currently available for isolated components.

On the 859-atom three-site scaffold the three source-derived dictionaries were
then compared in one-cycle coordinate refinements against the original data
and Free-R flags. Each used the original 19-pair, 38-stack recipe. The existing
Cedar parallelity route also ran its genuine zero-cycle preflight before its
one-cycle fit. Its final table printed 50 distance, 86 angle and 57 parallelity
requests. All twelve sugar hands survived, with six O3′–P lengths of 1.580–1.610 Å.
The 2MG O6 to cytosine N4 contact reached 2.135 Å and the 6MZ N6 to thymine O4
contact 3.906 Å against respective 2.8 Å targets. The stock comparison gave
2.121 and 3.933 Å on the same chemistry. Check the actual returned pair contacts
and carry paired proofs into ordinary acquisition before promoting this route.
The three substitutions are hypothetical on the experimental scaffold.

C606 reopened all 50 supplied distances and 38 ordinary backbone links at entry
and exit. The reported target and width matched in every case. A matched native
five-cycle run from the same start moved 2MG O6···N4 from the one-cycle 2.135 Å
to 2.463 Å, and 6MZ N6···O4 from 3.906 Å to 3.372 Å. Contacts farther than three
restraint widths from target numbered 9 at entry, 8 after one cycle and 1 after
five. This descriptive comparison uses the printed 0.20 Å restraint widths. The
remaining long contact was unmodified DG A:14 N2···DC B:2 O2 at 3.415 Å. Across
the three substitutions all twelve sugar hands remained intact, all six flanks
measured 1.603–1.609 Å at five cycles and the three inter-base plane angles were
6.58–8.36°. The 6MZ glycosidic torsion moved 15.4° from construction. Its
pair remains open for review. Distances can now be inspected in the ordinary
`--refined-links` reader without a separate analysis script or a new ranking rule.

C607 selected the existing internal-sugar reaction directly from the three source
graphs, workbook roles and six declared backbone neighbors. ReadySet chemistry and
manual end declarations retain their existing authorities. A fresh Phenix whole-model
read found each site-specific reaction plus `rna2p`. The effective atom, bond, angle,
torsion, plane and chirality definitions matched the corresponding projected site after
the installed pucker adjustment. The candidate still needs the separate default and
literal evidence throughout acquisition. A relocated request reconstructed its original
pair recipe while the original dataset and installed workbook were inaccessible.

C608 then sent the three projected dictionaries, their three site-specific reaction
dictionaries and their exact residue selections to the same five-cycle refinement.
The Phenix log confirmed each site modification and native pucker. The returned PDB
matched C606 byte for byte. This tests compatibility with the normal linked chemistry
on this scaffold. The three substitutions have no separate measured diffraction.
A new isolated comparison archives the installed pucker table with its hash. The
original two-directory comparisons can still be checked with their selected Phenix.

C609 moved the two native and two literal coordinate reads under the ordinary
acquisition owner. Both 2MG and 5MC acquired usable isolated dictionaries. For 6MZ,
the supported fresh atom-order recovery preserved the 42 source bonds. A single
whole-model request then consumed all three without starting another isolated job.
The 2MG acquisition reopened from 115 distinct local files with its original tree,
store and Phenix installation unavailable. A same-size change to the frozen table
was rejected. The linked comparison still needs to account for the normal pucker
and to distinguish a real heavy-atom plane from a definition left with only three
coordinate atoms. C610 accounted for the latter. H62 was absent from the B:5
coordinates. Phenix requires four modeled atoms for a component planarity force.
The separate 11-atom ring plane and every weight matched. The same native captures
replayed under their original rules, and only that plane verdict changed on fresh
preparation. C611 matched the native sugar-pucker rows at all three sites. The
fresh ordinary request archives one 2,278-byte table for the three sugars, verifies
it against each selected recipe and carries it into each independently readable site.
Only a site with paired isolated evidence and the exact targeted modification followed
by the native `rna2p` receives that comparison. Phenix returned 11 matching bond and
18 angle changes per site and 2, 2 and 6 torsions. All 148 available linked checks
passed. Its three unavailable formal-charge reports remain explicit. Offline readback
touched 423 distinct files and rejected an equal-size table substitution. The first
ordinary execution now receives the same table fingerprint that it froze at intake.

C612 ran ReadySet on the three-site parent and fitted its selected model, combined
component dictionary and original ordered restraints for five coordinate cycles.
The first low-level preflight stopped at a parameter namespace. Passing the same
inputs through the existing AutoRefine parameter adapter succeeded. The returned
859-atom PDB matched the independent C608 five-cycle control byte for byte.
An explicitly selected recovered snapshot supplied 6MZ to preparation. The 6MZ–T
contact remained long at 3.37 Å against 2.80 Å. The three substitutions have
no independent diffraction observations.

C613 started a separate ordinary Phaser → Coot → ReadySet → AutoRefine run for
C:12 2MG and A:7 5MC. It reused the two qualified isolated dictionaries. The
operator supplied only the recipe, input data and search model. All eight sugar
stereocenters and four flanking links survived the five-cycle fit (1.594–1.609 Å).
Phenix printed all 50 requested pair distances and 38 native backbone links.
The ordinary child `refine-001` reached Rwork/Rfree 0.2213/0.2360 on the original
Free-R assignments. Both the model composition and refinement strategies differ
from the three-site control. A separate change to the source C2′ stereo declaration
invalidated the old 6MZ dictionary and its atom-order recovery evidence.

All three modified rings require review before extending this panel. Both trials began
with 2MG N9–C4 at 1.377 Å and 5MC N3–C4 at 1.326 Å. Their printed targets were
1.388 Å (σ 0.031) and 1.352 Å (σ 0.024). The two-site ordinary return reached
1.496 and 1.439 Å. The three-site coordinate-only return reached 1.611 and
1.573 Å. Its 6MZ N9–C4 also reached 1.530 Å against a 1.393 Å target.
Two neighboring ordinary DNA ring bonds stayed within 1.2 restraint widths in
the matched three-site comparisons. Both stock and checked Phenix stretched the
modified rings in the first cycle. Removing the three local pairs’ eight distance
and fourteen angle restraints left the distortions. Removing all 193 supplementary
NARestraints terms also left all three bonds 8.3–14.4 widths long. Conversely,
with the full pairing and stacking set and zero experimental coordinate weight,
all three returned within two widths. Without either contribution, all returned
within 0.6 widths. A positive coordinate weight fixed to one tenth of the stock
one-cycle reference improved all three ring bonds. Two additional complete stock
five-cycle fits compared automatic weighting with that fixed coefficient. Deviations
for 2MG, 5MC and 6MZ changed from 4.9, 3.9 and 2.3 widths to 2.9, 2.9 and 0.9.
Rwork/Rfree changed from 0.2831/0.2652 to 0.2940/0.2767. Both fits used the same
full pairing and stacking restraints and Free-R assignments. This is a tradeoff
on hypothetical substitutions. The printed bond widths for 2MG, 5MC and 6MZ
were 0.031, 0.024 and 0.028 Å. Their ordinary G, C and A comparisons were
0.008, 0.007 and 0.006 Å. These larger uncertainties give the modified bonds
a weaker restoring force for the same displacement. Keep the modified target lengths and original pair and
diffraction weights fixed when testing a chemically justified width. Inspect the
rest of each ring before selecting a change.

C614–C616 kept the three-site coordinates, observations, flags and all 193 supplied
NARestraints terms fixed. Under a common positive diffraction coefficient of 28.65,
tightening one ring bond per base brought those bonds closer to target while the
other ring bonds stretched further. Under ordinary automatic weighting, transferring
the lengths and widths for all 26 ring bonds from the exact modified-component
CCP4 references gave good ring geometry, with Rfree rising from 0.2652 to 0.2759.
The supplied references matched the source atoms, charges, attached hydrogens
and local bond orders across each base ring and its directly attached groups.
[Reference dictionaries at the tested revision](https://github.com/MonomerLibrary/monomers/tree/0af022bf6f7c401d59c7bf106e6709fc5f57c3d4).

The earlier C428–C433 and C511 controls separated scaffold and base displacement.
Here the sugar and phosphate already carried their original B values while the
32 newly placed base atoms all carried Coot's 20 Å². The corresponding host
base medians were 270, 223 and 230 Å². Changing only those 32 starting B fields
and retaining the original chemical dictionaries gave the following five-cycle
stock Phenix 2.2.1-6174 results with automatic coordinate weighting.

| Starting values on the three bases | 2MG N9–C4 (Å) | 5MC N3–C4 (Å) | 6MZ N9–C4 (Å) | Rwork / Rfree |
| --- | ---: | ---: | ---: | --- |
| Coot default | 1.540 | 1.446 | 1.459 | 0.2831 / 0.2652 |
| Each base's host median | 1.428 | 1.373 | 1.378 | 0.2402 / 0.2450 |
| Shared atoms from host, added methyl from its bonded atom | 1.428 | 1.364 | 1.378 | 0.2403 / 0.2423 |

In the last run all 26 source ring bonds stayed within two of their **original**
printed widths. All twelve sugar hands and 38 declared links survived. Three of
50 supplied pair contacts exceeded three widths, compared with one in the control.
Under the same fixed high diffraction coefficient the starting-B change also
reduced distortion, though ring outliers remained. Carry the starting estimate
into a new ordinary run. These substitutions use observations from their unmodified
host. Preserve the independent check of pairing, the source chemistry and the
existing exact-base displacement rule for sugar substitutions.

C617 repeated the ordinary two-site workflow from new Phaser coordinates using
Coot 1.3.3, NARestraints 1.1.4 and Phenix 2.2.1-6174. All 16 ring distances lay
within 1.26 of their original restraint widths after five AutoRefine cycles.
The earlier two-site run stretched 2MG N9–C4 to 1.496 Å and 5MC N3–C4 to
1.439 Å. Their new lengths were 1.427 and 1.366 Å. The same observations and
Free-R flags gave 0.2287/0.2356 for Rwork/Rfree, compared with 0.2213/0.2360.
Three pair distances exceeded three widths (previously two). Both 2′ hydroxyls,
eight sugar hands, four flanking P–O3′ bonds and all 38 printed backbone links
survived. The separate three-site Coot check reproduced all 32 base B fields
from the independent C616 experiment, including the added methyl carbons.
A schema-2 construction record carries and rechecks the per-site starting
values after relocation. Earlier construction records retain their original
interpretation.

C618–C619 carried all three substitutions through ordinary Coot and checked
ReadySet in a new numbered run. A second run withheld the entire 6MZ cache
entry. Its first native builder added O4′–C2. The source-certified recovery
ran once, within the original allowance, and its independently qualified
product matched the warm run. After relocation, the complete record reproduced both stopped child identities
and the original false bond with the old inputs inaccessible. Replay read 309
retained files and started no external program. The prepared model, observations,
five parameter files and four dictionaries matched byte for byte. Five ordinary refinement
cycles on those inputs gave Rwork/Rfree 0.2292/0.2338 and kept all 26 ring bonds
within 1.98 widths. All 38 backbone links and twelve sugar hands survived.
Three of 50 paired distances exceeded three widths. The longest was 3.585 Å
between 2MG C:12 N2 and A:4 DC O2. The restored 6MZ itself paired at 3.472 Å
through B:5 N1 to A:11 DT N3. This establishes three substitutions on the
measured host frame. The other five design sites and the OP2 state still need
work. Phosphate protonation remains with Q13.

C620 tested the two 2′-O-methyl sugars in the fixed design against the
installed Phenix 2.2.1-6174 component sources. SJO attaches the base at N9
and UY1 at C5. Both sources matched the earlier design by checksum. The native
builder added C1′–P at 5.979 Å to SJO and C1′–N1 at 3.728 Å to UY1. The same
source-order recovery used for 6MZ identified each extra bond, preserved all
46 or 38 source bonds respectively, and produced both candidate dictionaries.
Two native coordinate starts for each compound then exposed a second issue.
For SJO both starts chose `rna2p` and matched 11 bonds, 15 angles and six
torsions. For UY1 the source coordinates selected `rna3p` (10/12/6) while the
generated coordinates selected `rna2p` (10/16/6). The installed numerical
tables accounted for every changed target. Check the literal dictionaries
independently, then address placement and both neighbouring links. SJO flags
O1P on a phosphate whose double-bonded oxygen is called O1. The ordinary
constructor protects O1P. For UY1, the true C5 ring attachment has neighbours
C4 and C6, while the host thymine N1 has neighbours C2 and C6. Preserve both
chemical assignments when evaluating a placement.

C621 disabled only Phenix’s sugar-pucker adjustment in four new isolated
native reads. Both starting coordinates of SJO and UY1 then satisfied their
literal dictionaries, including bonds, angles, torsions, planes and chirality.
The four-job comparisons for both compounds replayed with the original
folders and Phenix installation unavailable. Changing one byte in the frozen
`rna3p` table was rejected. The measured UY1 pseudorotation phases were 58.7°
and 63.2°, with amplitudes of 40.2° and 39.3°. Phenix chose different numerical
tables across that modest change. Their choice in an actual polymer remains
an independent measurement.

C623 found that the wrong pseudouridine carbonyl had been selected in the
canonical adenine recipe. In the 6I1V and 6I1W NMR duplexes O2 sits 2.92–2.94 Å
from adenine N6. The 3CGP PSU duplex and the 8PFQ/8PFK N1-methyl analogues
show the same edge. On 84 unchanged 6I1V atoms, Phenix 2.2.1-6174 installed
the former PSU O4 contact at 5.33 Å and the corrected O2 contact at 2.94 Å.
The other three distances, both plane groups and both parallel groups matched.
A graph check recognizes the discrepancy independently of atom names and of
the installed writer. Four revised workbook rows agree when used with the
corrected writer. The other 614 rows retain their values. UY1 and P2U have
the same source connectivity. Their pairing with adenine is a transfer from
PSU and B8H. Build the UY1 site on the same design, check both phosphate
neighbors and the O2 contact, and measure survival in native refinement.
[NARestraints review and primary evidence](https://github.com/vecchioni-lab/NARestraints/pull/8).

C624 placed UY1 at A:19 on the registered three-site parent. The ring anchor, N–H donor and distal carbonyl define a noncollinear frame. A single rotation about C1′–C5 transferred the host sugar–base torsion. The existing phosphate-arm search then restored the two internal links. The explicit construction reproduced all 860 coordinates of an independently built seed and reopened after relocation. Phenix 2.2.1-6174 minimized only the 21 new atoms. Five short contacts, including a 0.63 Å methyl overlap, cleared. The N3–N1 and O2–N6 contacts reached 3.00 and 2.88 Å, the two O3′–P links reached 1.604 and 1.611 Å, and all four sugar stereocenters retained their hand. The control using the original source torsion retained a 2.08 Å clash after the same minimization. These controls used geometry alone. The linked site’s nearest symmetry neighbor was 8.61 Å. The other 839 atoms stayed fixed. Parent diffraction, starting displacement, native pucker choice and ordinary acquisition are separate tests.

C625 then took that four-substitution model through five Phenix diffraction cycles on the unmodified host at 4.017 Å. UY1 N3–adenine N1 ended at 2.929 Å and O2–N6 at 2.830 Å. The two phosphate links measured 1.605 and 1.613 Å. All 22 native UY1 bonds matched the retained source graph, and all 16 sugar hands across the four substitutions survived. The closest other contact to UY1 was 2.68 Å. Three of 50 pair distances elsewhere remained outside three restraint widths. Rwork/Rfree were 0.2334/0.2388. All 2,267 comparable reflection indices and all 125 test assignments matched the three-site run. The model-specific output amplitudes and uncertainties had a uniform 1.00529 scale difference. The native linked sugar used `rna2p` on the seed, locally minimized and refined coordinates, each time recognizing the actual C1′–C5 attachment and A:20 phosphate. The four-site trial directly supplied the source dictionary and initialized UY1 at the host residue’s median B of 228.24 Å². Ordinary four-site acquisition, automatic constructor selection and local clash repair remain open.

C626 found that whole-sugar placement put one-letter atom names too far right in the PDB field. Phenix 2.2.1-6174 looks up the next phosphorus by its exact four columns when it chooses the upstream sugar restraints. A two-nucleotide calibration used one 48° torsion change, keeping O3′–P at 1.622 Å. With the same rotated coordinates, standard spacing gave 3′-endo and the older spacing gave 2′-endo. The O3′ and P perpendicular distances were 2.382 and 3.060 Å. Both readers chose 2′-endo in the unrotated control. Across 450 eligible site/conformer readings on the W controls and public structures, none switched. The fresh four-site constructor preserved all 860 coordinates and all 839 bystander lines. Its predecessor replayed all 24 frozen files after relocation. No earlier scientific result is being reclassified. [PDB coordinate columns](https://www.wwpdb.org/documentation/file-format-content/format33/sect9.html).

C627 applied the existing internal furanose reaction to UY1 between A:18 and A:20. Phenix installed the site reaction plus `rna2p`. It stopped expecting OP3, removed both departing hydroxyl hydrogens, and typed O3′ as a bridging oxygen. The source’s OP2 hydrogen stayed in the dictionary pending Q13. The effective component agreed with every projected row across atoms, bonds, angles, torsions, chirality and planes. All 41 bystander definitions, 38 backbone links, native force parameters and fixed-coordinate energy readings matched the earlier bare-dictionary control. Five identical diffraction cycles returned the same 860 printed coordinates, occupancies, B factors, Rwork/Rfree (0.2334/0.2388) and all 2,267 output observations with the same 125 test flags. The bare dictionary’s missing OP3 warning had been real even though the heavy-atom fit was unchanged. Next, let an ordinary request carry the exact observed pucker tables and linked reaction with a cold, source-verified placement.

C628 bound the four isolated Phenix readings to an explicit dictionary recipe for source-declared linking RNA bearing a neutral 2′-O-methyl group. UY1 needed one source-order recovery and then qualified with 3′-endo and 2′-endo from its two starts. N-linked OMU qualified directly with 2′-endo from both starts. Switching off only the pucker adjustment recovered the complete literal source-compatible targets in both molecules. The fresh UY1 dictionary and the one used in C627 differed only in an eLBOW time comment, with all 49 chemical fields identical. Both six-file snapshots verified after an offline move. SJO still has a DNA-linking source declaration and a protected O1P flagged as leaving. Keep it under review. Next bind the installed site reaction and the specific table actually read in the real four-site model.

C629 carried both pinned tables with the qualified UY1 dictionary, its source reaction and an explicit internal A:19 site. After moving the 25-file preparation, it reopened offline. Two new Phenix reads selected 2′-endo on the linked site. All six effective dictionary categories and all 37 active-geometry checks passed. The sugar matched 10 bond, 16 angle and 6 torsion rows. All 38 strand connections remained. The shared custom-restraint check stopped on six pre-existing D:1 terminal-phosphate `change` edits. All six appear in the native manager once at the requested targets and weights. The checker currently admits `add` actions only. Keep that restriction until the original terminal-protection owner and its observed native forces can be bound together. The 34 missing native formal-charge attributes remain an explicit limitation. The current evidence is at fixed coordinates and inherits the five-cycle comparison from C627. An ordinary four-site run is still due.

C630 exercised normal source selection on the previously fitted four-substitution frame. The fresh and retained UY1 requests both selected the qualified pair of sugar tables. They froze a single correct replacement at A:19, between A:18 and A:20, with 38 declared backbone links across the structure. Three older substitutions kept their own source choices. A new ordinary four-site mutation card then completed Phenix molecular replacement but stopped before Coot at `DT→UY1` because the canonical parent lookup cannot choose a sugar for `2'-OMETHYL`. The direct C625 fit remains valid. Next qualify the whole-sugar constructor on this ordinary frame, including its immediate steric environment. Keep the older three-site ordinary result as the working control.

C631 replaced the default B of 20 Å² for a verified C/N uracil attachment change with the median over the original fully occupied heavy-atom residue. The 20 host atoms at A:19 gave 228.24 Å² for the 21 new atoms, reproducing the hand-prepared start for C625. All 860 coordinates and 839 bystander records stayed fixed. Missing atoms, partial occupancy or unsuitable B values retain the seed and record the reason. Historical seeds still replay.

Changing rigid-fit weights or starting from the source sugar conformer left four or five contacts shorter than 2.2 Å. When Phenix could see only UY1’s dictionary and site reaction it refused 23 untyped atoms at the distant B:5 6MZ. With every modified residue defined, three geometry-only cycles on UY1 alone cleared the five close contacts. All four sugar hands and 22 source bonds survived. The base-pair distances ended at 3.00 and 2.88 Å and the backbone links at 1.604 and 1.611 Å. Two contacts remained 0.42–0.44 Å inside Phenix’s van der Waals distances. Use the complete library and local pair/stack intent when qualifying the ordinary construction. No new diffraction cycles were needed for this comparison.

C632 put the separately constructed, locally fitted four-site model through ReadySet with Phenix 2.2.1-6174 and the NARestraints 1.1.5 candidate. The native reads before and after agreed on all 42 residue assignments, all 38 backbone links and all 193 requested pair and stack restraints. ReadySet reordered records and preserved all 860 named positions, occupancies and B values. Phenix used the linked 2′-endo table at each substituted site. The UY1–adenine contacts in this prepared model measured 3.000 Å (N3–N1) and 2.878 Å (O2–N6).

At those same coordinates, the only differences from the earlier protected C629 geometry terms were six angle restraints at the D:1 terminal phosphate. Preparation used the same six targets with 3° widths. The protected input used 1° widths. All eight families of geometry terms were compared. For the ordinary four-site run, first select and fit the whole sugar from the fresh mutation card, then verify that AutoRefine actually installs those six 1° restraints. The four-site diffraction evidence is still the direct C625/C627 trial. C632 completed preparation only.

C633 removed the manual choice of pairing frame from the model-bound whole-sugar builder. Two source-proven uracil rings with different C/N attachment elements select the pairing-edge fit. The builder still checks the compiled N–H/oxygen contacts and the host sugar hand. Other starting frames and frozen placements retain their earlier paths. On a new four-substitution card, Phaser returned TFZ 17.10. Placing UY1 directly on that MR frame preserved all 833 bystander atoms and four sugar stereocentres, kept the host median B of 228.24 Å², and gave O3′–P distances of 1.605 and 1.622 Å. This was a single-site construction on the original MR coordinates. The mixed Coot construction, local fit and handoff to refinement remain separate milestones.

C635 used the ordinary Coot construction and phosphate policy for the first three sites on the fresh four-site card, then placed the fourth sugar using its qualified dictionary. NARestraints 1.1.5 inferred all 19 pairs and 38 stacks from these new coordinates, including UY1 A:19 with adenine D:4. With the already checked four-component library, three site-only Phenix geometry cycles installed all 50 base-pair distance, 86 angle and 57 parallelity requests. Only the 21 UY1 atoms moved. All 839 bystanders stayed fixed, all four sugar hands survived, and the five contacts below 2.2 Å cleared. The final coordinates agreed atom for atom with the earlier local fit. The 0.42 and 0.44 Å overlaps with A:20 remain.

Phenix also wrote the 50 restrained base-pair distances twice each as PDB LINK records. The new return reader carries only the selected sugar’s coordinates into the parent PDB. It verifies the crystal frame, atom identities, occupancies, B values, fixed positions and source stereochemistry, leaving the parent’s own connectivity intact. This was a geometry-only comparison with an explicitly routed fourth site. The ordinary card still needs to acquire and route the fourth site, bind the local fit to its checked preparation and verify the D:1 widths in AutoRefine.

C636 ran the same four-site card through the ordinary PostMR owner with one explicitly retained UY1 dictionary. Coot 1.3.3 built the other three substitutions. With the NARestraints 1.1.5 candidate, both Phenix 2.2.1-6174 reads around ReadySet found 42 residues, 860 atoms and all 193 requested restraints. ReadySet preserved every named coordinate, occupancy and B value. The seed, five selected CIFs and six restraint files exactly matched the C635 local fit inputs. A fresh-process reread verified the result and the refusal to publish this unfitted seed. It did not repeat the minimization or diffraction refinement. The next steps are automatic fourth-site acquisition from the card, an auditable fitted child, and a normal four-site refinement that checks the six protected D:1 phosphate widths.

C637 ran `cif-doctor prepare-run` on a fresh four-substitution card with no selected site, no supplied UY1 dictionary and no UY1 entry in the cache. When Coot could not choose a canonical parent, the source graph, host and NARestraints workbook identified a C-linked methyl ether. The first eLBOW attempt introduced a 3.728 Å C1′–N1 bond absent from the source. Only after that attempt had stopped did the existing recovery reorder the same source atoms. The numerical dictionary differed from C636 only in its writing-time comment. Coot and the whole-sugar constructor reproduced the same 860-atom seed. Both native reads found 50 distance, 86 angle and 57 parallelity restraints. A second dictionary lookup reused the same entry without running eLBOW or Phenix. This automatic entry is available for diagnostic preparation. The raw sugar still needs the local fit before checkpoint publication.

C638 bound the site-only Phenix fit to its numbered four-site preparation. It read the 5 dictionaries and all 1,061 interpreted parameter assignments, including the 193 requested base-pair and angle/plane restraints. Only the 21 UY1 atoms could move. Both the native model and the full geometry report matched the independently run local fit byte for byte. The returned model preserved the original connectivity and all 839 bystanders. The nearest contact improved from 0.634 Å to 2.618 Å. The two phosphate bonds were 1.604 and 1.611 Å. Phenix still reported two overlaps above 0.4 Å with A:20. The numbered candidate reopened after moving the run with the original paths and Phenix inaccessible. The next step is to verify how Phenix interprets the cleaned candidate with the same dictionaries and restraints, then check the six protected D:1 angle widths when preparing an ordinary four-site diffraction refinement.

C639 checked the cleaned fit with its five selected dictionaries and six restraint files. The PDB had different headers and chain-end records from the earlier fitted control, which warranted a new native read. Phenix recovered all 860 named positions, all 42 residue assignments and the complete eight geometry tables. Every term in those tables matched by atom names, target, weight and crystal image. AutoRefine’s terminal-protection step then generated the six D:1 phosphate angle replacements. A second fixed-coordinate read found the same six targets with widths of 1° in place of 3°. All 193 original pair and stack requests and all 7,874 native repulsive contacts retained their targets. The six angles started 5.30° RMS from their targets. Their ninefold increase in weight accounted for the entire increase in the fixed-coordinate geometry residual, with identical repulsive forces. This established the protection step on the selected files. The ordinary four-site diffraction round and its checkpoint are still due. The five-cycle result recorded at C625 used the separately assembled model and the unmodified host reflections.

C640 published the fitted A:19 UY1 as a normal review checkpoint. The selected model, five dictionaries, six restraint files and native evidence reopened from the moved dataset with the original paths and Phenix inaccessible. Ordinary AutoRefine then ran five cycles against the same unmodified 4.017 Å host. It retained all 16 measured sugar hands and both flanking O3′–P links (1.605 and 1.613 Å). UY1 N3–adenine N1 and O2–N6 reached 2.929 and 2.830 Å. These four distances and Rwork/Rfree (0.2334/0.2388) reproduced the independently assembled C625 control. All 2,267 reflection indices and all 125 free assignments matched. The six protected D:1 angles finished 1.50° RMS from their targets. One A:19 C4′–A:20 OP1 contact exceeded the native repulsive threshold by 0.494 Å. Three of 50 supplied pair distances elsewhere remained more than three widths long. The native carbon–carbon attachment survived this challenge on host data. The first publication currently requires an explicit Phenix receipt for the fitted coordinates. Keep the returned contacts and the other four planned substitutions in Q07.

C641 obtained the fitted-model reading through the publication command on a separate copy of the completed fit. The Phenix process read the five dictionaries and six restraint files once. It recovered the same model, 42 residue assignments, 193 requested restraints and all eight geometry tables as C640. The verified archive held 24 files in 668,604 bytes and replaced 10,643,953 bytes of working output. The native process and its ownership records added 5,725 bytes. Moving the dataset and reopening the checkpoint with Phenix and the earlier files inaccessible preserved the 12 measured record fingerprints and timestamps. C641 performed fixed-coordinate interpretation. C640 supplies the five-cycle diffraction result for those verified inputs. C642 tested the checked PostMR entry point on a fresh copy of the genuine four-site MR solution. Coot built three sites, Cedar selected the C-linked sugar from the card, NARestraints supplied 193 terms, and Phenix fitted and read A:19. The sole checkpoint reopened as `postmr` in `REVIEW` after moving the dataset and denying access to prior runs and Phenix. All 860 coordinates, 42 assigned residues, eight geometry tables, five dictionaries, six restraint files and the exact host observations matched the C640 parent. The new run used its qualified warm dictionary. C637 covers acquisition on a miss and C640 supplies the five diffraction cycles. Four of the eight panel substitutions have reached this point.

C601 found the source-preserving generator had introduced a 5.779 Å bond between
O4′ and ring C2. All 42 source edges were present. The ten bonds of the purine
ring used its already approved aromatic representation. The recovery now checks
those exact observed ring conversions when identifying one additional printed
bond. It reordered complete atom rows in a fresh attempt and generated all 40
source atoms with the original formal charges and single sugar bonds. The
nine-atom sugar plane disappeared. In a matched one-cycle experiment changing
only the 6MZ dictionary, B:5 base rotation decreased from 38.6° to 8.9°. Its two
pair contacts ended at 3.096 and 3.932 Å, versus 3.469 and 4.128 Å with ReadySet.
The shortened 2MG contact persisted. This comparison establishes dictionary
sensitivity. The remaining 6MZ pair contact and ordinary pucker check stay open.

In both isolated 2MG coordinate seeds, all exact candidate checks passed when
only the coordinate-dependent pucker adjustment was disabled. With the usual
Phenix 2.2.1-6174 settings, the 11 bond, 18 angle and two torsion changes matched
its installed `rna2p` table. The four chirality signs and base plane were retained.
Phenix describes those 11 bonds as generic covalent. Preserve the literal source
bond orders, check the separately observed native adjustment, and keep the
ordinary linked-model and refinement checks in place.

After the qualified Q06 consumer is available, add a separate builder generalization
control before the proposed Cedar integration with main. Mutate **eight residues** into
Watson–Crick pairs spanning different base and sugar modifications, including an
LNA:RNA combination and a source-supported PNA combination where its declared
backbone context is compatible. Prefer catalogue ligands not explicitly repaired
in earlier Cedar pushes. Choose exact codes, sequence/sites and existing source
hashes when preparing the experiment; family names alone do not define chemistry.
Use the existing ligand definitions unchanged: this is a builder transfer test,
not a new dictionary-patching exercise or replacement for the original Q07 matrix.

Include a phosphorothioate case if its exact substitution, linkage, source charge
and phosphorus stereochemical intent (or explicitly declared mixture) can be
represented faithfully. Do not infer that state from an ordinary phosphate or
force PNA into a phosphodiester-link contract. Unsupported input/attachment routes
remain recorded coverage gaps and go into their owning queue package.

Acceptance: preserved input/source bytes, intended mutation and unaffected sites,
base/sugar/declared phosphorus stereochemistry, native atom/link/junction coverage,
and exact NAR Watson–Crick pair membership. Separate construction success,
unsupported chemistry, builder defect and dictionary/native-consumer defect;
a failed case is useful evidence, not authority to alter a ligand or weaken a
guard. Inspect geometry/clashes without equating builder success to refinement
or experimental validation. Catalogue/source selection and the compatible
host/segment recipe are preparation gates; Q09–Q13 retain family/state ownership.
**Queued for closure, not the next test. Q04/Q05 supported-route acceptance is now
recorded above; finish the active Q06 chemical-survival control first.**

### DY — Packaged retained-triazole reference and mutation support

**Explicit ordinary construction complete through C366; automatic public mutation
and pairing semantics remain open.** The existing packaged source, composition,
qualified numerical snapshot and per-site end-state projections now pass through
ordinary PostMR before Coot, then into the complete request. No duplicate owner.

| Established boundary | Evidence |
| --- | --- |
| Source identity and response to rotation about the single C4–N1T bond | C339–C342/C350–C351 established the original dictionary’s behavior. C456 tests the chemical preference for near coplanarity. |
| Free-OH/internal construction and ReadySet | C343–C346 established delivery. C456 identified an unintended A:12–B:4 covalent bond in the historical C346 refinement and repeated it with this link excluded. |
| Modified → canonical → modified and retained seed evidence | C347–C349/C353; PDU↔DY via DT with preserved scaffold/chi. |
| Packaged lookup, source composition and acquisition | C354–C356/C364; exact original inputs and existing native evidence retained. |
| Explicit planning, per-site selection and derivation lineage | C358–C359/C362–C365; source and numerical CIF roles independently checked. |
| Ordinary pre-Coot integration | C366; 190 focused and installed checks; exact mixed-end Coot model, cold complete request, preserved prior controls. |

**Ring geometry and chemical links before wider DY use (C456).** Check the
source-declared triazolyl–pyrimidinone and determine whether Phenix actually
restrains twist between its rings. Test the soft eleven-atom plane at a second
site or against experimental DY evidence before selecting its weight by default.
Measure the ring angle and the signed torsion independently so a half-turn
cannot silently exchange the presented nitrogen edge. C502 adds the final
checkpoint bond comparison. It finds the recorded adenine–DY link and accounts
for the 38 backbone and 53 supplied distances in the registered mixed scaffold.
C503 reads both ends of the same round. In the DY control, excluding the
observed N6–C5T pair revealed a second automatic bond to N4T. Excluding
both exact pairs restored all 38 declared links through five cycles.
C505 carries the two-stage check into ordinary checked refinement and numerical
recommendation. A usable result with an unexplained bond remains available
for inspection. General recovery needs explicit noncovalent intent and independently resolved atom
selections, including their effect on symmetry mates. The
[matched experiments](cif-doctor.md#dy-ring-orientation-and-unrequested-interbase-bond-c456)
include negative chemical controls and a ReadySet readback.

Remaining: deliberate automatic public selection/CLI integration, modified-input
canonical-seed forwarding through the ordinary route, and chemically specified
NARestraints pairing if requested. These are not supplied by a covalent-only
control. Do not reopen completed source/projection work or regenerate identical
numerics. Return first to Q06; see the existing methods and evidence ledger for
exact controls, commands and historical failed attempts. C356's machine-readable
audit is prior orientation, with these later completions superseding its queue.

Laboratory **DY** means the retained **4-(1,2,4-triazol-1-yl)-pyrimidin-2-one
beta-D-2-deoxyriboside**: direct pyrimidine C4–triazole N1T, C2=O retained,
no O4 bridge, pyridyl ring, 5-methyl group or triazole displacement. Simon approved
the preview and authorized distributing the reusable definition with NASolve.
The [packaged CIF](../src/nasolve/data/chemical_references/DY.cif) and
[identity/provenance record](../src/nasolve/data/chemical_references/DY.json)
are the starting reference, not qualified refinement targets. Free 3′/5′ OH and
no phosphate describe this reference only. `YTR` remains a historical preview
label; do not silently alias bare `Y`, infer a deposition code, or turn this
free nucleoside into a linked nucleotide without explicit context.

**C339/C340 source and isolated-native steps complete:** the model-coordinate
adapter accepts the packaged preview as a non-independent seed. A separately
versioned source-declared neutral five-membered C/N representation policy now
permits the complete triazole conversion, preserving H/charges/valence and the
single C4–N1T bridge. Historical policies remain unchanged. A fresh owned Phenix
2.2.1-6174 build passes the existing two-seed isolated native qualification and
cold relocation; the original C339 failure remains intact. No mutation alias,
linked context, ReadySet, Coot or refinement approval yet.

**C341 fixed-response control complete:** the exact C340 native manager preserves
rigid inter-ring rotation: all covalent family targets remain unchanged at ±30/90
degrees, with only nonbonded contacts changing. The existing angle restraints
resist junction bending; +5/10/20-degree tilts add about 0.00652/0.10587/1.64511
to the native angle target. No explicit plane change is justified solely by its
absence. Sampled derivatives pass at the initial, 30-degree spin and 10-degree
bend; all static terms stay fixed. This is not a quantum torsion profile, linked
model or refinement-survival approval. Both native attempts are stopped; the
first local harness field-lookup failure is preserved separately.

**C342 source composition complete:** an explicit DNA scaffold supplies the
sugar/phosphate; the free reference supplies its complete base. Both source hashes,
atom origins and configurations are retained. C116 connected whole-row ordering
avoids the observed eLBOW Z-matrix artifact without changing chemistry. A fresh
DY nucleotide build passes all 21 isolated checks; 192 focused and 192 installed
relocated tests pass. The failed lexical-order attempt is preserved. No mutation
alias, linked/terminal approval or model phosphate change follows.

**Historical C343 task (completed through later controls):** source-owned linked/terminal preparation and whole-base mutation gates,
reusing C133–C139 and later construction owners. Verify how the free-nucleoside
reference enters explicit backbone contexts rather than inventing phosphate
chemistry or activating a DY-name workaround. Retain junction survival as a
refinement check; no additional plane or altered angle weights now.

The earlier four-step DY plan is now represented by the completed-boundary table
above: source/representation, linked/terminal preparation, explicit ordinary
construction and the bounded covalent-only control all have recorded evidence.
Do not repeat them while awaiting a broader ChemDraw importer. The remaining
ordinary automatic selection, modified-input seed forwarding, NAR chemical roles
and advertised refinement-survival claims retain their own gates. Source/alias,
linked-context, preparation and process owners remain shared with other ligands.

Use this as a custom-source addition to Q07/Q12/Q14, not a replacement for the
existing mixed scaffold or held-out catalogue challenge. Close the task when an
installed, relocated ordinary mutation consumes the packaged definition and
retains the intended atoms, stereo, ring/junction geometry and honest residual
reviews. Global DY mutation support is **not enabled by C335**.

### Q08 — Explain persistent mixed-pair geometry

**Open; depends on exact source/NAR evidence, not more iteration budget.**
CGY–DX strain recurs from C27/C28 through the C149 endpoint. Compare intended
chemical state and NAR atom roles/targets, actual proxies, dictionary target
compatibility, initial placement and achieved geometry under a fixed objective.
Preserve valid source and negative controls; separate dictionary, construction
and optimizer causes. Do not infer a target error from high residual alone.

**Check trigonal centres after dictionary generation.** Start with the existing
three-neighbour carbon rule from C206/C208 and the C404/C406 native geometry
readback. Identify the centre from elements, bond orders and stereochemistry.
Compare the three bond lengths, the three individual angles and planarity in
the generated CIF, the prepared model, the restraints Phenix actually used
(targets and widths), and the refined coordinates. A flat group can still
have its substituent pointing the wrong way. Allow chemically justified
asymmetry. Ring substitution, formal charge, protonation and metal binding
matter when choosing an independent reference.

Use the [DF sulfur case under Q13](#df-sulfur-geometry) as the first example.
Flag a suspect target separately from a missing restraint or a model that
moved away from a delivered target. Where a saved fit permits it, compare
the local pulls from geometry and working diffraction in the same physical
direction. Automatic repair needs independent support for the intended
chemical state, target and width. Preserve the original definition and
record the candidate and its source. Qualify a repair through actual
refinement and restart, checking neighbouring links and stereochemistry.
Include a held-out, renamed example with a distorted but flat substituent,
a legitimate asymmetric trigonal centre and a tetrahedral control. If the
evidence is insufficient, retain the usable fallback and flag the site for
review. This is queued work. Q06 phosphate restart remains the next gate.

Done when the residual has a documented causal boundary and either a generalized,
source-authorized correction or an explicit scientifically usable/unusable
selection outcome. No restraint deletion, arbitrary softening, hand inversion or
longer run counts as the explanation. This is tool diagnosis, not an obligation
to solve this particular crystal structure before all software can ship.

## Chemistry transfer and coverage packages

### Q09 — Complete L-DNA and fluorinated-sugar workflow transfer

**Open. Depends on Q01/Q03/Q05/Q06 for ordinary completion.** C110's L-3GBI
whole-model recipe and ordinary membership pass are real. C133 later qualifies
source-projected L-DNA flank/terminal definitions. Return to the L-FANA geometry
case with those qualified flanks; the older C130 trial was never thereby rerun.
Then exercise the same graph/element/stereochemistry rules on a genuinely linked
ribo-fluoro/L-FDNA control and additional L-FANA bases as source evidence permits.

Done when all declared centres, base identity, both links and full junction-angle
coverage survive construction, ReadySet, final native qualification and bounded
ordinary refinement. Preserve the all-sequence recipe, explicit enantiomer-source
identity and collision-safe local NAR mapping. Synthetic renamed controls are
transfer regressions, not live L-FDNA support. Resolve the recorded DG native
hydrogen-name mismatch through verified mappings. Do not make “L-FANA” or an atom
spelling the permission to flip a centre, remove OP3 or change phosphate charge.

#### Experimental FANA/DNA crystals

Queue each nearly solved mixed crystal on its own placed coordinates and reflections. Record its physical DNA/FANA strand map, base and sugar stereochemistry, fluorine position, termini, original Free R assignments and available dictionaries. Start with one mixed crystal and extend to the whole supplied set. For each FANA site, check the atom inventory, sugar hand, covalent links on both sides, pucker, pair contacts and stack geometry before and after ordinary refinement. Inspect local maps and the global held-out fit against the same starting model. Keep unresolved or unsupported chemistry visible. Existing single-site FANA and L-FANA controls cover their stated source and chirality.

Some constructs also have a metal-mediated pair on the DNA. Bind the element, metal and donor atom identities, symmetry mates and coordination geometry to the current model. Preserve that helix and its coordination context when selecting the working span. Compare maps, distances and angles with the original site and enter any uncertain alternative separately. Alder owns the metal interpretation. Pine/Willow owns explicit symmetry partners and protected cuts. Deliver a per-crystal before/after record and a summary covering all received structures.

This coordinate repair serves the FANA paper directly. A future Birch experiment starts instead from the drawing, a physical mutation card and a declared metal site, withholding the solved coordinates. A separate unsolved all-FANA diffraction dataset tests a chemically qualified FANA search body against an intact canonical-DNA fallback. Keep those outcomes independent of the paper repairs and of the L-FANA transfer above.

### Q10 — Finish connected PNA parameterization

**Open. Source network work is complete; native linked state is not.**
C114 supports explicit neutral amide source operations; C117/C118 qualify selected
whole-purine candidates; C119 freezes connected source networks. Implement a
reversible, source-bound native adapter for the final connected reaction state
and qualify actual linked numerics and construction. Pruning isolated monomer
terms is not sufficient evidence of an amide parameterization.

Done when a neutral connected PNA control and a held-out graph traverse exact
reaction/atom ownership, native inventory, derivatives, construction and selected
ordinary use (Q05/Q06), with no phosphate assumptions. Preserve the four unresolved
charged reacting-amine cases for Q13; do not silently neutralize them or claim
that isolated C/A/G controls qualify a PNA polymer.

### Q11 — Held-out linked alpha-L-LNA transfer

**Open. Depends on the existing C143–C150 gates and Q01/Q03.**
10C has a source/native isolated and two-copy numerical control; the separated
copies are not a connected polymer or physical stacking proof. Construct a linked
10C control through graph-derived ports, source-preserving placement, both native
junctions, exact NAR membership and fresh derivative/geometry checks.
9V9 was checked against its actual source in C486/C489. Its flagged OP3 is
a terminal neutral hydroxyl. Standard eLBOW introduced an unlisted sugar
O4′–base C4 bond; the existing C116 row ordering produced an independently
qualified isolated dictionary and retained all four source sugar centres
during base placement. The proposed bridge exceeded the 2 Å base-movement
limit. C490 now binds the successful isolated dictionary to the original
source and the specific failed native attempt. C491–C492 tested both reference
frames. All three host sugar hands match 9V9, yet sugar alignment leaves the
junctions 3.33 and 4.23 Å apart. Transferring the host glycosidic angle before
fitting also exceeded the base-motion limit at all five weights. The next
held-out check is a bounded linked pose that keeps the NARestraints pair and
both backbone bonds. These controls already cover a simple change of frame,
arm weight or host glycosidic angle.

C498 used a fresh TLN mutation card alongside ATL and the held-out 9V9.
All 21 isolated TLN checks passed. Of the existing 27 phosphate-arm fits,
13 preserved the 2 Å base limit for ATL and none did for TLN or 9V9.
Rotating the source-declared sugar–base bond by 30° increments gave a 9V9
pose within the limit, but its two adenine contacts were 4.38/4.42 Å.
NARestraints actually requests 2.8 Å for both contacts in all three cases.
Its sigmas are 0.2 Å for ATL/TLN and 0.4 Å for 9V9. The original host
contacts themselves measure 3.81/3.63 Å. Copying that host shape or
optimizing the two junctions alone leaves poor pairing. Use the existing
three-residue method when testing a candidate and measure both outer
junctions and neighbouring pairs. Keep the 2 Å ordinary limit.

C499 checked the alternate starting models directly in Phenix 2.2.1-6174.
Each four-residue model contained DG–locked sugar–DZ and the opposing
adenine. Phenix recognized the two native phosphate bonds, all eight
flanking angles, and the two supplied NARestraints bond targets with their
actual sigmas. All ten covalent targets and sigmas agreed with the registered
ATL control. All expected heavy atoms were present. TLN and 9V9 needed a
separate 5 Å diagnostic allowance to expose their junctions for this test.
They still exceed the ordinary 2 Å limit. Whole-duplex clashes, stacking,
outer junctions and diffraction remain to be tested for those two residues.

In the source copies used for C499, 10C named a doubly bonded O3P with no
hydrogen, and LCA and LCC flagged OP2 while a distinct protonated OP3 remained
unflagged. These copies still require review. The current wwPDB LCC revision
instead marks OP3 as departing. That source passed checked construction at A:4.
One Phenix cycle exposed a separate starting-B problem: all 22 LCC heavy atoms
had B = 20 Å² in a site whose original 19 atoms had median B = 239.25 Å².
Giving the replacement this median brought P–OP2 from 2.007 to 1.615 Å and
the C6′–C4′ bridge from 2.029 to 1.640 Å. Both guanine contacts O2–N2 and
N3–N1 remained long. C655 then reproduced the median-B control through ordinary
checked preparation and one AutoRefine cycle. The final coordinates and native
geometry file matched the control byte for byte. AutoRefine selected the
checkpoint at Rwork/Rfree 0.2207/0.2251. Five contacts still overlapped by
at least 0.4 Å, and the outgoing phosphate angle remained 7.39 restraint
widths from its target. Read the within-residue geometry at A:4 and A:5 with `cif-doctor residue-geometry`. For the intervening O3′–P bond and its crossing angles, use `cif-doctor phosphate-image` with A:4 as donor, A:5 as phosphate and the explicit identity image.
The one-site control used ordinary DG and unmodified host diffraction. The [Q07 paired LCC–2MG check](#q07--one-mixed-scaffold-ordinary-acceptance-run) now measures the same outgoing phosphate after both substitutions. ATL, 9V9, LCG and TLN passed the original source flag check.
Five other catalogue rows need a different topology.

Done when the held-out code uses the same maintained rules as ATL, including
negative stereochemical and incompatible-host controls, with no code-specific
script branch. Route qualified results through Q05/Q06 before advertising ordinary
support. Preserve the known correct refusal to force incompatible sugar hands
onto a canonical host.

#### Mutate the measured 3T17 parent to locked DNA

**Measured 5 December 2026.** Ordinary AutoMR placed the unmodified 3T17 coordinates independently against the working amplitudes of both locked crystals. The 26 annotated pairs picked one register against the experimental strand design. Coot made 22 ordinary substitutions. The 31-mer carries locked cytidine A1C3T at position 4 and ATL at 19 and 29. The five-lock crystal also carries ATL at 14 and 22. Moving the representation cut away from the intended locks let the two crystal continuations use the existing grouped phosphate restraints. A twelve-atom repair of two former chain boundaries restored native recognition of all 58 internal ASU phosphodiesters. [8SJR](https://www.rcsb.org/structure/8SJR).

Six-cycle comparisons installed the locks either before the first cycle or after three canonical cycles. Both routes retained the full declared molecule, crossovers, sugar handedness and original reflection assignments. The two samples give different rankings by free R. Use backbone geometry, locked-residue strain and local density alongside that number. The source-verified names ACL/ATL and their numerical dictionaries were supplied directly to Phenix 2.2.1-6174. Its usual XYZ weight selection uses free R.

From each more strained six-cycle parent, three further cycles at the usual weight improved free R and reduced standard-backbone exceptions. Matched siblings with more weight on geometry cleared additional exceptions and gave higher free R. Each pair shared its starting coordinates, B factors, occupancies and observations.

The constructor places the ATL O3′–C3′–C4′ angle near its dictionary target at the former 8SJR cut. The restraint remains active and the angle opens during diffraction refinement. At the nine-cycle coordinates, moving O3′ alone cannot reach the target while preserving both neighbouring bond lengths and the measured anchor positions. Review this local geometry before changing a dictionary or the default weights. The two ChimeraX comparisons, site-by-site geometry, native readbacks, working-only omit maps, finished reference and original failures are retained through `NASolve:branch-artifacts/cedar/2026-12-05-8sjr-locked-controls/`.

The same correctly assigned, unmodified T:A pair becomes overcompressed in both crystals during canonical and locked refinement. The starting contacts are close to their requested distances. All 75 ASU pairing distances were checked against the drawing and their printed native terms on every return. The corresponding accepted experimental contacts remain within the descriptive short/long screen. Inspect this adjoining base-pair geometry as well as the locked sugar when evaluating refinement success. The local `pair` ChimeraX view and site-labelled tables retain the comparison.

The ordinary mixed-residue checkpoint handoff still needs to carry the source-verified five-character component alias and the changed cut through the same preparation. The generic alpha-L-LNA and 10C jobs above remain open.

With diffraction treated as tied for this comparison, local geometry gives a
reason to inspect the stronger-weight 5LNA return first. Among 2,346 native
angles, covalent terms beyond five printed widths fall from two to zero, while
two pair angles remain outside. In 3LNA the total stays seven of 2,332 as one
covalent flag clears and a pair angle crosses the screen. Both registered
phosphate groups were measured in their declared crystal images. The six old
5LNA deposition flags clear in every return. A short A6–F28 pair contact still
requires attention in both crystals. These are local review metrics alongside
Rwork/Rfree. No checkpoint was promoted by an aggregate score.

##### Why A6 and F28 came together in 5LNA

**Measured 6 December 2026, Phenix 2.2.1-6174.** A6 is thymidine and F28 is
adenine in the locked crystal. In the original all-DNA model, before adding
any locks, the first diffraction refinement took O4–N6 from 2.825 to 2.078 Å.
The geometry-only coordinate update gave 2.730 Å. The
lowest-resolution quarter of the working reflections supplied about 93% of the
initial inward diffraction force projected onto separation of the intact bases.
Work-only omit maps support the paired region at 4.91 Å. The local correlation
ordering of the two final models reversed when the omission covered both full
residues instead of just their bases, under both tested phase sources. The
data do not distinguish their atomic spacings.

At the stronger nine-cycle return (1.962 Å), the active 2.80 ± 0.20 Å
hydrogen-bond spring pushes outward. The same Phenix bond edit removes the
direct O4–N6 steric term and two nearby steric terms. Holding the original
diffraction weight and harmonic fixed, restoring those interactions moved
O4–N6 to 2.597 Å in one coordinate update, compared with 1.973 Å under the
original neighbour list. Removing only the harmonic on that list gave
1.906 Å. All 79 ordinary covalent angles touching the compressed pair were
within 1.78 native widths of their targets. The inter-base distance caught
a problem the local covalent-angle screen passed. Removing the flanking F27
and A5 sugar contacts together changed the original one-step return by just
0.029 Å. The existing Q06 checks distinguish a bonded edit from adding a
restraint while keeping the same nonbonded neighbours.

Withholding only this one distance for three full cycles brought it to
2.488 Å (ordinary control 2.018 Å). The other hydrogen bond in the pair
opened by 0.222 Å. The largest change in the other 73 contacts was 0.012 Å.
After restoring the ordinary width for three more cycles, O4–N6 was 2.308 Å versus 2.081 Å in the continuously restrained control, with Rwork/Rfree 0.2497/0.2622 and 0.2497/0.2632, respectively. A separate control placed
the two base cores from the original pre-diffraction 3T17 input and relaxed
the adjoining sugars. After six ordinary cycles its two contacts measured
2.441/2.671 Å (matched preparation
2.158/2.558 Å), with all five ASU locks
and all 15 locks and 179 strand links in the expanded molecule. Review these
models alongside local covalent
angles, sugar/phosphate reference exceptions, other pair contacts and the
original 120 free reflections. None was selected automatically.

The site-labelled measurements, failed observer attempts and source-bound
native observations are in
`NASolve:branch-artifacts/cedar/2026-12-06-5lna-pair-forces/manifest.json`.
The molecular overlays, maps and editable figures are in
`ScienceCheckouts:Rowan/2026-12-06_cedar-pair-forces/index.html`.
The 12 models contributed 900 remeasured ASU contacts. Wider use of a
short-range contact treatment needs a matched control on healthy pairs.
The native full steric term plus the ordinary spring already has an
isolated minimum at 2.89 Å. The general pairing protocol remains under Q06.

The three geometry-reader test files passed all 32 tests. The checkout's
`methods.md` and `execution-summary.json` record the focused test command,
the native settings and the identical-input retry of the timed-out control.

##### Native hydrogen bonds, angles and planes in 5LNA

**Phenix 2.2.1-6174, 7 December 2026.** Eight new three-cycle runs and the
verified legacy control used the same coordinates, five ASU locks, two
registered phosphate continuations, 2,255 working and 120 free reflections.
At A6 thymine O4 / F28 adenine N6, changing only the two A:T distance ideals
gave 2.0455 Å. Changing only their widths gave 2.2950 Å. Changing both gave
2.3601 Å. Changing only the two original angle terms to the four native
terms gave 2.0786 Å. With both native distances and their four angles the
contact reached 2.4048 Å against its 3.00 Å native ideal. The legacy control
was 2.0182 Å. Its Rwork/Rfree was 0.2531/0.2628, compared with 0.2530/0.2633
in the native single-pair run. The original weight-selection procedure used
free-set statistics internally. The four work-only omit controls gave
opposing preferences under bases-only versus whole-residue omissions. At
4.91 Å the data do not settle the exact interatomic spacing.

Matched numerical edits and native declarations gave identical 3,825 Cartesian
force components, all 11,007 directed nonbonded records and the same returned
atomic coordinates, B factors and occupancies. The native declaration wrote
`hydrog` and the equivalent edit wrote `covale`. Reinterpreting either mmCIF
alone with secondary structure off restored zero A6/F28 distances or angles.
Supplying the native pair restored two distances and four adjoining angles.
One of 28 component-resolved pairs crossed the 3.4 Å eligibility cutoff on
the all-eligible return. A regenerated request is a new checkpoint input.
Keep the exact original model and pairing policy to reproduce an earlier run.

The single-pair change moved the other 73 hydrogen-bond distances by at most
0.0271 Å. It retained 15 physical locks and 179 strand connections. The
single-pair return had seven sugar/phosphate outer-range exceptions and two
locked-cage angles over four dictionary widths. On the separately measured
native-definition reference, changing all 18 eligible pairs lowered the RMS
of 48 distance and 96 angle residuals from 3.10/2.11 to 2.13/1.21 restraint
widths. The median angle between their relative planes rose from 5.11° to
6.33°. These readbacks describe different aspects of the same coordinates.

NARestraints 1.2.0 uses `--pair-mode native` by default. The option
`--pair-mode edits` selects the established explicit recipes. Standard eligible
A:T/U and G:C pairs ask Phenix for its atom-specific terms. Open canonical
pairs and supported noncanonical or modified components keep explicit
recipes. The single-pair and whole-design controls reused Cedar's existing
plane-force correction and grouped image-phosphate runtime. In the public
1BNA finite differences, native adjoining angles and joint planes agreed
with their energies. A relative-plane force disagreed even on one base pair.
For two pairs and 22 stacks the largest derivative error was 56.46 target
units/Å. The checked Cedar kernel kept the energy and brought the error below
4 × 10⁻⁸. Standalone Phenix users can omit relative planes and stacks when
testing just the native hydrogen bonds and angles. The NARestraints guide
also records two corrected plane selections, the 6I1V pseudouridine control
and the mixed-component limits. [Native base-pair review](https://github.com/vecchioni-lab/NARestraints/pull/9).
[Pseudouridine O2 prerequisite](https://github.com/vecchioni-lab/NARestraints/pull/8).

Across the same 18 canonical pairs the ring-only median tilt rose from
5.04° to 6.25°.
Independent least-squares fits to each six- or nine-atom aromatic ring
gave the same result. All 18 pairs had smaller distance residuals and
17 had smaller adjoining-angle residuals. All 18 ring tilts increased.
Two additional matched three-cycle 5LNA refinements retained the native
hydrogen bonds and angles. With the original pair-plane atoms and the
original 0.027 width, median ring tilt was 5.22°.
Changing only the width to 0.0335 gave 6.29°.
This reduced the plane coefficient by 35%. The two input captures matched
in every other recorded geometry field.
The native definition added C1′ to each of the 36 base planes. At the
same width its median was 6.25°. Most of the measured tilt change
in this model followed the width change.
On the original plane atoms, the tighter width gave Rfree 0.2634 and nine
sugar/phosphate flags. The wider width gave Rfree 0.2647 and six flags.
Both models retained all 179 physical strand links and 15 locks. These
comparisons used the original 120 free reflections and the same
weight-selection procedure.

A8 thymine with F26 adenine retained the largest adjoining-angle RMS
among the 18 eligible pairs in each of the four models. The original
recipe supplied two angles centred on adenine. The full native recipe
also supplied the O4 and N3 angles on thymine. Its four-angle RMS fell
from 6.20 to 3.10 native widths, while the final ring tilt was only 2.85°.
The C4–O4···N6 angle remained 136.6° against a 121.2° target, and
C2–N3···N1 remained 129.0° against 115.8°. A14–B3 was the sole increase
in pair angle RMS, from 0.541 to 0.548 widths. The per-site audit remeasured
576 distances and angles from the four written models and checked all
144 pair RMS values. The figure, active angle inventories and reproducible
measurements are at
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/followup/site-inspection/manifest.json`.

In an 80-iteration geometry-only control on deposited 1BNA, 486 DNA atoms
could move and 80 waters stayed fixed. The initial target was 10,950.69
under both force calculations. At return the stock and checked targets
were 1,851.76 and 1,744.75. RMS tilt across the same 22 stacks was 7.88°
and 5.96°, respectively. RMS error across ten adjoining hydrogen-bond
angles was 1.88° and 1.76°. Ordinary covalent-angle RMS moved slightly the
other way, 0.94° and 0.98°. Gemmi remeasured all 156 values across both
starts and returns. Both runs reached the iteration limit.

The packaged W-frame model provides a separate compatibility control. Its
17 literal scaffold pairs name 44 possible contacts. Phenix built 36 at
the supplied coordinates. Five pairs lost part of their contact set and
one lost both contacts. Adding the central three-pair edits-only file kept
those same 36 distances, 72 angles and 17 planes in either file order.
With all 20 design pairs passed through the new NARestraints mode, Phenix
built all 52 declared distances, 32 native and 20 explicit. This was a
fixed-coordinate interpretation of the frame.

The checked PostMR literal reader previously rejected the empty
`nucleic_acid { enabled = False }` block in the edits-only file. It now
accepts this suppression of automatic pairing when separate explicit
relationships are supplied. The real W-frame input reopened with the same
163 explicit geometry requests as the previous input grammar in either
file order. All three preparations reopened after relocation. Fresh Phenix
interpretations of the three compiled bundles matched all 52 bonds, 88
angles, 20 relative planes and three joint planes, including atom identities
and weights. The checkpoint preparation retains the original inputs and
their checksums. Nondefault native targets, cutoffs and other
settings still require the native consumer.

The models, ChimeraX launcher, editable comparison and validation commands
are in `ScienceCheckouts:Rowan/2026-12-07_native-base-pairs/index.html`.
Native records and original specifications are in
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/manifest.json`.
The software head `821570d36aca8d4dbf6ade7d7e8cbd3868592e3a` passed 78
source tests with Phenix. Each relocated distribution passed 74 tests with
four source-only skips. The initial Cedar consumer panel passed 227 tests.
The reader panel passed 172 tests and the chemistry profile passed 1,884
tests and 10 subtests. With the review wheel installed, unfiltered Cedar
at `6773f2cb` passed 13,560 tests and 321 subtests.
The final runtime at `70ce8572` passed 13,565 tests and 321 subtests,
with 2 opt-in skips. Both runs used
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -B scripts/run_tests.py full --junitxml full.xml`.
The local supplementary archive records the wheel, the input-order
regressions, the matched plane treatments and both unfiltered reports at
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/followup/manifest.json`.

##### NARestraints 1.2.0 on the six-site scaffold

One Phenix 2.2.1-6174 cycle started from the archived 863-atom six-site
PostMR model. The standalone NARestraints CLI received the 19 original pair
declarations. The original stack definitions, eight dictionaries, two sulfur
links, terminal phosphate policy and host reflections accompanied the new
pair file into Cedar’s checked plane worker. Ten eligible pairs gave 27
native distances and 54 adjoining angles. The four modified and five open
pairs gave 23 explicit distances and 38 explicit pair angles. Both geometry
reports retained all 19 pair planes and 38 stacks. The returned mmCIF marked
the 27 native contacts as `hydrog`.

The same mmCIF lists 23 explicit pair edits and both dictionary-defined
backbone joins flanking AS at D:4 as `covale`. Its `_struct_conn.details`
field distinguishes the custom edits from the two chemical links. The PDB
has 48 `LINK` records for 25 distinct atom pairs. Each explicit pair edit
appears on two identical lines, each D:4 join appears once, and the 27
native hydrogen bonds have no `LINK` records. The final geometry report
counts each requested pair distance once. Exact atoms, original requests,
dictionaries and both written formats are bound in
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/connection-labels/readback.json`.

Phenix reopened both returned formats with the original restraint file,
dictionaries and observations in two zero-cycle Cedar preparations.
All 1,015 bond and 1,578 angle definitions matched the first cycle’s final
GEO by atoms, origin, target, width and weight at printed precision.
All 57 relative-plane definitions matched by atoms and native parameters.
The duplicate PDB rows produced one explicit distance restraint per requested
contact on re-entry. A first staging attempt found two paths for the same
observations. Rebinding the data-manager path to the verified original MTZ
resolved the ambiguity. Both outcomes and the relocation readback are under
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/connection-labels/manifest.json`.

In ChimeraX 1.12 the mmCIF opened with all 27 native contacts in its
**hydrogen bonds** pseudobond group and the 23 explicit contacts in
**missing structure**. The two dictionary-defined D:4 joins appeared as
ordinary model bonds in both file formats. The saved viewer observations
are in the same directory under `viewer.json`.

Rwork/Rfree went from 0.2579/0.2552 to 0.2302/0.2335. All 38 backbone links,
all 23 monitored modified-site stereocentres, the sulfur hand and the original
125 test reflections used in refinement survived. UY1 O2···AS N6 finished at
2.84 Å. LCC O2···2MG N2 improved from 4.81 to 3.66 Å against its 2.80 Å
target. The final bond/angle RMS deviations were 0.079 Å/3.38°. The unmodified
host supplied the diffraction. These measurements qualify mixed restraint
entry and one-cycle refinement. Geometry and chemistry still require review.

The new default belongs to standalone NARestraints and its ordinary Python
builder. Existing Cedar callers with an explicit atom map or geometry
override retain their chosen recipe. The 1BNA forced-class control applied
once and reproduced the previous PHIL byte for byte. The ordinary
checkpoint restart is measured below. The release introduced no change to
the NASolve checkpoint format.

All 82 NARestraints source tests passed with Phenix enabled. Both relocated
distributions passed 78 tests with four source-only skips. Seven existing
Cedar consumer modules passed 269 tests on `c813dd8a`. The last unfiltered
Cedar regression is recorded above. The released wheel reproduced the exact
six-site default and opt-out files. The local results, versioned checksums and
relocated measurement replay are at
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/release-1.2.0/manifest.json`.
[Release and opt-out](https://github.com/vecchioni-lab/NARestraints/releases/tag/v1.2.0).

##### Restarting the six-site pair restraints

Phaser placed the W host at TFZ 17.1. Checked PostMR rebuilt the six
substitutions with Coot 1.3.3. With pairing supplied at the refinement
stage, only the 21 UY1 atoms differed from the earlier preparation, by up
to 0.25 Å. A child of that preparation received the exact release coordinates.
The first ordinary one-cycle Phenix 2.2.1-6174 run reproduced the earlier
863-atom PDB byte for byte. The second inherited the saved pair file, stack
file and dictionaries. Both used Cedar’s checked plane forces and the same
125 free reflections from the unmodified host. The selected PostMR
checkpoint was restored after a relocated selection test.

| Written-model measurement | Cycle one | Cycle two, native default | All edits | Geometry-conservative, native default |
| --- | ---: | ---: | ---: | ---: |
| Rwork / Rfree | 0.2302 / 0.2335 | 0.2182 / 0.2252 | 0.2207 / 0.2247 | 0.2341 / 0.2360 |
| LCC A4 C2′–C1′–N1, target 108.95° | 115.4° | 125.3° | 124.9° | 122.95° |
| 6MZ B5 C5–N7, target 1.407 Å | 1.511 Å | 1.571 Å | 1.565 Å | 1.450 Å |
| LCC A4 O2 ··· 2MG C12 N2, target 2.80 Å | 3.66 Å | 3.82 Å | 3.87 Å | 3.87 Å |
| Intraresidue bonds / angles beyond four restraint widths | 8 / 32 | 2 / 11 | 1 / 6 | 0 / 2 |

All three second-cycle jobs began at the same written coordinates. Each
retained 38 strand bonds, both sulfur links and all monitored sugar and
sulfur hands. For the mixed pair recipe, all 1,015 bond, 1,578 angle and
57 relative-plane definitions matched the first native report. Cedar also
remeasured the same 927 intraresidue bonds and 1,334 angles in all 42
residues against their active targets. The usual and all-edits jobs used
coordinate weights of 23.13 and 19.84 with the same 0.5 multiplier.
`AutoRefine/geometry-conservative` kept the mixed pair file and its
23.13 weight, changing the multiplier to 0.1. Both mixed-policy returns
remain unselected children of refine-001 in the conservative control.

With greater geometry weight, B5 came within 1.4 restraint widths of its
target. A4 remained 6.5 widths above target. The other angle beyond four
widths was B7 C1′–O4′–C4′, 105.14° against 110.10°. Phenix lists A5 OP1
as the largest van der Waals overlap for A4 O2′ in all three returns.
The common start had 0.385 Å clearance. The usual, all-edits and
geometry-conservative returns placed the same atoms 0.625, 0.599 and
0.418 Å inside their 3.040 Å nonbonded radius. The source-bound native
rows and ordered images are in `contacts/` beside the geometry-weight
archive. This local correlation leaves the cause of the A4 angle open.

An earlier five-cycle run using the same six-site entrance opened the A4
angle from 108.94° to 120.90°. Two earlier 27-atom fits at the neighbouring
phosphate left A4 at 117.60° and 119.82°. Those two fits used a different
refinement schedule from the present matched siblings. The evidence for
both comparisons, including the archived coordinates and force definitions,
is indexed at
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/geometry-weight/manifest.json`.

Six methyl-ether fixture cases also passed on current Cedar using
NARestraints 1.2.0. On Willow, those six failed with the older 1.1.3
catalogue reader and passed with 1.2.0 under the same Python and numerical
dependencies. On identical UY1 workbook and component bytes, 1.1.3 read N1
as the glycosidic attachment in place of the declared C5. The later reader
honours C5, which matches the C1′–C5 component bond. This reader change
was present in NARestraints 1.1.4, before the native pair default. Exact
versions, molecular inputs and the original refusal are indexed at
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/ordinary-optout/uy1-dependency/manifest.json`.

Cytosine A17 N4 ··· guanine D6 O6 shortened from 3.42 to 3.29 to 3.02 Å.
The saved recipe kept all three explicit pair distances and six adjoining
angles. Fresh NARestraints generation on the three successive models would
choose 10, 11 and 13 native pairs. Two fixed-coordinate Phenix preparations
checked the regenerated 11-pair file. On the matching cycle-one model it
gave A17–D6 three native distances and six angles. On the earlier, more
open model it gave two distances and four angles while retaining the pair
plane. On a separate copy Cedar refused a changed frozen pair file before
another refinement round began.

The archive with the ordinary runs, selection and independent readbacks is
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/ordinary-restart/manifest.json`.
The matched opt-out adds a separate manual child with the exact cycle-one
coordinates and the original chemistry. Its full run can be reassembled
from that archive and
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/ordinary-optout/manifest.json`.
The three returned mmCIFs and the common-frame figure are linked from
`ScienceCheckouts:Rowan/2026-12-07_native-base-pairs/pair-optout/index.html`.
A fresh Cedar installation fetched the published NARestraints 1.2.0 source
and regenerated both six-site pair files byte for byte. The installed Doctor
command reproduced all 2,261 intraresidue bond and angle comparisons. With
the topology extra it also reproduced all 42 sugar-pucker readings on each
model. The commands and input checksums are in
`NASolve:branch-artifacts/cedar/2026-12-07-native-base-pairs/geometry-weight/installed-client/manifest.json`.
The continuation instructions are in the [NARestraints Phenix guide](https://github.com/vecchioni-lab/NARestraints/blob/main/docs/phenix-base-pairs.md).

The prior OneDep repairs started from placed, already modified coordinates. Birch separately tested a 5LNA search from the drawing, mutation card and ideal duplexes, including ordinary MR. [Design-first benchmark](https://github.com/vecchioni-lab/NASolve/blob/birch/docs/campaign-model-roadmap.md#design-first-triangle-search-bodies-and-the-locked-3t17-control).

### Q12 — Resolve catalogue mappings and maintain support coverage

**Open; C105 census is complete, catalogue support is not.** The pinned workbook
has 618 rows / 599 codes: 580 unique rows, eight equivalent alias groups and eleven
conflicting groups. Selected CCD graphs exist for 596 codes; DB/DE/DF are absent
from that source, which does not prove global unavailability. Preserve the reviewed
A1AAZ→DF bridge. Missing mapped names (1DP, 8YN, A1AAZ, DX, US3) and missing base
roles (2PR, 5PY, MTU) require explicit source/NAR decisions. A deaza carbon replacing
a requested nitrogen is not just a spelling alias. Missing marker or blank
phosphate cells are not chemical instructions.

Done when every code/row has pinned source availability, unambiguous operational
identity, role mapping, chemistry/linked/native/workflow status and a next action
for each gap. Validate collision-safe local codes against actual resources; a new
fake label cannot repair chemistry. Keep NAR ownership of pair/stack policy.
Attempt all families with actionable evidence and reviewed exceptions where
necessary; do not close the programme by labeling entire difficult families
unsupported. Name the workbook hash/version rather than assuming the installed
NAR package version identifies that workbook.

**Queued after the Q07 mixed-scaffold check — one construction trial for every workbook residue.**
Start from the C105 census, reconcile it to the exact NARestraints workbook shipped at test time,
and reuse earlier native results when the inputs, tool versions and checks match. Give each row a
record and run equivalent aliases once. Conflicting entries keep their separate row identities.

- Start every trial from a fresh copy of a fixed scaffold. Match the listed parent base to its
  site (for example, a C-like residue replaces C), and keep the partner and neighboring links.
  Use the verified L-DNA scaffold when the intended construction requires the opposite hand.
  Check the local sugar stereocentres against the source. Locked, arabino, mixed-handed and
  non-sugar backbones need their own evidence; a letter in a residue name cannot choose the frame.
  Record an ambiguous parent, unavailable frame or conflicting source as its own outcome.
- Ask Coot and Cedar to build the residue through the ordinary route. Read back the actual
  component, atoms, base attachment, sugar hand, base orientation and both backbone connections.
  Preserve explicit terminal-phosphate intent. Record where construction failed, whether a
  supported recovery worked, and which chemical pattern merits a shared repair.
- Select a small set *in advance* across base and sugar families, including a recovered case
  and matching scaffold controls. Run one Phenix cycle with the same observations and original
  Free-R flags. Record which atoms, restraints, links and stereocentres survived. This tests
  refinement behavior on a control scaffold; its diffraction data cannot establish that the
  experimental crystal contained the substitution. Retain compact per-row evidence and
  representative exceptions using the existing receipt and replay machinery.

**C666 isolated coverage checkpoint:** first fifty: 44 qualified dictionary
routes, five review cases and PDU held. DB → IGU and existing 1WA → DP / 1W5 → DZ
routes remain explicit. The second fifty are now accounted for across recorded
checkpoints: 34 qualified, 16 review. Literal backtick atom-name transport
qualifies 31M in two native reads; its old failed attempt stays unchanged.
This is isolated coverage, not the construction/refinement census above. Keep
pairing-role questions distinct from dictionary representation. No third cohort.
[Current problem list and acceptance](cif-catalogue-gauntlet.md#open-problem-list).
The later C666 local DU control completed five cycles with just A8/A9/A10
mobile. One host-median B initialization cleared four ring-bond findings while
retaining the unchanged numerical dictionary, three sugar hands and both links.
Ordinary PostMR uses the host residue’s median B as the initial value for
eligible new replacement-base atoms. It copies shared scaffold B values
exactly at construction. The local DU panel had 38 links and a three-residue
moving window. It is separate from the B40 register comparison.

Use `nasolve cif-doctor assess --run AUTO_RUN --checkpoint CHILD --refined-links`
for a checked refinement checkpoint in the ordinary registry. For the separate
seven-strand DNA rank, compare the [writer and its native bond table](drawing-to-coot.md#carry-a-complete-rank-into-refinement)
with the intended strand order. That check counts the actual backbone
links. It cannot qualify a modified component dictionary.

Fourteen of the fixed twenty plus DU completed
five local cycles; six use a wider diagnostic placement and retain ordinary
refusals. Active restraints and source hand survive, but UFT's ring target and
ATL/TLN's locked-ring comparison definitions need distinct review. Five completed
cases have no exact comparison entry. Six unrun cases remain assigned to Q06,
Q07 or Q13; no cohort denominator changes. Keep actual OneDep validation separate.
[Automatic B, fixed-panel accounting and next acceptance](cif-catalogue-gauntlet.md#automatic-starting-b-and-the-original-twenty-member-local-panel).

### Q13 — Close chemical-state and attachment-policy gaps

<a id="df-hg-dt-comparison"></a>

**DF–Hg–DT donor-state evidence (C409).** The intended Hg bridge replaces the
N3 hydrogen on DF at A:12 and DT at B:4. The earlier refinement used two explicit
Hg–N3 restraints and had no H3 coordinate at either site. Both separately named
deprotonated sources passed isolated Phenix dictionary checks. Generation preserved
the declared N3 formal charge of −1 and the three source-relative sugar
configurations. Ordinary source selection retains the neutral parents. The
native monomer reader exposes partial charge only. The existing
ledger entry `declared_metal_donor_state_2026_11_19` binds the neutral parents,
native checks, independent review and site map.

**C410 matched refinement complete.** Hazel ran both five-cycle Phenix refinements
from identical heavy-atom coordinates and reflections. Rowan prepared matched
neutral controls using the generator settings of the deprotonated derivatives.
Both states kept the two Hg contacts, the same weighted base-plane memberships and
the original backbone links. DF's sugar–base distance and ring flatness improved,
while its thiocarbonyl bond moved farther from its own target. Heavy-atom targets
and their uncertainties both changed. The outcome cannot be attributed solely
to removing H or to changing formal charge. The cases remain unselected research
controls. Explicit metal donor-state integration remains a post-build decision.

<a id="df-sulfur-geometry"></a>

**DF sulfur geometry, 22 November.** The matched neutral QF1 targets came
from the Phenix 2.2.1-6174 eLBOW builder. Its N1–C2–S value was 126.83°,
and the metal-pair fit reached 135.32°. The independent, unrestrained crystal
structure of free 2-thiothymine gives 122.57(9)° for N1–C2–S and 122.80(9)°
for N3–C2–S. It has neither the sugar nor the Hg–N3 bond. Use it to flag the
distortion and require evidence for the appropriate donor state before changing
any targets or widths. [Primary structure, Table 1](https://doi.org/10.1107/S010827010201315X)
and [Alder’s source audit](https://github.com/vecchioni-lab/NASolve/blob/Alder/docs/metal-df-c2-angle-audit.md).

The numbered input measured 126.82° and 115.90° at the two sulfur angles.
After five cycles they were 135.32° and 108.70°. At that endpoint, moving
S1 back within the ring plane improved both angle restraints and the total
geometry score locally. Working diffraction favoured the other direction.
Holding the rest of the 5.06 Å DF–Hg–DT fit fixed and restoring the first
angle to 126.83° changed R-work from 0.306622 to 0.306667. The two-angle
penalty fell from 27.04 to 0.23. This isolates one improvement and its cost.
The correct metal-bound targets and their survival during a fresh refinement
remain open. Simon would favour supported local chemistry at this small
R-work cost. This observation is specific to this dataset.

C580 reread the native geometry from nine completed fixed-Hg FT controls.
N1–C2–S1 finished between 126.8° and 128.2° against the same 126.83°
dictionary target in all nine. These fits demonstrate delivery of that
target under the tested conditions. The earlier 135.3° result remains tied
to its separate fit. For a public cross-check, 9E20 is a 4.72 Å DF–Hg–5IU
structure with two Hg sites. The Hg nearer the two N3 atoms is 3.01 and
3.08 Å from them. Both deposited metal-link rows describe O4 contacts
to the other Hg. These coordinates provide a second example of the chemical
environment, with insufficient information to set a precise N3-bound sulfur
angle. [9E20 coordinate deposition](https://www.rcsb.org/structure/9E20)

**C374 DF source-state confirmation:** exact original, numerical, plane-added and
refinement dictionaries retain OP2 charge0/HOP2 and a single P–OP2 bond. Its
1.571 Å target (sigma0.022), versus OP1's1.473 Å (sigma0.012), is source-derived.
Source-preserving internal projection intentionally retains this nonreacting state.
Establish the intended linked phosphate state before any general H/charge/target
transition; coordinate OP3 removal and successful mechanical delivery do not
decide it. This is not a diagnosed cause of DF glycosidic stretching. Reuse the
existing Q13 contract; exact hashes live in `df_retained_phosphate_state_2026_11_17`.

C613 found the same OP2 distinction in internal 2MG, 5MC and 6MZ. Each source
and the ReadySet dictionary retained a neutral OP2 with HOP2 and a single P–OP2
bond. After the explicit OP3 reaction, Phenix still used P–OP2 targets of
1.572–1.581 Å. The three neighboring ordinary DNA controls used 1.480 Å for
both nonbridging bonds. Both five-cycle returns followed the respective targets.
A chemically declared conversion to an internal monoanionic phosphodiester would
need to carry H, charge and numerical targets together. Reuse the existing Q13
source-state work. The present result does not assign a proton from diffraction.

**C265 concrete holdover:** curated 1AP has singly bonded terminal OP3 with charge
−1 and no H. The explicit native backbone rule supports a neutral hydroxyl leaving
group, so it refuses this internal link. General support must identify the source
port by graph/state, preserve nonreacting OP1/OP2 and every retained charge/H,
record the exact leaving-group and total-charge change, and qualify the linked
native dictionary. Do not neutralize the source, bypass the explicit representation
rule or add a 1AP-only exception. C58's earlier unqualified/legacy pathway does not
establish this newer source-bound operation. Keep the refusal until that authority
and native evidence exist. Original acquisition itself passed.


**Open; incremental prerequisite for affected Q04/Q07/Q09/Q10/Q12 cases.**
C152 reconfirms the specific Q03 phosphate-state boundary: retained PDU/5PC
sources and numerical base dictionaries differ in HOP2/HOP3 and OP2/OP3 charge.
Account for the intended state and each source/site operation explicitly; the
linear-torsion omission neither repairs nor authorizes that state transition.
C153 closes Q03 diagnostic composition using exact-source saved candidates in a
separate complete-monomer control. It leaves this mixed-scaffold transition open.
Finish explicit source-preserving H/charge/protonation, atom aliases and attachment
ownership where current DNA/L-DNA or neutral amide contracts do not apply.
Include aliased terminal operations, charged reactive PNA states and a real
3′-phosphate/nonstandard-backbone example before claiming that support.

C191 adds a separate actual consumer failure: its declared neutral-purine DA
candidate is retained, then both isolated seeds assert `HOP2!="HOP3"`. C121
recorded the mapper assertion for DG. Preserve the exact C191 source, policy and
consumer evidence under `full_model_source_owner_2026_11_10`; this is not proof
that the source protonation is wrong, nor the same evidence as C152's source/
candidate state difference. C194's fresh diagnostics isolate a missing HOP2
translation entry, but adding that identity mapping alone exposes a second
failure: loaded DA and effective native Ad differ, leaving HOP2 unexpected and
without an energy type. Phenix's existing explicit per-residue CIF selection then
refuses an O3′–HO3′ terminal bond conflict at both seeds. Preserve strict conflicts
and both negative controls; neither is a qualified workaround. C166 5PC and C172
PDU retain both phosphate H atoms, all 21 conditional checks and exact saved proxy
signatures in the same experiment. Every experimental worker is rejected by
ordinary authentication; no new qualification/runtime is published.

The next native compatibility gate must join exact source-component consumption,
terminal-modifier ownership and observed effective state before versioned worker/
consumer/cache integration. Include mapper source and native-extension pins,
legacy cold replay, both coordinate seeds, current linked sites, unaffected and
held-out controls. Reuse the existing source-state/projection and process owner;
do not create another hydrogen-name classifier or retry scheduler. Standard-name
parser controls are not the Q07 modified-residue challenge. Do not delete or
rename source hydrogens, force an energy type or relax conflict checks merely to
bypass these failures. See the [C194 controls](cif-doctor.md#native-hydrogen-mapping-and-component-ownership-diagnostic-c194).

Done per operation when exact allowed changes have source authority, independent
native effective-state evidence, unaffected-site checks and a held-out graph.
Protect intended terminal phosphate; unwanted internal OP3 is governed by declared
link context, never a blanket add/delete rule. Keep source-relative stereochemistry
and experimental protonation separate from unavailable absolute CIP/charge APIs.
Use reviewed graph/hash/version-scoped exceptions if a native consumer errs;
never let a whitelist waive unrelated chemistry checks. Ask for scientific intent
only after available evidence and proven usable fallbacks cannot settle it.

### Q14 — Recover missing challenges and calibrate scientific findings

**Explicit follow-through: chemistry-family numerical references (C666 audit,
9 December).** Extend C332/C333's existing source-aware discovery and repair
route, rather than add residue-code exceptions or another executor. First qualify
uracil-base targets across changed sugars using full typed ring/substituent,
H/charge/tautomer and attachment correspondence. Separately select appropriate
locked/bridged-sugar comparison references; a mismatched validation target must
not trigger an unqualified coordinate/dictionary correction. Keep target widths
and provenance explicit, and unsupported or competing references in review.

Acceptance: renamed-code/atom positive controls; changed chemistry/bridge negative
controls; valid unusual geometry left alone; bounded native three-residue/five-cycle
checks; source/active/reference values shown separately. Reuse Q03/Q04 for repair,
Q06 for returned geometry, Q11 for locked-sugar transfer, Q12 for fixed-cohort
accounting and Q13 for chemical state. Automatic numerical ring transfer and general
prospective deposition reference assignment are still open; existing C333 delivery
is already implemented for its narrow bond family. [Audit, existing evidence and
scope](cif-catalogue-gauntlet.md#automatic-starting-b-and-the-original-twenty-member-local-panel).

**C666 — 9 December source-restraint repair/cohort checkpoint:** first fifty:
44 qualified / five review / PDU held. Second fifty: 34 qualified / 16 review,
with all 37 previously unrun entries completed. The latest atom-name repair
preserves the source label and all native chemistry checks; two 31M native reads
and 212 focused tests pass. PDU stays Q06. The six earlier linked construction
observations remain six. No new refinement, OneDep, full-library or third-cohort
run. Use the retained exception receipts to choose a family repair rather than
repeating the completed panels. [Methods and acceptance](cif-catalogue-gauntlet.md).

The first archive pilot covered 57 modified sites in six entries from five
studies. The chemistry-only screen nominated two sites. Both exact measurements
were already flagged in the deposited validation reports. In 6JV5 A5 an ordinary
local Phenix fit restored the 5-methylcytosine substituent bond from 1.391 Å to
1.504 Å. The independent small-molecule reference is 1.50 ± 0.02 Å. Providing
that extra target gave 1.499 Å and the same reported Rwork/Rfree. In 3P4A D414
the 2′-fluorine has strong working-set omit density near its deposited position.
Moving the sugar group improved the flagged angle while worsening two other sugar
angles and slightly lowering the local map correlation. Retain that site for
review. The screened moieties in 8PFQ and 4C5X and both sulfur-side controls in
5JLW/5JLX warranted no coordinate change. Forty-eight sites came from 3P4A.
The next archive trial should test whether the audit adds information beyond
wwPDB and routine local refinement in a new study. Keep the original Free-R
assignments, sound-site controls and the option to leave an unusual site alone.
[6JV5](https://www.rcsb.org/structure/6JV5) · [3P4A](https://www.rcsb.org/structure/3P4A).

Pair reassignment needs a separate pilot with the lab's topology program.
Record the atoms, interacting edges, relative orientation and crystal image
before assigning a Saenger class where one applies. Include independently
annotated noncanonical pairs, modified donors and acceptors, and ambiguous
low-resolution contacts. Preserve the deposited pairing whenever alternatives
remain unresolved. [Leontis and Westhof, geometric classification](https://pubmed.ncbi.nlm.nih.gov/11345429/).

**Open; separate tasks with explicit evidence availability.** The original
8RO/DE and failed 1AP artifacts remain unclosed historical-source questions.
Use their exact hashes/graphs if available; do not equate public 8RO with lab DE
or search unrelated unpublished datasets by basename. Public controls cannot
retrospectively establish the cause of an unavailable failed input.

Also qualify finite-width plane/angle decisions and valid alternative torsions/
puckers against legitimate canonical, exterior-planar, unequal-sigma, metal and
improper controls. Preserve the reviewed 5CM correction's exact scope. Done when
repair-triggering classifications have documented false-positive controls and
calibration, while descriptive findings stay descriptive. Missing historical
fixtures may remain explicitly unresolved and limit the corresponding claim;
they should not block unrelated demonstrated chemistry forever.

## Delivery and explicitly separate work

### Q15 — One plain-language result and refreshed user explanation

**Open. Depends on Q05 and the chosen supported scope.** Join recovery, selected
fallback, remaining scientific questions and exact inspection commands into
ordinary reports and the solution PDF. Update the existing user-oriented CIF
Doctor explanation/PDF lineage and [human overview](cif-doctor-human-overview.md)
when the integration actually ships; keep the editable figure consistent.

Done when a student can see what was repaired, what will refine, what remains
uncertain and which exact checkpoint to inspect without reading CIF tables.
Keep selected versus latest explicit and do not call an isolated numerical pass
complete support. A developer review receipt is not mandatory student approval.

The November 26 audit consolidated the handoff and the current work order. Continue distilling the detailed guide/overview chronologies into stable public
methods plus clearly archived evidence, preserving existing anchors, original
verdicts and receipt hashes. Distill durable product architecture before moving
internal deliberation to the private notes repository. Do not copy live-run data
or chat transcripts into the public project. This is the documentation cleanup
already noted after C133, not permission to delete historical evidence.

#### Regional helix analysis for publication

**Open under Q15. Required before NASolve completion.** One offline analysis
should let a scientist measure a declared region in a model and compare the
same region across checkpoints. Willow needs it around a bend or an opening.
Alder needs it around a rotated cluster. Cedar supplies the chemical identity
and ring mapping at modified sites. The [machine-readable milestones](helical-geometry-plan.json)
hold the acceptance checks, publication benchmarks and current discrepancies.

1. **Identify the pairs.** Carry the two strands, residue and crystal-image
   identities, atom choices and region through each comparison.
2. **Measure twist and width.** Report signed **simple** twist per base-pair step.
   Preserve the P–P diameter across each pair and both phosphate-to-axis radii
   at each step in separate columns. A half-diameter is a derived half-span.
   Give the specific reason for an unavailable measurement.
3. **Export the evidence.** Show the steps flanking a modification, the weighted
   regional mean and bp/turn. Export individual rows, checkpoint differences,
   units, weights, coverage and model/method provenance. Qualify the same reader
   on deposited structures and on a genuine before/after bend. A report can
   accompany a solve without running another refinement or selecting a model.

The mmDNA benchmark uses Table S15 for simple twist and Table S17 for P–P
diameter. On 7SDF the first calculation gave 34.57° across the two flanking
steps (published 34.58°) and a P–P diameter of 18.19 Å (published 18.2 Å).
On 7SDG the local twist differed by 1.72°. Keep this comparison open.
On the curved 1TC3 duplex, both local phosphate radii reproduced the 3DNA
manual’s printed values across all 18 steps. The PNAS model’s 1 nm cylinder
radius is an input to its topology calculation. It supplies no experimental
radius target. [mmDNA](https://doi.org/10.1002/adma.202210938) ·
[Tertiary chirality](https://doi.org/10.1073/pnas.2321992121) ·
[Web 3DNA](https://doi.org/10.1093/nar/gkz394) ·
[3DNA radius benchmark](https://web.x3dna.org/public/3dna_old/doc/x3dna_v1.5.pdf)

### Q16 — Final integration, portability and retained-artifact closure

The 0.2.0 checkpoint makes the existing checked preparation, declared phosphate
refinement and read-only sticky-end inspection available together. Keep Cedar
open for Q07 and the remaining chemistry work. The full-programme release gate
below still owns catalogue breadth, platform and campaign capacity.

For NASolve completion, verify the [Q15 helix analysis](#regional-helix-analysis-for-publication) and publication export on the integrated build.

The specific C171 diagnostic-masking follow-up is resolved in
[C185](cif-doctor.md#preserve-primary-failures-during-diagnostic-reporting-c185):
all existing exception-note paths share best-effort handling, and a failed
prepared-repair progress write preserves the original error/timeout. Tests cover
missing/disabled/broken note support and unchanged ownership refusal. These run
on Python 3.12.14, including a relocated checkout; actual Python 3.10 execution
and full platform qualification remain part of the release gate below.


**Open; release gate.** Q04/Q05 acceptance is for the explicit serial route, not
default activation or arbitrary native campaign capacity. Review available disk
against whole retained requests, raw inputs, other stages and native scratch;
representative 100-dataset native deployment has not been run. Keep unknown/failed
work, pre-seal AutoSol exclusions, standalone ownership and historical migration
limits visible. State whether the proposed checkpoint ships bounded
explicit tools or the automatic engine, then review the actual Cedar→pine→main
diff and interactions with the other NARestraints/metal work. Run the unfiltered
full suite on the final combined source, relevant ordinary/native controls and
relocation with original paths unavailable. Exercise macOS/Linux process/path
assumptions for supported environments; record any untested platform explicitly.

At integration, keep Willow W35's fallback to the named RMSD header in
the returned Phenix PDB alongside Cedar/Alder's final log-table reader and
Cedar's per-cycle target and weight observations. On the C586 plane-only
return, both sources gave bond RMSD 0.037 Å and angle RMSD 4.408°.
Exercise W35's missing-log case, the preference for a valid final log,
and C589's target-switch case together on the merged reader.

C622 reproduced a Willow restart failure before any new round was reserved.
C607 had extended the live NARestraints reader to accept a frozen workbook.
The older phosphate workers still required the earlier reader bytes. The
installed Cedar package now supplies that exact reader to V10–V12. After
relocation all ten supported worker bundles matched every corresponding byte
from `d3d71cde`. Each phosphate bundle has 20 members, including its entry
and package initializer. Existing checkpoints and live workbook selection keep
their respective rules. Willow owns the actual descendant refinement.

Verify two other shared entry points on the installed integration candidate.
Willow registers five TopoStitch commands in addition to `nasolve`. Exercise those
commands and the existing chemistry entry point from that installation.
For Coot inspection, Alder already carries both Willow's map-origin record and
Cedar's check on the prepared model and dictionaries. Reuse that combined path.
Open a chosen preparation with an inherited map and verify which checkpoint
owns the coordinates, chemical definitions and map. The navigation record can
identify an inherited map even when its coefficient-generation policy is unknown.

Current qualified source and pending full candidates are recorded once in the
maintained [handoff](development-handoff.md); qualification follows the exact
source, not a branch name. Historical C391 `8ccec55b` passed 11,983 tests with two
existing native opt-in skips and 292 subtests in 3196.08 s. W135 independently
sealed 1,413 unchanged tracked files, exact NARestraints `a9264f9e` and stopped
process ownership. Commands, skipped-test reasons and hashes remain in ledger
`full_c391_regression_2026_11_18`. Older C220 green and C222 partial results retain
their original evidence; neither defines the current baseline.
C386's later unfiltered run finishes with 11,873 passed /46 failed /2 skipped
and 281 subtests (3266.71 s). W132 resolves all 46 on the exact source: host
process permissions give 45 passes and one residual; exact byte-identical
NARestraints Git-source metadata resolves the remaining source-bundle test.
No product fix or new skip. Preserve failed full and diagnostic reruns separately;
this does not establish an uninterrupted full pass or qualify later Cedar.
See ledger `full_c386_regression_resolution_2026_11_18` and W132 `5c107fb9`.
C169's interrupted run remains historical non-pass evidence. Final combined
Cedar/pine/main source still needs its own integration regression and native checks.
C220 also retires 89 audited old source-build copies and archives 1,353 older
validation scripts outside the product checkout, with byte verification before
removing redundant originals. Preserve published evidence and archive owned
runners under the [branch-artifact policy](collaboration.md#branch-artifact-archive-and-merge-cleanup)
before retiring branches/worktrees. Inventory first; do not clean unrelated runs,
old environments or user material. Keep older readers/receipts and documented
migration behavior. This queue does not authorize a merge.

#### Final implementation task — call the NASolve workflow AutoPhase

**Queued, not implemented; 2026-11-13.** After the agreed Cedar chemistry,
consumer and reporting work, rename the public NASolve workflow **AutoPhase**,
explicitly described as using **Phenix AutoSol**. This is the last implementation
task in Q16, followed by final combined-source validation and merge review;
it does not interrupt Q04/Q05 or authorize a merge.

The [machine-readable compatibility audit and plan](autophase-rename-plan.json)
pins the four audited branch heads, source boundaries, synthetic check and
acceptance criteria. Add public aliases through the existing implementation;
retain `nasolve autosol`, `phenix.autosol`, native `autosol.*` settings and existing
saved run/campaign identities. No bulk replacement or historical-run migration.
Preserve both Alder's exact HL phase-label fix and Cedar's checked-preparation
validation; recheck branches before implementation and reconcile correctness
separately from naming. An on-disk/schema rename is optional later work.

### Deferred extensions — retained, not hidden release requirements

- **ChemDraw references and restraint bundles:** future input support through an
  explicitly mapped chemical interchange (for example stereochemical SMILES or
  Mol/SDF after actual compatibility research), with graph/source provenance and
  numerical qualification. Drawing-to-model building is a separate workflow.
- **Sticky-end stitching / symmetry geometry:** user-deferred. C111 found distinct
  GC versus AT geometry/plane outcomes. Symmetry-image soft-bond exclusions,
  planes/parallelity gradients and large helix motion need their own design and
  native validation. Never turn complementary overhangs into an undeclared
  covalent pseudolink. Not a CIF Doctor release blocker.
- **Routine metal donor-state handling after NASolve is built.** Revisit whether
  to integrate site-specific donor definitions into normal metal preparation and
  refinement. Use the [DF–Hg–DT comparison](#df-hg-dt-comparison) to judge the
  benefit. The current build and Cedar merge can proceed independently of this feature.
- **Metal-pair GUI and unusual coordination:** coordinate through the existing
  metal-builder/NAR contracts and preserve the other branch's work. Do not infer
  metal valence or repurpose ordinary organic repair rules without authority.
- **Broader Doctor orchestration / guided human decisions:** retain data, Free-R,
  geometry and campaign evidence boundaries. A human decision needs exact inspected
  evidence and selected action before a future automated Doctor can propose it.

## History reconciliation and orphan-work audit

The [native ledger](cif-linked-native-registration-evidence.json),
[implementation map](cif-restraint-doctor-implementation.json),
[runtime contract](cif-doctor.md) and [methods blueprint](cif-restraint-audit-methods.md)
retain original outcomes. A historical “pending” is not reopened if a later record
closes it. Conversely, a later successful isolated control does not close an
unrelated linked or ordinary-workflow gate.

| Delivery range | Reconciled outcome | Current disposition |
| --- | --- | --- |
| Original blueprint / C00–C04 | Initial assessor, bad generated-bond quarantine, installed eLBOW option/source-state retention and reproducible IGU candidate. | Keep original design/failed-input evidence; automatic orchestration is Q04/Q05, missing challenge provenance Q14. |
| C05–C14 | Native modifier registration, singleton component metadata, terminal/outgoing state controls and Phenix CLI compatibility. | Later readbacks supersede early native-pending notes. Source state and unsupported charge readback remain scoped under Q13/Q06. |
| C15–C20 | Endpoint inventory, whole-fragment construction and source-retaining DF; saved-endpoint reload/serialization. | Reuse C18 DF evidence (C98); do not regenerate solely because it is old. Cutoff-created proxies remain distinct from deleted intended restraints. |
| C21–C29 | Exact NAR membership, parallelity derivative diagnosis/correction, bounded geometry and source-state review. | Numerical defect has a bounded diagnostic remedy; ordinary-consumer applicability Q06 and persistent pair strain Q08 remain open. |
| C30–C37 | Source dialect, bond-token, charge/stereo preservation diagnosis and controlled native translation. | Historical “run C33/C37” instructions are superseded, not current queue entries. Their source/chemistry findings remain evidence. |
| C38–C46 | PDU/5PC declared-linear terms, source/ReadySet ownership and exact effective changes. | General repair/attribution now C142/C149/C150; compose source-qualified selection in Q01/Q03. |
| C47–C58 | Generator constructor/stereo/order failures resolved into explicit source-preserving candidates and linked controls. | Temporary native stereo conventions do not permit molecular inversion; final-state extensions Q10/Q13 remain. |
| C59–C70 | Whole-model selection, portable bundle, Coot whole-base transport, frozen dictionary store and source alias route. | Bounded reuse exists; later policy/consumer cases still need Q04/Q05. |
| C71–C79 | Ordinary cache acquisition, truthful ReadySet trace/consumption, bounded transport and per-component ordinary arguments. | Implemented, not orphaned. Do not recreate these mechanisms in a new orchestrator. |
| C80–C95 | Mixed scaffold, source/link recovery, derivative/geometry/torsion work, portable endpoint and public runtime. | Old Mac-pending snapshots are resolved by later return/replay records. Public mechanics do not settle source-DF or final acceptance. |
| C96–C104 | Consolidated readbacks, source DF recovery, PDU derivative/precision diagnosis and exact omission inventory. | Reused by C142/C149/C150; ordinary mixed acceptance Q07 remains. |
| C105–C119 | Catalogue census, graph ports, reciprocal/native links, whole-model L-DNA, symmetry audit, name/H binding and connected PNA source networks. | G1 complete; Q09/Q10/Q12/Q13 retain family/native gaps. Sticky ends explicitly deferred. |
| C120–C133 | FANA source/stereo policies, explicit L-FANA identity, binding/placement, topology/derivatives, bounded geometry and repaired flank definitions. | Return to the actual geometry/workflow with repaired flanks (Q09); no blanket L-FDNA support. |
| C134–C141 | Focused-test policy, ordinary reuse checks, explicit policy storage, full native monomers, ReadySet bundle/serialization and public selected evidence. | Implemented components; missing ordinary composition is Q01/Q03–Q05. |
| C142–C150 | ATL source/native construction, generalized furanose placement, held-out isolated 10C, captured numerics/geometry and maintained linear repair attribution. | Mechanics now pass for the repaired mixed manager; no automatic or scientific adoption. Q01/Q03/Q07/Q08/Q11 remain. |

This audit also corrects stale top-level ledger pointers (C115 “current”, C37
“next”) while preserving their exact old values as historical metadata. The
2026-10-11 methods introduction now distinguishes implemented native diagnostics
from pending ordinary integration. The [original G1–G6 generalizer goals](https://github.com/vecchioni-lab/NASolve/blob/972a822244ad269067f76c2d2ed2f1746aa3196b/docs/development-handoff.md) explain the catalogue census, chemical identity, recovery, native proof, ordinary workflow and coverage. The numbered packages here own the remaining decisions.

Audit by Rowan · Codex desktop. Future contributors should record completion
against the job ID with exact code/evidence and remove only the open status, not
the historical scientific caveat it resolved.
