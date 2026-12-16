# Collaboration, workspaces, and portable results

NASolve separates machine-local convenience state from reviewable
crystallographic artifacts.

## Restart and review

Start with the decision a scientist needs to make. Check the current
handoff, architecture, queue and last experiment before starting a run.
Recheck them after a reset, when a result surprises you or when two
approaches start to look alike. Trace an input into the program that
consumed it. Name the control, what changed, what failed and which
observation would change the next decision. Prefer extending a working
command and removing redundant steps. Exercise the result on a real
use case before drawing a scientific conclusion.

Check the existing [experiment ledger](topostitch-roadmap.md) by
scientific question. Trace the [NAPrep drawing and ordered strands](drawing-to-coot.md)
into the current command. When a feature changes how a donor is read,
update the [Birch model library and cards](pre-mr-models.md#compare-a-donor-and-recipient)
and record the exact version used. For modified bases, check the
installed NARestraints package and its `restraints/data/Ligands.xlsx`.
An editable checkout may differ from the package NASolve loads.
Use `nasolve check --offline` to identify that package version and
[CIF Doctor’s catalogue](cif-doctor.md#catalogue-coverage-census-c105)
to inspect an explicit workbook against component files.
[Reopen older preparations](cif-doctor.md#reopening-older-checked-preparations)
with the matching versions.

Keep one owner per edit or live run. Invite another person to check the
reasoning, especially when a score and the chemistry disagree. Share the
decision and [pin new ideas](#new-ideas-and-active-work) in the existing
queue. Update the human CLI, examples and guide alongside the work.
Aim for one stable merge a week. When a check is missing, record the
blocker. Use [focused checks](#testing-cadence-and-development-profiles)
between integrations.

For lab work, follow the team's current local working agreement. Limit
internal searches to GitHub, Outbox/Manuscripts and Experimental Data/Beamline
Data, respecting exclusions and narrower permissions. Keep private
evidence local. The shared notes and example gallery are optional
references for maintainers. The shipped guide must work independently.

## Working language

Assume scientific literacy, without assuming Python or software-engineering
vocabulary. Lead updates, plans and user-facing help with the lab outcome:
what Coot builds, what ReadySet supplies, which model/restraints Phenix receives,
what was checked, and what still needs work. Explain a technical term when it is
needed; put implementation names, schemas and exact commands in supporting detail.
Use the same language for the maintained roadmap. Keep precise scientific limits:
"Phenix can read these restraints" does not mean "this model refined correctly."

Round external scientific reports to useful precision: for example, 46.3° or
46.26° rather than a calculator-length torsion. Preserve full precision in machine
evidence and numerical constraints; decimal places alone do not establish accuracy.

Keep one current queue and a short current handoff. Replace superseded status
instead of adding another milestone diary. Link immutable Git history or the
existing evidence ledger for older results; do not duplicate those records.

Raise a disagreement when a measurement, chemical assumption or proposed task
points elsewhere. Branch owners can challenge the coordinator, and the coordinator
can bring the same question to Simon. Name the observation that would settle it.

## Small science checkouts

After a substantial work stretch, leave a lightweight visual science report in
`ScienceCheckouts/AGENT/YYYY-MM-DD-topic/`, under the shared GitHub workspace
beside NASolve. Use an existing sibling root and one agent subfolder; do not scatter
new report folders through product repositories. A concise table, figure or small
HTML/PDF report is sufficient. Use the PDF skill when PDF is the appropriate form.

Show the scientific question, what changed, measured effects (or a useful null
result), remaining limits and links/checksums to the exact model and evidence.
Distinguish constructed geometry, actual native refinement, numerical completion
and chemical acceptance. Keep runtime qualification separate from structural repair.
Do not invent extra experiments to decorate a report. Check the final visual and
links, keep the packet small, and link other agents' complementary reports rather
than duplicating their models. Original scientific evidence remains in its declared
immutable location. Local checkout reports are not authorization to publish data;
they do not replace the maintained queue, handoff or machine-readable receipts.

For new ChimeraX scripts, use a grey background, silhouettes, soft lighting,
an orthographic camera and thin nucleic-acid ring fills. Set the camera with
`run(session, "camera ortho")` before framing or saving the figure.
Scientific custom renderers and the established interactive inspection style
remain welcome. Low-text reports may combine those views with actual ChimeraX
exports and optional comparison scripts; ChimeraX is not a required renderer.
Export new report PNGs with `transparentBackground true`, keeping grey for the
live viewer. Let the report supply its background colour; verify the PNG alpha
channel rather than assuming the save option succeeded.
Keep shared frames/scales explicit when comparing models, whichever renderer is
used.

Revisit the team's curated examples periodically and before starting a
new report. Keep a few reusable templates. Start with a figure that
answers a question, let the reader rotate matched views or select the
evidence, and keep methods and source records one step away. Identify
the actual crystal neighbour and distinguish a missing measurement from
a failed one. Reuse the presentation while taking atom names, symmetry,
register and conclusions from the current case.

## Documentation roles

The root `README.md` is the human-facing operating guide. `architecture.md` and
the active subsystem documents define durable behavior.
`development-handoff.md` records the current implementation/validation edge and
immediate next work. Superseded integration notes, validation diaries and old
handoffs live under `history/`; they are retained for debugging and provenance
but are not implementation instructions.

See [`docs/README.md`](README.md) for the complete documentation map.

Before diagnosing an established problem or proposing a change, read the current
handoff and the relevant subsystem contract. Follow their links to validation
receipts, history and Git when prior decisions or failed attempts matter.
Use recorded evidence before reconstructing intent from chat memory or inference;
verify it against the actual checkout and name any remaining uncertainty.
Update the smallest authoritative document rather than creating another status
file or appending a session transcript.

Maintain a concise **human-facing feature descriptor** for substantive features
so a user or manuscript author can understand what the software does without
reconstructing development conversations. State the purpose, actual behavior,
pipeline placement, algorithm/tools, evidence and remaining limits. Include a
methods paragraph and editable vector figure when useful; link exact validation
receipts rather than duplicating a changing status ledger. The descriptor is an
explanation of the subsystem contract, not a second operational authority.

When editing a feature, update its human descriptor and associated figure/caption
in the same change whenever behavior, dependencies or scientific claims change.
Distinguish deployed capability, diagnostic demonstrations and future designs.
Use professional, attributable manuscript language and exact software versions;
private collaboration/personality notes stay outside repository documentation.
The [CIF Doctor overview](cif-doctor-human-overview.md) is the first example.

## Prior work before new diagnosis

For a long-running or context-consolidated project, check for previous work on
the problem before designing a solution, writing a replacement or starting a
costly experiment. This applies across NASolve, especially Cedar/CIF Doctor,
where scientific decisions may survive mainly in recorded evidence rather than
in the current chat or the operator's recollection.

Start with the current handoff, subsystem contract and maintained queue. Search
relevant milestone notes, evidence-ledger entries, linked historical documents
and Git for the same failure, chemical operation or consumer boundary. A targeted
review is sufficient; do not reread the entire project or inspect unrelated
unpublished datasets for each small change. Before implementation, state in the
active handoff which prior solution or failed approach was found, what its
validation actually established, and which present gap still needs work. If no
relevant record is found, record that search boundary instead of assuming the
problem is new.

Reuse an earlier result only after checking its source identity, chemical state,
policy, tool/consumer, model/site context and evidence availability as relevant.
Preserve stopping notes and negative outcomes. Explain when changed inputs or
missing evidence require a fresh attempt. Historical proposals are not current
instructions, and an old pass does not qualify a different context. Do not make
Simon reconstruct prior technical work that the repository already records.

## Scientific evidence storage

Design for campaigns containing at least 100 datasets on a laptop. Save the model,
restraints, authoritative inputs and compact evidence needed to justify/reproduce
an accepted result. Avoid repeated bulky native inventories and worker outputs;
prefer content deduplication and compression without weakening checks. Record
whole-request persistent and peak temporary size in representative integration
validation. A generous artifact ceiling is not a storage target. Preserve exact
policy/tool/input identities so optional expensive diagnostics can be reproduced.
A checksum identifies bytes; it cannot recreate them. Retain authoritative inputs
or an explicit verifiable available source, plus the recipe and necessary outcomes.
"Frozen proof" means fixed, recheckable evidence, not indefinite duplicate storage.
Measure process memory separately from temporary disk; archive size alone does not
bound either. The current campaign runner is sequential; future concurrency must
respect those budgets. Reuse completed control data for read-only checks, and
prefer relocating a newly owned validation result to duplicating large trees.
Changes to retention must preserve immutable run lineage and known-stopped recovery.
Do not delete old scientific outputs or partial work as an incidental code cleanup.

## Independent native development jobs

Separate Phenix CLI jobs may run concurrently with isolated working/output
folders and independent process records. Keep their authoritative inputs and
selected installation unchanged; never share a writable job directory or stop
another agent's process. Coordinate CPU/RAM, disk and deadlines, and prefer one
expensive evidence reader at a time. A globally exclusive Phenix lock is not
required. This development practice does not change the serial campaign contract
or permit retry while an earlier owner is still alive or uncertain.

## Continual handoff during active work

At the start of a substantive push, record the current scope, ordered acceptance
milestones, last tested/pushed commit and immediate next action in the maintained
development handoff. Update that same boundary when implementation becomes
reviewable, validation starts or finishes, and publication completes. Record any
active job and its owned output location while it runs; preserve partial evidence
and distinguish implementation complete, tests passing and published.

An interruption must leave enough information to resume from files and Git
without reconstructing intent from chat. Keep scientific evidence and exact
validation commands in the existing evidence ledger, and keep local absolute
paths out of portable operational references. Do not accumulate chat transcripts
or a second competing status document. Open scientific gates remain visible
when priorities change; diagnostic progress never silently closes them.

## New ideas and active work

Apply this policy across NASolve. When Simon introduces an idea that would divert
an active task, identify the current bounded checkpoint, explain what would be
left unfinished, and ask whether to finish that checkpoint and queue the idea or
to switch deliberately. Push back on accidental scope changes rather than
silently abandoning implementation, validation or publication. Continue useful
already-authorized work that does not depend on the answer; a pending question
is not permission to start the diversion.

An explicit request to stop, switch or reprioritize takes precedence. Honor it
and record a concise interruption handoff: completed work, dirty files, remaining
acceptance checks, exact evidence and every active process/owned output. Preserve
partial attempts and make the next safe action clear. Never hide a live process
or label unfinished work complete merely to clear the queue.

Record queued ideas in the relevant subsystem's maintained queue, with scope,
dependencies and an observable completion criterion. If an idea fits the current
acceptance boundary without displacing work, incorporate it normally and update
the handoff; do not ask a ritual confirmation for every suggestion. CIF Doctor
uses the [completion queue](cif-doctor-completion-queue.md). The handoff owns the
active checkpoint; the queue owns remaining priorities; scientific contracts
and evidence own what is actually supported. Keep internal conversation separate
from durable public product decisions.

## Testing cadence and development profiles

Use focused tests while developing a bounded change. Run its new regression,
tests for directly affected callers and shared helpers, then the relevant
profile below. These profiles are reviewable starting points, not automatic
change-impact analysis: a passing chemistry profile cannot cover an unrelated
numerical worker, campaign executor or CLI change. Add those tests explicitly.
A documentation-only change needs appropriate document/link checks, not another
unchanged scientific regression.

From the checkout, with its test-enabled Python:

```bash
.venv/bin/python scripts/run_tests.py smoke
.venv/bin/python scripts/run_tests.py chemistry
.venv/bin/python scripts/run_tests.py workflow
.venv/bin/python scripts/run_tests.py chemistry workflow
.venv/bin/python scripts/run_tests.py delivery
.venv/bin/python scripts/run_tests.py full
```

| Profile | Purpose |
| --- | --- |
| `smoke` | Short checks of source qualification, usable selection, ordinary reuse, checkpoint/path integrity and the test runner itself. |
| `chemistry` | Source graphs/stereochemistry, FANA/enantiomers, attachment operations, linked/end-state preparation, topology and phosphate protections. |
| `workflow` | Qualified storage through ordinary PostMR, source reuse, checkpoints, full-model recipes and campaign coordination. |
| `delivery` | Historical numbered deliveries and probe/shuttle contracts, retained for compatibility and replay. |
| `full` | The entire tests directory, including new files absent from every development profile. |

**C134 audit baseline (2026-10-30, Python 3.12.14 / pytest 9.1.1):**
6,804 cases in 302 files were all collected under tests, not datasets/environments.
Exactly five imported campaign methods were accidentally recollected; fixing the
module import retains their original tests. Ten new regressions give 6,809 cases
in 304 files. All 853 numbered-delivery cases remain. Three text-identical test
pairs use different template readers/fixtures and are intentionally retained;
there are no remaining duplicate collected identities or shadowed test definitions.

Measured focused runs: smoke 139 tests + 6 subtests in 25.95s; chemistry 608 + 10
in 22.93s; workflow 292 + 26 in 30.41s. Full: 6809 passed, 276 subtests passed in 1018.99s (0:16:58).
These are one-machine observations, not performance thresholds. The delivery
profile selects 1,560 cases across 86 files; it is covered by the full run rather
than separately timed. The largest full-run case-time contributors were
`test_cif_recovered_resolution.py`, `test_cif_recovered_torsion.py`, `test_cif_mixed_endpoint.py`.
Exact scope, source hashes and per-file timings are recorded under evidence key
`development_validation_and_postmr_workflow_2026_10_30` in the
[CIF Doctor ledger](cif-linked-native-registration-evidence.json). Future cases
need not preserve these counts; full selection always discovers the complete directory.

Use `--list` to inspect exact file selection without importing tests, or
`--collect-only` to inspect pytest cases. Profiles can be combined without
repeating files; `full` must be used alone. The runner locates its own checkout,
uses the invoking Python, sets `PYTHONDONTWRITEBYTECODE=1` and checkout `src` on
`PYTHONPATH`, and clears inherited pytest addopts so an old `-k`/last-failed option
cannot silently narrow a named suite. It returns pytest's exit status. Missing
profile files are errors. Existing plain `python -m pytest` remains unfiltered.
For individual tests or custom filtering, use pytest directly with the documented
environment rather than calling that result a named full pass.

Reserve **full regression for a main integration/release candidate**. Aim to
batch stable work into main about once a week; this is a working cadence, not
an automatic calendar merge. Routine development, feature-branch pushes and
local branch integration use the affected tests and focused profiles. Changes
to shared runtime, schemas/provenance, dependencies or test selection require
covering those interfaces in the focused checks, not an additional full suite
by themselves. Run an extra full suite only when explicitly requested.

Run the full gate on the final combined source/test/configuration state before
main integration. A prior full baseline may support several focused development
commits, but does not qualify changed runtime/tests/configuration for main.
Keep the installed CLI and documentation/walkthrough gates at that integration.
A new external-tool or scientific workflow still needs its appropriate native
evidence; pytest cannot replace it. Documentation-only updates retain their
proportionate checks and may reuse an unchanged runtime's full-test evidence.

Record each handoff's exact scope, command, result, revision and remaining full
or native gates. Do not describe a focused branch push as fully validated. For
one-time timing analysis, append `--junitxml /new/local/path/results.xml`; existing
output is refused. Keep machine timings and generated reports outside Git and
scientific runs. Do not shorten timeout/process-ownership tests or discard
historical replay tests merely to make a faster development loop.

## CLI usability before merging to main

A scientist using the installed CLI and shipped documentation must be able to
use each user-facing feature without an agent. This is a main-merge gate,
separate from unit tests, native scientific qualification and model acceptance.
The coordinator and reviewer must verify the affected user journey before
merging, including when several branches are being unified.

- Start from documented user inputs. Explain how to obtain or create every
  required request, mapping, restraint or reviewed-intent record; provide complete
  examples and explicit scientific choices. A private runner, remembered chat
  context or hand-edited internal registry is not a supported input step.
- Exercise the installed public commands from input preparation through the
  promised result. Include inspection and reopening for persistent artifacts,
  and a representative refusal with an actionable explanation. Use the same
  named commands and options that the scientist will receive.
- Record the exact installed revision, dependencies, commands, input provenance,
  outputs and remaining limits. For portability claims, reopen after relocation
  with the original source location unavailable. A script that imports private
  Python helpers does not establish CLI usability.
- Keep scientific judgment explicit: a user may choose partners, images, bounds
  or a candidate for review. The guide must show how to express those choices;
  documentation must not imply automatic inference, native execution or
  deposition readiness where only preparation is implemented.
- Internal helpers satisfy this gate through the public workflow they support;
  they do not each need a new command. Documentation-only changes need relevant
  command/link checks rather than an invented scientific rerun.

If the promised workflow still requires agent-only glue or undocumented setup,
hold that feature outside main until the missing user path is delivered and
checked. Preserve useful research evidence and refusals without presenting them
as supported product behavior. The PR handoff must state which command-only
journey passed and which capabilities remain experimental or unavailable.

### Documentation and walkthrough stability

The README, GitHub repository landing page (the rendered root README and its
links), documentation index/guides and maintained walkthrough reports are part
of the main-merge gate. This applies to new and returning users. Before merging,
the coordinator and reviewer identify the affected entry points and walkthroughs,
update them with the feature, and record the following checks in the PR:

- Installation, dependencies, input preparation, command options, output names,
  status/acceptance language and expected results agree with the candidate
  release. Keep examples, figures/captions and report links synchronized with
  those instructions; link completed walkthroughs from the README and docs index.
- Exercise affected installed command sequences, including inspection/refusals
  and reopening or migration of supported older results where relevant. Cover
  both a fresh start and the affected returning-user path. A walkthrough still
  requiring private helpers is not a supported tutorial.
- Check local file links and heading anchors, externally hosted input references,
  rendered report/figure layout, and affected interactive viewer controls,
  density labels and exports. State which checks were automated and which were
  actually exercised; source inspection is not a browser-interaction pass.
- Record the exact release revision, dependency/input pins, tested walkthrough
  versions, commands and results. Shared command, dependency, artifact or viewer
  changes require checking every affected walkthrough, not just the new example.
  Required documentation or user-path failures hold the affected feature out of
  main until corrected and rechecked; mark a check not applicable only with its
  reason and evidence.

Keep the validation proportionate to the change. Reuse existing qualified
scientific receipts when their source, inputs, native policy and consumer remain
unchanged, with the relevant cold-read, command, link or rendering checks. Repeat
a scientific/native run when the change invalidates that evidence, not merely
to revise prose. Preserve immutable historical science reports with their original
version and limits; update the maintained walkthrough and its current-version
links instead of rewriting a sealed result. Planned walkthroughs remain labelled
as planned until their complete promised path passes this gate.

## Diagnostic evidence and student workflow

CIF Doctor diagnostic review receipts are developer-facing evidence. They do
not imply that students must inspect CIF tables or approve chemical repairs.
The [automatic continuation contract](cif-doctor.md#automatic-continuation-and-student-facing-decisions)
requires bounded recovery, automatic usable fallback and plain-language
solution reporting. Preserve hard evidence of unusable chemistry separately
from nonconvergence, pucker changes and descriptive outliers. Keep implemented
selection/report capabilities distinct from pending orchestration/adoption/PDF
integration, and preserve all historical failed diagnostics.

## Git delivery and terminal handoffs

The default user interaction for reviewed live-test deliveries is **one
pasteable terminal block**: a subshell `( ... )` with every dependent command
joined by `&&`. Supply the exact commands and paths, ready to paste from any
working directory. Keep the accompanying explanation short: what the block
does, the expected result and which output or review capsule to return.
Deliver repository-backed code through Git and place generated runners in the
intended project directory.

When an authorized local agent can execute the test and inspect its output,
perform those steps directly and push reviewed source changes through Git.
Do not require the operator to upload/download runners or review ZIPs between
portals. Keep raw evidence local and publish only the bounded technical receipt
and hashes authorized by the project. A generated runner may live outside the
product checkout under an explicit live-test root: pass that path to the builder
with `--output`, omitting `--local-artifact-checkout`. The ignored checkout
layout below remains supported for existing handoffs.

Use this sequence for source-bundled probes:

1. Fetch the named remote branch from an existing build checkout.
2. Create a new, uniquely named detached worktree at the full reviewed commit
   SHA. Resolve and verify that commit before giving the user the block.
3. Build the runner with the explicit existing virtual-environment interpreter,
   declared dependency source checkout and exact new output filename.
4. Run that exact runner with the same interpreter.

This is Git delivery through `fetch` and a pinned worktree, not an instruction
to pull into the everyday checkout. Quote paths, including those using `$HOME`;
do not depend on an activated environment or the terminal's current directory.
Preserve existing everyday-checkout changes, previous scripts, worktrees and
native runs.
If a destination already exists, stop and reconcile it rather than deleting,
resetting or overwriting it to make a repeated block succeed.

`&&` runs the next command only after exit status zero. A nonzero status must
stop dependent steps; do not use unconditional separators or suppress failures.
A diagnostic may deliberately return `REVIEW`/exit 2 after successful native
execution: inspect its receipt and capsule before deciding the next action.
Use separate steps when a later command depends on interpreting an earlier
result or on a user decision. Honor requests for a different interaction style.

When installation is actually needed, supply each required install command
as a separate, pasteable one-liner with a short purpose. Do not add installation
to routine delivery blocks when the existing environment is sufficient.

For user-facing shuttles and returned review capsules, put a short delivery
identifier at the **start** of the filename, for example
`04_Cedar_probe_cif_generation.py`. Leading numbers/letters/plant names remain
visible when file cards truncate the ending. Returned capsules also include
their run token near the front, so repeated executions of one delivery remain
distinguishable. Print and record the same delivery identifier in receipts;
use the exact new filename in the terminal block. Keep previous deliveries
and runs intact; do not rely on Downloads suffixes such as `(1)` to select code.

This command-passage convention is an operational repository contract. Keep it
here and point agent instructions and the current handoff to this section;
private personality handoffs remain outside repository documentation.

## Branch artifact archive and merge cleanup

Generated source-bundled live-test runners belong in the everyday checkout's
`branch-artifacts/<branch>/runners/` directory, for example
`branch-artifacts/cedar/runners/30_Cedar_probe_cif_numerical_recovery.py`.
The root `.gitignore` excludes the whole `branch-artifacts/` tree. Keep the
maintained builders, templates, runtime code, tests and technical evidence
records tracked in their existing locations. Do not commit generated runners,
review ZIPs, native logs, models or a copy of an entire branch into Git.

Delivery commands must create the destination parent as needed, retain unique
numbered filenames and refuse an existing output. Continue using a pinned
detached build worktree; the everyday checkout supplies the interpreter and
ignored runner destination, and is not pulled, reset or switched for delivery.
For an older everyday checkout that has not acquired this ignore rule, the
handoff must first install the same `/branch-artifacts/` rule in that clone's
local Git exclude file, without changing tracked files. Verify the rule with
`git check-ignore` before writing a runner. Never use `git add -f` for this tree.

**Cedar continues after the 0.2.0 integration.** If its development branch is eventually retired,
inventory the earlier root-level numbered runners and the ignored branch
directory, including each file's original relative path, byte count, SHA-256,
delivery prefix and available build commit/runner receipt. Preserve the
manifest locally with the archive. Archive verified historical runners outside
the product checkout, under an
explicit local live-test/archive root. Retain original relative paths in the
manifest, refuse collisions, and verify all copied bytes and hashes before
removing only those redundant runner copies from the checkout. Keep the original
review ZIPs, run directories and checkpoint lineage accessible at their
recorded locations. Do not relocate an artifact still referenced by an active
job or an operational receipt without updating and checking that reference.

Archive completion does not itself authorize pruning scientific evidence or
local work. Apply the lifecycle audit below before removing disposable build
worktrees or retiring branch refs. Ignored local files survive branch switches
but still need a normal backup; Git does not archive their contents. Never
perform broad directory deletion or a blanket `git clean` as merge cleanup.

## Branch and worktree lifecycle

Use `main` as the shared release baseline. Cedar continues the chemistry work,
Pine/Willow owns strand topology and ASU assembly, and Alder owns metal-site
work. Each uses its own checkout. Bring the released main commit into each
active line and test its shared interfaces. Preserve merge ancestry so the next
integration can identify work already delivered. The current handoff records
the next scientific milestone for each continuing line.

Retire completed or explicitly abandoned branches, PRs and disposable worktrees
promptly. Verify exact local and remote heads, integration (including file-tree
or patch equivalence after squash merges), unique commits, active processes,
and tracked, untracked and ignored files first. Preserve scientific runs, source
data, maps, Free-R, environments, unpublished workbooks and local-only work.
Remove only audited disposable worktrees, then their retired branches and stale
references; never force deletion to make housekeeping appear complete.

Keep current branch, integration target, tested commit and remaining gates in
the existing development handoff. Public code, documentation and PR descriptions
use professional language; private collaboration jokes remain in private notes.
## Visual inspection preference

For every newly generated ChimeraX script, use the user's shared defaults:
**grey background, silhouettes enabled, soft lighting, orthographic camera, and
thin nucleic-acid ring fills**. Apply these explicitly
so the result does not depend on the viewer's previous session settings:

```python
from chimerax.core.commands import run
run(session, "set bgColor gray")
run(session, "graphics silhouettes true")
run(session, "lighting soft")
run(session, "camera ortho")
run(session, "style nucleic ringFill thin")
```

Apply the nucleic style after loading the models. A different ring-fill style is
allowed when it serves a clear scientific or readability purpose; state that reason.
Colors, other representations, framing and remaining presentation choices are task-specific.
Use these defaults for new or deliberately refreshed scripts; preserve immutable
historical evidence. The ChimeraX command for the requested soft graphics preset
is `lighting soft`. For report exports, use `save figure.png transparentBackground true`
with the desired size/supersampling, and verify background alpha is zero. This
does not change the live grey background or justify replacing frozen historical
figures. Rowan, Hazel and Linden share this presentation convention.

Use focused 2D density illustrations alongside the 3D inspector when they make
the scientific change clearer. The user particularly values a clean red/green
density slice with a phosphate's before/after positions. Keep the map stationary
when comparing positions, label source, units and normalization, and distinguish
model-assisted density from independent truth. Use restrained color and useful
depth cues rather than decoration. Show residual distortion and ambiguous results
as clearly as recovery; choose 2D for a local interaction and 3D for backbone motion.

## Command available from any directory

The tracked launcher can be linked into an existing `PATH` directory. From the
checkout root, if `$HOME/.local/bin` is already on `PATH`, run:

```bash
mkdir -p "$HOME/.local/bin"
ln -s "$PWD/nasolve" "$HOME/.local/bin/nasolve"
```

The command refuses to overwrite an existing path. Recreate the machine-local
link if the checkout moves. Without a link, use the launcher's absolute path or
run `./nasolve` from the checkout root. This tracked launcher is POSIX-only.
On Windows, use `.\.venv\Scripts\nasolve.exe`; if editable metadata is not
loading, set `$env:PYTHONPATH = (Join-Path $PWD "src")` in PowerShell and run
`.\.venv\Scripts\python.exe -m nasolve`.

## Active workspace

Remember a dataset or a specific run once:

```bash
nasolve workspace use /path/to/dataset
nasolve workspace use /path/to/dataset/AutoMR/run_004
nasolve workspace status
```

After selecting a run, these forms are equivalent to passing the run path:

```bash
nasolve postmr
nasolve autosol
nasolve autorefine
nasolve refine-doctor
nasolve checkpoints list
nasolve checkpoints use refine-001
nasolve show
```

Explicit paths always take precedence. Clear the pointer with:

```bash
nasolve workspace clear
```

A newly allocated standalone AutoMR run becomes active automatically. An
unambiguous **single-dataset `campaign run`** now also makes its verified,
viewable result the active run, so `nasolve show` can open the **current
checkpoint with no path**. A dataset-only workspace selection lets bare
`nasolve show` choose that dataset's latest numbered readable run. Explicit
run/`--checkpoint`/`--stage` requests remain authoritative. Multi-dataset
campaigns and `campaign run --no-activate` preserve the previous active run.
A blocked/unviewable campaign result cannot silently become the active view.
Passing an explicit one-off run to other stages does not by itself change the
saved selection; use `workspace use` when the switch should persist.

The pointer lives in the platform-specific NASolve user configuration. It is a
small JSON value, starts no process, duplicates no crystallographic files, and
uses no persistent RAM. A working directory consumes disk only when tools write
artifacts into it.

Workspace selection does not install an executable. The repository's tracked
`./nasolve` launcher uses that checkout's `.venv` and `src` tree directly, so it
works in a fresh terminal without activation. It also resolves symbolic links,
allowing collaborators to place a link in an existing `PATH` directory when
they want the shorter `nasolve` spelling from elsewhere. The link is
machine-local and should be recreated after moving the checkout.

## Why historical runs failed after cloning

Early reports recorded absolute paths such as
`/Users/collaborator/.../AutoMR/run_004/PostMR/Model/readyset_model.pdb`.
The file could be committed under the new checkout and still be rejected
because the old path no longer existed.

New checkpoint references identify both an anchor and a relative path:

```json
{
  "anchor": "run",
  "relative_path": "PostMR/Model/readyset_model.pdb",
  "sha256": "...",
  "size": 68187
}
```

Top-level observations use the `dataset` anchor. NASolve also rebases legacy
absolute references through the exact `AutoMR/run_NNN` or dataset suffix.
Both POSIX and Windows legacy path forms are understood. Current-checkout
matches take precedence over an old checkout that still exists; arbitrary
basename searches, ambiguous matches, and path escapes are rejected.

Checkpoint schema 2 distinguishes `relative_path` from legacy schema-1
absolute `path` values. NASolve reads schema 1 and migrates it on the next
checkpoint write. New AutoMR reports freeze the authoritative reflection
checksum and, when the selected standard-frame catalogue supplies
`seq_base.txt`, copy it into `Model/` with a portable, checksummed report
reference. Legacy frame runs resolve the exact declared frame directory without
requiring the historical pair-model filename to remain in the catalogue.
Legacy reports without a reflection checksum remain usable, but their root
checkpoint records `legacy-unverified` observation integrity when the registry
is first initialized.

## What to commit

A useful results-bearing commit should include everything needed to inspect or
continue the selected checkpoint:

- run and stage reports;
- frozen effective configuration and parameter files;
- the run-local standard-frame `Model/seq_base.txt` snapshot when present;
- dataset metadata and `summary.html` needed for review and conditional AutoSol;
- the authoritative observation MTZ;
- selected Phaser/PostMR/AutoSol HA/refined models;
- active restraint PHIL/EFF and ligand CIF files;
- checkpoint registry, metrics, and selected map/reflection outputs;
- concise diagnostic logs needed to explain a failure or decision.

Do not routinely commit Coot GUI state, backups, duplicate scratch products, or
every exploratory branch. Logs are ignored globally, so add a diagnostic log
with `git add -f PATH` only after reviewing it for unpublished or
machine-sensitive content.

Before committing a live run, inspect:

```bash
git status --short
git diff --stat
du -sh DATASET/AutoMR/run_NNN
```

Ordinary Git is adequate for the current small fixtures. Adopt Git LFS or
external/private artifact storage when repeated MTZ/map history materially
increases repository size. Do not introduce LFS attributes piecemeal: all
collaborators and CI must be able to hydrate the selected artifacts.

## AI-agent review record

Agents must follow the repository-root `AGENTS.md` and update
`CHANGELOG.md`. The pull-request template mirrors the required handoff so a
reviewer can distinguish source changes, portable artifacts, local-only state,
and remaining external-tool validation.
