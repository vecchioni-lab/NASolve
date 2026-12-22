# Where do the three duplexes connect?

Start with the [two 899 searches](../examples/899/README.md) or your own written three-duplex placement. NASolve can follow the strands through neighbouring asymmetric units (ASUs), compare junction positions and write resequenced models for repair. This step requires the `topology` dependencies. It leaves the placement and the active model unchanged.

![The three 899 duplexes with their reciprocal junctions, paired intervals and the proposed G2 opening](figures/899-junctions.svg)

**Read the green strand from right to left within each duplex.** Purple lines mark exchanges of strands. Counting along B, D and F gives 8, 9 and 9 paired positions between junctions, spanning 7, 8 and 8 intervals. The orange break is a proposed physical opening on D. Keep it open when making the six backbone connections between duplexes.

## Trace a written rank

From the example working directory, use the run and rank printed for your own search.

```sh
packet=attempts/placements/cases/9N2-order2/duplexes
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --out positions.json
```

1. **Follow the actual strands.** In the recorded 9N rank, H4 and H22 shared a chain label. The intended connection into H22 was L21 O3′ → H22 P. The six distances printed first use the placed coordinates exactly as written.
2. **Count in the drawing.** The green strand crosses after G5, G13 and G22. With G2 first in the sample order these are positions 4, 12 and 21. The other crossings follow A7, C7 and E7. The start in the order file remains a hypothesis about the crystal.
3. **Compare both sides of each junction.** Each row assigns three whole duplexes to the drawing. A 120° or 240° turn cycles those assignments. A step of +1 advances one paired position along each placed duplex after choosing its direction. Use `--step-along drawing` to advance in the drawing direction instead. These differ for reversed duplexes. Every trial preserves the ordered strands, intended base pairs and physical ends.
4. **Check phosphorus in the original map.** When the written rank has DELFWT/PHDELWT, Nick Catcher samples the signed difference map at the placed P atoms by Fourier summation. A value at or below −3σ merits inspection. The carried value describes the original site only. An absent P has no sample. Neither the 9N placement at 5.85 Å nor 8N at 6.39 Å showed such a negative value. That leaves the opening unresolved.

## Does the path close?

![899 counts of 8, 9 and 9 pairs guide a walk through the four return classes](figures/junction-paths.svg)

**Start with a single jointly placed rank.** The diagram shows the intervals
between junctions. The rungs give paired positions. Arrows follow image
choices, with B′ denoting the next occurrence of B. The optional C1′
prediction follows exactly these arrows. When you step only D, its two
ends move together. B, F and the return B′ keep their positions. A copy of the same
duplex can fit several separate single-body searches. Different searches
can also have different origins along a polar axis. Inspect them separately
until a joint placement establishes their relative positions.

A triangle on paper can lead into the next unit cell. The default trace
requires an exact return to the first duplex. To see what would be missed,
inspect a complete three-duplex placement with the same ordered drawing.
Run from the [899 example](../examples/899/README.md) working directory.
Use your actual run and rank. Give each new report a fresh name outside the packet.

~~~sh
packet8=attempts/placements/cases/8N-order10/duplexes
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --out paths.html
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --check paths.html
~~~

Open **paths.html** locally. The adjacent **paths.json** records every
compatible assignment. To save only the numbers, use a new name ending in
`.json`. Without `--out` the terminal gives the summary. `--check` repeats
the measurements from the numbered rank and checks the exact report bytes.
For HTML, retain both files. Keep the same version, flags and input bytes
when moving the packet. The original MTZ is optional for inspection.
Providing it rechecks the observation and Free-R assignments. No density
or working correlation is calculated here.

1. **Choose the return type.** Direct return brings the first arm back
   into exactly its starting image. Later return takes several circuits.
   Translation preserves orientation but moves to another lattice position.
   A screw rotates and advances. The panel shows the first return of
   orientation and the remaining shift in cell units. An empty class means
   no match under the current geometry and image assumptions.
2. **Turn the guides and choose a crossing.** The ↔ buttons show both
   directions of a junction together. Each drawing label opens the
   physical target numbers, actual placed atoms and crystal operators.
   The grey guide is the returning first duplex. The square and diamond
   mark the proposed centre opening. Inspect **Axial neighbours** too. A
   unique nearest axial repeat can still leave a long gap. Save the
   current projection as an editable SVG. F follows a placed guide and R
   exchanges rails while preserving chemical polarity.
3. **Shift together.** Try −1 or +1 paired position on all three duplexes
   while preserving the same three face images. These are probes around
   one assignment. They do not change the counts, the target sequence
   or the chemical ends. Add `--step-along drawing` to both commands to
   count in the target direction through reversed duplexes.
4. **Read both directions.** The distance from the departing O3′ to
   the incoming O5′ is compared with 2.50 Å. O3′–P is available only
   where the placed model carries that P. The two-junction counts keep
   the same middle duplex in both faces and leave the third untested.
   They leave the physical opening and bonding undecided.
5. **Check between crossings.** The viewer measures every other intended
   step in strand order. Click the longest span on each guide. A wrap here
   means that a step uses a different axial image. The number of wraps may
   change when a step lands on an end. These readings do not affect the
   six-crossing order.

### Predict the reach of the opposite sugars

If the original search used straight duplex parts, run the following
from the same directory. These commands use a fresh report name.

~~~sh
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --project-reach --all-paths --out reach.html
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --project-reach --all-paths --check reach.html
~~~

**Read one row at a time.** O3′–O5′ measures the placed atoms at the
proposed transfer. The C1′ value beneath the drawing label predicts the
distance between the two opposing sugars that would have to connect.
Try the two neighbouring steps. Check both directions on each face,
then look for a long gap on the way to the next junction. A low average
can hide one poor step. The oxygen order stays fixed.

Each arm uses a single proper rigid fit of the original straight guide
to the placed through-strand phosphorus markers at paired positions.
For the 21-base arms, this spans slots 3–21. At least 84% of positions
and at least three non-collinear markers are needed per arm (16 of 19
here). A marker can be present across a break. It supplies a position,
without proving a chemical bond. Carry the opposite sugars in the same fit
and reuse the first prediction in the exact returning image, including
the cell translation. The RMS covers the six directed C1′–C1′ distances.
No new phosphate, observation score or fitted model enters this comparison.

The JSON adds `project_reach` and a `projected_reach` record per detailed
view. Read `spans_A` in the order of `crossings`. The record shows support
by drawing axis and gives a reason for any missing spans. Compare **Fit RMS**
on each axis with the predicted distance across a junction. Fit RMS is the
disagreement between the placed and fitted P positions in ångströms.
A high count can still give a poor fit across a wrap. **Widest P–P**
measures the largest spacing of two consecutive through-rail slots with
both markers present, even across a break. The slots are one-based, in
the target direction. Open **Missing P** to see longer distances spanning
gaps, compared with the same interval on the straight guide. Both flanks
must be present. The `markers` record lists every missing slot, including
those at the ends. A small adjacent spacing can hide a break at one of
these positions. Neither measurement sets a rejection threshold.

The compact viewer measures only the paths it shows. Omit `--all-paths`
on both calls to use that scope.
A bent or borrowed body cannot supply its own straight reference. Omit
`--project-reach` in that case and inspect the placed steps directly.

### Step one duplex at both junctions

When one face looks convincing, hold its two duplexes steady. For
example, keep the B–D face and move F by one paired position in either
direction. This moves the F side at **both** remaining junctions. Both
rails move together, preserving the number of pairs between the turns.

~~~sh
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --step-axis F --step-along drawing --out step-F.html
nasolve premr trace "$packet8" --run 1 --rank 1 --observed-mtz 8N.mtz --topology explore --step-axis F --step-along drawing --check step-F.html
~~~

- Read the drawing axes in the terminal or at the top of the report.
  Use the through-strand name from the drawing, even if a different
  placed duplex supplies it. Here F names an axis. In the orientation
  column F means forward.
- To hold only B, use `--step-axis D --step-axis F` on both commands
  with a fresh filename. Omit the axis switches to move all three.
  Without `--step-along drawing`, +1 follows the placed host. On a
  reversed host the two directions are opposite.
- At zero the original rank and all crystal operators are unchanged.
  If B moves, its returning copy B′ moves with it. Check each direction
  on each affected face. Two endpoints on different paths cannot be
  combined into a single repaired model.
- Add `--all-paths` to inspect every admitted path, or `--project-reach`
  for straight parts. Repeat all options with `--check`. These are
  inspection views only. The closed cut writer does not read them.

**Check both ends in the recorded 9N example.** Use the `packet` set
at the top of this page. Keep all paths so that both rows are available.

```sh
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --topology explore --all-paths --project-reach --step-along drawing --step-axis D --out step-D.html
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --topology explore --all-paths --project-reach --step-along drawing --step-axis D --check step-D.html
```

In the recorded G2 rank, choose direct path 5. The D guide runs backwards
on its host. Moving D by +1 in the drawing reduced the C7→C8 oxygen
span from 9.44 to 5.52 Å and increased E7→E8 from 7.03 to 7.52 Å.
The two transfers on the other face stayed fixed. Compare this with
path 4 at zero. The two views have identical site assignments and
images. Count that alternative once. New searches can give different
numbers, so check the hosts, offsets and operators on your own rank.

**What should travel together?** On a previously studied bent placement
the closest historical junction assignment was one F step from the
sugar-reach leader. After five cycles on the fragments it required D
and F together. On a straight placement the starting host assignment
also had to change. Separate research checks on unequal arms showed
why the matching sequence still matters. On 9ZYW, the first three
labels followed the same ordered path, with two leaving four sites
unassigned. Keep each chemical possibility. A proposed simultaneous
step is a way to inspect a hypothesis. None of these examples identifies
the right axis in advance.

### Interpreting the paths

For the recorded 899 examples, 9N gave 52 direct returns. With the same
space group, 8N gave 55 direct returns and 45 screws. The three smallest
worst errors on 8N all belonged to screws. The first advances by −1 cell
along c after six circuits in the displayed direction. This is why each
class gets its own comparison. Both the leading screw and leading direct
return use a 24.80 Å axial gap on the same host even though their six
crossing distances are much shorter. Neither establishes a usable model.
The seven-strand order and G2 or G10 opening are inputs to this check. A path type
does not determine the physical nick.

**Count routes before paying for a repair.** The 52 direct paths of
9N give 156 views when both neighbours are included. Matching the full
126-site assignment under one common crystal image leaves 106 unique
labelled routes on 57 different sets of occupied sites. Two views on the
same sites can send the backbone to different partners. A step at fixed
images does not enumerate every cyclic reassignment. These counts came
from a separate comparison with the saved assignments.

**Check where a prediction comes from.** One straight 9N path had
18 of 19 P markers on each arm. Its widest adjacent P spacing was only
6.63 Å. The three missing positions hid two-step spans of 15.50–15.86 Å
against about 12.8 Å on the guides. The P fits missed by 8.26–8.51 Å RMS.
The first useful question is whether the proposed neighbouring copies
are consistent at the gap. Keep both directions and the intervening
duplex together. A poor guide fit is a warning to investigate.

**Which evidence should order a rebuild?** In a retrospective comparison
of five lists from two crystals, giving a third offer to local backbone
directions alongside two by predicted sugar reach recovered one extra
historical duplex label. Revisiting the same occupied sites also recovered
that label. On a smaller set of linked starts the span order alone found
the same five. Only one of three complete junction comparisons agreed
with the closest historical junction label. Opposing phosphate distances
alone missed all five track labels at three offers on the full lists.
No atlas rule or fixed number of starting paths is recommended from this
check. The viewer measures the original path and neighbours only.
Use the [closed cut comparison](#which-trial-should-i-repair-first)
separately for eligible models and working diffraction.

**Method and limits.** Use three distinct equal-length duplexes, two-base
5′ overhangs, the ordered seven-strand target and one unique nearest axial
continuation per host. Keep the direction and offset of each entire
duplex so the drawn spacing constrains both ends. Require both reciprocal
steps at a junction to fit a common image, with each O3′–O5′ span within
12 Å of 2.50 Å. This broad window finds candidates before repair.
Intersect the other two faces on the same third host state. For a walk
A → B → C → A′ the product AB × BC × inverse(AC) maps the starting
copy to the next. AB carries B into A’s frame. Never wrap the resulting
translation back into one cell.

All counts refer to labelled assignments and images. The viewer takes the
three per class with the smallest worst span error, including ties
within 0.0000001 Å. If that would require more than twelve views of one
class, consult its rows in the JSON. No individual view is chosen from
that class. Excessive enumeration stops without publishing a partial
list. With no compatible six-step path, a requested report retains the
two-junction counts and the command returns exit code 2.

**Inspect the other rows.** A path well down the list can have a shorter
gap along the backbone. Add `--all-paths` to both commands with a fresh
name to turn every assignment and its two shifts. The expanded report
gives the range of the longest O3′–O5′ span across all intended steps
before shifting, excluding strand ends. The IDs, order and physical opening
stay fixed. Above 256 assignments this option stops before writing.
Omit it to keep the complete numeric list with compact views.

On the recorded 8N input try **Screw → #24**, then #28 and #75.
All three put the 24.80 Å break at the supplied G9→G10 opening. The
longest required step is now B10→B11 at 15.05 Å. Even this lower
value calls for a different placement or repair. A gap at the proposed
opening cannot independently establish where the nick belongs.

**Keep the inspection separate.** A partial placement, an ASU repeat or
several independent copies need their own physical mapping. Use
[`premr pose`](pre-mr-models.md) to inspect the written bodies first.
A drawing, number of independent scattering copies and number of symmetry
mates can all differ. The explorer cannot infer any of these counts.
It writes no coordinate trials. Omit `--topology explore` for the usual
closed trace and `--cuts`. A path ID is never a cut minimum.

## Make nine cuts

Inspect the alternatives first. If there is a tie, `--minimum 1` chooses which neighbourhood to construct. The number is an index within this report. Omit that option to construct every tied neighbourhood. Give a fresh directory outside the placement.

```sh
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --cuts trials --minimum 1
```

Each of three rotations gets the −1, 0 and +1 bp trials. The same operation moves both rails and their outer tips. In each trial folder, `unrepaired.cif` contains the new strands, Q = 1 and B = 40 Å². `construction.json` records the source nucleotides and images, base replacements, real ends, restored bridges and written bond distances. The top-level `trace.json` records the source rank and measurements, including alternatives outside the requested neighbourhood. A trial that could not be built has a reason and no coordinates.

**Check the attachments before fitting.** In the first unshifted 9N example, 102 incoming phosphates were retained, five removed, five inserted and twelve replaced at changed connections. The longest flanking C–O distance was 4.67 Å. Counting O3′–P joins alone would miss this break. The cuts remain `REQUIRES_REPAIR`. Severe initial angles or long base contacts are reasons to examine the repaired model.

## Which trial should I repair first?

Add `--score-work` to the cut command when the original flagged amplitudes are available. Give the new group its own directory.

```sh
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --cuts ordered --minimum 1 --score-work
```

Open **ordered/index.html** locally. Select two cuts, drag to rotate, or focus on any of the six arrows. The drawing and linear positions can differ when the central strand starts at a different base. The circles are placed sugars, the squares mark 5′ ends and each thin rung joins assigned partners. A single common crystal operation puts the first written site at its own image for each cut. The placement is unchanged within that image. The opening has no closing line. Each O3′–O5′ distance in the table is measured on the placed atoms before phosphate reconstruction.

**Three panels in ordered/figure.svg** show the measured population, the first three labelled trials and pairwise counts of shared directed connections. The bins span 0.5 Å and 0.0005 in correlation. More favourable cuts have smaller predicted spans and higher correlation. Each row of dots is a count. Dots have no assigned site. This early comparison cannot report a refined residual.

**What counts as one register?** Check six directed steps and the ordered partners on both rails between junctions. Remove one common crystallographic operation, including any lattice translation. Only a permutation preserving all those paths can give the same register. Different sequences or nick assignments may still occupy that register. M1 and M2 are the numbered oxygen minima, followed by the whole-arm reassignment in degrees and the signed step in base pairs.

#### Limit diffraction calculations

To screen a placement quickly, build the same trials and calculate working correlations only for the three registers with the shortest predicted sugar spans. Use a fresh output folder. This example considers all tied oxygen minima.

~~~sh
nasolve premr trace "$packet" --run 1 --rank 1 --observed-mtz 9N.mtz --cuts quick --score-work --reach-first 3
~~~

* `--reach-first N` counts **different physical registers**. It includes ties within 0.005 Å of the start of each span group and calculates every available label at a requested register. Three registers can require more than three correlations. The rule uses the unrefined model alone to choose what to measure.
* Open **quick/index.html**. The other cuts are still drawn. They have no CC rank. The correlation leaders and band comparisons cover only the measured subset. To look for a distant correlation leader, repeat the trace without `--reach-first` in a fresh folder.
* A successful limited run can say `PARTIAL`. Check `screen_complete` in `shortlist.json`. It is true only if all spans and requested correlations were available, with only planned deferrals. A missing model, unavailable span or failed requested measurement gives exit 2. A deliberate deferral by itself gives exit 0. A placement without a straight duplex guide cannot use this shortcut.

In the 899 exercise, measuring three registers gave the same three repair proposals as the full screen on both placements. It saved 15 of 18 correlation calculations for 9N and six of nine for 8N. The initial placements, physical construction and subsequent refinement costs are separate. Use the full screen for investigating unexpected diffraction leaders.

#### Compare repair budgets

**Replay without another search.** Use an unused destination outside the input folder. Run these commands after scoring, even from a moved copy of the complete `ordered` directory.

```sh
nasolve premr shortlist --versions
nasolve premr shortlist ordered --out diverse --limit 3 --distinct
nasolve premr shortlist ordered --out all-labels --score-version labels-0.1.0
nasolve premr shortlist ordered --out correlation --score-version cc-1.0.0
nasolve premr shortlist ordered --out challenge --score-version coverage-0.1.0 --limit 3
```

| Policy | Which candidates are proposed for repair? |
| --- | --- |
| `register-0.1.0` (default) | The first three labelled assignments by predicted reach, including ties. For each represented register, propose the label with the best working correlation. |
| `labels-0.1.0` | The same register budget with all measured assignments for each represented register. Use when strand identity remains uncertain. |
| `coverage-0.1.0` (experimental) | Offer the shortest register and the working CC leader. When they coincide, cover the next shortest register. Then alternate another label on a visited register with a new register by reach. |
| `cc-1.0.0` | The original order by working correlation alone. Each label counts separately. |

`--limit` changes the initial budget. For all span-based policies, `--distinct` counts different registers. A tie can expand the budget. Keep labelled alternatives even if the same label wins every shell omission. On one drawing-only control the three leading assignments shared a register, yet the early correlation leader disagreed with the historical sequence placement.

**Methods.** Fit the straight Coot guide on each uninterrupted rail by one proper least-squares rotation and translation using the available placed phosphorus atoms at paired positions 3 to the end. Require at least 84% coverage and three non-collinear sites. Carry the six opposing C1′ endpoint pairs into those frames. Order by the root mean square of the six spans in Å, shortest first, grouping within 0.005 Å of the leading member of each tie. A missing ideal guide or insufficient support leaves that score unavailable. Bent or donor coordinates cannot stand in for the ideal template. This local screen tests only the written ±1 trials at the requested minima.

`cut-scores.json` preserves the measurements. `shortlist.json` records the policy, order, ties, label alternatives, omission counts and proposals. Older traces lack the new evidence. Keep them and reissue the scored trace in a new folder if needed. A replay checks the saved scores, construction records and written models before creating a new output. Partial scores stay visible. No command here starts Phenix or adopts a model.

NASolve compares the **unrepaired** models on the original working reflections. The 9N example uses 2,228 working measurements and withholds all 136 test reflections. The search has already used the working data. An early score can favour a misplaced phosphate or a distorted model. Keep the alternatives.

The calculation uses the same direct neutral-atom IT92 scattering factors as `premr placed-phases`. Six resolution shells have nearly equal numbers of working reflections. The score is the unweighted mean of their six Pearson correlations, with no refinement. `trace.json` stores the six values from low to high resolution and the correlation-only order under `work_order`. Ties within 10⁻⁷ share a rank. Each shell needs at least ten measurements and variation in both amplitudes. If a trial cannot be scored, its reason stays with the group and the command exits 2. Check the written trials before continuing.

The coverage comparison counts one repair per distinct register and complete chemical assignment. At a newly visited register it proposes the highest working CC, including ties within 10⁻⁷. Equivalent images of the same assignment are listed as aliases. Among remaining labels it takes the highest CC first. With `--distinct`, it skips the separate label rounds and keeps tied leaders. The other policies retain their original counting rules. In the viewer, choose a proposal to show it as cut B. **Next register** includes all extra proposals on the way to the next measured register, including ties. The number counts models. Their run times can differ.

Use this experimental order to test a disagreement. Giving a distant correlation leader an early slot can displace a better short-span cut. Replaying a limited screen only changes the order of the measured candidates. `premr shortlist --versions` lists all four orders. The original full `--score-work` and `register-0.1.0` remain the defaults.

**After construction**, regularize the complete backbone, check the physical ends and handedness, then run the same four or five Phenix cycles on each model with the original test flags. Compare Rwork on common reflections and inspect the map, base contacts and phosphate geometry. A short contact alone cannot identify a junction. No trial becomes a refinement checkpoint here.

### If the cut is ambiguous

Select a crossing in the rotating view to highlight its reciprocal passage. Both use the assigned crystal images. The closest of the four opposing O5′ distances and the four O5′–C5′ bond lengths come from the placed hosts, before repair. A missing C5′ stays unknown. Check the incoming phosphate separately. A short oxygen contact or strained bond could be inherited from the search body. Neither changes the order.

The focused view compares each placed C1′–C1′ span to the prediction from the opposite phosphate rails. Inspect both directions before deciding whether the assignment or the geometry needs attention. A dash means the measurement is unavailable.

**Field wins** compares each cut with the full set of measured correlations. **Within register** compares chemical alternatives on a shared path. Both omit one resolution band at a time and separate sole from shared leads. A single label has no competitor at that register. The new `review.comparison` fields report this as an unavailable contest. The original `omission_wins` field still counts such a label six times for compatibility.

Expand **Do other cuts lead on a single measure?** to check alternatives. The `review` record in `shortlist.json` retains the shortest predicted RMS, highest working CC and leaders after omitting each of the six bands in turn. These include ties across the measured pool and within each oxygen minimum. Pooling can hide every leader from one of the tied placements. An incomplete trial can still contribute its available measurement. Inspect a competing host before spending more cycles on the same assignment. The other labels and candidates remain in the full list.

When repair stalls, compare the placement, geometry-only model and refined model on both strands. Check the same ordered nucleotide addresses, image operations and original reflection flags. Test one change at a time against a matched untreated model. Release temporary forces before reassessing the local chemistry, direct working residual and scale. Record a disagreement across amplitude sources or resolution bands. A group omit map can help identify a suspect region. Rebuilding a deleted segment or splitting and rejoining the two passages remains a separate experiment.

## What happened on 899-9N?

**Keep more than the first few cuts.** The two-minimum replay of the same rank put M1 0° / +1 third by predicted reach and thirteenth by correlation over 18 trials. In the first group of nine, 0° / +1 bp gave the lowest Rwork after repair and four matched Phenix cycles. It was seventh by initial correlation and second by the largest crossover discrepancy. Its Rwork was 0.4919 on 2,194 common working reflections. The centre opening is still uncertain. No cut reached the 0.30 inspection threshold used in the experiment.

| Operation | Time on the test Mac |
| --- | ---: |
| Write nine cuts | 4.73 s |
| Write and score the same nine | 15.50 s |
| Write and score both tied groups together | 28.25 s |
| Guided repair and four Phenix cycles per model | 32 min median |

The first two times are medians of five installed CLI runs on a shared ten-core Apple M5. The 18-cut measurement is one run. All start from a written Phaser placement. In the separate repair comparison, Cedar used the same assignments to guide a complete target backbone. Each nucleotide had four sugar markers (C1′, C3′, C4′ and O4′) and two base markers (N9 and C4 for a purine, N1 and C2 for a pyrimidine). Phosphorus could move. Phenix then refined each model for four cycles. The command stops before these steps. The nine worker times added to 4 h 47 min. Eight fresh trials spanned 2 h 6 min with up to three workers. One identical control supplied its previous measured times. These timings exclude the initial search and installation.

**Compare fit and chemistry separately.** In a wider check, 29 models from the drawing and 8CS1 shared 2,190 working reflections. The second Phaser rank from the fixed P6₅ intensity search gave the lowest Rwork (0.4603). None of its 14 intended end distances fell in the 2.20–3.60 Å band. The same rank still led after adding two other placements of the drawing, at 0.4605 on the 2,188 working reflections shared by all 31 models.

**Try the uncertain pair and inspect the result.** In one of those later models, B2/C1 began at 6.12 and 7.38 Å. We tested this pair beyond the [5.50 Å starting window](sticky-end-chi.md#which-drawn-pairs-are-worth-trying) in the same image as B1/C2. After temporary guidance of all six pairs and four Phenix cycles without the temporary terms, all 14 distances fell in range. Rwork rose from 0.5135 to 0.5153 on 2,193 common working reflections. C1 remained on the syn side and more phosphorus sites sampled negative difference density. The order and placement remain unresolved.

## How the positions are compared

The method requires one complete seven-strand DNA target with three equal-length antiparallel duplexes, two-base 5′ overhangs and three reciprocal junctions. The coordinate constructor needs canonical bases and seven 5′ hydroxyls. It checks the saved target, drawing, layout, placed body identities and map frame. Supplying `--observed-mtz` also rechecks the original reflection selection.

For each duplex, NASolve finds a common axial neighbour using both strand openings and both opposing sugars. It minimizes the root mean square discrepancy from 2.50 Å for each O3′–O5′ span and 10.6 Å for each opposing C1′–C1′ distance. An ambiguous nearest repeat stops the trace. With that repeat fixed, the search considers both orientations, all axial offsets and all six arm permutations. It requires a consistent set of crystal images round the triangle, including whole-cell translations.

The first comparison retains assignments whose six O3′–O5′ spans all differ from 2.50 Å by at most 12 Å. It orders them by the largest absolute discrepancy, retaining ties within 10⁻⁷ Å. These distances guide the search before phosphate rebuilding. The nine neighbouring trials can extend outside this initial window. The recorded 9N placement gave 52 assignments and two equal minima at 5.464 Å discrepancy. The 8N placement gave one minimum at 7.208 Å. Neither number measures a refined covalent bond.

Use [`premr stitch-register`](pre-mr-models.md#resequence-a-moved-crossover) for a different question, whether to change which bases pair around a junction. In this drawing, shifting those exchanges together by one position creates six noncanonical pairs. `premr trace` maintains all 57 interior pairs while changing where they sit on the placed duplexes.
