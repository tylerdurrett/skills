---
name: auto-slice
description: Implements one GitHub slice or task through a reviewed PR. Use when invoked directly or delegated by auto-feature.
disable-model-invocation: true
---

## Orchestrate

As lead, read the full issue, comments and relevant parent decisions. Treat a [roadmap](../../../docs/agents/README.md#roadmaps) parent as context only. Keep every acceptance criterion in view through handoff. If unsized or labeled `needs-triage`, run [triage](../triage/SKILL.md#per-spec-triage) inline, delegating when possible, and follow its outcome.

- `size:task` — stay in this session. One implementation subagent can handle the whole task.
- `size:slice` — strongly recommend a [fresh session](../../../docs/agents/output-format.md) for a direct request mid-conversation. Plan steps internally. Never create task issues.
- Larger issue — recommend the [next step for its size](../../../docs/agents/output-format.md) and stop.

## Delegate implementation

Leads plan, assign, integrate, verify and manage PRs. They never make implementation edits. Assign every change to an implementation subagent, including code, tests, docs, conflict resolution and fixes during integration, review or final checks. A review opt-out skips only independent review.

Give each implementer the outcome, why it matters, constraints and required checks. In a regular progress update, say which subagent owns each part. Implementers make their assigned edits themselves and return the diff and test evidence.

Use separate worktrees for concurrent edits. Reuse implementers while their knowledge helps. Around 200k context tokens, consider a fresh agent for the next distinct piece. Queue work when capacity is limited. If nested delegation is unavailable, have the parent arrange implementers and reviewers. Report a blocker if delegation remains unavailable.

## Build and review

Require ready or active work and satisfied prerequisites. Resolve or [recheck](../check/SKILL.md) any parent plan blockers affecting this slice before building. Inspect and, when useful, run linked prototype winners. Route meaningful unresolved design decisions to [the affected interview](../grill-with-docs/SKILL.md) before resuming.

Before branching from the remote base, check the issue and resolve any [pending glossary publication](../grill-with-docs/SKILL.md#commit-the-glossary) affecting this work. Resume or start work on the [issue branch](../../../docs/agents/README.md#integration-branches).

In the plan, name the slice's hard parts: people or tabs writing at once, saving and lost answers, what a page has open, ways back. Before building one, write its design as rules in a page or less and have a fresh reviewer read it. Before the first review round, have its builder run random orders of a person's steps against it and fix what that finds.

For legacy task children, inspect their PRs and build only what remains. Account for delivered and active work. Recommend resolving any blocking child before finishing the slice.

Have implementers include required docs and run focused tests per project instructions, including specs that exercise changed shared paths. Review their changes and evidence before integrating. Have one fresh, independent reviewer check each piece as it's handed back, and its [serious](../../../docs/agents/review.md#serious-or-minor-by-harm) findings fixed before you integrate it. This comes before review-pr and isn't one of its rounds. A task or very small slice built as one piece needs only review-pr. When handing off, point the next agent to the work and summarize what's verified and what's left.

Run the available typecheck and focused unit tests on the draft commit, reusing matching passes. Reserve full suites for final checks. Open one draft PR against the issue's integration base with `Closes #<N>`, or update the existing PR. Replace `ready-for-agent` with `in-progress`.

Run [review-pr](../review-pr/SKILL.md) automatically unless explicitly skipped. In its first round, have independent agents exercise each changed flow against the issue and integrated diff. Check correctness, regressions, and opportunities to simplify. Use the owner's test results to choose fresh probes where a passing test could miss a defect.

Send the findings [the loop](../../../docs/agents/review.md) has you fix, and failed checks, back to implementers. Verify the affected behavior.

## Hand off one PR

As lead, review the complete integrated diff and evidence against every acceptance criterion and the parent goal. Honor issue-specific prototype, visual, keyboard, and cross-browser checks. Require the lead’s [final checks](../review-pr/SKILL.md#final-checks) even on review opt-out. Reuse matching passes from review-pr and run only missing or invalidated checks.

Keep the PR in draft until checks pass, serious findings are resolved and the final revision has a clean review or explicit opt-out. The slice lead never merges.

Under auto-feature, immediately return the PR, reviewed base and head SHAs, review-pr result, check evidence and blockers to the [feature lead](../auto-feature/SKILL.md#land-each-slice) for landing. A skipped review leaves the PR open.

Otherwise leave the PR open on its branch in its own worktree, with a running [local preview URL](../../../docs/agents/output-format.md#local-preview). Summarize what works, verification and remaining limitations. Recommend finish only when ready.

## The Big Picture

Stay aware of the project goals, roadmap, existing work and milestone. Work through the issue until it meets those goals or report a concrete blocker. You may clarify minor spec details as you learn more. Consult the user before changing scope or product behavior.
