# End-of-run output format

What every workflow skill prints to the user when its run is complete. The format is deliberately tight and consistent so the maintainer can pick up the next step without re-reading prose.

Use the syntax for the current host in **every** command recommendation, including examples copied from skills. Give Codex users `@implement 42` and Claude users `/implement 42` when it’s time to build. Preserve the issue or PR number, requested scope and constraints. If the host is unknown, use the skill name in prose.

## The three-block template

When a skill produces a durable artifact (a new issue, a posted comment, an opened PR, a body edit, a label transition, a branch push), end the run with three blocks in this order:

```
<one-sentence plain-English outcome>

- <durable artifact URL or ref>
- <additional artifact, if any>

> Next step: `<host-prefix><skill> [args]`. <one-sentence reason>.
```

### Block 1: outcome

One sentence, plain English. State what changed in terms a non-developer could read.

Good:

- "Spec #182 published at feature size."
- "Slice 6 promoted onto the inbox feature's branch."
- "Filed two cleanup specs: #194, #195."

Avoid:

- "Successfully created..." filler.
- Conventional-commit prefixes (`feat(...)`).
- Branch names, commit SHAs, internal jargon. Those belong in block 2.
- Multi-sentence summaries. The diff and the artifact links carry the detail.

### Block 2: links

Bulleted URLs or refs to the artifacts that just changed. Skip the block (no leading blank line) when there's nothing durable to link to.

Examples:

```
- https://github.com/<owner>/<repo>/issues/182
- https://github.com/<owner>/<repo>/pull/45
- branch: feature/issue-12-inbox (pushed)
```

Concrete URLs over prose pointers. The reader should be able to click through without further navigation.

### Block 3: next step

A single quoted line. Recommend one action and give a one-sentence reason. Use a command when a skill is appropriate.

Format:

```
> Next step: `<host-prefix><skill> [args]`. <one-sentence reason>.
```

If the skill genuinely terminates the chain (no follow-up applies), omit the block and write `Stop.` on its own line. Don't pad with filler recommendations.

## Skills that are exceptions to the template

These skills' entire output IS the report. They don't follow the three-block shape:

- **`/triage`** in conversational mode (e.g. "show what needs attention"): prose-driven survey, ends with a recommendation embedded in the body.
- Interviews stay conversational while decisions are being captured. After confirmed alignment, to-spec gives the handoff.

Nested skills return to the lead for a single handoff. Include edited issues and substantive repairs in the report. During an approved combined run, announce the next action and continue unless a decision is needed.

Every other skill in the workflow loop follows the three-block template.

## Next step

Use current state, including comments, dependencies and open PRs. If asked “what next?”, inspect the named work or use the read-only triage survey when no target is known.

| Current state | Recommend |
| --- | --- |
| Missing information, product decision or prototype verdict | Name the blocker. Resolve it with the user before building. |
| Aligned initiative or feature with no breakdown or only a partial one | `decompose` to complete and verify the plan |
| Existing plan with missing or stale verification | `check` to review and repair it |
| Initiative with features | Align or decompose the next unblocked feature. Check the outcome with the user when complete. |
| Verified feature or named subset with ready slices | `implement` in a fresh session |
| Ready slice | `implement` in a fresh session |
| Ready task | `implement` in this session with one implementation agent |
| Slice PR in an active auto-feature run | The feature lead runs finish automatically after [review and checks](../../.agents/skills/auto-feature/SKILL.md#land-each-slice). Report the merge and issue closure or the blocker. |
| Other open PR | Resolve substantive findings first. When ready, suggest `finish` on the next eligible PR in dependency order. |
| Landed work | Name the next unblocked item or parent ready to finish. Omit a recommendation if done. |

## Sessions

- Keep alignment, prototyping and spec capture together. Save decisions and links before any handoff.
- Before decomposition, consider remaining context when visible. After a long discussion or when room is tight, recommend a fresh session or compaction **before** starting. Never invent token counts.
- When running auto-slice directly, strongly recommend a fresh session for a slice. Tasks can stay here.
- For auto-feature in an existing conversation, stop before changes. Give the fresh-session `implement` command and wait for an explicit override to continue here. A new session starting with the command or an approved combined run needs no further restart.

## Local preview

At the end of auto-slice or auto-feature, serve the final code from its own worktree. For a feature or subset, serve the integrated result once. Reuse a server only if it serves that worktree and revision. Leave other sessions undisturbed.

Use the project’s local setup. Choose a free port and match any local auth settings to the actual origin.

Verify the relevant flow at the actual address, leave the server running and give a clickable localhost URL with one concrete thing to try. Never deploy for a preview. If unavailable or the change has no web surface, explain why and give a specific local test or start command instead.

## Voice rules

These apply across the report shape AND the exception skills above. Each rule comes from a real failure mode in the prior style.

### Plain English over git/GitHub jargon

The reader is the maintainer, not a CI bot. Prefer:

- "shipped" / "landed" over "merged"
- "the feature" / "the work" over "the branch"
- "next up" over "next pending row"
- The feature/slice title in plain words over the kebab-case slug

PR numbers as parentheticals are fine: "(PR #45)".

### Lead with the thing being built

"You're shipping the inbox feature" beats "You're on `feature/issue-12-inbox`."

### No conventional-commit prefixes in user-facing prose

`feat(assets):` belongs in commit subjects, not in the outcome line of a skill report.

### Compress related artifacts

If the run produced five tiny things in the same bucket, write one line summarizing the bucket plus the URLs. Don't blast five repetitive bullets.

### Be specific

"Three sub-tasks: a server action to fetch projects, the tab body, and a reconnect banner" beats "Phase 2 work."

## Examples

### A `/decompose` run on a feature

```
Decomposed and verified feature #82 as four slices (#83–#86).

- https://github.com/<owner>/<repo>/issues/82
- branch declared: feature/issue-82-csv-export
- new slices: #83, #84, #85, #86

> Start a fresh session with `@implement 82` to build the four verified slices.
```

### A direct `/finish` run at the slice tier

```
Integrated the third of four export slices via PR #144.

- https://github.com/<owner>/<repo>/pull/144
- on branch: feature/issue-82-csv-export
- slice issue closed: #85

> Use `/finish 86` to review and land the last slice PR.
```

### A `/finish` run at the feature tier

```
Feature #82 landed on main. Bulk CSV export is ready for deployment.

- https://github.com/<owner>/<repo>/pull/210 (promotion PR)
- feature issue closed: #82
- ticked row on initiative #50's progress comment

Stop.
```

Name where the work landed. Distinguish a slice integrated on the feature branch, a feature landed on main and a verified production deployment.

## Anti-patterns

- Padding the report with "Successfully completed..." or "Here is what I did..." preambles.
- Repeating the artifact URL in three different forms.
- Listing what the skill did NOT do. The user knows.
- Mixing the next-step recommendation into the outcome line. Keep block 3 separate.
- Hard-coded next steps that don't match the run's actual state ("now run /finish #<feature>" when no feature is ready to ship).
- Recommending unrelated tools like `/diagnose` or `/improve-codebase-architecture` where a workflow handoff is needed.
