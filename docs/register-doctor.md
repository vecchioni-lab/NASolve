# Decide when a placed duplex needs to be recut

Start with the placed coordinates, the drawing and the linear oligos used for the sample. The drawing supplies the target strand lengths, base identities and directed junctions. A signed difference map can then show which of the chemically possible cuts would remove an occupied phosphate at a density trough.

```bash
nasolve-register-doctor assess placed.cif pair-register.json ordered.fa \
  --axes B D F --map signed.mtz --amplitude FOFCWT --phase PHFOFCWT \
  --p-sampling fourier --out strand-review
```

The three axis labels in this example belong to the drawing. Supply the three continuous duplex strands in their drawn cyclic order. A different design can use different labels. A NASolve duplex layout carries its axes and needs the original sequence file identified by that layout when prompted. The target order can use FASTA or `CHAIN=SEQUENCE` records. Use the sample's sequence or order record when assigning the centre start. A sequence inferred solely from a model is a hypothesis about the sample.

You can omit the map and both column labels for an initial coordinate check. For a map, use signed difference coefficients in the same crystal frame. Record how its amplitudes, phases and free reflections were handled. The column names identify the map type but cannot certify the reflections used to calculate or train it. The direct Fourier option samples occupied P atoms at their written coordinates. Other local probes use the interpolated map.

## Read the first decision

Open `strand-review/doctor.json`. If the incoming model supports a complete assignment and you supplied a map, open `strand-review/register-review/index.html` to rotate the strands and inspect each proposed junction.

| Observation | Returned action | What to inspect |
| --- | --- | --- |
| The coordinate inventory differs from the design | `CHECK_ASU_COVERAGE` | Reconcile missing sites, extra copies and required crystallographic images. |
| Physical segment lengths differ from the design, or an internal O3′–P step is missing or outside 1.2–2.1 Å | `REVIEW_BACKBONE_PATHS` | Follow the 5′→3′ paths through the crystal and check the six intended crossovers. A repeated author-chain name may cover several polymer segments. |
| The seven complete paths have the right lengths but fail sequence assignment | `RETHREAD_SEQUENCE` | Reassign the target bases on the matched sugar positions. A phosphate peak alone gives little information about the base letter. |
| A physical segment has a phosphate at the proposed 5′ OH or lacks its O5′ | `REVIEW_TERMINAL_CHEMISTRY` | Consult the end chemistry authority. Use an explicit registered ledger for a phosphorylated end. |
| Symmetry permits several source chains or linear starts | `RESOLVE_CHAIN_REGISTER` | Supply the independently established author-chain or centre-start assignment. |
| A proposed centre cut removes the flagged P, preserves the bases and exchanges just one ordinary centre link | `TEST_LOCAL_CENTRE_CUT` | Open the new site, restore the old bridge, and measure both before refinement. |
| The same flagged P would disappear only with other changes to bases or crossovers | `REBUILD_COUPLED_REGISTER` | Examine the new partners, oxygen spans, competing sticky interfaces and crystal mates. |

An ordered centre change remains an available comparison even when its phosphate has weak density. A flagged phosphorus that stays internal in every tested register instead calls for an inspection of the surrounding trace and displacement parameters. A displaced positive lobe points to an alternative local position. With no flag or order change, the program keeps the current register. Check the separate `sticky_end_inspection` for each seed. It gives the partner, image and range of the intended heavy-atom contacts, including how many fall below 2.2 Å. A complete sequence can still have two colliding tips or an open end interface. Known phosphate perturbations in different crystals show that the same contour can detect many or none.

## Try a child and return to the parent

Each feasible cyclic assignment gets a completely resequenced B40 seed. The packet records the source and target bases, added and removed directed bonds, exact end chemistry and sugar positions. Assignments with identical base, phosphate and bond inventories on the same physical sites count as one trial. The optional `--include-reversed` also previews the three reversed rod assignments on the existing rigid placements. An upside-down rigid-body pose requires its own placement and crystal-packing check.

The decision ranks local supported cuts ahead of changes requiring new crossover partners. It preserves the unchanged coordinates as the common parent of every trial. For a supported single centre recut, pass the constructor output and the target-specific force policy to the Phenix receiver. It measures the returned coordinates and reopens them in a fresh native interpretation. The geometry input and force policy must describe the same ordered target. [Prepare those force inputs and interpret the return](centre-recut-recovery.md).

```bash
nasolve-register-recover strand-review/construction/construction.json \
  --geometry-phil geometry.eff --force-policy policy.json \
  --phenix-python /path/to/phenix.python --out recovered

nasolve-register-doctor followup strand-review/register-review/packet.json \
  --recovery recovered/recovery.json --out followup.json
```

A geometry pass advances that specific seed to a matched refinement comparison. A measured failure advances to the next independently supported trial using the original parent. An untested child stays untested. With conflicting results for the same physical assignment, inspect both returns. Each calculation of the decision checks the original model, map, target orders, previews, seed files and the supplied written coordinates against their fingerprints.

The output schemas are `nasolve.register-doctor/1` and `nasolve.register-triage/1`. The latter is also written as `repair-decision.json` by `nasolve-nick-register`. Older complete `nasolve.nick-register/1` packets can be read through `followup`. Each invocation keeps the input coordinates intact and writes to a new destination.

## Where this fits in a solve

Run the assessment after placing the duplexes and again on a candidate reconstruction. It currently handles complete seven-strand canonical DNA triangles with one cyclic centre and seven proposed 5′ OHs on the standard-input path. A partial asymmetric unit, an interior break and a phosphorylated design each require the corresponding preparation or explicit chemistry. The initial backbone check measures the deposited coordinate segments and adjacent distances. A final native geometry file can also describe covalent bonds across segment boundaries, which a coordinate-only check cannot identify.

A completed 899 control followed the local-cut decision through an actual restored phosphodiester bond while retaining all sugar positions. A separate historical reconstruction on 789 contained seven author chains after manual stitching but still had nine physical segments. The two observations need different interventions. The numerical fit is reviewed alongside the experimental phases, chemical contacts and the written model before the crystallographer decides whether to proceed to deposition.

The full-auto campaign currently needs a search model before its normal MR and refinement stages. A standard drawing can separately supply duplex search parts. A qualifying Phaser placement and a complete, registered strand model are separate handoffs in this workflow. [Full-auto campaign](campaign-full-auto.md) · [Design and constructor inputs](fixed-track-ledger.md#construct-from-standard-inputs) · [Signed phosphate comparison](nick-register.md)
