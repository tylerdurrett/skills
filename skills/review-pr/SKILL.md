---
name: review-pr
description: Reviews and repairs a pull request before merge. Use when asked to review a PR by number, URL or current branch, or automatically at the end of auto-slice and auto-feature.
---

# Review a PR

Resolve one open PR. Read its linked specs, discussion, project standards, CI and test evidence. Pin the base and head commits. As lead, review the entire diff and evidence against every acceptance criterion, including interactions across slices on a feature PR.

Follow the [independent review loop](../../../docs/agents/review.md). Split these concerns among fresh subagents each round, combining roles on small changes.

- **Correctness** — exercise changed flows against acceptance criteria, edge cases and regressions.
- **Quality** — check maintainability, duplication, unnecessary complexity and project conventions.
- **Security** — verify compliance with authentication, authorization, data handling and secret management requirements.
- **Cloud cost** — trace billable work per request, retry and scheduled run. Check bounds on queries, API calls, fan-out and storage growth. Quantify material risks where possible and flag unknowns.
- **Testing** — use existing results to choose fresh probes for gaps, shared paths and brittle assertions.

For read-only requests or unavailable write access, return findings without changing the branch or PR. Otherwise [delegate every fix](../auto-slice/SKILL.md#delegate-implementation) to an implementation subagent on the PR branch, even for a standalone review. Never merge.

Under auto-feature, review only the assigned PR. A slice review targets the feature branch. For a full run the feature lead invokes this skill separately on the complete feature PR against `main`, using fresh reviewers. Slice reviews cannot satisfy the feature review.

During slice review, delegate fixes on that slice PR. During feature review, route defects to the owning open slice PR if any. For already merged slices or integration defects, delegate fixes on the feature PR head. Keep merged PRs closed and report blockers outside the requested scope.

Verify and push the fixes, refresh any affected dependents and preview, then retest and repeat independent review on each changed diff.

## Final checks

Run available typecheck and unit tests on the final PR commit and proposed merge of the current base and head. Reuse passing results for identical trees. For slices and features, the lead runs the full browser suite once on the combined result, last after fixes, when available. Follow project policy for failures. Report failed or unavailable checks.

If either SHA changes, repeat independent review and final checks for the new pair. Record both SHAs, review status, verification and remaining risks in the PR description, preserving existing content. Mark explicit opt-outs as skipped. Return results to the caller or [recommend the next step](../../../docs/agents/output-format.md).
