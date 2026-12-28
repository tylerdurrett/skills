---
name: implement
description: Routes a GitHub issue to the appropriate implementation workflow. Use when the user explicitly invokes implement.
disable-model-invocation: true
---

Route by requested scope and the issue’s `size:*` label. Leave [roadmaps](../../../docs/agents/README.md#roadmaps) and Wayfinder issues outside implementation. For an unsized spec, consult [sizing guidance](../triage/SKILL.md#2-verify-size-and-tier-completeness) read-only as needed. Leave triage to the selected skill.

- `size:task` or a single `size:slice`, even under a feature → [auto-slice](../auto-slice/SKILL.md).
- A feature (`size:feature`) or a named subset of its slices, even if unsized → [auto-feature](../auto-feature/SKILL.md).
- `size:initiative` → recommend [decompose](../decompose/SKILL.md) and stop.

Read and follow the selected skill as a direct invocation. Preserve the session context and the entire request, including scope and constraints such as `implement 82 only slices 83 and 84, hold merges`.
