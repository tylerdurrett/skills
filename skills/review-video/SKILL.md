---
name: review-video
description: Makes a local player for reviewing a cut. Use when the user wants a review copy, chapter navigation or timestamped notes on an edit.
---

# Review video

Choose what makes the cut easiest to review. For a ready-made player with timestamped notes, use Python 3 and ffprobe with a browser-playable MP4 and a fresh local folder.

```sh
python3 .agents/skills/review-video/scripts/review.py "cut.mp4" "out/reviews/01" --title "Walkthrough"
```

Embedded chapters work automatically. Optionally pass `--timings file.json` with a transcript of **this cut** from `transcribe` or [your own cues](timings.md).

Share the generated `Review.html`. Press **C** to comment and **⌘/Ctrl + Return** to save. Notes stay in this browser. **Export notes** saves Markdown to give the editor. Keep earlier cuts intact when revising.
