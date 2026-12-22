# NASolve

NASolve takes nucleic-acid diffraction data through molecular replacement,
model preparation and checkpointed Phenix refinement. Each numbered run
keeps the search model, observations, Free-R assignments and refinement
history together.

[Install NASolve](#install) · [Check your tools](#check-the-runtime) · [Find a command](docs/README.md#find-a-command-offline)

<p align="center">
  <a href="docs/paired-motion.md#read-a-saved-map">
    <img src="docs/figures/helix-density.png" width="740" alt="Inspect the phosphate at E:18 in a DNA crystal. Blue shows the main map at 1σ. Green and red show differences at ±4σ. The viewer controls adjust density fade, atom brightness and the reach of the map and symmetry copies.">
  </a>
</p>

**First time here?** Follow [DOHU from diffraction to a density check](docs/dohu-walkthrough.md).
Place the model, refine it and inspect a modified base pair in 3D.
The R factors improved while a sugar angle moved away from its target.

**Training on 899-9N?** Run `nasolve guide 899`. The
[guided register and automatic comparison](docs/899-training.md) both go
from the shipped drawing to fitted models using working observations only.
The G1 choice and the duplex bend were learned on this crystal. Inspect
the stereochemistry even at low Rwork.

**Already have an unplaced model?** [Start a full-auto campaign](docs/campaign-full-auto.md#start-from-a-model-in-one-command).
For a continuing ordinary run use `nasolve refine status` before
`nasolve refine continue`. See [short commands](docs/bench-commands.md)
for the active checkpoint, explicit paths and sticky-end checks.

**Working from a drawing?** [Trace two 899 triangles from one drawing](examples/899/README.md).
Follow the six crossings on 9N and 8N. [Try nine junction placements](docs/duplex-register.md)
with `nasolve guide --route trace`. [Check for a screw or a return to the same
copy](docs/duplex-register.md#does-the-path-close) with `--topology explore`
before choosing any connections. Add `--score-work` to the ordinary cut command to
compare predicted sugar spans and working reflections. Open `index.html` to
rotate the cuts and `figure.svg` to edit the three-panel comparison.
[Replay the ordering](docs/duplex-register.md#which-trial-should-i-repair-first)
with `nasolve premr shortlist`. To limit diffraction calculations, add
[`--reach-first 3`](docs/duplex-register.md#limit-diffraction-calculations)
to the scored trace. Compare the proposed models in the viewer. Each
cut needs repair before refinement.

## Start with what you have

| Starting material | Next step |
| --- | --- |
| A dataset and a standard frame or your own PDB | [Run one dataset](#run-automr-through-autorefine) or [pause a campaign after Phaser](docs/campaign-full-auto.md#review-one-dataset). |
| A NAPrep drawing, ordered strands and flagged amplitudes | [Build search models and inspect placements](docs/drawing-to-coot.md). |
| A reviewed Birch collection | [Check a donor and withhold whole families](docs/birch-source-audit.md) or [restrict a new drawing campaign](docs/birch-source-audit.md#restrict-a-new-drawing-campaign). |
| A strand that continues across symmetry | [Fit the registered phosphate with its angles and torsions](docs/cif-doctor.md#fit-a-verified-cut) using `nasolve guide junctions`. If the angles stay strained, [compare two five-cycle fits](docs/cif-doctor.md#regularize-junction-angles). A physical nick stays open. |
| A placed DNA triangle | [Check strand order, cuts and sticky ends](docs/register-doctor.md). [Try a different assignment](docs/fixed-track-ledger.md#rotate-a-saved-assignment) on the same sugar sites. Confirm the intended contacts in the same crystal image. |
| A saved refinement | [Compare two models in 3D](#compare-a-refinement-with-its-parent-offline), [inspect in Coot](#inspect-the-prepared-model-in-coot) or [check the written bonds](docs/register-doctor.md#check-what-refinement-actually-bonded). |
| Final coordinate and reflection CIFs | [Check an unchanged four-cycle DNA rank locally](docs/centre-recut-diffraction.md#review-the-local-files) or [review a general file pair](docs/pdb-deposition.md). |

Each [Phaser search](docs/campaign-execution.md#phaser-time-limits) warns
after 1 and 10 minutes and stops after 20 minutes at most. A timeout
means the search is incomplete.

After installation, `nasolve guide` lists examples without running them.
Try `nasolve guide --route dohu` or save a searchable copy with
`nasolve guide --html commands.html`. Choose a new filename.

[![DOHU example. Rfree fell from 0.2723 to 0.2068 while the B4 sugar angle narrowed from 107.56° to 84.54° in the geometry tables.](docs/figures/dohu-checkpoint.svg)](docs/dohu-walkthrough.md#compare-the-same-sites)

<details>
<summary>More workflows for model building, chemistry and crystal contacts</summary>

| What do you want to do? | Start here |
| --- | --- |
| Check arm lengths, junction positions, centre openings and measured bends before borrowing a structure | [Compare a donor and recipient](docs/pre-mr-models.md#compare-a-donor-and-recipient) |
| Prepare a single representative arm from a saved campaign and keep its working data | [Choose the contents of the asymmetric unit](docs/pre-mr-models.md#prepare-one-repeat-from-a-saved-search) |
| Carry a measured duplex bend onto the ordered drawing arm for molecular replacement | [Choose an intact span and test a matched control](docs/pre-mr-models.md#borrow-a-bend-from-a-measured-segment) |
| Inspect two repeat searches side by side, including the placement scores, junctions and packing | [Compare every written rank](docs/pre-mr-models.md#compare-two-repeat-searches) |
| Check an edited triangle against its placement and estimate how far an atom must move | [Review a placed repeat](docs/pre-mr-models.md#review-a-placed-repeat-after-editing) · [Screen starting gaps](docs/pre-mr-models.md#which-gaps-are-worth-trying) · [Test a repair radius](docs/pre-mr-models.md#could-a-local-repair-reach-with-the-bases-held) |
| Choose the next command from the model or report in hand | [Drawing, register and end tools](docs/drawing-to-coot.md#find-the-next-command) |
| Follow a red phosphate or review a quiet map using two public structures | [7U3O and 9ZYW from download through register inspection](docs/p1-register-walkthrough.md) |
| Construct a whole canonical DNA triangle from ordered strands | [Drawing, Coot parts and whole-model geometry](docs/pre-mr-models.md#build-one-unplaced-triangle-from-its-ordered-strands) |
| Prepare a modified nucleotide or restrain a whole duplex | [Checked chemistry and demonstrated support](docs/cif-doctor.md#current-capability-boundary) · [Whole-model recipe](docs/full-model-restraints.md) |
| Place or inspect an internal phosphorothioate | [Prepare the mutation and its strand links](docs/cif-doctor.md#prepare-an-internal-phosphorothioate) · [Measure a deposited site](docs/cif-doctor.md#measure-a-declared-phosphorothioate-link) · [Check the forces Phenix used](docs/cif-doctor.md#check-which-link-restraints-phenix-used) |
| Inspect complementary sticky ends or refine a declared bond across symmetry | [Worked example](#inspect-a-sticky-end-or-a-phosphate-across-symmetry) · [Two real phosphate connections](docs/backbone-chemistry.md#two-crossovers-in-the-pdupdu-test-scaffold) |

Ordinary PostMR uses Coot, NARestraints and ReadySet. Add
`--checked-preparation` to check dictionaries and retain a model and
restraint bundle for review. Check [which chemistry has been tested](docs/cif-doctor.md#current-capability-boundary)
before using a catalogue entry in refinement.

[All guides](docs/README.md) · [Campaigns](#plan-and-run-a-dataset-campaign) · [TopoStitch previews](#experimental-topostitch-inspection-and-previews) · [CLI examples in JSON](docs/current-behavior.json)

</details>

## Quick start

### Install

```bash
git clone https://github.com/vecchioni-lab/NASolve.git
cd NASolve
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e ".[topology-fit]"
. .venv/bin/activate
nasolve guide --help
```

**Upgrading from 0.2.0?** The version number alone cannot identify these
features. Install from the current `main` checkout in a fresh environment
and check `nasolve guide --route full-auto`. Keep the previous environment
for reproducing older runs. Regenerate saved HTML pages under new
filenames to use the latest controls. The `topology-fit` extra supplies
Gemmi and SciPy for comparing and reviewing repeats.

Use `command -v nasolve`, `nasolve guide 899` and `nasolve check --offline`
to identify the active installation. With several Phenix builds, try
`nasolve --phenix-root /path/to/phenix-installation check --offline`.
Choose the installation directory, not its `bin` directory. A path passed
before `premr run` or `premr whole --regularize` is now honored. An override
on the action itself takes precedence. Discovery can remember an initial
automatic choice. One-run overrides and existing settings are left alone.
An unwritable first cache produces a warning. A bad path, an unreadable
configuration or a failed explicit configuration still requires attention.

A reported version confirms discovery. Individual stages can require a
narrower set of builds. The 899 exercise was checked with Phenix 2.2.1-6174.
For the direct plane calculation the verified binary pair uses faster
indexed reads automatically. Check the native log for `NASolve plane reads`.
Other binaries follow the original path. For a direct comparison set
`NASOLVE_PLANE_READS=original` on that invocation only. No scientific
failure is retried with different restraints or a reduced dataset.

The checkout launcher runs `nasolve`. To use the separate commands in
the guides, including `nasolve-register-preview` and `nasolve-nick-register`,
activate this environment with `. .venv/bin/activate` in each new shell
or call them from `.venv/bin/` directly. The
[public register exercise](docs/p1-register-walkthrough.md#get-the-public-inputs)
creates its own environment and installs the topology extra.

### Inspect a sticky end or a phosphate across symmetry

The installation above includes the crystal-image tools. For an older
checked run, keep its recorded NARestraints version and workbook.
[Reopen an older preparation](docs/cif-doctor.md#reopening-older-checked-preparations).

From the checkout, the following example measures the distance from B:1 P to the nearest crystal copy
of B:7 O3′ in the supplied 5W6W model.

```bash
.venv/bin/nasolve cif-doctor phosphate-image MR_frames/5W6W/C_G.pdb --phosphate B:1 --o3 B:7 --nearest-image --json
```

The nearest distance is 2.795 Å in this starting frame. The construct design
establishes which ends continue through symmetry. For a refinement that carries
those bonds, angles and torsions into the next round, follow the
[registered-phosphate example](docs/cif-doctor.md#carrying-crystal-phosphates-through-a-numbered-refinement).

To inspect a sticky end, supply the exact PDB and a manifest describing the
overhangs. From the same environment, run

```bash
.venv/bin/nasolve-topostitch-inspect model.pdb ends.json --radius 20 --periodic --contacts --pairings
```

The radius is in ångströms. The schema-1 coordinate manifest records the
model's SHA-256 and each end's 5′ or 3′ polarity, overhang residues and two
paired steps that orient the helix. The report lists candidate crystal
copies, canonical base contacts and possible pairings. The command only
reads its inputs. The [two-end example](tests/test_topostitch_inspect.py)
shows a complete manifest built from synthetic coordinates.

### Check the runtime

```bash
./nasolve guide
./nasolve check --offline
```

The second command checks external tools and can save their paths.
Read the Coot line before building new duplexes. Missing Coot can leave
this check successful. Developers can run the focused profiles below.

The tracked `./nasolve` launcher resolves the checkout even when invoked
through a symbolic link, uses `.venv/bin/python`, and prepends this checkout's
`src` directory only for its child process. It therefore works in a fresh
terminal without activation and does not depend on editable-install metadata.
Set `NASOLVE_PYTHON` to an explicit interpreter path only when intentionally
using a different environment. To use the shorter `nasolve` spelling from any
directory, symlink `./nasolve` into a directory that is already on `PATH`; the
link must be recreated if the checkout moves.

For example, if `$HOME/.local/bin` is already on `PATH`:

```bash
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/nasolve" "$HOME/.local/bin/nasolve"
```

`ln -s` refuses to replace an existing command. Run `./nasolve` and examples
with repository-relative paths from the checkout root. Run `nasolve` and
the standalone commands in the activated environment.

The tracked launcher is for POSIX shells (macOS and Linux). On Windows, use the
generated virtual-environment entry point after installation:

```powershell
.\.venv\Scripts\nasolve.exe check
```

If an editable-install import needs to be bypassed on Windows, run from the
checkout with its `src` directory scoped to that PowerShell session:

```powershell
$env:PYTHONPATH = (Join-Path $PWD "src")
.\.venv\Scripts\python.exe -m nasolve check
```

`./nasolve check` reports the installed NARestraints version and compares it with the latest published GitHub release. Use `./nasolve check --offline` for a local-only check. Fresh installations use the latest stable source archive. Existing environments update only when the operator runs the printed pip command. The check also discovers and validates Phenix and Coot. If an
external tool is not found automatically, see [Configure external
tools](#configure-external-tools).

### Reuse a drawing and target order

Inside a saved [Doctor assessment](docs/register-doctor.md) with a construction,
or in a [construction folder](docs/fixed-track-ledger.md#rotate-a-saved-assignment),
try one alternative at a time.

```bash
nasolve-register-construct --current --rotate 120
nasolve-register-construct --current --rotate 240
```

Both start from the original model and apply the saved target order and cut.
The assignments change on fixed sugar sites. Each writes a new sibling folder
for inspection. A short O3′–P distance alone cannot confirm the attachments.

### Remember an active dataset or run

NASolve can remember a machine-local working target, so collaborators do not
need to change into a dataset directory or repeatedly paste a long run path:

```bash
./nasolve workspace use /absolute/path/to/dataset/AutoMR/run_004
./nasolve workspace status

./nasolve autorefine
./nasolve checkpoints list
./nasolve checkpoints use refine-001
./nasolve show
```

Explicit dataset/run arguments continue to work and always take precedence.
Creating a new AutoMR run makes that run active; one-off explicit paths passed
to later stage commands do not silently replace the active selection.
The workspace pointer is a small value in NASolve's user configuration; it
does not copy the dataset, start a background process, or consume persistent
RAM. Use `nasolve workspace clear` to remove it.

Workspace selection does not replace installation. The tracked launcher makes
activation optional for source-checkout use. See [Collaboration, workspaces, and portable
results](docs/collaboration.md) for artifact and Git guidance.

### Run AutoMR through AutoRefine

For a standard W/5W6W-frame dataset:

```bash
DATASET=/absolute/path/to/dataset
./nasolve automr "$DATASET" -W --pair F:D --execute
```

NASolve prints the new numbered run directory. Use that exact path for PostMR:

```bash
RUN=/absolute/path/to/dataset/AutoMR/run_001
./nasolve postmr "$RUN"
```

For the explicit checked dictionary/ReadySet route, use
`./nasolve postmr "$RUN" --checked-preparation` instead. It constructs once and
saves the checked model and matching restraints as a review checkpoint, including
a verified fallback after an optional improvement fails. This does not establish
successful refinement. Preserve interrupted work and use the saved attempt's
[continuation/publication commands](docs/cif-doctor.md#ordinary-postmr-with-checked-preparation-c224);
do not rerun construction over a partial PostMR directory.

For internal locked sugars on the mutation card, give each site with
`--locked-sugar-site CHAIN:NUMBER` in construction order. A card can also
carry one C-linked sugar through local fitting with
`--dictionary-input-policy source-preserving-v2`. The chemistry guide shows
how to select a reviewed component dictionary when the installed one marks
the wrong phosphate oxygen for removal. [Mixed-sugar preparation](docs/cif-doctor.md#source-preserving-dictionary-input-in-ordinary-commands-c276).

If PostMR reports an anomalous heavy-atom candidate, run the conditional
MR-SAD layer:

```bash
./nasolve autosol "$RUN"
```

AutoSol is not run for ordinary structures without a nucleotide-bound iodine,
bromine, or selenium atom.

Run the first five-cycle refinement and inspect its checkpoint history:

```bash
./nasolve autorefine "$RUN"
./nasolve checkpoints list "$RUN"
```

Checkpoint listing is read-only. Before the registry has been initialized, it
shows the validated PostMR root without creating files. AutoRefine prints an
exact `show RUN --checkpoint ID` command when the same view resolver used by
`show` can resolve that checkpoint's model and maps, so you can inspect an
unselected result without changing the current checkpoint. If resolution fails,
it reports the reason and directs you to the log and report instead.

If a structurally sound result remains under review—for example, because a
small test set gives `Rwork >= Rfree`—run the bounded triage layer:

```bash
./nasolve refine-doctor "$RUN"
```

For a red and green spiral along a DNA backbone, start with
`nasolve refine-doctor RUN --helix-check NEW_VIEW`. Rotate the
[whole model, local contours and phosphate trace](docs/paired-motion.md), then check
both rails before deciding whether to request a same-register trial.

The ordinary Refine Doctor triage never regenerates Free-R flags. Its engine preserves the current
checkpoint; the interactive CLI changes it only when you explicitly select one.
It requires an available, valid Free-R audit, tries eligible sibling branches
in declared order, and stops at the first numerical pass or a technical error.
The ordinary mean-data path includes grouped-B, eligible individual-ADP,
coordinate-only and B-only recipes. Anomalous data use explicit calculated
scattering values and an optional f''-only trial; the recorded AutoSol
wavelength is required. Existing anomalous benchmarks remain in the report.
The default limit is five trials of three macrocycles each; `--max-trials` and
`--cycles` each accept 1-10.

An unresolved inversion remains `REFINE_DOCTOR_REVIEW` (exit 2). Doctor prints
the lowest-Rfree usable candidate for inspection without declaring statistical
superiority or offering to select an unpassed candidate. A numerical pass may
be selected through the interactive `[y/N/i]` prompt. Type `i` and press Enter
to open the recommended model and maps in Coot. The terminal asks again while
Coot remains open: return to enter `y` to select or `n` (or just Enter) to finish
with the current checkpoint unchanged. An inspection-launch error also returns
to the prompt. Every report records attempted/skipped recipes and stopping
reasons. The durable Doctor contract is described in
[the architecture](docs/architecture.md), with campaign-level follow-up in
[the campaign design](docs/campaigns.md). A candidate can be opened without
changing the current pointer:

```bash
./nasolve show "$RUN" --checkpoint refine-005
```

A numerically successful result becomes current. Repeating `autorefine` then
starts from that improved model, while `--from` creates a deliberate branch:

```bash
./nasolve autorefine "$RUN"
./nasolve autorefine "$RUN" --from refine-001
```

Bookmark, select, or import a manually corrected model with:

```bash
./nasolve checkpoints add "$RUN" --name "clean first refine"
./nasolve checkpoints use "$RUN" refine-001
./nasolve checkpoints add "$RUN" \
  --model /absolute/path/to/manually_fixed.pdb \
  --name "fixed ligand"
```

For a nonstandard dataset containing one search-model PDB, omit the frame and
pair options:

```bash
./nasolve automr "$DATASET" --execute
```

Useful opt-in variants are:

```bash
# Mirror the selected D/L nucleic-acid search model before Phaser.
./nasolve automr "$DATASET" --mirror --execute

# Restrain only guessed base pairs containing a modified nucleotide.
./nasolve postmr "$RUN" --modified-pairs-only
```

### Review an externally prepared DNA model

The [prepared-source review commands](docs/prepared-source-review.md) freeze an
already placed canonical DNA model, its original reflection assignments and its
reviewed restraints. Run an explicit zero-cycle Phenix preflight or select an
admitted preflight for one fixed-weight XYZ refinement with a written REVIEW
child. The reader checks fixed occupancies and displacement tensors, including
Phenix rounding of the printed equivalent B. Reopen either numbered result
after relocation. Open the source in Coot
from `inputs/model.pdb`. For a written child, resolve the reported
`child.model.relative_path` inside its numbered `refinement_NNN/` directory.
[Inspect the declared pairs and their crystal images](docs/prepared-source-review.md#inspect-the-written-pairs)
with `nasolve-prepared-review inspect PREPARED --refinement 1 --pair-geometry`.
The checkpoint commands below apply to ordinary PostMR and AutoRefine runs.

### Compare a refinement with its parent offline

Take the run directory from AutoMR and the child ID from
`nasolve checkpoints list "$RUN"`. For the DOHU example use

```sh
nasolve show "$RUN" --checkpoint refine-001 --site A:12 B:4 --density-html pair.html
```

Choose a new private file outside the run. Switch models without moving
the camera or recalculating the map. **Lowest atom Δρ** follows the
smallest signed sample at a displayed refined atom, even if the red
contour is empty. Use **Measure** to pick a distance or an angle in
both models. Choose a row in **Final GEO** to see its atoms and the
restraint used for the child. **Centre picks** frames both states
together. The page needs `phenix.python` to generate and WebGL
to view. It leaves the checkpoint selection unchanged.
[See the example, required files and limits](docs/dohu-walkthrough.md#compare-the-same-sites).

### Inspect the prepared model in Coot

Open the selected current checkpoint in the active workspace, an explicit run,
or the highest numbered run in a dataset:

```bash
./nasolve show
./nasolve show "$RUN"
./nasolve show last "$DATASET"
./nasolve show "$RUN" --stage autosol
./nasolve show "$RUN" --checkpoint refine-005
```

The current checkpoint wins over newer unselected refinement attempts. Without
a checkpoint registry, NASolve chooses an accepted AutoSol view with a usable
density map, completed PostMR, or Phaser. Explicit `--stage` and `--checkpoint`
options leave the selection unchanged. The console identifies the run, model,
checkpoint, and map source.

For an X-ray map, the Coot window shows the unit cell and symmetry mates.
The map and symmetry radii are 70% of the narrowest distance between
opposite cell faces, capped at 60 Å. This accounts for skew cells and
reduces the number of copies drawn for a small crystal cell. Coot keeps
its normal blue main map, difference colours, contour levels and scroll
target. The startup script requests fog and Fancy lighting in this session.
The log line `NASOLVE_CRYSTAL_VIEW` lists any unavailable display options.
Headless sessions skip graphics. Missing cell information leaves the view
alone. No model, map coefficients or stored user preferences are changed.

For the explicit CIF Doctor preparation route, inspect one completed attempt with
`./nasolve show "$RUN" --preparation-attempt 1`. This can open an independently
checked retained model after an optional ReadySet failure. It uses that attempt's
matching dictionaries and the original MR map, labelled as not recalculated for
this model. It does not select a refinement checkpoint. The recorded MR map must
be available; otherwise use `cif-doctor prepared-result "$RUN" --attempt 1` to
read the checked result and its report. Do not combine this option with `--stage`
or `--checkpoint`.

To use the checked preparation in normal inspection and trial refinement, run
`./nasolve cif-doctor publish-preparation "$RUN" --attempt 1`. This saves the exact
model and matching restraints as the initial `postmr` **REVIEW** checkpoint. It
can retain a checked fallback; it does not claim refinement success. Repeat the
same command to finish an interrupted save. It cannot replace an existing
preparation/checkpoint choice. [Scope and recovery details](docs/cif-doctor.md#save-a-checked-preparation-for-normal-use-c223).

After `./nasolve campaign run ROOT --dataset DATASET` reaches a viewable stage,
that **single-dataset** run becomes the machine-local active workspace view.
A following `./nasolve show` therefore opens its current checkpoint without
recalling any path. `workspace use DATASET` alone also permits bare
`./nasolve show` (newest numbered readable run in that dataset). For batch
campaigns, failed/unviewable stages, or `--no-activate`, the prior active
workspace is preserved. This convenience does not select/approve a new
scientific checkpoint or change Coot windows already open.

AutoMR shows the Phaser model and map. PostMR shows the ReadySet model and its
ligand dictionaries, using accepted AutoSol density when available and the
Phaser map otherwise. AutoSol shows the prepared ReadySet model with its
dictionaries, the density-modified map, and a separate heavy-atom overlay.
AutoRefine shows the selected model, its map coefficients, and frozen
dictionaries. An imported manual checkpoint can inherit an ancestor's map only
when its observation data match; the output labels this map as not recalculated
for the manual model. Missing or corrupt declared maps produce an error.

If the selected MTZ contains `ANOM` and `PHANOM`, `show` also opens a named
**Anomalous difference** map at **3 sigma**. If Phenix wrote separate map and
refinement MTZ files, it also checks the refinement MTZ recorded for that same
checkpoint. Availability depends on the columns, so fixed-scattering and
refined-anomalous results both work; a mean-only result without this pair opens
its usual maps. At Refine Doctor’s selection prompt, `i` opens the
recommended checkpoint with the same options as its printed `nasolve show`
command. Return to the prompt to select it with `y` or keep the current
checkpoint with `n`. A failed launch also returns you to the prompt.
The usual maps and their refinement/scroll controls are preserved. Coot's log
records whether the extra map was loaded, already open, absent, or failed.

Coot histories and backups stay under `RUN/CootGUI/STAGE/`, with a separate
checkpoint subdirectory when one is selected.

A manual PostMR launch using the MR map is:

```bash
RUN=/absolute/path/to/dataset/AutoMR/run_001
mkdir -p "$RUN/PostMR/CootGUI"
(cd "$RUN/PostMR/CootGUI" && coot \
  --pdb "$RUN/PostMR/Model/readyset_model.pdb" \
  --dictionary "$RUN/PostMR/Restraints/curated_ligands.cif" \
  --auto "$RUN/Phaser/mr_solution.mtz")
```

Omit `--dictionary .../curated_ligands.cif` when the run contains no curated
components. The commands above are the complete normal workflow; the remaining
sections document inputs, decisions, safeguards, and outputs.

## What AutoMR does

For each dataset, AutoMR:

1. locates the reflection MTZ, `Data_1*.cif`, and `summary.html` files;
2. chooses a standard 5W6W/3GBI search model or validates a user-supplied PDB;
3. optionally mirrors the selected model through NARestraints, then checks the
   exact model that Phaser will use, including modified nucleotides written as
   `HETATM`;
4. checks H3/R3 symmetry for standard-frame runs;
5. freezes the effective inputs in a new, numbered run directory, including a
   checksummed standard-frame sequence snapshot when available;
6. optionally runs Phenix Phaser with one explicit ensemble and preserved
   heteroatoms; and
7. reports the best TFZ and retains both the raw and selected MR outputs.

NASolve does not edit the original dataset or search model.

## Optional paired-phosphate measurements

For an explicitly assigned region, the offline
[paired-phosphate reader](docs/topostitch-preview.md#measure-declared-paired-phosphates-w191)
reports P–P separation and missing atoms from a byte-pinned model. It preserves
modified component identities and never infers pairing or changes coordinates.
This measurement is separate from helix-axis radius and twist.

## Backbone and terminal-phosphate chemistry

The standard 5W6W scaffold has an incoming crystal-symmetry bond from B:7 O3′ to B:1 P.
B:1 keeps P/OP1/OP2 without OP3. D:1 is the separately declared terminal phosphate.
See the [5W6W central-strand convention](docs/backbone-chemistry.md#the-central-strand-in-the-5w6w-scaffold) for the operator and how to carry it into a resliced or renumbered model.

NASolve treats ordinary DNA/RNA-like backbones as standard phosphodiesters. A requested 5'-terminal phosphate is a complete P/OP1/OP2/OP3 group; PostMR preserves a complete group, completes a missing OP3 when P/OP1/OP2 are present, or seeds the whole group from O5'-C5' when the phosphate is absent. New input files may use `five_prime_phosphate_sites`; the historical `allow_op3_sites` name remains readable for old frozen runs.

Unsupported backbone chemistry is never guessed. Mark a site explicitly in `nasolve.txt` and opt into the experimental passthrough only when you intend to inspect the result yourself:

```ini
[automr]
allow_unreviewed_backbone = true

[backbones]
A:12 = experimental_passthrough
```

Passthrough suppresses only NASolve's standard phosphate-linkage rules at the listed site. It does not disable pairing/stacking elsewhere and does not invent custom bonds. The run stays visibly unreviewed. After a successful interactive AutoRefine, NASolve immediately offers to show the flagged result in Coot and then separately asks whether the chemistry was reviewed. You can defer that inspection and later run `./nasolve backbone-review RUN`. Confirmation records a portable reference plus the inspected model hash but never erases passthrough provenance.

Reviewed arbitrary GNA/PNA/TNA linkage recipes and 3'-terminal phosphate construction are intentionally deferred until we have real validated examples. If you need one, contact the developers with the intended atom connections and deletions so it can become a reviewed recipe rather than a guess. See [Backbone chemistry](docs/backbone-chemistry.md), the [machine-readable schema](docs/backbone-chemistry.schema.json), and the [human recipe example](docs/backbone-recipe-example.txt).

## Requirements

- Python 3.10 or newer
- Git
- A working Phenix installation containing `phenix.phaser`,
  `phenix.mtz.dump`, `phenix.ready_set`, and `phenix.refine`; the conditional
  heavy-atom branch additionally requires `phenix.autosol`
- Coot with embedded Python when a supported base construction is needed
- [NARestraints](https://github.com/vecchioni-lab/NARestraints), installed
  automatically as a NASolve dependency

Phenix is an external dependency and is not distributed with NASolve.

## Installation

Follow [Install](#install) for the Python environment. If you
prefer Conda, run these commands at the checkout root.

```bash
conda create -p .venv python=3.12
conda activate ./.venv
python -m pip install -e ".[topology-fit]"
nasolve guide --help
```

For development and testing, install the test dependencies and run a focused profile:

```bash
.venv/bin/python -m pip install -e ".[test,topology-fit]"
.venv/bin/python scripts/run_tests.py smoke
.venv/bin/python scripts/run_tests.py chemistry workflow
```

Use `scripts/run_tests.py full` for the final main-integration candidate,
normally batched about weekly; use focused checks during development. See
[testing cadence and profiles](docs/collaboration.md#testing-cadence-and-development-profiles)
for scope, custom focused tests and when a broader run is required.

Use `./nasolve` for source-checkout commands. Unlike the generated editable
entry point, the tracked launcher does not require virtual-environment
activation or a working `.pth` file. An optional symbolic link to `./nasolve`
may provide the shorter `nasolve` spelling from other directories on macOS and
Linux. Windows users should use `.\.venv\Scripts\nasolve.exe` or the documented
PowerShell `PYTHONPATH` fallback.

## Configure external tools

Begin with:

```bash
./nasolve check
```

NASolve checks the current `PATH`, any saved configuration, and standard
installation locations. On macOS it searches locations such as
`/Applications/phenix-*`; equivalent standard locations are checked on Linux
and Windows. A discovered installation is validated and remembered for later
runs.

If automatic discovery fails, configure Phenix once using its installation
directory, `phenix_env.sh`, or one of its executables:

```bash
./nasolve configure phenix /path/to/phenix/phenix_env.sh
```

The saved path is revalidated at startup, so moving or replacing Phenix does
not silently leave NASolve using a stale installation.

For a one-run override, place the global option before the subcommand:

```bash
./nasolve --phenix-root /path/to/phenix automr DATASET --execute
```

The environment variable `NASOLVE_PHENIX_ROOT` provides another override.

Coot is discovered independently from the current `PATH`, saved
configuration, and standard platform locations. Configure it explicitly when
needed with:

```bash
./nasolve configure coot /path/to/coot
```

Private neighbour discovery is enabled by default. To pause it for every
campaign under your NASolve configuration, run `nasolve configure private-donors off`.
If you opted out in an older build, issue `off` once in this build to
preserve the choice across older configuration saves. Use
`nasolve configure private-donors status` to inspect it. Older programs
cannot read the new pause marker. [Campaign guide](docs/drawing-to-coot.md#revisit-a-held-crystal-when-a-neighbour-becomes-available)

## Repository layout

When NASolve is used from a source checkout, the repository is organized as:

```text
NASolve/
├── nasolve            source-checkout launcher
├── MR_frames/
│   ├── 5W6W/          approved W-frame search models
│   └── 3GBI/          approved 3GBI-frame search models
├── examples/          optional test datasets
├── src/nasolve/       application source
├── tests/             automated tests
├── docs/              design and architecture notes
├── pyproject.toml     package and dependency definition
└── README.md
```

User datasets may live anywhere. They do not need to be copied into
`examples/` or into the repository.

An approved standard-frame directory may supply `seq_base.txt`; AutoMR freezes
that sequence source into the run when present. A nonstandard run can instead
use complete sequences recorded in its frozen plan. AutoSol uses the selected
sequence only as phasing input, never for model building, because NASolve
disables every AutoBuild path.

## Choosing a run type

| | Standard frame | Nonstandard model |
| --- | --- | --- |
| Search model | Catalogue by default; explicit dataset/frame-catalogue override allowed | Supplied in the dataset |
| Required request | Frame plus ordered pair | One PDB, found or named |
| Space-group rule | H3/R3; P1 only through the explicit shunt | No standard-frame symmetry gate |
| Standard-site change | Exact catalogue pair, fallback mutation, or conservative target application for a forced model | Use explicit mutation sites |
| Complete sequence | Optional explicit reference/thread/dataset target | Chain-labelled sequence file or inline chains |
| Optional mirror | `--mirror` on the selected/forced standard model | `--mirror` on the selected dataset model |
| Typical command | `nasolve automr DATASET -W --pair E:G --execute` | `nasolve automr DATASET --execute` |

Both routes use the same dataset discovery, model assessment, frozen run
records, Phaser execution, heteroatom preservation, and TFZ gates.

## Dataset layout

AutoMR works on one dataset directory at a time. A typical standard-frame
dataset is:

```text
my_dataset/
├── Data_1_autoPROC_STARANISO_all.cif
├── staraniso_alldata-unique.mtz
└── summary.html
```

The filenames do not have to match this example exactly:

- NASolve prefers the single top-level MTZ whose punctuation-insensitive name
  contains both `staraniso` and `alldata`. If none has that name, the only
  top-level MTZ is accepted.
- The metadata file must be the single top-level `Data_1*.cif`, matched without
  regard to case or punctuation.
- The autoPROC summary must be the single top-level `summary.html`.

Ambiguous or missing inputs stop the run instead of choosing a file silently.

For a nonstandard run, add a good MR model in PDB format:

```text
my_dataset/
├── Data_1_autoPROC_STARANISO_all.cif
├── staraniso_alldata-unique.mtz
├── summary.html
└── search_model.pdb
```

If there is exactly one top-level PDB, NASolve finds it automatically. If the
directory contains more than one PDB, select the intended model in
`nasolve.txt`.

## Quick start: standard frames

Standard mode uses the approved search-model catalogues in `MR_frames/5W6W`
and `MR_frames/3GBI`. `W` is the short name for the 5W6W frame.

Prepare and inspect a 5W6W run without launching Phaser:

```bash
./nasolve automr my_dataset -W --pair E:G
```

Run Phaser after the same guarded preflight:

```bash
./nasolve automr my_dataset -W --pair E:G --execute
```

Use the 3GBI frame with:

```bash
./nasolve automr my_dataset -3GBI --pair C:C --execute
```

The pair is ordered: `E:G` and `G:E` are different catalogue requests. AutoMR
resolves both aliases to ligand codes, searches for an exact
`FIRST_SECOND.pdb` model, and otherwise uses the frame's designated fallback:

| Frame | Catalogue | Fallback model |
| --- | --- | --- |
| `W` / `5W6W` | `MR_frames/5W6W/` | `C_G.pdb` |
| `3GBI` | `MR_frames/3GBI/` | `C_C.pdb` |

An exact catalogue model can proceed directly to MR. A fallback model can also
be used, but the requested standard-site changes are recorded as a required
post-MR mutation plan.

For a deliberate validation or unusual dataset, force one exact PDB while
retaining the standard frame's symmetry, chemistry, sequence-family and PostMR
rules:

```bash
./nasolve automr my_dataset -W --pair A:T \
  --model 5W6W_noPO4.pdb --execute
```

In standard mode the selector is resolved only from the dataset directory and
the selected frame catalogue. If both contain the same selector NASolve stops
as ambiguous; escaping/absolute paths are rejected. A forced model is never
declared an exact pair match from its filename. NASolve records the provider and
model checksum, verifies required standard PostMR sites such as W A:12/B:4, and
lets the ordinary PostMR target decide what identity changes are actually needed.
The W catalogue remains the source of frame context such as `seq_base.txt`.

The same selector can be written in `nasolve.txt`:

```ini
[automr]
mode = standard
frame = W
pair = A:T
model = 5W6W_noPO4.pdb
```

If the catalogue is stored elsewhere, use either:

```bash
./nasolve automr my_dataset -W --pair E:G --frames-dir /path/to/MR_frames
```

or set `NASOLVE_MR_FRAMES`.

### Standard-frame symmetry rule

The W and 3GBI recipes are intended for H3/R3 data. NASolve compares the space
group reported by:

- `phenix.mtz.dump` for the MTZ header;
- every explicit space-group entry in `Data_1*.cif`; and
- the final `Spacegroup name` entry in `summary.html`.

`H 3`, `H3`, `R 3`, `R3`, and `R 3 :H` are treated as equivalent and use one
MR copy. The exact MTZ symbol is retained in the report so its notation can be
restored in the final structure-solution layer.

Standard-frame P1 data are blocked by default. An expert may explicitly enable
the discouraged three-copy shunt:

```bash
./nasolve automr my_dataset -W --pair E:G --allow-p1-standard --execute
```

This creates a prominent red flag in the run report. Other space groups, or a
real disagreement between the authoritative inputs, stop a standard run.
Nonstandard mode does not apply the H3/R3 gate.

## Quick start: nonstandard models

When a dataset contains exactly one top-level PDB and no standard frame is
requested, AutoMR uses nonstandard mode automatically:

```bash
./nasolve automr my_dataset
./nasolve automr my_dataset --execute
```

The first command performs preflight only. The second creates a new run and
executes Phaser.

Nonstandard models should already be suitable search models. AutoMR never
changes their sequence before MR; it freezes the requested chain sequences so
PostMR can mutate the accepted Phaser solution through Coot.

To solve the opposite D/L hand, mirror the selected search model before MR:

```bash
./nasolve automr my_dataset --mirror --execute
```

NARestraints performs the coordinate and canonical residue/atom-name
transformation. NASolve retains the untouched source as
`Model/source_model.pdb`, assesses and checksums the mirrored
`Model/input_model.pdb`, and gives only the latter to Phaser. A mirrored run
with a required PostMR base change stops until the guarded
unmirror/Coot/remirror path is implemented; this prevents an L model from
silently receiving D-DNA chemistry.

### Restrain the complete nucleotide model

For a construct whose whole model should use NARestraints, add
`restraint_scope = all` under `[automr]` in `nasolve.txt`. This freezes full-model
pair selection and chain-order stacking for PostMR, independently of D/L
mirroring or a W-frame pair selection. An existing accepted MR run can use
`nasolve postmr RUN --restraint-scope all`.

The [full-model recipe guide](docs/full-model-restraints.md) describes input
cards, coverage and limits. L-3GBI passes mirroring, MR and ordinary PostMR with
exact native restraint membership. Phosphate-state differences and periodic
end-pair coverage remain open; coordinate refinement has not run.

## The `nasolve.txt` input file

If `nasolve.txt` is absent, AutoMR generates a minimal file in the dataset so
the run can be repeated without reconstructing the command. It records user
intent; resolved paths, checksums, Phenix details, model statistics, and scores
belong in the numbered run report.

A standard input file is:

```ini
[automr]
mode = standard
frame = W
pair = E:G
```

The equivalent command is:

```bash
./nasolve automr my_dataset --execute
```

A nonstandard input file may name a dataset-relative model, a chain-labelled
sequence file, and later site-specific changes:

```ini
[automr]
mode = nonstandard
model = search_model.pdb
sequence_file = construct.fasta
mirror = false

[mutations]
A:8 = 5IU
B:8 = DT
```

The sequence file may use chain-labelled FASTA:

```text
>A
GCGTACGT
>B
ACGTACGC
```

or `CHAIN = SEQUENCE` lines. Inline `[sequences]` entries remain supported as
an alternative; a run cannot use both forms.

Sequence chain names must occur in the model, and each sequence length must
match the model's polymer-residue count for that chain. Mutation sites use
`CHAIN:RESID` and must exist in the model. Modified nucleotides written as
`HETATM` count toward the chain length when their residue code occurs in the
NARestraints library.

Sequences and mutations are validated and frozen in the numbered run. PostMR
applies the complete sequence first, the standard pair second, and explicit
mutation sites last. Thus an explicit modified nucleotide can intentionally
override the ordinary base specified by the chain sequence.

Command-line frame and pair options override values from `nasolve.txt`; the
effective configuration is always frozen in the new run directory. Use
`--config PATH` to read a different input file.

### Declare an internal phosphorothioate

For an internal deoxy substitution, name the component in `[mutations]` and
give its chemical recipe under `[automr]`. This example requests AS at D:4.

```ini
[automr]
mode = nonstandard
phosphorothioate_recipe = chemistry/recipe.json

[mutations]
D:4 = AS
```

Place `chemistry/recipe.json` under the dataset directory. The six filenames
below are relative to the recipe's directory. Match their spelling and case.

```json
{
  "schema_version": 1,
  "components": {
    "AS": {
      "source": "chemical-source.cif",
      "reference": "maintained-numerical.cif",
      "sites": {
        "D:4": {"hand": "positive", "incoming_site": "D:3", "outgoing_site": "D:5"}
      },
      "links": [
        ["incoming.cif", "incoming.phil"],
        ["outgoing.cif", "outgoing.phil"]
      ]
    }
  }
}
```

Supply the original component CIF for chemical identity and the separate
maintained numerical dictionary for bond and angle targets and uncertainties.
Each link CIF has a matching PHIL file selecting its two residues. Here D:3
donates its O3′ to D:4 P, and D:4 donates its O3′ to D:5 P. Choose `positive`
or `negative` for the signed volume of the preceding O3′, retained nonbridging
oxygen and sulfur, in that order about P. An absolute Rp/Sp assignment requires
independent stereochemical evidence.

Run AutoMR for the individual dataset, then use
`./nasolve postmr RUN --checked-preparation` with its printed run directory.
The numbered run keeps the original recipe, both dictionaries and the ordered
link files under `Model/phosphorothioate/`, with SHA-256 checks on reopening.
Campaign planning holds datasets that request this recipe. Its current scope
is two flanks in the same strand and crystal image. Terminal sulfur and
symmetry-linked sulfur need separate qualification. Experimental occupancy
requires evidence from the crystal.

## Residue aliases

Aliases are case-sensitive. DNA and RNA tokens are deliberately distinct.
Any literal ligand code present in NARestraints may also be used directly.

| Token | Ligand code | Token | Ligand code |
| --- | --- | --- | --- |
| `D` | `1AP` | `rA` | `A` |
| `T` | `DT` | `rC` | `C` |
| `C` | `DC` | `rU` | `U` |
| `G` | `DG` | `rG` | `G` |
| `A` | `DA` | `rB` | `IG` |
| `U` | `DU` | `rP` | `50L` |
| `F` | `DF` | `rZ` | `50N` |
| `E` | `DE` | `rI` | `I` |
| `Q` | `S6G` |  |  |
| `iC` | `C38` |  |  |
| `iU` | `5IU` |  |  |
| `B` | `IGU` |  |  |
| `P` | `DP` |  |  |
| `Z` | `DZ` |  |  |
| `I` | `DI` |  |  |
| `X` | `DX` |  |  |
| `K` | `CGY` |  |  |

`DE` and `DF` are deliberate three-character compatibility labels used by the
laboratory PDB/refinement workflow. `DF` records the official five-character
CCD identity `A1AAZ` for final mmCIF deposition; `1AP` is already an official
CCD code. `C38` and `5IU` are the official DNA-linking components for iodo-dC
and iodo-dU. Component identities are written to the PostMR report.

## Optional sequence-family reference

A fresh standalone run can explicitly select the reviewed W sequence baseline
with `[automr] sequence_reference = w-metal-scaffold`. This does not change W's
default recipe, imply metal-pair chemistry, or edit the MR search coordinates.
It freezes the complete intended residue target for PostMR, with dataset
sequence and explicit site-chemistry overrides retained. The same field accepts
an explicit dataset-relative reference JSON. See
[sequence-family target assembly](docs/sequence-family-targets.md) for the
schema, precedence and validation boundary. Campaign planning accepts the same
explicit per-dataset selector and freezes the exact reference bytes into the
campaign resource store before execution. A root `nasolve-campaign.toml` can
also bind datasets explicitly into named W-family sequence threads whose shared
sequence/site overlays are inherited before dataset-specific overrides. Thread
membership changes target intent only: it does not select or reuse MR models.

A sequence-family target can be combined with an explicit standard-model
provider. This is the intended validation path for the tracked original
`5W6W_noPO4.pdb`: the original scaffold coordinates enter Phaser unchanged,
while the frozen W-family target records the post-MR sequence delta and the W
recipe independently retains D:1 terminal-phosphate intent.

An explicitly named model may also declare a stable provider-side family with
`model_family = FAMILY_ID` in `[automr]`. The declaration is bound to that
exact `model = ...` selector and is copied into provider provenance; it cannot
silently follow a different command-line model override. NASolve does not infer
this value from the frame, filename, sequence thread, residue similarity, or
target reference.

When a complete explicit residue target is available, AutoMR also freezes
`Model/search_model_comparison.json`. This descriptive record captures the
literal model chain/residue inventory, missing or unexpected target sites, exact
identity mismatches, and the target layer responsible for each mismatch.
`expected_postmr_correction = true` means only that the frozen target differs
at that site; the comparison does not claim that a mutation route, dictionary,
MR-model compatibility rule, or cross-dataset reuse policy has been validated.
Runs without a complete explicit target do not invent this comparison from
filenames or unlabeled frame sequence files.

Every fresh AutoMR run also freezes
`Model/model_compatibility_facts.json`. This fact sheet joins existing provider,
model, target, symmetry and chemistry provenance into named dimensions such as
frame identity, candidate chain/site inventory, residue identity, mirror-transform
state, terminal/backbone intent and symmetry/copy number. Relations are
descriptive (`SAME`, `DIFFERENT`, `PARTIAL`, `UNKNOWN`) and are never
collapsed into a score or overall verdict. When both an explicit provider
`model_family` and a complete target reference are present, the construct-family
dimension reports their literal identifier relation as `SAME` or `DIFFERENT`;
missing declarations remain `UNKNOWN`. This is still not a reuse decision.
Absolute D/L chirality is currently unknown even when `mirror` is false;
NASolve records only whether it applied the explicit mirror transform. See
[model compatibility facts](docs/model-compatibility-facts.md).

## Preparing an accepted MR solution

After a run reaches `MR_SUCCESS`, prepare it for refinement with:

```bash
./nasolve postmr my_dataset/AutoMR/run_004
```

`MR_REVIEW` runs stop unless the user explicitly supplies
`--allow-mr-review`. Failed MR runs cannot enter PostMR.

For the W/5W6W frame, PostMR uses the fixed standard sites `A:12` and `B:4`.
It applies ordinary DNA/RNA base changes through headless Coot. For a supported
modified nucleotide, Coot first mutates the site to its clean canonical parent
(`DT` for `DE`/`DF`/`5IU`, `DA` for `1AP`, `DG` for `S6G`, or `DC` for
`C38`), builds the component from its dictionary, overlaps it, and
replaces the parent. NASolve then restores the
coordinates, occupancies, and B factors of every atom shared with the parent.
This preserves the canonical sugar and phosphate exactly while retaining only
the genuinely modified atoms from the dictionary. Hydrogens are removed.
Unsupported construction stops and asks the user for a model. Full-sequence
mutation uses the same Coot base-mutation path. NASolve restores the original
sugar and phosphate coordinates after every ordinary base change, so a whole
sequence application cannot curl or rotate the inherited backbone.

Modified-residue mutations can also use a local component dictionary without
adding a new curated registry entry. NASolve requires one unambiguous
NARestraints residue record, a supported construction parent derived from its
`Sugar Type` and recognized `Source sheet` (falling back to `Base Analog`),
and a matching component dictionary. A local `ligands/CODE.cif` takes
precedence; otherwise Cedar resolves a unique CCD source in the configured
Phenix installation. Symlink aliases of one file are deduplicated; distinct
competing files remain an error. The included `OHU.cif` enables DNA `D:OHU`
preparation; OHU uses `DT` as its Coot construction parent according to the
NARestraints mapping. Curated overrides remain authoritative, and their
dictionaries are retained even when the residue needs no mutation.

This fallback does not download dictionaries or automatically parameterize every
arbitrary component. Raw CCD graphs require usable numerical restraints from
ReadySet; there is no automatic alternate-generator fallback. Generic dictionary
validation checks the component identity; it does not infer arbitrary atom mappings or
establish that every component topology is correct. New chemistry still needs
model inspection, and an absent or ambiguous definition gives a specific
preparation error. Resolution follows mutation actions; unchanged non-curated
residues are not all acquired automatically. The
[component preparation contract](docs/modified-component-preparation.md)
separates current behavior from the fresh full-auto acceptance target.

PostMR checks nucleotide phosphates before generating restraints and again
after ReadySet. It removes `OP3` (or legacy `O3P`) only where an incoming
`O3'–P` backbone link confirms an internal phosphate. **OP3/O3P is strictly
user-opt-in, even at a terminus.** An unexpected unlinked OP3 stops preparation
for review rather than being retained automatically or blindly deleted. Numbering gaps and insertion codes do not define
connectivity; chain and `TER` boundaries are respected. Remaining phosphate
atoms, broad bond/angle plausibility, and reference-known backbone links are
checked. Ambiguous alternatives or broken geometry stop preparation with a
specific error. This is a connectivity repair, not a coordinate minimization.

Selecting the standard **W/5W6W recipe** (`-W`, `frame = W`, or
`frame = 5W6W`) explicitly selects its designed **5-prime phosphate at D:1**.
The versioned `5w6w` recipe card contains:

```toml
[chemistry]
terminal_phosphate_sites = ["D:1"]
```

The source and effective sites are printed by AutoMR, `preset check`, and
campaign plan/status. This is recipe-declared chemistry, not an automatic
exception for every terminal residue or permission inferred from coordinates.
Other frames/nonstandard models do not inherit W's sites. A custom campaign
recipe supplies its own explicit chemistry list; omitting the table means no
recipe-authorized phosphates.

An explicit site list may be supplied in `nasolve.txt` with the preferred
`five_prime_phosphate_sites` name; the historical `allow_op3_sites` name remains
readable for old inputs and frozen runs. This is a site-scoped chemistry
declaration, not a boolean. An explicitly supplied list **replaces** the recipe
list; include D:1 when also requesting another site. An explicitly empty list
suppresses recipe phosphate permissions for that variant without editing the raw
coordinates.

At a requested 5-prime terminal site, PostMR preserves a complete valid
P/OP1/OP2/OP3 group, completes a P/OP1/OP2 group that lacks OP3, or constructs a
wholly missing terminal group from the local sugar frame. Ambiguous partial
groups, incoming/internal O3'-P conflicts, cyclic-phosphate-like geometry, and
other contradictory states still fail closed. See the active
[backbone chemistry contract](docs/backbone-chemistry.md). The earlier 1AP
integration diary is retained only as a
[historical record](docs/history/1ap-phosphate-integration.md).

Both checks are recorded under `phosphate_cleanup` in the PostMR report. Raw
Coot and ReadySet outputs remain available; the cleaned ReadySet copy is named
`prepared_model.phosphate_checked.pdb`. Existing runs are unchanged. A model
already refined with an extra OP3 should be rebuilt in a new run and refined
again because removing the atom alone does not reverse earlier distortion.

For reviewed single-atom sulfur substitutions, dictionary overlap does not
determine the final sulfur direction. PostMR projects `S4`, `S1`, or `S6`
along the canonical parent's `C4-O4`, `C2-O2`, or `C6-O6` vector while keeping
the dictionary-derived C-S bond length. The substituted atom inherits the
parent oxygen's occupancy and B factor.

For `C38` and `5IU`, PostMR places iodine outward from mapped ring atom `C5`
along the external `C4-C5-C6` bisector, using the reviewed dictionary's C-I
bond length from its ideal-coordinate set. Coot's generated monomer coordinates
are not used for this distance. The iodine inherits the parent `C5` occupancy
and B factor.

The 5W6W restraint stack contains:

- NARestraints output generated from `Std_padd.txt` (`A 11:13` paired with
  `B 5:3`), including its stacking restraints; and
- 17 additional scaffold base-pair definitions from the packaged 5W6W
  secondary-structure template.

The scaffold template contains no stacking pairs and omits the two base pairs
already supplied by `Std_padd.txt`, preventing duplicate restraints.
For modified W pairs, PostMR replaces incompatible template Saenger blocks
with explicit NARestraints pair restraints using the reviewed atom-role
mapping. Unaffected scaffold pairs and the normal stacking source are retained.

For a standard or nonstandard run that should restrain only modified chemistry,
use:

```bash
./nasolve postmr RUN --modified-pairs-only
```

PostMR runs the NARestraints guesser after Coot and backbone restoration with
noncanonical-pair guessing enabled. It keeps a guessed pair when either
partner has a noncanonical nucleotide residue code, writes no stacking
restraints, and records all guessed/retained pairs and warnings. A canonical
sequence change alone is not treated as a modification. If no modified pair is
found, the restraint step is a successful no-op and ReadySet still runs.
For a project that also supplies a scaffold EFF, the generated NARestraints
PHIL is authoritative: PostMR removes matching base-pair blocks from the EFF
and retains the non-overlapping project scaffold rather than failing or
double-restraining the pair.

NASolve's bundled registry contains source adaptations, construction recipes
and identity bridges; membership does not mean the supplier CIF was defective.
The [source audit](docs/modified-component-preparation.md#bundled-ligand-audit-2026-10-09)
records their separate roles and the still-unresolved DE numerical geometry.
The `E` token resolves to `DE`; legacy `E` reports frozen
as `8RO` are migrated to `DE` because official CCD `8RO` is a different
compound with an unwanted sulfur-ring topology. `DF` is tied explicitly to
CCD `A1AAZ`. The topology checks require `DE C4-S4` without `N3-S4`,
`DF C2-S1` without `N3-S1`, and `S6G C6-S6` without `N1-S6`. ReadySet is launched in its own directory with
`hydrogens=False` and its output is rejected if hydrogens appear or atom counts
change unexpectedly.

The curated CIF and the coordinate edit solve different problems. Coot creates
and places the modified residue; the CIF defines its chemical topology and
ideal geometry. Although `phenix.refine` can accept a model plus `1AP.cif`
directly, NASolve still uses ReadySet as the uniform final preparation and
validation gate. ReadySet is not trusted to invent the modification, and it
does not replace the NARestraints inter-residue geometry.

The legacy NARestraints `DF` canonical `O2` mapping names the nonexistent
atom `S2`. PostMR corrects this to `S1` only in memory for the current builder
call, records the correction in `report.json`, and never edits the installed
NARestraints workbook.

The `Q` token resolves to official CCD `S6G` and uses `DG` as its canonical
construction parent. The legacy NARestraints `C5` mapping is `C5 `;
PostMR trims that exact trailing space in the same process-local adapter.

After ReadySet, PostMR scans nucleotide-like residues for configurable
anomalous elements. The initial trigger set is iodine, bromine, and selenium;
it is element-driven rather than restricted to known residue codes. Element
columns are preferred, with atom-name inference recorded when required. The
candidate sites and whether AutoSol is required are written to `report.json`.

## AutoRefine and checkpoints

`nasolve autorefine RUN` performs one five-macrocycle default refinement. It
uses the current checkpoint model, the original STARANISO observations and
unchanged Free-R flags, the frozen effective PostMR dictionaries, and the
PostMR PHIL/EFF restraint stack. Explicit parameterized component inputs take
precedence over generated copies; graph-only inputs defer to usable generated
numerical definitions. A validated AutoSol MTZ contributes
only its Hendrickson-Lattman coefficients; its HA coordinates never replace
known model atoms.

The explicit `nasolve autorefine RUN --checked-plane-forces` route corrects a
qualified native plane-force defect while preserving the native score and all
restraint targets. It currently admits only the recorded local Phenix 2.2.1-6174
Darwin/arm64 implementation, checked by exact source hashes; a version string
alone is insufficient. Unknown implementations refuse and the default stays off.
Native zero-cycle model setup runs before refinement and keeps its own outputs.
Once a checkpoint uses this route, later refinement from it or its manual
descendants must explicitly keep `--checked-plane-forces`. Inspection never
executes the frozen code. Refine Doctor accepts the same explicit flag for every
trial; schema-2 campaign presets use `[autorefine] checked_plane_forces = true`.
Absent choices keep defaults unchanged. This mechanism is not complete chemical
or structural approval.

Reflection-array binding is version-gated. Phenix 1.20.x receives explicit
observation, Free-R, and optional experimental-phase file/label command
selectors without the unsupported Data Manager block. Phenix 2.1.x and 2.2.x
receive the same explicit selectors plus file-scoped Data Manager definitions, which
disambiguate MTZ files containing multiple plausible arrays. NASolve records
the discovered version and selected mode in every refinement checkpoint and
report. Unknown, malformed, or unvalidated version families stop before a
refinement directory is allocated rather than guessing a weaker policy.

For ordinary data, AutoRefine selects mean observations. When PostMR records a
heavy atom, it requires `F(+),SIGF(+),F(-),SIGF(-)` and refines `f'` and `f''`
for exact model selections such as `chain B and resid 4 and name I`. The target
is explicitly left `auto`, including when experimental phases are supplied. If
validated AutoSol phases exist but the original data lack a complete anomalous
amplitude quartet, NASolve runs a mean-data, non-anomalous fallback, preserves
its outputs for inspection, and exits with a final error rather than silently
calling the intended anomalous refinement successful.

The default strategy refines reciprocal- and real-space coordinates, group
B-factors, and eligible occupancies; it disables rigid-body, individual-B,
TLS, NCS, reference-model, water-update, hydrogen-addition, and simulated
annealing paths. X-ray/stereochemistry and X-ray/ADP weights are optimized,
the scattering table is `n_gaussian`, and all available processors are used.

Phenix stdout and stderr are written only to the round-local log. The terminal
receives a start line and a compact final card containing initial/final Rwork
and Rfree, their gap, clashscore, bond/angle RMSDs, selected labels, phases,
and anomalous atom selections. Per-cycle R factors are retained in JSON and
`metrics.tsv`.

A result reaches `AUTOREFINE_READY` only when Phenix completed, the modified
residue/heavy-atom inventory survived, `Rwork < Rfree`, and `Rwork < 0.30`.
This is a numerical gate, not final structural approval. Review and failed
attempts remain visible without replacing the current model.

Every round is an immutable checkpoint node with a parent, recipe, input and
output checksums, statistics, compatibility state, and frozen observation,
phase, dictionary, and restraint references. Successful compatible results
become current automatically. `nasolve checkpoints add` can assign a bookmark
to the current node or import a manual Coot model as a review child;
`checkpoints use` selects a reusable branch deliberately. The model advances
between rounds. The manual-model slot reads fixed-column PDB coordinates and
checks every atom position. Keep a coordinate mmCIF with a long component ID
and its separate numerical dictionaries for the mixed-chemistry workflow.
Map-coefficient/refinement MTZ outputs can never replace
the authoritative STARANISO observations or regenerate the Free-R set.

For deposition, take both CIFs from the reviewed round. The [OneDep preparation guide](docs/pdb-deposition.md)
covers the Phenix outputs, original Free-R assignments, STARANISO supplements
and comparison with the coordinates returned by wwPDB.

## Run directories and outputs

Every invocation creates a new numbered directory. Existing runs are never
overwritten:

```text
my_dataset/
├── nasolve.txt
└── AutoMR/
    └── run_001/
        ├── nasolve.input.txt
        ├── automr.log
        ├── report.json
        ├── Model/
        │   ├── source_model.pdb       # present only for --mirror
        │   ├── input_model.pdb
        │   ├── assessment.json
        │   └── seq_base.txt           # optional standard-frame snapshot
        ├── Phaser/
            ├── phaser.eff
            ├── launcher.log           # captured process output
            ├── PHASER.log             # when written by Phaser
            ├── PHASER.1.pdb
            ├── PHASER.1.mtz
            ├── mr_solution.pdb
            └── mr_solution.mtz
        └── PostMR/
            ├── postmr.log
            ├── report.json
            ├── Model/
            │   ├── mr_solution.pdb
            │   ├── after_coot_raw.pdb
            │   ├── after_coot.pdb
            │   ├── prepared_model.pdb
            │   └── readyset_model.pdb
            ├── Coot/
            │   ├── mutate.py
            │   ├── coot.log
            │   └── parent_A_12_DT.pdb
            ├── Restraints/
            │   ├── Std_padd.txt
            │   ├── narestraints_Std_padd.phil
            │   ├── 5W6W_secondary_structure.eff
            │   ├── DE.cif
            │   ├── DF.cif
            │   └── 1AP.cif
            └── ReadySet/
                ├── ready_set.log
                ├── prepared_model.updated.pdb
                └── prepared_model.ligands.cif
        └── AutoRefine/
            ├── checkpoints.json
            └── round_001/
                ├── autorefine.params
                ├── phenix.refine.log
                ├── metrics.tsv
                ├── report.json
                ├── refined_001.pdb
                ├── refined_001.cif
                └── refined_001_map_coeffs.mtz
```

`Model/input_model.pdb` is the checksum-verified search model actually supplied
to Phaser. Without `--mirror`, heteroatoms and all bytes are preserved from the
selected source. With `--mirror`, the untouched source is retained separately
and the transformed model must preserve its atom, residue, chain, and HETATM
inventory. Phaser is run
with:

- one explicit ensemble named `nasolve_model`;
- `use_hetatm = True`;
- the model checker's polymer-residue count as the NA composition;
- an explicit model RMSD of 1.0 A; and
- one search copy for H3/R3, or three only for the explicit P1 shunt.

The original Phaser outputs are retained. `mr_solution.pdb` and
`mr_solution.mtz` are stable copies selected for the next pipeline layer.

`report.json` is the machine-readable provenance record. It includes the
effective inputs, checksums, residue and heteroatom counts, symmetry evidence,
Phenix version and executable, generated parameters, command, TFZ/LLG, output
paths, and any post-MR mutation plan. `automr.log` is the corresponding concise
human-readable record.

## Result gates

AutoMR classifies the best final-solution TFZ reported by Phaser:

| Result | TFZ | Meaning | Exit code |
| --- | ---: | --- | ---: |
| `MR_SUCCESS` | `>= 8.0` | Accepted MR solution | `0` |
| `MR_REVIEW` | `7.0–7.99` | Red flag; inspect the solution before continuing | `3` |
| `MR_FAILED` | `< 7.0` or missing | Return to the model or inputs | `4` |

A candidate also fails if Phaser exits unsuccessfully or does not produce both
a PDB and MTZ output. Input, discovery, and preflight errors exit with code 2.

## Current scope

AutoMR currently supports PDB search models and Phenix Phaser MR_AUTO. PostMR
implements W/5W6W sites, canonical Coot mutations, curated overrides, supported
local/configured-Phenix dictionary mutations, complete sequence application,
modification-scoped NARestraints, phosphate connectivity checks, and hydrogen-free ReadySet.
Guarded AutoSol, checkpointed five-cycle Phenix refinement, bounded Refine
Doctor comparisons, and views of the current checkpoint are available. The
[historical DOHU validation record](docs/history/validation-dohu.md)
documents an earlier complete Phenix 2.2.1 execution and user inspection.
Current validation state is summarized in
[`docs/development-handoff.md`](docs/development-handoff.md). NASolve does not yet:

- fetch missing ligand dictionaries over the network, construct arbitrary
  modified residues without a supported mapping and source, or complete the
  generic generation/linkage workflow from every valid code automatically;
- accept coordinate mmCIF search models or explicitly trust a model without a
  sequence file in prepared-nonstandard campaigns; these are
  [proposed input modes](docs/architecture.md#proposed-model-input-contract);
- perform mirror-side sequence changes through an unmirror/Coot/remirror cycle;
- assign a standard 3GBI mutation site automatically. The supplied-model,
  explicit-sequence route supports the documented [mirrored L-3GBI control](docs/full-model-restraints.md#l-3gbi-evidence);
- search unbounded refinement recipes or run several campaign jobs concurrently;
- apply the final H3/R3 notation patch;
- automatically choose an ASU recut or a covalent partner across symmetry.
  Registration Scout can record supported logical-to-coordinate mappings, and
  AutoRefine can use an explicitly registered continuation; or
- search multiple catalogue/dataset models automatically or reuse solved sibling
  structures automatically.

These capabilities are outside the current runtime. Always inspect the
molecular-replacement solution and electron density before treating it as a
solved structure.

## Plan and run a dataset campaign

**Starting with a drawing?** Use `nasolve guide --route campaign`.
[Prepare the collection](docs/pre-mr-models.md#prepare-drawing-based-searches-for-several-crystals)
from the NAPrep register or reviewed duplex layout, ordered strands and
original flagged MTZ. The drawing campaign builds search models and
uses working reflections for placement.

**Already have an independent search model?** Use `nasolve guide --route full-auto`.
Follow the [recipe and input checklist](docs/campaign-full-auto.md#review-one-dataset).
Ordinary Phaser can use the original test reflections. To examine a
placement before PostMR, run the following on a planned case. Substitute
the campaign root and dataset ID.

```sh
nasolve campaign run ROOT --dataset CASE --through phaser --no-activate
nasolve campaign status ROOT --json
```

For a successful nonstandard seven-strand DNA placement with a separate
order file, [review the sticky ends and compare cuts](docs/register-doctor.md#review-a-paused-campaign).
A requested centre join runs separately and leaves the campaign paused.
A closed join can still leave all three interfaces open.

### Plan a standard-frame example

From a clean checkout with no saved plan in `examples/`, validate the
built-in preset and freeze the published inputs. These commands stop
before any scientific stage runs.

```bash
./nasolve preset check 5w6w
./nasolve campaign plan examples --dataset DOHU --dataset QiC_120325_0513 --frames-dir MR_frames
./nasolve campaign status examples
```

The planner records valid and blocked datasets independently, input checksums,
resolved configuration, and portable copies of selected models and preset
resources under `NASolveCampaign/`. New plans use schema 2 and may contain
standard W members, prepared nonstandard PDB+sequence members, or both.
Existing schema-1 W plans remain executable. Status checks detect changed or
missing frozen inputs. Existing dataset files, runs and checkpoint selections
are preserved. A saved plan is immutable; use `status` rather than planning
over it.

A prepared nonstandard member explicitly declares `mode = nonstandard`, one
dataset-relative/discovered PDB and a complete chain-labelled target (inline
`[sequences]` or `sequence_file`). NASolve freezes the model bytes, raw
sequence source and parsed target separately. Nonstandard members do not inherit
the W frame/pair or D:1 chemistry merely because the selected campaign preset
also supports W datasets.

`DISCOVERED` means input and model selection passed; the scientific preflight
and execution gates still remain. The sequential executor runs those existing
engines and saves progress separately from the immutable plan. For a cautious
first check, you can stop one dataset after PostMR and then resume it:

```bash
./nasolve campaign run examples --dataset DOHU --through postmr
./nasolve campaign status examples
./nasolve campaign run examples --dataset DOHU
```

The second `run` continues the same campaign-owned numbered run after verifying
its completed stages. It does not repeat MR or PostMR. A plain
`campaign run ROOT` otherwise defaults through AutoRefine and can advance all
eligible datasets unattended through the current fixed stage order.

A scientific review or technical failure stops only that dataset while other
selected datasets continue. AutoSol is conditional: when PostMR finds no
supported anomalous candidate, the campaign records an accepted `SKIPPED`
AutoSol stage and does not launch `phenix.autosol`; when anomalous evidence
requires it, AutoSol runs under the frozen policy. Under guarded policy,
unaccepted phasing stops for inspection. Numerical refinement success retains the selected checkpoint and
still requires model/map inspection.

The guarded sequential path has been exercised end-to-end with real Phenix/Coot.
A separate fresh [full-auto campaign](docs/full-auto-patch-handoff.md) reached
four numerical SOLVED results, including a provisionally selected Doctor
recommendation; all retain model/map inspection requirements.

A campaign refinement-review case can be continued explicitly through the
campaign-owned bounded Refine Doctor stage:

```bash
./nasolve campaign run CAMPAIGN_ROOT --dataset DATASET --through refine-doctor
```

Under guarded policy, Doctor preserves campaign provenance and leaves its
recommendation unselected. An explicitly frozen
[full-auto recipe](docs/campaign-full-auto.md) may run bounded Doctor and
provisionally select its verified passing recommendation. This does not record
user approval; inspect the model/maps and retained decision history.

Use `./nasolve campaign pause examples` from another terminal to stop after the active
stage finishes. Keep the execution terminal open; this first executor runs in
the foreground on macOS/Linux. See [campaign execution](docs/campaign-execution.md)
for interruption handling, explicit retries and live-test commands, and
[campaign planning](docs/campaign-planning.md) for preset and input integrity.

## Project presets and model providers

PreMR can prepare and run numbered Phaser searches from a returned AlphaFold model, a measured neighbour trimmed and resequenced to the target, an explicit PDB, or independent duplexes. The composition comes from the physical target strands even when only one arm is searched. PreMR can exclude the original Free R set, report where each labelled input duplex sits, and carry a chosen whole-model rank into PostMR and AutoRefine with its original test flags. For a design with three identical arms, a chosen finite threefold placement can also be exported for inspection as the physical strands, with a record of each crossover and real end. When a crossover moves to the next duplex site, trace the physical strands and rebuild the affected bases with the core `nasolve premr stitch-register` and `stitch-model` commands. [Resequence a junction](docs/pre-mr-models.md#resequence-a-moved-crossover) · [Choose a PreMR model](docs/pre-mr-models.md) · [Search a protected slice and trace its crystal junctions](docs/pre-mr-models.md#use-a-duplex-or-a-protected-crossover-slice-in-ordinary-automr) · [Export a finite repeat](docs/pre-mr-models.md#inspect-one-placed-repeat-as-a-physical-molecule).

For a previously established crystal setting, `nasolve premr run --fixed-space-group`
tests only the setting declared in the verified work MTZ. The numbered run
records the native setting for subsequent verification and handoff. [Search only
the declared space group](docs/pre-mr-models.md#search-only-the-declared-space-group).

The versioned `5w6w` planning preset describes the standard W workflow.
Prepared nonstandard members explicitly override the W AutoMR layer while using
the selected preset's bounded shared stage policies. For a geometry-diverse real
campaign, use a small project-local preset with a neutral project ID so the
human-facing campaign identity reflects the project even though the current
stage-policy schema remains conservative.

The current preset freezes the standard W AutoMR defaults, PostMR policy,
conditional AutoSol policy, AutoRefine recipe/cycle count, resources, and
declared chemistry. Prepared nonstandard members supply their own model/sequence
request while retaining the selected preset's bounded shared stage policy.

NASolve does **not** invoke AlphaFold or another model-generation service.
Supply the intended search-model PDB explicitly when using a nonstandard model.
Project-specific scientific choices remain frozen in versioned inputs while the
pipeline retains common validation, provenance, non-overwrite behavior, and
external-tool isolation. Numerical acceptance and model/map inspection remain
separate outcomes.

## Shared interactive inspection — approved direction

NASolve's user-reviewed W143 prototype is the visual direction for a shared
**in-app 3D model/density inspector**, available throughout MR, PostMR, AutoSol,
refinement, Doctor and campaign review as integration proceeds. It supports
interactive inspection without launching Coot: rotate the model, compare actual
coordinates in a fixed frame, inspect density and tune contours/contrast with
minimal controls. Hazel's residue/metal views remain complementary. The
[installed checkpoint view](docs/dohu-walkthrough.md#compare-the-same-sites)
covers a refinement and its parent on the child's maps. General integration
across stages remains planned. See the
[shared inspector contract](docs/architecture.md#shared-in-app-modeldensity-inspector)
and [GUI placement](docs/gui.md#shared-dynamic-modeldensity-inspector).

### Screen a difference map for a possible phosphate nick

Before placement, use the drawing and the physical 5′→3′ oligo orders to
identify repeated descriptions of one chemical register, different centre
cuts, and rod assignments that change bases or crossovers.
[Plan the registers and whole-body orientation controls](docs/register-plan.md).

To test a suspected phosphate nick against several ordered sequences, keep
the placed duplexes fixed and compare the candidate centre cuts in one
offline viewer. Install the existing `topology` extra and use the model,
its map, and its registered drawing slots. For a reviewed NAPrep layout with
seven 5′ OH groups, [make the ledger from known author chains](docs/fixed-track-ledger.md).

To construct one specified recut directly from an assembled model, the
original drawing and the target order, run

```bash
nasolve-register-construct model.cif pair-register.json ordered.fa --axes B D F --rod-shift 0 --out recut
```

The command writes the registered drawing and a complete B40 coordinate
seed for geometry review. It also accepts NASolve duplex layouts.
[Inputs, symmetry choices and outputs](docs/fixed-track-ledger.md#construct-from-standard-inputs).
For a single centre recut, [recover the local backbone in Phenix](docs/centre-recut-recovery.md)
and [compare both connected models on measured diffraction](docs/centre-recut-diffraction.md).
The drawing supplies the force selections for recovery and for matched four-cycle refinement.
For a [single unchanged rank with an overlapping crystal neighbour](docs/centre-recut-diffraction.md#try-a-close-crystal-contact-on-one-rank),
`nasolve-register-refine run` accepts an explicit `--try-periodic-clashes` trial.
Check the final contacts and all intended interfaces before choosing a model.

Use the strand assessment when the intended intervention is still unclear.

```bash
nasolve-register-doctor assess placed.cif pair-register.json ordered.fa --axes B D F --map signed.mtz --amplitude FOFCWT --phase PHFOFCWT --out strand-review
```

It checks the incoming backbone against the drawing, then tests which
permitted assignment could explain an occupied phosphate at a density trough.
[Decision guide and recovery workflow](docs/register-doctor.md).

```bash
nasolve-nick-register model.pdb refined.mtz slots.json --amplitude FOFCWT --phase PHFOFCWT --hypothesis 1 order-1.fa --hypothesis 10 order-10.fa --out nick-review
```

Open `nick-review/index.html` to inspect the same physical phosphate across
the proposed cuts, with the actual 5′ groups, changed joins and symmetry-related
ends. Each run also creates `nick-review/density.html` with local
rotatable maps. Pass `--refined` for each completed assignment to follow
the atom in its own map. [Workflow and packet guide](docs/nick-register.md) ·
[Three matched fits of a2T7](docs/a2t7-centre-register.md).

With the topology extra installed, run the following on a model and its
matching signed difference coefficients.

```bash
nasolve-nick-catcher model.pdb refined.mtz --amplitude FOFCWT --phase PHFOFCWT
```

The table ranks every occupied nucleotide phosphorus by its signed map value
and gives the model-wide median and quartiles.
Add `--json` for both nonbridging oxygens, surrounding sugar readings, nearby
negative and positive peaks, and residues lacking an occupied P. A nearby
positive lobe can help locate a displaced phosphate. Compare candidate cuts
with the independently known linear strand and symmetry-related sticky ends.
[Method and controlled examples](docs/nick-catcher.md).

To trace a proposed nick through the placed duplexes, supply the ordered
strands and a model-bound drawing-site ledger.

```bash
nasolve-register-preview model.pdb slots.json order.fa --rod-shift 0 --centre-start 10
```

The preview identifies the physical 5′ ends, changed bases and directed
joins, with the measured O3′–O5′ and available O3′–P distances.
For an uncertain arm assignment, use [the three-way comparison](docs/fixed-track-register.md#compare-all-three-assignments).
It compares every strand and physical end without moving the model.
`nasolve campaign premr --review-ranks` includes this check for eligible
intact placements. Use [the checked seed command](docs/fixed-track-register.md#use-a-reviewed-comparison)
with the saved JSON to retain protected sites when choosing a test.
The direct `nasolve-register-seed` command remains available with an
explicit shift, centre start and fresh output directory.
[Prepare a fixed-track ledger and construct a seed](docs/fixed-track-register.md).

## Experimental TopoStitch inspection and previews

The [complete paired-input CLI guide](docs/topostitch-paired-inputs.md) starts
with an installed arithmetic example and shows how to bind a scientist's explicit
source, template and reviewed choices without private scripts or manual hashes.
It includes a refusal and detached reopening; it does not infer partners or
enable native repair.

For an explicitly reviewed canonical paired-end window, the additive
[`nasolve-topostitch-prepare paired` / `inspect` commands](docs/topostitch.md#prepare-an-explicit-paired-end-alternative-w529)
construct and reopen a source-bound alternative. They preserve real end
chemistry and the unchanged parent; connection choice, native recovery and
scientific adoption remain separate.

For a declared pair of ends use `nasolve-topostitch-inspect` to measure
crystal contacts and `nasolve-topostitch-prepare` to [build an explicit
alternative](docs/topostitch-paired-inputs.md). Check the [base edge,
glycosidic torsion and sugar density](docs/sticky-end-chi.md) on the
same mate with `nasolve-topostitch-chi`. For [known drawing partners](docs/sticky-end-chi.md#which-drawn-pairs-are-worth-trying),
`--edge` flags possible trials through 5.5 Å and longer pairs with a
sound neighbour. You supply the pairing and crystal image. Add
`--drawn-edge off` for the original readout. All warnings and
coordinate-preview checks still apply.
The [bounded fit and
preview](docs/topostitch-preview.md) tools propose terminal motion.
Keep explicit cuts and whole-assembly exports for review. The opt-in
`native-phosphate` route checks a local candidate with Cedar.
[Scope and remaining steps](docs/topostitch.md)

TopoStitch's read-only backend can inspect explicitly assigned canonical DNA
ends and propose nearby crystallographic images. It does not yet discover ends
from an arbitrary model or repair/refine automatically. Install the optional dependency and use
an explicit [end-assignment manifest](docs/topostitch-periodic.md):

```bash
python -m pip install ".[topology]"
nasolve-topostitch-inspect model.pdb ends.json --radius 20 --periodic
```

Add `--contacts` to include observed canonical base-pair distances and angles
against the installed NARestraints role mappings and recipes. These measurements
do not approve a connection or apply restraints. Add `--pairings` to list
compatible one-partner choices, including leaving ends unconnected. Independent
groups are kept separate to avoid expanding every whole-crystal combination.
For a particular combination, add `--periodic --audit-scheme 0 3`, using indices
from the same model, assignments and radius. This checks atom-image coincidences
across the proposed edges and counts their reciprocal partners. Two individually
distinct edges can still reuse one physical end under different labels. Ambiguous
copies remain review findings; a scoped pass does not choose or approve a scheme.
[Multi-edge audit and limits](docs/topostitch-periodic.md#explicit-multi-edge-image-audit-w321).

For logical construct-site definitions, use `--registration registration.json`
with a checksum-bound logical manifest; explicit copy mappings handle renamed
chains and residue numbering without guessing missing sites. A discovery
manifest can derive those ends from declared chemical strand routes and a complete
duplex-core pairing inventory; unknown cuts and incomplete pairing stay unresolved.
Add `--windows` with that manifest to preview whole-pair movement scopes with fixed
inner anchors. This proposes which sites could move; it does not move them.

The command prints a review-only JSON report and writes no files. Omit
`--periodic` for same-frame screening without Gemmi. See the [backend scope and
limitations](docs/topostitch-periodic.md) before interpreting a candidate as a
connection; no existing campaign recipe enables construction or selection.

A separate [bend-preview command](docs/topostitch-preview.md) can now materialize
one explicitly selected window and terminal transform in a new folder:

```bash
nasolve-topostitch-preview model.pdb discovery.json \
  --registration registration.json --trial trial.json --out new-preview
```

The trial declares its exact input checksums, window, motion and displacement/
backbone-change limits. Source and fixed anchors stay unchanged; selected ANISOU
tensors rotate with the atoms. A saved candidate is unreviewed and unrefined,
with no campaign adoption or claim that its geometry improved. An optional
`nasolve-topostitch-fit` command (`.[topology-fit]`) can propose a bounded terminal
motion for one explicitly chosen pairing/window. It reports convergence and
serialized geometry changes; it neither writes nor approves a model. See the
[placement request and outcomes](docs/topostitch-preview.md#bounded-placement-for-one-chosen-pairing).

To inspect an actual saved candidate, generate a standalone read-only view:

```bash
nasolve-topostitch-view new-preview --out connection.html
```

Open the HTML in a browser to rotate, compare and inspect the original and
candidate. Add an explicit candidate index, radius and `--periodic` to include a
symmetry mate; see [viewer scope and controls](docs/topostitch-preview.md#offline-originalcandidate-view).
Viewing does not select, refine or approve the model.

For an explicit ASU-representative proposal, save a separate verified preview:

```bash
nasolve-topostitch-cut-preview model.pdb --discovery discovery.json \
  --registration registration.json --proposal proposal.json --out new-cut-preview
```

The [proposal contract](docs/topostitch-periodic.md#w56--freeze-and-replay-an-explicit-representative-proposal)
binds the chosen images to the exact registered source. The new folder contains
unchanged input snapshots and a recomputable JSON preview. It writes no replacement
ASU, creates no chemical link and remains unreviewed. Inspect that proposal with
the same offline viewer:

```bash
nasolve-topostitch-view new-cut-preview --out cut.html
```

Switch Original / Proposed / Overlay, inspect atoms and exact graph-edge images,
and optionally show the unit cell. Declared boundaries and missing anchors remain
visible. Add `--compare another-cut` for alternatives on the same exact model
and declared graph, and `--preference review.json` to reopen a saved comparison
preference. No bend-search options are needed for these packets.

To inspect a cut already refreshed onto a registered refinement child, supply
its run, exact parent cut and the refresh digest recorded by its producer:

```bash
nasolve-topostitch-view child-preview --run /path/to/run_001 \
  --parent-preview parent-cut --refresh-sha256 "$REFRESH_SHA256" \
  --compare alternative-child-cut --preference review.json --out child-cuts.html
```

Omit `--compare` and `--preference` for one cut. The view identifies the **viewed
refined child**, **current model at creation**, and parent. It verifies saved
history and both cut packets before writing HTML. A changed run context or review
binding requires a fresh explicit refresh/review; the command does not select
or approve a model. Use the run's recorded dependency environment for historical
checked preparations. [Refined-child inspection contract](docs/topostitch-preview.md#installed-refined-child-cut-inspection-w319).

## Problems and reproducibility

Start troubleshooting with:

```bash
./nasolve check
```

For an individual run, inspect `automr.log`, `report.json`, and
`Phaser/launcher.log`. For older runs follow the recorded log path.
When reporting a problem, include the command, NASolve and
Phenix versions, terminal error, and the relevant log excerpt. Please do not
upload unpublished diffraction data or coordinates to a public issue unless
you intend to make them public.

Issues may be reported at
[github.com/vecchioni-lab/NASolve/issues](https://github.com/vecchioni-lab/NASolve/issues).
