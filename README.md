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

Setup uses `gh` to identify the repository. Choose triage labels, glossary layout and where to record project interviews. Setup writes the workflow docs, an integration-branch ADR and a pointer in `CLAUDE.md` or `AGENTS.md`.

- **GitHub** (recommended) saves every project interview as a Wayfinder map with topic issues. Resume from another session or machine. The discussion is visible to repository readers.
- **Local** keeps the working conversation on this machine through alignment. Only the confirmed spec and approved supporting material are published.
- **“Keep this private”** overrides either setting. Everything stays local until you authorize sharing.

Interviews start solo. Involve another person by asking for advice, delegating a decision, requesting review of an exact prototype or passing the remaining interview. Put standing exceptions in project notes. Ask “What’s waiting on me?” for a read-only queue.

For an existing installation, update the workflow skills together, including `wayfinder`, `implement` and `review-pr`. Rerun setup to choose interview storage and reconcile the templates with local conventions. The setting lives in `docs/agents/README.md`. The `video-feedback` skill is optional. Skills such as `tdd`, `diagnose` and `code-simplifier` can run standalone.

## The skills

### Per-repo setup

| Skill | What it does |
| --- | --- |
| [setup-tdog-skills](skills/setup-tdog-skills/) | Scaffold the `docs/agents/` directory, the integration-branch ADR, and the `## Agent skills` memory block the workflow skills assume. Run once per repo. |

### Interviews and prototypes

| Skill | What it does |
| --- | --- |
| [grill-with-docs](skills/grill-with-docs/) | Coordinate the interview through confirmation and spec capture. Publish only authorized documentation from a clean baseline. |
| [wayfinder](skills/wayfinder/) | Keep GitHub discussions, decisions and requested handoffs across sessions. Also works for standalone decisions. Uses Node.js and authenticated `gh`. |
| [research](skills/research/) | Investigate a question against high-trust primary sources and capture the findings in the repo. |
| [grilling](skills/grilling/) | Resolve a decision through a one-question-at-a-time interview. |
| [domain-modeling](skills/domain-modeling/) | Build and sharpen the project's domain language and durable decisions. |
| [prototype](skills/prototype/) | Test a design decision and record the exact runnable revision, choice and verdict. |
| [video-feedback](skills/video-feedback/) | Turn screen recordings into timestamped feedback locally. Optionally share a summary or files on GitHub. |

### Spec lifecycle (issue-tracker workflow)

Initiatives group features. Features break down into slices. Each slice delivers one PR and keeps its implementation steps off the tracker. Use `implement` for ready work. Optional `roadmap` issues can group specs of any size without creating dependencies.

| Skill | What it does |
| --- | --- |
| [to-spec](skills/to-spec/) | Publish the confirmed plan on the original GitHub issue or create a new spec. Run triage inline. |
| [triage](skills/triage/) | Verify size, declare branches, check standalone slices before readiness and recommend the next step. Also surveys the backlog and personal interview queue. |
| [decompose](skills/decompose/) | Create features or slices, triage each child and check the breakdown. Prefer fewer, larger slices that each deliver a useful outcome. |
| [check](skills/check/) | Review a spec or breakdown with at least two fresh independent reviewers, then have the fixes rechecked. Verify findings and repair open specs. Ask for read-only mode for findings alone. |
| [implement](skills/implement/) | Route a task or slice to `auto-slice`, or a feature or selected slices to `auto-feature`. |
| [auto-slice](skills/auto-slice/) | Delegate all implementation and fixes for a task or slice. Verify the full change against the issue, open one PR and leave a local preview where possible. |
| [auto-feature](skills/auto-feature/) | Merge each requested slice into the feature branch as it passes review and checks. For a full run, separately review and preview the integrated feature PR. Leave it open for the user. |
| [review-pr](skills/review-pr/) | Independently review one PR, delegate fixes and verify the final revision. A skipped review prevents automatic merging. |
| [finish](skills/finish/) | A direct request authorizes merging and cleaning up one verified PR. Auto-feature can land passing slices on its feature branch. Initiatives close manually. Deployment is separate. |

### Project docs

| Skill | What it does |
| --- | --- |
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
| [chrome-devtools](skills/chrome-devtools/) | Browser automation, performance analysis and debugging via Puppeteer 25. Requires Node.js 22.12.0 or newer. |
| [openrouter](skills/openrouter/) | Where the OpenRouter API key lives and how to call OpenRouter for text and images safely. |

### Media

Install these individually. Use the project's own layout and keep its source files with the project. A shared `incoming/` can hold recordings, feedback and other assets. File only the items for the current request.

| Skill | What it does |
| --- | --- |
| [edit-video](skills/edit-video/) | Work with an agent on the story, rough cut, revisions and finished video. |
| [import-footage](skills/import-footage/) | Move selected finished takes into a project's originals without overwriting files. |
| [transcribe](skills/transcribe/) | Transcribe English recordings locally with word timings on Apple silicon. |
| [review-video](skills/review-video/) | Make an offline player for a cut with timestamped notes, chapters and optional transcripts. |
| [apply-lut](skills/apply-lut/) | Compare looks and export Apple Log 2 footage to Rec. 709 on a Mac. |
| [explainer-video](skills/explainer-video/) | Make a 30-60s hand-drawn collage-style explainer video with TTS narration, rendered as a 4K mp4. |

## Credit

The install UX (`npx skills@latest add owner/repo`) is the [vercel-labs/skills](https://github.com/vercel-labs/skills) CLI. The "skills repo as a package" pattern is borrowed from [mattpocock/skills](https://github.com/mattpocock/skills), and several of the spec-lifecycle skills share lineage with his.

## Licence

MIT.
