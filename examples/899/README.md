# Two 899 crystals, one drawing

## Fit 899-9N from the shipped files

Run from the checkout with `topology-fit`, Coot and Phenix available.
Use a new output folder. The **guided** command follows a register learned
from this crystal. It builds three bent duplexes and takes all seven DNA
strands through geometry repair and a working-data fit.

```sh
nasolve check --offline
nasolve guide 899
nasolve solve 899 --through fit --out lesson
nasolve solve 899 --check --out lesson
```

For the **automatic register comparison** use the following command.
It runs from the beginning in a new folder. Reuse the same `lesson`
directory to share just the verified Phaser placement and skip a duplicate
search. Both commands can be used first.

```sh
nasolve solve 899 --auto --out lesson
```

The automatic trial tries up to three distinct paths using the six
predicted sugar spans. It never inserts the taught path into the list.
Both trials already know the G1 opening, P 6₅ setting and −35° bend.
G1 means that drawing position 1 on strand G is the first written
residue. It is a starting hypothesis, not evidence for the physical nick.

Check `lesson/fit/complete.json` for the guided result and
`lesson/auto/rank-1/fit/complete.json` and its siblings for automatic
results. Check the written coordinates and map together in each
`fit/cycles` directory. See [what the fit measures](../../docs/899-training.md)
for the measured results and the contact warnings. If the command is missing, check
`command -v nasolve` and install from the same revision as this guide.

The ordinary [campaign preset](../../docs/campaign-full-auto.md) is for a
different starting point. It expects a chosen search model and the complete
processing folder with `Data_1*.cif` and `summary.html`. These reports
are not distributed with the two search MTZs. A placement held for review
or a Register Doctor `KEEP_PARENT` decision does not confirm the interfaces.

## Trace the two crystals with straight guides

The exercise below stops at unregularized cuts. It is a useful control
for why a plausible molecular-replacement placement can leave a large
working residual. It uses G2 for 9N, not the guided G1 starting order.
Do not refine the raw cuts directly.

Try the step between molecular replacement and building a complete DNA triangle. Start from the shared pair drawing and the measured diffraction amplitudes. Each experiment has its own proposed centre opening and original test assignments. No placed model is supplied.

| Crystal | Search ID | Assumed 5′ start on G | Cell a, c (Å) | Work | Withheld |
| --- | --- | --- | --- | ---: | ---: |
| 899-9N | `9N2-order2` | G2 | 135.621, 122.175 | 2,228 | 136 |
| 899-8N | `8N-order10` | G10 | 135.444, 127.686 | 1,881 | 88 |

Both examples use the P 6₅ setting. The MTZ files contain merged F, SIGF and original integer FreeR_flag values, with 0 assigned to the test set. They are search inputs. The 9N preparation excludes nine measured axial absences on the working side of the original P6 reduction. The earlier experiments on these crystals included test data, so retrospective comparisons cannot establish independent validation.

## Start from the drawing

Use an installed checkout with the `topology-fit` dependencies, Coot and Phenix. Start in the repository root. The first command checks the distributed inputs. Copy them into a new working folder so the example stays unchanged.

```sh
shasum -a 256 -c examples/inputs.sha256
lab=$(mktemp -d) && cp -R examples/899/inputs "$lab/899" && cd "$lab/899"
```

Prepare the three independent duplexes of each triangle. This runs Coot. The zero search allowance prevents a Phaser launch. The drawing is a NAPrep pair register. The batch file records the reviewed duplicate label, axes B/D/F, the two physical orders and hydroxyl ends.

```sh
nasolve campaign premr two.json --out attempts --max-new-searches 0 --no-private-donors --review-ranks
```

To run both working-data searches, continue the same experiment. Private donor suggestions remain off. Later, reopen the results with a zero allowance.

```sh
nasolve campaign premr attempts --max-new-searches 2 --no-private-donors --review-ranks
nasolve campaign premr attempts --max-new-searches 0 --no-private-donors --review-ranks
```

## Follow an actual strand

In the recorded run, Coot 1.3.3, Phenix 2.2.1 and Phaser 2.9.0 produced one written rank per crystal. Use the run and rank printed by your own search. For the first 9N placement, inspect the actual coordinates and recheck the original test partition.

```sh
packet=attempts/placements/cases/9N2-order2/duplexes
nasolve premr pose "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz
```

Seven strands and 126 nucleotides imply 119 covalent steps. The three independently placed duplexes contained 113. Each of the three reciprocal junctions contributes two more. In the recorded 9N placement, the intended predecessor of H22 was L21, although H4 and H22 shared a chain label. In 8N, H22 preceded D23. The twelve chain labels each experiment used represented thirteen continuous fragments. The search ended before a complete molecule was built. Sticky-end contacts were unmeasured at that stage.

| Model | TFZ-equivalent | LLG | Intended crossover positions on G in physical order |
| --- | ---: | ---: | --- |
| 9N · G2 | 11.1 | 164 | after 4, 12, 21 |
| 8N · G10 | 7.5 | 120 | after 4, 13, 22 |

Each number above describes the written rank in that experiment. Different search settings can yield other placements. The invariant is the six directed connections. In the drawing they occur after A7, C7, E7 and G5, G13, G22. A change of the physical opening changes the numbering. Keep the opening free of any covalent join.

## Try nine placements of the junctions

Follow the [three numbered duplexes](../../docs/duplex-register.md) through neighbouring ASUs. The two commands first measure the alternatives and then make nine coordinate trials around the first minimum. Each rotation reassigns whole duplexes. Each step moves both rails by one paired position, keeping all 57 interior pairs.

```sh
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --out positions.json
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --cuts trials --minimum 1
```

For a [rotating comparison and editable figure](../../docs/duplex-register.md#which-trial-should-i-repair-first), score both minima and use a new directory.

```sh
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --cuts scored --score-work
nasolve premr shortlist scored --score-version cc-1.0.0 --out by-correlation
```

Open `scored/index.html` to inspect the six connections and compare with
`by-correlation/index.html`. Only working amplitudes enter the six correlations.
Both orders leave every trial available for repair. For a shorter calculation
add `--reach-first 3` to the scored trace and use `--cuts quick`.
Compare the first three registers with `scored/index.html`. A blank CC
means the trial was deferred or unavailable. Read the reason beside it.
To inspect a different balance of labels and registers on the full set, run
`nasolve premr shortlist scored --score-version coverage-0.1.0 --out challenge`.

The recorded 9N placement had two equally close assignments. Omitting `--minimum 1` writes both groups into a fresh directory. For 8N, use the `8N-order10/duplexes` directory and `8N.mtz` together. Keep each physical opening fixed. These trial coordinates need repair. A direct comparison of their unrefined R factors would mix register differences with broken attachments.

### Does the path reach the same copy?

Try the other crystal with its own original file. The packet path below
is relative to the same working directory as the 9N commands.

~~~sh
packet8=attempts/placements/cases/8N-order10/duplexes
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --out paths.html
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --check paths.html
~~~

Open **paths.html** and switch between Direct return and Screw.
On the recorded rank there were 55 and 45 candidates respectively.
Follow B → D → F → B′ and inspect both directed spans at each junction.
On the leading screw, choose F on B under **Between crossings**.
The 24.80 Å G17 → G18 gap still needs work. The proposed G9 → G10
opening stays separate. Shift the three guides together and compare
the longest step again. Keep **paths.json** beside the viewer
for the second command. This [geometry comparison](../../docs/duplex-register.md#does-the-path-close)
cannot select a physical assembly or feed the cut writer.

To inspect paths beyond the leading group, use a fresh pair of files.

~~~sh
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --all-paths --out all.html
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --all-paths --check all.html
~~~

To hold B and D steady, add `--step-axis F --step-along drawing` to
both commands with a new filename. Inspect what happens at both ends of F.
For a second moving duplex, [repeat the axis switch](../../docs/duplex-register.md#step-one-duplex-at-both-junctions).

In **all.html**, compare Screw #1 and #24 on this rank. With #24, the
longest break falls on the supplied centre opening. B10→B11 still
spans 15.05 Å. IDs belong to the exact rank and drawing. The expanded
view stops above 256 paths and leaves all search and cut choices alone.

## Compare with the manual history

A historical 9N Phaser search placed three copies of an 8CS1 duplex. Hand rebuilding traced the seven physical strands and used G10 as the modelled start. The 9N collection label does not distinguish the later G2 and G19 order candidates. G10 in 8N is also a working hypothesis. The example cannot determine which order was mounted.

Follow the [drawing workflow](../../docs/drawing-to-coot.md) for further inspection. Keep local fits separate from a selected refinement and confirm the underlying reflections, model, chemistry and crystal contacts before drawing a conclusion.
