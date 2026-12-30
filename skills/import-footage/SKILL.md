---
name: import-footage
description: Files selected finished recordings as project originals. Use when importing takes for an edit, transcription or LUT conversion.
---

# Import footage

`incoming/` is a shared drop folder. Use the request and media metadata to identify this project's recordings, including alternate takes. Leave active, unrelated and uncertain files alone. File feedback according to the repo's instructions.

From the checkout with the inbox, choose the project folder and name each take explicitly. Use Python 3 and ffprobe.

```sh
python3 .agents/skills/import-footage/scripts/import_footage.py "films/demo" "incoming/take 01.mov"
```

This moves files into `<project>/originals/` on the same volume without overwriting. Same-name duplicates leave the inbox only after size and SHA-256 match. Verify the move and flag conflicts. Preserve originals and keep private footage out of Git.
