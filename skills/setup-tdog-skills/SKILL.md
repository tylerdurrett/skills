---
name: setup-tdog-skills
description: Scaffold the per-repo configuration the tdog engineering skills assume — an `## Agent skills` block in CLAUDE.md/AGENTS.md, the canonical docs under `docs/agents/`, and the integration-branch ADR under `docs/adr/`. Run before first use of `/wayfinder`, `/triage`, `/to-spec`, `/decompose`, `/check`, `/review-pr`, `/finish`, or `/grill-with-docs` — or any time those skills appear to be missing context about the issue tracker, the label vocabulary, the integration-branch convention, or the domain doc layout.
disable-model-invocation: true
---

# Setup tdog's Skills

Scaffold the per-repo configuration the tdog engineering skill set assumes:

- **Issue tracker** — where specs (initiatives, features, slices, tasks) live. tdog currently supports GitHub only; the workflow skills shell out to `gh issue *`. Other backends (local markdown, Linear, Jira, GitLab) are not supported today and would require adapter work in the consumer skills first.
- **Triage labels** — the strings used for the canonical state vocabulary, including the `cleanup` category for out-of-scope housekeeping.
- **Interview storage** — whether the conversation lives on GitHub or stays local through alignment.
- **Domain docs** — where `CONTEXT.md` and ADRs live, and the consumer rules for reading them.

Plus the fixed-shape documents that every workflow skill grep's against (not user-configurable), and the integration-branch ADR (referenced by `/triage`, `/decompose`, and `/finish`; numbered 0001 by default, bumped to the next free slot if the repo already has ADRs occupying it).

This is a prompt-driven skill, not a deterministic script. Explore, present what you found, confirm with the user, then write. Assume the user does not know what these terms mean — each section is preceded by a short explainer.

## Process

### 1. Explore

Look at the current repo to understand its starting state. Read whatever exists; don't assume.

```bash
git remote -v
gh repo view --json nameWithOwner 2>/dev/null
ls -a
ls docs 2>/dev/null
ls docs/agents 2>/dev/null
ls docs/adr 2>/dev/null
```

Things to gather:

- **Repo identity.** `gh repo view --json nameWithOwner --jq .nameWithOwner`. The result is the literal `<owner>/<repo>` string the templates will be rewritten with. If `gh` errors or the remote isn't GitHub, surface this immediately — see the step 2 preamble for the halt condition.
- **Memory files at the repo root.** Check for `CLAUDE.md` and `AGENTS.md`. Follow [step 4b](#4b-pick-the-memory-file-to-edit), including the `@AGENTS.md` import case.
- **Existing `## Agent skills` block** in either file. If present, the skill updates it in place; don't append a duplicate.
- **`CONTEXT.md`, `CONTEXT-MAP.md`** at the repo root. Their presence steers Section B's default.
- **`docs/adr/`** — reuse an existing integration-branch ADR. For a new one use `0001` or the next number after the highest existing ADR.
- **`docs/agents/`** — does prior output already exist? If any of `README.md`, `triage-labels.md`, `issue-tracker.md`, `output-format.md`, `review.md`, `lifecycle-initiative.md`, or `domain.md` is already there, treat this as a re-run and skip the rewrite for the ones that are intact.

### 2. Present findings and ask

Summarise what's present and what's missing in two or three lines.

**Before any decisions: confirm the GitHub backend.** Every workflow skill currently shells out to `gh issue *`. The setup writes [issue-tracker.md](./templates/agents/issue-tracker.md) verbatim against this backend; other trackers (local markdown, Linear, Jira, GitLab) need adapter work in the consumer skills first and are not supported today.

- If `gh repo view --json nameWithOwner` succeeded in step 1 and the user is happy with GitHub Issues for specs, proceed.
- If `gh` isn't installed, or the remote isn't GitHub, or the user wants a different backend, **stop**. Tell them the setup currently only supports GitHub, ask whether they'd like to keep going (and configure GitHub) or wait for adapter support. Don't write anything if they wait.

Walk through the remaining decisions **one at a time**. Preserve existing choices on reruns unless the user asks to change them.

Each section starts with a short explainer (what it is, why these skills need it, what changes if they pick differently). Then show the choices and the default.

#### Section A — Triage label vocabulary

> **Explainer.** When `/triage` processes a spec, it moves it through a state machine — needs evaluation, needs grilling, needs info, ready for an AFK agent, ready for a human, deferred, won't fix — and assigns one of those states as a label. It also recognises a `cleanup` category label for out-of-scope housekeeping work that surfaces during another task. To do its job, `/triage` needs the label *strings* to match what's actually in your tracker. If your repo already uses different label names (e.g. `bug:triage` instead of `needs-triage`), map them here so the skill applies the right ones instead of creating duplicates.

The seven canonical state roles:

| Role               | Default label      |
| ------------------ | ------------------ |
| Needs evaluation   | `needs-triage`     |
| Waiting on reporter | `needs-info`      |
| Synthesised, awaiting alignment | `needs-grilling` |
| AFK-ready          | `ready-for-agent`  |
| Human-implementation | `ready-for-human` |
| Parked, revisit later | `deferred`      |
| Will not be actioned | `wontfix`        |

Plus the lifecycle label `in-progress` and the category labels `bug`, `enhancement`, **`cleanup`**.

Use the defaults unless the user overrides them. For overrides, add a "What replaced what" table in `docs/agents/triage-labels.md` so `/triage` recognises both old and new during transition.

> **Don't ask about the size tier or Wayfinder labels.** `size:initiative`, `size:feature`, `size:slice`, `size:task`, `wayfinder:map`, `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling`, and `wayfinder:task` are **fixed strings** the workflow skills grep for. Renaming them would mean editing every skill that references them, which is out of scope for the setup. Document them as immutable in the template and move on.

Create the labels on the remote so `/triage` and `/wayfinder` don't fail on first use:

```bash
gh label create needs-triage     --color FBCA04 --description "Maintainer needs to evaluate" 2>/dev/null
gh label create needs-info       --color D4C5F9 --description "Waiting on reporter" 2>/dev/null
gh label create needs-grilling   --color F9D0C4 --description "Synthesised; awaiting /grill-with-docs alignment" 2>/dev/null
gh label create ready-for-agent  --color 0E8A16 --description "Fully specified; AFK-ready" 2>/dev/null
gh label create ready-for-human  --color 1D76DB --description "Needs human implementation" 2>/dev/null
gh label create deferred         --color C5DEF5 --description "Intentionally parked; revisit later" 2>/dev/null
gh label create wontfix          --color FFFFFF --description "Will not be actioned" 2>/dev/null
gh label create in-progress      --color 0E8A16 --description "Active work has begun" 2>/dev/null
gh label create bug              --color D73A4A --description "Something is broken" 2>/dev/null
gh label create enhancement      --color A2EEEF --description "New feature or improvement" 2>/dev/null
gh label create cleanup          --color CFD3D7 --description "Refactor / dedup / housekeeping" 2>/dev/null
gh label create size:initiative  --color BFD4F2 --description "Multi-feature effort" 2>/dev/null
gh label create size:feature     --color BFD4F2 --description "Multi-slice feature" 2>/dev/null
gh label create size:slice       --color BFD4F2 --description "One demoable change in one PR" 2>/dev/null
gh label create size:task        --color BFD4F2 --description "A small self-contained change" 2>/dev/null
gh label create roadmap             --color 0075CA --description "Optional grouping for ideas and specs of any size"
gh label create wayfinder:map       --color 5319E7 --description "Project interview outside spec lifecycle" 2>/dev/null
gh label create wayfinder:research  --color C2E0C6 --description "Wayfinder primary-source research ticket" 2>/dev/null
gh label create wayfinder:grilling  --color D4C5F9 --description "Wayfinder human decision session" 2>/dev/null
gh label create wayfinder:prototype --color F9D0C4 --description "Wayfinder prototype awaiting a human verdict" 2>/dev/null
gh label create wayfinder:task      --color CFD3D7 --description "Wayfinder prerequisite action" 2>/dev/null
```

`gh label create` 422's on duplicates; `2>/dev/null` keeps the run idempotent. If the user picked custom state-label strings, substitute only those in the call before running; the size, roadmap and Wayfinder label strings stay fixed.

#### Section B — Domain docs

> **Explainer.** Skills that explore the codebase (`/grill-with-docs`, `/decompose`, `/improve-codebase-architecture`, `/diagnose`, `/tdd`) read `CONTEXT.md` for the project's domain language and `docs/adr/` for past architectural decisions. They need to know whether the repo has one global context or multiple (e.g. a monorepo with per-package contexts) so they look in the right place.

Confirm the layout:

- **Single-context** *(default for most repos)* — one `CONTEXT.md` + `docs/adr/` at the repo root.
- **Multi-context** — `CONTEXT-MAP.md` at the root pointing to per-package `CONTEXT.md` files. Typically a monorepo with distinct package vocabularies.

The template at [domain.md](./templates/agents/domain.md) defaults to single-context with a graduation note. For multi-context, edit the file in step 3 to enumerate the per-package layout.

#### Section C — Interview storage

Read `docs/agents/README.md` and any project guidance first. Preserve the recorded choice on reruns. If missing, ask once for the repo and fill in [Project interviews](templates/agents/README.md#project-interviews).

> Where should project interviews be saved? I recommend **GitHub** so you can resume across sessions and machines. Every interview gets a Wayfinder map and topic issues. Anyone who can read issues can see the questions and answers. **Local** keeps drafts on this machine until you confirm the final spec. You can always say “keep this private” to prevent publication.

Record `GitHub` or `Local` in the generated overview. For GitHub verify the target repo and run `node .agents/skills/wayfinder/scripts/discussion.mjs maps` read-only to check Wayfinder, Node.js and authenticated `gh`. If unavailable, report what is missing. Never switch settings silently. Both choices default to solo. Don’t ask about collaborators or look them up. Preserve any existing collaboration instructions.

#### What the user does NOT pick

These come along for free, regardless of the answers above:

- **`docs/agents/README.md`** — the system overview every workflow skill references. Fixed convention.
- **`docs/agents/output-format.md`** — the end-of-run output template every workflow skill grep's against. Fixed convention.
- **`docs/agents/review.md`** — independent review and repair for `check` and `review-pr`.
- **`docs/agents/lifecycle-initiative.md`** — initiative-tier rules (`<!-- progress-comment:initiative -->` marker, manual closure, two-phase intent → materialization). Fixed convention.
- **`docs/adr/NNNN-issues-branch-from-parent-integration-branch.md`** — use the number from step 1. Match the ADR heading and the link text and path under “Integration branches” in `docs/agents/README.md`. The skills use that section to locate the decision. Leave the installed skills and templates intact.

### 3. Confirm and edit drafts

Show the user a draft of:

- The `## Agent skills` block to add to whichever of `CLAUDE.md` / `AGENTS.md` is being edited.
- The contents of `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md`, `docs/agents/domain.md`.
- The selected interview storage setting for `docs/agents/README.md`.
- A note that `docs/agents/output-format.md`, `docs/agents/review.md`, `docs/agents/lifecycle-initiative.md`, and `docs/adr/NNNN-issues-branch-from-parent-integration-branch.md` (where `NNNN` is `0001` or the next free slot) will be written verbatim from the templates with `<owner>/<repo>` substituted.

Let them edit before writing. If they push back on something fixed (e.g. "do we really need lifecycle-initiative.md?"), the answer is yes — the workflow skills link to it by path and the link will 404 without it. Surface the reason and move on.

### 4. Write

#### 4a. Resolve `<owner>/<repo>`

```bash
NAME_WITH_OWNER=$(gh repo view --json nameWithOwner --jq .nameWithOwner)
```

This is the literal `<owner>/<repo>` string the templates will be rewritten with; every occurrence of the token in the templates is replaced with this value before writing. The step-2 gate already confirmed `gh repo view` works, so this should not fail — if it does, halt and surface the error rather than guessing.

#### 4b. Pick the memory file to edit

- If `CLAUDE.md` exists, edit it.
- Else if `AGENTS.md` exists, edit it.
- If neither exists, ask the user which one to create — don't pick for them.

**Import exception.** If `CLAUDE.md` exists only to import `AGENTS.md` (its content is essentially `@AGENTS.md`), then `AGENTS.md` is the real instructions file and `CLAUDE.md` is just a pointer. Edit `AGENTS.md` — the block reaches Claude sessions through the import either way, and the content stays in one place. Confirm with the user when it's a close call rather than guessing.

Never create the other when one already exists.

If an `## Agent skills` block already exists in the chosen file, update its contents in-place rather than appending. Keep existing project guidance, including interview routing and links to local collaboration defaults.

#### 4c. Write the `## Agent skills` block

Keep this block minimal because it loads into every session. Link to workflow details and name the tracker.

```markdown
## Agent skills

Read [docs/agents/README.md](docs/agents/README.md) before using the engineering workflow. Specs are GitHub issues on `<owner>/<repo>`.

For project planning use [grill-with-docs](.agents/skills/grill-with-docs/SKILL.md) with the [interview settings](docs/agents/README.md#project-interviews). Handle [roadmaps](docs/agents/README.md#roadmaps) directly.
```

Substitute the verified repository name. Keep the settings in the overview. Link any project-specific rules from there and preserve them on reruns.

#### 4d. Write the docs

Copy each template, substitute `$NAME_WITH_OWNER` for `<owner>/<repo>` and apply the choices below before writing. Templates live at `skills/setup-tdog-skills/templates/`; the destinations are inside the user's repo.

| Destination                                       | Source template                                                 | Notes |
| ------------------------------------------------- | --------------------------------------------------------------- | ----- |
| `docs/agents/README.md`                           | `templates/agents/README.md`                                    | replace `<interview-storage>` with the Section C choice |
| `docs/agents/issue-tracker.md`                    | `templates/agents/issue-tracker.md`                             | verbatim (GitHub backend; the only one supported today) |
| `docs/agents/triage-labels.md`                    | `templates/agents/triage-labels.md`                             | apply any Section A label remap to the "What replaced what" table |
| `docs/agents/output-format.md`                    | `templates/agents/output-format.md`                             | verbatim |
| `docs/agents/review.md`                           | `templates/agents/review.md`                                    | verbatim |
| `docs/agents/lifecycle-initiative.md`             | `templates/agents/lifecycle-initiative.md`                      | verbatim |
| `docs/agents/domain.md`                           | `templates/agents/domain.md`                                    | enumerate per-package layout if Section B picked multi-context |
| `docs/adr/NNNN-issues-branch-from-parent-integration-branch.md` | `templates/adr/0001-issues-branch-from-parent-integration-branch.md` | use the number from step 1 in the filename, heading and overview link |

If `docs/agents/` or `docs/adr/` don't exist yet, create them. Idempotency rule: if a destination file already exists with non-trivial differences from the template, **do not silently overwrite** — show the user a diff and let them decide. Re-runs against a clean install should be no-ops.

#### 4e. Verify substitutions

Quick sweep before declaring done:

```bash
grep -rnE "<owner>/<repo>|<interview-storage>" docs/agents docs/adr 2>/dev/null
```

Should return zero hits. If anything remains, the substitution missed it; fix and re-run.

### 5. Done

Tell the user the setup is complete. List the files that were written (or updated). Mention:

- They can edit `docs/agents/*.md` directly later — the workflow skills read those files at runtime; changes take effect immediately.
- Report the interview setting. Point to the generated overview to change it later.
- Recommend a backlog survey for an active repo or invite the user to talk through a first idea. Use the host’s command prefix.

End-of-run output per [docs/agents/output-format.md](./templates/agents/output-format.md) (this skill produces durable artifacts, so the three-block template applies):

```
Scaffolded tdog skills under <owner>/<repo>.

- docs/agents/{README,issue-tracker,triage-labels,output-format,review,lifecycle-initiative,domain}.md
- docs/adr/NNNN-issues-branch-from-parent-integration-branch.md  (NNNN = the slot chosen at write time)
- ## Agent skills block in <CLAUDE.md|AGENTS.md>

> Next step: `<host-prefix>triage`. Survey the tracker and confirm the labels resolve.
```

## Verification

After a fresh run in a previously-unconfigured repo, all of the following should be true:

1. `ls docs/agents/` shows `README.md`, `issue-tracker.md`, `triage-labels.md`, `output-format.md`, `review.md`, `lifecycle-initiative.md`, `domain.md`.
2. The link under “Integration branches” in `docs/agents/README.md` resolves to the chosen integration-branch ADR. A rerun reuses the same ADR.
3. `CLAUDE.md` (or `AGENTS.md`) links the workflow and interview setting. Check the stored choice matches Section C and a rerun preserves it.
4. No template placeholders remain in the generated files.
5. `gh label list` includes all seven state labels, `in-progress`, the four `size:*` labels, the three category labels (including `cleanup`), `roadmap` and the five `wayfinder:*` labels.
6. `/wayfinder`, `/triage`, and `/decompose` against fresh work run without complaining about missing doc paths.

## What this skill does NOT do

- It does not edit the workflow skills under `skills/`. Those are the published library; the user's repo's `docs/agents/` is the configuration surface.
- It does not seed `CONTEXT.md` or any ADR other than the integration-branch one. `/grill-with-docs` is the producer for both.
- It does not create initial specs or initiatives. `/to-spec` is the producer.
- It does not support tracker backends other than GitHub. Local markdown, Linear, Jira, and GitLab would need adapter work in the consumer skills (`/wayfinder`, `/triage`, `/decompose`, `/finish`, `/to-spec`, `/review-pr`, `/check`) before they could be offered here. The local-markdown template file at `templates/agents/issue-tracker-local-markdown.md` is kept as forward-compatible scaffolding for that future work.
