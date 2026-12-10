# NASolve documentation map

Updated **10 December 2026** for the joint development rehearsal. Start with the
[user guide](../README.md) for a first solve, the
[current behavior JSON](current-behavior.json) for command contracts and the
[development handoff](development-handoff.md) for the current validation edge.
The subsystem guides hold the supported scopes and methods.

## Model preparation and refinement

- **PreMR setup on Birch.** Prepare and inspect Phaser placements from a whole AlphaFold return, a drawing-assigned arm from that return, a resequenced neighbour, or individual duplexes. Inspect a finite repeat as the physical molecule or carry a chosen whole-model rank into ordinary refinement with the original test set. The shared PreMR commands rethread physical strands when a crossover moves one base and measure each proposed register in a returned checkpoint. [Resequencing a moved crossover](pre-mr-models.md#resequence-a-moved-crossover) · [Choosing the model and search parts](pre-mr-models.md) · [Using an intact duplex or protected crossover in ordinary AutoMR](pre-mr-models.md#use-a-duplex-or-a-protected-crossover-slice-in-ordinary-automr) · [Exporting the physical strands](pre-mr-models.md#inspect-one-placed-repeat-as-a-physical-molecule).

- **CIF Doctor.** The checked PostMR route constructs the model through Coot and
  NARestraints, checks ReadySet's effective dictionaries and gives ordinary
  refinement the chosen model and restraints. Supported-route preparation,
  failure recovery and handoff have passed their Q04/Q05 controls. Q06 now asks
  which chemical features survive in the returned model. Two PDU replays locate
  the bend in cycle three. The known mixed scaffold has completed native
  refinement. A separate diversity test carried six of eight specified substitutions
  through five Phenix cycles on a single card. Its locked cytidine and partner
  admit two phosphate starts for inspection. The experiment used the unmodified
  host crystal. Held-out chemistry, automatic use across the catalogue and native
  100-dataset capacity remain open. [Current handoff](development-handoff.md) ·
  [Work order](cif-doctor-completion-queue.md#pipeline-position) ·
  [Support by chemistry](cif-doctor.md#current-capability-boundary).
- **C666 source-restraint audit.** The first fifty retain 44 isolated
  qualifications, five review cases and PDU held. The second fifty are accounted
  for: 34 qualified, 16 review. A literal atom-name fix clears 31M without
  changing chemistry. Linked construction/refinement remain separate gates.
  [Current results, problem list and cohort method](cif-catalogue-gauntlet.md).
  [Linked DU follow-through](cif-catalogue-gauntlet.md#linked-du-follow-through)
  now includes automatic fresh-base B initialization and five-cycle tests of
  14/20 original substitutions plus DU. UFT and locked-sugar reference conflicts,
  six construction/chemistry holds and actual OneDep acceptance remain explicit.
  [Automatic B and fixed-panel evidence](cif-catalogue-gauntlet.md#automatic-starting-b-and-the-original-twenty-member-local-panel).
- **Captured reader settings.** Cedar can carry four reviewed Phenix settings
  separately from geometric restraints. Consult the scope for the particular
  parent and consumer before transferring a canonical result to a modified or
  metal-containing site. [Explicit captured settings](cif-doctor.md#explicit-captured-control-handoff-w186).
- **Whole-model restraints:** the [full-model recipe](full-model-restraints.md)
  implements `restraint_scope = all`. The L-3GBI control passes mirror/round-trip,
  MR and ordinary PostMR native membership. Chemical-state/refinement and symmetry
  end-pair qualification remain separate.
- **Modified pairs:** [native validation](native-modified-pair-live-validation.md)
  owns the 42-target preflight/Phaser/PostMR evidence and remaining pair-matrix
  cases, including the separate source-native P2 and geometry-diverse P5 work.
- **Campaign orchestration:** the [full-auto checkpoint](full-auto-patch-handoff.md)
  preserves completed GeoTest execution evidence; orchestration success does not
  settle its scientific reviews. [Campaign contracts](campaigns.md) define runtime.
- **NASolve 0.2.0** brings the Cedar checkpoint through Pine to main. The
  [worked examples](../README.md#inspect-a-sticky-end-or-a-phosphate-across-symmetry)
  cover inspection of complementary ends and an explicitly declared crystal
  phosphate. Cedar continues the chemistry programme from this shared baseline.
  Willow and Alder keep their own development milestones.
- **Future inputs:** ChemDraw-derived chemical references/restraint bundles remain
  planned. Exact packaged chemical references and explicit DNA source composition
  are implemented; explicit ordinary DY target/per-site construction is connected. Automatic
  selection and pairing rules remain separate. Drawing-to-model construction is outside CIF Doctor. Sticky-end repair,
  blind AlphaFold prerequisites, Scout/Topo and the metal GUI retain their separate
  scopes and do not enlarge this chemistry checkpoint.

## Current end-repair library

The [latest 3T18 chemistry audit](topostitch-periodic.md#w528--recover-named-phosphate-frames-and-audit-the-written-endpoint)
records covalent backbone and phosphate recovery. Paired-base packing and
ordinary diffraction remain under review.

The [paired-end method](topostitch.md#paired-end-construction-with-restored-nicks)
covers construction and restored nicks. The installed
[W529 preparation and inspection command](topostitch.md#prepare-an-explicit-paired-end-alternative-w529)
reproduces saved 899/3T18 constructions from explicit reviewed windows. Automatic
routing, native recovery and ordinary diffraction receiving remain separate.

| Control | What the evidence establishes | What remains |
| --- | --- | --- |
| 889 | A paired sticky cap survives bounded native cleanup; a finite sugar/attachment step improves local chemistry while preserving fixed-scale work agreement. | Residual sugar strain and held contacts; ordinary matched refinement and general receiving. |
| 899 | Original-end control and new connected-template/reopened-native comparison retain both real nicks; final contacts 2.71–2.87 Å. | Separate remaining local strain, eventual diffraction, and an unqualified native ligate/refine/reopen route. |
| 2T7 → 7R96 | Source-defined end views and frame mismatch on a partial duplex placement. | Physical partner/register qualification before a large bend. |
| 2T3 → 7SPL | The shared source card resolves the apparent sequence discrepancy; original partial MR and image ambiguity remain. | A declared collective-rise/declutter construction with full physical coverage. |

The [end/frame report](topostitch-periodic.md#w491--distinguish-end-mismatch-repair-motion-and-complete-routing),
[889 work comparison](topostitch-periodic.md#w503--check-the-local-end-repair-against-one-frozen-working-scale)
and [899 receiving comparison](topostitch-periodic.md#w504--test-both-899-end-attachments-and-their-held-neighbours)
and [flexible return](topostitch-periodic.md#w505--allow-the-original-899-ends-to-accommodate-with-the-arms-held)
and [restored-nick construction](topostitch-periodic.md#w507--construct-a-paired-end-and-relax-the-restored-nicks)
bind their exact models and private illustrated checkouts. Earlier controls and refusals
stay in the evidence ledger, not in a second current queue.

## Mechanics and integration

- **Observe and route:** registered physical ends, exact images, full required-end
  matching and explicit no-connection alternatives. A self image may be a partner;
  duplicated labels do not establish additional physical capacity.
- **Construct and recover:** bounded paired-frame motion is distinct from local
  Phenix chemical recovery. Both retain source limits, all connections and neighbours.
  A strained but consistent construction can be a useful refinement input.
- **Assess and review:** bind the actual scored coordinates, working data and scale;
  compare matched ordinary siblings with original Free membership. Scientific
  adoption and a general unattended repair remain open.
- **Pine representation:** exact common-image gathering/recutting can clarify an
  interface. It cannot move atoms physically, create a nick or repair a gap.
  Installed cut inspection and saved review exist; persistent edit/adopt/refine
  integration remains a separate gate.

![Current Willow/Pine path](figures/willow-pine-timeline.svg)

The [periodic guide and immutable milestone ledger](topostitch-periodic.md),
[preview/API contracts](topostitch-preview.md) and [roadmap evidence](topostitch-roadmap.json)
retain implementation details. Historical dated “Next” paragraphs are not live instructions.

## User and contributor reading

- [User guide](../README.md): installed commands, run/view workflows,
  outputs and safeguards.
- [Preparing an X-ray deposition for OneDep](pdb-deposition.md) covers the
  paired Phenix CIFs, Free-R checks, modified components and returned coordinates.
- [Architecture](architecture.md): stable MR, PostMR, refinement, checkpoint
  and provenance contracts.
- [Collaboration](collaboration.md) and [agent contract](../AGENTS.md):
  workspace, Git safety, artifact handling and one-change review; default
  [one-block conditional Git delivery](collaboration.md#git-delivery-and-terminal-handoffs)
  and separate install one-liners.
- [CIF Doctor completion queue](cif-doctor-completion-queue.md): dependency-ordered
  integration, chemistry-transfer, reporting and release jobs, with the C00–C150
  orphan-work audit and explicitly deferred extensions.
- [Development test profiles](collaboration.md#testing-cadence-and-development-profiles):
  focused smoke/chemistry/workflow checks, retained delivery compatibility and
  the unfiltered full integration gate.
- [Changelog](../CHANGELOG.md): changes by implementation date; it does not
  independently authorize experimental chemistry or validate a live run.
- [CIF Doctor human/manuscript overview](cif-doctor-human-overview.md): purpose,
  algorithm/tools, pipeline placement, methods wording and an editable figure.
  Human feature descriptors and their figures are maintained alongside feature
  changes under the [documentation convention](collaboration.md#documentation-roles).

## Active subsystem contracts

| Work area | Read here |
| --- | --- |
| Modified residues, CCD aliases and terminal phosphate | [Modified-component preparation](modified-component-preparation.md), [backbone chemistry](backbone-chemistry.md), [sequence-family targets](sequence-family-targets.md) |
| CIF Doctor runtime and planned extensions | [Human/manuscript overview and figure](cif-doctor-human-overview.md), [commands and implemented scope](cif-doctor.md), [public CCD controls](cif-doctor-ccd-controls.json), [audit methods and review boundaries](cif-restraint-audit-methods.md), [machine-readable implementation map](cif-restraint-doctor-implementation.json) |
| Pair recipes, successful Z:P run, combined four-family native evidence | [Native modified-pair validation](native-modified-pair-live-validation.md) |
| Campaigns and stages | [Campaign architecture](campaigns.md), [planning](campaign-planning.md), [execution](campaign-execution.md), [full-auto recipe](campaign-full-auto.md) |
| Fresh synthetic DNA challenge | [Human overview, recipe, shuttle and evidence limits](synthetic-dna-mechanics-test.md) |
| Other-family model selection and proposed providers | [Campaign model roadmap](campaign-model-roadmap.md), [model compatibility facts](model-compatibility-facts.md) |
| Operational Scout and eventual ASU/Topo surgery | [Construct registration](construct-registration.md), [registration intent](construct-registration-intent.json), [Scout/Topo live checks](construct-registration-live-checks.md) |
| TopoStitch recut and connection repair | [Audited completion roadmap](topostitch-roadmap.md), [design contract](topostitch.md), [development intent](topostitch-intent.json) — [candidate screen](topostitch-backend.md) and [coordinate adapter](topostitch-coordinates.md), [periodic inspector, saved proposals and read-only representative views](topostitch-periodic.md) and [explicit bend previews and offline comparison](topostitch-preview.md); campaign inference, scheme transfer and repair remain planned |
| Future GUI and shared dynamic inspection | [GUI contract](gui.md), [shared 3D inspector](architecture.md#shared-in-app-modeldensity-inspector), [GUI live checks](gui-live-checks.md) |
| Metal-coordination design and intent (check Alder for implementation) | [Metal restraint builder](metal-restraint-builder.md), [development intent](metal-restraint-builder-intent.json) — branch-local design reference |

Implementation-intent JSON is **not** runtime registration authority. Check each subsystem’s audited status and owning branch before treating a design
as implemented or a diagnostic as production qualification.
The release guide lists commands available on main. The implementation blueprints
and experiment ledgers record design decisions and observations. Willow's additional
recut tools and Alder's metal-site tools have their own branch guides. The
[completion queue](cif-doctor-completion-queue.md#pipeline-position) tracks the
remaining Cedar chemistry.

## Older evidence, not an action queue

- [Full-auto native validation checkpoint](full-auto-patch-handoff.md)
  preserves the earlier four-member real Phenix/Coot results. Its old
  implementation/recovery wording is **not** the current next step.
- [History index](history/README.md) preserves earlier failures, handoffs
  and provenance, including verified Git originals and local snapshots from October, and the full November 25 handoff and queue. Read these only for forensic questions.
- [October 1 compatibility redirect](development-handoff-2026-10-01-addendum.md),
  [old DOHU validation](validation-dohu.md),
  [old 1AP integration](1ap-phosphate-integration.md) and
  [old Refine Doctor triage](refine-doctor-triage.md) are archived pointers,
  not duplicate sources of live status.

**Status ownership:** completion queue = remaining priorities and acceptance;
handoff = current implementation/validation/publication edge; subsystem contract
and support matrix = actual behavior; evidence ledgers = exact results;
history/Git = how we arrived here. Dated milestone methods and old `Next` paragraphs
are evidence-time snapshots, not additional task queues. Documentation updates
change no scientific data, frozen inputs, user approvals or runtime capability.
