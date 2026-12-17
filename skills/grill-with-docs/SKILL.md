---
name: grill-with-docs
description: Grilling session that challenges your plan against the existing domain model, sharpens terminology, and updates documentation (CONTEXT.md, ADRs) inline as decisions crystallise. Use when user wants to stress-test a plan against their project's language and documented decisions, talk through a GitHub note, or be interviewed until aligned.
---

<what-to-do>

Use `/grilling` as the one-question-at-a-time interview primitive and `/domain-modeling` as the active documentation discipline. Interview me about every aspect of this technical plan until we reach shared understanding, resolving dependent decisions in order and recommending an answer to each question.

Explore the codebase for facts before asking. Keep implementation and final publication on hold until the user confirms shared understanding. Capture confirmed terms and qualifying decisions inline through [domain-modeling](../domain-modeling/SKILL.md).

</what-to-do>

<supporting-info>

## Incremental capture

**Save each confirmed decision before asking the next question.** Long sessions can lose context. Record decisions while fresh, including rationale, constraints, significant rejected alternatives and prototype feedback. Revise superseded answers and keep open questions distinct. After compaction or a restart, reread the saved record before continuing.

Before the first `CONTEXT.md` edit, note the interview worktree, branch, HEAD and existing changes to the file, including staged and untracked work. Preserve those edits. If wording overlaps, keep your proposal in a local draft until resolved. Track your edits locally across pauses and restarts. Keep the glossary in the interview worktree, even while prototyping elsewhere.

### Grilling an existing lifecycle spec

For an existing GitHub note or spec, even when named conversationally, fetch its full body, comments, state and labels. Route `wayfinder:*` to [Wayfinder](../wayfinder/SKILL.md) and leave closed issues untouched. Grill the unresolved decisions and enrich that same open issue as each answer resolves. Preserve leading metadata anchors and unrelated body content. Never publish a duplicate spec.

Reread before each edit and verify the update. If a write fails, tell the user and save pending changes in a local draft for retry on that same issue. Keep unaligned work out of `ready-for-agent`. Clear `needs-grilling` only after shared understanding is confirmed.

### Freeform ideas

Update a topic-specific local draft as answers arrive. Use a git-ignored path such as `tmp/spec-<topic>.md` after verifying it with `git check-ignore`, or keep the draft outside the checkout. Share its path early and include it in handoffs. Wait for confirmed alignment before creating a GitHub issue.

### Prototype decision

Before closing, recommend a [prototype](../prototype/SKILL.md) for all but the simplest UI changes and when trying a workflow or state model would clarify it. If accepted, delegate the experiment. Save the user's verdict immediately and the [runnable handoff](../prototype/SKILL.md#decide-and-archive) as soon as available. Resolve any new questions before finalizing.

## Closing the session

Wait for confirmation of the whole plan. A single answer or prototype verdict alone doesn't confirm it. Reconcile the saved record with the conversation, [commit and publish the glossary](#commit-the-glossary) and automatically run [to-spec](../to-spec/SKILL.md) in this session. Continue with the spec even if the commit or push is blocked. Verify the original issue was updated or the new one created, including inline triage.

### Commit the glossary

After plan confirmation, commit and push automatically unless the user opts out. On retry, check the interview record and branch history even if `CONTEXT.md` is clean. Skip if this interview has neither glossary edits nor a pending commit.

1. Recheck Git status in the original worktree and branch (`main` by default or an existing branch carrying this work). Pause on detached HEAD, an unrelated, prototype or preview branch, a merge, rebase, conflict or uncertain ownership.
2. Reuse a pending commit. Otherwise compare staged and unstaged edits with the starting state. If the entire `CONTEXT.md` change belongs to the interview, use `git commit --only -m "<describe the decision>" -- CONTEXT.md` (stage a new file first). For mixed edits, commit only separable interview hunks. Preserve all other edits and staging. Pause on overlap. Verify the committed diff and remaining status. Save the branch and commit ID locally.
3. Verify all `origin` fetch and push URLs point to the project's repository. Check the exact remote branch and fetch it if present. Publication is complete if it contains the saved push tip (initially the glossary commit).
4. On `main`, publish **all local commits together** through the current `main` tip to `origin/main`, including unrelated commits. On a work branch, target the same branch on `origin` only if all outgoing commits belong to this work. For a new remote work branch, confirm absence with `git ls-remote` and check those commits against the freshly fetched [integration base](../../../docs/agents/README.md#integration-branches).
5. Verify the current branch tip includes the saved tip and fast-forwards any existing destination. Save the current tip before running `git push origin <tip>:refs/heads/<branch>`. Fetch again and verify the remote branch contains that tip.

Keep publication pending on uncertainty, missing `origin/main`, divergence, branch protection or a failed check or push. Never switch branches, merge, rebase or force-push. Report the branch, commit ID, publication status, remaining glossary edits and next step.

</supporting-info>
