---
name: auto-feature
description: Orchestrates a feature or named subset, merges reviewed slices into the feature branch as they pass and reviews the combined feature PR. Use when the user explicitly invokes auto-feature.
disable-model-invocation: true
---

## Start

Read the issue and labels. Route a lone slice or task directly to [auto-slice](../auto-slice/SKILL.md) and leave its PR open. For initiatives recommend [decompose](../decompose/SKILL.md) and stop.

For a feature or list in an existing conversation, **stop before making changes**. Recommend a [fresh session](../../../docs/agents/output-format.md) with the exact command. Continue here only on explicit override.

## Prepare

Read the feature, comments and every child, even for a named subset. Treat everything outside the request as read-only, including during [inline triage](../triage/SKILL.md#per-spec-triage). Triage if needed and reroute by size. Respect closed or parked work.

Build the full dependency DAG from native dependencies, `Blocked by #<N>` and the issue bodies. Older linear plans rely on GitHub sub-issue order alone. Honor that order unless the work is demonstrably independent.

- **Named subset** — require outside prerequisites to have landed. [Check](../check/SKILL.md) and build only the requested slices. Skip whole-feature planning.
- **Whole feature, missing or partial breakdown** — recommend [decompose](../decompose/SKILL.md). Offer **decompose and verify only**, **decompose, verify and implement**, or **stop**. Only the combined choice continues to implementation.
- **Whole feature, existing plan** — run check if the `<!-- decomposition-check -->` result is missing, incomplete or stale.

Refresh the DAG after plan changes. Require a verified plan and settled prototype decisions. Route meaningful product questions to [the affected interview](../grill-with-docs/SKILL.md) before resuming that work. Follow established patterns for minor details.

## Orchestrate

Continue through the requested handoff unless further progress requires the user's decision or help. Resolve failures and follow the [review loop](../../../docs/agents/review.md) for specs, slices and the feature PR. Keep independent work moving.

Resolve any [pending glossary publication](../grill-with-docs/SKILL.md#commit-the-glossary) before branching dependent work. Verify the feature's [integration branch](../../../docs/agents/README.md#integration-branches). On startup and resume, match requested slices to existing PRs across all states. For a merged PR, verify it landed and resume any unfinished [cleanup](../finish/SKILL.md#p7-final-cleanup) before scheduling work. Never infer delivery from a closed issue alone.

Give each remaining slice its own worktree and a fresh subagent to lead it. Pass the [auto-slice instructions](../auto-slice/SKILL.md), constraints and any explicit opt-outs. Leave the user's checkout undisturbed.

You and every slice lead must [delegate all implementation](../auto-slice/SKILL.md#delegate-implementation), including tests, docs, integration changes and fixes. Require independent review of each slice unless explicitly skipped. If slice leads cannot spawn subagents, arrange their implementers and reviewers yourself.

Parallelize independent work as capacity allows. Coordinate overlaps. Start dependent slices from the freshly fetched feature branch after verifying their prerequisites landed. Only for an explicit merge hold, allow preview work from verified in-scope prerequisite heads. Block affected work on failed checks or unresolved reviews.

## Land each slice

As feature lead, process each requested slice PR as soon as it passes, one merge at a time in dependency order. Do not wait for other independent slices, the combined preview or a user prompt. Honor requests to hold merges.

1. Require a clean [review-pr](../review-pr/SKILL.md) on **each slice PR** and passing [final checks](../review-pr/SKILL.md#final-checks) against the current feature base. An incomplete or skipped review cannot authorize an automatic merge.
2. Run [finish for that slice PR](../finish/SKILL.md#automatic-slice-merges) into this feature branch only. If the head or base changes, including after another slice lands, repeat the review and checks [review-pr requires](../review-pr/SKILL.md#final-checks) for the new pair before merging. Delegate repairs.
3. Verify the merge on the feature branch and closure of the slice issue. Record the PR and merge commit. Refresh the base before the next merge. Report blockers and continue independent work.

## Hand off the integrated result

Verify the [combined result](../../../docs/agents/README.md#integration-branches). Review the full diff and evidence yourself against every requested acceptance criterion and the feature goal, including after fixes.

- **Whole feature** — once all required slices land, open or update one draft PR from the feature branch to `main` with `Closes #<F>`. Reconcile an existing preview draft instead of opening a duplicate. For an explicit merge hold, use a [preview branch](../../../docs/agents/README.md#integration-branches) for that draft.
- **Every whole-feature draft** — as feature lead, run a **separate [review-pr](../review-pr/SKILL.md) on the complete feature PR** with fresh reviewers, even after every slice passed. Only an explicit feature review opt-out skips this review. Require [final checks](../review-pr/SKILL.md#final-checks) against current `main` even on opt-out. Reuse matching passes from the feature review. Leave the PR open for the user in its worktree and recommend `finish` only when ready.
- **Named subset** — preview the requested result locally. Do not open or promote a feature PR.

Keep blocked or held work visibly incomplete. Leave one running [local preview URL](../../../docs/agents/output-format.md#local-preview). Report each PR, review and checks, any part a review held back and the choice it needs, landed commits, outstanding issues and blockers. Never merge the feature to `main` or deploy.
