# How the workflow system works

This is the single canonical description of how ideas flow through this project, from "I have an idea" all the way to "it shipped to users." Read this first; the other docs in this directory are supporting detail.

Use the current host's command prefix when recommending a [next step](output-format.md#next-step). Examples below use Claude's `/`. In Codex use `@`.

## The shape

You have an idea. The system's job is to carry that idea, with as little friction as possible, through:

1. **Alignment.** A real conversation with an agent that understands the project's domain, decisions, and constraints.
2. **Capture.** Save confirmed decisions as you go. Publish a self-contained GitHub spec once aligned.
3. **Sizing.** Pick the size and complete triage in the same session.
4. **Decomposition.** Break initiatives into features and features into slices when requested.
5. **Verification.** Check and repair each standalone slice during triage and each breakdown after decomposition.
6. **Execution.** Delegate implementation for every task or slice, test, open a PR and review it.
7. **Promotion.** Land PRs on request in dependency order. Deployment is a separate decision.

## The hierarchy

Four issue sizes and the PR that delivers the work.

| Tier           | What it is                                                                              | Lives in                          |
| -------------- | --------------------------------------------------------------------------------------- | --------------------------------- |
| **Initiative** | A directed effort toward an outcome. Groups multiple features. Concurrent OK.           | GitHub issue, `size:initiative`   |
| **Feature**    | A meaningful unit of user-facing value. Decomposes into slices. Has an integration branch. | GitHub issue, `size:feature`   |
| **Slice**      | A vertical, demoable change in one PR. Plan its steps internally.                       | GitHub issue, `size:slice`        |
| **Task**       | A small, self-contained change. Keep hand-written or legacy issues.                    | GitHub issue, `size:task`         |
| **PR**         | The actual code change, opened against the parent's integration branch.                 | GitHub PR                         |

Every lifecycle issue on the tracker is a **spec** (the generic name for a captured set of specifications). Size distinguishes the tiers. A feature spans multiple slices and an initiative spans multiple features. If a proposed breakdown yields only one child, reconsider the parent's size. Right-sizing is iterative.

A slice can sit under a feature or stand alone. Decomposition checks a feature’s slices together. [Triage](../../.agents/skills/triage/SKILL.md#standalone-slice-review) automatically checks a standalone slice before marking it ready. Both use the same implementation workflow.

Large, foggy ideas may take an optional pre-spec on-ramp through `/wayfinder`. Its map and decision tickets sit outside this hierarchy; once resolved, `/to-spec` turns the map into a normally sized spec.

## The loop

```
Idea or GitHub note → interview → optional prototype → to-spec with triage
    initiative → decompose + check → features
    feature    → decompose + check → slices → auto-feature
    standalone slice → check during triage → auto-slice
    task       → auto-slice in this session
PR → review-pr → test locally → finish on request
```

When someone asks to talk through a note or be interviewed until aligned, use [grill-with-docs](../../.agents/skills/grill-with-docs/SKILL.md) automatically. Ask one question at a time. Save each confirmed answer on the issue or in a local draft before asking the next. Recommend a prototype for all but the simplest UI changes and whenever it could settle a design decision. Once the user confirms the plan, run [to-spec](../../.agents/skills/to-spec/SKILL.md) automatically. A fresh agent should be able to proceed from the issue and linked evidence alone.

## The skills

The full skill set, organized by phase of the loop. If you installed a subset, check which skills are available before recommending a command.

### Pre-spec (optional)

| Skill        | What it does                                                                                           |
| ------------ | ------------------------------------------------------------------------------------------------------ |
| `/wayfinder` | Maps a multi-session idea into decision tickets, resolves them one at a time, then hands off to `/to-spec`. |

### Capture (once per idea)

| Skill                  | What it does                                                                                       |
| ---------------------- | -------------------------------------------------------------------------------------------------- |
| [`/grill-with-docs`](../../.agents/skills/grill-with-docs/SKILL.md#commit-the-glossary) | Tests the plan against the glossary and ADRs, updating them as decisions resolve. After alignment, automatically commits only this interview’s confirmed `CONTEXT.md` edits on `main` or the branch carrying the work, then pushes to the matching remote branch. On `main`, the push includes every unpushed commit on local `main`. |
| `/prototype`           | Delegates experiments to subagents by default. Captures the user's verdict and a runnable reference to the winner. |
| `/to-spec`             | Captures the conversation as a spec on the tracker, sized at one of `size:initiative` / `size:feature` / `size:slice` / `size:task`. The size call is the agent's best guess, stated inline so the user can override. Parent linkage is inferred from the conversation when context suggests one. Updates the original issue if present and runs triage inline. |

### Planning

| Skill        | What it does                                                                                                  |
| ------------ | ------------------------------------------------------------------------------------------------------------- |
| `/triage`    | Verifies size, declares integration branches, seeds initiative progress, assigns state and recommends a next move. Runs inline during capture and decomposition. Also handles raw notes and backlog surveys. |
| `/decompose` | Creates GitHub sub-issues for initiatives and features, then runs check. Prefer fewer, larger slices that deliver one useful demo each. Slices never generate task issues. Consider a fresh session or compaction before starting a long decomposition. |
| `/check`     | Reviews outcome or story coverage, acceptance criteria, grounding, sizing and ordering. Uses [independent reviewers](review.md), repairs verified issues and rechecks. Consults you on meaningful decisions. Also works standalone. |

### Execute (once per task or slice, or once per feature via `/auto-feature`)

| Skill            | What it does                                                                                                |
| ---------------- | ----------------------------------------------------------------------------------------------------------- |
| `/auto-slice`    | Delegates implementation of a slice or task and delivers one tested PR. Strongly recommend a fresh session for a slice. A task can stay here with one implementation agent. |
| `/auto-feature`  | Delegates slices to auto-slice for a whole feature or named subset. Requires a fresh session or explicit override for feature work. Offers to decompose and verify first, with or without implementation. Routes a single slice or task to auto-slice. |
| `/review-pr`     | Independent reviewers check quality, correctness, security, cost and tests. Runs by default on task, slice and integrated feature PRs unless skipped. Also works on request. |

Both drivers are user-invoked. Leave a verified [local preview URL](output-format.md#local-preview) after each run where possible. Pause for unresolved product or prototype decisions.

### Ship (one tier-aware skill)

| Skill   | What it does                                                                                                                                                |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `/finish` | On request, lands one PR. For tasks, squash-merge, close and prune, or confirm a defensive tracker-only closure if there's no open PR. Promote slices to the parent feature or `main`. Promote features to `main` and tick the parent initiative's progress comment if any. |

State the landing destination in the outcome line. Initiatives close manually because the maintainer decides when the initiative's `Definition of done` is met.

### Cross-cutting

| Skill         | What it does                                                                                                 |
| ------------- | ------------------------------------------------------------------------------------------------------------ |
| `/dag`        | Writes (or refreshes) a Mermaid dependency DAG of an issue's direct sub-issues into the issue body. Tier-agnostic. Color-codes each node by status (done / in progress / not started). Idempotent. |

## The labels

Four orthogonal axes. Full detail in [triage-labels.md](triage-labels.md).

- **Size axis** (`size:initiative` / `size:feature` / `size:slice` / `size:task`): which tier the spec lives at. Absence means awaiting triage.
- **State axis** (`needs-triage` / `needs-info` / `needs-grilling` / `ready-for-agent` / `ready-for-human` / `deferred` / `wontfix`): where the spec sits in triage workflow.
- **Lifecycle axis** (`in-progress` / closed): whether active work has begun. Set automatically by lifecycle skills.
- **Category axis** (`bug` / `enhancement` / `cleanup`): kind of work, optional, for filtering.

`wayfinder:*` is a separate classification for pre-spec artifacts, not a fifth axis.

Use `needs-grilling` for unresolved product or design decisions. Default to it for generated features unless already aligned. Apply it to slices when needed.

## Integration branches

Follow [ADR-0001](../adr/0001-issues-branch-from-parent-integration-branch.md). Start from the nearest parent's integration branch, walking up to `main`. Triage declares branches on issues. Create them lazily from the current remote base, parent first. Resume existing work and use separate worktrees for concurrent edits.

Install dependencies independently in each worktree. Serialize browser suites or use non-overlapping test ports.

| Issue | Branch | PR target |
| --- | --- | --- |
| Initiative | None | None |
| Feature | `feature/issue-<F>-<slug>` | `main` |
| Slice | `slice/issue-<S>-<slug>` | Feature branch or `main` |
| Task | `<type>/issue-<T>-<slug>` | Parent branch or `main` |

Task branch types are `feat`, `fix`, `refactor` and `chore`.

For dependent slices, include verified prerequisite commits only within the requested scope. Outside prerequisites must already have landed on the base. For a subset, combine only the requested work locally.

For a full feature preview before the slice PRs land, use a separate `preview/issue-<F>-<slug>` branch from the feature branch. Combine verified slice heads in dependency order, leaving all PRs open. Test and review one draft PR from preview to `main`. Record the feature base and included slice commits in the PR.

Land slices on the feature branch in dependency order. Once they land, sync that branch into the existing draft. Compare its tree with the landed feature, remove superseded changes and keep only intentional integration fixes. Retest and review the reconciled PR before promotion. Without a preview, use the feature branch directly.

## End-of-run output

Every workflow skill that produces a durable artifact ends with the same three-block template (outcome, links, next step). Interviews and conversational surveys have their own format. Nested steps report to the lead for one [handoff](output-format.md).

## Where to start

- For a multi-session idea still wrapped in fog, run `/wayfinder`.
- For a new idea or GitHub note, ask the agent to talk it through.
- To capture an already aligned conversation, run `/to-spec`.
- To size and route a raw issue, run `/triage <N>`.
- If you're unsure where you are, run `/triage` with no arguments.

## Why this shape

1. **Save decisions while they're fresh.** Capture incrementally so a long session or compaction doesn't erase the reasoning. Confirm alignment before publishing the finished spec.
2. **Plan only as far as needed.** Check each breakdown or standalone slice automatically. Keep the steps inside a slice out of the tracker.
3. **Promote in dependency order.** The integrated preview lets you test the whole change before landing individual PRs. One tier-aware `/finish` handles each promotion.

## Other docs in this directory

- [triage-labels.md](triage-labels.md): full label vocabulary and state-machine detail.
- [issue-tracker.md](issue-tracker.md): the GitHub-side mechanics (`gh` CLI, sub-issue attach helper).
- [lifecycle-initiative.md](lifecycle-initiative.md): initiative-tier conventions (no integration branch, manual closure, two-phase intent → materialization).
- [output-format.md](output-format.md): end-of-run output template, voice rules, exception list.
- [domain.md](domain.md): how skills consume the project's domain documentation (`CONTEXT.md`, ADRs).
- [review.md](review.md) covers independent review and repair for specs and PRs.
