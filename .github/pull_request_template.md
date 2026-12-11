## Behavior before and after

<!-- Describe the observed failure/limitation and the new behavior. -->

## Source, schema, and artifact changes

<!-- List changed files, JSON/schema changes, and generated artifacts. -->

## Validation

<!-- Include exact commands, test counts, external-tool versions, and whether
validation was a dry-run/preflight or a complete execution. State focused versus
full scope, the last full-tested revision, and any outstanding integration gate.
The final combined source/test/configuration state needs full regression before merge. -->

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

## Compatibility and migration

<!-- Explain old-run handling, CLI compatibility, and required user action. -->

## Artifact inclusion

<!-- State what results are committed, excluded, ignored, or stored elsewhere. -->

## Remaining limitations

<!-- Record known gaps and the next recommended check. -->
