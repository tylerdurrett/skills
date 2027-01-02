---
name: finish
description: Verify and land one task, slice or feature PR, close the issue and clean up safely. Use when asked to ship, land, merge, promote or defensively close a task, or when auto-feature sends a reviewed slice to its feature branch. Initiatives close manually.
---

# Finish

A direct `finish` request authorizes merging the identified PR and cleaning up once checks pass. Honor explicit holds and review-only requests. Clarify an ambiguous target, a material change to the authorized work or a defensive closure separately.

A single tier-aware finish skill. The user says "ship the thing"; the skill reads the input's `size:*` label and picks the right mechanics. Name where the code landed. Merging to `main` does not deploy it.

| Tier              | What `/finish` does                                                                                                                                                |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `size:task` (PR open)    | Squash-merge the PR, sync the local base branch, close the task, prune the local feature branch.                                                            |
| `size:task` (no open or merged PR) | Offer a defensive close: strip active-state labels and close the task on the tracker, no git operations. Use when the work was absorbed elsewhere or dropped. |
| `size:slice`      | Verify prerequisites, land on the feature branch or `main` for standalone work, close the slice and prune locally when safe. Only [auto-feature slices](#automatic-slice-merges) can land automatically. |
| `size:feature`    | Verify in-scope children landed, reuse or open promotion PR onto `main`, honor merge authorization, close the feature, delete the local feature branch, tick the parent initiative's `<!-- progress-comment:initiative -->` row if any. |
| `size:initiative` | Refuse. Initiatives close manually; see [docs/agents/lifecycle-initiative.md](../../../docs/agents/lifecycle-initiative.md).                                       |

This skill is stateful at the promotion tiers but presents as a single invocation: it detects whether a promotion PR already exists and whether it has been merged, and resumes from the right step. Re-running is always safe.

## Hard rules

- **One spec per invocation.** Even if multiple ship candidates are ready, stop after one.
- Treat a verified [roadmap](../../../docs/agents/README.md#roadmaps) parent as context only. Skip parent progress and DAG updates for it.
- Never merge children implicitly or deploy. Follow [handoff rules](../../../docs/agents/output-format.md) for every suggestion, using `@finish 42` in Codex or `/finish 42` in Claude.
- **Strict-stop on a dirty working tree.** Surface what's there and ask the user; do not auto-restore.
- **Refuse merges with failing checks or unresolved review.** "I'm happy with it" doesn't override CI. The user merges manually with `gh` directly if they want to override.
- **Tasks use squash.** Use `--delete-branch` and local cleanup only when safe under T4–T6. Squashed commits have different IDs.
- **At the slice/feature tier: merge commit (`gh pr merge --merge`), safe local-branch delete (`-d`, never `-D`).** A merge commit on the promotion target preserves the per-child PR history. If `-d` refuses, that is signal: stop and ask.
- **Do not delete the remote integration branch at the slice/feature tier.** Leaving it on origin preserves an emergency rollback path. A future cleanup sweep removes the remote branch after a grace period.
- **Respect worktrees.** Check `git worktree list` before branch changes. Work only in the clean PR worktree or an isolated checkout. Leave unrelated worktrees, occupied branches and active previews untouched. Report skipped cleanup.
- [Delegate all implementation edits](../auto-slice/SKILL.md#delegate-implementation), including authorized repairs for conflicts, failed checks and review findings. As lead, verify the complete revised diff against the issue before resuming merge checks.
- A failed lookup is never evidence that a branch, child, prerequisite or PR is absent. Stop on ambiguity or failed required checks.

## Automatic slice merges

Only the [auto-feature lead](../auto-feature/SKILL.md#land-each-slice) during an authorized implementation run can invoke this path, once per requested slice PR. Verify all of the following before merging.

- The open `size:slice` belongs to the selected scope. Its native parent and `**Part of:**` agree on the active `size:feature`.
- The existing same-repository PR targets that feature's declared `feature/issue-<F>-<slug>` branch from the declared slice branch. Never target `main`, the default branch, a preview or another feature automatically.
- The user has not held the merge. A complete, clean [review-pr](../review-pr/SKILL.md) and passing final checks cover this PR's exact current base and head. A skipped review never qualifies.

This authorizes only that slice merge in P6. Apply the usual promotion checks. Wait for pending CI and recheck. On failed or uncertain conditions, keep the PR open, report the blocker to the lead and retry after resolution. Never fall back to a different target.

## Before any merge

1. Verify the PR's repository, head and base against the [branch rules](../../../docs/agents/README.md#integration-branches). Check native dependencies and `Blocked by #<N>`. Require prerequisites to have landed on the target.
   For slices under a feature, follow [auto-feature](../auto-feature/SKILL.md#prepare) for unmarked dependencies and legacy sub-issue order. Check each prerequisite commit against the fetched target with `git merge-base --is-ancestor`. Inspect `<base-sha>..<head-sha>` for stacked sibling commits. Stop if any would land implicitly.
2. Run [review-pr](../review-pr/SKILL.md) unless explicitly skipped or already clean for the current base and head SHAs. Require its [final checks](../review-pr/SKILL.md#final-checks) on the proposed merge even on opt-out. Resolve serious findings before merging. Mark workflow drafts ready only after these checks and any preview reconciliation pass. Ask before changing a manually drafted PR.
3. Verify that the direct request covers this revision and target or that the [automatic slice rules](#automatic-slice-merges) apply. Do not ask twice. Immediately recheck the target, both SHAs, mergeability, CI, review status and branch protection. For previews also verify the feature tip still matches the commit reconciled in P4. Stop for conflicts, pending or failed checks and unresolved reviews. If either SHA moved, repeat reconciliation as needed and the review and checks [review-pr requires](../review-pr/SKILL.md#final-checks), then reassess authorization. Never bypass protections or enable GitHub auto-merge.
4. Verify `gh pr view <PR#> --json state,mergeCommit` reports `MERGED` before closing issues or cleaning up.

## Step 1: Identify the spec and dispatch

If the user passed an issue number `<N>`, use it. For a PR, read its exact `Closes`, `Fixes` or `Resolves` reference and head branch. Ask about conflicting matches. Otherwise infer from the branch.

- `feat|fix|refactor|chore/issue-<N>-<slug>` -> task ship for `<N>`.
- `slice/issue-<N>-<slug>` -> slice ship for `<N>`.
- `feature/issue-<N>-<slug>` -> feature ship for `<N>`.
- `preview/issue-<N>-<slug>` -> feature preview for `<N>`.
- Anything else -> ask the user.

Read the spec's size label:

```bash
gh issue view <N> --json state,title,labels --jq '[.labels[].name] | map(select(startswith("size:"))) | .[0]'
```

- `size:task` -> [Task-tier flow](#task-tier-flow).
- `size:slice` or `size:feature` -> [Promotion flow](#promotion-flow-slice-and-feature).
- `size:initiative` -> refuse:
  > Initiatives close manually. The maintainer decides when the initiative's Definition of done is met. See `docs/agents/lifecycle-initiative.md`.
- Missing or unrecognized -> refuse and recommend `triage` with the issue number to size it.

Verify the repository, issue, head and target before resuming a merged PR's cleanup. If the issue is `CLOSED` without that merge, stop without writes.

## Task-tier flow

The closing bracket of a task's implementation PR, regardless of parent kind. The flow branches on whether a matching open or merged PR exists:

- **PR exists**: squash an open PR, sync the base and prune the task branch where safe, then verify closure. Steps T1 through T8.
- **No open or merged PR**: defensive close on the tracker, no git operations. Step T1d.

GitHub's `Closes #<N>` keyword only auto-closes when a PR merges into the repo's default branch. A task with a parent can target an [integration branch](../../../docs/agents/README.md#integration-branches). Always verify closure.

### T1. Identify the PR (or route to defensive close)

Use a directly named open or merged PR. For an issue number `<N>` or an abandoned PR, search all pages for a matching head or exact closing reference.

```bash
gh api --paginate 'repos/{owner}/{repo}/pulls?state=all&per_page=100' --jq '
  .[] | select((.head.ref | test("^(feat|fix|refactor|chore)/issue-<N>-"))
    or ((.body // "") | test("(?i)\\b(close[sd]?|fix(es|ed)?|resolve[sd]?):?\\s+#<N>\\b")))
  | {number,title,state,merged_at,head:.head.ref,base:.base.ref,body,html_url}' || exit 1
```

- One open match -> continue to T2. For a verified merged match (`merged_at` set), resume T5.
- Multiple open or merged matches -> stop and ask which PR.
- None, or only closed unmerged PRs -> mention any abandoned PRs and offer [T1d: Defensive close](#t1d-defensive-close-no-open-pr).

### T2. Sanity-check the PR

```bash
gh pr view <PR#> --json number,state,isDraft,mergeable,baseRefName,baseRefOid,headRefOid,statusCheckRollup,reviewDecision,headRefName,body,url
```

Halt with a clear message if any of these fail:

- `state` is not `OPEN` -> already merged or closed; ask the user.
- `mergeable` is `CONFLICTING` or a required check failed -> stop the merge and report the blocker. If repairs are authorized, delegate them and repeat T2 on the new revision.
- `reviewDecision` is `CHANGES_REQUESTED` -> stop. Honor any required review.

Parse the PR body for the closing reference (`Closes #<N>`, `Fixes #<N>`, `Resolves #<N>`). Capture `<N>`. If absent, surface and ask whether to proceed without the issue-close step.

`<base-branch>` is the PR's `baseRefName`.

Summarize the PR (number, title, base, head, the issue it closes) and check for open children before proceeding. Resolve in-scope children first.
Unless repairs are already authorized, get confirmation before `review-pr` edits the PR or pushes changes. A direct finish request covers the merge in T4.

### T3. Verify clean working tree

```bash
git status --porcelain
```

If output is non-empty: stop, show the user, suggest `git restore`/`git stash`/`git add && git commit` without acting on any of them, ask the user to clean up and re-run.

### T4. Merge

Apply [Before any merge](#before-any-merge) and verify the task and target. Use `--delete-branch` only for a disposable task branch pointing at the approved head, when switching to the base and deleting both local and remote task branches are safe. Otherwise omit it and defer branch cleanup.

```bash
gh pr merge <PR#> --squash --delete-branch --match-head-commit <head-sha>
```

If the merge fails (race against another push, protected-branch policy), surface the error and stop.

### T5. Sync the local base branch and close the task issue

Skip local sync and pruning if they would disrupt a worktree or preview. Continue tracker cleanup once the merge is verified.

```bash
git fetch origin <base-branch>
git checkout <base-branch>
git pull --ff-only origin <base-branch>
```

If the local base branch refuses to fast-forward, stop.

Then close the task issue:

```bash
gh issue view <N> --json state -q .state
```

- If `OPEN`: strip the active-state labels and close with a comment:

  ```bash
  gh issue edit <N> --remove-label "ready-for-agent" --remove-label "in-progress"
  gh issue close <N> --comment "Shipped via #<PR#>."
  ```

  When `<base-branch>` is any non-`main` integration branch, extend the comment: `"Shipped via #<PR#>. Will reach \`main\` when parent #<P> ships upward."` Derive `<P>` from the branch name (the embedded issue number):

  ```bash
  declaring_parent=$(printf '%s\n' "<base-branch>" | grep -oE 'issue-[0-9]+' | grep -oE '[0-9]+')
  ```

  `<P>` here is the immediate ancestor whose body declared `<base-branch>`. Under the recursive rule (the integration-branch ADR) the chain may be deeper (slice -> feature -> main), but the comment names only the immediate parent because that is the next promotion step the task is waiting on.

- If GitHub already closed the task on merge, remove any remaining `ready-for-agent` or `in-progress` label. Avoid duplicate comments.

Closing the sub-issue is enough on the parent side: GitHub's native sub-issue rollup on the parent's panel updates implicitly when a child closes. There is no separate parent-side write to perform at this tier.

If no closing reference was found in T2, skip the issue-close step entirely and note in the final report that no issue was closed.

Then refresh the parent's DAG (best-effort) — see [Refresh the parent's Sub-issue DAG](#refresh-the-parents-sub-issue-dag-best-effort). The task's parent is its body's `**Part of:** #<P>` line; if absent (orphan task), skip.

### T6. Delete the local feature branch

Only for a verified squashed task, after switching off the branch. First confirm `git rev-parse refs/heads/<head-branch-name>` still equals the merged PR head SHA. Skip if the branch is occupied, has moved or belongs to another worktree.

```bash
git branch -D <head-branch-name>
```

`-D` is correct here: squash merge means the feature branch's commits are not byte-identical to anything on the base, so `-d` refuses. The PR being MERGED on the remote is the authority.

If the local branch does not exist (already cleaned up, or worked from a different machine), skip silently.

### T7. Re-verify clean working tree

```bash
git status --porcelain
```

Defense-in-depth: T3 already guaranteed a clean entry, and `checkout` / `pull --ff-only` / `branch -D` should not introduce dirt under normal conditions. If output is non-empty, surface it and tell the user to investigate.

### T8. End-of-run output (task tier)

Use [output-format.md](../../../docs/agents/output-format.md). Name the task in plain English and link the PR and issue. For existing siblings, recommend the next eligible action in dependency order. If this was the last child, recommend finishing the parent when ready. Stop for a standalone task, including one under a roadmap.

### T1d. Defensive close (no open PR)

Routed to from T1 when no matching open or merged PR exists. The skill closes the task on the tracker only; no git operations.

Fetch the task to confirm it's the right shape:

```bash
gh issue view <N> --json number,state,title,labels,body
```

- `state` must be `OPEN`. If `CLOSED`, tell the user the task is already closed and stop; do not touch labels on a closed issue (GitHub preserves them as historical record).
- The size label was already verified as `size:task` in Step 1; no re-check needed here.
- If the task is itself a parent with open sub-issues (`gh api repos/{owner}/{repo}/issues/<N>/sub_issues`), refuse: close the children first individually, then re-run.

Surface the situation to the user and confirm before writing:

> No open PR was found for task #<N> ("<title>"). Common reasons:
>
> - The work was absorbed into another PR and the task is no longer needed.
> - The scope was dropped or no longer relevant.
> - A PR exists without a closing reference. If so, identify it first.
>
> Want me to close #<N> defensively? I will strip `ready-for-agent` / `in-progress` and post a close comment. No branches or PRs are touched.

Wait for confirmation. The user may supply a reason ("absorbed into #99", "no longer relevant after schema change"); use it verbatim in the close comment when given. Otherwise default to "Closed defensively (no PR shipped)."

On confirmation:

```bash
gh issue edit <N> --remove-label "ready-for-agent" --remove-label "in-progress"
gh issue close <N> --comment "<reason>"
```

`--remove-label` is no-op-safe; missing labels don't error.

Refresh any existing parent DAG as in T5 using `node .agents/skills/dag/recolor.mjs <P>` from the repo root. Use the same handoff as T8.

```
Closed task #<N> defensively: <task title in plain English>.

- <issue URL>

> Next step: <derived per the rules below>.
```

Follow the next-step rules in T8.

Derive the parent from the task body's `**Part of:** #<P>` line if present.

## Promotion flow (slice and feature)

Land the slice or feature on the [nearest parent integration branch](../../../docs/agents/README.md#integration-branches) or `main` for standalone slices and features, then close that spec and clean up locally.

Detect existing PRs across all states, including previews. Resume existing work without duplicate PRs, comments or closures.

| Closing spec       | Promotion target                       |
| ------------------ | -------------------------------------- |
| Standalone slice, including one under a roadmap | `main` |
| Slice under a feature | the feature's integration branch    |
| Feature            | `main`                                 |

### P1. Verify all native sub-issues are closed

A slice normally has one PR and no task issues. Keep checking any existing children, including legacy tasks. For features, verify in-scope slices actually landed on the feature branch. A closed issue alone cannot establish that. On a merged retry, use the recorded PR head from P4 if the source branch is gone.

Partition open children into **blocking** (real scope that must land before promotion) and **deferred** (`cleanup`- or `deferred`-labeled housekeeping — typically out-of-scope findings parked during other work, explicitly future work):

```bash
owner_repo=$(gh repo view --json nameWithOwner -q .nameWithOwner)
open_blocking=$(gh api --paginate "repos/${owner_repo}/issues/<N>/sub_issues" \
  --jq '.[] | select(.state == "open") | select([.labels[].name] | (index("cleanup") or index("deferred")) | not) | "#\(.number) — \(.title)"')
open_deferred=$(gh api --paginate "repos/${owner_repo}/issues/<N>/sub_issues" \
  --jq '.[] | select(.state == "open") | select([.labels[].name] | (index("cleanup") or index("deferred"))) | "#\(.number) — \(.title)"')
```

Check that the deferred list contains only agreed follow-up work. Treat in-scope blockers as blocking even when tagged `cleanup`.

If `open_blocking` is non-empty, stop and tell the user:

> Parent #<N> still has open sub-issues. Resolve blocking work in dependency order and finish each PR separately.
> <list>

Do not force-close children. Finish each child separately.

`open_deferred` does **not** block promotion — deferred work is, by definition, for later. But carry it forward: surface it loudly in the P9 report so it's acknowledged at the gate instead of silently promoted past (this is the anti-burial guarantee — a slice never ships while quietly orphaning the cleanup it spawned). Keep the list for P9.

### P2. Identify the integration branch and verify clean tree

Read the spec body for the integration-branch declaration:

```
**Integration Branch:** `<branch>`
```

If absent, refuse: spec has no integration branch declared, so there is nothing to promote.

Run P3 and P4 before fetching the source. A verified merged PR goes straight to P7 even if its remote source was deleted.

For a new or open PR, inspect the declared branch in its own clean worktree. If the branch is occupied or serving a preview, inspect the fetched ref in isolation. Stop on divergence.

```bash
git status --porcelain
git fetch origin <integration-branch>
git checkout <integration-branch>
git pull --ff-only origin <integration-branch>
```

Working tree must be clean. Local integration branch must match `origin/<integration-branch>` after the fast-forward.

### P3. Resolve the promotion target

For a `size:feature` -> `main`.

For a slice, set `native_parent` to the verified same-repository parent number or `none` only after confirming no native parent. Stop on lookup failure or conflicting links. A slice with no parent or a `roadmap` parent targets `main`. A feature parent requires a matching `**Part of:**` line and its declared integration branch.

```bash
resolve_promotion_target() {
  local issue=$1
  local size=$2
  if [ "$size" = "size:feature" ]; then
    echo "main"; return
  fi
  local body
  body=$(gh issue view "$issue" --json body -q .body) || return 1
  local part_of
  part_of=$(printf '%s\n' "$body" | grep -oE '^\*\*Part of:\*\* #[0-9]+' | grep -oE '[0-9]+' | head -1)
  local parent=${3:-} roadmap
  [ -n "$parent" ] || return 1
  [ -z "$part_of" ] || [ "$part_of" = "$parent" ] || return 1
  [ "$parent" = none ] && { echo "main"; return; }
  roadmap=$(gh issue view "$parent" --json labels -q 'any(.labels[]; .name == "roadmap")') || return 1
  [ "$roadmap" = true ] && { echo "main"; return; }
  [ "$part_of" = "$parent" ] || return 1
  local parent_body
  parent_body=$(gh issue view "$parent" --json body,labels -q 'select(any(.labels[]; .name == "size:feature")) | .body') || return 1
  local branch
  branch=$(printf '%s\n' "$parent_body" \
    | grep -oE '^\*\*Integration Branch:\*\* `?[^`[:space:]]+' \
    | head -1 \
    | sed -E 's/^\*\*Integration Branch:\*\* `?//; s/`?$//')
  [ -n "$branch" ] && { echo "$branch"; return; }
  return 1  # A feature parent requires a verified branch.
}

promotion_target=$(resolve_promotion_target <N> <size> "${native_parent:-}") || exit 1
```

Surface `<promotion-target>` to the user before continuing so a misconfigured parent chain is caught early.

### P4. Detect an existing promotion PR

Look up exact closing references and PR heads across all states. For a feature, include `preview/issue-<F>-<slug>` and the declared integration branch. Stop on conflicting matches, repository or target mismatches. Reuse the existing PR.

```bash
matches=$(gh api --paginate 'repos/{owner}/{repo}/pulls?state=all&per_page=100' --jq '
  .[] | select(.head.ref == "<integration-branch>" or (.head.ref | startswith("preview/issue-<N>-"))
    or ((.body // "") | test("(?i)\\b(close[sd]?|fix(es|ed)?|resolve[sd]?):?\\s+#<N>\\b"))) | .number') || exit 1
while IFS= read -r pr; do
  [ -n "$pr" ] || continue
  gh pr view "$pr" --json number,state,url,mergedAt,mergeCommit,headRefName,headRefOid,baseRefName,baseRefOid,isCrossRepository,isDraft,body || exit 1
done <<< "$matches"
```

Branch on the result:

- **No PR exists** -> run P2's branch checks, then P5 (open one).
- **PR exists, `OPEN`** -> run P2's branch checks, reconcile any feature preview below, then go to P6.
- **PR exists, `MERGED`** -> skip to P7 (final cleanup).
- **PR exists, `CLOSED` and not merged** -> unusual. Stop and ask before proceeding.

For an open **feature preview** PR, follow the [branch rules](../../../docs/agents/README.md#integration-branches) on every attempt, even after draft status ends. Reconcile the latest landed feature into the preview. [Delegate any conflict resolution or integration edits](../auto-slice/SKILL.md#delegate-implementation). Verify every landed slice is represented and retain only intentional integration fixes. Run integration tests on changes. Use the reconciled preview as the PR head in P6 and P7.

### P5. Open the promotion PR

Confirm the branch contains the requested implementation. For a slice describe the actual change and acceptance criteria. For a feature, derive child references from the merge commits since the branch forked off `<promotion-target>`.

```bash
git log --merges "origin/${promotion_target}..${integration_branch}" --pretty='format:%s'
```

Use those merge-commit subjects to populate the body. For a standalone change omit the children section and adapt the test plan to the slice.

```bash
gh pr create \
  --base <promotion-target> \
  --head <integration-branch> \
  --title "feat: ship #<N> — <spec-title>" \
  --body "$(cat <<'EOF'
## Summary

Promotes integrated work for #<N> from `<integration-branch>` to `<promotion-target>`.

Closes #<N>

## Children shipped

<bulleted list derived from merge commits on the integration branch>

## Test plan

Verify the combined result before merge, even when the child PRs have their own coverage.

- [ ] Diff `<integration-branch>` against `<promotion-target>` covers the agreed scope and any landed child changes
- [ ] CI on the integration branch is green
- [ ] Spot-check one or two end-to-end flows that exercise the integrated work
EOF
)"
```

When `<promotion-target>` is not `main`, add a one-line note in the body such as "Targets `<promotion-target>`; will reach `main` when the parent ships." so reviewers do not expect a prod deploy.

Surface the new PR URL.

### P6. Merge the verified PR

Apply [Before any merge](#before-any-merge). Show the PR head, target, issue and review outcome. Proceed on the direct finish request or, under auto-feature, only for an [eligible slice](#automatic-slice-merges). Return blockers to the lead when ineligible. For a hold or review-only request, leave the PR open and provide the URL and command to resume.

Run `gh pr merge <pr-number> --merge --match-head-commit <head-sha>`. Wait for completion. If the merge fails, surface the error and recheck PR state before any retry. Delegate authorized repairs and repeat verification. After a successful merge continue to P7 in this invocation.

### P7. Final cleanup

Verify the PR state is `MERGED` with the expected head and target before cleanup. Fetch the target and confirm it includes the PR's merge commit.

```bash
git fetch origin <promotion-target>
git log "origin/${promotion_target}" --oneline -5
git merge-base --is-ancestor <merge-commit> "origin/${promotion_target}"
```

For an automatic slice merge, including on resume, compare the merge commit's parents (`git show -s --format=%P <merge-commit>`) with the base and head SHAs recorded by review-pr. `--match-head-commit` pins only the head. If the base raced or evidence is missing, report it and block dependents. Use fresh independent reviewers and the [review-pr checks](../review-pr/SKILL.md#final-checks) on the actual landed diff and tree before proceeding. Never re-merge or rewrite history.

Then:

1. **Close the spec issue if open:**

   ```bash
   gh issue view <N> --json state -q .state
   ```

   - If `OPEN`: remove the `in-progress` label, then close with a comment:
     ```bash
     gh issue edit <N> --remove-label "ready-for-agent" --remove-label "in-progress"
     gh issue close <N> --comment "Promoted to <promotion-target> via PR #<pr-number>."
     ```
   - If already closed, strip any remaining active labels without a second close comment.

   In either case, verify the issue is closed and both labels are gone. Retry incomplete tracker updates without repeating the merge.

2. **Switch off the integration branch and delete it locally:**

   Only in the clean PR worktree when the base is free and no running preview would be disrupted. Verify the local branch still matches the merged PR head and is fully included in the target before `-d`. Otherwise skip local cleanup, report why and continue tracker updates.

   ```bash
   git checkout <promotion-target>
   git pull --ff-only origin <promotion-target>
   git branch -d <merged-pr-head-branch>
   ```

   If `git branch -d` refuses, stop pruning and surface the refusal verbatim. Never retry with `-D`.

3. **Do not delete the remote integration branch.** It stays on origin until a future grace-period sweep.

4. **Refresh the parent's DAG (best-effort)** — see [Refresh the parent's Sub-issue DAG](#refresh-the-parents-sub-issue-dag-best-effort). The parent is this spec's `**Part of:** #<P>` line. Skip for orphans, roadmaps or a parent outside a named subset.

### P8. Tick the parent's progress comment (best-effort, feature tier)

Skip this step for roadmap parents. Otherwise check whether the closed spec has a parent with a sticky progress comment to tick. Only initiatives carry `<!-- progress-comment:initiative -->`, so this step only does work at the feature tier; at the slice tier (parent is a feature) the lookup falls through to a silent skip.

Best-effort, loudly logged on failure, never blocks close:

```bash
parent_num=<N>
parent_body=$(gh issue view "$parent_num" --json body -q .body)
gp_num=$(printf '%s\n' "$parent_body" | grep -oE '^\*\*Part of:\*\* #[0-9]+' | grep -oE '[0-9]+' | head -1)

# Orphan parent -> silent skip.
if [ -n "$gp_num" ]; then
  gp_size=$(gh issue view "$gp_num" --json labels --jq '[.labels[].name] | map(select(startswith("size:"))) | .[0]')
  case "$gp_size" in
    size:initiative) marker="<!-- progress-comment:initiative -->" ;;
    size:feature)    marker="" ;;  # features carry no marker; silent skip
    *)
      echo "Loud: grand-parent #${gp_num} has size '${gp_size:-<none>}'; no progress-comment marker applies. Skipping tick."
      marker=""
      ;;
  esac

  if [ -n "$marker" ]; then
    gp_comment_id=$(gh api --paginate "repos/${owner_repo}/issues/${gp_num}/comments" \
      --jq ".[] | select(.body | startswith(\"$marker\")) | .id" | head -1)

    if [ -z "$gp_comment_id" ]; then
      echo "Loud: grand-parent #${gp_num} is missing its ${marker} comment — cannot tick #${parent_num}. Re-seed by hand if you want the historical row."
    else
      existing=$(gh api "repos/${owner_repo}/issues/comments/${gp_comment_id}" --jq .body)
      updated=$(printf '%s\n' "$existing" | sed -E "s/^- \[ \] #${parent_num} — (.*)$/- [x] #${parent_num} — \1/")
      if [ "$existing" = "$updated" ]; then
        echo "Loud: no '- [ ] #${parent_num} — ...' row found in grand-parent #${gp_num}'s ${marker} comment — nothing ticked. The spec is closed; only the comment is stale."
      else
        gh api -X PATCH "repos/${owner_repo}/issues/comments/${gp_comment_id}" -f body="$updated" \
          || echo "Loud: PATCH to tick row on grand-parent #${gp_num}'s ${marker} comment failed. The spec is closed; the row is stale."
      fi
    fi
  fi
fi
```

Every branch falls through to P9. Closure has already succeeded by the time this block runs; a stale checkbox on the grand-parent is not worth blocking on.

Keep parent tracking independent of local branch cleanup so a retained worktree cannot hide a completed feature.

### P9. End-of-run output (slice / feature tier)

Under auto-feature, return the PR, merge commit, target, issue status and remaining blockers to the feature lead for one handoff.

Use [output-format.md](../../../docs/agents/output-format.md) to report where the code landed.

- Slice -> "Slice #<N> integrated into the <feature-title> feature." For a standalone slice, name `main`.
- Feature -> "Feature #<N> merged to `main`." Leave deployment separate.

Links: promotion PR URL, closed spec URL, parent's ticked row when applicable.

If `open_deferred` (from P1) is non-empty, add a **Deferred work carried forward** line listing those issues — the cleanup/findings this spec spawned that are now promoting un-addressed. They didn't block the ship, but the reader should know they're outstanding:

```
> Deferred work carried forward — #<N> <title> · ...
```

Next step:

- When sibling slices remain, recommend the next eligible slice or open PR in dependency order. Leave the choice to the user.
- When all required slices have landed, recommend `finish` on the parent feature.
- Feature whose parent initiative still has open siblings -> note the initiative remains open for manual closure when its Definition of done is met.
- For completed standalone work, stop.

## Refresh the parent's Sub-issue DAG (best-effort)

Shared by both flows (task tier in T5, slice/feature tier in P7). When a child closes/merges, the custom Mermaid DAG that `/dag` may have written onto the **parent's** body goes stale — unlike GitHub's native rollup, it does not auto-update. So after the close, recolor it:

```bash
node "$(git rev-parse --show-toplevel)/.agents/skills/dag/recolor.mjs" <P>
```

`<P>` is the just-closed spec's parent (derived per the calling step). The script is a **no-op** if the parent has no `## Sub-issue DAG` section, so DAGs stay opt-in per parent — nothing is created where none existed.

Rules, mirroring P8's progress-comment tick:

- **Best-effort, never blocks the ship.** The close already succeeded by the time this runs. On any failure, log loudly and continue to the end-of-run output; a stale chart is not worth undoing a merge.
- **Conditional / idempotent.** Only an existing chart is touched, and only its node colors; re-running is safe.
- **Skip for orphans and roadmap parents.** Refresh only a verified spec parent.

See [the dag skill's recolor section](../dag/SKILL.md#refreshing-colors-only-the-recolormjs-fast-path) for what the script does and why it's safe to run concurrently.

## What this skill does NOT do

- It does not close initiatives. Initiatives close manually; see [docs/agents/lifecycle-initiative.md](../../../docs/agents/lifecycle-initiative.md).
- It does not delete the remote integration branch at the slice/feature tier. That is a deliberate later action, possibly a future cleanup-sweep skill.
- Finishing a parent never merges its children. Auto-feature invokes finish separately for each eligible slice.
- It does not roll back a merged promotion. If something goes wrong post-merge, the rollback path is `git revert` on `<promotion-target>` plus the still-present remote integration branch.
- It does not start the next task. Use `/implement <N>` for that.
- It does not override merge style. Task tier is squash; slice/feature tier is merge commit. The shapes carry different audit-trail intent.
- It does not auto-restore a dirty working tree. Strict-stop, ask, defer to the user.

## Verification

Manual end-to-end checklist: what to run, what to inspect, what "correct" looks like.

### Task tier: happy path

1. Open a PR for a `size:task` issue (e.g. via `/implement <N>`), get it to clean CI + clean review.
2. Run `/finish <N>` (or `/finish <PR#>`). Steps T1–T7 should complete: PR squash-merged with `--delete-branch`, base branch fast-forwarded, task issue closed with the "Shipped via #<PR#>" comment, matching disposable task branch pruned when safe.
3. **Inspect the tracker:** the task issue is `CLOSED`. The `ready-for-agent` and `in-progress` labels are stripped. The parent slice/feature panel reflects the closed sub-issue (via GitHub native rollup).
4. **Inspect the next-step block.** For linked work, show the next eligible sibling or parent in the host’s command syntax.

### Task tier: defensive close (no open PR)

1. Pre-conditions: a `size:task` `<N>` is `OPEN`, no open PR references `Closes #<N>`. Typical reason: the work was absorbed into another PR, or the scope was dropped.
2. Run `/finish <N>`. T1 finds no open or merged match and routes to T1d, even with an abandoned PR. The skill surfaces the situation, lists the common reasons, and asks for confirmation before any tracker writes.
3. On confirmation, the task is closed with the `ready-for-agent` / `in-progress` labels stripped and a close comment posted (default `"Closed defensively (no PR shipped)."`, or a user-supplied reason verbatim).
4. **Inspect the tracker:** task is `CLOSED`. No branches were created or deleted.
5. **Outcome line** reads "Closed task #<N> defensively: <title>." Next-step block follows the same parent-rollup rules as T8.

### Slice tier: happy path (child of a feature)

1. Pre-conditions: a `size:slice` `<S>` with `**Integration Branch:** slice/issue-<S>-<slug>` and `**Part of:** #<F>` where `<F>` is a `size:feature` declaring its own `**Integration Branch:**`. The slice has one reviewed PR and requires no task issues.
2. Run `/finish <S>`. Promotion target resolves to `feature/issue-<F>-<slug>` (the feature's branch). Reuse the existing slice PR with `--base feature/issue-<F>-<slug>`. P1–P7 close the slice; P8 silent-skips (features carry no progress-comment marker, so there's nothing to tick).
3. **Inspect the tracker:** the slice issue is `CLOSED`. The feature panel reflects the closed sub-issue. The feature itself is **not** closed.
4. **Outcome line** names the slice and feature in plain English and makes clear that integration is intermediate.

Repeat with a missing `Part of` line but a native feature parent, then with an unlanded sibling in the stack. Both must stop before merge. A verified roadmap parent instead targets `main` without any roadmap edits.

### Automatic landing during auto-feature

1. Run two independent slices and a third that depends on the first. Verify separate review-pr results. The first passing slice lands without a prompt. Its issue closes and the dependent starts from the updated feature branch.
2. If the second slice was reviewed against the old base, require the review and checks [review-pr requires](../review-pr/SKILL.md#final-checks) for the new base before landing. Hold a skipped review, failed check, mismatched target or out-of-scope slice. Resume after a merge but before issue closure and verify cleanup runs once.
3. Require a fresh review-pr on the whole feature against `main` after the slices land. Keep that PR open. A named subset must never promote the feature. A direct auto-slice run leaves its PR open.

### Feature tier: merge to main

1. Pre-conditions: a `size:feature` `<F>` with `**Integration Branch:** feature/issue-<F>-<slug>`. All slices closed. `**Part of:** #<I>` references a `size:initiative`. The initiative has a `<!-- progress-comment:initiative -->` comment with a `- [ ] #<F> — <title>` row.
2. Run `/finish <F>`. Promotion target resolves to `main`. PR opens with `--base main`. P1–P7 close the feature; P8 ticks the initiative's row.
3. **Inspect the initiative's sticky comment:** the matching row is now `- [x] #<F> — <title>` (only the leading `[ ]` flipped; the title is preserved). Other rows are unchanged.
4. **Outcome line** names the merge to `main` and leaves the initiative open for manual closure.

Repeat with an existing preview PR. Confirm it was reconciled and reviewed against the latest target before merging, without creating a second PR. A moved head, failing checks or unresolved review must prevent a merge. On retry after merge with the remote source deleted, verify cleanup resumes without duplicate writes or disturbing another worktree.

### Initiative tier: refusal

1. Run `/finish <I>` on a `size:initiative`.
2. The skill refuses with the manual-closure explanation and links to `docs/agents/lifecycle-initiative.md`. No tracker writes, no git operations.

### Missing size label: triage nudge

1. Run `/finish <N>` on an issue with no `size:*` label.
2. The skill refuses and recommends `triage` with the issue number to size the spec before shipping.

If any step surfaces drift, fix the skill in a follow-up rather than the issue; the skill is the source of truth.
