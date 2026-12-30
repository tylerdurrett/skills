# Optional review cues

Use the cut's clock in seconds. Pass the JSON from a transcription of the finished MP4 directly, or provide any combination of these lists.

```json
{
  "chapters": [{"at": 0, "title": "Opening"}],
  "lines": [{"at": 1.2, "text": "Here's the first sketch."}],
  "sources": [
    {"at": 0, "name": "Take 3.mov", "start": 14.5},
    {"at": 3, "name": "Screen.mov", "start": 6, "speed": 2},
    {"at": 8, "name": ""}
  ]
}
```

Chapters override the MP4's chapter list. Lines can be captions or dialogue. A source maps the cut to an original until the next entry. Speed defaults to 1 and start to 0. An empty name ends the mapping.
