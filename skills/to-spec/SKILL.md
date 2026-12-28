---
name: to-spec
description: Capture the current conversation context as a spec on the project issue tracker — sized at one of initiative / feature / slice / task — with triage included. Use automatically after confirmed alignment or when the user wants to publish what's been aligned-on so far.
---

# To Spec

Synthesize the current conversation into a spec and publish it to the tracker. Do NOT interview the user — work from what you already know.

Even on direct invocation, check for an existing interview. Respect holds and [agreement and privacy](../grill-with-docs/SKILL.md#closing-the-session). Publish private work only with explicit permission for the material being shared. Permission for the spec alone excludes draft history, prototype branches and documentation pushes. Return unresolved work to the coordinator. Reuse valid confirmations on resume.

A "spec" is the generic captured artifact regardless of tier. Set size at publication and run [triage](../triage/SKILL.md#per-spec-triage) inline for branch declarations, progress tracking and readiness.

For tracker mechanics see [docs/agents/issue-tracker.md](../../../docs/agents/issue-tracker.md); for label vocabulary see [docs/agents/triage-labels.md](../../../docs/agents/triage-labels.md); for the canonical end-of-run output see [docs/agents/output-format.md](../../../docs/agents/output-format.md).

## Wayfinder handoff

For a GitHub interview, [claim the map](../../../docs/agents/issue-tracker.md#publish-a-spec) only for publication. Before publishing and again before closing, verify ownership and reread the map, all topics and the original issue. Recheck replies, holds, legacy ticket claims, artifacts and agreement on the current plan. Require every topic resolved or explicitly excluded and no unexplored scope. If work is active or agreement changes, keep the map open and the issue out of readiness. Release with the reason before waiting or returning to alignment.

When a map exists, use the original open issue or the saved result. Include `**Wayfinder map:** #<M>` in the initial spec body. Before creating, check the paginated issue list across all states for that link, including after a lost response. Repair the existing spec in place. Leave closed lifecycle issues alone. Immediately record `**Resulting spec:** #<N>` with `update-map` and the winning token. Never attach the spec to the Wayfinder map.

Without a map, publish from the confirmed plan directly. For any aligned interview, finish [authorized glossary publication](../grill-with-docs/SKILL.md#commit-the-glossary), even on a fresh checkout. Carry pending details into the spec if blocked.

## Process

1. **Ground the spec.** Read `CONTEXT.md` if present, respect ADRs in the touched area, use the project's domain glossary throughout. Sketch the major modules you'd build or modify; favor deep modules (testable in isolation, simple interface, rarely-changing).

   Reconcile the draft, original issue and all shareable resolutions, exchanges, corrections and linked evidence. Include the approval or override record and testable behavior. After compaction, trust the latest confirmed decisions over an older summary. Preserve rationale, constraints, edge cases and rejected alternatives that affect implementation. Distinguish open questions from settled decisions.

   Carry over the authorized [prototype handoff](../prototype/SKILL.md#decide-and-archive), including the user's verdict, immutable URL and SHA, how to run the winner, what must survive and what was exploratory. Keep prototype references separate from production implementation decisions. Keep private history out of the spec. If the source cannot be shared, capture only approved behavior and flag any missing evidence. Record decisions to skip prototyping.

2. **Pick a size.** State the call inline so the user can override; commit unless they push back.

   | Size              | Scope                                                                              |
   | ----------------- | ---------------------------------------------------------------------------------- |
   | `size:initiative` | Multi-feature effort. Goal/purpose document. Months.                               |
   | `size:feature`    | Cohesive unit of user-facing value spanning multiple slices. Weeks.                |
   | `size:slice`      | One demoable PR, standalone or part of a feature. Plan its steps internally. Days.  |
   | `size:task`       | Small enough to delegate through `auto-slice` in this session. Hours.               |

   Default toward the larger tier when scope is ambiguous. A mis-sized `size:task` blows up mid-execution; a mis-sized `size:feature` is fixed by `/triage`.

3. **Infer a parent.** Distinguish the issue being refined from a parent mentioned in the conversation. Keep existing parentage. For new links, consider explicit references first, ignoring `wayfinder:*` issues. When scope suggests a parent, search the appropriate size (initiative → feature → slice).

   ```bash
   gh issue list --label "size:<parent-tier>" --state open --json number,title,labels
   ```

   Confirm inferred parentage before attaching. A spec parent must be exactly one tier up. A [roadmap](../../../docs/agents/README.md#roadmaps) can group specs of any size. Flag mismatches and follow the user's direction. Preserve existing task links. Never generate task issues to break down a slice.

   Skip silently if no parent fits — orphan specs at any size are first-class.

4. **Write the body** using the template for the chosen size (see [Body templates](#body-templates)). Put a confirmed `**Part of:** #<P>` first, above any branch declaration and `**Wayfinder map:**` line, so the intended parent survives an interrupted attachment.

   **Could a fresh agent proceed using only the issue and its linked artifacts?** Fill omissions from the conversation. Make any unresolved decisions explicit for triage.

5. **Publish to the tracker.** Update the original open issue in place, including a handwritten note that turns out to be a task. Never convert a roadmap or Wayfinder artifact into a lifecycle issue. Re-read before editing and preserve metadata, dependencies, unrelated content and labels. Use `gh issue edit <N> --body-file -`. When replacing readiness on unstarted work, mark unfinished intake `needs-triage` in that edit. Preserve active work and intentional holds. Create only for new work.

   ```bash
   gh issue create \
     --title "<title>" \
     --body-file - \
     --label "size:<tier>" \
     --label "needs-triage"
   ```

   `needs-triage` is temporary while bookkeeping is pending. Save the new issue URL in any draft or map right away. On interruption, resume on this issue.

6. **Attach as a native sub-issue** when a new parent link was confirmed. Use the [sub-issue attach helper](../decompose/SKILL.md#sub-issue-attach-helper) and verify the link. For spec parents, follow the [parent lifecycle](../../../docs/agents/triage-labels.md#lifecycle-axis) and update [initiative progress](../../../docs/agents/lifecycle-initiative.md) for attached features.

   If attachment or required metadata fails, keep intake pending. Report the issue number and retry there before marking it ready.

7. **Complete triage now** using the agreed scope. Let triage own the [automatic standalone slice review](../triage/SKILL.md#standalone-slice-review). Return to an existing check and finish verification after its result. Verify the saved issue, links both ways, native relationships, size, readiness, labels, branch or progress metadata and required review. If using a map, close it only after successful verification and release the claim on completion or interruption. Report incomplete writes. Give one [handoff](../../../docs/agents/output-format.md) with issue URL, sizing rationale, agreement or override, review result, documentation status and next action. Decompose only on request.

## Body templates

### `size:initiative`

```markdown
## Outcome

The user/business outcome being chased. One paragraph. The thing that, if true a year from now, makes this initiative worth having existed.

## Problem

Why this initiative exists — the gap between today and the outcome. One or two paragraphs.

## Definition of done

The user-visible result of "shipped." NOT a checklist of features. Describe what is true in the world when the initiative closes — what someone using the system can now do, see, or rely on that they couldn't before.

## Out of scope

Explicit non-goals. One bullet per non-goal, focusing on adjacent work that would naturally creep in.

## Candidate features

One-line bullets, no issue links. Each bullet is a feature the author imagines will exist, sketched lightly enough to have a real conversation about whether the initiative is shaped right. As candidates materialize via `/to-spec` (initiative as parent) or `/decompose <I>`, bullets are removed and rows appear in the sticky `<!-- progress-comment:initiative -->` comment seeded by `/triage`.

- candidate one — one-line description
- candidate two — one-line description
```

### `size:feature`

```markdown
## Problem Statement

The problem the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A long, numbered list:

1. As an <actor>, I want a <capability>, so that <benefit>.

Cover all aspects of the feature.

## Implementation Decisions

- Modules to build or modify
- Module interfaces
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include file paths or code snippets — they go stale quickly.

## Testing Decisions

- What makes a good test for this feature (test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests

## Out of Scope

Explicit non-goals.

## Further Notes

Anything else worth capturing.
```

### `size:slice`

```markdown
## Scope

One end-to-end demoable change. Explain its contribution to the parent feature when applicable. Keep implementation steps internal to auto-slice.

## Acceptance criteria

- [ ] criterion one
- [ ] criterion two

## Out of scope

Adjacent things explicitly not in this slice.
```

### `size:task`

```markdown
## Scope

The small, self-contained change.

## Acceptance criteria

- [ ] criterion one
- [ ] criterion two

## Notes

Anything else worth surfacing — file references, prior art, sequencing constraints.
```

## Verification

Manual end-to-end checklist.

1. **Run `/to-spec` from a real alignment context.** The skill synthesizes without interviewing. The size call appears in the conversation before publish.
2. **Inspect the published issue.** The body matches the tier template and captures the whole agreement. Existing notes keep their issue number. Check one `size:*` label, no new `type:*` labels, inline triage and any required branch or progress metadata.
3. **Parent inferred case.** Body's first line is `**Part of:** #<P>` (case-sensitive). `gh issue view <P>` lists the new spec in its Sub-issues panel.
4. **No parent case.** Body has no `**Part of:**` line. The spec is a top-level entry.
5. **Output format.** Three-block template with the next action for the actual size and readiness.

If any step surfaces drift, fix the skill in a follow-up — the skill is the source of truth.
