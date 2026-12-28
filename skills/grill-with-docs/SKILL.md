---
name: grill-with-docs
description: Coordinates a project interview through the agreed spec. Use when someone wants to design, scope or refine functionality, talk through an issue, test a plan against project decisions or pick up another person’s discussion.
---

Clarify uncertain intent or target before writing. Answer factual questions directly. Route status to [triage](../triage/SKILL.md#modes). Leave implementation of settled work with its existing workflow.

## Incremental capture

Coordinate one interview, including nested calls. You own tracker updates and closeout. [Grilling](../grilling/SKILL.md) asks one decision at a time with a recommendation and reasoning. Look up facts in the [domain docs](../../../docs/agents/domain.md), code and other evidence first.

Read the [project interview setting](../../../docs/agents/README.md#project-interviews). Storage and participation are independent. **Start solo.** The interviewer decides and confirms the plan. Never look for collaborators, propose a handoff or require another reviewer unless the user requests involvement or the project explicitly configures it. Then use [Wayfinder handoffs](../wayfinder/SKILL.md#hand-off-and-continue) within that scope.

- **GitHub.** Use [Wayfinder](../wayfinder/SKILL.md) for every project interview, regardless of size. Find or create one map. Save each question and answer on its topic before continuing. Keep related questions together.
- **Local or unconfigured.** Keep the same history, prototypes and reviews in local drafts through alignment. Publish the confirmed spec without the working conversation. An explicit request to use or resume a GitHub map selects GitHub for that interview. A request to share one item authorizes only that item. Keep the rest of the draft local.
- **Explicitly private.** Always overrides repository defaults. Make no shared writes, including issue updates, prototype pushes, documentation or spec publication. Keep work local even after confirmation. Only share material explicitly authorized later.
- **Existing issue.** Read its full body and comments. For an idea from a [roadmap](../../../docs/agents/README.md#roadmaps), keep the roadmap intact and capture the work separately. Only in GitHub mode, link the map and original open issue both ways and keep confirmed decisions current there. Preserve metadata, native links, unrelated content and holds. On authorized tracker writes use `needs-grilling` for unresolved design on unstarted work. Record blockers while preserving active `in-progress`. Leave closed specs untouched.

For local records use a path verified with `git check-ignore` or outside the checkout. Give the author the path. On resume, reread the saved record. Capture proposed glossary entries and qualifying ADRs through [domain-modeling](../domain-modeling/SKILL.md) as decisions settle. Exclude credentials, private material, live customer data, internal instructions and unrelated chat from GitHub. Use synthetic examples.

### Prototype decision

Recommend a [prototype](../prototype/SKILL.md) for all but the simplest UI changes and whenever trying a workflow or state model would help. Revisit before finalizing. Normally review the prototype near the end of the interview, once the main product decisions are clear. Try it earlier if that would unblock a decision. Record the question and reason to proceed or skip. Delegate accepted experiments and capture the runnable reference and each review on the topic or in the draft.

## Closing the session

Reassess after every material answer, handoff, review, approval or resume. Route remaining questions, conflicts, facts, dependencies and experiments. Explore every in-scope area and record a resolution or explicit exclusion with reasons for every ticket. An empty queue or a prototype verdict alone cannot establish agreement.

Present the whole plan with scope, exclusions, trade-offs, prototype verdicts or skips and changes since the last review. On GitHub, save each version as a dated map comment. Link the version and its confirmations from the map. Recommend writing the spec and ask only for missing confirmation.

The original interviewer confirms the plan unless that authority was explicitly delegated or configured. Apply any requested joint approval only to its named scope and version. Advice grants no approval authority. Record explicit exceptions only where project rules allow, including who authorized what and when. Preserve dissent. Never count silence as agreement. Revisit only decisions and approvals affected by material changes.

Stop at the decision for standalone discussions. Respect publication holds. For private work wait for explicit authorization. **Once aligned and cleared for publication, run [to-spec](../to-spec/SKILL.md) with inline triage in this turn.** Resume interrupted publication without repeat approval. Return to any interrupted planning or review after verification.

### Commit the glossary

Respect publication holds. For private work require explicit permission covering the changes, even after confirmation. Otherwise publish only this interview’s confirmed glossary changes on alignment unless declined. Include authorized ADRs. Reconcile the recorded wording against current domain docs. Verify fetch and push URLs for `origin` and fetch the [integration baseline](../../../docs/agents/README.md#integration-branches) on the remote branch carrying this work, otherwise `main`. Check for an earlier successful push or pending commit first.

Use a clean detached worktree at that verified remote tip. Apply and commit only the authorized changes. Preserve unrelated commits, edits and staging even on local `main`. Verify the outgoing diff and fast-forward `git push origin HEAD:refs/heads/<branch>`. Fetch and verify inclusion. Never force. On overlap, uncertainty or failure, continue with the spec and record the pending wording, branch, commit if known and blocker there so another session can finish. Verify and update the issue before dependent implementation.
