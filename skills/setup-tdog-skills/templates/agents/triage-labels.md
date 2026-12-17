# Issue Labels

Lifecycle specs are labeled along four orthogonal axes: **size** (what tier the work sits at), **state** (where it sits in the maintainer-review workflow), **lifecycle** (whether active work has begun), and **category** (what kind of work the issue represents). Most specs need a value on the first two; the third is set automatically by lifecycle skills; the fourth is optional and applied opportunistically. Wayfinder artifacts are the pre-spec exception described below.

## Vocabulary

The canonical hierarchy:

> initiative → feature → slice → PR

Every lifecycle issue on the tracker is a **spec**. [Triage](../../.agents/skills/triage/SKILL.md#per-spec-triage) verifies size during capture. Only initiatives and features decompose into GitHub children.

| Term       | Meaning                                                                                       |
| ---------- | --------------------------------------------------------------------------------------------- |
| Spec       | Any captured artifact published by `/to-spec`. The generic word; size is a separate axis.    |
| Initiative | A directed effort toward an outcome. Groups multiple features. Closes manually.               |
| Feature    | A meaningful unit of user-facing value. Decomposes into slices. Has an integration branch.    |
| Slice      | A vertical cut, demoable end-to-end in one PR. The agent plans its steps internally. |
| Task       | A small, self-contained change. When ready, recommend `auto-slice` here with one implementation agent. |

A slice can sit under a feature or stand alone. Both use the same implementation workflow.

## Size axis

Apply exactly one `size:*` label to each sized spec.

| Label             | Meaning                                                              |
| ----------------- | -------------------------------------------------------------------- |
| `size:initiative` | Multi-feature effort. Decomposes into `size:feature` children.       |
| `size:feature`    | Multi-slice feature. Decomposes into `size:slice` children. Has an integration branch. |
| `size:slice`      | Vertical cut with its own integration branch. Never generate task issues for a slice. |
| `size:task`       | A small change that needs no breakdown. A handwritten GitHub note can qualify. |
| *(none)*          | Drift. `/to-spec` always picks a size at publish; absence indicates a legacy or hand-created spec that `/triage` should size. |

A feature contains multiple slices. An initiative contains multiple features. If a candidate decomposition would yield exactly one child, the parent should have been sized one tier smaller. Right-sizing is iterative.

Aligned initiatives and features have no state label before decomposition. Ready slices and tasks carry `ready-for-agent`. Readiness means scope, acceptance criteria and design are settled. A standalone slice also needs a clean [spec review during triage](../../.agents/skills/triage/SKILL.md#standalone-slice-review). Check build dependencies separately before execution. Follow the [handoff rules](output-format.md) for next steps and session guidance.

## State axis

Where the spec sits in the triage workflow. The skills speak in terms of seven canonical states:

| Label              | Meaning                                                              |
| ------------------ | -------------------------------------------------------------------- |
| `needs-triage`     | Raw issue or interrupted intake awaiting evaluation, sizing or routing |
| `needs-info`       | Waiting on reporter for more information                             |
| `needs-grilling`   | Awaiting alignment on product or design decisions, including prototype feedback. |
| `ready-for-agent`  | Fully specified, ready for an agent to pick up                       |
| `ready-for-human`  | Requires human implementation                                        |
| `deferred`         | Intentionally parked; revisit later (terminal-cousin to `wontfix`)   |
| `wontfix`          | Will not be actioned                                                 |

The seven labels are mutually exclusive. Use at most one, and none while `in-progress`.

`to-spec` and `decompose` run triage inline to declare integration branches for features and slices, seed the initiative progress comment, apply state and clear any `needs-triage`.

Default generated features to `needs-grilling` unless already aligned. Use it on unstarted slices with open decisions. Save confirmed answers incrementally on the issue and keep the label until alignment is confirmed. If already settled, explain why another interview is unnecessary. For active work record blockers explicitly while preserving `in-progress`.

`deferred` differs from `wontfix` in that the issue stays open as a tracking ticket and is expected to come back into the queue eventually. The unparking move is `deferred` → `needs-triage`.

## Lifecycle axis

Tracks active work. Set automatically by lifecycle skills; do not edit manually unless cleaning up drift surfaced by `/triage`.

| Label         | Meaning                                                                                              |
| ------------- | ---------------------------------------------------------------------------------------------------- |
| `in-progress` | An initiative or feature has attached children, or a slice or task has an implementation PR. |

Transitions:

- **`size:initiative`**: `(no state)` → `in-progress` (when first child feature is materialized) → closed (manual; initiatives close on `Definition of done` met, not on all-children-closed).
- **`size:feature`** — `(no state)` → `in-progress` on first slice attachment → closed via `finish` after integration.
- **`size:slice`** — `ready-for-agent` → `in-progress` when its PR opens → closed via `finish` after merge.
- **`size:task`**: `ready-for-agent` → `in-progress` (when its PR opens) → closed (via `/finish`).

The lifecycle label and the state-axis labels are mutually exclusive: when `in-progress` goes on, the previous state label comes off in the same `gh issue edit` call. A spec carrying both `in-progress` and a state label is drift; `/triage` will surface it.

## Category axis

Optional labels that describe what kind of work a spec represents, orthogonal to its triage state. Applied when useful for filtering or routing; absent on most specs.

| Label         | Meaning                                                                                       |
| ------------- | --------------------------------------------------------------------------------------------- |
| `bug`         | Something is broken. Typically applied to `size:task` and `size:slice` specs.                 |
| `enhancement` | New feature or improvement. Typically applied at any size.                                    |
| `cleanup`     | Refactor / dedup / housekeeping work surfaced during other tasks. |

Raw `cleanup` notes can arrive with `needs-triage`. Keep the category for non-urgent housekeeping when sizing and routing them. Use the `cleanup` filter for a periodic triage sweep.

## Wayfinder classification (`wayfinder:*`)

Wayfinder maps and decision tickets are optional pre-spec artifacts outside the canonical hierarchy and four axes. Each carries exactly one of these mutually exclusive labels and no size, state, lifecycle, or category label.

| Label                   | Meaning                                                       |
| ----------------------- | ------------------------------------------------------------- |
| `wayfinder:map`         | Shared index for one decision-mapping effort.                 |
| `wayfinder:research`    | Decision waits on primary-source facts.                       |
| `wayfinder:prototype`   | Decision waits on an artifact and explicit human verdict.    |
| `wayfinder:grilling`    | Decision requires a live, one-question-at-a-time interview.   |
| `wayfinder:task`        | Prerequisite action needed to decide, never destination work. |

## Label inventory

All seven state-axis labels, the `in-progress` lifecycle label, the four `size:*` labels, the three category labels, and the five `wayfinder:*` labels live on `<owner>/<repo>`. Edit the right-hand column above if labels are renamed.
