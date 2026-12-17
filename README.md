# tdog skills

A library of [agent skills](https://github.com/vercel-labs/skills) for the way I build software with AI coding agents. Straight from my dev environment.

## Install

```bash
npx skills@latest add tylerdurrett/skills
```

This uses the [`skills`](https://github.com/vercel-labs/skills) CLI by Vercel Labs. After running it, pick the skills you want and the agents you want them installed for (Claude Code, Cursor, Codex, etc.).

If the target repo doesn't already have a `.claude/` directory, the CLI silently skips the Claude Code symlinks (it only writes the canonical `.agents/skills/` copies). Create the directory first so the symlinks get made:

```bash
mkdir -p .claude && npx skills@latest add tylerdurrett/skills
```

## First-time setup

The project interview, planning, implementation and review skills work together. Install them as a set and run `setup-tdog-skills` once to configure GitHub Issues, labels, integration branches and the shared guidance under `docs/agents/`. The examples use Claude’s `/` prefix. In Codex use `@`.

```
/setup-tdog-skills
```

Setup uses `gh` to identify the repository. You choose your triage labels and whether to keep a single glossary or one per package. Setup writes the workflow docs, an integration-branch ADR and a short pointer in `CLAUDE.md` or `AGENTS.md`. Skills such as `tdd`, `diagnose` and `code-simplifier` can run standalone.

For an existing installation, update the workflow skills together, including `review-pr`. Rerun setup to add `docs/agents/review.md` and reconcile the updated templates with your local conventions.

## The skills

### Per-repo setup

| Skill | What it does |
| --- | --- |
| [setup-tdog-skills](skills/setup-tdog-skills/) | Scaffold the `docs/agents/` directory, the integration-branch ADR, and the `## Agent skills` memory block the workflow skills assume. Run once per repo. |

### Pre-spec decision mapping (optional)

Wayfinder is for work too large for one 100K-token agent session; install it with the four supporting skills it invokes.

| Skill | What it does |
| --- | --- |
| [wayfinder](skills/wayfinder/) | Map a multi-session idea into decision tickets, resolve them one at a time, then hand off to `/to-spec`. |
| [research](skills/research/) | Investigate a question against high-trust primary sources and capture the findings in the repo. |
| [grilling](skills/grilling/) | Resolve a decision through a one-question-at-a-time interview. |
| [domain-modeling](skills/domain-modeling/) | Build and sharpen the project's domain language and durable decisions. |
| [prototype](skills/prototype/) | Build and archive a throwaway prototype that answers a design question. |

### Spec lifecycle (issue-tracker workflow)

Initiatives group features. Features break down into slices. Each slice delivers one PR and keeps its implementation steps off the tracker. A standalone slice or small task can go straight from triage to `auto-slice`.

| Skill | What it does |
| --- | --- |
| [to-spec](skills/to-spec/) | Publish the confirmed plan on the original GitHub issue or create a new spec. Run triage inline. |
| [triage](skills/triage/) | Verify size, declare branches, check standalone slices before readiness and recommend the next step. Also surveys the backlog. |
| [decompose](skills/decompose/) | Create features or slices, triage each child and check the breakdown. Prefer fewer, larger slices that each deliver a useful outcome. |
| [check](skills/check/) | Review a spec or breakdown with at least two fresh independent reviewers per round. Verify findings, repair open specs and recheck. Ask for read-only mode for findings alone. |
| [auto-slice](skills/auto-slice/) | Delegate all implementation and fixes for a task or slice. Verify the full change against the issue, open one PR and leave a local preview where possible. |
| [auto-feature](skills/auto-feature/) | Merge each requested slice into the feature branch as it passes review and checks. For a full run, separately review and preview the integrated feature PR. Leave it open for the user. |
| [review-pr](skills/review-pr/) | Independently review one PR, delegate fixes and verify the final revision. A skipped review prevents automatic merging. |
| [finish](skills/finish/) | Verify and land one PR on request or for a passing slice in auto-feature. Promotion to `main` needs user approval. Deployment is separate. Initiatives close manually. |

### Project docs

| Skill | What it does |
| --- | --- |
| [grill-with-docs](skills/grill-with-docs/) | Save decisions during the interview. After plan confirmation, commit only the interview’s `CONTEXT.md` edits, push to the matching branch and run `to-spec`. On `main`, the push includes all unpushed local commits. |
| [improve-codebase-architecture](skills/improve-codebase-architecture/) | Find deepening opportunities informed by `CONTEXT.md` and ADRs. |
| [how-to-use](skills/how-to-use/) | Static user manual: how the workflow flows, what skills exist, where to start. |

### Coding workflow

| Skill | What it does |
| --- | --- |
| [tdd](skills/tdd/) | Red-green-refactor with integration-style tests. |
| [diagnose](skills/diagnose/) | Disciplined diagnosis loop for hard bugs and perf regressions. |
| [code-simplifier](skills/code-simplifier/) | Tighten recently-modified code without changing behaviour. |
| [secure-packages](skills/secure-packages/) | Prepare a JavaScript checkout: check npm/pnpm dependencies and required system libraries before recommending or running installation commands. |
| [grill-me](skills/grill-me/) | Stress-test a plan or design via relentless interview. |
| [zoom-out](skills/zoom-out/) | Reorient when you're lost in a section of code. |

### Skill authoring

| Skill | What it does |
| --- | --- |
| [backport-skill](skills/backport-skill/) | Bring a consumer’s skill changes back to this library. |
| [update-skills](skills/update-skills/) | Sync this library into a consumer while preserving local adaptations. |
| [write-a-skill](skills/write-a-skill/) | Scaffold a new skill with progressive disclosure and bundled resources. |

### Integrations & tools

| Skill | What it does |
| --- | --- |
| [chrome-devtools](skills/chrome-devtools/) | Browser automation, perf analysis, and debugging via Puppeteer. |
| [openrouter](skills/openrouter/) | Where the OpenRouter API key lives and how to call OpenRouter for text and images safely. |

### Media

| Skill | What it does |
| --- | --- |
| [explainer-video](skills/explainer-video/) | Make a 30-60s hand-drawn collage-style explainer video with TTS narration, rendered as a 4K mp4. |

## Credit

The install UX (`npx skills@latest add owner/repo`) is the [vercel-labs/skills](https://github.com/vercel-labs/skills) CLI. The "skills repo as a package" pattern is borrowed from [mattpocock/skills](https://github.com/mattpocock/skills), and several of the spec-lifecycle skills share lineage with his.

## Licence

MIT.
