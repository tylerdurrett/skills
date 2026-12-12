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

Several of the engineering skills below (`wayfinder`, `triage`, `to-spec`, `decompose`, `check`, `audit`, `finish`) assume a configured tracker, label vocabulary, integration-branch convention, and a `docs/agents/` directory in your repo. Run `setup-tdog-skills` once after install to scaffold all of that:

```
/setup-tdog-skills
```

It walks you through two decisions (triage label vocabulary, single- vs multi-context domain docs), writes the canonical docs under `docs/agents/`, drops in the integration-branch ADR (`docs/adr/0001-*.md` by default, bumped to the next free slot if `0001` is already taken), and adds an `## Agent skills` block to your `CLAUDE.md` / `AGENTS.md`. GitHub is the only tracker backend supported today; the workflow skills shell out to `gh issue *`. The non-tracker skills (`tdd`, `diagnose`, `grill-me`, `code-simplifier`, `skill-creator`, etc.) work standalone and don't need any setup.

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

A four-tier flow — initiative → feature → slice → task — that publishes specs to GitHub Issues, triages them, decomposes them, executes them on per-spec integration branches, and ships them back up the chain.

| Skill | What it does |
| --- | --- |
| [to-spec](skills/to-spec/) | Capture the current conversation as a sized spec (initiative / feature / slice / task) on the tracker. |
| [triage](skills/triage/) | Verify size, lay down per-tier bookkeeping, apply the next state label. Also surfaces what's most actionable across the queue. |
| [decompose](skills/decompose/) | Break a spec into native sub-issues one tier smaller. Prefer fewer, larger slices that each deliver a useful outcome. |
| [check](skills/check/) | Two independent subagents review the same spec and the coordinator verifies and combines their findings in one read-only report. |
| [audit](skills/audit/) | Claude and Codex check the spec. The audit fixes verified findings in the spec and its open children, then rechecks until ready. |
| [auto-slice](skills/auto-slice/) | Run a task or slice, delegate where useful, and open one PR after independent review and testing. |
| [auto-feature](skills/auto-feature/) | Orchestrate a `size:feature` by delegating each slice to `/auto-slice`. |
| [finish](skills/finish/) | Tier-aware close-out: squash-merge tasks, promote slices/features upward, refuse initiatives (those close manually). |

### Project docs

| Skill | What it does |
| --- | --- |
| [grill-with-docs](skills/grill-with-docs/) | Stress-test a plan against `CONTEXT.md` and `docs/adr/`, updating docs inline as decisions crystallise. |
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
| [skill-creator](skills/skill-creator/) | Guide for writing effective skills. |
| [write-a-skill](skills/write-a-skill/) | Scaffold a new skill with progressive disclosure and bundled resources. |

### Integrations & tools

| Skill | What it does |
| --- | --- |
| [ai-sdk](skills/ai-sdk/) | Build features with the Vercel AI SDK (`generateText`, `streamText`, agents, RAG). |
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
