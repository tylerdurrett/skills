"""Create an offline, versioned video review with optional timed cues."""

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
from uuid import uuid4


def load_cues(movie, timings):
    media = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=codec_type:chapter=start_time:chapter_tags=title", "-of", "json", movie,
    ]))
    if not media.get("streams"):
        raise ValueError("Expected an MP4 with a video track.")
    chapters = [{"at": float(c["start_time"]),
                 "title": c.get("tags", {}).get("title", f"Chapter {i}")}
                for i, c in enumerate(media.get("chapters", []), 1)]
    cues = json.loads(timings.read_text()) if timings else {}
    if not isinstance(cues, dict):
        raise ValueError("Expected a JSON object with timed cues.")
    if "segments" in cues:
        cues["lines"] = [{"at": s["start"], "text": s["text"]} for s in cues["segments"]]
    tracks = {"chapters": cues.get("chapters", chapters), "lines": cues.get("lines", []),
              "sources": cues.get("sources", [])}
    for track, field in (("chapters", "title"), ("lines", "text"), ("sources", "name")):
        for row in tracks[track]:
            if not isinstance(row[field], str) or not math.isfinite(row["at"]) or row["at"] < 0:
                raise ValueError(f"Invalid {track} cue.")
            if track == "sources":
                for key in ("start", "speed"):
                    if key in row and not math.isfinite(row[key]):
                        raise ValueError(f"Invalid source {key}.")
        tracks[track].sort(key=lambda row: row["at"])
    return tracks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path, help="Browser-playable MP4")
    parser.add_argument("folder", type=Path, help="New folder for this cut")
    parser.add_argument("--title", help="Film title (defaults to file stem)")
    parser.add_argument("--timings", type=Path, help="Cut transcript or custom cues in JSON")
    args = parser.parse_args()
    if args.movie.suffix.lower() != ".mp4" or not args.movie.is_file():
        parser.error("Supply a browser-playable MP4.")
    try:
        cues = load_cues(args.movie.resolve(), args.timings)
    except (ValueError, TypeError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.error(f"Check the MP4 and optional timings. {error}")
    version = args.folder.resolve().name
    data = dict(title=args.title or args.movie.stem, version=version, key=uuid4().hex, **cues)
    template = Path(__file__).with_name("review.html").read_text()
    html = template.replace("__DATA__", json.dumps(data, allow_nan=False).replace("<", r"\u003c"))

    # A later render can replace the working MP4 without moving a single note.
    try:
        args.folder.mkdir(parents=True)
    except FileExistsError:
        parser.error("Review folder exists. Choose a fresh name for this revision.")
    shutil.copyfile(args.movie, args.folder / "review.mp4")
    page = args.folder / "Review.html"
    page.write_text(html, encoding="utf-8")
    print(page.resolve())


if __name__ == "__main__":
    main()
