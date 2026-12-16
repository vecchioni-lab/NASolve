# Compare a centre recut with its connected parent

This workflow tests one physical question. With the same placed DNA duplexes, recorded base relationships and measured crystal data, how does moving one centre-strand nick change the four-cycle diffraction fit? It starts from a [standard constructor packet](fixed-track-register.md) and a [written chemical recovery](centre-recut-recovery.md). Both coordinate starts use occupancy 1 and isotropic B = 40 Å².

## Follow one accepted PostMR placement

An already connected, placed triangle can enter the same four-cycle protocol on its own. For this path the standard constructor describes the **existing** cut and the selected PostMR writer must preserve the accepted rank's atom identities, coordinates, occupancies, displacements and crystal frame. All strands in the present qualification have standard DNA bases and 5′ hydroxyls. The native start resets isotropic B to 40 Å² and preserves every physical site.

```sh
nasolve-register-refine prepare-rank constructed/construction.json --postmr dataset/AutoMR/run_001/PostMR/report.json --observations original-I.mtz --intensities IMEAN SIGIMEAN --free-label FreeR_flag --test-flag-value 0 --processing-mtz original-processing.mtz --phenix-ready-set /path/to/phenix.ready_set --out placed-rank
nasolve-register-refine run placed-rank/packet.json --phenix /path/to/phenix --out rank-run
nasolve-register-refine inspect rank-run --ends-from constructed/construction.json --out reopened-rank
```

For an imported work-only PreMR rank the receiver replays the original flagged amplitude selection. When amplitudes and intensities were exported separately, supply the processing MTZ containing both products. It must reproduce the registered F/SIGF, proposed I/SIGI and each original integer flag on identical signed indices. A direct AutoMR dataset containing the original I/SIGI and flags can supply the evidence itself. The latter route records its historical search exposure as unknown.

The packet retains the ordinary PostMR base and stack relationships, when available, beside the independently compiled drawing relationships. It takes stacking sites from consecutive residues on a single duplex. A covalent crossover between duplexes contributes its normal backbone restraints. This distinction matters when the PostMR full-model stack list spans every consecutive residue.

Check the exact directed graph, drawing forces, submitted intensity
columns and original Free assignments at native intake and on return.
Phenix can filter observations. The G19 experiment submitted 2,364 and
used 2,197 working and 135 test reflections. Read `rank-run/readback/rank.json`
and `rank-run/readback/rank-geometry.json` for this single placement.

The optional `--ends-from` reads the same drawing register and the two written coordinate models. It identifies terminal two-base 5′ overhangs with two inward pairs and records every sequence-compatible antiparallel partner. For each pair it minimizes the RMS of all canonical hydrogen-bond heavy-atom distances under one shared external crystal image. The result gives each contact distance, the nearest proper operator with unit-cell translation and the range across both bases. It measures the writer in its nearest image and in the original image. Tied images, alternative partners and unsupported terminal layouts are recorded by the separate `inspect` command in `reopened-rank/terminal-interfaces.json`. Distances provide geometric evidence for a physical interface. This check uses the stored coordinates alone.

```mermaid
flowchart LR
  D[Drawing and ordered strands] --> P[Physical pairs and stacks]
  P --> A[Parent numbering]
  P --> B[Recut numbering]
  B --> G[Written geometry recovery]
  A --> X[Original I and original Free flags]
  G --> X
  X --> R[Two four-cycle refinements]
  R --> S[Compare R, local geometry and packing]
```

### Try a close crystal contact on one rank

First inspect the clash in its stated crystal image. Two well placed tips
can overlap locally. If the initial Phenix dry run finds only short contacts
**between crystal images**, you can test whether four cycles relieve them.
For a refused first attempt, inspect the **Nonbonded** section of
`rank-run/rank/preflight/refined_001.geo`. Check the atom names, symmetry
operators and distances. The ordinary refusal can precede `geometry.json`.
Start a separate trial from the same `prepare-rank` packet.

```sh
nasolve-register-refine run placed-rank/packet.json --try-periodic-clashes --phenix /path/to/phenix --out contact-trial
nasolve-register-refine inspect contact-trial --ends-from constructed/construction.json --local-review --out contact-review
```

This is an explicit experiment. It can use the measured test reflections
and cannot establish an independent validation score after repeated use.
The flag permits initial periodic contacts below 2.2 Å. Internal contacts
below 2.2 Å, sugar or phosphate failures, changed restraints and changed
inputs still stop the run. The paired recut comparison rejects the flag.
A trial retains every Phenix restraint, including repulsion.

Compare the directed contacts in `contact-trial/rank/preflight/geometry.json`
and `contact-review/rank-geometry.json`. Reciprocal listings can describe
the same encounter twice. `contact-review/rank.json` records both counts.
Look for new strain and check every intended end in its common image.
A return with zero clashes can still leave the sticky ends far apart.
The local review retains all its final checks. A trial never activates
a model or resumes a campaign.

## Review the local files

After the **unchanged rank** has finished its four cycles, use its original
construction and a fresh folder outside the run. This last local check works
offline and leaves both CIFs untouched.

```sh
nasolve-register-refine inspect RANK_RUN --ends-from CONSTRUCTION/construction.json \
  --local-review --out LOCAL_REVIEW
```

Read `LOCAL_REVIEW/local-review.json` beside `rank-geometry.json` and
`terminal-interfaces.json`. `HOLD` (exit 2) lists the questions to resolve.
Invalid inputs also exit 2, so check the diagnostic. `INSPECTION_REQUIRED`
(exit 0) still requires a scientist to examine the interfaces, maps, chemistry
and final file pair. Nothing is submitted or certified.

* **Strands and ends.** Both coordinate formats must match the ordered strands
  and their final GEO. Check identity, occupancy, XYZ and displacement
  parameters at writer precision. Inspect clashes, sugars, phosphate cages
  and covalent outliers. Each supported end needs a compatible partner with
  a unique nearest external image. Every named distance across both bases
  must lie within four catalogue widths and be at least 2.2 Å. Coverage
  can reuse a partner. A full assignment or an alternative image needs
  separate review.
* **CIF annotations.** Inspect explicit `covale` records, missing entity IDs
  and the presence of a polymer sequence column. Atom names alone cannot
  establish a directed bond. Check partners and symmetry with
  [deposition-links](pdb-deposition.md). Sequence content still needs review.
* **Diffraction.** For the native single-block merged-intensity export, match
  signed indices to the combined MTZ, I and σI to the input at native
  precision, every original integer flag and the selected or filtered status.
  Keep unmeasured rows separate. Ordinary inspection replays Rwork and
  Rfree from saved factors. The extra CIF check compares rows, flags and
  selection without fitting a new model.

New native receipts record the reflection CIF digest when written.
An older run can report `UNBOUND`. Use `--reflection-sha256 DIGEST` only
with an independently recorded hash from that experiment. Computing a fresh
hash of a loose file cannot establish its origin.

**899-9N example.** The archived run needed the independently recorded
reflection CIF digest for these counts. Both formats confirmed 119/119 links. Six ends remained
unresolved and the closest intended contact was 27.49 Å. The model CIF
marked 148 inter-base contacts as covalent and lacked polymer entity
assignments. The intensity file retained 2,197 work and 135 test reflections
in the selection, with 31 work and one test filtered and 1,143 unmeasured
rows. Return to placement before considering an external check.

## Prepare the two physical models

The constructor supplies the placed model, its strand order, both maps from physical sites to residue labels, and the ordered duplex layout. NARestraints generates canonical base-pair distances, angles and parallelities. Stack planes follow consecutive residues on the same duplex in the connected parent. That shared set stays attached to the same physical sites across the comparison. A stack across a new nick supplies a plane restraint. Phenix derives the covalent graph independently for each strand.

```sh
nasolve-register-refine restraints constructed/construction.json --phenix-ready-set /path/to/phenix.ready_set --out forces
nasolve-register-recover constructed/construction.json --geometry-phil forces/geometry.phil --force-policy forces/physical-policy.json --phenix-python /path/to/phenix.python --out recovered
nasolve-register-refine prepare constructed/construction.json recovered/recovery.json --observations measured.mtz --intensities IMEAN SIGIMEAN --free-label FreeR_flag --test-flag-value 0 --phenix-ready-set /path/to/phenix.ready_set --out paired
```

Use your experimental column labels and the original test-bin value. Supply one merged intensity MTZ in the model setting with unique signed indices, positive sigmas and a valid original integer flag on each row. Negative measured intensities are retained. The qualified handoff takes the measured table after systematic absences have been removed. `--data-root` can supply the canonical component dictionaries from `ligands/` instead of locating them through ReadySet.

The physical address system depends on the construction source.

* For NAPrep and ordered layout v2, use drawing addresses.
* For a physical `nasolve.duplex-layout/1`, use the original physical
  layout positions. Supply `--layout-order` during construction when the
  target order differs. The reader verifies that order, the two centre
  starts, the sites on both tracks and all source stacks before mapping
  the pairs to each writer. A centre shift can change the linear numbers.
  Keep the original order file with the construction. Missing or different
  contents stop the comparison.

Keep every drawn pair unless the comparison calls for an explicit omission.
If needed, pass the same `--omit-pair CHAIN:POS PARTNER:POS` arguments to
`nasolve-register-refine restraints`, `nasolve-register-recover` and
`nasolve-register-refine prepare`. Only the controlled 899 comparison used
`--omit-pair B:17 C:7 --omit-pair F:17 A:7`. The separate `prepare-rank`
command takes the full drawing.
The physical-layout check extends restraint preparation to existing
v1 packets with verified inputs. Changed bases or exchanged arms still
need a separate experimental comparison.

## Run and review

```sh
nasolve-register-refine run paired/packet.json --phenix /path/to/phenix_env.sh --out comparison
nasolve-register-refine inspect comparison --out independent-readback
```

Each command takes a fresh output directory. The prepared packet carries the two start models, working PHIL, original unmodified measured MTZ and role-specific inventories. Both native dry runs must match the ordered atoms, phosphates, sugar hands, directed joins, force selections, grouped ADP selections and one TLS group. Each subsequent job runs four Phenix macrocycles with a maximum of 25 iterations, a fixed relative reciprocal XYZ coefficient of 1, residue-group ADPs, TLS and ordinary bulk-solvent and anisotropic scaling. The recipe enables local real-space refinement. Earlier DNA logs showed no active local coordinate step. Check the native log before attributing motion to this setting. Simulated annealing is off. The native X-ray target performs its usual French–Wilson conversion and outlier filtering.

Both terminal writers are frozen before the comparison sums R. `readback/comparison.json` gives the initial, scaled and cycle-stage statistics, the printed and independently replayed final R pair, the actual selected original reflections and the common subset. Residue identities, all directed bonds and their adjacent angles and torsions, the explicit planes, sugar and phosphate stereochemistry, close contacts, and printed covalent deviations are in the two geometry files. Each `native/` directory has the ordinary final coordinate and map writers for Coot.

Native work and Free values use each run’s processed amplitude array. On the common reflection set the report states whether these arrays agree. Distinct geometries and their refined ADPs and solvent scales all enter the endpoint difference. The method returns both writers for inspection. The publication, sticky-end assignment and physical nick choice remain scientific decisions.

For MTZs with multiple observation products, Phenix receives the named intensity/sigma pair and integer flag column as two typed data-manager selections. Every native stage checks the actual parsed selections and original test value. The final readback checks both reflection writers against the submitted crystal cell and space-group operations and verifies every signed intensity, sigma and flag.

## When scaling needs review

`nasolve-register-refine inspect` replays the final R factors from the
saved Phenix amplitudes. It now warns if the separate factor export
contains directional scales at or above exp(40) within a relative tolerance
of 10⁻⁶, nonpositive
scales or zero model amplitudes. Counts can overlap. The existing
`numerical_scale_screen` and `scale` fields remain in each diffraction
record. An optional `--local-review` includes them with the selected
work and test counts and adds a hold on `REVIEW`. For a periodic trial,
`periodic_trial` records the initial and final directed contact counts.

A warning asks whether the fit can be interpreted. It does not diagnose
the cause or change a parameter. Inspect the native log, scale distribution,
processing history, solvent mask, model, geometry and maps. Phenix normally
models bulk solvent and overall anisotropic scaling. These are different
from the displacement parameters of individual atoms and from the
reflection flags used for cross-validation.
[Phenix refinement guide](https://phenix-online.org/documentation/reference/refinement)
and [Afonine et al., 2013](https://pmc.ncbi.nlm.nih.gov/articles/PMC3606040/)
describe the scaling model.

If a numerical problem warrants a control, keep the original observation
table, Free R assignments and starting model. Record one change before
running it in a new directory. Compare both fits on the same signed
reflections, record exclusions, and check local evidence independently.
[Phenix advises retaining the original flags](https://www.phenix-online.org/documentation/faqs/refine.html).
Small test sets have [substantial uncertainty](https://pmc.ncbi.nlm.nih.gov/articles/PMC4517205/).
Do not choose a scaling policy solely by the lowest Rfree, especially
after repeated use of the same test set. NASolve leaves the default intact.

## Scope and evidence

The qualified geometry path accepts fully occupied canonical DNA with seven hydroxyl-ended strands, one changed centre cut, fixed physical rail assignment, a real crystal cell and a measured written recovery. Multibody placements, alternative arm permutations, modified nucleotides and P at the physical 5′ end have separate requirements. An interrupted native stage keeps its files and reason in `run.json`. Only two terminal four-cycle returns can enter the matched readback.

The installed 899-8N check regenerated 57 drawn pairs and 113 within-duplex stacks from the constructor. Omitting the two declared pairs left 144 distances, 246 angles and 168 ordered plane terms in each input. The terms, targets, sigmas and ordering reproduced the earlier private PHIL. All 2,562 starting atom identities, coordinates, occupancies and B values reproduced their archived counterparts. The original 1,881 working and 88 test intensity observations entered the native experiment.
