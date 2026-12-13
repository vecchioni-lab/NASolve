# Compare a centre recut with its connected parent

This workflow tests one physical question. With the same placed DNA duplexes, recorded base relationships and measured crystal data, how does moving one centre-strand nick change the four-cycle diffraction fit? It starts from a [standard constructor packet](fixed-track-register.md) and a [written chemical recovery](centre-recut-recovery.md). Both coordinate starts use occupancy 1 and isotropic B = 40 Å².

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

## Prepare the two physical models

The constructor supplies the placed model, its strand order, both maps from physical sites to residue labels, and the ordered duplex layout. NARestraints generates canonical base-pair distances, angles and parallelities. Stack planes follow consecutive residues on the same duplex in the connected parent. That shared set stays attached to the same physical sites across the comparison. A stack across a new nick supplies a plane restraint. Phenix derives the covalent graph independently for each strand.

```sh
nasolve-register-refine restraints constructed/construction.json --phenix-ready-set /path/to/phenix.ready_set --out forces
nasolve-register-recover constructed/construction.json --geometry-phil forces/geometry.phil --force-policy forces/physical-policy.json --phenix-python /path/to/phenix.python --out recovered
nasolve-register-refine prepare constructed/construction.json recovered/recovery.json --observations measured.mtz --intensities IMEAN SIGIMEAN --free-label FreeR_flag --test-flag-value 0 --phenix-ready-set /path/to/phenix.ready_set --out paired
```

Use your experimental column labels and the original test-bin value. Supply one merged intensity MTZ in the model setting with unique signed indices, positive sigmas and a valid original integer flag on each row. Negative measured intensities are retained. The qualified handoff takes the measured table after systematic absences have been removed. `--data-root` can supply the canonical component dictionaries from `ligands/` instead of locating them through ReadySet.

Optional `--omit-pair CHAIN:POS PARTNER:POS` takes drawing addresses. Declare the same omissions at all three steps. The default keeps every drawn pair. For the 899 comparison only, the earlier controlled experiment omitted `--omit-pair B:17 C:7 --omit-pair F:17 A:7`. A missed or renumbered physical force stops the handoff.

## Run and review

```sh
nasolve-register-refine run paired/packet.json --phenix /path/to/phenix_env.sh --out comparison
nasolve-register-refine inspect comparison --out independent-readback
```

Each command takes a fresh output directory. The prepared packet carries the two start models, working PHIL, original unmodified measured MTZ and role-specific inventories. Both native dry runs must match the ordered atoms, phosphates, sugar hands, directed joins, force selections, grouped ADP selections and one TLS group. Each subsequent job runs four Phenix macrocycles with a maximum of 25 iterations, a fixed relative reciprocal XYZ coefficient of 1, residue-group ADPs, TLS and ordinary bulk-solvent and anisotropic scaling. The local real-space task remains enabled in the matched recipe. Simulated annealing is off. The native X-ray target performs its usual French–Wilson conversion and outlier filtering.

Both terminal writers are frozen before the comparison sums R. `readback/comparison.json` gives the initial, scaled and cycle-stage statistics, the printed and independently replayed final R pair, the actual selected original reflections and the common subset. Residue identities, all directed bonds and their adjacent angles and torsions, the explicit planes, sugar and phosphate stereochemistry, close contacts, and printed covalent deviations are in the two geometry files. Each `native/` directory has the ordinary final coordinate and map writers for Coot.

Native work and Free values use each run’s processed amplitude array. On the common reflection set the report states whether these arrays agree. Distinct geometries and their refined ADPs and solvent scales all enter the endpoint difference. The method returns both writers for inspection. The publication, sticky-end assignment and physical nick choice remain scientific decisions.

For MTZs with multiple observation products, Phenix receives the named intensity/sigma pair and integer flag column as two typed data-manager selections. Every native stage checks the actual parsed selections and original test value. The final readback checks both reflection writers against the submitted crystal cell and space-group operations and verifies every signed intensity, sigma and flag.

## Scope and evidence

The qualified geometry path accepts fully occupied canonical DNA with seven hydroxyl-ended strands, one changed centre cut, fixed physical rail assignment, a real crystal cell and a measured written recovery. Multibody placements, alternative arm permutations, modified nucleotides and P at the physical 5′ end have separate requirements. An interrupted native stage keeps its files and reason in `run.json`. Only two terminal four-cycle returns can enter the matched readback.

The installed 899-8N check regenerated 57 drawn pairs and 113 within-duplex stacks from the constructor. Omitting the two declared pairs left 144 distances, 246 angles and 168 ordered plane terms in each input. The terms, targets, sigmas and ordering reproduced the earlier private PHIL. All 2,562 starting atom identities, coordinates, occupancies and B values reproduced their archived counterparts. The original 1,881 working and 88 test intensity observations entered the native experiment.
