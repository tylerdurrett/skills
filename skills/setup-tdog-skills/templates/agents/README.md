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
7. **Promotion.** Auto-feature merges passing slices into the feature branch as it goes. Landing on `main` and deployment each require a separate request.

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

## Project interviews

**Interview storage** — <interview-storage>

- **GitHub** records every project interview in one [Wayfinder](../../.agents/skills/wayfinder/SKILL.md) map, with related questions grouped into topic issues. Maps and topics stay outside the spec hierarchy.
- **Local** keeps the interview on this machine through alignment. Publish the agreed spec without the draft history.
- **Private** overrides either setting on request. Keep all material local until explicitly authorized for sharing.

Start solo in either mode. The person who started the interview can decide and confirm alone. Involve anyone else only on request or under explicit project instructions. Keep standing exceptions in project notes and link them here.

## Roadmaps

On request, create a freeform GitHub issue labeled `roadmap`. The user decides when to open, close or replace it, independently of its children.

Find the relevant roadmap through an issue’s parent or `gh issue list --state open --label roadmap`. For questions, summarize the notes and children with a link and leave it unchanged. For additions, preserve existing text and append the requested note. Clarify unclear targets before writing. Leave ideas as notes until someone asks for a spec.

A roadmap can group specs of any size as [native sub-issues](issue-tracker.md#sub-issues). Link to work with an existing parent. Direct children follow the standalone workflow. Roadmaps provide context only and confer no branch, build order or readiness.

## The loop

```
Idea or GitHub note → interview → optional prototype → to-spec with triage
    initiative → decompose + check → features
    feature    → decompose + check → slices → implement → auto-feature
    standalone slice → check during triage → implement → auto-slice
    task       → implement → auto-slice in this session
auto-feature → review-pr per slice → finish each passing slice automatically
feature PR or direct auto-slice PR → review-pr → test locally → finish on request
```

For design, scoping, refinement or resuming an interview, use [grill-with-docs](../../.agents/skills/grill-with-docs/SKILL.md) automatically. Save each exchange as you go. Follow [Project interviews](#project-interviews). Once aligned and cleared for publication, run [to-spec](../../.agents/skills/to-spec/SKILL.md) with inline triage. A fresh agent should be able to proceed from the issue and linked evidence alone.

## The skills

The full skill set, organized by phase of the loop. If you installed a subset, check which skills are available before recommending a command.

### GitHub interviews

| Skill        | What it does                                                                                           |
| ------------ | ------------------------------------------------------------------------------------------------------ |
| `/wayfinder` | Keeps the map and topic history across sessions. Routes requested handoffs. |

### Capture (once per idea)

| Skill                  | What it does                                                                                       |
| ---------------------- | -------------------------------------------------------------------------------------------------- |
| [`/grill-with-docs`](../../.agents/skills/grill-with-docs/SKILL.md#commit-the-glossary) | Coordinates the interview, records proposed terms and ADRs, and publishes only authorized documentation from a clean baseline after alignment. |
| `/prototype`           | Delegates experiments to subagents by default. Records runnable revisions and verdicts on the exact choice. |
| `/video-feedback` (optional) | Interprets review recordings locally. Shares authorized feedback on request. |
| `/to-spec`             | Captures the conversation as a spec on the tracker, sized at one of `size:initiative` / `size:feature` / `size:slice` / `size:task`. The size call is the agent's best guess, stated inline so the user can override. Parent linkage is inferred from the conversation when context suggests one. Updates the original issue if present and runs triage inline. |

### Planning

| Skill        | What it does                                                                                                  |
| ------------ | ------------------------------------------------------------------------------------------------------------- |
| `/triage`    | Verifies size, declares integration branches, seeds initiative progress, assigns state and recommends a next move. Runs inline during capture and decomposition. Also handles raw notes, interview queues and backlog surveys. |
| `/decompose` | Creates GitHub sub-issues for initiatives and features, then runs check. Prefer fewer, larger slices that deliver one useful demo each, and give each [hard part](../../.agents/skills/auto-slice/SKILL.md#build-and-review) a slice of its own. Slices never generate task issues. Consider a fresh session or compaction before starting a long decomposition. |
| `/check`     | Reviews outcome or story coverage, acceptance criteria, grounding, sizing and ordering. Uses [independent reviewers](review.md), repairs verified issues and rechecks. Consults you on meaningful decisions. Also works standalone. |

### Execute

| Skill            | What it does                                                                                                |
| ---------------- | ----------------------------------------------------------------------------------------------------------- |
| [`/implement`](../../.agents/skills/implement/SKILL.md) | Recommend this command when it’s time to build. It routes the request to one of the two drivers below. |
| `/auto-slice`    | Delegates implementation of a slice or task and delivers one tested PR. Strongly recommend a fresh session for a slice. A task can stay here with one implementation agent. |
| `/auto-feature`  | Delegates slices for a whole feature or named subset, [lands each passing slice](../../.agents/skills/auto-feature/SKILL.md#land-each-slice) and reviews the full feature PR separately. Requires a fresh session or explicit override for feature work. Routes a lone slice or task to auto-slice. |
| `/review-pr`     | Independent reviewers check quality, correctness, security, cost and tests. Runs by default on task, slice and integrated feature PRs unless skipped. Also works on request. |

Both drivers are user-invoked. Leave a verified [local preview URL](output-format.md#local-preview) after each run where possible. Pause for unresolved product or prototype decisions.

### Ship (one tier-aware skill)

| Skill   | What it does                                                                                                                                                |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `/finish` | Lands one PR per invocation. Auto-feature invokes it for eligible slices. A direct request approves merging and cleanup for the verified PR after checks pass. Verify closure and update parent progress where applicable. |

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

`roadmap` and `wayfinder:*` classify issues outside these axes.

Use `needs-grilling` for unresolved product or design decisions. Default to it for generated features unless already aligned. Apply it to slices when needed.

## Integration branches

Follow [ADR-0001](../adr/0001-issues-branch-from-parent-integration-branch.md). Start from the nearest spec parent's integration branch, walking up to `main`. Ignore roadmap parents. Triage declares branches on issues. Create them lazily from the current remote base, parent first. Resume existing work and use separate worktrees for concurrent edits.

Install dependencies independently in each worktree. Serialize browser suites or use non-overlapping test ports.

| Issue | Branch | PR target |
| --- | --- | --- |
| Initiative | None | None |
| Feature | `feature/issue-<F>-<slug>` | `main` |
| Slice | `slice/issue-<S>-<slug>` | Feature branch or `main` |
| Task | `<type>/issue-<T>-<slug>` | Parent branch or `main` |

Task branch types are `feat`, `fix`, `refactor` and `chore`.

During auto-feature, the feature lead uses [finish](../../.agents/skills/finish/SKILL.md#automatic-slice-merges) to merge each requested slice into its verified feature branch as soon as review-pr and checks pass. Serialize merges and refresh the feature base. If the base or head changes, repeat the review and checks [review-pr requires](../../.agents/skills/review-pr/SKILL.md#final-checks) for the new pair. Skipped reviews block automatic merges. Start dependents from the updated feature branch. Outside prerequisites must already have landed.

For a named subset, preview the requested result locally and stop before a feature PR. For a whole feature, use one draft PR from the landed feature branch to `main`. Run a separate review-pr on the integrated diff with fresh reviewers and verify the final checks once for that PR. Leave promotion to the user.

If the user explicitly holds slice merges, allow dependent work from verified in-scope prerequisite heads. For a full preview, combine those heads in dependency order on `preview/issue-<F>-<slug>` from the feature branch. Record the base and included commits in the draft PR and run the same feature review. Reuse an existing preview PR. Once the slices land, sync the feature branch into the draft, compare trees and retain only intentional integration fixes. Retest and review the reconciled PR before promotion.

## End-of-run output

Every workflow skill that produces a durable artifact ends with the same three-block template (outcome, links, next step). Interviews and conversational surveys have their own format. Nested steps report to the lead for one [handoff](output-format.md).

## Where to start

- Talk through a new idea or GitHub note, or ask to pick up a discussion.
- Ask “What’s waiting on me?” for a read-only interview queue.
- To capture an already aligned conversation, run `/to-spec`.
- To size and route a raw issue, run `/triage <N>`.
- If you're unsure where you are, run `/triage` with no arguments.

## Why this shape

1. **Save decisions while they're fresh.** Capture incrementally so a long session or compaction doesn't erase the reasoning. Confirm alignment before publishing the finished spec.
2. **Plan only as far as needed.** Check each breakdown or standalone slice automatically. Keep the steps inside a slice out of the tracker.
3. **Promote in dependency order.** Each slice gets reviewed before integration. Review and preview the combined feature before it lands on `main`.

## Other docs in this directory

- [triage-labels.md](triage-labels.md): full label vocabulary and state-machine detail.
- [issue-tracker.md](issue-tracker.md): the GitHub-side mechanics (`gh` CLI, sub-issue attach helper).
- [lifecycle-initiative.md](lifecycle-initiative.md): initiative-tier conventions (no integration branch, manual closure, two-phase intent → materialization).
- [output-format.md](output-format.md): end-of-run output template, voice rules, exception list.
- [domain.md](domain.md): how skills consume the project's domain documentation (`CONTEXT.md`, ADRs).
- [review.md](review.md) covers independent review and repair for specs and PRs.
