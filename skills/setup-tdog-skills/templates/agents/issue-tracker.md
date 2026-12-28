# Issue tracker: GitHub

Specs (initiatives, features, slices, tasks) for this repo all live as GitHub issues on `<owner>/<repo>`. Use the `gh` CLI for all operations. `gh` resolves the repo automatically from `git remote -v` (the `origin` remote points at `<owner>/<repo>`).

See [labels and sizing](triage-labels.md). Initiatives contain features and features contain slices. Slices and tasks can stand alone. Never generate GitHub tasks to plan a slice.

## Conventions

Before using a bare number from a link, verify the issue or PR belongs to this repository. Keep cross-repository references qualified.

- **Create an issue**: `gh issue create --title "..." --body "..."`. Use a heredoc for multi-line bodies.
- **Read an issue**: `gh issue view <number> --comments`, filtering comments by `jq` and also fetching labels.
- **List issues**: `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'` with appropriate `--label` and `--state` filters.
- **Comment on an issue**: `gh issue comment <number> --body "..."`
- **Apply / remove labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **Close**: `gh issue close <number> --comment "..."`

## When a skill says "publish to the issue tracker"

Update the original issue when one exists, preserving unrelated content. Create a GitHub issue only for new work. Verify the saved body, labels and links.

## When a skill says "fetch the relevant ticket"

Run `gh issue view <number> --comments`.

## Sub-issues

Attach issues to confirmed parents as native GitHub sub-issues. A [roadmap](README.md#roadmaps) can be the parent of a spec of any size.

- The parent's **Sub-issues** panel renders the child.
- The parent's auto-rollup count reflects open/closed state across children.
- The child surfaces in searches qualified by parent (see below).

Each child has at most one parent. GitHub enforces this server-side. Re-attaching an already-attached child returns 422 with a body like `"Issue may not contain duplicate sub-issues and Sub issue may only have one parent"`.

### Attach a child as a native sub-issue

The REST endpoint expects the child's database `id` (numeric), not its human-facing `number`. Resolve the `id` first, then POST. The full procedure (call shape, loud-failure semantics, and the one-parent constraint) lives as a [sub-issue attach helper](../../.agents/skills/decompose/SKILL.md#sub-issue-attach-helper) in the `/decompose` skill. Other skills that link a child to a parent should reuse that helper rather than re-deriving the API contract.

### Search by parent

GitHub indexes the parent relationship as a search qualifier:

```bash
gh issue list --search "parent-issue:<owner>/<repo>#59"
```

This returns every child issue attached as a sub-issue of #59. Combine with `--state` filters as usual.

### When there is no parent

A skill that creates a top-level spec from a freeform conversation that doesn't reference an existing parent has no existing parent issue to attach to. In that case the skill skips the attach call entirely; there is nothing to link to. This is the documented no-parent path for orphan specs at any size.

## Wayfinding operations

A map is one `wayfinder:map` issue. Its tickets are native sub-issues carrying exactly one of `wayfinder:research`, `wayfinder:prototype`, `wayfinder:grilling`, or `wayfinder:task`. Do not add `size:*`, state-axis, or `in-progress` labels to these artifacts.

### Create and order

1. Create the map and tickets with `gh issue create`.
2. Attach each ticket with the [sub-issue helper](#attach-a-child-as-a-native-sub-issue).
3. Wire dependencies only after every issue has an id:

   ```bash
   blocker_id=$(gh api repos/<owner>/<repo>/issues/<blocker-number> --jq .id)
   gh api -X POST repos/<owner>/<repo>/issues/<blocked-number>/dependencies/blocked_by \
     -F issue_id="$blocker_id"
   ```

4. Native sub-issue order is the decision order. Read it with:

   ```bash
   gh api --paginate repos/<owner>/<repo>/issues/<map-number>/sub_issues
   ```

   Reorder when needed with `PATCH .../sub_issues/priority`, passing the ticket's database `sub_issue_id` and either `before_id` or `after_id`.

### Read and save the discussion

Verify `gh repo view --json nameWithOwner --jq .nameWithOwner` resolves to `<owner>/<repo>`, including any `GH_REPO` override. Identify the signed-in user with `gh api user --jq .login`. From this repo root run `node .agents/skills/wayfinder/scripts/discussion.mjs` with one command below. The helper uses the current `gh` repository.

| Command | Result |
| --- | --- |
| `maps` | Open map candidates. Inspect the issue bodies and native children for context. |
| `history N [PAGE]` | Issue body, state, active claims, revision and linked comments. Defaults to the latest page. Page 1 is oldest. |
| `save N REV < draft.md` | Append a dated exchange against the revision you read. |
| `update-map N REV [TOKEN] < map.md` | Save the complete merged map body against that revision. Only a publisher supplies a token. |

Interview without claims. Keep topics with their owner. Assign another person only for an authorized [handoff](../../.agents/skills/wayfinder/SKILL.md#hand-off-and-continue). Verify the linked request even on older tickets. Check open blockers with `gh api --paginate "repos/<owner>/<repo>/issues/<N>/dependencies/blocked_by"`. Work in native order among eligible topics.

Refresh the map and topic before writing. Yield to an active claim on either. Use the target's `history` revision. The helper checks its body, state and full discussion before and after writing. Keep answers on the topic so overlapping map edits can be reconstructed. On a change, reread, merge contributions and surface disagreements before proceeding.

Before and after creating a topic, check native children and unattached issues linking back to the map. If two sessions created the same topic, keep the earliest, preserve and link both histories and reconcile assignments and dependencies before retiring the duplicate.

### Publish a spec

Only the spec publisher runs `claim N TOKEN` on the map with a fresh `uuidgen` token. Reuse it only on retry. Verify the first active claim belongs to this login and token. Recheck the full agreement after winning. Run `release N TOKEN "OUTCOME"` with the resulting spec link or reason for stopping, including on interruption.

Publication status comments carry the same markers as older interviews. The earliest unreleased claim wins. A delayed duplicate cannot revive a released claim. Keep existing markers intact.

For a stale claim, including an older ticket claim, check comments, timeline, linked artifacts and live agent activity. Never take over live work. Honor the timeout in the map’s notes or, if absent, obtain confirmation of abandonment from the prior claimant or maintainer. Release with an explanation before resuming.

### Recover writes

Reread before editing shared issues, merge other contributions and verify each result. After interruption or a stale revision, inspect the actual issues, comments and links before retrying. Repair only missing steps. Keep unsynced changes in a private local draft and report them as pending until verified.

After an uncertain save, check history for delayed writes before and after retrying. Retry with the original revision and identical dated draft by the same author. If the helper reports a saved link, use it without reposting. If copies appear, count the earliest once and link the duplicates without deleting history.
