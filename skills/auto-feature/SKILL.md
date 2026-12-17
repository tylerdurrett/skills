---
name: auto-feature
description: Orchestrates a feature or a named subset of its slices through reviewed PRs. Use when the user explicitly invokes auto-feature.
disable-model-invocation: true
---

## Start

Read the issue and labels. Route a single slice or task directly to [auto-slice](../auto-slice/SKILL.md). For initiatives recommend [decompose](../decompose/SKILL.md) and stop.

For a feature or list in an existing conversation, **stop before making changes**. Recommend a [fresh session](../../../docs/agents/output-format.md) with the exact command. Continue here only on explicit override.

## Prepare

Read the feature, comments and every child, even for a named subset. Treat everything outside the request as read-only, including during [inline triage](../triage/SKILL.md#per-spec-triage). Triage if needed and reroute by size. Respect closed or parked work.

Build the full dependency DAG from native dependencies, `Blocked by #<N>` and the issue bodies. Older linear plans rely on GitHub sub-issue order alone. Honor that order unless the work is demonstrably independent.

- **Named subset** — require outside prerequisites to have landed. [Check](../check/SKILL.md) and build only the requested slices. Skip whole-feature planning.
- **Whole feature, missing or partial breakdown** — recommend [decompose](../decompose/SKILL.md). Offer **decompose and verify only**, **decompose, verify and implement**, or **stop**. Only the combined choice continues to implementation.
- **Whole feature, existing plan** — run check if the `<!-- decomposition-check -->` result is missing, incomplete or stale.

Refresh the DAG after plan changes. Require a verified plan and settled prototype decisions. Pause for meaningful product questions and suggest grilling or another prototype where useful. Follow established patterns for minor details.

## Orchestrate

Before branching from the remote base, check the feature and resolve any [pending glossary publication](../grill-with-docs/SKILL.md#commit-the-glossary) affecting this work. Give each requested open slice its own worktree and a fresh subagent to lead it. Pass the [auto-slice instructions](../auto-slice/SKILL.md), constraints and any review opt-out.

You and every slice lead must [delegate all implementation](../auto-slice/SKILL.md#delegate-implementation), including tests, docs, integration changes and fixes. Require independent review of each slice unless explicitly skipped. If slice leads cannot spawn subagents, arrange their implementers and reviewers yourself.

Parallelize independent slices as capacity allows. Let agents coordinate overlaps directly or relay decisions between them. Start dependent work from verified prerequisite heads. Stop for failed tests or unresolved reviews.

## Hand off the integrated result

Wait for all requested slices. Keep individual PRs available for review and leave the user's checkout alone during parallel work. Integrate and test the [combined result](../../../docs/agents/README.md#integration-branches). Review the full diff and evidence yourself against every requested acceptance criterion and the feature goal, including after fixes.

- **Whole feature** — open or update the draft PR to `main` with `Closes #<F>`. Run [review-pr](../review-pr/SKILL.md) across the complete feature unless explicitly skipped. Always run [final checks](../review-pr/SKILL.md#final-checks). Leave the user on the feature PR branch in its worktree. The PR stays draft until finish reconciles it after the slices land.
- **Named subset** — provide a combined local preview and only the requested slice PRs.

Leave one running [local preview URL](../../../docs/agents/output-format.md#local-preview) for the integrated result. Summarize what each slice delivered, PRs, checks and blockers. Recommend finish in dependency order when ready. Never merge PRs.
