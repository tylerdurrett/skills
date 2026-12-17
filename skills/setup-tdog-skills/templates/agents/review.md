# Independent review and repair

Use this loop for both spec checks and PR reviews. Respect read-only requests throughout.

1. Each round, send the current version to at least two fresh, independent subagents in parallel. Give them different questions from the calling skill. Combine roles for small changes. Exclude implementers and previous reviewers. No specific model or external CLI is required.
2. Ask reviewers to challenge assumptions, seek counterexamples and return only substantive findings with a location, evidence and impact. They work read-only and never invoke the review loop themselves. For a missing or unusable report, retry once with a fresh reviewer. If that fails, report the review as incomplete.
3. Verify findings against the requirements and actual work. Discard tiny nits, preferences, duplicates and unsupported claims. These never trigger edits or another round. Ask the user about meaningful product, architecture, security or cost tradeoffs.
4. For confirmed issues in scope, the lead edits the tracker during spec checks and delegates every PR fix to an implementation subagent. Verify the changes and repeat on the updated version. Stop when a complete round finds no material problems, or after three rounds.

Report pending decisions, unavailable reviewers, failed checks and any unreviewed fixes or unresolved findings as incomplete. Never claim a clean review without a clean round on the final version.
