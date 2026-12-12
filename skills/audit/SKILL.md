---
name: audit
description: Cross-checks a tier-bearing spec's decomposition with two independent reviewers (a Claude sub-agent and a Codex subprocess, each applying the `/check` criteria), then resolves what they find by editing the spec and its children on the tracker, re-checking until the spec is ready to build from. Asks the user only when a fix needs their judgment. Use when the user says "audit the spec", "cross-check this plan", "audit the feature/slice/initiative", or wants a deeper review than `/check` alone.
---

# Audit

Have two independent reviewers apply the `/check` criteria to a spec, fix what they find, and repeat until the spec is ready for the next step in the loop. Bring the user only the decisions that are theirs to make.

`/check` reads the spec's `size:*` label and picks the checks for that tier, so these steps are the same for an initiative, feature, slice or task. `/check` alone is the faster, read-only path. Reach for `/audit` when a flawed decomposition would be costly, typically right after `/decompose` publishes children.

Tracker mechanics are in [docs/agents/issue-tracker.md](../../../docs/agents/issue-tracker.md).

## 1. Read the spec

Resolve the argument (`#<N>`, a bare number, or an issue URL). Read the spec with its comments, then its children. For a task, read its parent and sibling tasks instead.

```bash
gh issue view <N> --json number,title,body,labels,state,comments
gh issue list --search "parent-issue:<owner>/<repo>#<N>" --state all \
  --json number,title,state,labels,body --limit 100
```

Stop and say why if `/check` would refuse the spec (its [refusal paths](../check/SKILL.md#refusal-paths)), or if an initiative, feature or slice has no children yet, in which case `/decompose` comes first.

## 2. Run both reviewers

Each round, dispatch two fresh reviewers in parallel using the [reviewer instructions](../check/SKILL.md#independent-review). You coordinate the pair and edit the spec. Each reviewer applies the tier checks directly without starting another pair.

- **Claude**: a general-purpose sub-agent given the same reviewer prompt as Codex below.
- **Codex**: a background shell command. Start it first so the two overlap.

```bash
CODEX_OUT=$(mktemp -t audit-codex.XXXXXX); echo "$CODEX_OUT"
GH_TOKEN="$(gh auth token)" codex exec \
  --sandbox workspace-write \
  -c 'sandbox_workspace_write.network_access=true' \
  --ephemeral --skip-git-repo-check \
  -C "$(pwd)" \
  -o "$CODEX_OUT" \
  'You are one of two independent reviewers for /audit. Apply the reviewer instructions in .agents/skills/check/SKILL.md to #<N> directly. Do not delegate. Return only your ## Findings block.' < /dev/null
```

Each part of that command prevents a failure:

- `< /dev/null`: otherwise Codex waits forever on a stdin that never closes.
- `workspace-write` with network access: `/check` calls `gh`, and the read-only sandbox blocks the network.
- `GH_TOKEN`: the sandbox cannot reach a token stored in the macOS keychain.
- `-C "$(pwd)"`: Codex finds `/check` under `.agents/skills/` from the repo root.

Read the last `## Findings` block from each reviewer: the sub-agent's reply, and the end of `$CODEX_OUT`. Bullets have the shape `- [<severity>] <claim>. <ref> ...`, with severity `blocker`, `concern` or `nit`. `_No issues surfaced._` is a clean run. Anything else is a failed leg:

- **Codex failed** (an error, no authentication, or no findings block; it can exit 0 having done nothing). Carry on with the Claude leg alone and say so in the outcome line.
- **Claude's block is malformed.** Dispatch the sub-agent once more. If it is still malformed, stop and report it, because that points at a problem in `/check` itself.

Delete the `$CODEX_OUT` files when the run ends.

### If Codex seems stuck

Codex writes `$CODEX_OUT` only when it exits, so a live process with an empty output file looks the same whether it is working or stuck. Judge by accumulated CPU time, never by elapsed time or an open socket:

```bash
ps -o pid,etime,time,command -p "$(pgrep -f 'codex exec' | paste -sd, -)"
```

A working leg accumulates seconds of CPU `TIME` within its first minute. A stuck one stays near zero and does not recover. Two causes are known:

- **stdin**: the launch lacked `< /dev/null`, and its output ends with `Reading additional input from stdin...`.
- **Startup lock**: the process has no network connections, because another long-lived Codex instance holds the lock. `lsof ~/.codex/logs_2.sqlite` names the holders.

Kill a stuck leg, clear the cause, and relaunch it once with `nohup … > "$CODEX_OUT.log" 2>&1 < /dev/null &` so that no tool timeout cuts it short. If it sticks again, carry on with the Claude leg alone. Report what the CPU time shows. A leg is not "still working" just because it has been running for a while.

## 3. Verify the findings

Merge the two blocks into one list, treating findings that make the same claim about the same target as one finding.

Then confirm each finding yourself, because nothing else stands between a reviewer's claim and your edit. Read the cited issue, or the cited code at the [baseline ref](../check/SKILL.md#establish-the-baseline-ref-first) that `/check` defines. Drop a finding that does not hold, that the other reviewer refuted, or that another open child already covers or a closed child already shipped.

## 4. Resolve them

Fix each remaining finding where the problem lives: in the body of the audited spec, or of the open child concerned. Rewrite the text so that it is correct as it stands, with no note that an audit changed it.

```bash
gh issue edit <N> --body-file <tmp>
```

- **Uncovered scope** goes into the child where it belongs. If no child fits, publish a new one [the way `/decompose` does](../decompose/SKILL.md#6-publish-the-children). Split an oversized child the same way.
- **Closed children** are never edited.
- **Other specs** are never edited either. When a fix changes something a sibling or parent spec depends on (a schema change, a breaking API or type change, a reordering), leave a comment on that issue saying what changed.
- **Small issues** get a fix when one small edit does it, and are dropped otherwise. Judge by consequence, not by the reviewer's label: a finding that would not change what an executing agent builds is small. Small issues never justify another round or a question to the user.

If a tracker write fails, report the error and carry on with the rest.

## 5. Repeat until ready

After a round whose fixes went beyond small issues, run both reviewers again on the updated spec. The spec is ready when a round turns up nothing beyond small issues.

## When to ask the user

Settle everything you can from the spec, the codebase and the project's [domain docs](../../../docs/agents/domain.md). Ask only when the fix is the user's call:

- It would change what the spec promises: its scope, its behaviour, the intent of an acceptance criterion, or what is out of scope.
- Two reasonable fixes lead to materially different work, and nothing documented chooses between them.
- The rounds are not converging: a finding returns after you fixed it, or each round surfaces as much as the last.

Finish everything that does not depend on the answer first, then ask all the open questions together. For each one, say what is wrong, what the options are, and which you recommend.

## End-of-run output

Print the three-block template from [docs/agents/output-format.md](../../../docs/agents/output-format.md):

```
<Tier> #<N> is ready: <X> findings resolved over <R> rounds.

- <audited spec URL>
- edited: #<A>, #<B>
- created: #<C>
- commented: #<D>

> Next step: `/<skill> [args]`. <one-sentence reason>.
```

The next step depends on the tier:

- **Initiative or feature**: `/triage` on the first open child that still carries `needs-triage`, otherwise `/decompose` on the first open child.
- **Slice**: `/auto-slice #<first open task>`.
- **Task**: `/auto-slice #<N>`.
