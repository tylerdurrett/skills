# Independent review and repair

Use this loop for spec checks and every PR: a slice's, a task's or a feature's to `main`. Respect read-only requests throughout. Reviews of a slice's pieces [as they're built](../../.agents/skills/auto-slice/SKILL.md#build-and-review) come before this loop and aren't among its rounds.

1. **First round: the whole thing.** Send the current version to at least two fresh, independent subagents in parallel, with different questions from the calling skill. Combine roles for small changes. Exclude implementers and previous reviewers. No specific model or external CLI is required.
2. **Reviewers work read-only** and never invoke the loop themselves. They challenge assumptions, seek counterexamples and give no nits. Each finding has a location, evidence, who would meet it, how likely that is and what it costs them. For a missing, partial or unusable report, find the cause and give its scope to a fresh reviewer until it's covered. Queue reviews when capacity is short.
3. **Verify findings** against the requirements and actual work. Discard nits, preferences, duplicates and unsupported claims. On a read-only run, return the verified findings here. In a spec check, ask the user about meaningful product, architecture, security or cost tradeoffs, and go on with the rest meanwhile.
4. **Always fix what's serious.** A fix never changes what the spec or the approved design says unless the user agrees. Minors get one chance: fix the first round's too. Any from a later round or check are listed in the PR under known limits, or in a spec check's report, and never cause a fix or another round. The lead edits the tracker during spec checks and delegates every PR fix to an implementation subagent.
5. **Later rounds look at the fixes and what they touch,** not at everything again. Every fix gets at least one fresh reviewer, or two if it's large or in a [hard part](../../.agents/skills/auto-slice/SKILL.md#build-and-review). What a moved base brings in is reviewed the same way. Once a round finds nothing serious and no fix is unseen, the review is clean and ends.

## Serious or minor, by harm

- **Serious:** words or data lost, changed or put in the wrong place. A leak or wrong access. Something untrue on screen. A security or cost risk. A missed requirement. Something people will commonly run into. In a spec, what would make the builder build the wrong thing, or stop.
- **Minor:** real, but rare or small, and none of those.

In doubt whether words, data or access are at risk, it's serious. Otherwise, how likely a person is to meet it decides.

## When serious findings keep coming

- **The same part twice means a simpler implementation.** When a second round finds something serious in the same part, change how the code is built so that kind can't happen. Don't patch another case. What people see and can do stays as it was asked for, and as it was before the bug.
- **If the third round still finds something serious, the lead rebuilds that part more simply,** behind the same behavior, without waiting for the user. One fresh reviewer checks the rebuilt part and what it touches. Hold the part back from the merge only when it can't be made safe as the spec and the approved design have it, which is the user's to decide. Say what the choice is and what you recommend. Give it an issue of its own, linked from the PR, so it's tracked once the slice closes. Go on with the rest, which can merge without it. Never ship a known serious problem to get round it. In a spec check, the lead can reword, split or reorder, but what to drop is the user's to decide, so that issue keeps its question open and the rest goes on.

Never loosen data safety, access or security to get done. For a decision that's the user's, or a blocker you can't resolve, pause only the work it affects, say what would unblock it, and go on with the rest. Report pending decisions, unavailable reviewers, failed checks and unreviewed fixes as incomplete. A part held back with an issue of its own isn't one of those: the review of the rest can be clean without it. Never claim a clean review with a serious finding open or a fix no fresh reviewer has seen.
