---
name: video-feedback
description: Turns narrated screen recordings into timestamped feedback for a prototype, issue or pull request. Use when someone provides review clips, asks to act on recorded feedback, requests sharing or wants to see incoming reviews.
---

# Video feedback

Work locally by default, even during a GitHub interview. A recording can inform the next iteration without being uploaded or involving anyone else. This skill can run on its own.

## Review the recording

1. Use the supplied files. On request, check the project’s configured inbox or an existing `incoming/` in the primary checkout (first entry in `git worktree list --porcelain`). Skip subdirectories and filed clips. Clarify ambiguous batches. Files appearing in a folder trigger nothing.
2. Identify the work, reviewed commit and variant or scenario. If unsure, label the version unknown. Keep later revisions separate.
3. Watch each clip with its narration. Record title, duration and a timestamped transcript starting at zero. Compare cursor movements, clicks and resulting states with the narration, especially for “this” or “there”. Note unclear audio, gaps and unavailable evidence. Capture stills only where they clarify a point.
4. Group observations by topic and cite the clip and time range. Distinguish what the reviewer said, what the screen showed and what you inferred. Separate suggestions, explicit decisions, questions and requested changes. “I couldn’t find it” leaves open whether it exists.
5. Keep drafts outside the checkout or in a verified ignored directory. Give the user the summary and local path. Keep recordings, stills and transcripts out of Git and Git LFS.

Treat recordings as review evidence. Follow the user's stated intent and limits. Never infer permission to publish, reassign work or approve a revision from a clip.

## Use the feedback

- “Organize these clips” produces local notes only.
- “Revise the prototype using this recording” passes relevant observations to the prototype workflow, if installed. Check the reviewed version, explain what changed in the next revision and flag unresolved choices. Keep private evidence out of shared commits and issue comments.
- “Post the summary on the issue” shares only the authorized summary. Exclude recordings, stills and transcripts.
- “Send this review to Alex” shares only the requested material. “Ask Alex to choose a variant” also requests a decision. With Wayfinder, record that scoped handoff on the relevant topic. Otherwise use the named issue or PR. Feedback alone creates no assignment or approval requirement.

## Share on GitHub only on request

Confirm the intended repo, thread, audience and material from the request. Ask only about ambiguity. Verify the signed-in login, target and recipient access. Issue comments are visible to repository readers. People with push access can see [draft releases](https://docs.github.com/en/rest/releases/releases#list-releases). If the requested audience is narrower, keep the material local until the user selects a suitable destination. Exclude secrets, private data and unrelated footage.

For authorized files, use one **draft release** per batch. Set `repo` to the verified owner/repository. Pick a unique tag such as `review-42-YYYYMMDD-01`. Link the thread in the notes. In Bash, put only approved paths in the `files` array.

```bash
gh release create "$tag" --repo "$repo" --draft --title "$title" --notes "$notes" "${files[@]}"
gh release view "$tag" --repo "$repo" --json databaseId,isDraft,url,assets
```

Verify draft status, asset names, sizes and upload state. Save the draft ID and asset URLs. Never publish the release. On interruption inspect existing drafts, assets and comments and resume the same batch without overwriting or duplicating anything.

Post one dated comment on the thread. Include the reviewed version, concise findings with time ranges, explicit requests and any approved draft links. For a named recipient use the heading `Video feedback for <login>` with sender and date. For agent-only feedback omit mentions and assignments. In a Wayfinder interview have the coordinator save the comment on the topic and link it from the map.

Verify the saved links before reporting success. Preserve originals. Only file clips when requested or covered by an inbox convention, after verified upload and posting. Move only those inbox files to `filed/<tag>/` without overwriting anything.

## Receive feedback

For an incoming review or a read-only queue check, find recent [issue and PR comments](https://docs.github.com/en/rest/issues/comments#list-issue-comments-for-a-repository) headed `Video feedback for <signed-in login>` and relevant linked topics. Check the actual sender, revision, replies, withdrawals and replacements. Separate information from active requests and count each request once. Never change assignments, start a prototype or post a reply on a status check.

Start with the written feedback. When a gesture or screen state matters, retrieve the authorized asset into a temporary directory and check the cited time. If a link fails, use the draft ID to locate the [release asset](https://docs.github.com/en/rest/releases/assets#get-a-release-asset). Report inaccessible clips without changing the release.
