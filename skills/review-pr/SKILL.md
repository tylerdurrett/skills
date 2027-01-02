---
name: review-pr
description: Reviews and repairs a pull request before merge. Use when asked to review a PR by number, URL or current branch, or automatically at the end of auto-slice and auto-feature.
---

# Review a PR

Resolve one open PR. Read its linked specs, discussion, project standards, CI and test evidence. Pin the base and head commits. As lead, review the entire diff and evidence against every acceptance criterion, including interactions across slices on a feature PR.

Follow the [independent review loop](../../../docs/agents/review.md). Split these concerns among the first round's subagents, combining roles on small changes.

- **Correctness** — exercise changed flows against acceptance criteria, edge cases and regressions.
- **Quality and simplification** — check maintainability, duplication, unnecessary complexity and project conventions. Look for opportunities to reuse existing abstractions or introduce shared ones where they meaningfully simplify the codebase. Consider related code beyond the immediate diff when a small, behavior-preserving refactor would improve consistency. Avoid speculative abstractions and large unrelated refactors. Flag larger opportunities for separate work.
- **Security** — verify compliance with authentication, authorization, data handling and secret management requirements.
- **Cloud cost** — trace billable work per request, retry and scheduled run. Check bounds on queries, API calls, fan-out and storage growth. Quantify material risks where possible and flag unknowns.
- **Testing** — use existing results to choose fresh probes for gaps, shared paths and brittle assertions.

For read-only requests or unavailable write access, return findings without changing the branch or PR. Otherwise [delegate every fix](../auto-slice/SKILL.md#delegate-implementation) to an implementation subagent on the PR branch, even for a standalone review. Never merge.

Under auto-feature, review only the assigned PR. A slice review targets the feature branch. For a full run the feature lead invokes this skill separately on the complete feature PR against `main`, using fresh reviewers. Reviews of a slice's pieces cannot satisfy the slice review, nor slice reviews the feature review.

During slice review, delegate fixes on that slice PR. During feature review, route defects to the owning open slice PR if any. For already merged slices or integration defects, delegate fixes on the feature PR head. Keep merged PRs closed and report blockers outside the requested scope.

During review and repairs, use focused tests for changed behavior and affected callers. Verify and push the fixes, refresh any affected dependents and preview, then retest those paths and have the fixes reviewed as the loop requires.

## Final checks

Only the lead runs full suites, after review fixes or an explicit opt-out. Use the project’s available checks and testing policy. Typecheck the final PR commit and proposed merge. If their trees differ, run affected unit tests on the PR commit. Run the full unit suite once on the proposed merge for each task, slice and combined feature PR. For slices and features, run the full browser suite on that merge once, last. Report failed or unavailable checks.

Coordinate with the caller to avoid duplicate runs. If either SHA changes, repeat final checks for the new pair, and independent review as the loop requires. If only the head changed, run the full browser suite again only as project policy says. Reuse passing results only for identical trees, commands and environments. Record both SHAs, review status, verification and remaining risks in the PR description, preserving existing content. Mark explicit opt-outs as skipped. Return results to the caller or [recommend the next step](../../../docs/agents/output-format.md).
