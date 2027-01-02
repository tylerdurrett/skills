---
name: triage
description: Verifies issue size, declares integration branches, seeds initiative progress, applies the next state and clears `needs-triage`. Use inline during spec capture or decomposition, when triaging a hand-created issue, when asked what to work on next or what’s waiting on someone.
---

# Triage

The bookkeeping pass that turns a freshly-published spec into a fully-functional tracker artifact, and a conversational survey of what's most actionable across the queue.

`to-spec` and `decompose` run [per-spec triage](#per-spec-triage) inline. Reuse the agreed scope, verify the size, complete bookkeeping and return to the caller for one handoff. Successful capture needs no separate triage command.

For label vocabulary see [docs/agents/triage-labels.md](../../../docs/agents/triage-labels.md); for tracker mechanics see [docs/agents/issue-tracker.md](../../../docs/agents/issue-tracker.md); for the canonical end-of-run output see [docs/agents/output-format.md](../../../docs/agents/output-format.md).

## Modes

The maintainer's request shape picks the mode:

- **Per-spec triage** handles “triage #42” or “move #42 to ready-for-agent”. A request to talk through an idea or issue starts [grill-with-docs](../grill-with-docs/SKILL.md) first.
- **Interview queue** for “What’s waiting on me?” or “Anything for me to review?” Check relevant local drafts. For GitHub interviews use [Wayfinder discovery](../wayfinder/SKILL.md#find-the-discussion) read-only for the signed-in user. Group their own work and active handoffs by interview. Link the next question, review or plan confirmation. Separate blocked work and its blockers. If nothing is due, say so. Never launch a prototype, claim, edit or publish on a status request.
  - Count only verified requests, never assignments or visible drafts alone. When `video-feedback` is installed, include relevant incoming feedback separately and count explicit requests once.
- **Show what needs attention** includes the interview queue separately from the implementation backlog and covers “what needs my attention?”, “what's ready for agents?” and triage without an issue. The [backlog survey](#backlog) ends with one recommendation.

## Per-spec triage

Before any per-spec path, fetch the issue's labels. Leave [`roadmap`](../../../docs/agents/README.md#roadmaps) issues untouched. Route `wayfinder:*` issues to `/wayfinder` without edits.

Leave closed issues alone. Check for an interview even if the map link is missing.

- During `to-spec` or its existing check, finish inline intake for aligned, unheld work with verified links. Return blockers to the caller without starting another publication or review.
- On other paths, including quick overrides, if interview publication is held or incomplete, keep the issue out of readiness even after plan confirmation. Return to [the coordinator](../grill-with-docs/SKILL.md) to honor holds and resume [to-spec](../to-spec/SKILL.md#wayfinder-handoff) on that issue, repairing links and verifying publication.

### 1. Gather context

Read the full spec (body, comments, labels, dates). Parse any prior triage notes so you don't re-ask resolved questions. Read `CONTEXT.md` if present, respect ADRs in the touched area, use the project's domain glossary. Read `.out-of-scope/*.md` and surface any prior rejection that resembles this spec.

Check the parent, children, dependencies and linked PRs. Preserve existing decisions, anchors, unrelated content and labels.

### 2. Verify size and tier-completeness

Verify both size and completeness before marking the spec ready. Readiness covers scope, design and acceptance criteria. Check build dependencies separately before execution.

**Size.** Apply one [size](../../../docs/agents/triage-labels.md#size-axis) from the agreed scope. Reuse the caller’s sizing decision during capture. Outside capture, recommend a size for an unsized note and apply it after confirmation. If the existing size looks wrong, propose a correction and wait for direction. Default toward the larger tier when ambiguous.

**Tier-completeness.** Verify the body carries the load-bearing sections its tier's `/to-spec` template defines — the ones downstream skills read. `/to-spec`-authored specs have them by construction; hand-created and grill-surfaced specs frequently don't, and a missing section is invisible to a size check.

| Size | Required sections (downstream consumer) |
| ---- | --------------------------------------- |
| `size:initiative` | `## Definition of done`, `## Out of scope` — `/decompose` → features |
| `size:feature` | `## Problem Statement`, `## Solution`, `## User Stories` — `/decompose` → slices |
| `size:slice` | `## Scope`, `## Acceptance criteria`, `## Out of scope` — one PR via `auto-slice` |
| `size:task` | `## Scope`, `## Acceptance criteria` — one PR via `auto-slice` |

If a required section is missing, the spec is **not** happy-path ready — do not clear `needs-triage` into `ready-for-agent` (or into a decompose-ready no-state). Resolve it one of two ways:

- **The alignment context already establishes it** — fill the section inline from that context (show the edit, apply it), then continue to the happy path once the body is complete.
- **It genuinely needs input or re-alignment** — route to the non-happy path: `needs-info` with triage notes naming exactly which sections are missing, or `needs-grilling` if the gap is deep enough for `/grill-with-docs`. Never stamp `ready-for-agent` over a missing section and let a downstream skill — or an unattended `/auto-slice` run — discover it two stages later.

### 3. Per-tier bookkeeping

Use the final size. Reuse existing branch declarations and marked comments, updating in place. Never duplicate them on a retry.

Verify any `**Part of:**` against native parentage. On retry, complete [attachment and parent tracking](../to-spec/SKILL.md#process) on the same issue. Leave intake pending if parentage conflicts or required links or metadata cannot be verified.

- **`size:feature` or `size:slice`**: declare the integration branch. Compute the branch name (`feature/issue-<N>-<slug>` for features, `slice/issue-<N>-<slug>` for slices) and prepend `**Integration Branch:** <branch>` to the spec body, just below the `**Part of:** #<P>` line if present. Body edit via `gh issue edit <N> --body-file -`. Leave [branch creation](../../../docs/agents/README.md#integration-branches) to the execution driver on first use.

- **`size:initiative`**: seed the sticky progress comment. Post a comment in the exact shape documented at [lifecycle-initiative.md §The marker](../../../docs/agents/lifecycle-initiative.md#the----progress-commentinitiative----marker) (`<!-- progress-comment:initiative -->` marker on the first line, `## Child features` heading, italic placeholder). `/to-spec` (initiative as parent) and `/decompose` replace the placeholder with `- [ ] #<F> — <title>` rows as features attach.

- **`size:task`**: no structural bookkeeping required.

### 4. Reproduce (bugs only)

For `bug`-category specs, attempt repro before transitioning state: read the reporter's steps, trace the relevant code, run targeted tests. A confirmed repro makes a much stronger downstream brief; failed repro or insufficient detail is a strong `needs-info` signal.

### 5. Pick the next state

Respect intentional holds. Keep active issues `in-progress` without state labels and record any blockers explicitly. For unstarted work, use the rules below before clearing `needs-triage`.

#### Standalone slice review

Before moving an unstarted `size:slice` to `ready-for-agent`, run this review if it has no parent or its verified parent is a `roadmap`. Failed lookups, conflicting links or an unattached `**Part of:**` leave intake pending. [Decompose](../decompose/SKILL.md#verify-automatically) reviews slices under a feature together.

1. Keep `needs-triage` until review completes. If `check` called triage, even via `to-spec`, return to that review now. Never start a nested review.
2. In direct triage and during [to-spec](../to-spec/SKILL.md), automatically run [check](../check/SKILL.md) in slice mode on the saved issue number. Include the confirmed decisions and prototype verdict.
3. Reread the saved issue. Require a [clean review](../../../docs/agents/review.md) before marking it ready. Otherwise keep intake pending or apply the appropriate state below for unresolved decisions. Include rounds, repairs and blockers in the caller’s handoff. Only recommend implementation after a clean review.

#### State selection

**Happy path** (size verified and tier-complete per step 2, and the spec is ready):

| Size | New state | Next step |
| ---- | --------- | --------- |
| `size:task` | `ready-for-agent` | `implement <N>` here with one implementation agent. Keep the original issue. |
| `size:slice` | `ready-for-agent` | `implement <N>` in a fresh session. Plan steps internally without task issues. |
| `size:feature` / `size:initiative` | *(no state label)* | `decompose <N>` if the breakdown is incomplete. Otherwise follow the [current plan](../../../docs/agents/output-format.md#next-step). |

A spec that fails the step-2 tier-completeness check never reaches this table — it lands in the non-happy path (`needs-info` / `needs-grilling`) until its missing sections are filled.

`size:feature` and `size:initiative` skip `ready-for-agent` because they decompose, not execute (see [triage-labels.md §Size axis](../../../docs/agents/triage-labels.md#size-axis)). For `ready-for-agent` outcomes, post an agent brief comment (see [AGENT-BRIEF.md](AGENT-BRIEF.md)) **only if the spec body is thin**; `/to-spec`-published specs usually make a separate brief redundant.

Two hygiene rules for anything you write into a spec or brief — triage notes are load-bearing for the executing agent, and a false claim sends it hunting:

- **Only assert gates that are actually wired.** Before noting "prettier/lint/CI flags this", check the repo defines that gate (a config file, a package.json script). An ad-hoc `npx prettier --check` against a repo with no prettier config produces noise, not a gate — a downstream agent was measured burning minutes chasing exactly that.
- **Exclude vendored/build dirs from exploratory greps** — `grep -rn --exclude-dir={node_modules,dist,.vite,build}` (or use `rg`, which honors .gitignore). A bare recursive grep over `apps/` once returned 614KB of bundler output for one probe.

**Non-happy path** (any size):

Use `wontfix` only for a rejection the maintainer has agreed to. Always leave [initiative closure](../../../docs/agents/lifecycle-initiative.md#manual-closure) to the maintainer.

| Outcome | When | Side effect | Next step |
| ------- | ---- | ----------- | --------- |
| `needs-grilling` | Generated features by default, or any open product or design decision. | Name the decision. Recommend a prototype when useful. If already aligned, explain in a comment why another interview is unnecessary. | Align via `grill-with-docs` or resume the happy path once settled. |
| `needs-info` | Waiting on the reporter. | Post triage notes (template below). | Reporter reply. |
| `ready-for-human` | Aligned work requiring human implementation, external access or manual testing an agent can't safely do. | Note why in a comment. | Maintainer. |
| `deferred` | Intentionally parked. | Short comment naming the trigger and the unpark condition. | `Stop.` |
| `wontfix` (bug) | Will not be actioned. | Polite explanation, close. | `Stop.` |
| `wontfix` (enhancement) | Will not be actioned. | Close with a brief explanatory comment — the closed issue **is** the record. Do **not** write a repo file by default. Only when the maintainer explicitly wants the reasoning preserved in-tree for a durable, likely-to-recur rejection (not a deferral — see the `deferred` row), offer to write to `.out-of-scope/`, and do so only on a yes (see [OUT-OF-SCOPE.md](OUT-OF-SCOPE.md)). | `Stop.` |

Apply the transition in one call (omit `--add-label` for `size:feature` / `size:initiative` happy path):

```bash
gh issue edit <N> --remove-label "needs-triage" --add-label "<chosen-state>"
```

`gh issue edit` tolerates removing labels that aren't present, so re-runs are idempotent. Replace the `size:*` label here only if step 2 changed it. Remove superseded state labels in the same edit. Verify the saved issue.

### 6. Print the end-of-run output

Inline runs return their result to the caller. Standalone runs use [output-format.md](../../../docs/agents/output-format.md) for session guidance and command syntax (`@` for Codex, `/` for Claude).

```
Triaged #<N> as <size>, <state>.

- <issue URL>
- branch declared: <branch>          # only for size:feature / size:slice
- progress comment seeded             # only for size:initiative

> <Recommended action with the issue number and a one-sentence reason.>
```

Use the next action from step 5 or the [current state](../../../docs/agents/output-format.md) for work already underway.

## Backlog

Survey open specs read-only. Honor filters such as `cleanup`. Skip Wayfinder artifacts and `roadmap` issues, including in drift checks. Treat direct children of roadmaps as standalone specs. Present these buckets in order.

1. **Pending triage** — raw notes or interrupted intake. Sort by size descending (initiative first, then feature, slice, task). Recommend `triage <N>` for unfinished bookkeeping.

2. **`needs-grilling`** — issues awaiting alignment, oldest first. Group by parent. Recommend `grill-with-docs <N>` or triage if alignment is already verified.

3. **Active work (`in-progress`)** — group by parent. Show the auto-rollup (`X of Y children shipped`), open PRs and blockers. For an existing slice with legacy task children, surface those still open in dependency order.

4. **`ready-for-agent`** — fully specified tasks and slices. Use step 5 for their next actions.

   Include **decompose-ready features and initiatives** with no state or lifecycle label after triage. Recommend `decompose <N>`.

5. **`needs-info` with reporter activity since the last triage notes** — re-evaluation due, oldest first. Recommend `triage <N>`.

6. **Drift to flag** — one bullet per instance with the fix. Look for active initiatives or features without children, active slices or tasks without a PR, children without an active parent, missing sizes, conflicting state or lifecycle labels and missing branch declarations on features or slices.

7. **Parked (`deferred`)**: shown last, collapsed to a count plus title list. Mention how long each has been parked. Don't recommend acting on these unless asked.

Show counts and a one-line summary per spec. Recommend one concrete next action in priority order, skipping blocked work.

1. Active work → [next eligible step](../../../docs/agents/output-format.md), including `implement <N>` in a fresh session for verified, ready features or `finish` for reviewed PRs.
2. A `ready-for-agent` `size:task` → `implement <N>` in this session.
3. A ready slice → `implement <N>` in a fresh session. An undecomposed ready feature or initiative → `decompose <N>`.
4. A `needs-triage` spec → `triage <N>`.
5. A `needs-grilling` spec → `grill-with-docs <N>`.

Parked specs never feed the priority chain. The natural next child under a parent is the lowest-numbered open child unless dependency order suggests otherwise.

## Quick state override

After the [per-spec interview check](#per-spec-triage), if the maintainer says "move #42 to ready-for-agent", apply the label directly after confirming what you're about to do. Skip grilling and the bookkeeping checks. If no size label is set, ask which to apply. Respect lifecycle exclusivity.

## Needs-info template

```markdown
## Triage Notes

**What we've established so far:**

- point 1
- point 2

**What we still need from you (@reporter):**

- question 1
- question 2
```

Capture everything resolved during grilling under "established so far" so the work isn't lost. Questions must be specific and actionable, not "please provide more info."

## Resuming a previous session

If prior triage notes exist on a spec, read them, check whether the reporter answered any outstanding questions, and present an updated picture before continuing. Don't re-ask resolved questions.

## Re-triage idempotency

`/triage` is safe to re-run, but the body-edit and sticky-comment steps need a brief precheck:

- **Integration branch declaration** — keep a valid declaration. On resizing, update or remove an obsolete declaration in place. Consult the user if work has started on that branch.
- **Sticky progress comment**: if a comment containing `<!-- progress-comment:initiative -->` already exists on the spec, leave it. Only post on first triage.
- **Label transitions**: idempotent via `gh issue edit` semantics; re-runs are safe.

## Verification

Manual end-to-end checklist. For each fresh-spec row, `needs-triage` comes off if present and the row's "Happy-path label" goes on (a blank means no replacement label).

| Size | Body edit | Sticky comment | Happy-path label |
| ---- | --------- | -------------- | ---------------- |
| `size:feature` | `**Integration Branch:** feature/issue-<N>-<slug>` prepended | *(none)* | *(none)* |
| `size:slice` | `**Integration Branch:** slice/issue-<N>-<slug>` prepended | *(none)* | `ready-for-agent` |
| `size:initiative` | *(none)* | `<!-- progress-comment:initiative -->` marker comment posted | *(none)* |
| `size:task` | *(none)* | *(none)* | `ready-for-agent` |

Also check the following cases.

- **Standalone slice.** Capture and direct triage each run one review before readiness. Incomplete review holds the issue. A repair through triage resumes the same review.
- **Other routes.** Triaging a feature triggers zero reviews. Decomposing it triggers one parent review, regardless of the number of child slices.
- **Tier-incomplete spec.** A spec missing a required section for its tier (step 2's table) does not reach `ready-for-agent` — it is filled inline from the alignment context, or dropped to `needs-info` / `needs-grilling` naming the missing sections. A `size:slice` with no `## Acceptance criteria` must never leave triage as `ready-for-agent`.
- **`needs-grilling` spec.** Preserve the interview record. Clear the label after verified publication on the same issue.
- **Hand-created spec lacking a size label.** Triage proposes a size, applies it after confirmation, then proceeds with the bookkeeping pass.
- **Handwritten note aligned as a tiny fix.** Inline capture labels the original issue `size:task` and `ready-for-agent` and recommends `implement <N>` here. No separate triage request or sub-issues.
- **Show-attention mode.** `/triage` with no arguments prints the buckets in order and ends with one concrete next-step recommendation embedded in prose (not the three-block template).

Only standalone per-spec runs print their own handoff.
