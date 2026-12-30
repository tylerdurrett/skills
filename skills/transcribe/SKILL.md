---
name: transcribe
description: Produces local English transcripts with word timings. Use when the user wants a transcript, searchable takes or source timestamps for an edit.
---

# Transcribe

On Apple silicon with uv, FFmpeg and ffprobe, pass a project with `originals/` or an individual recording. The first run downloads dependencies and the model. Audio stays local.

```sh
uv run .agents/skills/transcribe/scripts/transcribe.py "films/demo" --prompt "Names, terms"
uv run .agents/skills/transcribe/scripts/transcribe.py "cut.mp4" --out "out/transcripts"
```

Read the Markdown for story and the JSON for times in source seconds. Check quiet stretches for useful action. Matching transcripts are reused. Use a fresh output folder to redo one. Keep private transcripts out of Git.
