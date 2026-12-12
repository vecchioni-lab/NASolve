## Behavior before and after

<!-- Describe the observed failure/limitation and the new behavior. -->

## Source, schema, and artifact changes

<!-- List changed files, JSON/schema changes, and generated artifacts. -->

## Validation

<!-- Include exact commands, test counts, external-tool versions, and whether
validation was a dry-run/preflight or a complete execution. State focused versus
full scope, the last full-tested revision, and any outstanding integration gate.
The final combined source/test/configuration state needs full regression before
main integration, normally batched about weekly. Routine feature-branch work
uses focused checks; do not trigger another full run solely for a branch push. -->

## Non-agentic CLI journey — main-merge gate

<!-- Show how a scientist creates the required inputs and runs the installed
public commands using shipped documentation, without private Python runners,
agent memory or registry edits. Record revision/dependencies, exact commands,
results, inspection/reopening and one actionable refusal. Link complete request
examples where structured inputs are required. Internal helpers may use their
public caller's journey; documentation-only changes need relevant checks.
If this journey is incomplete, do not merge the affected feature to main.
See docs/collaboration.md#cli-usability-before-merging-to-main. -->

- [ ] The documented input → command → inspect/reopen path has been exercised.
- [ ] Remaining experimental steps and scientific choices are explicit.

## README, documentation and walkthrough stability — main-merge gate

<!-- Identify affected root README/GitHub landing links, docs guides/index and
maintained walkthrough reports. Record the exact tested revision, dependencies,
walkthrough versions and validation scope; distinguish automated checks from
actual rendering/viewer interaction. Explain any not-applicable item.
See docs/collaboration.md#documentation-and-walkthrough-stability.
Do not merge an affected feature with a stale or untested required user path. -->

- [ ] README/GitHub entry points, guides and walkthrough commands/results agree.
- [ ] Affected fresh-user and returning-user commands/reopening have been checked.
- [ ] Links, rendered figures/reports and affected viewer/density/export steps pass.
- [ ] Historical sealed reports are preserved; current walkthrough versions and
      remaining limitations are explicit.

## Compatibility and migration

<!-- Explain old-run handling, CLI compatibility, and required user action. -->

## Artifact inclusion

<!-- State what results are committed, excluded, ignored, or stored elsewhere. -->

## Remaining limitations

<!-- Record known gaps and the next recommended check. -->
