---
name: prototype
description: Builds, runs and archives throwaway prototypes for design decisions. Use when exploring a UI or state model, reviewing a prototype someone sent, or iterating on a design.
---

# Prototype

A prototype is **throwaway code that answers a question**. For project work, use [grill-with-docs](../grill-with-docs/SKILL.md) as coordinator from the start. Check for an existing revision before building. Use the interview’s storage and approval rules. The interviewer can review and decide alone.

Before iterating, check the draft or topic for feedback on the reviewed revision. For recordings use `video-feedback` when installed. Link the next revision to that feedback and explain changes and unresolved points. Keep private recordings and notes out of shared material.

By default, delegate building, exercising and iterating to subagents. Give each the design question, constraints and relevant guide. Run independent variants in parallel with isolated edits and one integrator. The lead keeps the conversation, reviews the results with the user and captures the verdict. Have workers return brief findings and runnable artifacts.

## Pick a branch

Identify which question is being answered — from the user's prompt, the surrounding code, or by asking if the user is around:

- **"Does this logic / state model feel right?"** → [LOGIC.md](LOGIC.md). Build a tiny interactive terminal app that pushes the state machine through cases that are hard to reason about on paper.
- **"What should this look like?"** → [UI.md](UI.md). Generate several radically different UI variations with a common entry point, switchable via a URL search param and a floating bottom bar.

The two branches produce very different artifacts — getting this wrong wastes the whole prototype. If the question is genuinely ambiguous and the user isn't reachable, default to whichever branch better matches the surrounding code (a backend module → logic; a page or component → UI) and state the assumption at the top of the prototype.

## Rules that apply to both

1. **Use a dedicated prototype branch.** Use an isolated worktree from the verified [integration baseline](../../../docs/agents/README.md#integration-branches). Name the branch `prototype/issue-<N>-<slug>` when an issue exists, otherwise `prototype/<slug>`. Never commit prototype code onto `main` or an integration branch.
2. **Make throwaway status obvious.** Locate the prototype close to the module or page it explores, but name it so nobody mistakes it for production. Obey the project's existing routing and layout conventions.
3. **Provide one compatible run command.** Use the host project's existing runtime and task tooling without adding a package manager or weakening its dependency policy.
4. **Keep state in memory by default.** If the question explicitly involves persistence, use a scratch database or a clearly disposable local file.
5. **Skip production polish.** Add no automated tests, broad error handling, or speculative abstractions. Manually exercise the question the prototype exists to answer.
6. **Surface the state.** After every action (logic) or variant switch (UI), print or render the full relevant state.

## Share and review

Before showing the prototype, explain which decision the reviewer is making and why it matters. Give a short, concrete task and say what to look for. For UI reviews, follow the [local preview instructions](UI.md#5-hand-it-over).

For local work, record each tested revision in the draft with its local commit, setup, run command and scenario. Archive only the approved winner for the final spec. Explicitly private experiments stay local until sharing is authorized.

When publishing a local winner or sharing an authorized part of a private experiment, start a clean shared branch from the verified baseline or resume at the verified shared tip. Copy only authorized files or hunks into a fresh worktree. Never push the private branch or include its commits as ancestors.

For each authorized GitHub revision, manually try it, commit, inspect the outgoing history and diff, then push the prototype branch **before requesting review**. Fetch and verify the SHA is reachable on that remote branch. Keep earlier shared revisions reachable. Never force-push. If the branch moved or a push was interrupted, compare the remote history and ticket before retrying. Reconcile competing work and retest. Report anything still local.

For GitHub, return the design question, branch, immutable tree link and full SHA, setup and run command, fixture role, route and variant or terminal scenario, what to try and what changed. The coordinator saves this on the topic. Publishing a revision creates no review request. An authorized [handoff](../wayfinder/SKILL.md#hand-off-and-continue) specifies the commit and variants or scenarios to review. Later drafts leave the request intact until withdrawn or replaced.

For “show me the prototype they sent”, verify the active request in the interview queue. If none exists, say so and stop. On a separate request to inspect a draft, identify it as unfinished and keep informal feedback separate from a verdict.

When resuming a GitHub revision, fetch the branch, verify the requested SHA in its history and use `git worktree add --detach <fresh-path> <sha>`. Verify HEAD. Use that revision’s documented setup and fresh synthetic fixtures. Verify the actual flow locally. Give the reviewer a working local link and action or run the terminal scenario. Leave existing servers and worktrees alone.

## Decide and archive

1. Let the reviewer drive. Record feedback and the explicit verdict against the exact commit and choice. Keep unanswered requests pending.
2. Assemble combined choices into one runnable `Winner` to try. The interviewer’s verdict suffices by default. If specific reviewers are required, collect their verdicts on that same revision and choice. Preserve earlier verdicts and revisit only those affected by changes.
3. Return the exact winning reference and verdict, what production must preserve, incidental screens, shortcuts and any superseding decisions. Include screenshots only for evidence hard to reproduce. Leave prototype code on its own branch without a PR, merge or deployment.

## Return to the production workflow

Nested runs return to the coordinator for tracker writes and [plan confirmation](../grill-with-docs/SKILL.md#closing-the-session). A prototype vote settles only the design question. For independent work, carry any remaining decisions and the handoff into the same interview for spec capture.

Production agents inspect and, when useful, run the archived winner before planning. Reimplement the behavior with normal tests and review. Never cherry-pick the prototype. Record durable rationale under the [domain contract](../../../docs/agents/domain.md).
