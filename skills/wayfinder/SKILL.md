---
name: wayfinder
description: Keeps a resumable GitHub map of topics, decisions and open questions. Use for GitHub-backed project interviews of any size, explicit decision maps and requested handoffs.
---

For project interviews, follow [grill-with-docs](../grill-with-docs/SKILL.md#incremental-capture) for storage, privacy and approval. Use this workflow for GitHub records only. A standalone map can aim at a single decision without a spec. Name that destination up front and stop there. One coordinator writes to GitHub. Workers return findings and links. Keep implementation separate.

## Find the discussion

Identify the interviewer with `gh api user --jq .login`. New interviews start solo. On resume, honor the recorded owner and any active handoffs. Attribute direct GitHub replies to their authors. Resolve uncertain identity before crediting a decision. For a [queue survey](../triage/SKILL.md#modes), return the findings without writing.

Use [Wayfinding operations](../../../docs/agents/issue-tracker.md#wayfinding-operations) to find maps by topic, linked issue, participants and recent activity. Follow a ticket to its parent. Resume a clear match, offering a short choice by name if several fit. Check the original issue and links before creating anything. For a new decision on the same open work, reopen its completed map.

Read the map, its latest comments, children, assignees and blockers. Check actual activity against the summary, including direct human replies. Load the relevant exchanges and prerequisites in chronological sections, paging back as needed. Refresh stale summaries on the next write. Briefly explain changes and resume this person’s own work or an [active handoff](#hand-off-and-continue).

## Keep a readable map

Start one `wayfinder:map` per GitHub interview, even for a small change. List maps before and after creation, including on retry. If two sessions started the same discussion, keep the earliest map, preserve and link both contributions and retire the duplicate. Link by title.

- State the goal, scope, interview owner, original issue and any standing notes. Track unexplored areas and exclusions with reasons.
- Index decisions with a one-line summary linking to their source. Show each person's next actions, blockers, pending reviews, current plan and confirmations. Add the resulting spec as soon as known.
- Make each coherent topic a native child with a link back to the map. Keep related questions together. Split when ownership or prerequisites differ and wire native blockers. Add topics as they become clear.

Use only the matching Wayfinder label. Default to `wayfinder:grilling`. Delegate `wayfinder:research` to a [research](../research/SKILL.md) worker. Use `wayfinder:prototype` for an experiment awaiting a human verdict. A `wayfinder:task` performs only a prerequisite needed to decide, with a checklist for any human action.

## Work through the map

1. Choose an eligible topic for this person, honoring a named request and prerequisites first. Refresh the map and topic before asking or writing. Reuse existing questions. Work without claims, even on the same topic. Yield to active publication. Only [to-spec](../to-spec/SKILL.md#wayfinder-handoff) claims the map.
2. **Append each exchange before moving on.** On the topic record the exact question, why it matters, options and recommendation before asking. Link the response to its prompt. Save the person’s shareable words, clarifications, evidence, constraints, reasoning, decision, dependencies and follow-up. Attribute each speaker and time. Link existing replies. Accept clear ordinary answers in context. Clarify ambiguity. Keep suggestions and unanswered prompts distinct from decisions.
3. If the discussion changed, reread and preserve both contributions. Link duplicate questions and answers. On a conflict, show the competing positions and consequences. Reopen the affected choice and flag dependent decisions, documentation and reviews for reconsideration. Link what supersedes earlier exchanges. Keep unrelated progress.
4. Recheck replies and record the resolution or explicit exclusion and reason before closing a ticket. Update assignments, links and summaries. Merge into the latest map with `update-map` and verify the result. After each change or resume, revisit newly unblocked work. For a project interview return to [the coordinator](../grill-with-docs/SKILL.md#closing-the-session) to assess readiness. Close a standalone map when its destination is reached.

## Hand off and continue

Only involve others on an explicit request or under an existing repository agreement. Otherwise continue solo without looking up collaborators or suggesting a handoff.

For a request, resolve the intended GitHub login and [verify eligibility](https://docs.github.com/en/rest/issues/assignees#check-if-a-user-can-be-assigned-to-a-issue) on the target issue with `gh api "repos/{owner}/{repo}/issues/<N>/assignees/<login>"`. Ask if the name or role is ambiguous. If unavailable, report it and leave the work with its owner. Never infer availability, authority or an active request from access or assignment.

For recordings, use `video-feedback` when installed. Keep feedback separate from requests for action.

Record the request on the topic (on the map for a plan). Name the recipient, scope and who decides. Include the exact prompt, recommendation, context, dependencies and version. Link the request from the map and assign only that work. Verify assignment. Link replies, withdrawals and replacements to the original request. Check its status before acting.

| Request | What to do |
| --- | --- |
| Ask for an answer or advice | Record the reply and return the decision to the requester. |
| Delegate the call | The named delegate decides that question. |
| Request agreement | Track each required person's response to the same proposal. |
| Review a prototype | Pin the requested commit and variant or scenario. |
| Pass the rest | Transfer the remaining interview with its resume point, blockers and existing commitments. Transfer final approval only if specified. |

Continue one question at a time across independent topics until asked to pause or nothing eligible remains. At a pause, link what’s settled, what’s blocked and where to resume.
