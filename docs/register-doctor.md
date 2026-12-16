# Decide when a placed duplex needs to be recut

Start with the placed coordinates, the drawing and the linear oligos used for the sample. The drawing supplies the target strand lengths, base identities and directed junctions. A signed difference map can then show which of the chemically possible cuts would remove an occupied phosphate at a density trough.

```bash
nasolve-register-doctor assess placed.cif pair-register.json ordered.fa \
  --axes B D F --map signed.mtz --amplitude FOFCWT --phase PHFOFCWT \
  --p-sampling fourier --out strand-review
```

The three axis labels in this example belong to the drawing. Supply the three continuous duplex strands in their drawn cyclic order. A different design can use different labels. A NASolve duplex layout carries its axes and needs the original sequence file identified by that layout when prompted. The target order can use FASTA or `CHAIN=SEQUENCE` records. Use the sample's sequence or order record when assigning the centre start. A sequence inferred solely from a model is a hypothesis about the sample.

You can omit the map and both column labels for an initial coordinate check. For a map, use signed difference coefficients in the same crystal frame. Record how its amplitudes, phases and free reflections were handled. The column names identify the map type but cannot certify the reflections used to calculate or train it. The direct Fourier option samples occupied P atoms at their written coordinates. Other local probes use the interpolated map.

When `doctor.json` records a construction, `nasolve-register-construct
--current strand-review --rotate 120` makes a separate coordinate seed.
[Compare 120° and 240°](fixed-track-ledger.md#rotate-a-saved-assignment)
on the original sugar sites. The Doctor decision stays unchanged.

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

For a verified one-arm repeat, first distinguish an incomplete view from
an interrupted backbone. With the numbered search, [follow the crystal
images](pre-mr-models.md#follow-the-strands-across-three-crystal-images),
expand the chosen generator and [review the full molecule](pre-mr-models.md#review-a-placed-repeat-after-editing).
In the 3T18 example the raw arm had 62 of 186 sites. Both the expanded
molecule and the edited trial had 186 sites and six broken steps. The
first assessment returned `CHECK_ASU_COVERAGE`. Both complete views
returned `REVIEW_BACKBONE_PATHS` with `REVIEW_INTERRUPTED_PATHS`.
These are completed inspections. Read the JSON action even on exit 0.
None provided the registered packet needed by `followup`.

## Review a paused campaign

Use this route for **one nonstandard seven-strand DNA placement**. Plan with
a separate order file and [pause after Phaser](campaign-full-auto.md#review-one-dataset).
Check `PAUSED` and `next_stage = postmr` in campaign status. Open
`report.json` under the printed run and check `stage = phaser` and
`status = MR_SUCCESS`. A missing model, a
different crystal setting or `MR_REVIEW` needs investigation first.

Use the [NAPrep triangle pair register](drawing-to-coot.md#check-the-triangle-exporter)
as `drawing.json`. It supplies the drawing numbers and duplex axes.
In the 899 example the search model starts its centre strand at drawing
site G19. A second oligo order starts at G2. Replace these choices and the
three drawing axes with yours. Keep both orders in physical 5′ to 3′ order.
For a single order omit `--compare-order` and `--strand-start`. Use
`--accept-issue duplicate-label` only if you verified that drawing warning.

```sh
nasolve-register-doctor campaign ROOT CASE drawing.json --axes B D F \
  --source-strand-start G=19 --compare-order 9N2-order2.fa --strand-start G=2 \
  --out END_REVIEW
```

Open `END_REVIEW/doctor.json`. The reader checks the recorded order, model,
reflections, crystal frame and Phaser outputs. It samples the saved
`DELFWT/PHDELWT` map directly. Ordinary MR can expose test data. Check
the sticky ends in the register review before following a local suggestion.
**Six tips checked and zero candidate interfaces within 20 Å** means
revisit placement. An internal phosphate dip alone cannot locate the cut.

For an explicit geometry experiment, repeat the command in a **fresh**
folder, replacing `--out END_REVIEW` with `--try-join PHENIX --out JOIN_REVIEW`.
`PHENIX` is the installation directory. This runs ReadySet and
[local recovery](centre-recut-recovery.md) only for a proposed single
centre bridge matching the supplied order and seed, with no rod rotation,
base change or new crossover. Read `recovered/recovery.json` and, for a
tested return, `followup.json`. The diagnostic seeds use canonical DNA.
Keep the original model for metals, alternate states and displacement
parameters. This command leaves the campaign paused. The result is a
geometry trial only. There is no selection or diffraction fit.

**Reading the 899 pause.** With the verified duplicate-label warning
accepted, both cuts and all three arm assignments were measured. The
zero-turn G2 trial restored drawing G18→19 at 1.607 Å. The optimizer hit
400 iterations. `WRITTEN_GEOMETRY_PASS` describes the written checks.
The closest intended sticky contact was still 27.65 Å away. A clear
clash screen here reflects a lack of neighbours. Revisit placement even
if `followup.json` suggests `COMPARE_MATCHED_REFINEMENT`.

## Try a child and return to the parent

Use [the fixed-site comparison](fixed-track-register.md#compare-all-three-assignments)
to inspect all three paths or protect an occupied site. Take the saved
JSON to [the seed writer](fixed-track-register.md#use-a-reviewed-comparison)
when testing a specific shift. The doctor generates its own trials.
For [unequal arms](campaign-model-roadmap.md#rotate-the-strand-assignment-on-fixed-sites)
the fixed-site check reports unavailable slots. Repartitioning the
entire motif remains open.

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

## When two strand lengths disagree

A model can have every apparent P–O bond and still attach five nucleotides to the wrong strand. The usual `assess` command checks the measured 5′→3′ paths against the linear order. When one strand has excess residues and another lacks the same number, it writes `terminal-paths.json` and returns `REVIEW_TERMINAL_TRANSFERS`. Matching drawing and author chain names are an explicit hypothesis in the report. Supply `--chain DRAWING=AUTHOR` for different labels. Interrupted source segments, incomplete coverage and more complicated length imbalances return to the corresponding review step.

All four terminal transfers preserve the direction of the block. Each is tested alone and with every possible end-to-end recut of one other strand whose original length is correct. Every candidate retains the complete material. For each new join the shorter companion block, or the entire transferred block, moves in one proper crystal image chosen by its O3′–O5′ chord. The second-best operator is retained. The drawing independently supplies paired sugars. The program ranks routes by the mean absolute difference between their shortest periodic C1′ separations and a 10.5 Å reference, then by the worst new chord error against 2.6 Å and the number of base changes. Its Pareto list identifies candidates that survive all three comparisons. Small score differences and ties require inspection. The method's explicit comparison budget can be raised with `--max-path-comparisons`.

The leading route includes one original author address and full symmetry operation for every target nucleotide, both original and relocated sugar coordinates, the base to rethread and the measured phosphate inventory. Pair separations measured in that written frame accompany the independently minimized periodic pair errors. The latter alone cannot identify an image. Examine the oxygen chord and the actual distance to any existing P at each new join. The program also identifies literal mismatches between a physical order and its named pair runs. A mismatch can still supply a positional hypothesis in a physical duplex layout. The standard chemical constructor continues to require complementary sequence at those pairs. Preserve the parent until a separately written child establishes the intended bonds, packing and agreement with the observations.

In a retrospective 188-site example, the earlier model had all 181 adjacent bonds and residuals of 0.155/0.189. Both five-site moves were still indicated. The historical Coot save agreed on the original address and image at 184 of 185 traceable sugars, including eight of the ten moved sites. One moved site differed and one could not be traced uniquely. A 7.35 Å proposed oxygen span still needed local rebuilding. A second 166-site case had all seven target lengths already. The distinguishing signal there was a circularly shifted centre order. After the human recut the subsequent native refinements still omitted one intended bond.

### Build and compare a proposed transfer

```bash
nasolve-register-doctor path-seed strand-review/doctor.json --out terminal-trial
```

The command replays the saved parent, drawing, ordered strands and original candidate enumeration. It uses the unique leading candidate by default. Supply `--candidate ID` from `terminal-paths.json` to write a sibling trial from the same measured parent. A tie requires an explicit ID. Each trial has its own output directory.

Open `terminal-trial/rethreaded.cif` with `path-seed.json`. The mmCIF places each measured sugar in the recorded crystal image, substitutes the ordered bases using measured templates, and reconstructs the phosphate groups at the new joins. All proposed strands have the drawing’s declared 5′ OH, occupancy one and isotropic B of 40 Å². The receipt identifies the source of each carried base and measures the new O3′–P bond plus the C3′–O3′ and C5′–O5′ attachments on either side. It compares each attachment with the observed range in the parent, allowing 0.001 Å for coordinate rounding.

In the 188-site example, the two new P atoms were enclosed, yet one junction had 2.51 and 3.04 Å sugar-to-oxygen bonds. Geometry refinement with 88 nearby sugar and phosphate atoms movable brought those attachments to 1.44 and 1.43 Å. The written model still had a 0.26 Å clash between noncomplementary guanines elsewhere. Its two junction sugars lay 5.10 and 3.61 Å from the consumed human trace. This trial belongs in local and whole-model review before a diffraction run.

## Check what refinement actually bonded

Start with `nasolve guide --route bonds`. The standalone check needs Gemmi
from the `topology` or `topology-fit` installation extra. Use the evidence
that belongs to your model.

| What you have | What to check |
| --- | --- |
| A standalone seven-strand DNA refinement | Use the final PDB or mmCIF, ordered strands and the same writer’s final GEO in the example below. |
| A registered run with a named refinement child | Use `nasolve cif-doctor assess --run AUTO_RUN --checkpoint CHILD --refined-links --json`. Inspect `preflight_links`, `refined_links`, `dictionary_status` and overall `status`. A missing stage or `OBSERVED` cannot confirm a checked comparison. Matching links can coexist with a dictionary review. |
| A written prepared-source refinement | Use [prepared review](prepared-source-review.md#inspect-the-written-pairs) to check the declared pair images and deviations. Covalent geometry needs separate evidence. |
| A geometry observer receipt, an inspection expansion or a PostMR preparation alone | Retain the record for its own question. A standalone final bond check still needs the matching main covalent geometry table. |

**Keep the output on a review exit.** A successful registered refinement
can return exit 2 from CIF Doctor. In an archived example the final table
contained 81 rows and the dictionary passed. The checked preparation and
its preflight table were missing, so the final rows were `OBSERVED` and
the overall decision was `UNASSESSED`. A finished refinement alone
cannot establish which restraints survived.

With `--out`, the standalone check prints the decision and the count,
including the first missing link when available. Without `--out`, standard
output remains JSON. Read the decision even on exit 0. Resolve
`REVIEW_UNREGISTERED_GRAPH` with the original order and chain assignments,
`REVIEW_NATIVE_GRAPH` by inspecting the actual edges and sequence, and
`REVIEW_NATIVE_PROVENANCE` by matching the final files and the table origin.
`CONFIRMED_WRITTEN_BACKBONE` establishes the directed bonds only. Local
chemistry, density, movement and crystal contacts still need review.

```sh
nasolve-register-doctor verify-bonds refined.pdb ordered.fa refined_final.geo --out native-bonds.json
```

Use the coordinate file and geometry table from the same refinement. The command reads PDB or mmCIF coordinates, the linear ordered strands, and every row of the native main bond table. It compares the directed O3′→P atom identities in that table with each intended strand, including adjacent nucleotides separated by a TER in the coordinate file. Supply `--chain DRAWING=AUTHOR` for a known assignment. Unique exact sequences can identify renamed strands. If the lengths and assignments cannot be reconciled, the command still reports which bonds are present along the written author paths and labels the assignment unresolved.

For each expected step the JSON gives the original author addresses, its measured coordinate distance and, when present, its printed distance. User-supplied distances and bonds to crystal images are reported separately. A modern geometry file that identifies its covalent section can confirm the written backbone when the atom identities, order and distances agree. The legacy `Bond restraints` heading establishes membership in the main table but does not identify the origin of each term. Some archival GEO distances also differ from the paired final coordinates. Both facts remain visible. The current reader requires labels representable in Phenix’s fixed-column `pdb=` geometry format, and one occupied backbone conformer per position. A completed review writes a decision with exit 0, including when the model needs repair.

In a 789 refinement two plausible junctions crossed TER boundaries at 1.605 and 1.620 Å. The consuming native bond table omitted both and the final writer opened them to 3.323 and 3.197 Å. In a separate 889 save an A3→A4 join stretched to 2.302 Å, stayed in the bond table and recovered to 1.612 Å. These outcomes give different next actions: repair the missing graph edges in the former, inspect the existing bond and local adjustments in the latter.

## Where this fits in a solve

Run the assessment after placing the duplexes and again on a candidate reconstruction. It currently handles complete seven-strand canonical DNA triangles with one cyclic centre and seven proposed 5′ OHs on the standard-input path. A partial asymmetric unit, an interior break and a phosphorylated design each require the corresponding preparation or explicit chemistry. The initial backbone check measures the deposited coordinate segments and adjacent distances. A final native geometry file can also describe covalent bonds across segment boundaries, which a coordinate-only check cannot identify.

A completed 899 control followed the local-cut decision through an actual restored phosphodiester bond while retaining all sugar positions. A separate historical reconstruction on 789 contained seven author chains after manual stitching but still had nine physical segments. The two observations need different interventions. The numerical fit is reviewed alongside the experimental phases, chemical contacts and the written model before the crystallographer decides whether to proceed to deposition.

The drawing campaign can invoke this assessment for its written ranks with `--review-ranks`. The original manifest supplies the axes, design and ordered material. Later signed-map and recut comparisons take the specific refined model and map selected for inspection. [Drawing-to-Coot walkthrough](drawing-to-coot.md) · [Signed phosphate comparison](nick-register.md)

## Test the chemistry of a terminal transfer

Keep the complete directory produced by `path-seed`. Give its receipt and an installed Phenix Python to the recovery command. Choose a new output directory for each trial.

```bash
nasolve-register-doctor path-recover terminal-trial/path-seed.json \
  --phenix-python /path/to/phenix.python --release-local-sugars \
  --timeout 360 --out terminal-geometry
```

The command replays the source assessment and seed before running Phenix. It uses the crystal cell, canonical DNA, and 5′ hydroxyls recorded by the seed. At each changed join it first moves O3′, P, OP1, OP2 and O5′, with all sugar carbons fixed. One geometry macrocycle permits up to 300 iterations. If a C3′–O3′, O3′–P, P–O5′ or O5′–C5′ bond at a new join still exceeds four native standard deviations, `--release-local-sugars` permits a second trial from the same seed. Its one macrocycle permits up to 400 iterations. Sugar and phosphate atoms of both junction residues and one flanking nucleotide on each side can move. The bases stay fixed. Both trials use stock monomer geometry and nonbonded interactions. They use zero diffraction observations and impose zero drawn pair restraints.

Read `terminal-geometry/recovery.json` first. Each completed stage has a coordinate file, its PHIL and a readback listing the exact movers, fresh native bond graph, phosphate orders, sugar stereochemistry, covalent outliers and short contacts. A measured hold returns exit code 2 and retains the measured model. Consult `reason` and `native.log` for an untested or interrupted trial. The timeout covers both native stages together. A clean geometry result supports chemical review. The command leaves the seed intact and never adopts the trial.
