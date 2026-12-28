---
name: how-to-use
description: 'Show the project''s user manual: how the workflow flows, what skills are available, and where to start. Static reference; same content every invocation. Use when the user says "how do I use this", "show me the manual", "what skills are there", "how does this all work", "where do I start", or otherwise asks for an overview of the system.'
---

# How to Use

Print the user manual for the project's skill ecosystem.

This skill is **static**: the output is the same every invocation. It does not survey local state, fetch from the issue tracker, or read the working tree. The job here is documentation; `/triage` with no arguments is the skill that reads state. For the longer-form canonical version of this overview see [docs/agents/README.md](../../../docs/agents/README.md); this skill prints the inline-readable digest.

## Hard rules

- **Print the report below verbatim** with just the host's command prefix. Use `@` for Codex and `/` for Claude. Do not summarize, expand or interpolate.
- **Do not run survey commands.** No `gh`, no `git`, no file listings. The skill is offline.
- **Do not invoke other skills.** Mention them as text; never run them.
- **Do not preface the output** with phrases like "Here's the manual" or "Sure, let me explain." Just print the report.

## The report

```
Start with an idea or a GitHub note. Ask the agent to interview you
until you're aligned. It will recommend the next step as you go.

## The hierarchy

Four issue sizes and the PR that delivers the work.

- **Initiative** (`size:initiative` issue): a directed effort toward an
  outcome. Groups multiple features.
- **Feature** (`size:feature` issue): a meaningful unit of user-facing
  value. Has its own integration branch.
- **Slice** (`size:slice` issue): a vertical, demoable cut of a feature.
  The agent plans its steps internally and opens one PR.
- **Task** (`size:task` issue) is small enough to implement in one go.
  Existing task issues are fine. Slices never generate task issues.
- **PR**: the actual code change, opened against the parent's
  integration branch.

Every lifecycle issue on the tracker is a **spec**, regardless of tier;
the size label is what tells you which tier it sits at. A slice can sit
under a feature or stand alone. Both use the same implementation flow.
Optional roadmap issues group specs of any size without affecting
build order or branches. Wayfinder maps and topics track decisions
outside this hierarchy.

## The loop

1. **`/grill-with-docs`** interviews you one decision at a time, using
   the project glossary, code and prior decisions. It recommends a
   prototype for most UI changes. Review the exact runnable revision
   before recording your verdict.

   Setup asks once where to save interviews. GitHub uses **`/wayfinder`**
   at every size. Related questions share a topic issue. You can pick
   up the conversation from another machine. Local keeps the working
   conversation on this machine. Say “keep this private” in either
   mode to prevent publication until you explicitly authorize it.

   You can finish the interview alone. Ask for advice, delegate a
   decision, request review or pass the rest to another person when
   useful. Only a request or project rule brings someone else in.
   Ask “What’s waiting on me?” to check your queue without changes.
   Optional **`/video-feedback`** turns review recordings into local
   notes and shares only what you request.

   For a decision without a project spec, name the destination when
   you start a standalone **`/wayfinder`** map and stop there.
2. After confirmation and any required permission, **`/to-spec`**
   creates or updates the GitHub spec. It checks inferred parents
   with you and explains the size. Only authorized glossary and ADR
   changes are published from a clean copy of the remote branch.
3. **`/triage`** runs inline. It checks the size, declares integration
   branches, seeds initiative progress and assigns the next state.
   For a standalone slice it runs **`/check`** automatically before
   marking the issue ready.

**Choose the next step by size.**

- For an initiative or feature, run **`/decompose`** to create features
  or slices respectively. Prefer fewer, larger slices when related work
  makes one useful demo. Start fresh or compact first if context is low.
  It runs **`/check`** automatically. Independent reviewers challenge
  the plan, the agent fixes verified problems and reviewers recheck.
  You decide open product questions. You can also run `/check` yourself.
- Run **`/implement <N>`** for ready work. A task stays in this
  session. Start fresh for a slice, feature or selected set of slices.
  Feature work in an existing conversation needs your go-ahead.
- **`/auto-slice`** handles a task or one slice. **`/auto-feature`**
  handles a feature or a named subset. Both delegate implementation.
  For a missing breakdown choose planning only, planning plus
  implementation or stop.

**Review and land.**

Both automation skills run **`/review-pr`** unless you opt out. Fresh
reviewers check correctness, quality, security, cloud costs and tests.
Reviewers recheck material fixes until clean or blocked. The lead
runs full suites after fixes. You can also request a review yourself.

During **`/auto-feature`**, each requested slice gets its own PR review.
As each passes review and checks, the feature lead runs **`/finish`**
to merge it into the feature branch and close the slice issue. Merges
follow dependency order without waiting for you to try the preview.
You can ask to hold merges. Skipped reviews prevent automatic merges.

For a whole feature, expect a separate **`/review-pr`** on the full
feature PR against `main` and a local URL when there's a web flow to try.
A named subset stops after the requested slices. The final feature PR
and direct **`/auto-slice`** PRs wait for you to run **`/finish`**.
A direct **`/finish`** request authorizes merging that PR and cleaning
up once the checks pass. Deployment is separate. Initiatives close
manually when you decide the Definition of done is met.

## The labels

Four orthogonal axes on every spec:

- **Size axis** (`size:initiative` / `size:feature` / `size:slice` /
  `size:task`): which tier the spec lives at. Absence means awaiting
  triage.
- **State axis** (`needs-triage` / `needs-info` / `needs-grilling` /
  `ready-for-agent` / `ready-for-human` / `deferred` / `wontfix`):
  where the spec sits in the triage workflow. `needs-grilling` marks
  open product or design decisions. Expect it for generated features
  unless already aligned, and for slices that need discussion.
- **Lifecycle axis** (`in-progress` / closed): whether active work has
  begun. Set automatically by the lifecycle skills.
- **Category axis** (`bug` / `enhancement` / `cleanup`): optional, for
  filtering.

The **`roadmap`** and **`wayfinder:*`** labels sit outside these axes.

## Integration branches

Code flows up the hierarchy the same way the spec hierarchy flows down:

    main
     └── feature/issue-<F>-<slug>           created lazily on first use
          └── slice/issue-<S>-<slug>        one branch per slice
               └── <type>/issue-<T>-<slug>  legacy child task, if any

A PR targets the parent's integration branch or `main` for standalone
work. Preview the integrated feature before landing it on `main`.

## A few helpers

- **`/triage`** with no arguments surveys the tracker and recommends
  the single next thing to do. When you don't know where you are, run
  this first.
- **`/diagnose`** is a disciplined loop for tracking down a bug.
- **`/tdd`** is a red-green-refactor build loop for new code.
- **`/improve-codebase-architecture`** finds places the code wants to
  be cleaner.

## Where to start right now

- **You have work in progress:** run **`/triage`** with no arguments.
- **You have a ready task, slice or feature** — run **`/implement <N>`**.
- To explore an idea, ask the agent to talk it through.
- **You're not sure:** run **`/triage`** with no arguments.
```

## After printing

Stop. Do not add a closing remark, summary, or follow-up question. The user reads the manual and decides what to do next.
