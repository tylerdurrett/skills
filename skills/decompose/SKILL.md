---
name: decompose
description: Breaks an initiative into features or a feature into slices on GitHub and automatically reviews and repairs the plan. Use when the user requests decomposition or approves it within auto-feature.
---

# Decompose

Tier-aware decomposition. Reads the input spec's `size:*` label and produces children one tier smaller, attached as native GitHub sub-issues.

| Input             | Children produced                                         |
| ----------------- | --------------------------------------------------------- |
| `size:initiative` | `size:feature` children                                   |
| `size:feature`    | `size:slice` children                                     |
| `size:slice`      | None. Plan implementation steps internally in auto-slice. |
| `size:task`       | None. If ready, recommend `implement <N>` here.           |

Run [triage](../triage/SKILL.md#per-spec-triage) inline for child issues, then [check](../check/SKILL.md) on the parent. Never create task issues to plan a slice.

Declare [integration branches](../../../docs/agents/README.md#integration-branches) during triage. Leave branch creation to the execution driver on first use.

For tracker mechanics see [docs/agents/issue-tracker.md](../../../docs/agents/issue-tracker.md); for label vocabulary see [docs/agents/triage-labels.md](../../../docs/agents/triage-labels.md); for the canonical end-of-run output see [docs/agents/output-format.md](../../../docs/agents/output-format.md).

## When to use

- An aligned `size:initiative` or `size:feature` is ready to break down. After a long discussion or when context is tight, [recommend a fresh session or compaction](../../../docs/agents/output-format.md#sessions) before starting.

## When NOT to use

- For a slice or task, [recommend the next step](../../../docs/agents/output-format.md) for its size and stop.
- Respect closed work, intentional holds and unresolved blockers. Only reopen a prematurely closed parent when the user requests it.

## Process

### 1. Fetch the input spec

Pull the spec via `gh issue view <N> --json number,title,body,labels,state,comments`. Read body, labels, any agent brief and comments that update the contract.

If the spec has a parent ([verify the native link and body](../check/SKILL.md#establish-the-baseline-ref-first)), fetch the parent for context (out-of-scope items, Definition of done, surrounding decisions). Don't read sibling children. That's noise.

### 2. Determine the child tier

Read the input's size label:

- `size:initiative` → produce `size:feature` children covering the definition of done
- `size:feature` → produce `size:slice` children covering the user stories

If size or bookkeeping is missing, run inline triage and reroute by size. If the planned breakdown yields just one child, revisit the size first.

### 3. Ground the decomposition

Read `CONTEXT.md` if present and respect ADRs in the touched area. Use the project's domain glossary throughout.
Inspect and, when useful, run linked prototype winners. Distinguish required behavior from exploratory details.

Get up to speed on the project's goals, roadmap, and completed work. The children should fulfill the issue's goals and contribute to the broader objectives through thoughtful, well-designed code and polished UI where relevant.

- **`size:feature` inputs** — use the named modules, types, and packages to ground slices in real files and module boundaries at the [correct baseline ref](../check/SKILL.md#establish-the-baseline-ref-first).
- **`size:initiative` inputs**: codebase exploration is optional. Initiatives are outcome-shaped; feature children are still under-specified at this point.

### 4. Draft the children

On a rerun, [match existing work first](#re-decompose) and propose only the gaps.

Build the per-child plan using these rules:

- **One child per cohesive unit.** Each feature is a user-facing capability. Each slice is a demoable vertical cut that fits one PR, including tests.
- **Vertical slices, not horizontal layers.** Each child cuts through every relevant layer (schema, API, UI, tests). Never a "tests only" or "migration only" child unless that's genuinely the whole shippable unit.
- **Demoable progressions where possible.** Sequence children so each one lands a visible checkpoint. Foundational work (schema, plumbing) goes early; user-visible work follows.
- **Reordering allowed.** Deviate from any implied sequencing in the input spec if a different order is more demoable or testable.
- **Prefer fewer, larger slices.** When breaking a feature into slices, keep related work together when it makes one useful end-to-end demo. Split when each part delivers a distinct outcome worth demonstrating on its own. When in doubt, keep the work together. The exception is a [hard part](../auto-slice/SKILL.md#build-and-review), such as people writing at once: give each one a slice of its own.

Use an independent agent to check the draft decomposition and perform an adversarial review against the issue's goals and broader project context. You may also delegate the decomposition itself to an agent. Address substantive findings before presenting the breakdown to the user.

### 5. Quiz the user

Skip this step if there are no additions. If the user expressly approved autonomous decomposition, including a combined auto-feature run, answer these questions yourself and proceed. Consult the user only on unresolved material decisions. For a design interview, [capture decisions and finalize the same issue](../check/SKILL.md#when-to-ask-the-user) before resuming.

Present the proposed breakdown as a numbered list. For each child show:

- **Title**: short, descriptive.
- **One-line scope**: what this child ships.
- **Blocked by** — list real prerequisites by number.

Ask:

- Does the granularity feel right (too coarse / too fine)?
- Are the dependency edges correct?
- Should any children merge or split?

Iterate until approved.

## Publish children

Apply the [re-decomposition rules](#re-decompose) first. For each missing child, work in dependency order so later children can reference real issue numbers.

1. **Write the body** using the [`/to-spec` template for the child tier](../to-spec/SKILL.md#body-templates). Prepend `**Part of:** #<P>` as the first line of the body. That line is the canonical greppable parent anchor.
   Include the relevant parent decisions, prototype links, and how to verify the result.

2. **Add a `## Blocked by` section** for real prerequisites, one `Blocked by #<N>` per line. Omit the section if there are none. Preserve native order for older linear decompositions that rely on it.

3. **Create the issue**:

   ```bash
   gh issue create \
     --title "<exact child title>" \
     --label "size:<child-tier>" \
     --label "needs-triage" \
     --body-file -
   ```

4. **Attach as a native sub-issue** of the input spec using the [sub-issue attach helper](#sub-issue-attach-helper) below. The native attach is in addition to the body's `**Part of:**` line, not a replacement. The body link is for human readability; the attach gives GitHub the auto-rollup count.

5. **Complete triage inline.** Declare `**Integration Branch:**` directly below `**Part of:**`. Keep `needs-triage` until you verify the saved native attachment, size and both metadata lines. If any check fails, leave the child pending, retain its number for retry and continue with independent siblings. Never mark an unattached child ready.

   Once verified, replace `needs-triage` with the appropriate state. Use `needs-grilling` for new features unless aligned and for slices with open design decisions. Recommend a prototype where useful. Settled slices get `ready-for-agent`.

### Transition the parent's label

On the first successful attachment, swap the parent's state for `in-progress`. For an [initiative](../../../docs/agents/lifecycle-initiative.md), move each matching candidate to the progress comment once.

```bash
gh issue edit <N> \
  --remove-label "needs-triage" \
  --remove-label "ready-for-agent" \
  --remove-label "needs-grilling" \
  --add-label "in-progress"
```

`gh issue edit` tolerates removing labels that aren't present. Verify the saved labels and parent links, including on retries.

## Verify automatically

Run [check](../check/SKILL.md) on the parent, including on reruns. Pass unresolved publishing errors and any unattached issue numbers to avoid duplicates. Return to an approved combined run only after verification succeeds and design decisions are settled.

Use [the handoff rules](../../../docs/agents/output-format.md). Name the parent, link the created or repaired issues and summarize blockers. Give one next action appropriate to the result. Leave implementation to the caller.

## Re-decompose

List existing children in native order, including closed work. Set `parent` to the issue number.

```bash
gh api --paginate "repos/{owner}/{repo}/issues/$parent/sub_issues"
```

Match by title and scope. Check for unattached issues with `**Part of:** #<P>` before retrying a failed run. Reuse them and repair missing links or bookkeeping. Preserve shipped work. Append only missing children. Leave substantive corrections to check and stale child closure to the maintainer.

## Sub-issue attach helper

Reusable procedure for attaching a child issue as a native sub-issue of its parent. GitHub renders the relationship in the parent's Sub-issues panel and tracks the auto-rollup count.

### Call shape

Set `child` and `parent` to issue numbers. Skip verified existing links. The REST endpoint requires the child’s numeric database `id`.

```bash
child_id=$(gh api "repos/{owner}/{repo}/issues/$child" --jq .id) &&
  gh api -X POST "repos/{owner}/{repo}/issues/$parent/sub_issues" -F sub_issue_id="$child_id"
```

Two ways this 422s:

- **Passing `number` instead of `id`**: the API only accepts the database ID.
- **Using `-f` instead of `-F`**: `-f` quotes the value as a string, but `sub_issue_id` must be a typed integer.

### Loud-failure semantics

On any non-2xx response (network error, 422, 404, 403, etc.), log a single line:

```
[sub-issue attach failed] #<child> → #<parent>: <error>
```

Continue independent work. The child already exists. Report any unresolved link as incomplete and preserve its number for retry. Leave new lifecycle specs at `needs-triage` until the attachment is verified.

### One-parent constraint

GitHub permits one parent per child. A 422 may indicate an existing link here or a different parent. Verify the actual parent before treating the operation as successful. Never silently reparent or recreate the child.

## Verification

Manual end-to-end checklist.

1. **Feature.** Child slices have `size:slice`, branch declarations and the right readiness labels. The parent has `in-progress`. Check runs automatically.
2. **Slice or task.** No child issues are created. For ready work, recommend `implement <N>` in a fresh session for a slice or here for a task.
3. **Inspect a child body.** First line is `**Part of:** #<P>` (case-sensitive). Body matches the [`/to-spec` template](../to-spec/SKILL.md#body-templates) for the child tier.
4. **Native sub-issue panel.** `gh issue view <P>` lists each new child in its Sub-issues panel. Auto-rollup count reflects open/closed state.
5. **Re-run on the same parent.** Existing children are preserved; new children are appended only. A failed attachment leaves the same issue pending until a verified retry.
6. **Output.** Confirm unresolved decisions block implementation and a clean run recommends the natural next step without another triage or review command.

If any step surfaces drift, fix the skill in a follow-up. The skill is the source of truth.
