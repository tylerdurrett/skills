---
name: auto-slice
description: Run a GitHub slice or task through implementation, independent review, and one PR. Use when the user invokes /auto-slice.
disable-model-invocation: true
---

## Orchestrate

Act as the orchestrator. Own the issue from its acceptance criteria through to one PR. Use the issue and relevant parent decisions as the brief. If the issue has `needs-triage`, delegate `/triage` first and follow its outcome.

Prefer delegating implementation so you can keep the whole issue in view. Give each agent a clear outcome, why it matters, and the decisions that constrain it. Reuse an agent while its knowledge helps. Parallelize or get second opinions when it is sensible. If subagent context usage is visible, roughly 200k tokens is a cue to consider a fresh agent for the next distinct piece so an individual agent's context doesn't get excessively large. Use separate worktrees for concurrent edits. You own the correctness and maintainability of the integrated change.

## Build and review

Follow the project's testing instructions and share them with implementers. Run focused tests while building, including specs that exercise changed shared paths. Include required docs with the change. When handing off, point the next agent to the work and summarize what's verified and what's left.

Have an independent agent review the integrated diff against the issue and exercise each changed flow. Check correctness, regressions, and opportunities to simplify. Use the owner's test results to choose fresh probes where a passing test could miss a defect. Honor issue-specific prototype, visual, keyboard, and cross-browser checks.

Resolve substantive findings and verify the affected behavior. Fold minor wording and style edits into an existing fix when worthwhile.

## Hand off one PR

Confirm the integrated result meets every acceptance criterion and supports the parent goal. Run the project's available typecheck and unit tests on the PR commit, reusing passing results for that commit. For a slice in a project with a browser suite, the lead runs the full suite once after review fixes, last before the PR. Follow the testing policy for failures.

Open one PR against the issue's integration base. Summarize what works, the verification, and any remaining limitations. Leave the user on the PR branch for review.

## The Big Picture

Make sure that you're aware of the larger project goals and/or roadmap, the existing work that's been done, and the goals of this milestone or larger set of work and of this issue specifically. Keep working on this until it works perfectly, and if you need to make any minor spec changes based on new findings to keep the issue in line with our goals, you may do so.
