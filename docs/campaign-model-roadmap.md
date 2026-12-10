# Campaign model, sequence, and recovery roadmap

Status: durable design addendum for the campaign architecture, broader than the
current W/5W6W execution slice. The [development handoff](development-handoff.md)
owns current ordering and validation status; this document is not a second
active work queue.

## Goal

Campaigns must support both closely related construct series and genuinely heterogeneous structure families. NASolve must not assume that every dataset in a campaign differs only by sequence or chemistry. A campaign may contain:

- one search scaffold with many sequence or modified-site variants;
- several related search models with small geometric changes;
- different space groups or copy-number expectations;
- per-dataset models generated externally from sequence/design and imported with
  explicit provider provenance;
- experimentally solved models that later become useful search models for unsolved siblings; or
- mixtures of these cases within one campaign.

The human-facing configuration should stay simple even when the frozen internal record is rich.

## Experimental families and scientific extension boundaries

A campaign groups related experiments; shared sequence is one possible family
relationship, not a required campaign property. Explicit design metadata may
instead identify shared geometry, topology or discrete construction parameters.
Different family types may coexist in a campaign under an applicable project
policy. The current sequential executor remains its narrower implemented slice.

Keep three responsibilities separate:

- experiment definition: declared invariants, variable parameters and explicit
  dataset/thread membership;
- model provision: how candidate coordinates are selected, generated or
  transformed for a member;
- reuse eligibility: what permits an artifact from one member to seed another.

Family membership is not evidence of MR-model compatibility. Sequence-defined
families use explicit chain/residue correspondence; geometry/topology-defined
families may use other reviewed providers and compatibility rules without a
shared sequence or coordinate template. Compact design metadata identifies
intent, not proof that generated coordinates satisfy it.

The immediate sequence-defined case is the W-scaffold chemistry series:
compile a reviewed scaffold sequence and dataset/thread site declarations into
one effective residue target. Using the metal-adapted W reference does not
request metal atoms or validate metal coordination. Watson-Crick-like
proof-of-principle restraint policies and explicit metal-pair hypotheses belong
to distinct reviewed project policies; component identity alone establishes
neither pairing geometry nor metal occupancy.

A separate metal-pair project can later add declared metal-site construction,
coordination candidates, restraints and evidence checks. Existing multi-candidate
budgets and inspection rules apply; the ordinary WC-like path must not silently
become a metal-site inference engine. Broader geometry/topology providers remain
later extensions, not prerequisites for the present sequence-family work.

[Sequence-family target assembly](sequence-family-targets.md) records the
compiler, explicit opt-in standalone AutoMR/PostMR integration, live validation,
dataset-level campaign reference snapshots, and explicit named sequence-thread
binding from root `nasolve-campaign.toml`. Thread sequence/site overlays are
frozen into dataset target intent with dataset overrides retaining higher
precedence. This binding still does not establish search-model compatibility or
cross-dataset model reuse; broader family/model orchestration remains separate.

## Three-orientation asymmetric-triangle check (W93; planned)

Simon requested an opt-in campaign check, tentatively `-checkasym` (spelling and
runtime schema are not implemented). Start strictly **after PostMR and the first
refinement**, from one usable placed, sequence-labelled triangle checkpoint;
compare Orientation 1/2/3: nominal 0, 120 and 240 degree rotations about a
**molecular approximate threefold axis** through a registered pivot. This is not
an assumed crystallographic operation: the public better-resolved control
[7U3O](https://www.rcsb.org/structure/7U3O) is P1 at 3.31 Angstrom. Infer/validate
the pivot and axis from labelled junction/arm correspondence; unequal shapes may
need fitted cyclic placements instead of literal exact 120-degree symmetry.
Preserve sequence labels, strand polarity and arm identity with each rotated
model. A base relabelling alone is not equivalent when shapes differ.

Keep observations, unit cell, indexing/origin and Free-R assignments stationary.
Rotate the molecular coordinates in the crystal Cartesian frame about the pivot,
not the cell origin, and retain exact transforms. Reconstruct a whole motif from
registered ASU pieces if needed before rotation and choose a valid representative
cut afterward. A Pine representative recut leaves the physical crystal unchanged;
this proposed sequence/shape reorientation deliberately tests a different model.
Exact crystallographic duplicates must collapse, but a cyclic sequence permutation
is not a duplicate just because its unlabeled scaffold is similar.

Use three independent immutable siblings from the same source, each with its own
sequence preparation, local placement adjustment, bending/relaxation and matched
refinement. Do not inherit the first candidate's optimized bend. An unrestricted
MR search on three merely pre-rotated input files can recover the same placement
three times. **Do not rerun MR in these siblings.** Retain the placed hypotheses
through bounded local adjustment and matched refinement, then classify converged
duplicates. Resolve independent ASU copies/NCS relationships before deciding
whether to rotate the whole assembly or individual motifs; do not silently turn
three tests into an unbounded 3^N search.

The data frame stays fixed, but model-derived maps must be recomputed per sibling
under matched coefficient/phase/scaling rules. A map phased by the first model is
not independent truth for all three. Freeze resolution/anisotropic selection,
reflection identities, Free-R membership, chemistry, occupancies/ADP policy and
compute budgets before comparison. Validate existing Free-R flags once; if absent,
create one shared audited assignment before branching. Use working-set evidence
for optimization, then one small predeclared Free-R comparison; avoid repeated
Rfree-guided parameter tuning. A tiny delta is not an automatic winner, especially
with a small/correlated test set. Calibrate uncertainty/repeatability on controls.

Campaign desk should show three sibling solutions in a common crystal frame,
arm/sequence labels, their actual per-branch bend, contacts/clashes, Rwork/Rfree,
reflection/test counts, common resolution/mask, local map evidence and all failure
states. Report **favored**, **indistinguishable**, **same final placement** or
**failed/incomparable**. A failed run is not evidence that its orientation is false.
Retain all alternatives for human selection; strong support can justify a ranked
recommendation, not an unconditional correctness claim. Export the matched table
and provenance for a paper, including all tested alternatives.

Pipeline order: existing shared native-policy guard first; S04/S05 geometry and
S06 density/matched-refinement qualification; then this bounded campaign branch
using existing campaign/checkpoint/sequence owners and S07/S08 review. An isolated
comparison can precede broad automatic connection inference but must not claim
S08 completion. No AI/agent runtime dependency is needed. Read-only inventory of
three user-supplied MegaAsym datasets is complete; local anchored hashes and
unresolved model mapping stay in ignored workspace evidence. Two top-level
AlphaFold-labelled models are present. Simon confirmed the available three
examples suffice: the absent third local AlphaFold model is optional follow-up,
not a prerequisite. Bind the actual selected examples and their sequence/motif
mapping before execution. No solve is launched by this planning update. User-authorized future copies
must preserve originals and checksums. Use 7U3O as a blinded known-answer control,
including degraded-resolution and true symmetry-equivalent controls, before the
unresolved data; deposited answers must not guide blind fitting.

### Physical nick as a register control (2 December clarification; planned)

This extends the existing W93 three-orientation feature, not a separate arm-swap
workflow. Simon requests a test of whether the **physical nick** distinguishes
nearly threefold cyclic registers. Rotate the whole chemically defined molecule:
all real strands, sequences, nick locations, terminal phosphates and chemical
identities travel with their atoms. Do not relabel atoms, reassign sequences,
move a nick by recutting, or independently exchange helical parts to create these
three starts. NAPrep remains upstream of the placed-model comparison.

Use one proper rigid rotation about the registered motif axis, together with an
explicit position/origin adjustment **within the measured unit cell**, for each
cyclic start. Keep the observed data and crystal setting fixed. Record rotation,
pivot, translation and source-to-candidate identities; reconstruct a chemically
whole motif first if its ASU representation is split. Resolve the transformed
model's crystal-image contacts in that fixed cell rather than blindly attaching
old image operators to new contacts. This does not invent a covalent bond across
a physical nick.

Create the baseline and two other cyclic starts as three immutable siblings of
the same post-first-refinement parent. Use identical observations, native
settings/restraints and original Free-R membership, with matched opportunities
for placement adjustment, bending and local relaxation. Assess nick-local density
and sugar-phosphate geometry, sticky-end and crossover contacts, packing, complete
geometry and global fit. Permit indistinguishable outcomes; a visually similar
outline or the lowest Rfree alone cannot promote a candidate without supported
chemical and map interpretation. Retain all attempted solutions and failures.

**9ZYW is the nominated upstream-qualified control**, pending binding of the
exact NAPrep source/search evidence before this test. Rowan reports that an
earlier one-body rigid refinement gave the wrong register the lowest Rfree.
In separate-parts trials, two outlines had plausible joins but labelled sugar
RMSDs of 28–29 Å; systematic reassignment gave 112 sugars at 2.10/2.66 Å, while
the highest fixed-coordinate work CC still preferred an incorrect assignment.
These are owner-reported starting-pose/assignment controls. Neither independently
swapped parts nor that earlier rigid fit demonstrates the required **whole-model,
three-orientation matched refinement**. Treat them as controls for false confidence,
not completed acceptance or a blind outcome. Bind their source receipts and
reference-use policy before reusing the reported figures.

**Crystal-frame controls (Rowan, 2 December; saved upstream evidence).** Keep
W93/B08 linked to the [W381 image plan](topostitch.md#independent-leg-assembly-handoff-planned).
A global 0.271 c shift in P6₅ preserves calculated amplitudes to numerical precision;
it cannot by itself identify a physical nick. In 8–8–9 RJS_04-05, the saved
space-group/lattice/polar-origin comparison remains at 39.98 Å labelled RMSD.
The separate proper transformation `(y, x, −z)`, with one common c adjustment,
gives 3.14 Å over 126 C1′ sites. A **true setting change** must re-express hkl and
Free-R assignments together; rotating only the coordinates against fixed hkl is
a **different placement hypothesis**. Preserve strand/nick labels in either case.
The shell-normalised work-CC near-tie (0.365/0.364) leaves that choice unresolved.

The separate 8–8–9 RJS_04-06 collection gives the frozen search model TFZ 14.7,
held-out shell-normalised CC 0.567 versus 0.018 after displacement, and positive
tracks in all three single-helix omit maps. That supports an overall placement,
not a unique nick or screw hand: its P6₁ alternative is within one LLG unit.
For both 8–9–9 collections, 004 has mean I/σ 4.05 and 5.11 despite extinction in
P6₅, but only one and two unmerged observations support those measurements.
Reinspect the spots before changing the group. **Space-group support, geometric
recovery, loop closure and nick/register assignment are separate decisions.**
These controls do not complete the three-sibling refinement benchmark.

**Search prior, not an assignment:** Simon reports similar overall packing for
sequence-symmetric P6₃ and asymmetric P6₁/P6₅ triangles, with both screw hands
observed in the lab. A symmetric neighbour can seed MR; when a junction bends,
a short duplex may be more useful than a complete motif. Preserve strand/nick
identities and require data-supported symmetry plus a common-image contact test
after search. This neither makes the arms equivalent nor establishes connectivity.
The source is the same checkout's `packing-context.html`, pinned in B08.

Local source: `ScienceCheckouts:Rowan/2026-12-02_899-search-model/own-diffraction.html`
and its linked archives; B08 pins the source bytes. Willow checked all 32 payload
hashes in `additional-collections.zip`, without repeating a native calculation.

No execution, CLI activation or ordinary-refinement change is authorized by this
queue entry. It remains behind the geometric/native and matched-refinement gates
above. The maintained machine queue is benchmark B08 in the TopoStitch roadmap;
keep its status planned until the exact three-sibling experiment is qualified.

The existing B08 physical-nick/register queue now also has the
[W393 saved refined-contact diagnostic](topostitch-periodic.md#w393--read-declared-sticky-contacts-on-three-refined-registers).
It reuses historical two-base end declarations, ranks the three saved placements
differently from Rfree, and leaves two sticky edges open even in the smallest
aggregate-distance result. This does not select a register or establish nick
causality. Authoritative overhang/interior-pair roles and local-map review remain
prerequisites; no new MR or refinement run was made.

## NASolve publication demonstrations

**Requested by Simon, 2026-11-16; downstream planning, not completed results.**
The final NASolve demonstration should combine the following cases. This is the
shared publication shortlist; subsystem ledgers retain implementation and exact
validation authority. Audit this list when selecting final datasets and again
before preparing figures, so planned capabilities do not become reported results.

| ID | Demonstration | Scientific question and required comparison | Current planning state |
| --- | --- | --- | --- |
| PUB01 | **A2T7 rotation** | Can the post-MR/first-refinement three-orientation comparison distinguish the correct sequence/shape placement? Retain all 0/120/240-degree hypotheses, independent bending/refinement, matched observations/Free-R and explicit favored/indistinguishable/failed results. Follow the orientation protocol above; no re-MR of rotated siblings. | Planned. Bind the exact A2T7 dataset, sequence, model, axis and motif correspondence before execution; do not equate this label with another deposited or MegaAsym example by guesswork. |
| PUB02 | **ASU recuts combined with bending** | Demonstrate how Pine/TopoStitch chooses a useful representation across the periodic crystal and repairs physical misalignment. Prove the pure recut's coordinate/scattering equivalence separately, then assess bending against density, contacts, geometry and matched refinement. Show the original, proposed and completed states with immutable lineage in Campaign desk. | Development example: the [3T18 workflow and same-target geometry audit](topostitch-periodic.md#w528--recover-named-phosphate-frames-and-audit-the-written-endpoint), with an illustrated MR-to-recovery methods figure, and [W529 installed preparation](topostitch-periodic.md#w529--install-explicit-paired-template-preparation-and-cold-inspection). Retain as exemplary method figures; paired-base packing, ordinary diffraction and final publication qualification remain open under the [TopoStitch/Pine milestones](topostitch-roadmap.md). A representation change alone is not physical improvement. |
| PUB03 | **Standard test data, including DOHU** | Establish the ordinary end-to-end baseline across the existing test panel, with reproducible inputs, stage/checkpoint outcomes and final crystallographic evidence. | Existing test evidence must be reconciled into a frozen final panel; DOHU is explicitly requested and the other members remain to be selected. |
| PUB04 | **Metal data** | Demonstrate metal-aware chemistry/coordination and the supporting crystallographic evidence alongside the ordinary workflow. Keep component geometry, metal-site/occupancy hypotheses and evidence for the actual metal distinct. | Hazel supplied the seven-case shortlist below on 2026-11-16. These are known-positive examples with separate readiness gates; no current case is claimed as a publication-ready blind automated solve. |
| PUB05 | **Maximally fragmented ASU refinement** | Compare a readable ASU, predeclared 2-or-3-nucleotide blocks and one whole nucleotide per distinct symmetry/lattice image. Prove the same periodic structure before matched refinement; compare common-frame geometry, maps and R statistics. Distinguish preserved computational-frame operation from direct all-seam native refinement. | Planned, not run; requested 2026-11-25. B11 follows scoped P03 mixed-image output, P04 complete chemistry and P05 restart gates, with P06 comparative audit. Later [Hg-image and LNA extensions](topostitch.md#chemistry-extensions-hg-and-lna-planned) test Alder/Cedar chemistry. Metal recovery is deferred until Alder supports a nonzero-f″ case and qualified B/occupancy/f″ recovery/identifiability; query Hazel then. Fixed-zero-f″ FT_Hg is not selected; LNA readiness pending. [Protocol and figure plan](topostitch.md#maximally-fragmented-asu-refinement-stress-test-planned); no invented nicks, independent fragment TLS groups or displacement-recovery claim. |

### Metal-case shortlist

Hazel checked the local `examples/TestSets/Metals/` inventory and current metal
ledgers on 2026-11-16. These are logical dataset identifiers; bind the exact
observations, sequences, models and checksummed dataset anchors when freezing
the final demonstration. **F means 2-thio-dT (component DF), not fluorine.**

| Dataset ID | Demonstration role | Existing evidence and remaining gate |
| --- | --- | --- |
| **FT_Hg** | Single-Hg F:T coordination baseline and geometry/occupancy/anomalous-response comparison. | Fresh MR-to-refinement/f″ rehearsal exists. DF effective bond-order/chemistry discrepancies and the geometry/R trade-off remain; qualify source chemistry and rerun matched controls. |
| **FF_AuAg** | Mixed Au/Ag identity, alternative site counts/occupancies and ambiguous extra-site adjudication. | Fresh rehearsal exists. Four AutoSol sites do not establish four metals or their identities; compare fewer-site/alternate-occupancy recipes with matched maps/f″ and qualified DF chemistry. |
| **7CCA_Ag4** | Unresolved four-Ag cluster versus a single density proxy; explicit cluster topology and aggregate response. | Proxy/four-site diagnostic branches and map inspection exist, but no accepted cluster solve. Poor Rfree/mixed-sign f″ and a reference-versus-data wavelength/cell mismatch remain to resolve. |
| **7CCA_Ag6** | Nonplanar six-Ag cluster and aggregate counting when individual atoms are unresolved. | Reference inventory/geometry is inspected; no qualified end-to-end metal solve. Expected wavelength-dependent response is calculated, not a recovered fitted f″ result. |
| **FF_3Ag** | Three-metal F:F pair versus fewer-site or alternative geometry hypotheses. | Reflections and three-Ag reference are inventoried; qualified source chemistry and a matched fresh end-to-end demonstration remain pending. |
| **iCiU_Ag** | Covalent iodine anchors alongside free Ag, preserving background anomalous scatterers. | Two-I/one-Ag reference is inventoried; the full qualified pipeline remains pending. Preserve iodine in the model/scattering context when assessing the Ag site. |
| **PP_Hg** | Two-Hg PDU:PDU slip geometry, competing donor assignments and explicit ambiguous outcomes. | Metal-free PDU refinement/inspection exists. Component preparation advanced in Cedar C333; C334 retains terminal-angle REVIEW. No qualified two-Hg slip geometry or Hg occupancy/f″ result is established. |

The metal methods/evidence owners are Alder's
[metal screen](https://github.com/vecchioni-lab/NASolve/blob/9a1b2ceb9cceb667fcc6c7daf09914aa3782a53c/docs/metal-screen.md)
and [anomalous doctor](https://github.com/vecchioni-lab/NASolve/blob/9a1b2ceb9cceb667fcc6c7daf09914aa3782a53c/docs/metal-anomalous-doctor.md)
at the inspected `9a1b2ce` snapshot. The newer PDU component evidence is Cedar
[C333](https://github.com/vecchioni-lab/NASolve/commit/340bda128612836c2c8558f76ff62913fd4b2e60)
and [C334](https://github.com/vecchioni-lab/NASolve/commit/a79a5db0012eb53941bf1dc1d1101af9d305cce1),
which supersede the older component-preparation status without establishing Hg
inference. These cross-branch receipts are not a tested combined build.

Suggested figure progression is single metal → mixed identity/ambiguous sites →
covalent-heavy-atom control → unresolved clusters; FF_3Ag and PP_Hg add count and
geometry challenges. Final membership should follow qualified outcomes and
retain informative failures/ambiguity. Use held-out solved coordinates for
comparison rather than solution seeds. Qualify component chemistry first;
retain the metal contracts' B/occupancy/f″ calibration, actual wavelength,
original FreeR_flag, phase/stage provenance and competing recipes. Cluster
aggregate response is not automatically an integer atom count. These positive
examples need matched no-metal/incorrect-recipe controls before supporting
specificity or a reliable no-metal decision.

For each selected case, retain the dataset/model/sequence binding, software and
native-tool versions, numbered runs and checkpoints, the tested alternatives,
Rwork/Rfree with resolution and reflection/test counts, and the relevant local
map/geometry evidence and human interpretation. Use the same audited Free-R
assignment for matched alternatives; no repeated Rfree-guided tuning. Record
negative/ambiguous outcomes as well as improvements. Local numerical recovery
controls such as W98 are development evidence, not substitutes for these final
scientific demonstrations. This note starts no jobs and publishes no datasets.

## Three scientific state layers

For sequence and chemistry, NASolve should reason in three layers.

### 1. Search-model state

This is what the actual MR model contains. It is the lowest-authority starting state and must be recorded exactly. It may have a different sequence from the intended construct and may lack chemistry that PostMR is expected to install.

The search model is not silently edited before Phaser merely to resemble the target construct. Differences are recorded and reconciled after MR unless a reviewed MR-model-generation policy says otherwise.

### 2. Frame/reference state

A frame or model-family recipe may provide a reference sequence and other expected scaffold properties. This describes the baseline construct family, not necessarily the literal sequence of every search-model PDB.

For a shared family, the campaign may optionally provide a campaign-level reference sequence. A dataset may override it. Neither is mandatory for campaigns whose datasets use unrelated models.

Reference-sequence information is strongly recommended where available because it enables model validation, explicit mutation planning, and later deposition checks.

### 3. Dataset target state

This is the authoritative intended construct for one dataset. It may be assembled from:

- a dataset sequence;
- an inherited campaign/reference sequence;
- explicit site mutations;
- modified-residue identities;
- terminal chemistry such as 5-prime phosphate;
- backbone chemistry declarations; and
- other reviewed site-specific chemistry.

Ordinary sequence and explicit site chemistry are one authority layer. When both address the same site, the explicit site declaration wins because it contains more chemical information.

NASolve should compile these inputs into one effective target before PostMR and then execute only the delta between the actual MR model and that effective target. It should not blindly mutate through several intermediate sequence layers.

Every overridden value remains visible in provenance, for example:

```text
MR model: DA
frame/reference: DA
dataset sequence: DG
explicit site chemistry: 1AP
effective PostMR target: 1AP
```

## Simple human-facing sequence input

The common case should require almost no path configuration.

A dataset directory may contain a conventionally named sequence file, discovered automatically. A campaign may also declare a shared/reference sequence for a family of datasets. Dataset sequence input overrides the inherited campaign/reference sequence.

The exact filename and syntax remain to be finalized, but users should not normally need to point each campaign entry at a text file. Large campaigns can be organized by ordinary external scripting rather than turning NASolve into a file-management system.

Chain-labelled sequence is preferred in the durable schema. Existing unlabeled frame resources such as `MR_frames/5W6W/seq_base.txt` may remain provenance inputs, but a reviewed preset should resolve them to explicit chain identities before execution.

## Sequence comparison policy

Before Phaser, NASolve compares a selected search model against a complete
explicit residue target when one is available and records:

- chain inventory and residue IDs;
- literal residue identities;
- missing or unexpected sites;
- exact identity mismatches and the winning target source layer; and
- whether a mismatch is expected to be corrected after MR.

This comparison is now implemented for complete explicit targets and frozen as
run-local provenance. It deliberately does not infer a complete target from a
filename, an unlabeled frame sequence, family membership, or a related model.
A residue-identity mismatch is not automatically a bad MR model. A model may be
a valid scaffold with the wrong construct sequence. Missing/extra sites remain
a stronger correspondence error and are not silently aligned or renumbered.

`expected_postmr_correction` is descriptive target intent, not proof that the
mutation route is supported. PostMR continues to validate and apply the
authoritative target only after MR succeeds.

## Construct registration and ASU representation

Literal `CHAIN:RESID` correspondence is not sufficient for real crystallographic
models. Equivalent constructs may use different chain labels, numbering,
chain splits, ASU cuts, symmetry mates or copy counts. NASolve should therefore
reason in **logical construct coordinates** and register each coordinate
realization onto that construct.

The detailed design lives in
[construct registration and the Registration Net](construct-registration.md).

The planned flow deliberately avoids expensive coordinate surgery before it is
needed:

```text
logical construct manifest
        -> AutoMR Registration Scout (cheap, non-mutating)
        -> ordinary MR when the candidate is plausible
        -> authoritative ASU Registration on the MR solution
        -> PostMR logical-site chemistry
```

A successful MR solution is often the most useful coordinate registry. NASolve
should therefore try preserved plausible candidates before investing heavily in
recutting/mutating them.

If MR fails, or a reviewed representation problem is already known, MR
Doctor/AutoMR may create a bounded **Registration/Recut Rescue** candidate:
split/join/relabel chains, materialize an equivalent crystallographic cut,
adjust a reviewed sticky-end/boundary representation, or apply explicitly
reviewed boundary chemistry. The source model remains immutable and every
transform receives its own manifest/checksum.

A normal W run should take the fast path: identity-like registration, complete
single copy, no user interaction.

Guided mode becomes appropriate when registration itself is crystallographically
interesting: alternative cuts, unexpected multiplicity, partial copies, or
non-equivalent mappings. These decisions are frozen as provenance and rendered
through a simple interactive **Registration Net**, with Coot remaining the
coordinate editor.

For explicitly declared periodic self-assembling frameworks, a separate
**Topo Net** extension of Registration Net is planned. Topo Net reasons over a
periodic molecular graph and lets the user preview symmetry-aware ASU reslicing,
chain split/join/relabel/renumber operations, representation seams ("false
nicks"), true chemical nicks, and newly exposed sticky ends before any
coordinates are changed. Framework mode is opt-in user/campaign intent, never a
guess from coordinates.

A representation seam is not a chemical nick: the coordinate serialization may
break the chain at the ASU boundary while logical phosphodiester continuity
persists through a symmetry operation. Continuation-phosphate intent must remain
internal-backbone chemistry and must not be mistaken for an ordinary free
5-prime terminus merely because a new coordinate chain starts there.

Materialization remains downstream of the preview: exact symmetry transforms
and chain operations are recorded in an immutable manifest, Coot performs the
coordinate surgery/local repair, and Phenix audits the resulting geometry.
Automatic symmetry-spanning bond restraints and automated single-residue Coot
RSR repair are deliberately deferred until dedicated live experiments establish
safe repeatable behavior.

### Topology-informed automation

The working umbrella for this future layer is **topology-informed automation**.
Topology may inform candidate generation, junction/net hypotheses, recutting,
repair choices, refinement diagnostics and branch comparison, but it does not
override chemistry, diffraction evidence, fail-closed registration policy or
expert review. This label is intentionally weaker than "topology-authoritative"
automation.

For the first Topo Net generation, model the problem explicitly as **3-D DNA
lattice tessellation under crystallographic symmetry**, rather than trying to
solve generic crystallographic topology. Keep four layers distinct:

```text
full input strands / synthesis intent
        -> tile hypothesis
        -> observed periodic crystal graph
        -> ASU serialization
```

The tile hypothesis is normally declared but may be reconstructed from full
strand lists and the solved periodic graph. It may also become `EMERGENT` when
the observed structure cannot be represented faithfully by the declared tile,
or `UNRESOLVED` when several non-equivalent finite decompositions remain. ASU
multiplicity must not redefine the tile: for example, a P4_132 ASU containing
two copies of a triangular tile should report two realized copies while
retaining the triangle as the tile hypothesis.

Full synthesized strand lists are higher-authority design evidence than ASU
chain fragments, but they are still experimental intent rather than a command
to nature. The periodic structure may omit a declared strand, use unexpected
copy numbers/stoichiometry, or realize a more abstract assembly. Those
disagreements must remain visible rather than being repaired by inference.

Tile sequence/design sheets should therefore preserve **intended per-strand
stoichiometry** explicitly. They should also support repeat-bearing/root
strands with an optional declared internal repeat order and repeated-domain
ranges. Intended strand copies per tile and internal repeat order are separate
dimensions and neither is an observed-crystal invariant.

The net finder should be repeat-aware. When a root/center strand with repeated
domains is declared, preserve that annotation directly. When it is not
declared, candidate repeats may be detected only as descriptive hypotheses and
must not force a mapping from low-complexity sequence alone. The periodic graph
should record residue/domain coverage, observed repeat phases when
distinguishable, and the number of crystallographic symmetry/unit-cell steps
needed for the repeat phase to return to itself.

This supports long-period/frustrated cases in which local lattice symmetry and
the designed repeat order do not coincide. A known lab-style fivefold
repeat-bearing object in a fourfold/screw lattice closed its repeat phase only
after twenty unit-cell steps; the correct description is a long topological
closure, not a stoichiometry error. Likewise, an intended incomplete triangle
may crystallize as a cuboctahedral emergent assembly whose root-strand use no
longer obeys the declared tile copy model. Partial use of one strand must also
be representable at residue/repeat-domain level rather than only as
present/absent.

Junctions should become explicit tile/topology records rather than being
reconstructed from incidental ASU chain adjacency. Their primitive identity is
a local directed-backbone passage/connection, not a fixed arm count; four-,
six- or eight-arm neighborhoods are derived context. A declared junction may
retain its strand/residue membership, routing, true nicks/termini, sticky ends,
optional coaxial pairing/stacking expectations and root/repeat roles even when
crystallographic symmetry slices that junction across ASU fragments. Undeclared
junctions may be proposed from the periodic graph only as provenance-rich
candidates until uniquely supported or user-confirmed; false/packing candidates
must remain rejectable.

Topo Net should also remain open as a persistent checkpoint workbench. Surgery,
optional Coot repair and a bounded Refine action should each create immutable
children and return their results to the same GUI rather than forcing the user
through repeated terminal/Coot setup cycles. The first refine action should
reuse a short ordinary audited AutoRefine path; local-selection refinement is a
later validation problem.

This reveals a broader GUI seam rather than a Topo-only one. NASolve already
has an immutable checkpoint graph; a generic **model-tree / checkpoint-tree
view** should render that lineage for ordinary work as well. It should show MR,
PostMR, AutoSol, refinement chains, Doctor siblings, manual imports, topology
surgery and later re-MR-from-refined-model branches in one traversable graph.
Important models can be pinned as comparison panels, long runs of repetitive
refines can collapse, and any eligible historical node can become an explicit
new branch source without deleting descendants. Topo Net should embed this same
graph component rather than inventing its own history model.

The full GUI shell is specified in [the GUI design contract](gui.md): one main
window with Navigator / Workspace / Inspector / Activity drawer, optional
Campaign -> Design -> Dataset -> Run scientific hierarchy, semantic
color+shape status tokens, root/recent-workspace selection, current-versus-viewed
separation, and a capability-driven action/Inspector/view registry. Existing CLI
operations should become GUI actions through backend descriptors so future
NASolve features normally register into the shell instead of forcing layout
redesign.

The GUI should keep diagnostics compact by default: current checkpoint,
Rwork/Rfree, refinement state and a local-warning indicator. Selecting a
residue, seam or junction should populate focused Phenix bond/angle outliers,
phosphate connectivity/clashes, base-plane and sugar/backbone geometry,
reviewed pairing/stacking deviations, mutation/registration state and later
reviewed residue-density metrics. Diagnostic selections should round-trip to
the same atoms in Coot.

A future bounded **Topo Surgeon/Doctor** should sit between Topo Net preview and
expert manual repair. It may try a small immutable budget of reviewed local
materialization/mutation/Coot-repair variants, compare local Phenix geometry,
phosphate/clash behavior, base planes, stacking/pair restraints and unintended
coordinate motion, and retain every attempt. If no candidate passes hard
chemical gates, the expected fallback is to open the exact seam in Coot for an
expert user, then import the manually repaired PDB as a provenance-rich
checkpoint.

## Mirroring

`mirror = true` remains the simple human-facing D/L chirality switch.

Mirroring is orthogonal to sequence and chemistry. It changes the chirality of the selected search scaffold before Phaser; it does not itself change the intended sequence, modified-residue identity, terminal chemistry, or dataset target.

Configuration precedence remains dataset-specific: a dataset may override a campaign or preset mirror default in either direction.

## Model-provider hierarchy

Campaigns must not assume one catalogue model for all datasets. A dataset may obtain its MR candidate from a reviewed model provider. The first provider seam is now implemented: standard-frame runs can use the ordinary reviewed catalogue selection or one explicit forced PDB from the dataset/frame catalogue while retaining the same frame policy.

Provider classes include:

- fixed reviewed catalogue model (implemented);
- explicit dataset/frame-catalogue model override (implemented);
- bounded catalogue/model library;
- campaign-shared model;
- externally generated/imported model with explicit provider provenance;
- model generated or transformed from a reviewed crystallographic template; and
- model promoted from a solved sibling dataset by Campaign Doctor.

NASolve does **not** invoke AlphaFold. Design/model-generation workflows belong
upstream in NAPrep or another provider tool. NASolve consumes the resulting
candidate coordinates plus their provenance.

Every provider must record the source model, any supplied sequence, provider
version or identity, transformation, checksums, and the exact model submitted
to Phaser. Missing independent sequence evidence must remain explicit.

Different datasets in one campaign may use different providers.

### Planned coordinate mmCIF and trusted-model input

The requested MR input contract is **PDB or coordinate mmCIF**, including
externally generated AlphaFold models. This is a planned extension; the current
prepared-nonstandard campaign path still requires a PDB and an explicit complete
chain-labelled target. A coordinate mmCIF is a model input, distinct from a
chemical-component dictionary CIF or a diffraction/processing CIF.

Add an explicit **trust the supplied model without a sequence file** mode.
The option's CLI/config spelling is not yet fixed. In that mode, preserve and
record the supplied coordinate model's residue identities, chain identifiers,
numbering and atom inventory as the user's accepted starting model. If downstream
preparation derives a target inventory from those coordinates, label it
coordinate-derived. Neither the opt-in nor comparison with that same inventory
establishes independent sequence verification, complete construct coverage,
absolute chirality or experimentally validated chemistry. No separate sequence
file should be invented or required merely to enter MR in this mode.

Freeze the original bytes and format, trust-mode intent, available sequence
evidence, and exact submitted MR model. If an external stage needs a PDB
derivative, preserve a reversible identity mapping and checksum-bound conversion
provenance; do not truncate long chain/component identifiers or silently lose
atoms. If lossless representation is unavailable, report that specific stage
limitation. Keep the ordinary model, diffraction and Free-R checks, and apply
only explicitly supported post-MR chemistry. Trusting a search model does not
authorize guessed sequence repairs or make it an approved final structure.

## Geometry-rich campaigns

A future campaign may contain related assemblies whose differences are geometric rather than merely sequence-based. One planned example is a family of triangular DNA constructs with different shapes, space groups, and small geometric adjustments.

For such campaigns NASolve should support:

```text
sequence / construct specification
        -> model provider
        -> dataset-specific search model
        -> AutoMR
        -> PostMR target chemistry
```

The campaign may share design logic while each dataset has its own model, expected symmetry, and MR state. The campaign schema must therefore avoid encoding "one frame model plus mutations" as a universal assumption.

### Pine: executable geometry-diverse campaign slice

Pine now implements the deliberately conservative prepared-model slice for a
curated campaign in which each dataset already contains its own PDB search model
and associated sequence definition.

Implemented backend behavior:

- new plans use schema 2 while existing schema-1 W plans remain executable;
- one explicit or uniquely discovered nonstandard PDB provider may be frozen per
  dataset;
- exact provider-model bytes/checksum/provider provenance are frozen;
- both the original sequence-source bytes/checksum and parsed chain-labelled
  effective sequence target are frozen;
- nonstandard requests reconstruct AutoMR input only from campaign resources,
  without source-folder or catalogue rediscovery;
- standard W and nonstandard members may coexist under one sequential
  coordinator;
- nonstandard members do not inherit W frame/pair, W sequence-thread overlays or
  W recipe D:1 phosphate intent;
- fixture-backed execution reaches the existing
  AutoMR -> PostMR -> conditional AutoSol -> AutoRefine spine, including
  relocation; and
- one blocked/inspection dataset continues not to stop unrelated members.

The first slice still requires the prepared model to have an unambiguous
correspondence to its supplied sequence. Registration ambiguity, chain
splits/recuts, unexpected multiplicity or other nontrivial representation
problems stop that dataset for inspection rather than being guessed.

This milestone explicitly does **not** infer a shared geometry family from
campaign membership, rank models across datasets, transfer solved coordinates
between siblings, score topology/geometry similarity or authorize Campaign
Doctor rescue. Geometry-aware family reasoning and cross-dataset reuse remain
later reviewed layers.

The next Pine-specific live gate is a small real campaign of roughly 3-5
geometry-diverse datasets with curated per-dataset PDB + sequence inputs using
the user's actual Phenix/Coot installations.

The real W orchestration smoke test and campaign-owned explicit Refine Doctor
continuation have passed. A later schema-2 full-auto campaign also returned four
numerical SOLVED outcomes, including a recipe-authorized provisional Doctor
selection. These are distinct returned validations, preserved in the
[full-auto checkpoint](full-auto-patch-handoff.md); they do not close the real
prepared-nonstandard/geometry-diverse gate. The complete earlier roadmap wording
is [archived](history/campaign-model-roadmap-2026-10-10-pre-reconciliation.md.txt).

### CLI-first implementation runway and GUI fork point

Do not begin GUI implementation by compensating for missing campaign backend
semantics. The next campaign work should remain CLI-first until one real
geometry-diverse campaign can execute end-to-end from frozen per-dataset inputs.

The recommended sequence is:

1. **Completed:** Oak/PR #22 was merged to `main` with merge commit
   `fec66ebeddbd525684824576b705460324ec0a14`. Scout v2 remains
   backend-only/non-runtime. Pine then merged the new mainline history without
   changing its campaign tree, preserving a clean campaign branch above the
   merged registration baseline.
2. **Implemented on Pine:** backward-compatible schema-2 campaign plans admit
   one explicit or uniquely discovered nonstandard dataset PDB and freeze exact
   model/raw-sequence/parsed-target provenance while schema-1 W remains
   executable.
3. **Implemented on Pine:** frozen campaign preflight materialization now
   reconstructs standard W or nonstandard `ResolvedAutoMRInput` only from
   checksum-bound campaign resources, with no catalogue/source rediscovery.
4. **Implemented as the current guardrail:** the heterogeneous slice requires
   one prepared model with simple/unambiguous correspondence to its own target;
   nontrivial registration, recutting, multiplicity or topology remain local
   inspection stops. Scout v2 is still not runtime authority.
5. **Implemented in fixture-backed regression:** standard-W, nonstandard and
   mixed campaigns exercise relocation plus existing campaign failure/isolation
   semantics. The easier four-member real W campaign completed its unattended
   refinement path, and the later full-auto campaign completed separately.
6. **Campaign-owned Refine Doctor explicit path is now regression + live
   validated; bounded full-auto recipe policy is also implemented and live
   checked.** The explicit
   `AUTOREFINE_REVIEW -> refine-doctor` continuation now has its own immutable
   job/receipt/dependency provenance. Guarded execution preserves non-selection;
   schema-2 full auto may authorize bounded Doctor escalation and provisional
   selection under its frozen policy. A general configurable stage graph remains
   separate future work; see [the full-auto contract](campaign-full-auto.md).
7. **Next Pine-specific live gate: run a real 3-5 dataset geometry-diverse CLI
   campaign** through AutoMR -> PostMR -> conditional AutoSol -> AutoRefine.
   Inspect exact run ownership/checkpoints and at least one blocked/review case.
   This completes the first **basic heterogeneous campaign** milestone.
8. **Add minimal explicit Design identity/grouping.** Let a campaign manifest
   bind datasets to a stable `design_id` and optional shared design metadata;
   do not infer shared design from filenames, sequence similarity or campaign
   co-membership. This creates the backend object the future GUI Design level
   will display and gives later donor policy a reviewed relationship primitive.

**GUI branch point:** after steps 1-8 are green, the campaign is sufficiently
functional and semantically stable to begin the generic GUI shell without
making the GUI invent missing campaign concepts. GUI work may then proceed in
parallel with later Campaign Doctor backend work.

### Campaign Doctor-ready backend runway

Before broad automatic Campaign Doctor rescue, preserve these additional backend
milestones as a CLI/read-only progression:

9. **Campaign-wide donor/recipient candidate view.** Enumerate verified solved
   checkpoint candidates and compare each against explicitly related unsolved
   recipients using the already implemented descriptor/comparison primitives.
   Emit structured facts only—no rank, score or rescue authorization.
10. **Reviewed donor eligibility policy.** Define a conservative project/preset
   policy over explicit Design/family relationship, checkpoint status/review,
   target/site coverage, residue identity or explicitly supported
   transformation, mirror/chirality constraints, chemistry and rescue budget.
   Eligibility must be explainable as categorical gates rather than a hidden
   similarity score.
11. **Attempt-local derived-provider provenance.** A rescue candidate must be
    frozen beneath a new recipient attempt with donor dataset/checkpoint/model
    checksum, compatibility evidence, transformations and policy identity.
    Never rewrite the campaign plan, recipient observations/Free-R flags or the
    failed original attempt.
12. **First explicit-donor rescue CLI.** Require the user to name one eligible
    donor checkpoint and one recipient. Start with direct donor-model MR only
    under the strictest policy; do not rank several donors or mutate/ensemble
    them yet. Continue successful MR through the ordinary recipient PostMR /
    AutoSol / AutoRefine gates.
13. **Bounded Campaign Doctor mode.** Only after explicit-donor rescue is
    validated, allow the Doctor to enumerate a small policy-eligible donor set
    under a declared attempt budget. Preserve every rescue candidate/attempt and
    stop for inspection when alternatives imply materially different
    interpretations.
14. **Later expansions:** donor-to-recipient mutation, model libraries,
    ensembles, geometry/topology-aware provider transforms and cross-design
    rescue remain separate reviewed increments.

This sequence intentionally makes "Campaign Doctor" an orchestration layer over
validated campaign/provider/checkpoint primitives rather than a monolithic model
ranking system.

## Campaign Doctor: cross-dataset model rescue

Campaign Doctor policy and rescue execution remain future work above the
existing stage-specific Doctors. Its first two read-only prerequisites are now
implemented: verified checkpoint-candidate descriptors and descriptive
donor-checkpoint versus recipient-run comparisons. The future execution layer
will use those facts under a separate reviewed eligibility policy to generate
bounded rescue candidates for related unsolved datasets.

Potential reviewed operations include:

- use a solved sibling structure directly as an MR model when construct compatibility permits;
- mutate a solved sibling toward the failed dataset's effective target before using it as a search model;
- use several solved siblings as a bounded MR library;
- build an ensemble from structurally related solved siblings;
- prefer a solved model with matching geometry, space group family, or construct class;
- feed a solved model back into a model-provider pipeline for a nearby design; and
- retry MR under a preset-declared budget.

This must be provenance-rich and bounded. Campaign Doctor must record which solved dataset supplied the parent model, what sequence/geometry transformations were applied, how many rescue candidates were tried, and why each candidate was eligible.

It must never silently treat one dataset's solution as ground truth for another.

A donor solution supplies a search candidate, not recipient evidence. A rescue
must record the exact donor dataset/checkpoint and model checksum, the recipient
identity, compatibility checks, transformations and search budget. The recipient
retains its own authoritative observations, Free-R flags, effective construct
target and scientific gates; donor occupancy, metal assignment or approval must
not be inherited as experimentally established facts about the recipient.

A solved related model may therefore prime a fresh MR attempt for a failed
dataset, but must not rewrite that failed branch or replace the recipient's
intended construct. Numerical success alone is not universal donor eligibility;
the applicable project rule determines which source checkpoints may be used.

The first donor-side prerequisite is now implemented as a **read-only checkpoint
candidate descriptor**. Given a checkpoint (or the current checkpoint), NASolve
can report its exact lineage, status/usability, verified model bytes, literal
polymer inventory, source-observation provenance, frozen run chemistry and
complete target comparison when available. It rechecks the checkpoint model
itself against the frozen target; it does not inherit target identity merely
from its parent. The descriptor does not choose a donor, compare against a
recipient dataset, authorize reuse or launch MR.

The second prerequisite is now implemented as a **read-only donor/recipient
comparison**. NASolve re-verifies the Fern checkpoint candidate, loads the
recipient run's own frozen target/provenance, and compares the donor model's
literal site/residue inventory directly against that recipient target. Source
mode/frame/target-reference/mirror facts are preserved as context rather than
converted into donor-family or chirality claims. Recipient symmetry/copy number
remains recipient evidence only. The comparison emits no score, rank,
eligibility verdict or rescue authorization.

## Cross-dataset compatibility

The first compatibility-fact layer is now implemented for fresh AutoMR runs.
It freezes named, provenance-bound dimensions without deciding whether a model
is reusable:

- exact candidate chain/residue inventory;
- provider/recipient frame declarations;
- complete-target site-set and residue-identity relations when available;
- explicit provider-side construct-family identity when a named model declares
  `model_family`, compared literally with an explicit recipient reference when
  both exist; missing declarations remain unknown;
- the explicit mirror-transform fact while absolute D/L chirality remains
  unknown;
- recipient terminal-phosphate and backbone intent; and
- recipient symmetry class and requested MR copy number while the coordinate
  model makes no symmetry claim.

The schema deliberately fixes score, overall compatibility and donor eligibility
to null and automatic reuse authorization to false. `SAME` and `DIFFERENT`
are literal per-dimension relations, not acceptance/rejection labels;
`UNKNOWN` is not permissive.

Before reusing a solved model for another dataset, Campaign Doctor still needs
a separate reviewed eligibility policy. Future dimensions may include explicit
absolute chirality, richer/possibly versioned construct-family metadata,
oligomeric or geometric class, candidate-coordinate chemistry evidence and
other project-specific relationships. The exact hard gates/ranking rules remain
deferred until a real heterogeneous campaign is available.

## DAG implications

The campaign execution graph must permit both shared and dataset-specific parents.

Examples:

```text
shared reference sequence
├── dataset A -> model A -> MR -> solved A
├── dataset B -> model B -> MR failed
└── dataset C -> model C -> MR -> solved C

Campaign Doctor:
solved A ----\
              -> bounded rescue candidates for B
solved C ----/
```

A successful upstream artifact may be shared only when scientifically compatible. Immutable run/checkpoint lineage remains mandatory.

## NAPrep handoff and collection hierarchy

### Pilot readiness audit — 1 December 2026

**Recommendation:** start a small, varied pilot on published main
`bbe2cc60b2ba37ff136a155fa3aa27879f85058d`. No Pine/Willow integration is a
prerequisite. Pine has no commits ahead of that main. Willow's deformation and
ASU-cut work remains experimental; its offline density inspector is a possible
later inspection-only extraction, not an import or automated-repair requirement.
This is a source/history audit, not a new campaign, native-capacity test or merge.

Published main already freezes prepared nonstandard PDB models and explicit
chain-labelled targets in schema-2 campaigns, runs one selected candidate per
dataset sequentially, and resumes verified checkpoints while isolating blockers.
Existing nonstandard/mixed-route tests exercise frozen inputs and relocation with
simulated external tools. They do not establish 200-dataset native throughput.

Before preparing the full collection, check one actual NAPrep export against
these executable boundaries:

- Use real direct-child dataset directories. Each currently needs a reflection
  MTZ, matching `Data_1*.cif` and literal `summary.html`. A STARANISO PDF alone
  is not accepted. Nested processing groups and parent-model inheritance are
  planned; inputs escaping their dataset anchor through symlinks are refused.
- Explicitly choose one dataset-contained PDB, set `mode = nonstandard` for a
  non-W construct, and supply the independent design target through `[sequences]`
  or a chain-labelled FASTA/text file. Coordinate mmCIF and sequence-free trust
  mode remain planned. Preserve original AlphaFold output, conversion mapping,
  provider/version and confidence provenance upstream; no automatic confidence/
  B-field treatment was found in the reviewed runtime.
- Review chain IDs, full target coverage, lengths, chemistry and termini. Current
  preflight checks supplied chain targets against the model; `DISCOVERED` is not
  proof of complete construct coverage or a solved structure. Chain splitting,
  unusual cuts and multiplicity must not be silently inferred.
- Nonstandard mode bypasses the W-specific H3/R3/P1 assessment. Phaser defaults
  to **one copy of the supplied ensemble** and model RMSD 1 Å. This is not
  general space-group/copy-count inference. Review the intended search unit and
  symmetry for each unusual case before execution.
- The published sticky-end inspector compares declared ends and crystal images
  without moving atoms. Model-bound end/registration declarations are required;
  neither automatic stitching nor operational Scout registration follows from
  importing a design. Keep those difficult cases as explicit review outcomes.

Sources at the audited main revision:
[discovery/model/sequence input](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/automr_input.py),
[campaign freezing](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/campaigns.py),
[preflight](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/automr.py),
[Phaser copy policy](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/phaser.py),
[inspector](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/src/nasolve/topostitch_inspect.py),
and [simulated campaign controls](https://github.com/vecchioni-lab/NASolve/blob/bbe2cc60b2ba37ff136a155fa3aa27879f85058d/tests/test_campaign_pipeline.py).

**Prior work, not a ready merge:** Ginkgo commit
[`f3cfa902`](https://github.com/vecchioni-lab/NASolve/commit/f3cfa902f51fff28b11a5c2274ed414a47c5cc17)
already makes CIF/summary optional and reads symmetry/wavelength from MTZ headers.
It is absent from main/Pine/Willow. Its recorded validation used simulated Phenix
and reported 589 tests with four pre-existing failures. If companion metadata
blocks the pilot, review/rebase this existing work against current frozen-input,
report and AutoSol consumers; do not reimplement it or assume it is qualified now.

No actual NAPrep repository/export was available in this audit. The stable optional
handoff below remains planned. Request one representative export, preserve
`design → sample → collection → processing` identities and original observations/
Free-R, and translate explicitly to the supported dataset inputs. Do not treat
arbitrary NAPrep JSON as a NASolve manifest. A few pilot members should cover a
known W control, an AlphaFold/nonstandard model, unusual symmetry and an end/cut
review case. Inventory the full collection separately; measure pilot storage,
runtime and inspection burden before launching the remaining datasets.


NAPrep is a separate upstream design/data-management package, analogous in
separation to NARestraints. It may reconcile laboratory experiment-facing
records into curated dataset folders/manifests without rewriting the raw
archive.

NASolve remains the campaign manager and crystallographic decision engine.
Campaign planning imports the curated dataset/model/design intent from NAPrep
(or equivalent manually prepared inputs) and then owns the complete downstream
decision tree: AutoMR, registration, PostMR, AutoSol, refinement, Campaign
Doctor, reporting/curation and deposition.

NASolve must not require NAPrep; carefully prepared folders/manifests remain a
valid direct input path.

The input side may include:

- XRD spreadsheets containing sample, puck, pin, beam-date, sequence/design, anomalous, expected-space-group, and note fields;
- design slide decks or other design records that map construct names to sequences and modified sites;
- beamline/raw-data directories organized by date, puck, pin, and collection; and
- autoPROC outputs or other processing results.

NAPrep should create explicit provenance-rich relationships rather than assuming one folder equals one dataset. The core hierarchy is:

```text
design -> sequence/chemistry -> physical sample -> pin -> collection -> processing result
```

A single physical pin may have many collections: point collects, vector collects, weak or radiation-damaged collects, repeats, alternate wedges, and other attempts of very different quality. Therefore **sample, collection, processed dataset, and refinement result are distinct objects** in the durable campaign model.

NAPrep should preserve the original pin/puck/date organization as immutable source data and create only a curated handoff containing metadata, checksums, references/symlinks, generated inputs, and unresolved-match queues. Ambiguous sample/design/collection joins should go to an upstream NAPrep review queue rather than being guessed silently.

## Collection triage within a sample

One sample may legitimately enter NASolve through several processed collections. The default policy should be bounded rather than exhaustive:

1. begin with the most promising processed collection, usually the highest-resolution candidate that passes basic processing/statistical gates;
2. run the normal AutoMR/PostMR/AutoRefine path;
3. if refinement, validation, or map quality is unsatisfactory, consider alternate collections from the same physical sample;
4. compare resulting checkpoints using descriptive statistics and model-quality evidence; and
5. either select a preferred branch automatically under reviewed hard rules or place the shortlist into a human inspection queue.

Campaign execution must therefore allow multiple collection branches to share one sample/design parent while preserving immutable provenance. It should not assume that the first or nominally highest-resolution collection is scientifically best.

### Planned shared-model folders and processing alternatives

**Requested 2026-10-10; not implemented.** Support a parent folder containing
shared candidate PDB/coordinate-mmCIF models and one or more processing
subfolders, each with its own STARANISO MTZ, `Data_1*.cif` and `summary.html`.
The same layout should work as a campaign root or as a group within a larger
campaign. Example paths describe input ownership, not finalized config syntax:

| Path | Role |
| --- | --- |
| `sample/model_A.cif`, `sample/model_B.pdb` | Shared candidate models |
| `sample/processing_1/` | First complete processing input set |
| `sample/processing_2/` | Alternative processing input set, possibly another space group |

Current discovery already inventories direct-child dataset folders. This
extension adds nested group discovery, explicit parent-model scope and grouped
MR comparison; it must not be described as already supported by shallow
campaign discovery.

The parser should inventory each declared group and report total, usable and
blocked processing candidates before freezing the plan. With no usable dataset,
report the exact missing/ambiguous inputs for that group. With one, use the
ordinary dataset path. With several, schedule separate bounded MR trials for
all selected valid alternatives; incomplete siblings remain visible without
blocking the valid ones. Multiple shared models need an explicit model selection
or bounded trial set, not an arbitrary first-file choice.

Bind every candidate to a stable group ID, processing ID, exact relative input
paths and hashes, validated symmetry and its own outputs/checkpoints. Resolve
shared models only from the declared parent scope, with explicit per-candidate
overrides and recorded precedence; never search arbitrary ancestors. Keep each
MTZ/metadata/summary set together and preserve each dataset's observations and
Free-R. Do not mix identically named files across siblings, merge observations
or treat alternate processing results as independent experiments. Record known
sample/collection relationships explicitly; folder grouping alone does not prove
a shared physical collection. Existing stage/output/environment directories must
remain excluded, and new files cannot silently join a frozen campaign.

For alternative space-group processings, compare the MR outcomes for the
selected common model candidates, retaining TFZ, LLG, symmetry, observation/
resolution context, model/copy assumptions, completion status and diagnostics.
Show a preferred candidate only under a declared comparison policy; ambiguous
outcomes stay shortlisted. The largest TFZ or LLG alone must not silently
establish the correct space group or final structure. Preserve all trials and
allow reviewed downstream refinement/geometry evidence to inform selection.
Model-format/trust-mode support remains the
[separate planned input extension](#planned-coordinate-mmcif-and-trusted-model-input).
This discovery/comparison work follows the current geometry priority and does
not enlarge the bounded Cedar/Pine merge gates.

## autoPROC automation and Doctor

A future upstream autoPROC runner should read frozen experiment metadata and construct the appropriate processing intent, including reviewed settings such as anomalous handling, expected/candidate space group, global phasing-related options, and other beamline-specific flags.

The runner should be paired with an AutoProc Doctor that can recognize common technical/statistical failure modes and retry a bounded set of reviewed recipes. Every processing attempt should remain inspectable and attributable to its input collection and parameter set.

Processing automation should not silently reinterpret user-declared chemistry/symmetry intent; disagreements between metadata and processing evidence should be surfaced explicitly.

## Dataset merging / combination search

A later autoPROC-side feature should explore merging multiple equivalent or near-equivalent collections from the same sample/design family when a single collection is incomplete or statistically poor despite high nominal resolution.

This is intentionally a search problem. A collection reaching, for example, 0.7 A may still be unusable because completeness, redundancy, radiation damage, scaling consistency, or other statistics are poor. Combining several compatible collections may improve the usable dataset, but the best subset may not be obvious in advance.

The merger should therefore:

- define explicit compatibility gates before attempting a merge;
- generate bounded candidate subsets rather than blindly trying every power-set combination;
- run autoPROC/scaling on those candidates with frozen provenance;
- compare merged-data statistics to the best individual parent datasets;
- retain only scientifically meaningful improvements for downstream NASolve testing;
- permit Campaign/AutoProc Doctor to expand the search budget when early candidates fail; and
- preserve the exact parent collections and merge parameters for every derived dataset.

A successful merged dataset becomes another processed-dataset candidate under the same physical-sample parent, not a replacement for the original raw collections.

## Roadmap insertion

The existing campaign roadmap remains valid but should be interpreted with the
following additions. Current sequencing is owned by the
[development handoff](development-handoff.md): finish the combined modified-W
geometry test, then develop the assessment-only SMILES/CIF graph auditor before
the Topo slicer/operational Scout work. Preserve the post-Pine blind AlphaFold
geometry baseline before operational Scout. These future features do not add
Cedar or Pine merge gates.

### Near-term: before broad campaign Doctor work

1. Generalize sequence handling into search-model, reference, and dataset-target layers.
2. Add simple campaign/reference sequence inheritance plus dataset override.
3. **Implemented for complete explicit targets:** add search-model sequence comparison and mismatch provenance.
4. **Implemented as descriptive facts:** freeze compatibility dimensions without scoring or donor eligibility.
5. Keep `mirror` as an orthogonal inherited/overridable token.
6. **Implemented:** allow explicit forced search-model selection for validation and unusual datasets.
7. Preserve one effective PostMR target compiled from sequence plus site-specific chemistry.

### Multi-candidate / model-provider stage

8. **Partially implemented backend-only:** Construct Registration core, fast identity/renumbering Scout v1, frozen Scout provenance, registration transition facts, guided simple-chain resolution, and read-only multi-PDB candidate scouting exist. Authoritative post-MR registration, multiplicity inference, Registration Net UI, and live AutoMR/PostMR wiring remain future work.
9. **Merged backend-only Scout v2:** the design-aware proposal helper binds assessed provider identities and source-model hashes, and passed its scoped renamed-W shadow checks. It remains experimental/non-runtime; live AutoMR/PostMR authority is future work. Exact historical mappings and test counts are preserved in the [registration live checks](construct-registration-live-checks.md) and the archived roadmap above, rather than serving as today's regression receipt.
10. Add reviewed registration/cut recipes and bounded Registration/Recut Rescue for MR candidates, including opt-in Topo Net framework surgery. Before automation, validate symmetry-spanning phosphate bond/restraint behavior on a disposable ordinary PDB and establish a bounded repeatable Coot single-residue RSR repair primitive. The first blind end-to-end topology fixture is 8D93 -> 3GBI-style representation, with 3GBI coordinates withheld until post-transform validation.
11. **Partially implemented:** dataset PDB candidate inventory/scouting, provider provenance, explicit model-family declarations, and frozen model/target comparison hooks exist; broader multi-provider candidate generation/selection remains future work. External model generation (including AlphaFold) is upstream, not a NASolve provider-execution responsibility.
12. Extend the campaign DAG to represent shared references, per-dataset models, reusable solved sibling models, and [grouped processing alternatives with parent-folder models](#planned-shared-model-folders-and-processing-alternatives).

### Campaign Doctor stage

13. **Implemented as read-only provenance:** describe checkpoint models as immutable candidate inputs without donor eligibility.
14. **Implemented as descriptive comparison:** compare a verified checkpoint candidate with a recipient run's frozen target/context without scoring or rescue authorization.
15. Add bounded cross-dataset model rescue using solved siblings and explicit compatibility rules.
16. Add campaign-level model libraries/ensembles derived from solved structures under declared budgets.
17. Keep failed MR branches and every rescue attempt immutable and inspectable.

### Upstream NAPrep / processing boundary

18. Define a stable optional NAPrep -> NASolve handoff for design, sequence/chemistry, sample, pin, collection and externally generated candidate-model metadata. NAPrep remains a separate package.
19. Add autoPROC runner + AutoProc Doctor with frozen processing intent and bounded recovery recipes inside NASolve's crystallographic campaign workflow.
20. Add within-sample collection triage so a sample can try alternate processed collections when the leading candidate fails or refines poorly.
21. Add bounded multi-collection autoPROC merging/subset search, retaining only provenance-rich derived datasets that improve useful statistics.

### Later validation and curation

22. Reuse the effective target sequence/chemistry/registration record for Final Model Doctor, model completeness checks, curate/Table 1, and deposition sequence validation.

## Immediate validation fixture

`MR_frames/5W6W/5W6W_noPO4.pdb` is intended as a forced test model, not a default catalogue choice. It is the original 5W6W PDB sequence rather than the Lu-Vecchioni metal-pair scaffold sequence used by the current project models. It also lacks the designed D:1 5-prime phosphate.

This fixture now exercises the implemented explicit-provider seam:

1. forced alternate MR-model selection without changing the W default;
2. literal search-model versus frame/reference sequence comparison;
3. PostMR normalization to the effective dataset target;
4. explicit dataset/site chemistry overriding inherited sequence intent; and
5. whole D:1 5-prime-phosphate construction through the ordinary PostMR path.

The provider record deliberately does not infer compatibility from the
`5W6W_noPO4.pdb` filename. The model must not become the normal W catalogue
fallback merely because it exists in the frame directory. Automatic sibling
reuse and provider ranking remain Campaign Doctor work.

## Design rule

The campaign layer should know enough to answer five questions for every dataset:

1. **What construct did the user intend?**
2. **What search model did we actually use?**
3. **How did that model differ from the intended/reference construct?**
4. **What did PostMR change to reach the effective target?**
5. **If ordinary MR failed, what bounded related-model evidence was tried next, and why?**

For campaign preparation and processing, it must also be possible to answer:

- which physical sample/pin produced this collection;
- which raw collection(s) produced this processed dataset;
- whether this result came from one collection or a merge;
- which processing/Doctor parameters generated it; and
- which alternate collections or merged candidates were tested before selecting the downstream branch.

If those answers remain explicit, NASolve can grow from simple 5W6W sequence variants to heterogeneous geometric campaigns without changing its fundamental provenance model.
