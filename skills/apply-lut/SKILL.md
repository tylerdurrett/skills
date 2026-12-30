---
name: apply-lut
description: Compares looks and converts iPhone Apple Log 2 footage to SDR Rec. 709. Use when the user asks to apply a LUT, preview looks or export color-converted clips.
---

# Apply a LUT

Use the requested camera files in `<project>/originals/`. File relevant takes from the shared inbox first. Keep originals untouched and skip completed exports.

On a Mac with Python 3.9+, FFmpeg and ffprobe, choose the requested operation.

```sh
lut=.agents/skills/apply-lut/scripts/apply_lut.py
python3 -B "$lut" list "$clip"
python3 -B "$lut" preview "$clip" --seconds 5
python3 -B "$lut" export "$clip" --look "Soft Portrait"
```

“Apply the LUT” defaults to Rec. 709. The tool checks the Apple Log 2 tag. For comparison only, run the printed launcher with `--no-open` and share its local URL. For exports check playback, orientation, timing, audio and color tags.

The local `<project>/luts/` library uses iMovie’s verified table or a supplied `AppleLog2ToRec709_v0.9.cube`. Put custom cubes under `apple-log-2/` or `rec709/` by input space. Pass `--library <path>` for shared LUTs. Keep LUTs and media local.
