# From a NAPrep drawing to a model in Coot

A good placement can reveal the triangle while leaving the proposed
strand connections tens of ångströms apart. Keep the placed duplexes
for reconstruction. The drawing gives a second way forward through
an independently built whole molecule. Compare the two routes on
connectivity, crystal contacts, density and matched refinement.
[Command index](#find-the-next-command)

**Choose your starting point.** Use `nasolve guide --route drawing`
to build an initial model or `nasolve guide --route campaign` for a
collection of drawings. With an independent model, use
[the full-auto recipe](campaign-full-auto.md#review-one-dataset).
If that campaign is already paused after Phaser, go straight to
[the placement review](register-doctor.md#review-a-paused-campaign).

## Check the triangle exporter

Run `naprep pairs --help` in the NAPrep environment. Look for
`--triangle`. Two builds report 0.3.0. The tagged `v0.3.0` exports
ordinary pairs but lacks this option. The earlier `scaffold-pairs`
command has a different handoff. If the option is missing, install
the tested NAPrep revision below in a fresh environment. It requires
Python 3.11 or later and access to the NAPrep repository.

```sh
python -m pip install 'git+https://github.com/kjw378/NAPrep.git@c6d4acaf7b95f0fa6dc47b294945c8fbd1006268'
```

For a triangle, check that `pairs.json` records `naprep.pair-register/2`
under `schema` and `tensegrity_triangle` under `motif`. Export again
from the drawing if either is missing. Keep the file with the ordered
strands when switching to the NASolve environment.

**A general duplex can still use v1.** In the two 899 controls with
explicit starts, both formats gave the same 57 pairs and strand order.
Only the triangle export led NASolve to record `drawing.triangle_register`
in `layout.json`. An empty `equivalent_starts` means the review found
no equivalent starts. A missing `triangle_register` means that review
did not run.

## Start a two-crystal experiment

Export the pair register with NAPrep. Supply the linear oligos for each crystal, including the centre strand in its physical 5′→3′ order. The collection manifest names the three duplex axes, end chemistry, amplitude and uncertainty columns, original Free R column and test value. Use separate rows for competing centre orders when the mounted sample is uncertain. Keep the processed dataset folder for PostMR. [Manifest format and example](pre-mr-models.md#prepare-drawing-based-searches-for-several-crystals)

The observation file supplies the search setting. For the paired 899 test, the laboratory supplied a reviewed P6₅ selection from processing files with P6 headers, preserving signed indices, measurements and original flags on the retained rows. Changing the setting or its allowed reflections is an upstream experimental choice. [Working-reflection selection](pre-mr-models.md#search-only-the-declared-space-group)

If one molecular third may fill the ASU, add `--max-new-searches 0`
**before the first campaign search**. Read `design_repeat` in
`prepared/batch.json` for the three centre occurrences. Confirm crystal
contents independently. A compatible case prints a
[`prepare-repeat` command](pre-mr-models.md#prepare-one-repeat-from-a-saved-search)
that carries the checked work and flags into a separate unplaced folder.
Resuming the campaign keeps the full target.

The following example starts full-target searches. For preparation
only, add `--max-new-searches 0` to the campaign command. Coot still
builds the arms.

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

### Start from a transcribed design

For a seven-strand design such as megasym, the physical layout already
numbers each ordered oligo from its own 5′ end. Give the campaign the
[layout and centre in a batch row](pre-mr-models.md#prepare-drawing-based-searches-for-several-crystals).
For the slide 30 design the axes are B, F and G, with D at the centre.
Preparing a manifest with `--max-new-searches 0` still builds Coot duplexes
and selects the original working reflections. It launches no Phaser search.
Use `--build-whole-on-fallback` to request a connected alternative, or
declare an already reviewed assembly with `--whole-sibling ID DIRECTORY`
at setup. The whole model must match the ordered parts.

Preserve the end lengths from the design. Megasym has one-, two- and
three-base overhangs. The two-base contact check can only answer for a
supported interface. A successful construction leaves the other tip
geometries for separate inspection.

## Revisit a held crystal when a neighbour becomes available

A completed drawing pass checks for a reviewed model in the local donor library.
Reopen the same campaign when a neighbour is added. The report names the source
and recipient, their physical oligo orders and any required rethreading. The
next search, if you choose to run it, uses the recipient's own working reflections. Every earlier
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
Earlier receipts remain private records of work already done.
[How to share a local library and check a plain resume](pre-mr-models.md#consider-a-reviewed-model-from-another-crystal)

For an ordinary dataset campaign, `nasolve campaign status ROOT --json` lists
selected numerical checkpoints and the recipients that still need work after
the batch finishes. Each proposed source retains its inspection status and
each recipient keeps its original run. The ordinary report is read-only.
To pause local donor use without starting work, run
`nasolve configure private-donors off`, then check `nasolve campaign status ROOT --json`.
For a campaign-specific pause, add `--no-private-donors` only to a run you
already intend to start or resume. [Ordinary campaign decisions](campaign-execution.md)

If a new drawing campaign should use only specific reviewed originals,
[declare the allowed Birch donors and excluded families](birch-source-audit.md#restrict-a-new-drawing-campaign)
at creation. Preserve the audit, collection and campaign together. A
restricted run cannot silently add candidates from a private pool. Existing
campaigns keep the policy they started with.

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
A completed drawing campaign with eligible donors writes an offline arm chart
under `placements/donor-advice/`. The terminal gives its name and JSON gives
`private_donors.arm_report`. To compare two named designs directly, run
`nasolve premr templates TEMPLATE_COLLECTION --compare-arms 3T17 3T18 --html --out donor-arms.html`.
Check the centre cut, junction positions and measured bend windows before
choosing any transfer. [Reading the chart](pre-mr-models.md#compare-a-donor-and-recipient)
· [Measured donor examples](pre-mr-models.md#choosing-a-duplex-and-testing-a-bend)

## Choose an operation from the written evidence

| Observation | Supported next step |
| --- | --- |
| One repeat accounts for the asymmetric unit, with three equivalent arm sequences and pair registers | Search one repeat. Expand the actual crystal images and check all six crossover spans. Count physical centre openings separately from equivalent descriptions of the cut. Turning the molecule onto its opposite face changes its crystal placement. |
| The duplexes form a plausible triangle but the original crossover partners lie far apart | Retain a **tentative placement**. Test strand paths, symmetry images and a new sequence assignment at those sites. Keep the independent whole-body search as a control. |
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

When a measured example offers a local, uninterrupted match, [borrow
the shape](pre-mr-models.md#borrow-a-bend-from-a-measured-segment) into
the same drawing body. Keep the original arm as a control. [Compare the
two repeat searches](pre-mr-models.md#compare-two-repeat-searches) to
locate the junctions and separate overhang clashes from contacts wholly
inside the paired regions. Borrowing the 3T16 shape for 3T18 raised
the first-ranked LLG from 89 to 108. All six strand crossings at the
three junctions stayed open.
After `expand-repeat`, [review the complete molecule and any coordinate
edits](pre-mr-models.md#review-a-placed-repeat-after-editing). Save the
generator and its integer offsets with the packet. A [repair radius](pre-mr-models.md#could-a-local-repair-reach-with-the-bases-held)
can rule out a proposed local movement with C1′ fixed, even when P is
free. Check every step and the [bonds held by the chosen anchors](pre-mr-models.md#which-strain-would-a-fixed-model-retain)
before considering a reconstruction for refinement.

## Keep a tentative placement for reconstruction

Phaser can locate the duplexes before we know which strand runs along
each one. The gold lines in a placement view join the **original** drawing
addresses. Their lengths test that particular assignment. Save the rank,
map and arm transforms intact. This interpretation does not change a
numbered MR result or admit a fragment directly to PostMR.

**899-8N.** Coot built the three search duplexes from the drawing and the
ordered G10 strands. The [physical-arm constructor](pre-mr-models.md#bend-one-physical-drawing-arm)
turned each by +35° at azimuth 270°. The separate 8CS1 comparison supplied
no coordinates. On the same 1,881 working reflections the straight arms
gave TFZ/LLG 7.5/120 and the curved arms 12.6/210. An earlier circular-arc
method gave 12.9/197. Keep those methods distinct. The public bend still
leaves six original O3′–P spans of 41.61–50.41 Å.

Start with the least disruptive interpretation and keep its parent available.

1. **Trace physical sites.** Try one proper image per intact arm, all allowed
   arm assignments and polarity-preserving rail exchanges. Retain both
   author and recipient addresses. In 8N all 48 finite choices accounted
   for 126 sites and 57 pairs. Even the closest route left the six
   O3′–O5′ distances between 33.66 and 34.30 Å. These are oxygen spans,
   a different measurement from the O3′–P distances above.
2. **Check every new boundary.** Wrapping a strand through the lattice needs
   a supported continuation on each rail. A hypothetical axial offset of
   +15/+16/+16 on B/D/F shortened the six oxygen spans to 5.51–7.52 Å.
   It also opened three 12.07–14.54 Å breaks and required 102 base
   substitutions. None of the three arms met the repeat test. Retain that
   calculation only as an explanation of why six shorter spans can mislead.
3. **Rebuild only a supported path.** Reassign the ordered sequence before
   phasing. Preserve the paired cores, limiting changes to a declared
   junction window first. Record replaced bases separately from shifts of
   C1′ and ring frames. Inspect the seven ends, phosphate names and handedness,
   the actual native link table, base edges, angles and neighbouring copies.
   If the repair fails, return to the saved rank and try an independent
   supported path or the matched straight or whole-body control.
4. **Ask whether the repaired model fits.** Compare working-data density at
   both the removed and added sites, including the adjacent sugars. Then
   compare equally refined siblings on matched observations, original
   Free assignments and the same scale and restraint policy. Report Rwork
   and Rfree, missing rows and prior test exposure. Keep Free out of the
   recut search. In the four-cycle 7U3O control the nondeposited +2 register gave lower
   Rfree in both bands (.2626 vs .2670 full, .1688 vs .1791 low). The
   separately scored original intensities favoured the deposited register.
   The [eight-cycle comparison](a2t7-centre-register.md) follows the
   lowest P through all three assignments.

This is the decision sequence illustrated by the manual 899-9N reconstruction.
It remains an operator-guided test. The bent 8N rank has no qualifying
connected child or post-repair Rfree.

### Which parts of the bent placement can we keep?

A retrospective comparison with the donor-informed 899-8N inspection
model used one common polar origin, a proper crystal image per intact rod
and a one-to-one correspondence without wrapping the ends. At 31 of 57
pairs on the public bend, both C1′ sites lie within 3 Å of the reference.
Their rail and C1′→N1/N9 directions agree within 23°. Requiring the two
full sugar frames to agree within 30° leaves only 12 pairs. Fifty of the
62 matched nucleotides would change identity. Only one crossover has
both ends among the 31 pairs. None has both ends among the 12.

Keep the duplexes as tentative placement evidence. A proposed next test
uses weak positional and glycosidic direction guides, then rebuilds sugars
and phosphates and checks the entire graph. The comparison used a known
answer, so its selected windows cannot enter a blind test.

## Compare the three assignments before a recut

For a **complete seven-strand model**, use the campaign's additional
[rank review](pre-mr-models.md) or a [model-bound ledger](fixed-track-register.md#prepare-a-model-bound-ledger).
Select a nucleotide in the view and switch between 0°, 120° and 240°
to follow its identity, neighbours and end groups on the same physical
sites. A different face still needs a new placement.

For G19, start in the workflow's `placements/` directory. This example
writes only to a new sibling directory. Use the rank that was actually
written. The full campaign companion can be supplied in place of the
standalone comparison if the same inputs and protections apply.

```sh
(
  set -e
  rank=9N1-order19/whole/run_001/rank_001
  src="rank-reviews/v2/$rank/strand-review/construction"
  dst=../G19-check
  mkdir "$dst"
  set -- "$src/inputs/model/PHASER.1.pdb" "$src/ledger.json" "$src/inputs/target/target.txt" --centre-start 19
  nasolve-register-preview "$@" --cyclic --json --out "$dst/comparison.json"
  nasolve-register-preview "$@" --cyclic --html --out "$dst/arms.html"
  set -- "$@" --rod-shift 1 --comparison "$dst/comparison.json"
  nasolve-register-seed "$@" --out "$dst/test-120"
  nasolve-register-seed "$@" --inspect "$dst/test-120"
)
```

To protect drawing position G10, add `--protect G:10` to **both**
previews and use fresh output names. The [checked writer](fixed-track-register.md#use-a-reviewed-comparison)
then refuses both shifted choices. Without that protection both can be
written. Each replaces seven of 119 directed joins, including four strand
crossings at two of the three junctions. In both models the A7→A9 jump
gives a 1.613 Å O3′–P alongside a 4.262 Å C3′–O3′ and a 3.672 Å
O5′–C5′. The affected crossing is E7→E8 at 120° and C7→C8 at 240°.
Hold both. Only the
unchanged construction reaches the existing rank receiver.

**Controls.** Compare both rail lengths and the crossover partitions
before reusing an arm. For 3T16 and 3T18 each expanded threefold model
gives three distinct cuts, equivalent only if one ignores the centre
opening. The P1 controls differ. 7U3O has three 21-site arms and retains
its terminal phosphate as the cut moves. 9ZYW has 20, 21 and 22. Each
shifted reading lacks four sites and stops before writing a model.
The [public P1 walkthrough](p1-register-walkthrough.md) reproduces these
cases using author numbering and the deposited map coefficients.

## Decide whether a phosphate marks a cut

For the donor-informed 8N parent, the original work map at drawing G10 P
read −5.79σ. Omitting only P/OP1/OP2 gave −2.36σ. Omitting the wider
three-residue region gave +2.03σ there. The ordered recut can keep every
base and all three junctions while exchanging G9→G10 for G26→G1. Drawing G10
becomes residue 1 of the written centre. At D2, D4 and D5 all tested
registers retain the incoming phosphate. Inspect the local trace and
scattering there. No missing P can be ranked by an occupied-site scan.

At −3σ the 7U3O working-coefficient control detected six of six added
terminal groups and five of seven 4 Å displacements. With test coefficients
included it detected four displacements. The corresponding 9ZYW working
maps detected none of seven additions or seven displacements. Record the
map, normalization, sampling method and measured atom. A coloured patch
can prompt a check, and absence of one cannot rule out a nick.

## Carry a complete rank into refinement

This example starts from the **separate connected 9N G19 rank**.
The curved 8N placement above still requires construction. Its closest
periodic heavy atoms are 0.312 Å apart.

Use the printed handoff for the chosen rank. Here `TRIAL` is the verified
packet. `DATASET` is a separate receiving folder for the same experiment.
In this example it contains the exact **unplaced**, unmirrored body
`unplaced.pdb`, its chain-labelled physical order `target.fa`, the original
full flagged MTZ in the selected setting, one authentic processing
`Data_1*.cif` and `summary.html`. Keep a single unambiguous measurement
file in that folder. The working-only search MTZ lacks the held rows.
Missing processing metadata stopped the first G19 handoff before the
receiver allocated a run.

Save this as `DATASET/nasolve.txt`.

```ini
[automr]
mode = nonstandard
model = unplaced.pdb
sequence_file = target.fa
```

Use the real file name and column labels from that crystal. Here the
full table is `staraniso-alldata.mtz`. [PreMR handoff and PostMR](pre-mr-models.md)

```sh
nasolve premr verify TRIAL --run 1 --observed-mtz DATASET/staraniso-alldata.mtz
nasolve premr handoff TRIAL --run 1 --rank 1 --dataset DATASET \
  --amplitudes F SIGF --free-label FreeR_flag --test-flag-value 0
```

Read the result before continuing. The G19 case returned `MR_SUCCESS`.
The drawing-only 8N G10 case received a run number with `MR_FAILED` and
stopped there. For an accepted result use the printed run directory.

```sh
nasolve postmr DATASET/AutoMR/run_NNN --restraint-scope all
```

For the admitted rank, reopen its campaign assessment or create one
from that rank's exact placed model. The following command is specific to
the reviewed duplicate label in the 9N sheet. Use the actual drawing
and strand order for each sample. Accept an issue only after checking it.

```sh
nasolve-register-doctor assess TRIAL/searches/run_001/PHASER.1.pdb pairs.json 9N1-order19.fa \
  --axes B D F --source-strand-start G=19 --strand-start G=19 \
  --accept-issue duplicate-label --out strand-review
```

Read `strand-review/doctor.json`. The unchanged G19 result returned
`MEASURE_DIFFERENCE_MAP` and the construction below. If the assessment
requires a different register, follow the [recut decision](register-doctor.md)
before continuing. Use the exact matching successful PostMR output.
The receiver checks the amplitudes, intensities and integer flags against
their common processing source. In this G19 example PostMR skipped Coot
and ReadySet preserved the input rank unchanged. The drawing receiver
uses `--phenix-ready-set` to locate the canonical component dictionaries
for restraint construction.
The G19 PostMR preparation counts 119 adjacencies. The drawing receiver
uses 57 pairs and 113 same-duplex stacks, retaining all 119 covalent links
including both strand crossings at each of the three junctions.
[Four-cycle method and writer checks](centre-recut-diffraction.md#follow-one-accepted-postmr-placement)

```sh
nasolve-register-refine prepare-rank strand-review/construction/construction.json \
  --postmr DATASET/AutoMR/run_NNN/PostMR/report.json \
  --observations original-I.mtz --intensities IMEAN SIGIMEAN \
  --free-label FreeR_flag --test-flag-value 0 --processing-mtz original-processing.mtz \
  --phenix-ready-set /path/to/phenix.ready_set --out rank-input
nasolve-register-refine run rank-input/packet.json --phenix /path/to/phenix --out rank-run
nasolve-register-refine inspect rank-run --ends-from strand-review/construction/construction.json --out rank-readback
```

Open the final native coordinate writer and its own map MTZ in Coot.

```sh
coot --pdb rank-run/rank/native/refined_001.pdb --auto rank-run/rank/native/refined_001.mtz
```

Compare the starting and final end contacts under the reported images. Check the native bond table, covalent outliers and selected working and Free reflections. To investigate a phosphate, supply a signed difference map in the model's crystal frame. Substitute the actual native columns for the example below.

```sh
native=rank-run/rank/native
nasolve-register-doctor assess "$native/refined_001.pdb" pairs.json 9N1-order19.fa \
  --axes B D F --source-strand-start G=19 --strand-start G=19 --accept-issue duplicate-label \
  --map "$native/refined_001.mtz" --amplitude FOFCWT --phase PHFOFCWT --p-sampling fourier --out final-review
nasolve-register-doctor verify-bonds "$native/refined_001.pdb" 9N1-order19.fa \
  "$native/refined_001_final.geo" --out written-bonds.json
```

Read the JSON `status` even after a zero exit. A successful measurement
can still require review. Compare the exact coordinate writer and native
bond table from the same refinement.

| Saved case | Written links | Result and next decision |
| --- | --- | --- |
| 899-9N G19 | 119/119 | `CONFIRMED_WRITTEN_BACKBONE`. PDB and mmCIF describe one result. The intended terminal contacts are still at least 27.49 Å apart. Return to placement. |
| 17177-332 | 158/159 | `REVIEW_NATIVE_GRAPH`. F32→F33 crosses a break and is absent from the bond table. The 4.785 Å gap remains. Ref3 and Ref4 have identical files. |
| 789 | 117/119 | `REVIEW_UNREGISTERED_GRAPH`. Resolve the author paths and internal breaks before interpreting seven chain IDs. |
| 889 | 119/119 | `REVIEW_NATIVE_PROVENANCE`. Reconcile 56 reported lengths with the written coordinates before using this table. |

**Stop before external validation.** For the unchanged four-cycle result
[check the local CIFs and end contacts](centre-recut-diffraction.md#review-the-local-files).
On 899-9N, moving the centre opening from drawing G19 to G2 restored the
G18→19 bridge at 1.607 Å and opened G1→2. All 14 intended end distances
stayed between 27.49 and 36.72 Å. A different cut could not fix this
placement. The collection name alone cannot identify the mounted order.

Starting from a [full-auto pause](register-doctor.md#review-a-paused-campaign)
uses the selected Phaser placement and its own map. Here the operator
requested a separate join trial before PostMR. The restored bond again
measured 1.607 Å, with all intended end contacts still 27.65–36.88 Å apart.
Neither trial replaced its parent.

The final rank and its native bond table can be checked here without an
ordinary registry entry. `nasolve cif-doctor assess --run … --refined-links`
expects a checked ordinary run. Use it on that separate route.

The doctor keeps the parent and each tested child. A failed local chemical trial can return the fixed-track comparison to an eligible alternative. Terminal transfers have separate `path-seed` and `path-recover` commands. [Recut decisions and chemical recovery](register-doctor.md)

Open sticky interfaces also occur in deposited structures. The same geometry readback flags two of the three interfaces in 9ZYW and finds compatible contacts at all three in 7U3O. Use that flag together with the measured diffraction fit, crossover distances and density when deciding whether to revisit placement. [Crystal-contact review](pre-mr-models.md#run-and-resume-a-drawing-campaign)

## Find the next command

Each row starts with a laboratory question. Only the campaign steps you
request run together. Use the other tools explicitly. The [checked command
examples](current-behavior.json) list their arguments and input guides.
Run `nasolve guide --route campaign` to reopen an experiment or
`nasolve guide --route rank` to inspect a complete written placement.
The [offline finder](README.md#find-a-command-offline) also searches by
input, purpose or flag. A listed command can require a separate experiment.

| Question | Command | Result to keep |
| --- | --- | --- |
| Which arms placed? | [`nasolve`](pre-mr-models.md) with `campaign premr` or `premr pose` | Save the work-only packet, coordinates and gaps. Request whole-model fallback or review a disconnected placement. |
| What would an arm exchange change? | [`nasolve-register-plan`](register-plan.md) | Compare strand assignments before searching. Keep the identity control. |
| Which cut fits the observed strands? | [`nasolve-register-doctor`](register-doctor.md) | Follow the reported action. For a length imbalance inspect the terminal transfer before local recovery. |
| Does a red phosphate coincide with a plausible end? | [`nasolve-nick-catcher`](nick-catcher.md) then [`nasolve-nick-register`](nick-register.md) | Use a matched signed map and physical slots. A red point calls for inspecting its sugar and alternatives. |
| Which sites and links will change? | [`nasolve-register-ledger`](fixed-track-register.md#prepare-a-model-bound-ledger), [`nasolve-register-preview`](fixed-track-register.md#compare-all-three-assignments) and [`nasolve-register-seed`](fixed-track-register.md#use-a-reviewed-comparison) | Inspect all three assignments with `--cyclic`. Preserve the table with `--comparison`. Check both carbon attachments as well as the phosphate. |
| Can I start from a design and a placed model? | [`nasolve-register-construct`](fixed-track-ledger.md) | Produce the same coordinated ledger, comparisons and candidate in one packet. |
| Can I restore the cut and test it? | [`nasolve-register-refine`](centre-recut-diffraction.md) for forces, [`nasolve-register-recover`](centre-recut-recovery.md) for local chemistry, then the refinement comparison | Check both written models, the executed links and the matched original observations. Changed arms or bases need separate reconstruction. |
| I already have a repaired model and restraints. | [`nasolve-prepared-review`](prepared-source-review.md) | Freeze an explicit model, check the native intake and retain a bounded result for review. |
| Which end faces my selected mate? | [`nasolve-topostitch-inspect`](topostitch-periodic.md) | Inspect declared ends and whole symmetry images. Preserve the option of an open interface. |
| Would turning a base fix that contact? | [`nasolve-topostitch-chi`](sticky-end-chi.md) | Check polarity, both χ angles and sugar density on that mate. Use `--probe` to measure a half-turn without writing it. |
| How would a selected end move? | [`nasolve-topostitch-prepare`](topostitch-paired-inputs.md), [`nasolve-topostitch-fit` and `nasolve-topostitch-preview`](topostitch-preview.md) | Prepare a paired window or test an explicit bounded motion. Check the anchors before any chemical or density interpretation. |
| What did a proposed cut or motion do? | [`nasolve-topostitch-cut-preview` and `nasolve-topostitch-view`](topostitch.md) | Inspect the chosen changes offline. Keep the parent until a written candidate passes the relevant checks. |

## What the tested cases establish

| Case | Observed outcome |
| --- | --- |
| 899-8N, ordered centre | Keep the curved duplex placement for reconstruction. The separate whole-body fallback retained its covalent graph, but ordinary handoff classified that rank as `MR_FAILED` and PostMR stopped. |
| 899-8N, measured 9N neighbour | The manually solved 9N DNA placed on 8N working data at TFZ 19.9. All 119 links survived, while six named phosphate oxygen orders and the sticky interfaces required review. The later recipient-specific G10 reconstruction reached Rwork/Rfree .2063/.2531 on a previously inspected test set. |
| 899-9N, alternative centre order | The whole model reached ordinary PostMR and finished four native cycles. Its bonds survived, while the diffraction fit remained poor and all three sticky interfaces remained open. |
| Megasym, 678 family (9ZYV) | Slide 30 supplied all seven strand orders and 57 pairs. Coot built ideal duplexes. The shifted prediction provided a sequence cross-check only. Neither whole search passed final packing. The three-part P1 search placed all arms (TFZ 9.6, LLG 210) on 4,917 working rows with 250 tests withheld. The prescribed crossover spans stayed at 29–36 Å. |
| 3T16 and 3T18 | Both repeat searches produced written placements. Symmetry expansion retained the within-arm links. Neither finite threefold sense closed all intended crossover bonds. |
| 17177 manual controls | The pre-Coot drawing and coordinates recovered two translated terminal blocks in a known repair. The reconstructed junction still differed from the saved human trace. In another solve all strand lengths agreed, yet moving a strand's 5′ end left an intended bond absent from the native table. |

## Check the ends before deposition

The reviewed donor-informed 899-8N G10 model remains the inspection
reference. Two matched Phenix 2.2.1-6174 continuations ran three cycles
on the same 1,861 working and 85 previously inspected test reflections.
Adding 14 distances and six base planes across the actual symmetry mates
gave Rwork/Rfree .1993/.2529 versus .2011/.2534 for the control. Only
five distances fell within 2.0–3.6 Å, up from four. No two-base interface
passed in full. At A1/F2 the wrong thymine edge still faces adenine.
The predicted closest hydrogen separation there fell to 0.64 Å. Inspect
the base orientation before increasing any distance force.

For A1 thymine and F2 adenine, check the same mate seen in Coot.
Use the reviewed parent coordinates and **their own** refinement maps.

```sh
nasolve-topostitch-chi coordinates.cif --mtz refined_001.mtz \
  --edge A:1,2 F:2,1 'y+1,-x+y,z+1/6' --probe F:2 \
  --main 2FOFCWT_no_fill PH2FOFCWT_no_fill \
  --difference FOFCWT PHFOFCWT --out chi-004
```

Both χ angles are already anti, about +173° and +151°. Turning F2
by 180° brings A1 O4 within 1.08 Å of F2 N1. A positive difference
feature beside the F2 sugar suggests inspecting the sugar orientation
and base placement together. This is a [read-only comparison](sticky-end-chi.md).
The [local reconstruction experiment](topostitch.md#rebuild-an-oblique-sticky-end-with-both-bases-anti-queued)
remains open.

### Distinguish the hand edit from the half-turn

The manual Coot edit started from 004. Relative to the refined half-turn
control, the F2 C1′→N9 axis changed by about 65°. Simply rotating adenine
around the old axis cannot reproduce that motion. Check the whole
interface, the base attachments and the adjacent F2–F3 join together.

| Model after refinement | A1 N3···F2 N1 / A1 O4···F2 N6 (Å) | A/F distances in 2.0–3.6 Å | Within-residue angles beyond 5σ |
| --- | --- | ---: | ---: |
| Inspection reference 004 | 5.17 / 4.39 | 3/5 | 0 |
| F2 half-turn | 3.33 / 3.64 | 4/5 | 0 |
| Coot edit, standard weights | 3.64 / 3.32 | 4/5 | 0 |
| Coot edit, tighter A/F restraints | 2.96 / 2.70 | 5/5 | 2 |

All four returns retain 119 native links. The refined half-turn leaves
F2 syn with reversed edge directions. The tighter return places both
bases anti, with the edges aligned to 6.5°. Its A1 C1′–N1–C6 and
C1′–N1–C2 angles are about 111.8° and 126.5°, roughly −5.7 and +5.2
dictionary widths. Only A/F has all intended distances in range.
B/C has zero of five and D/E one of four. Retain 004 for inspection.

Two geometry-only trials started independently from the tighter fit.
Moving A1 alone reduced both extreme angles to about three dictionary
widths, leaving C2′–C1′–N1 at +4.08. Allowing A2 P, OP1, OP2, O5′ and
C5′ to move with A1 cleared all native bond and angle deviations above
four widths. All five A/F distances stayed in range, but A2 P moved
2.00 Å and two new modeled hydrogen clashes appeared. Both trials
reached the iteration limit. Keep the A1/F2 pairing as a local repair
hypothesis. Check both phosphate and sugar positions against the same
density before accepting a change.

Use the atom records and final restraints from the **same** return.
The backbone check above and this local measurement answer different
questions. A successful measurement still requires reading the rows.

```sh
nasolve cif-doctor residue-geometry refined_001.pdb --geometry refined_001_final.geo --all-sites --json > valence.json
```

Use `sites[].angles.rows[].signed_widths` for the measured deviation from
each native dictionary target. This check covers within-residue geometry.
Use the separate crystal-image check for the hydrogen-bond edge. Neither
pairing nor a covalent continuation across a true sticky nick is inferred
from the exit code.

The restored G18 O5′–P–OP2 angle stayed near 98.6°, about 3.1 standard
deviations below the refinement dictionary target and 7.8 below the
tighter independent reference. Report the reference used. Keep the trial
separate from the reviewed model. The original centre order is supported
by a later oligo record, with the historical mount link still open.
Final adoption, [local deposition checks](pdb-deposition.md) and release
to official validation are separate decisions.
