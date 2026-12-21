# PreMR prepares a model for molecular replacement

On the [Birch development branch](https://github.com/vecchioni-lab/NASolve/tree/birch), the `nasolve premr` command prepares an experiment for Phaser. It counts the physical target strands to estimate the scattering in the asymmetric unit. The search can use a whole predicted molecule, one duplex or several independently moving bodies. Each submitted body represents one placement. Phaser normally chooses the initial search order and can try another order during the same run. A search packet starts unplaced. The earlier command spelling `nasolve pre-mr` remains an alias.

A successful drawing-built seed gives AutoMR enough correctly arranged DNA to find a placement on the working diffraction data. A single useful duplex can be sufficient to start. Cedar then prepares the specified chemical modifications, and ordinary refinement tests how much of the final structure the diffraction data can recover. For a solved benchmark, compare the recovered density, crossovers, chemistry and original Free R after refinement. Initial agreement with the deposited coordinates or an AlphaFold prediction is a descriptive comparison.

| What do you have? | What to run |
| --- | --- |
| A standard frame and an existing NASolve recipe | Use the ordinary `nasolve automr DATASET` workflow. |
| A drawing for AlphaFold | Use NAPrep to prepare the Server or local AF3 request and import the returned prediction. Supply the checked prediction folder to `premr prepare --naprep-handoff`. |
| A sequence and an experimental pairing design | Read the drawing with `naprep pairs`, compare its strands with `premr layout`, and build a reusable library with `premr parts`. A manually reviewed layout also works. |
| A measured neighbour with the same strand paths | Use `premr scaffold` to trim measured spans to the physical strands and resequence them, then `premr prepare --scaffold`. |
| A triangle whose three arms have the same sequence and drawn pair register | Use `premr repeat` to choose one duplex from the parts library. When one repeat accounts for the asymmetric unit, pass its report to `prepare --asu-repeat`. |
| A three-arm search with its original flag selection | [Prepare one repeat from the checked search](#prepare-one-repeat-from-a-saved-search) if independent crystal evidence supports one third per ASU. |
| Three independently placed duplexes from one triangle | [`premr trace`](duplex-register.md) counts the junction intervals and writes nine resequenced trials per minimum. |
| A placed repeat to inspect as a whole molecule | Run `premr pose --repeat-orbits`, choose a listed generator, and use `premr expand-repeat` to write the physical strands. |
| A physical expansion with optional coordinate edits | [Review the whole path](#review-a-placed-repeat-after-editing) with `premr review-repeat`. Keep the original packet and both expansion files. |
| A model already oriented and positioned in the target crystal | Use [`premr placed-phases`](#phase-a-triangle-that-is-already-placed) to combine its fixed-coordinate phases with the measured working amplitudes. |
| A reciprocal crossover that may stitch one base earlier or later | Trace both experimental strands with `premr stitch-register`, then use `premr stitch-model` to resequence the physical coordinate model. |
| A duplex with a well-defined middle and uncertain junctions | Add `--paired-core FIRST LAST` to a single-arm search. Inspect where that placement would carry the rest of the original arm with `pose --project-arm`. |
| An existing search PDB | Supply `--model MODEL.pdb` and `--target-sequences TARGET.txt`. Repeat `--model` only for bodies to place together. |
| Several competing hypotheses | Make a separate packet for each using the same work reflections and complete target. This preserves each candidate and its search order. |

### Prepare drawing-based searches for several crystals

For a triangle, [check the NAPrep exporter](drawing-to-coot.md#check-the-triangle-exporter)
before preparing the collection. The version number alone cannot
confirm whether `naprep pairs` accepts `--triangle`.

`nasolve premr batch-prepare` prepares one independent Phaser packet per named
experiment. Give each crystal its NAPrep pair register from `naprep pairs`, its
physically ordered strands, directed duplex axes and original flagged MTZ.
PreMR maps the complete strand order onto the drawing. Coot builds each
canonical B-DNA duplex separately. PreMR then writes the original working
amplitudes to the search packet, with every original test reflection withheld,
and verifies the packet against the declared observations.

A batch can also include a transcribed design whose exact strand order is
already known. In that row replace `"drawing": "design-A/pairs.json"` with
`"layout": "design-A/layout.json", "centre": "D"` and use the axes in the
layout, for example `["B", "F", "G"]`. Keep the other required fields.
The physical `nasolve.duplex-layout/1` must match the target file byte for
byte by its recorded hash. Its seven strands already run from each real 5′
end. The centre must be the one non-axis strand on all three arms.
Omit `strand_starts` and `accepted_issues` for this input. Use the drawing
route for a NAPrep register that still requires a start or issue decision.

The physical row records `input_sha256.layout` in place of
`input_sha256.drawing`. The campaign reopens the same ordered layout when
building a whole molecule or inspecting a written rank. This checks the
assignment of bases and connections. An unusual tip length still needs its
own interface measurements.

Each prepared row in `batch.json` also records `design_repeat`. For a triangle
with one drawn centre, NASolve reopens the checked Coot parts and follows their
ordered bases, pair assignments, duplex sides and slots through all three arms.
`THREEFOLD_DESIGN` gives the complete and representative nucleotide counts,
the representative body and the three occurrences of the centre 5′ site in
both the supplied oligo order and drawing numbering. The physical molecule
has one centre 5′ end. Separate crystal-content evidence is needed to assign
one molecular third per asymmetric unit.

The normal batch still prepares the complete target and its declared copy
count. A positive row includes `repeat_argv` and `prepare_argv` for a separate
one-repeat preparation in that dataset directory. These older, explicit
commands take whichever MTZ you supply. First check it against the
**three-arm** search with `premr verify search --observed-mtz ORIGINAL.mtz`.
A repeat prepared with a different file can verify against that file
even when its flags differ from the original campaign. Prefer the
[direct route](#prepare-one-repeat-from-a-saved-search) below.
Use `batch-prepare` for a preparation-only review, or
`campaign premr ... --max-new-searches 0` to stage a campaign before deciding.
`NO_THREEFOLD_DESIGN` records the sequence or register difference on a valid
triangle. `OUTSIDE_TRIANGLE_SCOPE` identifies drawings without one closed
triangular centre. Older prepared rows may lack this optional field.

```json
{
  "schema": "nasolve.premr-drawing-batch/1",
  "datasets": [
    {
      "id": "crystal-A", "drawing": "design-A/pairs.json", "target": "design-A/order.fa",
      "observations": "crystal-A/observed.mtz", "axes": ["B", "D", "F"], "five_prime": "hydroxyl",
      "amplitude": "F", "sigma": "SIGF", "free_label": "FreeR_flag", "test_value": 0
    },
    {
      "id": "crystal-B", "drawing": "design-B/pairs.json", "target": "design-B/order.fa",
      "observations": "crystal-B/observed.mtz", "axes": ["B", "D", "F"], "five_prime": "hydroxyl",
      "amplitude": "FP", "sigma": "SIGFP", "free_label": "FREE", "test_value": 1,
      "strand_starts": ["G=3"]
    }
  ]
}
```

```sh
nasolve premr batch-prepare collection.json --out prepared
nasolve campaign premr prepared --out placements --timeout 600
```

Run the second command when ready to place the duplexes in each crystal. Input
paths resolve relative to the original manifest or may be absolute. Specify
`--coot PATH` to use a particular headless Coot installation. Each row may
also declare `target_copies` (default one complete target) and
`accepted_issues` (exact drawing issue codes reviewed for that row). Confirm
the original test value and the physical end chemistry for each preparation.
As in single-crystal PreMR, target copies set the ASU composition. This
initial search submits one body per drawn duplex.
The current ideal-duplex builder accepts canonical DNA with 5′-OH ends.
Use separate IDs when comparing possible oligo orders for one mount.

PreMR records the supplied input hashes for all experiments before starting
Coot. `prepared/batch.json` records each named experiment, its source hashes, and
either its verified relative packet path, body and reflection counts or the
stage and reason requiring review. One problematic row can leave other
crystals ready for Phaser. A mixed result exits with status 2. The individual
layout, parts and search folders retain their ordinary formats. The batch
requires a fresh output directory and preserves prior or interrupted attempts.
An interrupted batch shows the last completed rows and any pending work.
Run `premr verify PACKET --observed-mtz ORIGINAL.mtz` to replay the original
flag selection. The working packet itself verifies after relocation. Each
numbered search retains its native log, returned models and map coefficients.
Use `nasolve premr run prepared/datasets/crystal-A/search --timeout 600` for
one standalone experiment.

### Prepare one repeat from a saved search

**How much DNA belongs in the asymmetric unit?** A threefold design
describes the strands and pairs. For a one-arm search the crystal must
also support a finite threefold rotation, and independent evidence must
support one third of the molecule per ASU. A screw axis alone can carry
a strand into the next cell. In P1 or P3₁ a design can repeat even though
the crystal cannot produce the other two arms this way.

Start with a prepared batch or reopen a campaign with zero new searches.
Use the packet and centre it prints. In this example `CASE` is the dataset
ID and `G` names the centre strand. A preparation-only batch uses
`prepared/datasets/CASE/search` instead.

```sh
nasolve campaign premr CAMPAIGN --max-new-searches 0
nasolve premr prepare-repeat CAMPAIGN/placements/cases/CASE/duplexes --centre G --out repeat-trial
nasolve premr verify repeat-trial
```

The last two commands need only the saved three-arm packet. The first
can show a different path after relocation. Supply a fresh output outside
the parent. A centre that starts at drawing G4 still takes `--centre G`.
The stored oligo order determines the cut. The arm label follows the
physical parts even if Phaser numbers the single model `body_001`.

* **Check the inputs.** The parent must contain one full target, all
  three original Coot duplexes, the drawing or physical layout and
  the recorded original Free R selection. The command checks every body,
  regenerates the site mapping and chooses an arm away from the centre
  ends when possible. The new folder holds `origin/repeat.json`, the
  chosen model, the full target and the same working MTZ. Inspect the
  ASU size and the full target size separately.
* **Check the observations.** The command inherits the original selection
  record. It never needs to copy the full measured file. Add
  `--observed-mtz ORIGINAL.mtz` to `prepare-repeat` to recheck that file,
  its flags and the literal signed working indices. Ordinary `verify`
  with the same option checks the original selection using symmetry
  equivalence. A packet made with `--work-mtz` alone has no such record.
* **Choose a search.** `UNPLACED` means preparation ended before Phaser.
  `nasolve campaign premr CAMPAIGN --dataset CASE --review-ranks` resumes
  the full target with its declared alternatives. If the ASU supports
  one arm, run `nasolve premr run repeat-trial --timeout 600` separately
  and [inspect its own written rank](#follow-the-strands-across-three-crystal-images).
  Check existing numbered results first. Preparation inherits the parent's
  search order and output retention unless you set `--keep-placements N`.
  It leaves the campaign and prior runs unchanged.

**3T18 control.** The published order gave 186 nucleotides in seven
strands. The known P6₃ crystal had 62 per ASU. One arm covered 62
sequence positions shared across three images. The three occurrences
G1, G19 and G37 represent one physical centre start and two internal
sites. Simply tripling the model would add an extra phosphate group.
A fresh Coot 1.3.3 build reproduced all three duplexes. Both preparations
used 1,909 working amplitudes and excluded the same 99 measured Free
reflections. The flagged amplitudes came from an archived French–Wilson
conversion using working-data priors. Another 727 original rows outside
the measured work and test sets stayed out, including 44 flag-zero rows.
This known case tests preparation only. It leaves the choice of centre
cut and the location of the molecule unresolved.

For a different arm, a paired core, a bend, or a declared work-only input,
use the [explicit parts route](#choose-a-repeat-from-the-drawing).

### Run and resume a drawing campaign

Run `nasolve guide --route campaign` to see the choices without starting
a job. Once an existing campaign has written ranks, its terminal output
includes the command to review them with `--max-new-searches 0`. Use
the workflow or execution directory it prints. A fresh manifest can
still build Coot parts with this search limit.

The batch and campaign show `THREEFOLD_DESIGN` when the ordered sequence
and pairs support one representative arm. This is a separate hypothesis.
A compatible setting gives a [separate preparation command](#prepare-one-repeat-from-a-saved-search).
It works even if you moved just the placements folder. Check the ASU
contents independently before using it. `NO_THREEFOLD_DESIGN` describes the drawing. An older batch without
that measurement stays unassessed. None of these messages chooses a search.

`INSPECT_COMPLETE_RANK` means the whole model is present. Read the separate
rank review and inspect any `REVIEW_CRYSTAL_CONTACTS` before handoff.

From the folder containing the manifest above, this command prepares the
original observations and ordered duplex models, searches each ready crystal
and authorizes one connected alternative if the duplex placement warrants it.

```sh
nasolve campaign premr collection.json --out drawing-run --build-whole-on-fallback --timeout 600
```

Coot constructs the individual duplexes first. On a qualifying placement,
packing or crossover failure, the whole-model constructor uses that row's
original duplexes, ordered centre and directed axes. It places the three rods
using their crossover geometry. Phenix regularizes the connected molecule
without diffraction in an isolation cell. The written model must pass the
constructor's strand, sugar, phosphate and close-contact checks before Phaser
can search with it. Each whole search uses the same working observations and
composition as its duplex parent. This option supports one seven-strand
physical target comprising three duplexes. Ambiguous cuts, unsupported
geometry and additional target copies produce a review with its reason.

The manifest entry writes the ordinary `batch-prepare` output under
`drawing-run/prepared/`. Read `drawing-run/placements/progress.json` for
each native rank and its next action. Run the following command to continue
from the staged files, including after moving the workflow directory. Resume
checks the queued parts against their original search before any new launch
and checks the recorded owner of an interrupted geometry calculation.
For a script, add `--json` to receive one JSON document on standard output.
Progress messages from model construction go to standard error in this mode.

```sh
nasolve campaign premr drawing-run
```

The two-command preparation and search example above remains available for
inspecting the work-only MTZ before the first search. Either entry accepts
`--build-whole-on-fallback`. Omitting it keeps the ordinary duplex search.
Give `--dataset ID` once per desired row to limit the set. Use
`--max-new-searches N` to cap new Phaser runs on this call, including the
alternative. With zero, a new raw manifest still runs Coot to prepare its
declared rows. The connected geometry and any new Phaser run wait. The default
Phaser allowance is 1200 seconds per search. [Warnings and stops](campaign-execution.md#phaser-time-limits)
apply to both commands. The examples with `--timeout 600` deliberately
request ten minutes. The optional isolated
geometry step has a separate limit of the lesser of 300 seconds and the
initially declared search timeout. A stopped technical geometry failure can
be retried explicitly with `--retry ID whole --timeout SECONDS`, up to 300
seconds for the new geometry attempt. If Coot preparation is interrupted before
it records a final status, the command reports the last saved rows and
requests an owner check before starting a fresh preparation directory.

To supply a prebuilt alternative yourself, build a whole search body from the
**same prepared parts** and declare it before the first search. For instance,
the manifest's `crystal-B` uses physical centre strand G starting at drawn
position 3.

```sh
nasolve premr whole --parts prepared/datasets/crystal-B/parts --centre G --strand-start G=3 --regularize --out whole-B
nasolve campaign premr prepared --out placements-with-whole --whole-sibling crystal-B whole-B --timeout 600
nasolve campaign premr placements-with-whole
```

The second command starts a fresh experiment. The third reconciles its
numbered attempts and resumes unfinished work. An existing verified
placement stays in its original numbered search. A timeout or native failure
requires an explicit fresh attempt, for example
`nasolve campaign premr placements-with-whole --retry crystal-B duplexes --timeout 900`.
A process whose shutdown cannot be verified holds further launches.

An imported numbered run must also match the native hand policy. A standalone `premr run --fixed-space-group` experiment remains available for its own verified handoff. The ordinary drawing campaign searches the native default hands.

The whole-body alternative inherits the **identical signed working
amplitudes, uncertainty values, original integer flag assignments and target
order**. The runner tries it at most once in ordinary continuation, when
Phaser reports no placement, a documented last packing table accepts zero
solutions, or every fully verified written rank has an out-of-range directed
crossover. The default O3′–P screen is 1.20–2.10 Å in the written crystal
image. A failed seam can require a different crystal image, a register change
or a junction rebuild. Inspection decides which applies. A rank with missing
arms or unresolved coordinates goes to coverage review. A constructor hold
keeps the model and its geometry decision out of Phaser.

Use `--review-ranks` on the search or its saved directory to check the written
model against the strand order and drawing. For example, `nasolve campaign
premr placements-with-whole --max-new-searches 0 --review-ranks` reads the
existing models. The same option works on a raw collection manifest or its
resumed workflow directory. A preparation interrupted before placement
produces an empty list of rank reviews.

For each unchanged seven-strand assignment the campaign adds a
[three-way strand comparison](fixed-track-register.md#compare-all-three-assignments).
The original `rank-reviews/v2` action and files remain intact. A successful
check writes a separate `rank-reviews/cyclic-v1/.../comparison.json` below
the placement directory. In `rank_reviews[].cyclic_review`, `COMPARED` means
all three readings are accounted for, including any missing sites or
holds. `UNASSESSED` explains why a comparison was unavailable. Neither
state changes a placement or starts a refinement.

The printed command uses the current input paths and saves a new HTML
page in your working directory. Run it outside the campaign. If the
campaign moves, repeat the rank review to print updated paths.
For scripts, `html_argv` in the JSON keeps relative inputs and writes
to standard output. Run those arguments from `placements/` within a
drawing workflow, or the checked plan directory for a direct campaign.
To save a page outside the campaign, append `--out /absolute/path/to/NEW.html`
using an existing private directory. The viewer rebuilds from the bound
input files. To carry a specific choice forward, use the
[checked seed command](fixed-track-register.md#use-a-reviewed-comparison)
with that rank's model, ledger, target and complete companion JSON.
Reopen the choice with `--inspect` and the same comparison to check both
carbon attachments and the actual terminal mates on the written atoms.
Keep the original action even if the seed writes successfully.

Fragmented paths lead to strand review. For an unchanged connected register,
the review visits every occupied nucleotide heavy atom on the **written
rank**, using its actual author chain, residue number, insertion code and
atom name. The constructed register supplies the ordered physical strands
and rods. The `topology-fit` installation extra supplies the spatial
neighbour search. The review reports interresidue contacts below 2.2 Å within the
ASU, excluding direct and two-bond covalent neighbours, and directed contacts
below 2.2 Å to nonidentity crystal images. Reciprocal image contacts appear
in both directions with their operators. Missing crystal information or an
unmapped atom inventory requires review. The receipt lists omitted
hydrogens and non-nucleotide residues, and a model containing non-nucleotide
residues requires a separate check of those contacts.

In the same report, the review compares every named hydrogen-bond distance
at both bases of each supported two-base sticky end under one proper crystal
image. The 40 Å search radius and four reference standard deviations define
an inspection screen. Multiple assignments can pass it. Missing partners
lead to crystal-contact review. A short-contact or coverage flag keeps the
rank in review even when the sticky distances pass. Each rank keeps both
measurements in `rank-reviews/v2/` inside the placement directory
(`RUN/placements` for a raw-manifest workflow). Earlier v1 receipts keep
their original paths. A crystallographer can inspect the
measured alternatives before choosing a model for PostMR.

To reuse a native search on initial intake, supply
`--existing-run ID duplexes PREVIOUS_PACKET NUMBER` (or role `whole`).
The reader compares the ordered strands, search-model bytes and order,
original measurement and flag provenance, signed work rows, target copies
and effective Phaser parameters. A matching, replayable numbered search is
copied with its real log and written ranks. Different settings, models,
observations or an unavailable numbered receipt leave that experiment in
review. Other admitted experiments can proceed.

Read `datasets[ID][ROLE].status` and `next` even when the campaign command
completes normally. A historical packet supplied with `--work-mtz` can
have identical signed working rows but no record of the original Free R
selection. That comparison returns `PRIOR_REVIEW` and leaves the historical
run untouched. Inspect it separately with `premr verify PREVIOUS_PACKET
--run NUMBER` and `premr pose`. Only a verified original selection can
establish which measured rows were withheld.

The execution directory contains `plan.json` (the frozen parent and optional
sibling inputs), `progress.json` (all attempts, native evidence, per-rank
geometry and next steps) and portable `cases/ID` directories. Use the
per-rank `premr pose` command from the execution directory to inspect the
physical strands. For a chemically complete rank, `premr handoff` takes an
explicit rank and the original receiving NASolve dataset configured with the
same search model and measured flags. The campaign assigns no rank. Each
native score remains tied to its crystal, space-group/search policy and
actual written coordinates. The ordinary `campaign plan` and `campaign run`
interfaces remain available for existing dataset trees.
Under the original-manifest entry these paths are relative to
`drawing-run/placements/`. Each triggered connected-model construction keeps
its own `cases/ID/whole-builds/attempt_NNN/whole.json` and native evidence.
When `--existing-run ID whole PACKET NUMBER` is supplied for an on-demand
model, the earlier search stays separate until its physical model, native
search parameters and original working observations match the new writer.

Use `--review-ranks` to see the end contacts for written whole ranks.
A handoff command identifies an available path. Check the crystal setting,
short contacts and unresolved ends before using it. A positive review
requires more than having a coordinate for every tip.

### Consider a reviewed model from another crystal

For a blind comparison either pause private donors or [restrict a fresh
campaign to audited originals](birch-source-audit.md#restrict-a-new-drawing-campaign).
The latter pins an explicit set of donors. The mixed-library workflow below
continues to apply to ordinary campaigns.

After the first drawing search pass, `nasolve campaign premr` checks the local private donor library by default. It lists failed or held crystals first. For each possible starting shape, the advisory gives the source crystal, model checksum, measured nucleotide count in its asymmetric unit, the receiving crystal's cell and original working/free partition, and the sequence or junction checks required before a new search. The recipient's observations always come from its own verified packet. Any later rethreading and Phaser search take a separate, explicit action.

The default writable registry lives under the execution directory at `private-library/`. Set `--donor-library DIR` or `NASOLVE_PRIVATE_DONOR_LIBRARY` to share one across local campaigns. A curated Birch collection supplied as that directory is read-only; contributions then go in the campaign-local registry. Use `--birch-library DIR` or `NASOLVE_BIRCH_LIBRARY` for an additional read-only collection. Its catalogued, hand-built coordinates need the named source anchor from the card, for example `--donor-anchor Manuscripts /path/to/local/manuscripts`. A specific published reference can also be nominated with `--birch-donor COLLECTION NAME`. A shared registry stores reviewed coordinates and source facts. Diffraction arrays and Free flags stay with the original experiments.

To disable both contribution and discovery, start or resume the drawing campaign with `--no-private-donors`, or put `"private_donors": false` at the top of its input manifest. The option persists across interruptions and plain resumes. `--private-donors` explicitly reenables it. Switching off applies to subsequent actions. Earlier numbered results and donor receipts keep their original evidence. After moving a shared registry or correcting its location, pass `--donor-library NEWDIR` again.

The personal switch `nasolve configure private-donors off` takes precedence
over a campaign's choice. `nasolve configure private-donors status` displays
it. Setting it to `on` allows lookup and contribution again in campaigns
whose own switch is enabled. A pause also writes a
`.private-donors-off` marker beside the active configuration. Keep them
together when moving settings. Only an explicit `nasolve configure
private-donors on` clears it. If you paused on an older build, issue
`nasolve configure private-donors off` once after upgrading to create the
marker. Checking status alone leaves the settings untouched. Older builds
may ignore the marker. Use the updated installation for private work. An enclosing
workflow pause also applies when resuming `placements/` directly. Re-enable
from the outer workflow.

When a manual donor lacks an observation digest, a matching point group
and cell (each parameter differs by less than 0.02 Å or degrees) suggest
a possible self-match even after a screw-axis reassignment. This can also
exclude an independent isomorph. Reconcile the source before transfer.
A Birch motif key describes a design. It need not name a curated search
template.

**Check a shared library without running another search.** Start from a
completed drawing campaign called `recipient` and a private donor folder
called `shared` that already contains a reviewed entry. The first command
saves the folder for this campaign. The second reuses it. The last two
pause both lookup and contribution, then test a plain resume.

```sh
nasolve campaign premr recipient --max-new-searches 0 --json --donor-library shared
nasolve campaign premr recipient --max-new-searches 0 --json
nasolve campaign premr recipient --max-new-searches 0 --json --no-private-donors
nasolve campaign premr recipient --max-new-searches 0 --json
```

With the personal preference enabled, the last two calls must show
`"private_donors": {"enabled": false}` and omit suggestions. They leave
the earlier results in place. To resume participation, add
`--private-donors` to the last command. A subsequent plain resume should
again give the same advice if the inputs and library are unchanged.
In a replay with two copies of a completed campaign, a 3T17 entry in
the shared folder prompted a sequence and junction review for both
899 crystals. Both stayed on hold. Neither underwent another search.

A campaign source becomes eligible after a scientist inspects its independently refined final coordinates. Put those coordinates and `review.json` in `placements/cases/CASE/reviewed-donor/` or pass `--reviewed-donor CASE MODEL REVIEW_JSON`. The report requires the following fields. Supply the `coordinates` entry as a path within that case folder for automatic discovery.

```json
{
  "schema": "nasolve.private-mr-donor-review/1",
  "disposition": "REVIEWED_SOLUTION_FOR_LOCAL_MR",
  "case": "source-crystal",
  "coordinates": "inspected.cif",
  "model_sha256": "<inspected-model SHA-256>",
  "observations_sha256": "<source work_selection.source_sha256>",
  "target_sha256": "<source ordered-strands SHA-256>",
  "asu_nucleotides": 126,
  "reviewer": "<reviewer>",
  "basis": "<inspected map, register, chemistry and refinement evidence>",
  "lineage_complete": true,
  "ancestors": []
}
```

List each ancestral model and crystal in `ancestors` with its `model_sha256` and `observations_sha256`. An empty list declares an independent source. A refined whole-molecule checkpoint must match its own cell, space group, measured nucleotide count and ordered DNA. The comparison allows a cyclic change of cut only in an identifiable central strand. It uses directed strand paths, end polarity and the ordered arm cycle to nominate related targets that need rethreading. A published donor with a fractional-molecule asymmetric unit still requires the operator to declare the recipient's measured contents. A changed nick, phosphate convention, junction or end register needs inspection in the rebuilt recipient.

The advisory excludes own-crystal and descendant models, circular lineages, raw ranked placements, and previously attempted donor coordinates. To record an earlier trial outside this execution, use `--previous-donor CASE MODEL TRIAL_RECEIPT`. Only a distinct recipient experiment can test a suggested shape. A conventional AutoMR `SOLVED` checkpoint still needs a source-bound review and explicit handoff to the drawing campaign. Suggestions and exclusions are saved in `donor-advice/`; existing executions can resume without migration.

### Look up a local triangle template

**Compare arms** on a Birch card opens the side-by-side chart. Match
the molecular repeat and crystal setting, then compare each strand's
length, overhang and three paired tracts. A 31 nt strand in 3T17 has a
6/17/6 partition. The equally long 3T18 strand has 5/18/6. For P1
compare each arm separately. The angle uses least-squares tangents
through the first and last 3, 5 or 7 base-pair midpoints on a registered
duplex. Check all three windows before borrowing a shape. An end angle
alone cannot tell you the direction or location of a bend.

In the local v4 collection, use `current/arms.html` for the chart or
`current/arms.json` for `nasolve.birch.arm-comparisons/1`. Each card
also has an adjacent `arm-comparison.json`. Look up the library-relative
`arm_comparison` path and SHA-256 in the template index or motif parent.
Run `python3 check_collection.py` from the collection before reuse.
Unknown counts stay null. Design partitions, observed strands and controls
are separate records. Older collections still support their existing
lookups. The chart adds no automatic donor selection or search eligibility.

Open **Birch Design Library** from the laboratory Desktop, ScienceCheckouts, or its first selection in Exemplary Images. The shared entrance is `Models/NASolve-MR-Library/index.html`. Choose a study or enter a motif or PDB name. The collection has 39 motif cards, 149 design and collection records, and 100 deposited coordinate files. Each parent offers symmetric and asymmetric forms. A form without a verified counterpart says so.

The design and crystal buttons show different observations. The drawings give the published arm and junction dimensions. The crystal view rotates measured C1′ positions from the chosen deposition and lets the reader pick a distance. The sequence table compares the paper strands against the deposited polymer entities and identifies cyclic offsets. Crystal symmetry and molecular symmetry have separate fields. Within the 21₇ blunt family, for example, 9PM3 has the symmetric G|A design and 9Y3B has the asymmetric [001] design. A local MegaAsym collection and a historical laboratory model are identified separately from a PDB deposition. [Blunt-force assembly](https://doi.org/10.1038/s41467-026-69973-1)

Birch and Pine can read every version through the shared `current/motifs.json` catalogue and its parent card files. Supply the `current` directory to the command below to rank the 18 seven-strand drawings with a checked three-interval partition. The other forms remain available for inspection and subsequent qualification. Diffraction links, original public coordinates and source records stay with the local collection.

~~~bash
nasolve premr templates TEMPLATE_COLLECTION --like 3T16 --exclude 3T13 --json
~~~

Given a curated target in `index.json`, the reader keeps its topology and compares the complete arm length first, followed by the middle paired length and the sum of the two directional flank differences. Drawing ties share a rank. Deposited resolution then name sets their display order. The reader omits the target, recorded aliases and explicit exclusions. It reads index metadata. Adding `--check-cards` verifies each returned card's bytes. The collection's `lookup.py` provides identical lookup when the active branch predates this command. Relative file references let the collection move with the user.

All 18 drawings built three Coot 1.3.3 duplexes and reproduced the complete physical nucleotide inventory using `premr repeat`. Twelve have an exact sequence/register match and permit a three-arm crystal orbit with all six crossovers assessed. The remaining six retain individual measured duplexes and explicit sequence, crossover or space-group qualifications. Source gaps stay visible even in a registered orbit. The 2T5 (8SZ5) and 3T15 (8SJP) cards identify the open assemblies observed in the crystal. Their measured duplexes remain usable for fragment searches. The base 2T8 entry is P 63 8DAG. The author’s original tertiary-chirality figure session names the fused 8DAG model. [Design study](https://doi.org/10.1073/pnas.2321992121) · [Base 2T8](https://www.rcsb.org/structure/8DAG)

**Validation, 9 December.** The installed drawing lookup and the standalone collection reader agreed after moving the files and withholding both target cards and their coordinate files. The unfiltered Birch suite passed 13,817 tests and 321 subtests, with two opt-in native modules skipped. The local collection check verified 951 files. All 101 distinct measured views, including the historical 899 model, opened offline and reproduced picked distances. All 6,812 public sugar positions matched the original mmCIF Cartesian coordinates. The ordinary lookup applies to the 18 registered drawings. Local evidence is under the everyday checkout at `branch-artifacts/birch/2026-12-09-tertiary-library/evidence` and `branch-artifacts/birch/2026-12-09-extended-library`.

The 18 registered base drawings cover 2T3, 2T5, 2T6, 2T7, 2T8, 2T13, 3T7, 3T12 through 3T18, 4T7, 4T17, 4T24 and 4T28. A prospective search can use the target drawing while its solved coordinates stay closed. Eligibility of a whole donor for cutting requires the source strand/image correspondence and the target’s physical junction and nick assignments. [Transfer controls](campaign-model-roadmap.md#select-measured-mr-templates-from-a-drawing) · [Variant curation and donor criteria](campaign-model-roadmap.md#curate-variants-under-each-parent-design)

For an independent comparison, [audit the Birch sources](birch-source-audit.md)
before looking at measured coordinates. Under an audit, apply the same
`--exclude-family` and `--original-only` choices to both the template
shortlist and `borrow-bend`. The retrospective arm comparison below
deliberately opens the recipient.

### Compare a donor and recipient

Before borrowing a bend, check where each helical strand crosses a junction
and which base faces the centre strand's 5′ end. Use two named records in
a local Birch collection. For registered crystal sites use a NASolve
installation with the `topology` extra for Gemmi. The donor comes first.
Omit `--html` and `--out` for a text summary. The HTML file works offline.
To save HTML or JSON, choose a new filename in an existing folder.
Omit `--out` to keep using standard output.

```sh
nasolve premr templates TEMPLATE_COLLECTION --compare-arms 3T17 3T18 --html --out donor-arms.html
nasolve premr templates TEMPLATE_COLLECTION --compare-arms 3T17 3T18 --json
nasolve premr templates TEMPLATE_COLLECTION --compare-arms mega-a2t7 9ZYW
nasolve premr templates TEMPLATE_COLLECTION --compare-arms 9NKA 8D93 --stitch-max 6.5 --html --out starting-gaps.html
```

This is an explicit retrospective read of both designs. For a withheld
target, continue to use `--like` and `--exclude`. Adding `--check-cards`
checks the returned cards and their linked arm charts where present.
The v4 text shortlist shows arm size, unpaired nucleotides, crystal setting,
any observed tract mismatch and available angles from the index alone.
Neither comparison nor inspection changes the order of eligible templates.

For each structure, the comparison still lists measured O3′–P distances
above 2.2 Å. It applies the [starting gap screen](#which-gaps-are-worth-trying)
only to those entries. For example, all five listed steps in 8D93
(2.931–3.117 Å) fall in the routine starting range. The partial 9NKA
drawing does not support a complete arm mapping. Unknown measurements,
sample end chemistry and the stricter intake for an intact donor remain
separate. In JSON, `stitch.source` and `stitch.recipient` follow each
side's `measurement.long_links` in order, or are null without that list.

| What to look at | How to read the comparison |
| --- | --- |
| Arm lengths and junctions | Read the axis strand 5′ to 3′. The three paired tracts follow the return strands in that order. A nick within the central tract splits its oligo runs but leaves one tract. The overhang is additional. Deltas are recipient minus donor. |
| Centre opening | The yellow diamond above the bar marks the base opposite the designed start. Check the other end as well. The crystal site may be shared between copies. Its phosphate inventory and the mounted sample's end chemistry require separate checks. |
| Three possible arm assignments | Cycle the intact arms in their drawn direction. A full comparison requires a one-to-one assignment of all seven strand paths. A count-only comparison leaves the strand mapping and cut unknown. No assignment is selected. |
| Measured bend | Expand the evidence for the paired slots used at each end of the observed duplex. Angles use the 3-, 5- and 7-pair windows in the card. They do not locate the bend or determine its direction. |
| Crystal copies | Compare the design size, sugars in the asymmetric unit and actual space group separately. For a registered assembly, inspect the original sites, image operators and long or missing O3′–P links in JSON before considering transfer. |

For example, 3T17 and 3T18 both have 31 nt per long strand. The paired
tracts change from 6/17/6 to 5/18/6. The 3T17 measurement also has six
O3′–P spans above 2.2 Å inside the arms. All six strand crossings at the
three junctions are short. For registered Birch assemblies the comparison
also reads the linked mmCIF. The JSON field `start_images` lists the mapped
author sites and deposited atom occupancies for all designed starts. The
3T17 drawing specifies a hydroxyl, while 8SJR B99 contains P, OP1 and OP2.
This same site also occurs inside the strand in other crystal images.

Check how strongly the measurement depends on the chosen segment.
With three paired positions at each end, 3T16 measures 73.3° and 3T18
measures 59.2°. With seven, the order reverses to 34.7° and 41.3°.
Keep the window alongside the angle when choosing a region to test.

The 2T7 card resolves to 8D93 even if looked up
by its 3GBI alias. In P1, the catalogue comparison of 7U3O and 9ZYW gives
21/21/21 versus 20/21/22 nt. Use the exact record key when an accession
names multiple designs. A control outside the template index stays outside
the donor list. Missing lengths remain unknown and a reported zero stays zero.

**In a completed drawing campaign**, use the existing private donor switch.
To enrich an earlier local contribution, submit its checked card once from
the current collection. This writes to the private registry. The following
example allows zero new searches.

```sh
nasolve campaign premr CAMPAIGN --max-new-searches 0 --birch-donor TEMPLATE_COLLECTION 3T17 --json
```

When candidates exist, open `private_donors.arm_report.relative_path`
under `CAMPAIGN/placements`. Each candidate's `arm_comparison` records
the supporting counts and source references. Keep these pages local.
If a contribution fails verification, check the saved library setting
and explicitly rebind the intended `--donor-library` on the next attempt.
Ordinary dataset campaigns retain their own checkpoint shortlist.
An operator still chooses any span to resequence and tests the resulting
body against the recipient's working data and crystal contacts.
[Privacy settings and resume](drawing-to-coot.md#revisit-a-held-crystal-when-a-neighbour-becomes-available)

### Choose the search model and the chemistry stage

The practical question is whether a change will help Phaser recognize the scattering body. A resolved placement changes the job. The job then becomes building and testing the actual sample chemistry in its density.

| Starting material | First route | Reason to try a sibling |
| --- | --- | --- |
| Usable placement, partial solve or refined checkpoint | Enter PostMR or checked Cedar refinement at that placement. Preserve the coordinates, original observations and Free R flags as the parent. | Revisit placement only if maps, register or propagation through the crystal contradict it. This is the first route for the mixed FANA/DNA paper structures. |
| A drawing and an unplaced model of similar shape | Use PreMR to select a geometry-matched canonical duplex, measured neighbour or whole body. Try the intact duplex first when the junction bend is uncertain. Place against working amplitudes, then apply the target card in PostMR/Cedar. | If multiple arm arrangements plausibly fit, retain a partial body or a different declared slice. Pine can re-express a placed molecule after the actual connections and protected spans have been established. |
| Chemistry likely to change the duplex or junction shape appreciably | Prepare a chemistry-aware search sibling when the component stereochemistry, linked polymer geometry and model construction have independent support. An all-FANA target is a candidate for this trial. Keep a canonical control with the same physical register. | If the modified search stalls, reopen the original canonical parent, place that body, and reapply the target card downstream. A sugar relaxation can shift ordinary neighbours, so deleting the fluorines from an already relaxed model does not reconstruct the original parent. |
| Repeated triangle or a metal-bearing helix | Use the drawing to decide which intact body and which safe cut are plausible. Keep the coordinating duplex together. The proposed metal, donors and neighbouring bases remain explicit in the target record. | Compare an uncut sibling to a physically labelled slice only where both flanks and their partners clear protection. Keep crystal copy placement, real 5′/3′ ends and ASU boundaries distinct. |

Both search siblings keep the same target sequence, chemical declarations, reflection membership, search budget and ASU hypothesis. Record any intentional difference in scattering content or body size. Compare work-set placement, maps and physical connections before checking the held-out refinement result. A weak partial placement can still seed the next duplex. A high TFZ that leaves disconnected strands needs review. With a drawing alone, the strongest result is a traceable geometrically qualified model that is ready for a future search.

**Available now.** NAPrep exports a reviewed drawing register or an AlphaFold handoff. Birch stages canonical search models and measures written Phaser placements. PostMR, Cedar and Pine have qualified operations for particular received models, components and crystal connections. Automatic family-wide template ranking, a general chemistry-aware PreMR constructor and retry across these two search routes are planned. [Campaign experiments and acceptance criteria](campaign-model-roadmap.md#asymmetric-drawing-campaign-and-fana-controls)

### Assign predicted strand copies from the drawing

A sequence can occur several times in a crystal design. AlphaFold's chain letters identify copies in its output. The drawing identifies which physical strands pair. Use the whole prediction and the reviewed duplex layout to assign the copies before cutting out an arm for Phaser.

```sh
nasolve premr parts --target-sequences target.txt --layout layout.json --naprep-handoff prediction --out predicted-parts
nasolve premr repeat --parts predicted-parts --centre G --out repeat.json
```

For a prediction prepared outside NAPrep, use `--parent-pdb canonical-oh.pdb` in place of `--naprep-handoff prediction`. Supply one complete canonical DNA model with the same strand IDs and 5′-to-3′ sequences as the target, numbered from 1, with a hydroxyl at each physical 5′ end. The search bodies keep the parent's occupancies and use a uniform B of 20 Å². A phosphate at an internal cut stays with its residue.

PreMR compares one-to-one assignments among strands of identical sequence. It counts the drawn A:T and G:C donor–acceptor distances within 2.2–4.0 Å using NARestraints' atom names. This range ranks assignments. Each strand keeps its direction, register and physical ends. The record includes the winning count, runner-up, literal-label count, contact definitions and source fingerprints. If the best count ties, inspect `copy-assignment.json` and supply a known assignment such as `--strand-copy A=C` in a fresh output directory. Large designs with more than 4,096 possible assignments also need explicit copy information. A unique assignment still needs independent testing against the crystal contacts and diffraction.

In a seven-strand 3T17 prediction, the drawing-compatible assignment supported 220 of 225 contacts. The next assignment supported 158 and the literal chain labels supported 42. In a matched work-only Phaser comparison, the literal labels gave TFZ 10.2 and put three intended strand crossings 55.8 Å apart. The drawing-compatible body gave TFZ 6.5 and all six O3′–P distances were 1.34–1.73 Å in one set of crystal images. An independent search through the command above gave TFZ 6.3 and reproduced the short crossings. No experimental target coordinates were used to assign the copies.

The same unchanged arm produced one native placement on the separate 5LNA crystal (TFZ 12.4, LLG 260, 2,255 working amplitudes, 120 original test reflections excluded). The six prescribed crossover partners fell into three O3′–P separations of 1.81 Å and three of 0.84 Å under the same finite rotation. The shorter contacts require chemical recovery. The two earlier straight or sugar-adjusted controls each left at least one crossing more than 25 Å apart in every written placement. The search used canonical DNA. The five-lock mutation schedule and refinement are separate tests.

Libraries extracted from a parent use `nasolve.duplex-parts/2`. They retain the parent PDB and, for NAPrep input, the sequence file and provider record. Verification reconstructs each arm from these inputs. Coot-built libraries continue to use `nasolve.duplex-parts/1`.

### Choose a repeat from the drawing

With the complete design and its duplex library in hand, name the physical centre strand. This choice takes no diffraction file. The report gives every corresponding site on each of the three arms and the one pair of real termini on the centre strand.

```sh
nasolve premr repeat --parts PARTS --centre G --out design-repeat.json
nasolve premr prepare --parts PARTS --asu-repeat design-repeat.json --observed-mtz OBSERVED.mtz --free-label FreeR_flag --test-flag-value 0 --out repeat-trial
```

The first command rotates the three axis strands, the three crossover strands and the centre by a third of its length. It verifies the sequence, antiparallel pair assignments, duplex side and position of every physical site. It prefers a representative without a centre terminus when the declared numbering permits one. Use `--body body_002` on this first command to choose a specific eligible arm. The equivalence applies to the canonical base and pairing design. The physical centre has a single nick and modified sites require their own chemistry.

The second command declares that one repeat supplies the scattering in this experiment's asymmetric unit. The reflection setting must permit a threefold rotation that returns the molecule to the same place after three applications. A screw that advances along the lattice does not meet this condition. If the asymmetric unit contains the whole design, choose the arm with `prepare --parts PARTS --body BODY_ID`. Phaser then searches for that same partial model with the scattering from all the physical strands. The crystal setting alone never chooses an arm. Complete-molecule searches retain their existing defaults. A successful repeat placement still needs chemical and crystal-image review before assembly.

Before starting Phaser, check the sizes printed by `premr prepare`
and `premr verify`. For the 3T18 repeat, NASolve reports 62 nucleotides
in one repeat and 186 across the design. Confirm that the smaller count
fits the crystal contents. Both commands describe the same assumption.

### Use a duplex or a protected crossover slice in ordinary AutoMR

Start with one intact duplex from a threefold drawing. A physical mutation card marks the protected sites even if the search body itself contains canonical DNA. With a common-coordinate parts library, `--junction auto` can retain a real crossover inside the body. It checks the two flanking nucleotides and their paired partners on every physical copy. The ranking favours keeping crossovers intact, fewer representation seams, then greater strand distance from the nearest declared protection. To preserve a whole helix such as one bearing a bound metal, specify its physical axis with `--keep-duplex`. An explicit sulfur recipe protects both named neighbours of each phosphorothioate, and the report binds the original chemical inputs. The current slice constructor uses the canonical D-DNA frame. An automatic request keeps the intact duplex when no permissible cut exists. A specific unavailable cut produces an explanation.

```sh
nasolve premr slice --parts PARTS --centre G --mutation-card physical.txt --out duplex
nasolve premr slice --parts PARTS --centre G --mutation-card physical.txt --junction auto --out alternative
```

For a specific cut, use a drawn strand and residue such as `--junction A:8 --after-slot 16`. The output contains an ordinary `model.pdb` and `nasolve.txt` plus `slice.json`, which maps each model site back to the three physical strands or strand segments it represents. The search card contains the actual canonical search fragments. Keep the physical target card for chemical construction after placement. The search body gets no extra terminal phosphate at a representation seam. A cut through a sugar protected by the card, or through its paired flank, is excluded.

After ordinary AutoMR has returned a one-body PDB and map, inspect the actual molecular connections. This readout currently requires the work-only amplitude/sigma MTZ used for that run. It binds the complete rigid-body transform and the full indexed working amplitudes in the original setting. The chosen finite operator applies to the entire assembly, including all three powers and their lattice translations.

```sh
nasolve premr junctions --slice alternative --parts PARTS --mutation-card physical.txt --automr-run DATASET/AutoMR/run_001 --work-mtz work.mtz --out images
nasolve premr junctions --slice alternative --parts PARTS --mutation-card physical.txt --automr-run DATASET/AutoMR/run_001 --work-mtz work.mtz --generator=-x+y,-x,z --out pine-inputs
```

Choose an operator reported for that placement. The second command measures each seam and true crossover and writes Pine’s registration, discovery and continuation files. An orbit intersecting a real strand end or lacking an endpoint atom remains visible. Only a complete orbit of three declared, measurable edges can become a continuation request. A graph declaration gives the chemical intent. Before enabling forces in refinement, use the native interpretation of the receiving coordinate model and the original observed data and flags. [Joint crystal-phosphate refinement](backbone-chemistry.md#two-crossovers-in-the-pdupdu-test-scaffold)

A short bond *inside* a search chain can also need interpretation. The report lists the model steps for which the three physical copies have different connectivity. In the balanced 5LNA cut, G34→G35 represents G34→G35, G51→G1 and G17→G18. Two are ordinary backbone steps. The middle copy crosses the declared ends of the linear centre strand. A threefold-averaged search model can retain that step. Locating the chemical nick in an individual molecule requires its physical strand register. The readout leaves the mounted model and its refinement registration intact.

In the locked-triangle control, the balanced drawing cut produced TFZ 8.2 and LLG 110 in its first search. A rigidly equivalent file in a different input frame gave TFZ 7.3 and the same LLG. The maximum-clearance cut kept all cuts four strand steps from the nearest lock, but gave TFZ 5.2. The matched input geometry and the two working-data searches are retained separately. Cut clearance measures what chemistry is protected. Diffraction determines whether that cut is a useful search body. On the original placement, three further ordinary cycles with two explicit symmetry phosphodiesters reached Rwork/Rfree 0.3731/0.3412. Both repeat-link classes remained present at 1.619 and 1.651 Å. This is evidence for a canonical search start and a receiving refinement path. The physical centre nick and its averaged model adjacency remain distinct throughout this comparison.

For the ordinary handoff, use the original observed amplitudes and test flags on the receiving checkpoint. If molecular replacement used a work-only MTZ, keep the full experimentally flagged observations for this step. The example assumes that the measured and PostMR-prepared models are byte-identical, as they were in the balanced canonical control.

The manual checkpoint takes a fixed-column PDB coordinate file. It checks atom records and finite positions before assigning a checkpoint number. A component CIF carries a chemical definition. A coordinate mmCIF can carry longer residue identifiers, including A1C3T. Preserve those complete files for the mixed-chemistry route below. Previous manual entries remain listable. Selecting one or starting a new ordinary round verifies the saved model and its original checksum.

```sh
nasolve checkpoints add RUN --from postmr --name "Measured placement with experimental flags" --model MR_SOLUTION.pdb --mtz ORIGINAL.mtz
nasolve checkpoints capture-native RUN --from manual-001 --out native-reading
nasolve autorefine RUN --from manual-001 --cycles 1 \
  --junctions pine-inputs/junctions.json --native-receipt NATIVE_RECEIPT.json
```

Use the actual checkpoint ID and receipt path printed for your run.
[Fit a verified cut](cif-doctor.md#fit-a-verified-cut) also covers the run’s
`Phaser/premr-placement.json` and an intact Pine `preview.json`. A generator
selects images for review. The explicit `--junctions` request enables the
existing checked constructor for all eligible links together.

In the canonical 5LNA test B16→F17 and G36→G20 each represented three
physical links. Phenix fitted **two image bonds, eight crossing angles and
six torsions**. The in-body A8→A9 and G27→G28 steps stayed in ordinary
chemistry. The real G51→G1 opening supplied no extra link. Moving the cut
in Pine brought both declared bonds inside the displayed molecule. It
created no additional restraint on the two newly visible breaks.

![The two original image links become local in the slot 9 display. Neither new display break changes the source restraints.](figures/registered-junctions.svg)

Use the explicit registration options when the registration predates the parent. If preparation changes the coordinate file, retain the measured model as the registration ancestor and use the prepared model as its child with `--registration-checkpoint`. The capture reads the inherited checkpoint restraints in Phenix, records the original and executed input hashes and writes a portable pointer in `native-reading/capture.json`. A REVIEW reading makes the native interpretation available to AutoRefine. Its grouped-link checks still decide whether both requested forces can run. Any supplemental restraint introduced for a later trial must also belong to that trial’s native reading. Restarting from a later checkpoint requires its own coordinate-specific reading.

#### What reaches ordinary refinement, and how well do the locks fit?

An installed Birch wheel reproduced the balanced search at TFZ 7.3, LLG 110. The resulting canonical coordinates went through ordinary PostMR with the low-TFZ review explicitly enabled. The prepared coordinates matched the measured Phaser model byte for byte. We paired that checkpoint with the original 2,255 working and 120 Free R observations. The installed junction reader supplied both crystal connections. The installed `nasolve checkpoints capture-native` command asked Phenix to interpret that exact model and its ordered pairing restraints. We moved both the run and the resulting native receipt before using the recorded chemistry. One ordinary cycle shortened the two gaps from 6.65/5.11 Å to 1.66/1.78 Å, with Rwork/Rfree 0.4241/0.3874. The output was a review checkpoint. The different input-frame search and the first search above are separate placements.

On a fresh copy of that balanced 5LNA placement, the Birch review and two Pine cuts specified the same two source links. We used `--junctions` with the slot 9 preview in Phenix 2.2.1-6174. The first one-cycle model matched the earlier grouped fit byte for byte. After moving the dataset we took a fresh native reading of that child and ran one more cycle with the inherited links. Both cycles used all eight terms per link. The two O3′–P distances reached 1.665 and 1.627 Å. At F17 the O3′–P–O5′ angle still measured 130.82° against 104°, and O5′–C5′ measured 1.822 Å against 1.418 Å. Keep this as a restart check under review.

For the chemical comparison we used the first placement and the same original parent. The target card adds one locked cytidine and four locked thymidines to each repeat. In one child we kept the corresponding canonical residues. In the other we constructed A1C3T and ATL with their linked chemical dictionaries. Both children used the same observations, flags, 75 pair-distance restraints, 126 angles, 87 planes and the two crystal phosphodiesters. Phenix 2.2.1-6174 evaluated both symmetry bonds and their adjoining angles and torsions together.

| Starting chemistry | One cycle Rwork / Rfree | Three cycles Rwork / Rfree | Two symmetry bonds after three cycles |
|---|---|---|---|
| Canonical DNA | 0.4165 / 0.3701 | 0.3731 / 0.3412 | 1.619 / 1.651 Å |
| Five locks per repeat | 0.4191 / 0.3757 | 0.3856 / 0.3577 | 1.632 / 1.643 Å |

The locked comparison used an explicit native coordinate mmCIF. The three-cycle canonical control was an ordinary AutoRefine return. All 20 monitored cage stereocentres per asymmetric unit retained their expected hand. Expanding the locked return into the seven design strands put all 179 phosphodiesters between 1.572 and 1.648 Å and all six physical crossovers between 1.605 and 1.624 Å. The physical inspection copy uses the drawing’s centre-strand nick convention.

A retrospective paired comparison kept the amplitude scale fitted on each model’s work set and applied it unchanged to the 120 original Free R reflections. After three cycles this gave 0.3373 for canonical DNA and 0.3579 for the five locks. The coarsest of four resolution bands accounts for most of the difference. The central 95% of 10,000 paired resamples within bands ranged from −0.0012 to +0.0422 for locked minus canonical DNA. This sensitivity check concerns these measured reflections and this particular pair of models.

The five residues were omitted simultaneously before calculating work-only difference maps. Their mean sampled density in the three-cycle locked model ranged from 1.38 to 2.43 map standard deviations. F29 had the lowest value. At 4.91 Å those measurements support placement of the nucleotides. The locked sugar identities come from the experimental mutation card. Two intended base contacts remain short at 2.10 and 2.13 Å. A subsequent comparison against 9ZS1 gave 6.16 Å RMSD over all 186 C1′ positions in the crystal frame and 5.56 Å after a single proper whole-molecule fit. The drawing supplied a usable search model. Local rebuilding and diffraction recovery remain open.

**Mixed mmCIF handling.** On this crystal, one Phenix intake rounded 109 modified-residue atom positions to five decimal places. A separately recorded input on that grid reproduced the actual native coordinates while preserving atom names, chemistry and displacement parameters. The native writer returned a usable coordinate block followed by two component blocks containing duplicate data names. We kept the entire native file, isolated the original coordinate block byte for byte, checked every written atom against the returned native model, and retained the two original restraint dictionaries separately. On the same files, the manual checkpoint importer previously marked the coordinate mmCIF and even the A1C3T restraint dictionary usable. The importer now verifies fixed-column PDB coordinates before creating a manual checkpoint and when reusing an older one. It accepts the canonical PDB. The unsupported entries remain inspectable in existing histories. The explicit dictionary identity checker accepted both actual inputs. Phenix 2.2.1-6174 supplied a bundled CCD for ATL. Its lookup found no A1C3T file, and the ordinary NASolve source resolver rejected the long name. Carrying the explicitly checked A1C3T source is therefore part of the next ordinary test. Ordinary long-ID intake still needs to distinguish coordinate and component blocks, preserve the declared atom identities and consume both ordered dictionaries. The local evidence index is `NASolve:branch-artifacts/birch/2026-12-04-ordinary-junction/README.md`.

### Follow the strands across three crystal images

Use `nasolve guide --route repeat` to see the inspection path. From a
[prepared representative](#choose-a-repeat-from-the-drawing), run the
search once. If it has already finished, begin at `verify`. Substitute
the actual run number and a written rank. Printed score summaries have
no coordinate file to inspect. For a repeat, verification distinguishes
the **assumed asymmetric unit** from the full drawing. For example, a
62-nucleotide repeat can represent a 186-nucleotide design. Verify the
crystal contents independently before using this assumption.

```sh
nasolve premr run repeat-trial
nasolve premr verify repeat-trial --run 1
nasolve premr pose repeat-trial --run 1 --rank 1 --repeat-orbits --out crossings-rank-1.json
```

For each threefold operation in the measured setting, PreMR tries the same rotation and lattice translation on the entire arm. It keeps the operator that gives the smallest **longest** O3′–P distance across all drawn crossovers. A feasible starting image bounds the lattice translations to examine. The three applications must return to the original physical position, including the lattice translation. The JSON names the generator, all three images, the distance at every crossover and any tied alternatives.

The phosphate reader measures the six angles about phosphorus and two flanking sugar angles in that same image. It records which phosphate oxygens are present. Missing measurements carry reasons. These are coordinate observations. A separate native refinement is needed to establish which bonds and angles Phenix actually restrained. The report also lists apparent neighbors from the straight duplex template where an O3′ and a P belong to different strands or lie across the one real centre nick.

In the 3T17 drawing control, Coot built three arms from the strand list and the 87 drawn pairs. Phaser searched one 62-nucleotide repeat against the experimental working reflections. All three ideal-arm placements left open crossovers. A separately frozen comparison with the historical measured structure recovered the six correct links in one common set of crystal images. A close O3′–P distance by itself was insufficient to validate a constructed junction. Inspect competing backbone paths and their adjoining sugars before handing a joined model to refinement. The [connected drawing benchmark](#can-a-drawing-built-triangle-fit-the-working-diffraction-data) tested one such local construction. [Drawing-to-locked-model benchmark](campaign-model-roadmap.md#design-first-triangle-search-bodies-and-the-locked-3t17-control).

### Inspect one placed repeat as a physical molecule

Use the run, rank and full generator printed by `pose --repeat-orbits`. Different generators for the same rank can put the intended partners tens of ångströms apart. The following operator is an example.

```sh
nasolve premr expand-repeat repeat-trial --run 1 --rank 1 --generator='-y,x-y,z' --out inspected-triangle
```

Each `pose --repeat-orbits` command prints the full operator choices,
including tied translations. Copy one of its `expand-repeat` commands.
In the 3T18 control the two rank-one arms had different shortest-gap
operators. Dropping a translation or reusing the operation number can
measure the wrong partners.

The expansion prints a [review of the unedited molecule](#review-a-placed-repeat-after-editing)
and a separate [strand assessment](register-doctor.md#read-the-first-decision)
for a seven-strand target. For a literal layout, the strand command uses
its own axes and centre. For NAPrep, it carries the original pair drawing,
accepted issue codes and physical starts. Inspect those choices before
running it. Keep the packet and `assembly.json` beside the assessment for
the image and rank. The strand check reads no diffraction data.

For example, a one-arm placement of 3T18 showed 62 of 186 sites and
`CHECK_ASU_COVERAGE`. The expanded molecule had 186 sites and 173 of
179 directed joins in range. `REVIEW_BACKBONE_PATHS` here meant both
crossings at each of three junctions needed work. The physical centre
opening stays outside the join count. A completed review prints the
command to check the same files and trial options. None of these
commands adopts an assembly or starts refinement.

Open `inspected-triangle/molecule.cif` in ChimeraX. It contains one complete canonical molecule in the Cartesian axes of the placement. Each strand follows its 5′→3′ design sequence. Applying a single crystal operation twice creates the second and third arms, including the specified lattice translations. The sequence map assigns each resulting atom to its physical chain and residue. At a declared 5′ hydroxyl, the exporter drops a copied internal P/OP1/OP2 group and records the removal. If an internal residue needs phosphate atoms missing from the source, choose another representative or build that chemistry separately.

`assembly.json` records every adjacent O3′–P distance measured from the exported coordinates, the inter-arm crossings, the declared centre ends and the three images. Coordinates keep the occupancies and displacement parameters of the source arm. For a core-only search, the report names the scored core and the projected parent. The crystallographic cell and setting describe the representative and are recorded in the JSON. The whole-molecule mmCIF is for structural inspection. It has no assigned crystal lattice. Use the original packet to assess diffraction.

The model reference is relative to the output directory. Source references are relative to the supplied search packet, with checksums for replay after relocation. A second export requires a new directory. The operation preserves short contacts and large gaps at their measured distances. Covalent repair, lattice completion, modified-residue construction and diffraction refinement each require their own evidence.

### Compare two repeat searches

Start with two numbered searches of the same complete arm. One used
the original drawing body. The other used a [measured bend](#borrow-a-bend-from-a-measured-segment)
or a [prescribed bend](#bend-one-physical-drawing-arm) on that body.
Both used `prepare --asu-repeat`. The bent repeat must retain all original
within-arm O3′–P distances inside the broad 1.25–2.10 Å interval after
the move. In this example each folder contains a completed run 1.

```sh
nasolve premr compare-repeats STRAIGHT CURVED --straight-run 1 --bent-run 1 --out ARM_REVIEW
nasolve premr compare-repeats STRAIGHT CURVED --straight-run 1 --bent-run 1 --check ARM_REVIEW
```

Open `ARM_REVIEW/index.html` offline. Drag either triangle to rotate
both. Choose a junction, then select one of its distances to isolate a
single backbone path. Use **Focus** to inspect the two end atoms. The
centre opening is measured separately, including when it falls at a
junction. The image menu keeps all finite threefold operations and any
tied translations. The table shows the shortest achievable maximum
crossing in each rank. The page prints an `expand-repeat` command for
each displayed assignment. Summary-only and unprinted solutions have
no coordinates to inspect.

The comparison requires the same physical repeat, original arm, strand
order, submitted work file, composition, recorded Phenix and Phaser
versions, effective parameters and time limit. Every written map must
carry the same measured F and σ(F) values under reciprocal symmetry and
Friedel equivalence with no extra rows. The record separately reports
literal signed-index equality and usable map coefficient counts. For
packets prepared from an original flagged table, add
`--observed-mtz ORIGINAL.mtz` on **both** commands to recheck the
selection. Operator-supplied `--work-mtz` inputs still need separate
evidence for test-row exclusion. The command reads saved placements
without launching Phaser or refinement. Rechecking compares both output
files byte for byte with the installed generator's reconstruction.

**Read the contact counts separately.** In the expanded finite molecule,
each pair of heavy atoms on different residues below 2.2 Å counts once,
after excluding 1–2 and 1–3 neighbours. The interarm total splits into
pairs touching at least one unpaired overhang and pairs wholly in the
paired interior. The ASU periodic count identifies reciprocal hits once.
It includes neighbouring images in the chosen triangle. The external
count measures directed hits from the complete physical molecule to
images outside that triangle, retaining all phosphates of the surrounding
search repeat. These counts overlap. A low count alone cannot establish
base pairing or the correct centre end.

**Could moving the phosphate suffice?** Select a junction and vary the
allowance for each flanking carbon. The packaged [DNA reference intervals](https://doi.org/10.5281/zenodo.17286401)
give an upper O3′–O5′ span of about 2.673 Å from the two upper P–O
lengths and the upper O3′–P–O5′ angle. Add both upper C–O lengths to
obtain about 5.647 Å from C3′ to C5′. Half the excess separation, or
zero when shorter, bounds the motion of at least one of those carbons
from below. Even a fresh phosphate cannot remove that requirement.
The page rounds positive bounds down, compares the full precision value
and skips the real centre opening. The 2 Å example changes no placement,
restraint, rank or acceptance decision. A zero bound leaves the actual
angles, packing and fit to density unresolved.

**3T18 working-data comparison.** Phenix 2.2.1-6174 and Phaser 2.9.0
searched one 62-nt arm in P6₃ with the same 1,909 work-only French–Wilson
amplitudes. An independent check confirmed that all 143 original flag-zero
indices were absent, including 99 with measurements.
We reused the straight run and launched one new run for the accepted
3T16 bend. Both produced four written ranks. Rank 1 gave the following
results in its closest assignment.

| Measurement | Original | 3T16 bend |
| --- | ---: | ---: |
| TFZ equivalent / LLG | 8.4 / 89 | 8.7 / 108 |
| Longest required O3′–P crossing | 28.05 Å | 15.01 Å |
| Backbone links inside the interval | 173/179 | 173/179 |
| Short contacts between paired residues on different arms | 18 | 3 |
| Short contacts between arms involving an overhang | 9 | 141 |

Across all ranks the closest maximum was 10.68 Å for the original arm
(rank 2) and 11.94 Å for the bend (rank 3). All six crossings at the three
junctions remained open in every assignment. In the closest rank 1 bent
assembly, the outward and centre paths require at least 5.75 and 4.61 Å,
respectively, from one flanking carbon per path. Even the best case
among all 16 assemblies needs more than 4 Å on at least one path. Retain both for
[reconstruction review](drawing-to-coot.md#keep-a-tentative-placement-for-reconstruction).
After fixing all 16 coordinate sets, we measured labelled C1′–C1′
distances against the archived 8SJS reference without fitting. Within
the paired arm the RMS distance error fell from 3.00 to 2.73 Å. It rose
from 1.21 to 1.45 Å inside the seven-pair window. The flanks accounted
for most of the overall gain. This was a retrospective development
control. No reference enters the comparison command.

**Which earlier control applies?** The [earlier explicit bend panel](#try-a-bend-before-searching)
used a different 3T18 straight duplex and a 900 s limit, compared with
360 s here. Its eight bends and straight control used the same 1,909
amplitudes. The 30° two-window trial at azimuth 90° gave TFZ 9.6 and
LLG 120. The 0° azimuth gave TFZ 11.1 and LLG 95. None of those bent
placements advanced. The earlier [coupled flank repair](topostitch-periodic.md#w467w469--bridge-the-placed-triangle-and-recover-its-periodic-backbone)
started at **straight rank 3 of that earlier panel**. It closed the
backbone while the fixed-map signal weakened. Compare the separate
[bounded local repairs](topostitch-periodic.md#w470w473--retain-the-placed-arm-with-a-smaller-local-bridge)
and [fixed-junction controls](topostitch-periodic.md#w482w483--separate-interior-redistribution-from-terminal-turn)
before proposing a new rebuild. The present two searches stop at
inspection. Neither supplied a refinement in this comparison.

### Review a placed repeat after editing

Can an edit shorten a junction gap without damaging the duplexes?
Keep the numbered packet and both files from [the physical expansion](#inspect-one-placed-repeat-as-a-physical-molecule).
Leave `inspected-triangle/assembly.json` and `molecule.cif` untouched.
For the starting molecule alone, omit `--trial`. To compare several
edits, give each one a distinct name and repeat `--trial NAME FILE`.

```sh
nasolve premr review-repeat repeat-trial inspected-triangle --trial Edited EDITED.cif --out REVIEW
nasolve premr review-repeat repeat-trial inspected-triangle --trial Edited EDITED.cif --check REVIEW
```

Open `REVIEW/index.html`. Pick either half of one junction and rotate
the two models together. Select **Overlay** to see the other trace in
grey. Select a sugar or a numbered square to inspect the outgoing step.
The contact selector follows the same two named atoms through both
models, including a pair that moves out of the short-contact list.

* **Which molecule?** The reader regenerates the saved rank and all
  three crystal images with their integer offsets. It verifies both
  expansion files byte for byte. The optional `--design-label 3T18` is
  a display name you supply. A measured bend donor comes from the
  verified source record. A projected arm retains its core-only origin.
* **Which changes?** Edit a separate copy of the exported mmCIF. Keep
  one model, all atom identifiers, row order, occupancies, displacement
  parameters and other fields. Only the three Cartesian columns can
  change. Whitespace and the data block name may differ. A rewrite that
  adds cell records or changes the register needs a different review.
  The page compares positions as supplied, without fitting. Preserve
  the edit history separately.
* **Which links?** Count actual 5′→3′ steps. Each junction has two
  directions. At a centre opening, measure O3′–O5′ without inventing a
  P. The 1.25–2.10 Å O3′–P screen tests gross connectivity. Inspect
  all six lengths and eight angles per step, including both flanking
  C–O attachments, the named phosphate cage and the sugar checks.
  The [DNA reference intervals](https://doi.org/10.1093/nar/gkaf1335)
  are diagnostic. A real refinement still needs a check of the bonds
  and restraints the native program actually used.
* **Which contacts?** Count interresidue heavy atoms below 2.2 Å
  excluding direct and two-bond neighbours. Separate contacts between
  arms involving either overhang, those between paired regions and
  those within an arm including its own overhangs. The latter can
  include a short O3′–P between the wrong neighbours of a straight
  template. A false neighbour can hide a real gap.
* **Which cell?** The external count assumes the named whole molecule
  at identity and, for P 6₃, at `x-y,x,z+1/2`, plus lattice translations.
  It counts each external pair once in the full cell. The same physical
  opening travels with each copy. This differs from the directed image
  contacts in `compare-repeats`. Three fixed noncollinear atoms and
  equivalent motions within 10⁻⁵ Å witness the frame. Other settings,
  inconsistent motion or ambiguous image coverage leave the external
  check unmeasured. The experimental ASU stays unchanged.

To reopen elsewhere, keep the packet, original expansion, trial files
and review. Repeat the labels, trial order and any original-flag check
with the same viewer build. For an originally flagged packet,
`--observed-mtz ORIGINAL.mtz` on expansion and both review commands
rechecks that selection. For an operator-supplied work file, omit it
and keep the independent work-selection evidence. Exit 0 means a
completed measurement or identical replay of `review.json` and
`index.html`. Read each model's `review` list. No model is ranked,
refined or sent to AutoMR. Both files contain local coordinate data.

**3T18 control.** The recipient was the ordered drawing. Only seven
paired positions from 3T16 supplied the bend. At rank one, releasing
the attached tips alone reduced internal short contacts from 150 to
48. The longest required link stayed at 15.01 Å. Moving both flanks
and tips reduced that gap to 6.38 Å. All six links across the three
junctions remained open. Of the 173 other steps, those outside one
or more DNA intervals rose from 18 to 158. Inspect B28→B29. O3′–P
falls from 1.599 to 1.322 Å and still passes the broad screen. Four
local measurements now fall outside their intervals. No diffraction
test followed this geometry check.

#### Which gaps are worth trying?

Measure from the upstream O3′ to the next P on the **intended strand**
in its assigned crystal image. Keep the genuine opening and false
neighbours out of the count. A short distance to the wrong P can be
a clash. Use the same packet, expansion and coordinate edit as above.

| Starting O3′–P | Interpretation with the default 6.5 Å maximum |
| --- | --- |
| At most 4 Å | Routine distance. Check compressed bonds and other geometry separately. |
| Over 4 through 6.5 Å | Yellow. Consider a longer reconstruction with the adjoining sugars free. |
| Over 6.5 Å | Outside this starting window. Revisit the local placement or test another explicit limit. |

Change **Max gap** on the page for a preview. To record a different
maximum, supply a positive finite `--stitch-max` in Å. For example,
lower the maximum to 6 Å and reopen the saved result.

```sh
nasolve premr review-repeat repeat-trial inspected-triangle --trial Edited EDITED.cif --stitch-max 6 --out STITCH
nasolve premr review-repeat repeat-trial inspected-triangle --trial Edited EDITED.cif --stitch-max 6 --check STITCH
```

The maximum wins even below 4 Å. The comparison uses unrounded values.
It measures an initial gap. The separate [repair radius](#could-a-local-repair-reach-with-the-bases-held)
limits how far an atom may move. Neither option edits coordinates or
changes Phenix settings. New reviews record `limits.stitch`, each
step's `stitch_start` and each model's `stitch` counts. Use the same
maximum on replay. Omit the new flag to recheck an older saved report.

**Before AutoRefine**, reopen the actual written model with ordinary
Phenix recognition (3 Å in this control). Confirm each intended bond,
four angles, three torsions and the bonded-neighbour exclusions. Verify
the partner and the full image. Reject an endpoint with an unresolved
short contact inside the molecule or with a neighbour. Check both
sugar attachments, handedness, phosphate enclosure and oxygen order,
native deviations and motion from the original placement. The review
reports `HOLD` for geometry or packing problems and `UNVERIFIED` when the
static checks alone cannot establish native recognition. Neither state
authorizes a handoff. Follow qualified candidates with working-data
density, residuals and a comparison with the original Free set kept
apart from model choice.

**W574 · 3T18 geometry trial.** Across ten saved models only the three
3T16-shaped flank edits brought every intended step inside 6.5 Å.
At 6 Å each still had three central crossings outside. We tested the
joint adjustment once in a separate two-molecule P1 cell. The input had
346 routine and 12 long steps. Holding all 3,534 base atoms, Phenix
2.2.1-6174 moved only sugar and backbone atoms for one geometry cycle
with a 200-iteration ceiling. The 6.5 Å interpretation was confined to
this private trial, after checking the exact graph and competing contacts.

Reopened at 3 Å, the writer retained all 358 links (1.598–1.668 Å),
1,432 angles and 1,074 torsions. No screened interresidue contact
remained below 2.2 Å. **Rejected before AutoRefine.** All twelve
crossings had opposite named oxygen order to the matching drawing
control. Forty-two bonds and 108 angles exceeded four native widths,
including 30 new bond and 90 new angle deviations. Six terminal O3′
atoms exceeded the 20 Å limit from the original placement, reaching
20.439 Å. Both copies were read as written. We did not average them
back into the search ASU, measure diffraction or select a model.
The installed viewer screens starts. The geometry trial is a separate
development experiment.

#### Could a local repair reach with the bases held?

Use `--repair-radius` to check a proposed maximum movement in Å **from
each supplied model**. Choose the allowance for the experiment. Without
the option there is no movement assumption. For example, to test 2 Å
on the placed molecule and an edited copy, run

```sh
nasolve premr review-repeat repeat-trial inspected-triangle --trial Edited EDITED.cif --repair-radius 2 --out REACH
nasolve premr review-repeat repeat-trial inspected-triangle --trial Edited EDITED.cif --repair-radius 2 --check REACH
```

Pick a junction or any directed step. **Fixed C1′** keeps the two sugar
attachment points in that model at their written positions. **P limited**
applies the same radius to each atom. **P free** allows fresh placement
of P and its two nonbridging oxygens. The sugar oxygens still have to
reach. A bar gives a lower bound on the movement of at least one atom.
The tick is the proposed radius. Preview another value without changing
the saved result. An exclusion rules out that combination of assumptions.
Unresolved leaves closure, stereochemistry, packing and density open.
The radius is separate from any overall limit relative to an earlier
placement. The report never adds the two budgets.

**Why the sugar matters.** Even with P free, measure the donor C1′
to the next O5′. Divide the donor C2′–C3′ bond two thirds of the way
from C2′. Bound the three successive straight spans from C1′ to the
division point, on to O3′ and then to O5′. Each spans two bonds or
bond fractions. The cosine rule at the upper DNA interval angle and
lengths bounds each span because the upper angles are obtuse. Their
sum is at most 6.62443 Å. This uses eight intervals, including four
donor sugar terms beyond the usual 14 linkage measurements. In the
joint 3T18 edit the A8 C1′ to A9 O5′ distance was 8.67152 Å.
O5′ alone therefore needs over 2.046 Å of movement. This also holds
at the two symmetry-related outer links. Releasing C1′ or changing
the interval assumptions is a different experiment.

The same construction extends to the next C1′ via O5′–C5′–C4′ and
C4′–O4′–C1′. Holding P to the radius adds the C1′–C2′–C3′ and
C3′–O3′–P chords. The reader takes the strongest applicable lower
bound, including the O3′–O5′ and C3′–C5′ spans and, for limited P,
O3′–P. A 0.0001 Å guard applies to decisions. The conditional
`limits.fixed_C1` and each step's `fixed_C1` preserve the reference
intervals and results in `review.json`. Use the same radius on
`--check`. Neither an exclusion nor an unresolved result changes the
model's review flags or authorizes a repair.

#### Which strain would a fixed model retain?

The repeat viewer measures coordinates. A separate **fixed-coordinate
control** asked which bonds Phenix would actually restrain and which
of them a proposed movement selection could change. Use this distinction
before freezing a promising scaffold.

On the joint 3T18 edit, we kept both complete molecules in the P1 cell.
Phenix 2.2.1-6174 recognized 346 of 358 intended links at its default
3 Å cutoff. For this input alone, a second reading at 6.39 Å, just above
the longest intended link, recovered the 12 missing links. The positions
did not change. Both readings retained repulsion at the 12 wrong neighbours.
Verify the actual atom pairs and exclusions before relying on a larger cutoff.

* Holding every base and C1′ would lock all 186 pyrimidine C1′–N1
  distances at 1.554–1.557 Å. These fit the broad DC and DT population
  intervals but exceed six widths against the active 1.468 ± 0.014 Å
  target. The original Coot arm already had these long bonds. Keeping
  only the three complete central pairs fixed per molecule would still
  lock six of them.
* Replaying the declared targets on the original and adjusted coordinates
  separates this inherited strain from 244 new bond and 504 new angle
  deviations beyond four widths. All new deviations were on ordinary
  backbone steps. Eighteen angle deviations cleared. The two molecules
  repeat the same experiment.

The private control reproduced the unnormalized native sums for 8,500
bonds and 13,094 angles on the adjusted input. All used identity images.
Terms across crystal images need independent validation. This check did
not move atoms, apply a repair or evaluate density. See the
[earlier held-bond result](topostitch-periodic.md#w535--recover-the-second-backbone-and-retain-the-refusal)
and the [chemical qualification queue](topostitch-roadmap.md#s05).

### Read a numbered placement against the drawing

```sh
nasolve premr junctions --slice cut --parts parts --packet search --run 1 --rank 2 --out rank-2-joins
```

Use the original drawing-derived slice and parts with a numbered search that placed that complete slice once per asymmetric unit. The target sequence card can specify an equivalent scattering composition. The original drawing supplies the physical strand routes. If the packet carries a design repeat, its target and layout must match the slice. Supply the original mutation card when one protected the cut.

The reader rechecks the requested rank's rigid transform, coordinates, map and complete indexed work amplitudes in the input crystal setting. Within each possible threefold rotation it finds the single lattice translation that minimizes the largest measurable O3′–P distance across the cut. A junction-centred cut can carry intact crossovers within the search body. In that case the external duplex joins test the placement. A template step can also represent a physical nick in one copy. The report retains these different physical meanings.

`junctions.json` records the inspected run, rank, TFZ, LLG and input hashes in `nasolve.pre-mr-junctions/2`. To inspect a particular image, repeat the command with `--generator=OPERATOR` and a fresh output folder, using the exact operator printed in the first report. Pine receives only complete continuation orbits. This review leaves the Phaser run available for further rank comparisons. The `--automr-run` form continues to write the ordinary placement report. For a numbered search prepared from flagged experimental amplitudes, `--observed-mtz` also verifies its original work selection.

### Search just the paired middle of a duplex

Choose the first and last **physical residue numbers on the axis strand** of one drawn arm. Both endpoints are included. Every position must have its drawn partner, even when those partners belong to different strands. The selected atoms retain their original coordinates, residue names and phosphate inventory. A cut made for the search does not create a chemical nick.

```sh
nasolve premr prepare --parts PARTS --asu-repeat design-repeat.json --paired-core 9 25 --observed-mtz OBSERVED.mtz --free-label FreeR_flag --test-flag-value 0 --keep-placements 3 --out core-trial
nasolve premr run core-trial
nasolve premr pose core-trial --run 1 --rank 1 --project-arm projected-arm.pdb --repeat-orbits --out core-placement.json
```

For an ordinary single arm use `--body BODY_ID` in place of `--asu-repeat` and omit `--repeat-orbits`. Phaser scores the core with the declared scattering mass of the complete asymmetric unit. The packet keeps its complete parent arm. The placement reader applies the core's verified rotation and translation to the parent and checks that its common heavy atoms reproduce the written Phaser rank within coordinate rounding. Only the core received a Phaser score. The optional PDB shows where its flanks would land, and the optional three-image readout tests those projected crossovers. A partial score or projected arm is insufficient for ordinary whole-target refinement.

Core packets and their pose reports use schema 3. The existing complete-target and design-repeat packets retain their own schemas and verification paths. To reopen an experiment elsewhere, move the complete packet; to repeat the original flag selection, also supply the original observed MTZ to `premr verify`.

### Make a search packet

In a fresh Python environment, start at the root of the NASolve
checkout containing these commands. The repeat viewers use Gemmi
and SciPy. Record the source revision and check both commands.

```sh
python -m pip install '.[topology-fit]'
nasolve premr compare-repeats --help
nasolve premr review-repeat --help
```

NAPrep can run in its own environment. Its checked prediction folder
contains `nasolve.txt`, the target sequences, the prepared PDB and the
original prediction receipt. For a drawing, check `naprep pairs --help`
for `--triangle`. [Two builds with version 0.3.0 differ](drawing-to-coot.md#check-the-triangle-exporter).

```sh
nasolve premr prepare --naprep-handoff PREDICTION_FOLDER --work-mtz work.mtz --out predicted-trial
nasolve premr verify predicted-trial
```

For an explicit input model use the following form.

```sh
nasolve premr prepare --target-sequences target.txt --model duplex.pdb --work-mtz work.mtz --keep-placements 4 --out duplex-trial
nasolve premr verify duplex-trial
nasolve premr run duplex-trial
nasolve premr verify duplex-trial --run 1
```

Choose a fresh packet for each model or change of search conditions. A completed preparation has `setup.json`. Verification rereads the original construction or prediction, its base register, coordinates, reflection inventory and Phaser parameters. Repeating `premr run` with the same packet creates the next numbered search under `searches/`. The runs share one copy of the input models and work reflections. The prepared `phaser.eff` also remains usable with an explicit `phenix.phaser` launch from the packet directory.

Use `--target-copies` to declare the number of complete targets per asymmetric unit. The default is one. With two search parts, Phaser places each once using the same full target mass.

#### Use the original Free R flags

If the measured MTZ contains merged amplitudes and the original flag column, give PreMR the column name and the value used for the test set in that experiment. The example uses bin zero. For different amplitude labels, add `--amplitudes FP SIGFP`.

```sh
nasolve premr prepare --naprep-handoff PREDICTION_FOLDER --observed-mtz observed.mtz --free-label FreeR_flag --test-flag-value 0 --out flagged-trial
nasolve premr verify flagged-trial --observed-mtz observed.mtz
```

PreMR writes the measured work amplitudes, sigmas and original Miller indices in the selected dataset’s cell and space group. It excludes the declared test bin and counts rows missing both amplitude and sigma separately. A measured reflection with a missing or invalid flag or uncertainty, repeated equivalent indices, or an empty work or test set requires review. The original experiment supplies the meaning of its flag values. Additional resolution masks, status exclusions and changes of crystal setting require their own reviewed selection.

Only the five-column work MTZ travels with a trial. The optional `work_selection` field in `setup.json` records the observed-file fingerprint, crystal frame, original bin counts and fingerprints of the indexed flags and work values. Ordinary verification rechecks the portable work file. Supplying the source MTZ repeats the selection, including the withheld indices. The earlier `--work-mtz` route accepts an already reviewed five-column work file and records the operator’s declaration. Existing packets use that route and remain readable.

### Keep alternative Phaser orientations

Phaser 2.9.0 uses a different footer when it finds exactly one solution. After an explicit `SINGLE solution` declaration it prints the model, map and history without a rank number. PreMR identifies that one placement as rank 1 and checks its transform, score, cell and work amplitudes against the files. For a previously saved search, `nasolve premr verify PACKET --run 1` can recover this interpretation directly from the original log. It reports the original review status and preserves the numbered run.

In a nearly symmetric crystal a lower-ranked placement can put the physical nick on the expected arm. Supply `--keep-placements N` during preparation to request up to N coordinate/map pairs. Asking for more than one also retains alternative translation and rigid-body refinement solutions during the search. Omitting the option uses the established Phaser search parameters.

`premr run` records each returned rank's PDB, map coefficients, TFZ, LLG and ensemble rotations/translations. Phaser can score more orientations than it writes. Those additional ranks keep the scores and transforms printed by Phaser, with no coordinate or map file attributed to them. Model and map must refer to the same native rank and frame. In the submitted setting, the reader matches original work amplitudes and sigmas by Miller index, including equivalent indices. It reports any subset explicitly. A different crystal frame, missing output, unusable coefficients or inconsistent history goes to review. A completed record leaves scientific selection open.

Use `--phenix-root PATH` to select an installation or `--timeout SECONDS` to bound the run. The native job uses one CPU. An interrupted, failed or time-limited attempt keeps its directory. `premr verify PACKET --run N` rechecks the returned evidence and reproduces its recorded outcome even after moving the packet. A physical nick assignment needs strand identity, packing and matched refinement as well as a search score.

To check which installation NASolve finds, use the same path for the
offline check and the search. Inspect the reported source and executable
paths first. If the path is unusable, discovery can fall back to another
installation.

```sh
nasolve --phenix-root "/path/to/phenix" check --offline
nasolve --phenix-root "/path/to/phenix" premr run PACKET
```

Both `premr run` and `premr whole --regularize` accept the option before
`premr` or after the action. If both appear, the action's path takes
precedence. Checking an installation does not qualify its reflection
selectors for a later AutoRefine round.

#### When Phaser writes extra copies

For a single body representing the full assumed ASU, check a repeated
ensemble before handing the rank to refinement. A helical repeat can
produce a Patterson peak. A peak alone cannot establish how many
molecules are in the ASU.

On `premr run` and `premr verify PACKET --run N`, a rank under review
can report the number of transforms and complete heavy-atom inventories.
The check requires a +TNCS remark, repeated transforms of the one
submitted ensemble, and a matching multiple of the nucleotide count and
every chain's atom identities. Renaming chains is allowed. Whole
inventories cannot establish a rigid fit or plausible packing. Partial
or mixed bodies do not trigger this hint.

Inspect the crystal contents, inter-copy clashes and Patterson peak.
When independent evidence supports a single copy, compare a separate
Phaser job with `phaser.keywords.tncs.use = False` on the same work rows,
model, composition and setting. This is a Phenix parameter. NASolve
neither changes the numbered search nor runs that control automatically.
The rank stays in `OUTPUT_REVIEW`.

#### Search only the declared space group

If an independently reviewed setting is already declared in your work MTZ,
ask Phaser to search it without testing alternative hands. Each invocation
creates a new numbered run. Use the number reported by the first command.

```sh
nasolve premr run PACKET --fixed-space-group --timeout 300
nasolve premr verify PACKET --run N --observed-mtz ORIGINAL.mtz
nasolve premr pose PACKET --run N --rank R --out pose.json
```

The option takes the setting from the verified work MTZ. It cannot set a new
space group on the observations or infer a hand from systematic absences.
Omit it to use the installation's usual Phaser hand policy. For a packet
prepared from an already selected work MTZ, omit `--observed-mtz` from
verification unless the packet records original-flag selection.

The fixed request (`nasolve.pre-mr-run/2`) records the group and writes
the explicit Phaser parameters only inside that numbered run. The result
(`nasolve.pre-mr-placements/4`) retains the effective native group lists.
Verification requires each printed search table to name just the requested
setting and checks the setting of every written rank. Absent or conflicting
evidence from an otherwise successful job leaves it in `OUTPUT_REVIEW`.
`premr handoff` repeats the same verification and retains the group evidence
in its transfer receipt. Follow the [usual chemistry and observation checks
for handoff](#refine-a-chosen-whole-model-rank) before carrying a model into
refinement. Previously recorded runs still reopen with their original policy.

#### Locate junctions on three duplexes

For a complete triangle split into three independent, equal duplexes, [trace both rails](duplex-register.md) on the written rank. A physical strand can leave a duplex and return to the same chain label. Use the drawing to identify the incoming strand. `premr trace --cuts` preserves the intended pairs and real openings. A cut requires repair and refinement before comparison. The whole-rank handoff below requires an independently complete model.

#### Measure a written placement

Choose a numbered run and a native rank. The following command writes a small measurement file beside the search packet. The PDB, map and original input bodies stay in the packet.

```sh
nasolve premr pose flagged-trial --run 1 --rank 2 --out chosen-pose.json
```

PreMR matches labelled heavy atoms across the source and placed PDBs. It fits a proper Cartesian rotation and translation for each reported body and checks every atom to 0.002 Å, an allowance for PDB rounding. It also applies Phaser’s printed Euler angles and fractional translation in the actual map cell. The precision of those printed numbers sets a separate error bound. Both checks use the original crystal origin.

Phaser can assign new PDB chain letters when it writes multiple bodies. If the original labels fail to account for every returned atom exactly once, Birch compares whole chains by residue number, insertion code, residue name, atom name and element. Each source chain must match exactly one complete written chain and all written chains must be accounted for. The same two rigid-motion checks then apply to every body. In this case the pose report uses `nasolve.pre-mr-pose/4` and gives the source-to-written PDB letters for each body in `written_chain_ids`. Physical strand ends and crossing labels keep the source register. Incomplete chains, ambiguous assignments, changed residue identities or incompatible transforms leave the placement unresolved. Existing poses with unchanged labels keep their original report version.

In the 3T18 two-body search, a 16-pair junction and a disjoint 10-pair duplex covered 156 of the 186 physical nucleotides. Phaser retained the junction labels and wrote the second body's chains B/G as C/D. Birch recovered all 656 and 410 heavy atoms in their printed crystal frames to 0.00085 Å. Phaser's automatic ordering placed the junction first for both submitted orders. Those requests provided one placement observation. The twelve drawn connections between the two bodies still measured 20.76–48.69 Å in their closest common register. Keep such fragments separate for further placement review.

To compare search paths, use `premr prepare --search-order auto` for automatic ordering or `--search-order input-first` to start with the submitted body order. Both record each printed native stage, the bodies already placed and which body Phaser searched next. Missing stage evidence stays unassessed. The setting is verified in the portable packet and its numbered run. Without this option, existing search packets keep their parameters and schemas. In Phenix 2.2.1-6174 with Phaser 2.9.0, starting with the 10-pair core changed the first rotation search. Phaser then tried the junction first and returned the same 1,066 heavy-atom coordinates. Even a separate native request disabling permutations produced that second attempt. Inspect the actual stages when counting distinct placements.

For drawing-built parts the report carries the physical strand, library body and file chain for each declared O3′–P crossing. It measures the two positions as written. If a body was omitted or unplaced, its endpoint has no measured coordinate. A large distance can indicate a crystal-image choice or an incompatible arrangement. Pine/Willow tests whether one consistent set of images can satisfy the intended connections. A successful fit of the input bodies to their own Phaser coordinates establishes where they were placed.

The pose record `nasolve.pre-mr-pose/1` holds packet-relative references and checksums for the setup, numbered result, coordinates, map, work MTZ and source records. `--observed-mtz` also rechecks original Free R assignments when the packet was prepared from labelled observations. The following handoff carries a deliberately chosen whole-model rank into ordinary PostMR and refinement.

Phaser 2.9 can wrap one solution’s score history onto another line, and can limit how many additional ranks it describes. The reader checks the final scores against the PDB and checks the announced numbers of written and printed ranks. It records any unprinted range without assigning it scores or coordinates. New numbered results use `nasolve.pre-mr-placements/2`. When a version-1 result changes interpretation, the reader first reproduces the old result from the preserved files, then reports both the historical status and the updated evidence. The original file stays immutable.

### Refine a chosen whole-model rank

Use this route when a numbered search has placed a complete canonical D-DNA model and the receiving NASolve dataset contains the same unplaced PDB, chain-labelled target sequences and original merged observations. A nonstandard `nasolve.txt` identifies the receiving model and sequences. Each strand must have its physical 5′ hydroxyl and a continuous O3′–P backbone in the written image.

```sh
nasolve premr pose TRIAL --run 1 --rank 2 --out inspected-rank-2.json
# After reviewing this written rank and confirming the receiving dataset
nasolve premr handoff TRIAL --run 1 --rank 2 --dataset DATASET
# Follow the printed run path after MR_SUCCESS
nasolve postmr DATASET/AutoMR/run_NNN --restraint-scope all
# Inspect the prepared checkpoint in Coot before choosing to refine
nasolve autorefine DATASET/AutoMR/run_NNN --cycles 1
```

Keep the same packet, run and rank throughout inspection and handoff. Confirm `MR_SUCCESS` and use the new run directory printed by the handoff for PostMR. Inspect its checkpoint before starting AutoRefine. To recover a placement from an earlier work-only packet, also supply `--free-label FreeR_flag --test-flag-value 0` using the experiment's actual column and test value. Give `--amplitudes FP SIGFP` if the original amplitudes have those labels. Birch requires the complete set of indexed work amplitudes and sigmas to match in the original crystal cell and setting. The saved search stays available, including every other rank.

The receiving run checks the complete strand inventory, sugar handedness and internal covalent links. It copies the selected PDB and map into its own Phaser directory and keeps a small `nasolve.pre-mr-handoff/1` record with the rank, scores, original frame and observation evidence. References inside the historical pose refer to its source packet. The receiving model and map are run-relative, and the original measured MTZ is dataset-relative. Those three files support downstream work after relocation. AutoRefine and Refine Doctor recover the original amplitude labels, flag column and test bin from the matched dataset. Ordinary TFZ rules still govern whether PostMR may proceed. An explicit operator choice creates one new numbered run and preserves earlier runs.

Unjoined bodies, different crystal settings, phosphorylated 5′ ends, modified residues and changes to anomalous observation selection require separate qualification here. Independent duplex placements and their endpoints remain available through `premr pose` for Pine/Willow to assess.

A transfer interrupted during copying leaves a `PREMR_HANDOFF_PENDING` record. Repeating the command takes a new run number. The earlier run and the selected native search retain their original files.

#### Refine and assess a drawing-derived threefold placement

A crystal may contain one duplex representative per asymmetric unit while the physical strands run through three copies. A numbered PreMR search can supply that placement directly to ordinary PostMR. Give the original parts and cut, the native rank, the receiving dataset and a finite image operator printed by `premr junctions`. The receiving card must specify the same canonical ASU fragments and restraint scope. The new `nasolve.pre-mr-handoff/2` record carries the replayed drawing and its physical strand ends alongside the measured rank. Earlier whole-strand handoffs continue to use version 1.

```sh
nasolve premr handoff TRIAL --run 1 --rank 3 --dataset DATASET --slice CUT --parts PARTS --generator='-x+y+1,-x,z' --amplitudes F SIGF --free-label FreeR_flag --test-flag-value 0
nasolve postmr DATASET/AutoMR/run_NNN --restraint-scope all
nasolve premr checkpoint-geometry DATASET/AutoMR/run_NNN --checkpoint refine-001 --out geometry.json
```

Use the operator and actual observation labels for that crystal. The last command reads a named checkpoint after refinement. It also accepts the prepared checkpoint `postmr` and a named manual candidate. It checks the original crystal setting, indexed observations, Free R assignment and heavy-atom identities, then measures every consecutive O3′–P along the physical strands. For each drawing-defined crossover it reports the six angles at P and the two adjoining sugar angles. Both the placed and current values remain available. Missing endpoint atoms appear explicitly. An apparent bond across the physical strand ends stays outside the link count even when written ASU coordinates bring those atoms together. Equivalent symmetry copies contribute separate physical links but share one geometric observation.

Add `--sugar-attachments` to inspect the sugar on each side of a crossover. An O3′–P link can close to 1.61 Å while an adjoining sugar bond stretches past 2 Å. The version-4 report measures donor C3′–O3′, acceptor O5′–C5′ and the inter-sugar C3′–C5′ span in ångströms. Each crossover row gives the original placed values in `placed_sugar_attachments_A` and the named checkpoint values in `sugar_attachments_A`. The acceptor uses the recorded crystal image relative to the donor. A missing atom gives `null` for each distance that needs it. The option works alongside `--phosphate-enclosure` and `--stitch-register` with its signed offset. When a stitch is supplied, it measures both the drawn and traced crossover sites on the original physical strand ledger. Reports made without `--sugar-attachments` retain their existing version and fields.

The CLI regression measures the same placed and manual coordinates independently with Gemmi, including a 2.1 Å movement of O5′, a nonidentity crystal image and the signed traced register. Two regression checks failed on the previous revision and passed with the new measurements. All 230 PreMR tests passed, along with 165 smoke tests and eight subtests. These are coordinate-readback checks.

For a matched starting-model comparison, freeze candidates using drawing, packing and working data before examining the held-out results. Run each candidate from the same recorded parent with the same observations, restraint policy and cycle budget. The optional AutoRefine switch `--no-weight-search` disables the Phenix XYZ and ADP weight grids. Phenix still estimates the starting weights. Inspect the actual Rwork and Rfree alongside crossover distances, angles, steric contacts and any resolution-dependent filtering. A gap or a crowded bridge can remain a useful starting hypothesis. Keep the alternatives when their diffraction and chemistry give different answers. The geometry report is a measurement and leaves selection to the scientist.

To re-search a changed shape, remove the original single-body placement and use the same scattering composition and measured working data in a fresh search.

```sh
nasolve premr search-shape DATASET/AutoMR/run_NNN --checkpoint manual-002 --out SECOND_BODY
```

The command writes `model.pdb` and `shape.json`. It verifies the original input, written Phaser rank, checkpoint and reflection selection, matches atoms by identity, and applies the inverse of the recorded proper rotation and translation. The output uses the original atom order, B factors, occupancies, and scattering records. Reapplying the transform to the written coordinates must reproduce the checkpoint within PDB rounding. Give this body to `premr prepare --model SECOND_BODY/model.pdb` with the original composition and data and inspect every returned placement. For a model whose orientation and position are already supported, keep its coordinates to calculate phases or enter refinement directly. A repeat search asks whether the shape can recover that placement independently of the starting transform.

#### Bend one physical drawing arm

In an asymmetric triangle, each search arm can have a different sequence, centre-strand interval, end chemistry or length. Choose its explicit body ID in the checked `parts.json`. The target strands and reviewed pair runs assign each residue on that arm to its duplex side and axial slot. The command carries every atom on both sides of a paired slot in one rigid section. Terminal overhangs travel with their adjacent paired section. The middle pair is held by default. For each step the original displacement between sugar midpoints turns by the mean rotation of its neighbours. The turn, azimuth, optional windows and movement limit follow the same conventions as the intact-slice bend below.

```bash
nasolve premr bend-body --parts PARTS --body body_001 --turn 35 --azimuth 270 --max-shift 20 --out BENT-ARM
nasolve premr inspect-bend-body --parts PARTS --bend BENT-ARM
```

To test two localized changes at partner switches, specify the windows
on the actual paired slots. This example applies to the B arm of 899 G10.

```bash
nasolve premr bend-body --parts PARTS --body body_001 --turn 35 --azimuth 270 --max-shift 20 --anchor-slot 12 --window 6 11 --window 14 19 --out TWO-WINDOWS
nasolve premr inspect-bend-body --parts PARTS --bend TWO-WINDOWS
```

Each window receives half the turn about the same axis. Signed turn,
azimuth, anchor and windows can vary between arms. Here 10 of 37 internal
O3′–P distances changed by over 0.20 Å, versus two for the uniform bend.
This was a construction check only. Predeclare a small set of shapes with
a matched straight control. Retain a plausible [tentative placement](drawing-to-coot.md#keep-a-tentative-placement-for-reconstruction)
for physical reconstruction even when its original crossover labels fail.

`model.pdb` retains the source atom order, chemical components, occupancies, B values, TER boundaries and phosphate inventory. A zero turn writes an exact copy. The portable `body-bend.json` stores the physical and model addresses, pairs, ends, cut crossover ports and the measured O3′–P distances on all within-body links before and after the bend. Reopening verifies the parts library, regenerates the proposed motion and compares both written files byte-for-byte.

To search with that arm and its original partners, name the physical body and its complete bend directory during preparation. This example uses `FreeR_flag=0` as the test convention. Supply the labels and original flag convention from your collection.

```sh
nasolve premr prepare --parts PARTS --bent-body body_001 BENT-ARM --observed-mtz OBSERVED.mtz --amplitudes F SIGF --free-label FreeR_flag --test-flag-value 0 --out CURVED
nasolve premr verify CURVED --observed-mtz OBSERVED.mtz
nasolve premr run CURVED
nasolve premr pose CURVED --run 1 --rank 1 --out CURVED-RANK-1.json
```

The terminal summary gives the verified bend per arm, its anchor and
windows, then the O3′–P distances in the written rank. For a complete
single target with a measurable reciprocal crossover it also prints a
`premr stitch-register` command for each eligible junction. Run one to
see whether shifting by one base in either direction retains canonical
pairs. This tests the design while leaving the placement and pose JSON
unchanged. In the 8N +35° rank all three junctions gave
`NONCANONICAL_PAIRS` in both directions. Retain the arms for a
[wider reconstruction decision](drawing-to-coot.md#keep-a-tentative-placement-for-reconstruction).
A missing suggestion can mean missing partners, incomplete coverage or
no allowable adjacent register.

Repeat `--bent-body BODY_ID DIRECTORY` for each intentionally changed arm. The ID comes from the source library even if `--body` defines a different submission order. Each unnamed arm keeps its original PDB. Search packet version 5 carries the linear strand order, duplex layout, original model of each changed arm and its bend receipt. Verification reapplies the recorded motion and compares the submitted coordinates and physical correspondence byte for byte. The numbered pose measures O3′–P crossover distances between partners present in the written rank. A missing partner leaves that distance unmeasured.

This option uses the complete selected arms and the declared target copy count. A single bent arm can also represent a [design repeat](#borrow-a-bend-from-a-measured-segment). A paired-core-only search still requires the original body. Omit `--bent-body` to prepare a straight control in the ordinary search format.

This proposal accepts canonical DNA arms with a uniquely assigned, continuous paired interval. The operator selects each inequivalent arm independently. A bend can stretch a link between successive rigid sections. Its inclusion in a search, packing after placement and any chemical repair require their own evidence. The physical-arm path uses the supplied canonical parts and reads no reflection data. The following slice and mutation-protection workflow remains available when the drawing supports a threefold register.

#### Borrow a bend from a measured segment

Use an intact stretch of a related duplex to propose a search shape.
[Compare the arms](#compare-a-donor-and-recipient) first. Choose a specific
physical copy and at least four successive pairs with the same sequence
on **both** strands. Check the proposed span against the centre opening
and all three junctions. A split or a switch to another strand ends the
usable interval. The command requires the measured Birch template, its
registered crystal images and matching observed and drawn tracts.

In this 3T18 example the recipient parts library has axis B in `body_001`.
The 3T16 B12–18 segment pairs with G24 through G18. The same seven
pairs in 3T18 use G26 through G20. Position numbers are one-based,
inclusive, on the physical axis strand. The donor supplies the initial
position. The recipient interval determines how many pairs to use.

```sh
nasolve premr repeat --parts PARTS --centre G --body body_001 --out design-repeat.json
nasolve premr borrow-bend --parts PARTS --body body_001 --birch-donor COLLECTION 3T16 --source-arm B --source-start 12 --target-span 12 18 --max-shift 20 --out MEASURED
nasolve premr inspect-bend-body --parts PARTS --bend MEASURED
```

**What moves.** Five overlapping three-pair fits each use six C1′ atoms.
NASolve holds the middle pair B15/G23 fixed. It carries the original
midpoint steps through the halfway rotation between adjacent fits.
Each complete recipient pair moves as a rigid unit. Beyond the fitted
region the nearest rotation carries the remaining flank. The original
atom identities, phosphate inventory, B values and occupancies stay
with the drawing. A per-atom movement above `--max-shift` (Å) stops
construction. The donor coordinates enter the fit only through the
registered sugar positions. The receipt embeds the donor records needed
for replay. Keep it private when the source is private.

**Check before placement.** Inspect `internal_links` in
`MEASURED/body-bend.json` and the written model. The donor steps and
the input and output links within the arm must be 1.25–2.10 Å. An
out-of-range output leaves the model available for inspection with
`REVIEW_BACKBONE` and exit 2 on creation and inspection. Preparation
also refuses it. For example, the same B12–18 test from 3T17 compresses
3T18 B15 O3′ to B16 P to 1.131 Å. The 3T16 transfer spans 1.479–1.908 Å
and passes this broad search check. Local valence and packing still
require independent review.

For one repeat per ASU, prepare two fresh folders with identical working
amplitudes and search settings. Here `WORK.mtz` already excludes the
original test set. Use the ordinary observation and flag options on both
arms when starting from a flagged file instead.

```sh
nasolve premr prepare --parts PARTS --asu-repeat design-repeat.json --keep-placements 4 --work-mtz WORK.mtz --out STRAIGHT
nasolve premr prepare --parts PARTS --asu-repeat design-repeat.json --bent-body body_001 MEASURED --keep-placements 4 --work-mtz WORK.mtz --out CURVED
nasolve premr verify STRAIGHT
nasolve premr verify CURVED
```

The combined search packet uses format 6. Verification replays the
measured bend from the stored records and checks the original repeat
and the submitted body separately. Reuse an equivalent completed search
when one exists. Only run a missing search. For example, for two new
packets and the same six-minute allowance per search, run

```sh
nasolve premr run STRAIGHT --timeout 360
nasolve premr run CURVED --timeout 360
```

Use the actual run number for each packet. [Compare both searches](#compare-two-repeat-searches)
and [inspect each written rank](#inspect-one-placed-repeat-as-a-physical-molecule)
in a coherent crystal image. Test the two directions through each of the
three junctions, the linear centre end, the whole backbone and packing
before considering refinement.

#### Try a bend before searching

Start with a reviewed, intact duplex slice from a drawing. Keep the straight body as the control. Specify a total turn, its azimuth around the source helix, and the maximum allowed atom movement in Å. With no windows the change in angle is shared equally between consecutive paired slots. Repeating `--window FIRST LAST` divides the turn equally among those intervals and then among their steps. The endpoints are inclusive drawing slots. Adjacent windows can meet at a pair. The middle pair is held by default and `--anchor-slot` can name another paired slot.

```sh
nasolve premr bend --parts PARTS --slice DUPLEX --turn 30 --azimuth 90 --window 5 10 --window 23 28 --max-shift 20 --out BENT
nasolve premr prepare --model BENT/model.pdb --target-sequences ASU_COMPOSITION.txt --observed-mtz OBSERVED.mtz --amplitudes F SIGF --free-label FreeR_flag --test-flag-value 0 --keep-placements 4 --out TRIAL
nasolve premr run TRIAL
nasolve premr junctions --parts PARTS --slice BENT --packet TRIAL --run 1 --all-ranks --out ALL_RANKS
```

Use the physical slots, ASU scattering composition and observation labels appropriate to the experiment. Supply the original physical mutation card when the source slice used one. The turn axis is defined by the end-to-end sugar-pair direction and the labelled across-pair direction at the anchor. The constructor rotates each complete pair, integrates successive pair-centre displacements at the mid-step angles and carries overhangs with their terminal pairs. The output keeps the original atom identities, occupancies, temperature factors, physical ends and drawing register. It records the source and motion in `slice.json` version 2. Preparing successive hypotheses from the same original slice gives each the same movement allowance. The written coordinates can contain strained joins.

`all-ranks.json` reports each written placement in native rank order with its TFZ, LLG and the endpoints measured using one common finite threefold generator per alternative. It retains any native summaries without coordinates. A specific rank and generator can enter the existing handoff after review. In a matched search with the 3T18 data, a bent search body raised the highest LLG from 85 to 120. Its longest crossover was 15.39 Å in its better-closing orbit. The original straight rank 3 stayed closer at 10.28 Å. Separate the diffraction evidence for placing a body from the chemical work required to connect it.

#### Phase a triangle that is already placed

When the drawing, crystal symmetry and working diffraction have supplied an orientation and a position, retain that crystal frame. Supply one placed asymmetric unit and the original measured amplitudes and Free R assignments.

```sh
nasolve premr placed-phases --asu-model PLACED_ASU.pdb --observed-mtz OBSERVED.mtz --amplitudes F SIGF --free-label FreeR_flag --test-flag-value 0 --out WORK_PHASES
```

A coordinate mmCIF can be supplied directly in place of the PDB. Use one model in one data block, with an explicit cell and Hermann–Mauguin setting, Cartesian coordinates, element, occupancy and isotropic B for every atom. Complete anisotropic U tensors are applied when present. Alternate sites contribute their written occupancies. For a phosphate present in two of three equivalent molecular copies, mmCIF can retain an occupancy of 0.666666666667 for each of P, OP1 and OP2 through scattering calculation, up to native floating-point precision.

`working-phases.mtz` pairs the measured work amplitudes `FWORK` and their uncertainties `SIGFWORK` with `FCMODEL` and `PHIMODEL`. All coordinates, occupancies and displacement parameters are fixed. Gemmi sums neutral-atom X-ray scattering over the crystal symmetry. Systematic absences and numerical cancellations carry undefined phases. An important input check is that each crystallographic copy contributes once. Models with unresolved special-position multiplicities or duplicate symmetry copies need explicit preparation. The companion `phases.json` binds the ASU, the original work selection and the written coefficients. [Gemmi direct structure factors](https://gemmi.readthedocs.io/en/latest/scattering.html#direct-summation)

The same calculation can phase any supported placed ASU or a retained fragment of it. For an omit comparison, remove the selected atoms in that frame, keep the retained coordinates fixed and recompute the work-set phases. Density in the omitted region still depends on the retained model. To search for a missing body, the separate Phaser known-partial experiment held the placed flanks fixed in rotation and translation while searching for the core. [Fixed-flank Phaser control](https://github.com/vecchioni-lab/NASolve/blob/374a53896fb0c61577a17bd333c650e2569ff94c/docs/topostitch-periodic.md#w480--hold-the-flanks-and-search-the-core)

These are model phases. For 3T18 the work-oriented intact triangle and its +30° azimuth control both produced phases for the same 1,909 working reflections. ADP-only refinement retained every one of their 1,265 coordinates and gave Rwork/Rfree of 0.519/0.472 and 0.571/0.532, respectively. The experiment supports the value of the orientation. A comparison against an independently placed body, a matched omit map and an ordinary refinement is still needed to assess a new crystal.

We then omitted all 18 central pairs and calculated phases from just the 26 flanking ASU residues. Adding the aligned core back to those flanks gave an amplitude residual of 0.596 on 377 companion work reflections, compared with 0.611 for the rotated core. Four band scales for each model had been fitted on the other 1,532 work reflections. The paired conditional 95% interval for the difference spanned −0.089 to +0.058. The central ten pairs sampled weakly positive density in the flank-phased map. The experiment supported computing phases at the fixed pose but could not distinguish the two core positions reliably. These companion reflections had already been used for earlier comparisons. The original test reflections stayed out of these maps and scores.

A separate native Phaser test on placed 3T13 held the orientation, translation and relative ensemble B fixed and disabled rigid-body refinement. The written sites stayed fixed. Trimming 1,265 to 1,148 scattering sites in that frame changed the median work phase by 11.9° and gave a 0.925 correlation between the corresponding Fo maps. A 30° azimuth control changed the median phase by 94.5°. Phaser can normalize ensemble B on output. Obtaining the target orientation, origin and occupied symmetry orbit remains the crystallographic placement problem.

After a complete P1 model has been independently refined, measure how closely its equivalent arms still agree. In four complete 3T13 returns, taking one intact 62-site repeat changed the median work phase by 0.73–1.51° versus the full orientation average. Averaging corresponding coordinates gave 0.008–0.042°. Both calculations retained occupancy 2/3 for the central nick phosphate. The exact complex average remains available when equivalent arms diverge.

#### Check the bridge after refinement

```sh
nasolve premr checkpoint-geometry DATASET/AutoMR/run_NNN --checkpoint refine-001 --phosphate-enclosure --out bridge.json
```

The optional version 2 geometry report adds a precision-aware check of each symmetry-distinct crossover phosphorus against its donor O3′ and acceptor O5′, OP1 and OP2. It maps the donor into the phosphate frame, includes all physical copies of each observation and reports the reason for an unassessed site. Use the ordered oxygen sign with a chemically justified source assignment. The default version 1 report remains available.

The 3T18 comparison used one placed rank, one physical register, the same three-cycle Phenix protocol and the original Free R assignment. A local bridge gave plausible lengths for all 179 backbone bonds while G13 phosphorus lay outside its four oxygens. Stronger geometry weighting retained this error. Starting from a joint repositioning of the two crossover phosphates preserved both enclosures through refinement. All six crossover bonds were 1.605 Å, all 558 monitored sugar signs survived, and the screened contacts under 2.2 Å cleared. The adjoining A9 O5′–C5′ was still short at 1.302 Å. Rwork/Rfree was 0.407/0.385 for that repaired model, 0.403/0.380 for the earlier local bridge, and 0.381/0.328 for the gapped control. The 99 measured test reflections and the remaining geometry leave placement and the bend open. Keep each model available for comparison.

Applying the existing geometry-conservative recipe to the same corrected starting coordinates preserved both phosphate enclosures. The A9 O5′–C5′ bond reached 1.398 Å and covered NA-Val exceptions fell from 54 to 10 of 2,136 terms. All 179 strand links measured 1.586–1.624 Å. Rwork/Rfree rose to 0.477/0.413. This comparison separates the effect of correcting the initial phosphate arrangement from changing the geometry weight.

For a separate X-shaped junction and duplex search, compare physically labelled overlapping sites under one crystal operation, lattice shift and permitted polar-origin adjustment for the whole moving body. Count extra sites after expansion to the physical molecule. The closest full-X/full-duplex match on this crystal differed by 20.74 Å over 36 shared residues, and both full cuts already represented all 186 sites. For a junction supported in a map, record the two labelled helix flanks as well as its centre. Vary the sampling mask before deriving a displacement. In the 6.31 Å 3T18 work-only crossover omit maps, shifting a 9 Å mask by 3 Å moved the apparent centre across a span of 8.35 Å in the weighted total map and 3.29 Å in the difference map. This was regional evidence for density. More precise arm directions would require additional information.

#### Two orientations on the same 9ZYW diffraction data

Two written placements of the same AlphaFold model each received the same 57 base pairs and 119 stacks through ordinary PostMR, ReadySet and one Phenix 2.2.1-6174 diffraction cycle. Phaser 2.9.0 searched 1,149 work reflections. Of 1,201 measured amplitudes, 52 carried the original free flag. Phenix filtered the same 11 work and one free observation in both refinements. We checked the original flags and both returned reflection files by Miller index.

| Native rank | Phaser TFZ | Final Rwork | Final Rfree | Labelled C1′ RMSD to the deposit |
| --- | ---: | ---: | ---: | ---: |
| 1 | 9.8 | 0.2683 | 0.3215 | 37.78 Å |
| 2 | 9.6 | 0.2648 | 0.2830 | 2.39 Å |

The independent readback used all 126 sugars, one P1 origin and one lattice translation per intact strand, with each placement’s starting origin held fixed through refinement. The deposited model supplied the retrospective register comparison. Rank 2 agreed with both the labelled register and the held-out data in this case. Its clashscore was still 43.12 after one cycle. A numerical control re-encoded exactly the same withheld indices as one in a second flag column. It reproduced every refined DNA heavy-atom position and both reported R factors. Testing three controlled rotations and isolating the contribution of the physical nick remain Willow milestones.

With the measured 7U3O-derived search model, Phaser wrote three orientations from another search of the same work reflections. The relative rotations measured 119.27°, 120.21° and 120.54°. All three entered the installed Birch handoff and were moved to new paths before PostMR. Their 57 pairs, 119 stacks and 1,138 work plus 51 test indices were identical in one ordinary Phenix cycle.

| Native rank | TFZ | Final Rwork | Final Rfree | Labelled C1′ RMSD |
| --- | ---: | ---: | ---: | ---: |
| 1 | 10.9 | 0.2652 | 0.2822 | 37.72 Å |
| 2 | 9.2 | 0.2895 | 0.3327 | 37.25 Å |
| 3 | 8.9 | 0.2877 | 0.3010 | 2.71 Å |

At 7.11 Å the best one-cycle Rfree selected a different arm from the deposited strand labels. Preserve the competing orientations. A comparison in which the nick, sequence and whole triangle rotate together cannot isolate the nick’s contribution.

### Build from a measured neighbour

Start with the experimental 5′→3′ sequence of each physical strand and a coordinate mmCIF. Give one forward source span per target strand. Use the mmCIF `label_asym_id` and `label_seq_id`. In this example the five bases of target A occupy measured positions 4–8 of strand X, and the five bases of B occupy positions 2–6 of Y.

```sh
nasolve premr scaffold --target-sequences target.txt --template neighbour.cif.gz \
  --span A=X:4-8 --span B=Y:2-6 --five-prime hydroxyl --out measured-model
nasolve premr prepare --scaffold measured-model --work-mtz work.mtz --out measured-trial
nasolve premr verify measured-trial
```

This route covers single-conformer canonical D-DNA with open physical strands and declared 5′ hydroxyls. It removes the phosphate group at those 5′ ends and preserves P, OP1 and OP2 inside each strand. Every chosen nucleotide needs its heavy atoms and a continuous backbone in the supplied image. A missing arm, an internal nick, a modified sugar or a crossing into a different crystal image needs a separate construction.

PostMR uses Coot for base changes. At unchanged residues PreMR checks every measured heavy atom. At substitutions it checks the sugar and phosphate, then measures the new C1′–N1 or C1′–N9 bond against the packaged NA-Val population interval. Lengths outside that interval appear in the console and in `scaffold.json` for refinement review. Retained coordinates must agree within 0.003 Å, and their occupancies and isotropic B factors must agree at PDB precision. The portable search contains the target, model, strand map and compressed input mmCIF. Verification repeats the measurements, including after the original folders move.

In the 10HF-to-10HC control, seven registered strands shortened by 20 nucleotides in total and required 16 base substitutions. With Coot 1.3.3, the model retained all 3,228 measured atoms. All 159 backbone joins measured 1.601–1.617 Å. All 3,382 heavy-atom records matched the historical Phaser search model in identity, coordinates, occupancy and B factor. Five newly built sugar–base bonds fell outside the population intervals. The earlier Phaser 2.9.0 search on 3,156 work amplitudes gave TFZ 11.6 and LLG 180. The new installed control repeated construction and search preparation. A second neighbour supplied only 124 of 126 target positions and was held before running Coot.

#### Rebuilding a withheld terminal pair in a measured duplex

In a separate construction control, both members of one terminal G:C pair in the published 1BNA duplex were hidden before fitting. Coot 1.3.3 supplied an ideal duplex from the physical sequences. One rigid placement used the sugars of the three retained inner pairs. The graft initially put the two O3′–P joins at 2.217 and 1.235 Å. A single Phenix 2.2.1-6174 geometry-minimization cycle allowed 60 atoms to move and held 426 fixed. Both native phosphate restraints were present. The joins reached 1.606 and 1.607 Å. Across the 38 withheld heavy atoms the RMSD to their independently retained coordinates was 0.70 Å. Both physical 5′ hydroxyls and all 72 sugar handedness checks survived. The longest terminal G:C contact widened to 3.31 Å. This single-pair control used geometry alone. A general end-extension command and its diffraction benchmark remain open. [1BNA](https://www.rcsb.org/structure/1BNA).

### Build one unplaced triangle from its ordered strands

`nasolve premr whole` constructs a complete, canonical DNA molecule before
molecular replacement. It accepts the reviewed antiparallel base pairs, the
seven physical strands in 5′→3′ order and the three directed duplex axes.
Each end can have its own overhang length. The emitted PDB has the ordered
base at every site, a 5′ hydroxyl and a separate TER on each strand,
occupancy 1 and isotropic B 40 Å². The coordinate frame belongs to the molecule.
ASU composition and crystal packing are determined during a later search.

For an original NAPrep pair-register drawing, supply the physical end chemistry
and each previously reviewed issue code. The example chooses drawing position
1 for the 5′ end of G. Use the centre and order of the actual construct.

```sh
nasolve premr whole --drawing drawing.json --target-sequences order.fa \
  --axes B D F --centre G --strand-start G=1 --five-prime hydroxyl \
  --regularize --out paper-body
nasolve premr verify-whole paper-body
```

A reviewed NASolve layout already contains its axes and end chemistry.
For a `nasolve.duplex-layout/1` card, supply the centre strand. If the ordered
centre is a rotation of the numbering used to draw the card, give its original
fingerprinted order with `--layout-order`. The same constructor can reopen
a verified canonical Coot library from `nasolve premr parts`.

```sh
nasolve premr whole --parts canonical-parts --centre G --strand-start G=1 \
  --regularize --out paper-from-parts
```

The program checks the six open strands exactly and derives all compatible
5′ positions of the cyclic centre from the physical sequence. If several
starts survive, the packet records all choices under `HELD_REGISTER`. Supply
an independently justified start, or construct each proposed start separately
from the layout. Each already-built parts library retains its own cut.
The [register plan](register-plan.md) compares the wider fixed-track
assignments, proper crystal rotations and chemically different cuts.

```mermaid
flowchart LR
    S["Physical strands and paired positions"] --> R{"Centre cut assigned?"}
    R -- "Several starts" --> H["Record compatible starts"]
    R -- "Assigned" --> C["Three canonical Coot duplexes"]
    C --> P["Fit the six directed crossover ports"]
    P --> W["Measure the written phosphates, sugars and contacts"]
    W --> N["Optional Phenix geometry minimization"]
    N --> G["Check physical links, pair planes, stacks and covalent geometry"]
    W --> D["Release or hold the rigid search body"]
    G --> D
```

Two directed crossover joins per rod pair locate the three vertices. A cut
that removes one of those ports produces a topology hold and preserves the
real nick. For eligible cases, the rigid fit starts with the triangle defined
by the observed port spacings. It samples six rolls per rod, refits the
24 lowest-scoring starts and ranks those fits using five crossover distances
from intact links in the source Coot duplexes and interarm heavy-atom
repulsion. Every rotation is proper. The written PDB check independently
fits each complete rod back to its source.

The optional conventional Phenix minimization uses a single molecule in an
orthorhombic P1 isolation box, two macrocycles and up to 300 iterations per
cycle. NARestraints supplies the ordered base pairs. Stacking terms join
immediate neighbours on the same physical duplex. The writer must retain the
expected O3′–P graph and all drawn pair and stack parallelities. The program
remeasures covalent bonds and angles against their printed native targets and
widths. Each local job uses the selected Coot or Phenix installation, with
optional `--coot`, `--phenix-root` and native `--timeout` arguments.

The audit checks every phosphate's four oxygen neighbours and their named
order, three sugar stereocentres per nucleotide, and all eligible interresidue
heavy-atom distances below 2.2 Å. It excludes the covalent 1–2 and 1–3
neighbours across each true O3′–P join. Native adjusted models also require
all covalent bonds/angles within five standard deviations.
`UNPLACED_SEARCH_PRIOR` exposes the exact checked PDB under `search_model`.
`HELD_GEOMETRY` retains the failing coordinates or the missing crossover
ports. Exit code 2 reports a hold. A successful `verify-whole` authenticates
either a release or a recorded hold. The program uses the
`NASolve[topology-fit]` extra for coordinate fitting and readback.

`whole.json` (`nasolve.pre-mr-whole/1`) binds the source files, physical
register, verified duplex library, written coordinate checks and, when
requested, the actual native inputs and outputs. The library is under
`parts/` with its original manifest. The usable PDB is
`search-model.pdb`, with the native isolation lattice and pair-restraint
metadata removed. A passed model can supply a search hypothesis. Evidence
for a measured pose, the mounted register and intermolecular end contacts
comes from the crystal.

### Build separate duplexes

#### Read the register from a drawing

Use a [checked NAPrep exporter](drawing-to-coot.md#check-the-triangle-exporter) to export one drawing's base pairs, including the strand and position of each letter. Supply a separate sequence file in physical 5′→3′ order for the material used in the experiment. Chain IDs follow the NAPrep strand list. Each duplex needs one declared axis strand.

```sh
naprep pairs PROJECT DESIGN DRAWING.pptx --out pairs.json
nasolve premr layout --drawing pairs.json --target-sequences target.txt --axis A --five-prime hydroxyl --out reviewed
nasolve premr parts --target-sequences reviewed/target.txt --layout reviewed/layout.json --out parts-library
```

This example has one axis. For a triangle, supply all three actual axes, for example `--axis B --axis D --axis F`. Use both `reviewed/target.txt` and `reviewed/layout.json` from that same export. An open drawing strand must match the corresponding physical sequence from its 5′ end. For a closed drawing path, PreMR compares rotations of that strand in its original direction. A unique sequence match sets the position of the physical 5′ end. Repeats can leave multiple positions possible. Supply the one-based drawing position from the experimental design with `--strand-start G=POSITION`. The layout records both the resolved starts and the starts you supplied.

Review an open drawing issue before acknowledging its exact code with `--accept-issue CODE`. An unresolved pair group still needs a corrected drawing or a separately reviewed manual layout. The output contains the original drawing-register bytes, the physical target and the translated pair ranges. After relocation, the library and the Phaser packet each recheck the drawing, the ranges and the strand crossings.

In a seven-strand 8–9–9 control, the drawing reproduced all 57 reviewed pairs. Coot rebuilt the same three 42-nucleotide search bodies and six inter-body strand crossings. A neighboring 8–8–9 drawing also had 57 pairs; its sequence mismatch was caught before construction. In a 17–17–7 control, the target centre strand began at drawing position 41. All 87 physical pairs agreed with the earlier reviewed register. The Coot comparison checks model construction. Diffraction placement and refinement have separate evidence below.

#### Triangle drawings and an averaged centre nick

Use `naprep pairs PROJECT DESIGN DECK --triangle --out pairs.json` with the updated NAPrep and give that file to `nasolve premr layout`. Choose the three helical strands with repeated `--axis` arguments. The drawing supplies the mode. Coordinates, diffraction and space group are unnecessary for this check.

For the canonical seven-strand case, PreMR tests whether rotating the three helical strands, relabelling their partners and shifting the centre through one third of its sequence preserves strand directions, complete sequences and every drawn base pair. The closed drawing must have exactly three sequence-compatible starts. When all three are equivalent, the layout records the three positions and uses the first for coordinate numbering. A specified `--strand-start` is retained. The molecule still has its physical 5′ and 3′ ends. The record makes no experimental assignment of the nick to one image.

A repeated word alone cannot establish this symmetry. An unequal arm or a changed pair can distinguish the registers. A site-specific modification, end treatment or experimentally distinguished strand must be checked before treating copies as chemically exchangeable. Birch can now select a representative canonical arm, search it and measure the resulting crystal-image crossovers. A local comparison carried chemically continuous canonical junctions into one working-data refinement. The installed repeat export writes the physical strands of a chosen canonical placement. Separate local experiments below introduced the declared locked residues and tested them against diffraction. A search for coupled arm positions that preserves the crossovers remains open. [Design-first slicing benchmark](campaign-model-roadmap.md#design-first-triangle-search-bodies-and-the-locked-3t17-control).

The installed handoff also preserved the 57 assigned pairs and unique centre start of the asymmetric 8–9–9 drawing when triangle mode was selected. In a separate synthetic seven-strand positive control, Coot 1.3.3 built all three canonical duplexes. The layout retained equivalent starts 1, 3 and 5 on the centre strand. Across the exported model parts, only its real first residue had a 5′ hydroxyl. At the two internal cuts, residues 3 and 5 retained P, OP1 and OP2. No OP3 was introduced. This checked the chemistry of both cuts before MR.

#### Supply a manual register

A reviewed layout uses the physical 5′→3′ sequence of each strand, including its nick register. Prepare a chain-labelled NASolve sequence file first. A layout can describe a duplex or a group of arms. Each paired position belongs to one axis strand. Each run lists an ascending interval on one strand and a descending interval on its antiparallel partner. Each unpaired end can extend only its own connected duplex. A gap or mismatch needing new chemical intent is reported.

For two complementary four-base strands A and B, write a JSON card of this form. Replace the hash with the SHA-256 of the exact sequence file and supply the intervals for your design.

```json
{"schema":"nasolve.duplex-layout/1", "target_sha256":"SHA256_OF_TARGET_FILE",
 "physical_five_prime":"hydroxyl", "axes":["A"],
 "pair_runs":[[["A",1,4],["B",4,1]]]}
```

```sh
nasolve premr parts --target-sequences target.txt --layout layout.json --out parts-library
nasolve premr prepare --parts parts-library --body body_001 --work-mtz work.mtz --out one-body-trial
```

Coot builds right-handed canonical B-DNA templates. NASolve assigns the requested heavy atoms to physical residues, keeps sequence positions, and gives every body distinct search-chain labels. Only the true hydroxyl 5′ ends lose their phosphate. At a strand crossing the receiving body retains P, OP1 and OP2. The library records the two bodies and the O3′ and P atoms that must join after placement. Distances between different unplaced bodies carry no structural meaning. Inside each continuous segment the constructor checks for a plausible O3′–P separation. Each source body is reusable across datasets. A prepared search copies only the chosen coordinates, its compact source records and the inputs needed to replay that search.

### Scientific scope and next gates

The alternatives here cover canonical DNA with an explicitly reviewed pairing layout. The native control builds three independent duplexes and the single-body control uses the complete target composition. Construction, independent placement, a physically connected crystal assembly and survival after refinement are four distinct measurements. A useful partial placement can give a starting point for a second search even at modest TFZ. Record the selected placement and inspect work-map support around the missing body. Whole-body crystal images, origin choices, alternative indexing and the physical nick all affect a comparison with a deposited reference.

The original scaffold, arm-trimming, pairing-register and independent-part prototypes remain at the [NAPrep development checkpoint](https://github.com/kjw378/NAPrep/tree/b683682d518393b1a85de7cc3ed794e9396eb2b6). NASolve now owns measured trimming, base substitution and ideal duplex construction for diffraction. Numbered Birch searches preserve alternative placements. Extension past measured strand ends remains open. A complete, explicitly chosen canonical placement can enter ordinary PostMR and AutoRefine with its original flags. Pine/Willow receives placed bodies with their transforms for joint contact and register checks. Comparing screw hands and nick registers belongs with MR diagnosis. NAPrep owns the drawing and the AlphaFold request and return.

#### Choosing a duplex and testing a bend

A measured duplex can supply curvature before MR. Map each target strand and partner to the source in sequence order, including any change of crystal image. Rebuild changed bases from the target sequences. Compare the measured body with a drawing-derived duplex on the same target atoms, composition, work observations and rank budget. Keep each written placement. A donor can contribute a useful arm even when its crossover or nick belongs to a different strand route. The installed `premr scaffold` command accepts continuous source spans. A split-image donor or a changed crossover requires separate, explicitly checked construction.

| Observation on the new crystal | Discriminating comparison |
| --- | --- |
| A placed duplex forms the expected assembly with open joins | Calculate fixed-coordinate work phases from its written ASU. Compare work-amplitude agreement across ranks at common scattering and scale, then inspect every target strand and crystal-image partner. The same working rows contributed to MR. |
| The physical ends appear close enough to join | Check the span between the adjoining sugars against the reach of the intended bonds. Verify every native bond, angle and torsion on the declared sequence graph, including true ends. After a repair, read the written coordinates for tetrahedral enclosure, named oxygen order, sugar handedness and neighbouring-molecule contacts. |
| An arm bend improves the working fit | Give the unperturbed and bent starts the same backbone repair and ordinary refinement. Record applied coordinate weights and group B factors by cycle. If the weight paths diverge, compare the same two starts at one fixed coordinate weight. Assess paired residuals on the original test indices along with local geometry and packing. |

These comparisons can be made without a solved target. The lab's measured-duplex and asymmetric-arm controls exercise them as separate steps. Automatic choice among model sources and automatic release of a repaired scaffold remain development work. A local crossover shift still requires the physical strand sequences to be propagated through the new sites. [Measured neighbour construction](#build-from-a-measured-neighbour) · [Fixed-pose phases](#phase-a-triangle-that-is-already-placed) · [Crossover resequencing](#resequence-a-moved-crossover).

The proposed library comparison tests whether the target drawing can retrieve a useful measured neighbour and which cut carries its shape into MR. [Donor selection, winged duplexes and the withheld-target test](campaign-model-roadmap.md#select-measured-mr-templates-from-a-drawing).

#### Join and recut a measured donor before MR

In the 3T18 development test we rebuilt 3T17 for the target 31-mer and its 5/18/6 crossover register. The deposited donor's two 1.61 Å connections became 8.24 and 6.31 Å gaps at the new sites. Moving paired blocks with opposite local 12° twists reduced these to 6.33 and 4.86 Å. A single geometry-only Phenix cycle with the 179 intended backbone bonds, 87 base pairs and 161 stacking steps joined both crossover classes near 1.62 Å. Both phosphorus atoms lay within their four oxygens with the expected oxygen order. Six older gaps elsewhere remained at 3.37 or 3.96 Å. Both joined sources exceeded the exploratory one-base-rise movement allowance and were retained only as search hypotheses.

![First-ranked 3T18 long and winged duplex placements against 8SJS and their longest independent strand joins](figures/birch-measured-donor-mr.svg)

The 28-pair duplex and the 20-pair stem with two four-pair wings have identical atom counts and cover the same 168 physical sites. The long fragment has to find both crossover partners after placement. The wing carries both crossovers inside the cut, so its independent test is the duplex continuation between copies. Among 31 placements, the first joined, untwisted long duplex lay 2.82 Å RMS from the deposited sugars. Applying a twist before joining gave 2.79 Å and shortened the two independent joins from 4.19/3.41 to 2.88/2.73 Å. Its common-scale working-amplitude residual rose from 0.468 to 0.481. The 0.03 Å difference in sugar agreement at 6.31 Å resolution offers little basis for choosing a twist. The comparison uses one crystallographic operation, lattice translation and common polar origin for the labelled model.

| Transfer control | What the matched experiment showed |
| --- | --- |
| 3T12 donor into 3T13 | Four complete seven-strand models retained all 179 bonds at 1.60–1.62 Å after one restrained cycle. The untwisted, initially gapped model gave original-setting Rwork/Rfree of 0.410/0.442 versus 0.418/0.468 when joined before MR. On the 67 measured free reflections the paired interval for the final Rfree difference was +0.009 to +0.042. |
| 2T7 donor into the base 2T8 crystal, 8DAG | The untreated long duplex placed 96 common sugars at 2.86 Å RMS at rank 1. Prejoining after a positive local twist produced good source crossover bonds but its closest returned long duplex lay 26.55 Å away. The prejoined, untwisted wing retained a 4.35 Å placement at rank 2. |
| Annealing two partial 3T13 models | Relative to three coordinate cycles alone, one 2,500→300 K anneal moved original Rfree from 0.474 to 0.454 in the gapped start and from 0.441 to 0.523 in the repaired start. Both paired intervals included zero. Intramolecular contacts below 2.2 Å rose from 6 to 24 and from 6 to 12. |

These are controlled research comparisons. For an unseen crystal retain a straight drawing model and the untreated measured donor alongside the prejoined donor. Keep the physical nick, the inter-copy joins and the neighbouring molecule visible. Before promoting a placement, check the paired rings, sugar attachments, phosphate order and the original free reflections after matched refinement. The library records the open 2T5 and 3T15 architectures explicitly.

#### Planned drawing-to-bend checks

Use 4T28 first and 3T18 second, once Willow can compare where a duplex bends using geometry and working diffraction data. NAPrep records the source panel, physical strand paths, pair register, junctions and any ambiguities. PreMR builds the search bodies and records their placements with the original observation and Free R assignments. Freeze those drawing-derived choices and retain competing placements before comparing with the deposited coordinates. The previously discussed bend in 4T28 is prior knowledge. [Published designs](https://doi.org/10.1073/pnas.2321992121), [4T28 / 8SJW](https://www.rcsb.org/structure/8SJW), [3T18 / 8SJS](https://www.rcsb.org/structure/8SJS).

The same installed commands must reproduce the proposals and comparisons for both designs from explicit inputs. Derive bend locations from the declared strands, local geometry and working data. Preserve failed and tied alternatives. Willow/Pine owns the periodic junction checks, bend redistribution and matched recovery. [Willow transfer criteria](https://github.com/vecchioni-lab/NASolve/blob/willow/docs/topostitch.md#drawing-led-bend-transfer-controls).

#### Compare the 3T18 triangle with the solved crystal

The published 3T18 strand sequences and the family drawing specify a seven-strand, 186-nucleotide triangle with 179 physical backbone joins. Each arm has five paired positions on one side, an 18-pair middle, six paired positions on the other side and two-base overhangs. Birch preserved this register while comparing a duplex and a junction-centred X cut from the same connected triangle. The original placement and construction files were frozen before this comparison with 8SJS. Earlier work had examined the deposit. The subsequent placement searches reused the same drawing-derived coordinates and the same 1,909 working amplitudes. All 143 original test-bin indices were excluded throughout. [Paper and strand designs](https://doi.org/10.1073/pnas.2321992121) · [Deposited 3T18 structure](https://www.rcsb.org/structure/8SJS).

The oriented drawing model lies 6.41 Å from the deposited triangle across 186 labelled C1′ atoms, allowing one crystal symmetry operation, lattice translation and polar origin for the whole molecule. A separate fit on the central 18 pairs gives 2.45 Å across 36 sugars. In that same fit the five-pair and six-pair flanks miss by 10.46 and 4.48 Å. The flanking paired axes turn 26.5° in the drawing, 28.0° after rebuilding the ends, and 56.3° in the deposit. The rigid model identified the observed sticky neighbour. After two-triangle backbone recovery all 358 physical phosphodiesters span 1.575–1.617 Å, yet the crystal-frame sugar RMSD rises to 7.37 Å and the shell-normalised working-amplitude correlation falls from 0.252 to 0.167. The experimental coordinates at 6.31 Å leave the location and distribution of the curvature uncertain. [Willow’s bend-location controls](https://github.com/vecchioni-lab/NASolve/blob/willow/docs/topostitch-periodic.md#w466--do-midpoint-paths-identify-a-bend-location).

| Search body | Leading Phaser placement | Closest written placement in the declared strand register |
| --- | --- | --- |
| Drawing-derived complete arm, 62 nt | TFZ 9.2, LLG 85 | Rank 3, crystal-frame sugar RMSD 6.65 Å. Its two crossover classes span 8.51 and 10.28 Å. |
| Arm with rebuilt ends, 62 nt | TFZ 10.0, LLG 110 | Rank 1, 12.03 Å. Its worst crossover spans 14.93 Å. |
| Ideal duplex, central 18 pairs | TFZ 9.0, LLG 80 | Rank 3, 4.71 Å over the 36 sugars Phaser actually placed. |
| Drawing-derived duplex, same 18 pairs | TFZ 8.8, LLG 72 | Rank 4, 8.71 Å over the same sites. Projecting the complete parent places its 62 sugars 10.48 Å away and leaves a 10.07 Å crossover gap. |

Phaser scored the two 18-pair cores with identical atom inventories and scattering composition. Their input sugar coordinates differ by only 0.41 Å after superposition. Each supplied four written alternatives. The projected flanks inherit their parent’s geometry and have no independent Phaser score. For an unresolved placement, retain lower ranks, inspect the external junctions and test competing arm curvatures against working diffraction. The centre-nick phase still has three symmetry-equivalent assignments. The original Free R set remains available for a later assessment.

Across 28 written ranks from seven related searches, six search bodies had a physical parent for checking external joins. For all four duplex-derived bodies with a parent, the rank with the smallest worst external gap was also closest to 8SJS on the scored sugars. The full and shortened X bodies each broke that correspondence. Their best worst gaps remained 39.2 and 38.3 Å. The ideal core had no defined physical flanks. These single-crystal comparisons support reviewing external gaps alongside Phaser scores, with separate checks for each cut and absolute gap size.

**Willow bend and bridge trial.** The third complete-duplex placement had 8.51 and 10.28 Å gaps. Its saved Phaser map contains working FWT/PHWT and DELFWT/PHDELWT coefficients on 1,909 working indices. A locally rebuilt bridge carried through ordinary Phenix refinement closed the six crossovers to 1.605 Å. Its Rwork/Rfree reached 0.407/0.385 against 0.381/0.328 for the gapped arm. The crossover position remains unresolved. [Matched search and refinement](#try-a-bend-before-searching).

#### Resequence a moved crossover

Use the actual strand sequences, a checked canonical DNA pairing layout and one complete molecule in physical numbering. Specify the donor on one strand of each reciprocal crossover. The register reader follows the other strand through the junction, tests the two adjacent paired slots, and preserves the physical ends and each strand’s 5′→3′ order. It records both partners at each reassigned slot, including any noncanonical pair. A strand end, an unpaired neighbour or an untraced reciprocal crossing limits the available alternatives.

```sh
nasolve premr stitch-register --target-sequences target.txt --layout layout.json --after A:8 --out registers
nasolve premr stitch-model --register registers --physical-model physical.pdb --offset -1 --out earlier
nasolve premr stitch-model --register registers --physical-model physical.pdb --offset 0 --out original
nasolve premr stitch-model --register registers --physical-model physical.pdb --offset 1 --out later
```

The example moves one junction. Repeat `--after` for each equivalent physical junction to move together. The constructor checks the stored register against its original drawing and target. It walks each strand from its 5′ end, assigns the corresponding coordinate scaffold and uses the existing PostMR Coot constructor wherever the scaffold carries a different base. The returned molecule must have the complete target sequences, canonical heavy atoms, original 5′ hydroxyls, standard sugar hands and retained scaffold coordinates, occupancies and isotropic B factors. Each substituted glycosidic bond and every consecutive O3′–P separation are recorded. A changed pairing can be noncanonical. These coordinate products require local backbone recovery, packing checks and compatible restraints before matched refinement. The output represents one unwrapped physical molecule. A diffraction calculation also requires a declared unit cell and molecular copies.

For a matched refinement, identify every written ASU residue whose pairing partner changes between the two registers. Prepare the common starting rank with the full-model recipe and repeat `postmr --exclude-secondary-site CHAIN:RESIDUE` for those sites. Both manual coordinate children inherit the same compiled pair and stack terms. The preparation report records each excluded site, its detected pairs and its adjacent stacks. Covalent geometry continues through the normal Phenix and registered image-link owners. Reopening a previously prepared checkpoint retains its original policy.

In the 3T18 control all seven strands retained their 186 nucleotides. Coot 1.3.3 rebuilt six bases for each signed shift. Moving the crossing earlier on the fixed long duplexes produced three A·A and three T·T pairs. Moving it later produced three C·C and three G·G pairs. Both alternatives opened twelve strand links. The largest gaps were 8.76 and 7.49 Å, respectively. At a common fixed scattering model the four-scale amplitude residual on 1,909 working reflections was 0.4669, 0.4676 and 0.4683 for earlier, original and later. The local geometry and near-tied work readback do not locate the correct crossover at 6.31 Å. The private `2026-12-08-3t18-bend` checkout preserves the models and the separate displacement-only controls.

After a checkpoint returns, run `nasolve premr checkpoint-geometry RUN --checkpoint ID --stitch-register registers --offset 1 --phosphate-enclosure --out geometry.json`. This optional version-3 report verifies the original target, layout, ends, register contents and crystal frame. Each of the original physical links keeps its drawing classification and gains a proposed-stitch classification. Both sets of crossover angles and named-oxygen enclosures can be inspected in the same coordinates. The caller supplies the register hypothesis. The report establishes its measurement scope and leaves model construction and scientific selection to their recorded owners.

In a matched periodic geometry recovery of 3T18, the earlier stitch reversed the named oxygen order at three phosphates. The later stitch retained all sugar hands and phosphate enclosures; its longest O3′–P link was 1.78 Å. One ordinary Phenix 2.2.1-6174 macrocycle compared that model to the equally relaxed original, with the same 27 shared pairs, 52 stacks, image links and original data. Rwork/Rfree was 0.4195/0.3914 for the original and 0.4265/0.3932 for the later stitch. The new crossover lengths were 1.641 and 1.649 Å. Three equivalent base contacts measured 2.17 Å. The original and later models had 68 and 88 local measurements outside the 2,136 covered NA-Val intervals. The C10 O5′–C5′ attachment at the shifted crossover reached 1.757 Å.

Three macrocycles from the same two locally relaxed starts gave Rwork 0.3726 for both. Rfree was 0.3968 for the original register and 0.3850 for +1. All four refinements used the same 1,909 working and 99 test reflections. Fitting the amplitude scale on work and applying it to the test indices gave a three-cycle +1 minus original difference of −0.0059. Its conditional 95% interval from paired resampling was −0.0380 to +0.0328. The +1 crossovers measured 1.625 and 1.646 Å. Its C10 attachment shortened to 1.588 Å, compared with 1.465 Å at the same residue in the original register. Its C10 N2···D7 O2 contact opened from 2.167 to 2.207 Å. All 558 sugar configurations and all 179 named phosphate arrangements survived. The original and +1 models had 82 and 153 measurements outside the 2,136 covered local NA-Val intervals. Of these, 17 and 50 respectively touched one of the six ASU nucleotide sites bordering either crossover register. The matched diffraction comparison leaves the register unresolved at 6.31 Å. The editable sequence diagrams, fixed omit-map views, downloadable models and receipts for both budgets are in `ScienceCheckouts/Rowan/2026-12-08_3t18-bend/stitch/index.html`. The private evidence index is `NASolve:branch-artifacts/birch/2026-12-08-3t18-bend/manifest.json`.

The deposited 3T18 coordinates were compared only after these models and measurements were frozen. Excluding the disputed sites when tracing the crystal images recovers the same physical strands. In the published model, physical B25 faces G13 with 3.09 Å between their closest Watson–Crick edge atoms. The +1 assignment puts C9 opposite B25. Even the closest crystal image of that candidate partner is 18.53 Å away in the deposit. The original-register model still gives 29.2° between fitted terminal duplex directions, compared with 56.3° in the deposit using the same five- and six-pair windows. This control favors keeping the original register while testing more arm curvature in this crystal. On a new dataset, generate alternatives from the supplied strands and evaluate placement, attachment geometry and matched diffraction before selecting one. The installed stitch commands use the physical strand inputs. The comparison figures are in `ScienceCheckouts/Rowan/2026-12-08_3t18-reference/index.html`. [Deposited 8SJS coordinates](https://www.rcsb.org/structure/8SJS).

At the marked reciprocal crossing, the original three-cycle ring-plane angles were 22° and 27°. The later register exchanged the partner bases, giving G·G and C·C angles of 67° and 69°. At construction the guanine N2 atoms were only 0.43 Å apart. The rings had been placed within 1.2° of their original scaffold planes. The large tilt emerged in local geometry recovery. The earlier register changes different neighbouring pairs. Its locally recovered A·A pair has a 17° plane angle and about 2.7 Å of out-of-plane separation. Check partner identity, stacking and displacement together whenever an apparently good bond distance is used to judge a stitch. The coordinate comparison at 6.31 Å does not resolve individual hydrogen bonds.

Two additional equal-budget controls retained the original physical strands and used working data to choose a small arm motion before three ordinary cycles. The unperturbed, interior-bend and terminal-bend returns gave Rwork/Rfree 0.3325/0.3574, 0.3454/0.3621 and 0.3229/0.3462. All three final F-models retained 1,908 working and 99 test observations, excluding the same original working index (17, 10, 1). Reusing the working amplitude scale on the test set gave a terminal-minus-control residual difference of +0.0054 with a conditional 95% interval of −0.0420 to +0.0398. The terminal motion increased fitted duplex-end turning from 29.1° to 30.6° and the local NA-Val outlier count from 120 to 147. Both candidate families remain experimental options. A different starting duplex can be tested by using the same target sequence, scattering inventory and observations for its measured and drawing-built equivalents.

The illustrated checkout is anchored at `ScienceCheckouts/Rowan/2026-12-07_3t18-junction/index.html`. The source models, measured ranks, image conventions, local geometry, validation commands and checksums are indexed under the everyday NASolve checkout at `branch-artifacts/birch/2026-12-07-3t18-junction/manifest.json`. No coordinates or reflection data accompany this guide.

#### Does an assembled search model survive refinement?

A seven-strand 8–9–9 model assembled from duplexes and the manually solved crystal each underwent five Phenix 2.2.1-6174 macrocycles. Both used the ordinary NASolve full-model pairing and AutoRefine default settings, identical work observations and original Free-R flags, and matched DNA-only occupancy and starting B factors. The rebuilt input supplied all 57 drawn pairs to the restraint builder. The manual input supplied 56. The centre strand also had different physical 5′ starts. All six rebuilt strand crossings remained covalently joined, and both work and free residuals decreased. The manual structure retained a substantially better diffraction fit. Independent rigid fits of the three final duplexes accounted for about a quarter of the squared sugar-position discrepancy and would stretch one crossover to 3.55 Å. A test of coupled duplex deformation must keep the real strand connections. The laboratory checkout retains the models, per-site chemistry, reflections policy and measured R factors.


#### Can a drawing-built triangle fit the working diffraction data?

The 3T17 drawing specifies seven physical strands, including a single centre strand. The canonical experiment replaced the locked positions with their ordinary base equivalents, kept the prescribed pair register and assigned one conventional phase to the centre nick. Three ideal duplexes supplied the coordinates. Searching one straight arm, or just its 17-base-pair middle, left the intended junction partners far apart. A measured-arm control recovered the previously observed crystal location.

In a separate local experiment, a finite threefold rotation placed the three duplexes around the same centre. The full molecule contained all 179 expected backbone links, including six crossings between duplexes. The complementary sticky ends and the working diffraction amplitudes independently preferred similar orientations about the crystal axis. The drawing supplied the strand routing and the explicit physical ends. The experimental lattice supplied the axis placement and the symmetry-related neighbouring triangles.

One Phenix 2.2.1-6174 diffraction cycle then refined the whole molecule in a primitive computational cell. This permitted a single physical nick. All equivalents of each hexagonal reflection stayed together, and the original Free R observations were omitted throughout. Two otherwise matched runs tested the effect of pairing the sticky ends with their neighbours. A third used the previously selected working-data orientation of each duplex about its own axis. After returning the models to the experimental R3 setting, the working amplitudes favoured the latter starting shape. Its six crossovers and sugar hands survived. After one cycle, a representative arm with its position erased could be found again by unrestricted Phaser on the same working observations. Reading all six partner distances through one common crystal generator put them in the correct neighbourhood. This re-search checks whether the refined shape carries placement information and uses the observations that helped shape it. An additional geometry-only trial let the sugars and bases move with each phosphate and its adjoining carbons held fixed. Fewer intended base pairs were too short, the six crossover geometries were preserved, and Phaser still found the working-data placement. Re-expanding the actual Phaser placement on its seven physical strands gave six near crossover partners. Moving only the six phosphate connectors in a local Phenix geometry cycle recovered all six O3′–P bonds while holding the rest of the molecule fixed. Some intended base contacts remained too short for a locked-site claim. The same frozen canonical fragment was also searched against the archived 5LNA working data, using the original index-level test flags. None of its three written placements connected all six designed crossovers. The full-data STARANISO block had marked held-out observations as observed, so the original deposition block supplied the independent flag check. Those three placements left the new crystal unresolved. The [independent 5LNA comparison](#can-the-registered-arm-transfer-to-the-independent-5lna-crystal) follows both a registered prediction arm and a connected drawing-only parent in that crystal. The laboratory checkout retains the starts, the independent working-reflection groups, the original-setting readback and the measured comparison. The historical target supplied a retrospective positional check. This experimental construction has no automatic path into ordinary refinement. The subsequent [locked-model experiment](#refining-the-drawing-built-locked-3t17-model) added the three chemical substitutions per repeat and scored the resulting seeds against the original Free R observations.

#### Refining the drawing-built locked 3T17 model

A separate local construction placed one locked cytidine (A1C3T) and two locked thymidines (ATL) on each repeated strand of the seven-strand molecule. The sequence and mutation card fixed all nine sites. Ideal component geometry and numerical restraints supplied the cage chemistry. The experimental target coordinates were reserved for comparison. Geometry minimisation retained the 36 monitored cage configurations, all 18 adjoining phosphodiesters and the six strand crossings. Superposing all 186 sugar C1′ atoms on the experimental molecule gave 3.85 Å RMSD for this model and 2.31 Å for the first canonical AlphaFold return. Both fits used one rigid transform for the whole molecule.

One Phenix 2.2.1-6174 coordinate-refinement cycle used 1,163 original working reflections with their primitive equivalents grouped together. A further 255 working reflections monitored that cycle. At a common X-ray weight, the nine cages retained their configuration, all 179 backbone links were 1.60–1.62 Å and the declared pair contacts at the nine sites ranged from 2.28 to 2.99 Å. Six other declared pair contacts remained shorter than 2.2 Å and 39 exceeded 3.6 Å. With the automatically estimated weight the locked model developed a 0.96 Å interbase contact despite a lower diffraction residual.

Coordinates and the chemistry decision were frozen before evaluating the 66 original Free R reflections. In the original R3 setting, with scales fitted to the 1,418 experimental working amplitudes, the geometry-only locked model gave Rwork/Rfree 0.3886/0.4871 and the common-weight locked model gave 0.3256/0.4249. The corresponding refined canonical model gave 0.3603/0.4774. Rescoring the deposited model with its experimental displacement parameters gave 0.2036/0.2286. Work-only maps with the complete modified residues omitted showed positive difference density around all three distinct positions. At 5.42 Å the maps support nucleotide placement at that scale. Chemical identity and sugar-bridge geometry depend on the experimental design, restraints and stereochemical checks. These experiments establish a connected refinement seed. Further recovery of ordinary base pairs in 3LNA remains open.

A four-macrocycle continuation improved the primitive-cell Rwork from 0.3031 to 0.2217. The 255 monitoring reflections also came from the original work set. All 179 backbone links and all nine cages survived. Among the 225 drawn pair distances, the count above 3.6 Å fell from 39 to 25, while the count below 2.2 Å rose from six to eleven. The shortest was an ordinary thymine O4 to adenine N6 at 1.45 Å. The one-cycle seed remains the reviewed model.

At that fixed short contact we independently varied the exported `covale` annotation and the 2.8 Å Phenix distance edit. The annotation had no measurable effect on the native restraints or forces. The distance edit installed a harmonic term that favoured opening the pair and excluded its direct van der Waals repulsion. Angles and plane parallelity opposed an opening displacement of the two atoms. Removing just that distance edit restored a 3.12 Å native nonbonded contact and a strong opening force. This measures the local forces at one endpoint. The effect of changing those weights across structures remains untested. [Earlier PDU connection-label control](backbone-chemistry.md#how-phenix-labels-base-pair-restraints-in-the-pdu-scaffold).

#### Can the registered arm transfer to the independent 5LNA crystal?

The same seven canonical sequences form the 3LNA and 5LNA triangles. For 5LNA, the coordinate-free mutation card specifies five locked residues on each of three physical 31-mers. We took the already registered arm from AlphaFold Server model 0 and searched only the 2,255 original working amplitudes from the separate 5LNA crystal. Phaser 2.9.0 wrote one placement (TFZ 12.4, LLG 260). All six drawn crossovers shared a finite threefold image. Three O3′–P distances started at 0.84 Å and the other three at 1.81 Å. In the earlier straight-arm controls the longest required crossover exceeded 25 Å at every written placement.

The local construction restored the seven physical strands and introduced all 15 locked sugars using ideal cage coordinates. Phenix 2.2.1-6174 carried the model through geometry minimisation and one coordinate-refinement macrocycle. A canonical sibling used the same starting placement, restraint policy and X-ray weight. Following refinement, all 179 O3′–P links in the locked model measured 1.603–1.613 Å, all 60 monitored cage stereocentres kept their hand and all 225 intended pairing distances lay between 2.24 and 3.57 Å. The model assumes a single phase for the linear central strand’s nick. The crystal averages that phase.

| Frozen 5LNA model | Rwork | Rfree |
| --- | ---: | ---: |
| Locked, after geometry minimisation | 0.3411 | 0.3070 |
| Locked, after one diffraction cycle | 0.2931 | 0.2822 |
| Canonical, after the matched cycle | 0.2879 | 0.2706 |
| Experimental 9ZS1 model, rescored | 0.1793 | 0.1988 |

The comparison uses the experimental R3 cell and the original 120 Free R reflections. Coordinates and chemistry decisions were frozen before their amplitudes were read for scoring. Scale and solvent terms were fitted on working observations. An atomic-only comparison with four working-data shell scales reverses the small ordering of the refined siblings. Five whole-residue omit positions showed positive difference density; the weakest was the locked T at position 22, also the weakest in the experimental reference calculation. The 4.91 Å data support the nucleotide placement. The experimental design supplies the locked-sugar identity. Retrospective comparison with the experimental model gave 1.20 Å RMSD across all 186 sugar C1′ positions in one fit. This is a prediction-assisted test of a refined seed. The independent 3LNA route above starts with ideal duplexes.

A separate drawing-only control used the 17 paired positions in the middle of the ideal arm. At the three written 5LNA Phaser placements, projecting the whole straight arm into the same position left the longest required crossover at 54.81, 33.36 and 79.55 Å. A second test kept the whole canonical triangle connected and placed its designed threefold axis on the crystal axis. Orientation selection used 1,834 working reflections. On the other 421 working reflections, shell-normalised amplitude correlation was 0.200 for the selected model and 0.011 for the same molecule rotated a further 60°. The strongest agreement was in the lower-resolution shells. The original 120 Free R observations were excluded. This tests an orientation of an already assembled motif in R3.

The placed drawing-built triangle then received the same fifteen-lock mutation card and the same one-cycle Phenix protocol as the prediction-assisted model. All 179 backbone links measured 1.605–1.612 Å, the six crossovers measured 1.607–1.610 Å and all 60 monitored cage stereocentres retained their hand. The 225 intended pairing distances were 2.355–3.386 Å. The number of intermolecular heavy-atom pairs closer than 2.2 Å fell from 55 before geometry minimisation to 30 after it and zero after diffraction refinement. The C2′–C3′–O3′ angle at locked T19 in each of the three repeated strands remained 122.5–122.8°, against a restraint target of 109.4° with a 3° width.

| Starting shape for locked 5LNA | R on 1,834 work reflections | R on 421 other work reflections | Crystal-frame sugar RMSD | Whole-molecule sugar RMSD |
| --- | ---: | ---: | ---: | ---: |
| Drawing and ideal duplexes | 0.4947 | 0.4891 | 5.84 Å | 5.16 Å |
| Drawing and registered prediction arm | 0.2906 | 0.3074 | 1.22 Å | 1.20 Å |

These are fixed-coordinate comparisons after one matched diffraction cycle. Scale and solvent parameters were fitted in the original R3 setting using only the 1,834 work reflections. The other 421 were excluded from the fit and had been available at the earlier prediction-assisted placement stage. Neither row uses any of the original 120 Free R amplitudes. Both retrospective coordinate measurements use the same 186 labelled C1′ sites. The crystal-frame metric permits a proper R3 image, lattice translations and a shared polar-origin shift. The whole-molecule metric permits one arbitrary proper rigid fit.

In the drawing-built model, fitting each 62-nucleotide arm separately to its experimental counterpart would reduce the sugar RMSD from 5.16 to 3.10 Å. Each arm would rotate about 36° around its own long axis, and the six real crossover bonds would stretch to 5.51–5.55 Å. This measures a whole-duplex displacement. The construction kept the original sequence register. A future diffraction-guided fit must allow the arms and the crossover windows to move together while maintaining physical strand continuity.

We also tested whether the 5LNA working data could select that collective motion. A second connected shape had already been chosen from ideal duplexes using only the independent 3LNA working data. Its shell-normalised correlation on the 421 other 5LNA working reflections was 0.211, compared with 0.200 for the earlier geometry-selected shape. We then searched the original full duplex-rotation family on the 1,834 5LNA working reflections. Both finite threefold senses and the full range of arm and triangle rotations were represented. The opposite molecular face was verified to coincide with a represented choice up to a crystal threefold rotation. The search examined 288 coarse geometries, followed by 25 local geometries around the training winner. The drawing identified the six crossing partners. The source duplex supplied the target bond length. The original Free R reflections and the experimental coordinates were excluded.

The frozen 5LNA winner gave 0.217 on the 421 other working reflections and 0.074 after rotating that entire triangle a further 60°. Six intended phosphodiesters measured 1.598–1.599 Å. The unrelaxed model still contained 168 other heavy-atom contacts closer than 2.2 Å between different arms of the same molecule after excluding bonds and their angle neighbours. There were 258 close contacts between neighbouring molecules. Reproducing the crossing distances left a substantial chemical recovery problem.

Using the same generator convention and its corresponding proper face rotation, 5LNA work selected a duplex roll of 174°, compared with 210° for the geometry-selected model and 168° for the previously selected 3LNA model. The equality of the two face conventions was verified on all 1,265 atoms of the representative arm and the full threefold generator. The earlier 36° retrospective displacement used a separately measured duplex axis.

With the same fifteen locks, pair restraints, geometry preparation and single diffraction cycle, the 5LNA-selected roll gave a crystal-frame sugar RMSD of 3.66 Å and a whole-molecule RMSD of 3.52 Å. All 60 monitored cage configurations and all 179 phosphodiesters survived. The six crossings were 1.606–1.610 Å, and the three T19 angles were 108.7–109.0°. The R value on the 421 other working observations was 0.4886, close to 0.4891 for the geometry-selected parent. Twenty-four intended pairing distances exceeded 3.6 Å, with a maximum of 4.80 Å. Nine other inter-arm distances remained below 2.2 Å after excluding the covalent bonds and their angle neighbours. Three distances between neighbouring molecules also remained below 2.2 Å. The construct is closer to the experimental sugar trace and still has substantial local packing and pairing errors. Independent fits of the three duplexes leave 3.10 Å RMSD.

The 24 long contacts in the 5LNA-selected model belong to four canonical positions per repeat. Along the 31-nucleotide strand they occur at positions 9, 10, 27 and 31. Three contacts at position 10 round to 3.60 Å, just above the descriptive screen. At position 31 the distances reach 4.66–4.80 Å. All 33 intended contacts at the fifteen locked pairs measure 2.65–2.91 Å. Reading the distances directly from the native coordinates and the 225 written pair assignments reproduced the drawing-based counts.

Fitting each arm to the crystal using its 58 paired C1′ sites gives 2.76 Å RMSD across the three arms. The mean squared displacement of the two sugars in a pair equals the squared displacement of their midpoint plus the squared change in the vector from that midpoint to the first labelled sugar. Midpoint displacement perpendicular to the long axis of the experimental arm accounts for 69% of the paired-sugar squared discrepancy. The other contributions are longitudinal midpoint displacement (9%), vector direction (21%) and vector length (less than 1%). Several bending or junction motions could produce this lateral difference in the trace. The three arms are symmetry relatives. A prospective recovery can test a coupled change in arm shape on the working data while protecting the six crossings and checking the four ordinary pair positions.

The installed NAPrep route was also exercised on an asymmetric seven-strand drawing (9ZYW). The original slide supplied 57 assigned pairs. All seven strand copies were distinguishable by sequence. The prediction supported 143 of 147 intended atom contacts in the descriptive 2.2–4.0 Å interval. The installed PreMR command exported arms containing 40, 42 and 44 nucleotides and prepared a three-body packet with six declared strand crossings. This intake check stopped before launching Phaser.

### Validation and handoff

The signed-register runtime at `4328fe646c6b1d51c01e785910ee6c0e30a0f1b5` passed the unfiltered suite with 13,810 tests and 321 subtests in 4,711.63 seconds. 2 opt-in modules were skipped. The four focused register, restraint and junction modules passed 62 tests. The smoke profile passed 165 tests and eight subtests. In a fresh wheel installation, the three Coot models and their construction receipts reproduced byte for byte after moving the source packet. The freshly generated register also reproduced both signed three-cycle geometry reports after relocation. The earlier drawing-only reports remained byte-identical. The local evidence index and illustrated comparison are linked under [Resequence a moved crossover](#resequence-a-moved-crossover).

The numbered-junctions runtime at `be2fcf3ee01d3a42a8c7f785815bae018ef1de14` passed the unfiltered suite with 13,743 tests and 321 subtests in 4,547.91 seconds. Two opt-in modules were skipped. The smoke and workflow profiles passed 2,621 tests and 47 subtests. An independently installed wheel reproduced all eight full-arm/X rank reports after relocation. The real 18-pair packet also reopened after relocation with all 23 input and returned files intact. All four pose reports and all four projected PDBs reproduced byte for byte. See the 3T18 evidence index above for versions, commands and the retained restricted-environment run.

The physical repeat exporter at `b4bd6ae2a500498466979df70dcf7e2ab1724a4f` passed the unfiltered command below with 13,694 tests and 321 subtests. Two tests were skipped. The preceding Phaser single-solution reader at `e22fbb578dbc7edfbeeefe9a0563daf69a211383` passed 13,690 tests and 321 subtests with the same two skips. The PreMR, Phaser and release-guide panel passed 163 tests and 12 subtests in the source tree and from a relocated wheel. All 393 installed NASolve package files matched, six CLI help commands opened, and the smoke profile passed 165 tests and eight subtests. Three installed exports reproduced seven physical strands and 179 backbone links in each molecule. A deliberately disconnected placement retained its measured gaps. The installed command preserves earlier packets and produces a new directory for each export.

The design-repeat and paired-core branch at `853ac847bbdda7cd98d5959a53b21ae3a047bccd` passed the unfiltered command below with 13,679 tests and 321 subtests in 13 minutes 25 seconds. Two optional tests were skipped. The first full check caught placeholder text in the numeric core-range example in the machine-readable guide. The corrected example also passed the three guide checks. The focused PreMR, release and phosphate panels passed 177 tests, and the smoke profile passed 165 tests and eight subtests. The independently installed PreMR panel passed 128 tests, and all 391 NASolve package files matched both the wheel and its source. The installed native core search used Coot-derived fragments and Phaser 2.9.0 from Phenix 2.2.1-6174. The numbered run reopened after relocation and supported projection of all three written ranks. The tested wheel omitted local drawings, experimental data and models. The packet's new optional fields preserve earlier search packets.

The triangle-register runtime at `c34fe3b4835edc86a92d80cb2680048fa44c20d5` passed the same unfiltered command recorded below with 13,654 tests and 321 subtests in 12 minutes 50 seconds. Two optional native modules were skipped. The affected drawing, parts and handoff tests passed 33 checks. The smoke profile passed 165 tests and eight subtests. From the newly installed wheels, all 15 Birch drawing tests and the 176-test NAPrep suite passed. All 388 NASolve and 25 NAPrep package files matched their wheels. The installed comparison and native Coot control above cover an asymmetric drawing and the chemically distinct ends of a symmetric design.

At `a6e8970a59823c4e1b0e03f55075947cc1721d24`, the selected-rank handoff passed the unfiltered suite with 13,649 tests and 321 subtests in 12 minutes 38 seconds. Two opt-in native modules were skipped. The focused handoff and receiving tests passed 252 tests and 75 subtests; the smoke profile passed 165 and eight. Fifty-three handoff, flag and placement tests passed against the relocated wheel. All 388 NASolve package files matched the wheel. The measured three-orientation experiment used that installed wheel and Phenix 2.2.1-6174 with Phaser 2.9.0.

The installed pose reader reopened ten previously written placements. Four were from the calculated 14-bp duplex, five from the two 9ZYW searches, and one from a real three-duplex 8–9–9 search. Across the twelve body placements, each input heavy atom agreed with the measured rigid transformation to within 0.00084 Å. The rounded native transformations differed by up to 0.102 Å. The three-duplex control placed all 2,562 heavy atoms, with all 2,196 original work reflections present. Its six O3′–P crossings measured 40.1–46.6 Å in the written image. Its TFZ of 10.3 and LLG of 157 describe the placement search. The log reports eighteen solutions, writes one model/map pair, and prints individual summaries for nine more. The first pass incorrectly read an intermediate TFZ of 8.7 and LLG of 121. The saved native model and log supplied the final values without a new search. The PreMR, Phaser and guide tests passed 104 tests and 12 subtests. The smoke profile passed 165 tests and eight subtests. The published prediction and measured-neighbour comparisons used the original archived search bodies and returned files.

The original-flag runtime at `60764161dab5509990832b8216c9b82fbe374c33` passed the unfiltered suite with 13,619 tests and 321 subtests in 13 minutes 31 seconds. Two opt-in native modules were skipped. It used the command and released NARestraints 1.1.4 environment documented below.

For 9ZYW the installed selector read 1,201 measured amplitudes from the original 1,749-row STARANISO MTZ. It submitted 1,149, withheld 52 in the original test bin and counted 548 rows without a measured mean amplitude. All 1,201 measurements and flag assignments agreed with the processing CIF to its printed precision. Every submitted Miller index, amplitude and sigma exactly matched both earlier native searches, one with an AlphaFold model and one with a measured neighbour. The installed reader repeated this selection after moving both source and packet. This check uses saved Phaser runs. The matched 8–9–9 experiment also used a historical status mask and a setting change, which this direct flag selection does not reproduce.

The installed ranked-search reader was exercised using Phenix 2.2.1-6174 and Phaser 2.9.0. A synthetic 14-base-pair P1 duplex supplied 3,353 calculated work observations, with 155 test observations withheld. Phaser scored eight orientations and wrote four model/map pairs. Each pair retained all 3,353 input amplitudes and sigmas. The top orientation gave TFZ 19.9 and LLG 3,270. Its 28 labelled sugars recovered the known coordinates to 0.0035 Å RMSD after a translation alone. This is a known-answer software control on calculated diffraction. The first development pass had mistaken the four summary-only orientations for missing files. A fresh installed-wheel run recorded both types accurately and reopened after its original input and packet locations had moved.

In a separate readback of earlier native 9ZYW searches, both prediction ranks and all three measured-neighbour ranks carried their own coordinate transform, score, usable map coefficients and all 1,149 work observations. Their original input fingerprints were checked before the readback. No search or diffraction refinement was repeated on those crystals. For the ranked-search change, the focused PreMR/Phaser/release-guide command below passed 67 tests and 12 subtests. The smoke profile passed 165 tests and eight subtests.

The measured-scaffold change passed 53 focused tests and 12 subtests using the PreMR/Phaser command below, and 165 tests and eight subtests in the smoke profile. An independently installed wheel with Gemmi 0.7.5 repeated the 166-nucleotide construction in Coot 1.3.3, retained the original physical strand paths and verified two identical search packets after moving the original files. Each packet keeps one compressed source mmCIF. Raw Coot intermediates stay in the construction folder.

The drawing-register change passed 43 focused tests and 12 subtests with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -q -p no:cacheprovider tests/test_pre_mr*.py tests/test_phaser.py tests/test_release_guide.py`. The smoke profile passed 165 tests and eight subtests. An installed NAPrep 0.3.0 and an installed Birch wheel read the laboratory drawing and ran Coot 1.3.3 on all three duplexes. After the original input directory moved, the installed reader verified the complete search and prepared a new one-body search from the relocated library. The three PDBs, work amplitudes and Phaser control file matched the previous native search inputs byte for byte. The related 8–8–9 drawing with the 8–9–9 strand file was refused at the first mismatched strand.

The December 2026 controls used the tagged NAPrep 0.2.1 wheel, Coot 1.3.3, Phenix 2.2.1-6174 (Phaser 2.9.0) and Gemmi 0.7.5. These were complete molecular-replacement searches. NAPrep prepared both request formats and imported an existing AlphaFold Server return. A second search used a complete PDB previously constructed from a measured neighbour. Both searched the same work amplitudes with byte-identical target sequences and Phaser parameters. On retrospective comparison, a lower-ranked pose from each search matched the labelled sugars in the known crystal. In a different crystal a three-duplex placement scored strongly and failed all six designed backbone joins in the joint image search. Keep alternative placements available for inspection before choosing a register. Diffraction refinement remains a separate test.

The experimental commands add versioned drawing, layout, parts, measured-scaffold and search records. Earlier search packets and ordinary AutoMR checkpoints remain readable. Source code, tests and general operating instructions are in Git. The lab's drawings, fold archive, diffraction files and generated placements stay with the local dataset.

On runtime revision `15defebd6f6f319331463973b01c4fd14aac759c`, the following focused checks exercised the public commands and the existing Phaser parameter writer.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m pytest -q -p no:cacheprovider tests/test_pre_mr*.py tests/test_phaser.py tests/test_release_guide.py
python scripts/run_tests.py smoke
```

The first command passed 31 tests and 12 subtests. The smoke profile passed 165 tests and eight subtests. Separate wheel installation passed the 11 PreMR tests and `pip check`. The installed reader verified one-body, three-body and returned-prediction packets after moving the source folders and all three packets off their original paths. All three duplex PDBs, the work MTZ and the search parameters in the relocated three-body packet matched the files supplied to native Phaser byte for byte.

The full suite also exposed an existing environment difference. With the older installed NARestraints 1.1.3, the unfiltered branch run returned 13,534 passes, 321 passing subtests, two skips, 17 failures and 11 fixture errors. Those same 28 sugar-chemistry and pyrimidine checks reproduced on clean main `bbe2cc60`. With the released NARestraints 1.1.4 wheel, all 28 passed on the Birch branch. The previous unfiltered result on the Cedar runtime integrated into main was recorded at `199f49d8cf971c309cc0fd2051a3da418ff65ec4`.

**Unfiltered run with NARestraints 1.1.4.** The branch runtime passed all 13,562 collected tests that ran and 321 subtests. Two opt-in native modules were skipped. The command was `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src PYTEST_ADDOPTS= OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m pytest -q -n 8 --dist=loadfile -p no:cacheprovider` in an isolated environment with Gemmi 0.7.5 and pytest-xdist 3.8.0. The scientific controls above separately ran real Coot and Phaser.
