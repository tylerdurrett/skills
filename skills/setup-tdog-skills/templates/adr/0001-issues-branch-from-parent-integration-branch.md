# ADR-0001 — Issues branch off their parent's integration branch

- **Date:** 2026-05-06
- **Status:** Accepted

## Context

Features collect slice PRs on an integration branch
(`feature/issue-<N>-*`) until the whole feature can land on `main`.
Each slice gets one PR and plans its steps internally. Standalone slices
and tasks can go straight to `main`. Older slices may still have task
children. All of these paths need a consistent rule for choosing a base.

## Decision

**Start each issue's branch from its nearest ancestor's integration
branch and target that branch with the PR.** Walk up the parent chain.
If no ancestor has an integration branch, use `main`.

Concretely:

| Issue kind              | Branches off                      |
| ----------------------- | --------------------------------- |
| Orphan issue            | `main`                            |
| Feature                 | `main` (feature branch is itself) |
| Slice (under a feature) | the feature's integration branch  |
| Legacy task under a slice | the slice's integration branch  |

The rule recurses cleanly: initiatives carry no integration branch, so
a feature that descends from an initiative still branches off `main`.

`Closes #N` auto-closes a linked issue only when the PR lands on the
default branch. After a verified merge, `/finish` checks the issue
and closes it if needed.

Before promoting a feature, verify all in-scope slices landed on its
branch. Reconcile any [feature preview](../agents/README.md#integration-branches)
with that result and recheck it before merging. Initiatives close manually.

## Alternatives rejected

- **Always branch off main; rely on `Closes #N` auto-close.** Pushes
  too much activity onto main, contradicts the existing feature branch
  model, and removes the human review gate at parent-level promotion.
- **Per-skill ad-hoc branch selection.** Each skill picks its own
  parent branch via heuristics. Works in isolation but means every
  skill (and any controller orchestrating them) re-derives the
  branching rule. Bound to drift.

## Consequences

**Positive:**

- One rule covers every skill, every level, and the controller loop.
  No per-case logic.
- Activity stays scoped to the parent branch until the parent is ready
  to promote. Reviewers see slice/feature-level diffs as coherent units.
- The recursive promotion pattern is expressible as a single skill
  (tier-aware `/finish`) that works at any depth.

**Negative / costs:**

- `Closes #N` auto-close is unavailable in the common case. Every
  merge skill must close its leaf explicitly. (Already true for the
  feature case today; the rule generalizes that asymmetry.)
- Long-running integration branches drift from `main` and require
  manual sync (already a known pattern for feature branches; same
  applies one level lower for slice branches).
