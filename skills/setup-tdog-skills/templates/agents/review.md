# Independent review and repair

Use this loop for both spec checks and PR reviews. Respect read-only requests throughout. Round, finding and retry counts never justify stopping or escalating.

1. Each round, send the current version to at least two fresh, independent subagents in parallel. Give them different questions from the calling skill. Combine roles for small changes. Exclude implementers and previous reviewers. No specific model or external CLI is required.
2. Ask reviewers to challenge assumptions, seek counterexamples and return only substantive findings with a location, evidence and impact. They work read-only and never invoke the review loop themselves. For a missing, partial or unusable report, diagnose the cause and reassign its scope to fresh reviewers until covered. Queue reviews when capacity is temporarily limited.
3. Verify findings against the requirements and actual work. Discard tiny nits, preferences, duplicates and unsupported claims. These never trigger edits or another round. On read-only runs, return the verified findings here.
4. For confirmed issues in scope, the lead edits the tracker during spec checks and delegates every PR fix to an implementation subagent. Investigate recurring findings and adapt the fix. Verify changes and repeat with fresh reviewers after every substantive revision until a complete round on the final version finds no confirmed material problems.

Pause only the affected work for a decision the user must make, such as a product, architecture, security or cost tradeoff, or a concrete blocker you cannot resolve. Explain what would unblock it and continue independent work.

Report pending decisions, unavailable reviewers, failed checks and any unreviewed fixes or unresolved findings as incomplete. Never claim a clean review without a clean round on the final version.
