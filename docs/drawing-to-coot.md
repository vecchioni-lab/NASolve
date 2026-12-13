# From a NAPrep drawing to a model in Coot

A drawing determines which bases should pair and which phosphates should connect the duplexes. Phaser can place three duplexes with those connections tens of ångströms apart. NASolve can detect that failure, build a connected molecule from the ordered drawing and try it on the same crystal. Its written coordinates, crystal contacts and measured diffraction determine the next step.

## Start a two-crystal experiment

Export the pair register with NAPrep. Supply the linear oligos for each crystal, including the centre strand in its physical 5′→3′ order. The collection manifest names the three duplex axes, end chemistry, amplitude and uncertainty columns, original Free R column and test value. Use separate rows for competing centre orders when the mounted sample is uncertain. Keep the processed dataset folder for PostMR. [Manifest format and example](pre-mr-models.md#prepare-drawing-based-searches-for-several-crystals)

The observation file supplies the search setting. For the paired 899 test, the laboratory supplied a reviewed P6₅ selection from processing files with P6 headers, preserving signed indices, measurements and original flags on the retained rows. Changing the setting or its allowed reflections is an upstream experimental choice. [Working-reflection selection](pre-mr-models.md#search-only-the-declared-space-group)

```sh
naprep pairs PROJECT DESIGN DRAWING.pptx --triangle --out pairs.json
nasolve campaign premr collection.json --out campaign-001 \
  --build-whole-on-fallback --review-ranks
```

Coot builds the duplexes. Phaser receives each crystal's working reflections. If there is no placement, final packing rejects every solution, or every fully measured rank has an out-of-range crossover, the requested fallback constructs an unplaced whole molecule. The disconnected rank supplies the reason to try again. The original drawing and ordered strands supply the new body.

```sh
nasolve campaign premr campaign-001 --max-new-searches 0 --review-ranks
```

This reopens the saved results. For a manifest run, read `campaign-001/placements/progress.json` and the printed rank-review paths relative to `placements/`. Each rank identifies its native packet, model, maps, crossovers and next decision. A geometry hold, unverified process or incomplete model has its own reason. A timeout requires an explicit retry. The ordinary dataset commands `nasolve campaign plan` and `run` still expect an initial search model.

When the crystal may contain one molecular third, use `--max-new-searches 0`
on the initial command. In `prepared/batch.json`, each row’s `design_repeat`
compares the verified arms and physical oligos. An eligible row supplies the
representative size, the three centre occurrences and commands to prepare a
separate working-data search once experimental ASU content supports that choice.

## Revisit a held crystal when a neighbour becomes available

A completed drawing pass checks for a reviewed model in the local donor library.
Reopen the same campaign when a neighbour is added. The report names the source
and recipient, their physical oligo orders and any required rethreading. The
next search uses the recipient's own working reflections. Every earlier
placement and its stopping reason remain available.

```sh
nasolve campaign premr campaign-001 --max-new-searches 0 --birch-library BIRCH
nasolve campaign premr campaign-001 --max-new-searches 0 --no-private-donors
nasolve configure private-donors off
```

The second command pauses both lookup and contribution for that campaign.
The third pauses them for this user across campaigns, including campaigns
explicitly enabled for local donors. Use `nasolve configure private-donors status`
to check the personal setting. Use `on` to allow participating campaigns again.
Earlier receipts remain private records of work already done. [Library locations, review records and prior trials](pre-mr-models.md#prepare-drawing-based-searches-for-several-crystals)

For an ordinary dataset campaign, `nasolve campaign status ROOT --json` lists
selected numerical checkpoints and the recipients that still need work after
the batch finishes. Each proposed source retains its inspection status and
each recipient keeps its original run. The ordinary report is read-only.
Use `nasolve campaign run ROOT --no-private-donors` to pause it for that
campaign. [Ordinary campaign decisions](campaign-execution.md)

### Compare the duplexes before transferring a bend

Read each helical strand from 5′ to 3′. Record its full length in nucleotides,
the paired bases before, between and after the crossovers, and the terminal
overhangs. Compare corresponding arms in the full molecule. A crystallographic
threefold can generate three copies of one measured arm. In P1, report the
three arms individually. Keep the molecular repeat, crystal setting and number
of molecules in the asymmetric unit as separate observations. When comparing
cell dimensions, express both cells in a common setting.

| Design or structure | Helical strand length | Paired tracts along the helix |
| --- | --- | --- |
| 3T16, 3T17, 3T18 | 31 nt on each arm | 7/16/6, 6/17/6 and 5/18/6 respectively |
| A2T7 in P1 (7U3O) | 21/21/21 nt | 6/7/6 on each arm |
| 9ZYW in P1 | 20/21/22 nt | 5/7/6, 6/7/6 and 6/7/7 respectively |

Each row includes a two-nucleotide 5′ overhang in the helical strand length.
For example, the 31-mer in 3T17 contributes 29 internal pairs. Moving one
pair across the crossover gives the 3T18 register while preserving the length.
Compare the measured duplex curves over the same registered sites and with
the same fitting window. If only a segment corresponds, use it as a partial
shape hypothesis and build the remaining sites from the recipient drawing.
The current Birch shortlist flags rethreading for review. Comparing arm sizes,
crossover positions and bends is an operator step. [Measured donor examples](pre-mr-models.md#choosing-a-duplex-and-testing-a-bend)

## Choose an operation from the written evidence

| Observation | Supported next step |
| --- | --- |
| One repeat accounts for the asymmetric unit, with three equivalent arm sequences and pair registers | Search one repeat. Expand the actual crystal images and check all six crossover spans. Count physical centre openings separately from equivalent descriptions of the cut. Turning the molecule onto its opposite face changes its crystal placement. |
| The duplexes are present but the drawn O3′ and P atoms are far apart | Inspect the actual crystal images and directed crossover ports. Try the prespecified whole body or an independently supported alternative placement. |
| Two strand lengths disagree with the order | Compare directed terminal blocks and their possible lattice translations. Rethread an eligible proposal and test whether local sugar and phosphate movement restores the attachments. Inspect the rest of the molecule after repair. |
| The lengths agree but the linear sequence or 5′ chemistry differs | Test the ordered register. An unchanged sugar trace can retain a phosphate at the new 5′ end or lack a bond across the old opening. |
| Negative difference density covers a modeled P | Inspect the sugar flanks, a possible positive lobe and the candidate cuts. Compare a recut with its parent when the drawing permits the cut. Record the map type and test-reflection exposure. |
| Bonds pass, but sticky interfaces stay open or diffraction fits poorly | Return to the placement hypotheses. Measure both bases of a sticky interface under one proper crystal image. Keep the completed run for comparison. |

For 3T16 and 3T18, the measured asymmetric unit contains 62 nucleotides. A complete triangle contains 186. Use the repeat route with the prepared parts for that crystal and read the generator report before expanding a pose. [Repeat preparation and placement](pre-mr-models.md#triangle-drawings-and-an-averaged-centre-nick)

```sh
nasolve premr repeat --parts PARTS --centre G --out design-repeat.json
nasolve premr prepare --parts PARTS --asu-repeat design-repeat.json \
  --observed-mtz original.mtz --free-label FreeR_flag --test-flag-value 0 --out repeat-trial
nasolve premr run repeat-trial
nasolve premr pose repeat-trial --run 1 --rank 1 --repeat-orbits --out crossings.json
```

## Carry a complete rank into refinement

In the ordered 8N example, three straight duplexes gave TFZ 7.5. Bending
each registered arm by 35° and running the same Phaser settings on the same
1,881 working reflections gave TFZ 12.6. All three duplexes were present.
Even after selecting coherent crystal images, the six intended O3′–P joins
spanned 41.61–50.41 Å. The closest periodic heavy atoms lay 0.312 Å apart.
These measurements keep the bent pose on the list of failed connections.
[Prepare a registered bend and measure its written pose](pre-mr-models.md#bend-one-physical-drawing-arm)

Use the handoff command printed for the chosen rank with its matching processed dataset and actual amplitude and flag labels. `TRIAL` below is the verified native packet for that model. Use the receiving run path printed by the handoff. Ordinary PostMR checks its MR disposition. [PreMR handoff and PostMR](pre-mr-models.md)

```sh
nasolve premr handoff TRIAL --run 1 --rank 1 --dataset DATASET \
  --amplitudes F SIGF --free-label FreeR_flag --test-flag-value 0
nasolve postmr DATASET/AutoMR/run_NNN --restraint-scope all
```

For an admitted full model, use the unchanged-register construction from its strand review. The receiver checks the amplitudes, intensities and integer flags against their common processing source. ReadySet supplies the chemical targets. The drawing supplies the duplex relationships. For 899 it specifies 57 pairs and 113 same-duplex stacks. Each crossover contributes a covalent link. [Four-cycle method and writer checks](centre-recut-diffraction.md#follow-one-accepted-postmr-placement)

```sh
nasolve-register-refine prepare-rank CONSTRUCTION/construction.json \
  --postmr DATASET/AutoMR/run_NNN/PostMR/report.json \
  --observations original-I.mtz --intensities IMEAN SIGIMEAN \
  --free-label FreeR_flag --test-flag-value 0 --processing-mtz original-processing.mtz \
  --phenix-ready-set /path/to/phenix.ready_set --out rank-input
nasolve-register-refine run rank-input/packet.json --phenix /path/to/phenix --out rank-run
nasolve-register-refine inspect rank-run --ends-from CONSTRUCTION/construction.json --out rank-readback
```

Open the final native coordinate writer and its own map MTZ in Coot.

```sh
coot --pdb rank-run/rank/native/refined_001.pdb --auto rank-run/rank/native/refined_001.mtz
```

Compare the starting and final end contacts under the reported images. Check the native bond table, covalent outliers and selected working and Free reflections. To investigate a phosphate, supply a signed difference map in the model's crystal frame. Substitute the actual native columns for the example below.

```sh
nasolve-register-doctor assess refined.cif pairs.json ordered.fa --axes B D F \
  --map refined.mtz --amplitude FOFCWT --phase PHFOFCWT --p-sampling fourier --out strand-review
nasolve-register-doctor verify-bonds refined.cif ordered.fa refined_final.geo --out written-bonds.json
```

The doctor keeps the parent and each tested child. A failed local chemical trial can return the fixed-track comparison to an eligible alternative. Terminal transfers have separate `path-seed` and `path-recover` commands. [Recut decisions and chemical recovery](register-doctor.md)

Open sticky interfaces also occur in deposited structures. The same geometry readback flags two of the three interfaces in 9ZYW and finds compatible contacts at all three in 7U3O. Use that flag together with the measured diffraction fit, crossover distances and density when deciding whether to revisit placement. [Crystal-contact review](pre-mr-models.md#run-and-resume-a-drawing-campaign)

## What the tested cases establish

| Case | Observed outcome |
| --- | --- |
| 899-8N, ordered centre | The independent duplexes placed far from their crossing partners. The connected fallback retained its covalent graph, but ordinary handoff classified the rank as `MR_FAILED` and PostMR stopped. The centre recut prepared for Coot inspection comes from a separate, donor-informed placement. |
| 899-8N, measured 9N neighbour | The manually solved 9N DNA placed on 8N working data at TFZ 19.9. All 119 links survived, while six named phosphate oxygen orders and the sticky interfaces required review. The later recipient-specific G10 reconstruction reached Rwork/Rfree .2063/.2531 on a previously inspected test set. |
| 899-9N, alternative centre order | The whole model reached ordinary PostMR and finished four native cycles. Its bonds survived, while the diffraction fit remained poor and all three sticky interfaces remained open. |
| 3T16 and 3T18 | Both repeat searches produced written placements. Symmetry expansion retained the within-arm links. Neither finite threefold sense closed all intended crossover bonds. |
| 17177 manual controls | The pre-Coot drawing and coordinates recovered two translated terminal blocks in a known repair. The reconstructed junction still differed from the saved human trace. In another solve all strand lengths agreed, yet moving a strand's 5′ end left an intended bond absent from the native table. |

These cases qualify construction, conditional retries and diagnostic refinement. A fully automatic route to a deposition candidate remains open. A crystallographer reviews the density, sample identity and unresolved crystal contacts before requesting official validation. [Local deposition checks](pdb-deposition.md)
