---
name: check
description: Checks and repairs GitHub specs and decompositions with independent reviewers. Use after decomposition, when triage prepares a standalone slice for readiness, or on request.
---

# Check

Review coverage, scope, codebase grounding, sizing and sequencing, then resolve confirmed problems on the [tracker](../../../docs/agents/issue-tracker.md). The lead owns the edits. Reviewers work read-only. Honor requests for a read-only check throughout, including triage, labels and comments.

## When to use

- Automatically after decompose publishes or refreshes a breakdown.
- Automatically from [standalone slice triage](../triage/SKILL.md#standalone-slice-review) before readiness. Use slice mode on the saved issue.
- After the maintainer hand-edits a spec body or a child body in a way that might have shifted coverage or scope.
- On a slice or task for a focused review before implementation. Check a named subset as individual slices and keep edits within that subset.

## Input

Accept `#<N>`, a bare number, or a full GitHub issue URL. Verify the [tracker repository](../../../docs/agents/issue-tracker.md) before reducing any issue, parent or child URL to a number. Fetch the spec with

```bash
gh issue view <N> --json number,title,body,labels,state,comments
```

Read the body and every comment before doing anything else.
Include parent decisions and prototype verdicts. Verify the required behavior, allowing production implementation choices to differ from a prototype.

### Mode dispatch

The spec's size label picks the mode:

| Size label        | Mode       | Checks performed                                                                                  |
| ----------------- | ---------- | ------------------------------------------------------------------------------------------------- |
| `size:initiative` | initiative | DoD coverage + out-of-scope drift against feature children                                        |
| `size:feature`    | feature    | User-stories coverage + out-of-scope drift against slice children                                 |
| `size:slice`      | slice      | Acceptance criteria, exclusions, codebase grounding, one-PR sizing and sequencing                  |
| `size:task`       | task       | Codebase grounding + AC sanity-check, plus lightweight sibling-context checks if a parent exists  |

### Refusal paths

Apply [inline triage](../triage/SKILL.md#per-spec-triage) for missing size or sections on an open spec. Skip writes in read-only mode. Stop and explain if any of these prevent a reliable review.

- **Missing issue.** `gh issue view` errored (404, network, auth). Surface the error verbatim and exit.
- **Closed spec.** `state` is `CLOSED`. Exit.
- **Invalid input.** Require an open spec on the tracker. Reject a branch, file path, PR URL, roadmap or Wayfinder ticket before inline triage.
- **Missing size or coverage section.** If evidence cannot fill the gap, name what is missing and request the needed information or decision. Never pass an incomplete spec.

| Mode       | Required body section          |
| ---------- | ------------------------------ |
| initiative | `## Definition of done`        |
| feature    | `## User Stories`              |
| slice      | `## Acceptance criteria`       |
| task       | `## Acceptance criteria`       |

### Soft skip

If `## Out of Scope` or `## Out of scope` is absent, continue the coverage review. Report the skipped exclusion check where applicable. Required missing sections still block readiness.

## Fetching children

For an initiative or feature, read direct children in native order. For a slice or task with a spec parent, read the parent and relevant siblings. A verified [roadmap](../../../docs/agents/README.md#roadmaps) parent supplies context only. Review its direct children as standalone work, without inferring a branch, sibling dependencies or build order from the roadmap. Include any legacy task children of a slice. Set `parent` to the issue number whose children you’re reading.

```bash
gh api --paginate "repos/{owner}/{repo}/issues/$parent/sub_issues"
```

Read each child body and any decisions in comments. Keep closed children in scope for coverage and sequencing. Skip sizing and edits on closed work. Credit closed work only when actually delivered.

Carry forward unresolved publication errors. In a full writable decomposition review, retry incomplete children by number through [Publish children](../decompose/SKILL.md#publish-children) before counting gaps. Leave failed publications at `needs-triage`. If an initiative or feature has no breakdown, recommend [decompose](../decompose/SKILL.md) first and stop.

## Independent review

Follow the [review loop](../../../docs/agents/review.md). In the first round, give the current issues to at least two fresh subagents in parallel. Each reviews the whole scope independently and looks for counterexamples. Ask one to focus on coverage and exclusions, another on feasibility and dependency order. Reviewers apply the relevant checks below directly without delegating or invoking this skill again.

For full feature plans, apply the slice checks to each open slice. Ground concrete code claims at the slice level. For initiatives, review outcomes and dependencies without requiring a finished design for each feature.

## Initiative mode (`size:initiative`)

Audit feature children against the initiative's `## Definition of done` and `## Out of scope` sections.

### Forward check: Definition-of-done coverage

For each distinct outcome described in `## Definition of done`:

- **Covered.** Some open or closed feature child's body delivers the outcome. The match is semantic; initiatives describe outcomes in user-visible terms, not feature names, so judge by reading the child body. No finding.
- **Uncovered.** No feature child appears to deliver this outcome. Severity `blocker`. The initiative promised the outcome and the decomposition doesn't.
- **Partially covered.** A child references the area but its body doesn't fully deliver the outcome. Severity `concern`. Cite the child's URL plus a one-line note on what's missing.

`## Outcome` and `## Problem` provide context for understanding the DoD but are not themselves audited. `## Candidate features` is a soft pointer for the maintainer, not a contract.

### Negative check: out-of-scope drift

For each item in `## Out of scope`, flag any feature child whose body appears to scope in excluded work. Severity normally `concern`; promote to `blocker` only on unambiguous contradictions.

## Feature mode (`size:feature`)

Audit slice children against the feature's `## User Stories` and `## Out of Scope` sections.

### Forward check: user-story coverage

For each numbered story in `## User Stories`:

- **Covered.** Some open or closed slice child's body delivers the story's actor + capability + benefit triple. Match by substance, not by lexical keywords. No finding.
- **Uncovered.** No slice child delivers this story. Severity `blocker`.
- **Partially / ambiguously covered.** A child references the story's area but its body doesn't fully cover the triple. Common shapes: different actor, half the capability, ACs that stop short of the benefit. Severity `concern`. Cite the child's URL plus a one-line note on what's missing.

Children are not required to literally cite story numbers. When in doubt, prefer `concern` over silently calling something covered.

### Negative check: out-of-scope drift

For each item in `## Out of Scope`, flag any slice child whose body appears to scope in excluded work. Severity normally `concern`; promote to `blocker` only on unambiguous contradictions.

## Slice mode (`size:slice`)

Skip inapplicable checks. Slices plan implementation steps internally and never require task issues.

If an agent brief comment exists on the slice (rescue layer from a thin-body `/triage` run, per [triage/AGENT-BRIEF.md](../triage/AGENT-BRIEF.md)), read it for additional context. The slice body remains the canonical contract; the brief is not a third source of truth.

### 1. AC coverage and out-of-scope drift

Trace each promised behavior to testable `## Acceptance criteria`, including prototype decisions and the slice’s part of the parent stories. Missing coverage is a `blocker`. Account for delivered and pending legacy tasks, leaving remaining criteria to the slice PR. Flag partial coverage, contradictory sibling criteria and unintentional duplication as `concern`.

Flag acceptance criteria or legacy task children that pull in excluded behavior. Severity normally `concern`; promote to `blocker` only on unambiguous contradictions.

### 2. Codebase grounding

The highest-value check. Every concrete claim about existing code in the slice body or any child body is a potential hallucination. Read the cited code and verify the claim holds.

#### Establish the baseline ref first

Before grounding any code assertion, establish WHICH branch's code the spec builds on and inspect FILE CONTENTS AT THAT REF — not the ambient working tree. The working tree's current branch is NOT a safe proxy for the spec's baseline: it is often on `main`, which lacks in-flight feature code, so a file or symbol that is absent there may be fully present on the branch the slice actually builds on.

At each level verify the native parent against `**Part of:** #<P>`. Use the verified native parent even if the body line is missing. Flag conflicting parents, a declared but unattached parent or a failed lookup as blockers. Never guess a parent or fall back to `main` on a lookup error. Stop the branch search before any verified roadmap parent.

Pick the baseline ref in this order:

1. The spec body's `**Integration Branch:**` line (e.g. `slice/issue-207-path-simplification`) — use it IF it exists on origin.
2. If the spec's own integration branch does NOT exist yet (slice not started — common when auditing right after `/decompose`), fall back to the PARENT's. Read the verified parent's body with `gh issue view <P>` and use ITS `**Integration Branch:**`. Walk up the parent chain until you find a branch that exists on origin.
3. Ultimate fallback, only if nothing in the chain exists on origin: the repo default branch (`main`).

`git fetch` the chosen ref, then read contents at it — `git show <ref>:path/to/file.ts` — for every grounding check below. Absence of a file or symbol in the working tree must NEVER be reported as "doesn't exist / hallucinated" without first confirming absence against the established baseline ref.

Pin the fetched commit for each issue. If origin cannot be reached or the fetch fails, report the check as incomplete. A failed lookup is no evidence of absence.

> Cautionary example (the #207 false halt): a check ran against the ambient working tree, which was on `main`. `main` lacked the in-flight feature's `outlineScene.ts`, so the check reported the file and a dependency as hallucinated — both were real on the feature's integration branch, which was never fetched. Establishing the baseline ref first is what prevents this.

For every concrete assertion the slice or a child makes about existing code ("the API client at `packages/.../stripe-client.ts` exposes a rate-limited fetch", "`resolveCheckoutUrl` returns `{ url, expiresAt }`", "`orders.primary_payment_method_id` already exists with `ON DELETE SET NULL`"), open the cited file at the baseline ref and confirm. Don't just check the file exists; check the **claim** about the file.

**Citations must be grounded in content actually read.** Do not emit a `file:line → <specific claim>` (or a claim about a specific call or symbol) unless you opened that path at the established baseline ref and the cited line or symbol is really there — quote or paraphrase the line you actually read. A finding asserting a symbol or call is ABSENT must state which ref was inspected to conclude absence. Reconstructed, inferred, or merely plausible citations are banned; a precise `file:line` claim that was never read is a fabrication, not a finding.

Watch especially for:

- **Hallucinated APIs.** Functions, methods, or modules named that don't exist, or exist with a different signature than the body implies.
- **Wrong assumptions about behavior.** The body says module X does Y; reading the code shows it does Z. Common with "the existing helper handles caching/auth/rate-limiting" claims.
- **Stale schema claims.** Column names, enum values, FK behaviors, RLS policies asserted to exist or behave a certain way. Check the project's schema directory against each claim.
- **External-API hallucinations.** Bodies touching third-party SDKs (Stripe, Supabase, AWS, Trigger.dev) sometimes invent endpoints or method names. Sanity-check against the SDK actually installed.
- **"Existing pattern" claims.** "Reuse the existing X pattern from Y". Open Y and confirm the pattern is there and shaped the way the body thinks.

When in doubt, read the file.

### 3. Sizing and verification

Check whether a slice fits one coherent, independently demoable PR. For any open legacy task children, also apply [task mode](#task-mode-sizetask). Never generate task issues from a slice.

- Flag missing verification steps (typecheck, test, manual smoke).
- Flag vague or non-actionable AC items ("update the relevant code", "refactor as needed").
- Flag unrelated changes or tests bundled in a single PR.

### 4. Sequencing

Read native GitHub sub-issue order, `Blocked by #<N>` markers and native dependencies together. Older linear plans use native order as their default sequence. Preserve that ordering when markers are absent unless the work is demonstrably independent.

Flag cycles, missing prerequisites and sequencing that breaks an intermediate state.

- A slice that imports a symbol introduced by a later slice. The intermediate tree won’t compile.
- Schema changes referenced by code in an earlier slice. Types won't exist yet.
- Breaking type changes (collapsing a discriminated union, removing a public field) that leave consumers half-migrated between PRs.
- Drops that precede the consumer rewrite that frees them (e.g. dropping a column while another slice still reads it).

Flag `Blocked by #X` markers pointing to nonexistent issues, closed-but-unmerged work or prerequisites outside the plan. Verify any external prerequisite has actually landed before relying on it.

## Task mode (`size:task`)

Narrow spot-check on the task itself.

Use `**Part of:** #<P>` or the native parent to find sibling context. For a standalone task, run the two narrow checks below.

### 1. Codebase grounding

Same rules as slice mode's codebase grounding, scoped to this task's `## Scope` and `## Notes` only. Read every concrete claim about existing code and verify against the actual files.

### 2. AC sanity-check

Sanity-check the task's `## Acceptance criteria`:

- Flag more than ~6 AC items.
- Flag missing verification ("how does the executing agent know they're done?").
- Flag vague or non-actionable items.

### Sibling-context checks (spec parents only)

With a verified spec parent, run two additional checks.

- **Lightweight sequencing.** Flag references to a symbol, helper, or schema change provided by a later open sibling. Verify delivery before crediting a closed sibling.
- **AC duplication or drift.** If this task's `## Acceptance criteria` repeats or contradicts the parent's `## Acceptance criteria` or any sibling's ACs, flag as `concern`.

Skip the full forward (coverage) and negative (out-of-scope drift) checks. Coverage is a sibling-shape question that belongs to slice mode; the task is a leaf.

## Findings and repairs

Reviewers return a `## Findings` block with one substantive finding per line, or `_No issues surfaced._` for a complete clean review. Never emit the clean sentinel on refusal. A missing, partial or failed review never counts as clean.

```
## Findings

- [<severity>] <one-line claim>. <who would meet it, how likely, what it costs>. <ref> [<ref> ...]
- [<severity>] <one-line claim>. <who would meet it, how likely, what it costs>. <ref>
```

Use `blocker` for missing scope or issues that break execution. Use `concern` for material ambiguity, partial coverage or drift. A `blocker` is always [serious](../../../docs/agents/review.md#serious-or-minor-by-harm). So is a `concern` that would make the builder build the wrong thing, or stop. Cite the issue URL for coverage and the inspected file and line for code claims. Ignore tiny nits and preferences. They never justify edits, another round or a question.

Merge the reviewers’ blocks into one list, treating findings that make the same claim about the same target as one finding.

Confirm each finding yourself by reading the cited issue or code at the [baseline ref](#establish-the-baseline-ref-first). Drop refuted claims and work already covered or shipped. On a read-only run, return the verified findings and stop.

Fix the problem where it lives. Edit the open spec or affected open child in scope. Preserve confirmed intent, metadata, prototype links and unrelated content. Leave a coherent spec without a change log.

```bash
gh issue edit <N> --body-file <tmp>
```

- **Uncovered scope** belongs in the appropriate child. Only a full decomposition review may create missing features or slices or split oversized children. Use only [Publish children](../decompose/SKILL.md#publish-children) so the review does not recurse.
- **Closed children** are never edited.
- **Other specs** keep their bodies and labels. When a fix changes something an open sibling or parent depends on (a schema, API or type contract, or ordering), leave a comment there explaining the change. For a named subset, report outside impacts to the caller instead.

If a tracker write fails, report the error and carry on with the rest.

## When to ask the user

Settle everything you can from the spec, codebase and [domain docs](../../../docs/agents/domain.md). Consult the user when any of these apply.

- It would change what the spec promises: its scope, its behaviour, the intent of an acceptance criterion, or what is out of scope.
- Two reasonable fixes lead to materially different work, and nothing documented chooses between them.

Finish everything that does not depend on the answer first, then group the remaining questions unless an interview is needed. For each one, say what is wrong, what the options are, and which you recommend.

For open design decisions, return the affected issue to [grill-with-docs](../grill-with-docs/SKILL.md) to resume its interview and finalize that issue. Resume this review after alignment without starting another check.

## Recheck and hand off

Reread the saved issues. Have changes reviewed as the [review loop](../../../docs/agents/review.md) requires, until the review is clean or further progress requires the user's help. Failed writes, incomplete checks, unreviewed fixes and unresolved decisions block implementation. Never weaken requirements to pass.

If [standalone slice triage](../triage/SKILL.md#standalone-slice-review) is waiting, return the final result to step 3 of that review once, even when a direct check needed triage or to-spec to repair the issue. Resume state selection without starting another check.

For a full decomposition, maintain one short parent comment marked `<!-- decomposition-check -->` with review time, covered issues, result and blockers. A child awaiting design decisions still needs alignment even when coverage is sound.

Return results to the caller or follow [the handoff rules](../../../docs/agents/output-format.md). Summarize findings resolved, minors left, rounds and remaining blockers. Link the reviewed spec and issues edited, created or notified. Recommend one next step appropriate to the actual result.
