# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["mlx-whisper==0.4.3", "silero-vad==6.3"]
# ///
"""Create English word timings and a readable transcript for each original on Apple silicon."""

import argparse
import json
from pathlib import Path
import subprocess

import mlx_whisper
import numpy as np
from silero_vad import get_speech_timestamps, load_silero_vad

MODEL = "mlx-community/whisper-large-v3-turbo"
RATE = 16000


def read_audio(path):
    # Preserve the recording clock, even when the audio track starts late.
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:a:0",
        "-af", f"aresample={RATE}:async=1:first_pts=0", "-ac", "1", "-f", "f32le", "-",
    ])
    return np.frombuffer(raw, dtype="<f4").copy()


def speech_and_gaps(audio, detector):
    speech = get_speech_timestamps(audio, detector, sampling_rate=RATE, threshold=0.35,
                                   min_silence_duration_ms=350, min_speech_duration_ms=150,
                                   speech_pad_ms=80, return_seconds=True, time_resolution=3)
    starts = [s["start"] for s in speech] + [len(audio) / RATE]
    ends = [0] + [s["end"] for s in speech]
    gaps = [(a, b) for a, b in zip(ends, starts) if b - a >= 4]
    return speech, gaps


def has_voice(segment, speech):
    # Reject prompt echoes on clicks and bursts of impossible word timings.
    start, end = segment["start"], segment["end"]
    return (any(c.isalnum() for c in segment["text"])
            and len(segment["words"]) <= 2 + 7 * (end - start)
            and any(s["start"] < end and s["end"] > start for s in speech))


def recognize(audio, gaps, prompt):
    # Keep room tone on both sides of speech. Avoid decoding long waits as dialogue.
    left = 0
    duration = len(audio) / RATE
    for a, b in [*gaps, (duration, duration)]:
        right = min(a + 0.5, duration)
        if a > left:
            result = mlx_whisper.transcribe(
                audio[round(left * RATE):round(right * RATE)], path_or_hf_repo=MODEL,
                language="en", word_timestamps=True, condition_on_previous_text=False,
                temperature=0.0, initial_prompt=prompt, hallucination_silence_threshold=2.0,
            )
            for segment in result["segments"]:
                words = []
                for word in segment["words"]:
                    start, end = (round(min(right, left + word[k]), 3) for k in ("start", "end"))
                    words.append(dict(start=start, end=end, word=word["word"],
                                      probability=round(float(word["probability"]), 3)))
                if words:
                    yield dict(start=words[0]["start"], end=words[-1]["end"],
                               text=segment["text"].strip(), words=words)
        if b >= duration:
            break
        left = b - 0.5


def stamp(seconds):
    minutes, sec = divmod(round(seconds * 100), 6000)
    return f"{minutes:02}:{sec / 100:05.2f}"


def transcribe(source, folder, prompt, detector):
    path = folder / (source.name + ".json")
    stat = source.stat()
    identity = dict(source=source.name, bytes=stat.st_size, modified_ns=stat.st_mtime_ns)
    if path.exists():
        data = json.loads(path.read_text())
        if any(data.get(k) != v for k, v in identity.items()):
            raise SystemExit(f"Source changed. Move the old transcript before retrying: {path}")
    else:
        track = subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
            "stream=index", "-of", "csv=p=0", source.resolve(),
        ])
        if not track.strip():
            print(f"Skipped {source.name} · no audio track", flush=True)
            return
        print("Transcribing", source.name, flush=True)
        audio = read_audio(source)
        speech, gaps = speech_and_gaps(audio, detector)
        segments = [s for s in recognize(audio, gaps, prompt) if has_voice(s, speech)]
        data = dict(**identity, model=MODEL, prompt=prompt, duration=len(audio) / RATE,
                    speech=speech, quiet_intervals=gaps, segments=segments)
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        temp.replace(path)
    readable = path.with_suffix(".md")
    if not readable.exists():
        lines = [f"# {source.name}", "Automatic transcript · source minutes and seconds"]
        lines += [f"`{stamp(s['start'])}–{stamp(s['end'])}` {s['text']}" for s in data["segments"]]
        readable.write_text("\n\n".join(lines) + "\n")
    print(f"{source.name} · {len(data['segments'])} segments", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Recording or project with originals/")
    parser.add_argument("--out", type=Path, help="Transcript folder (default: project/transcripts)")
    parser.add_argument("--prompt", help="Optional spelling guide for proper names")
    args = parser.parse_args()
    if args.source.is_file():
        sources = [args.source]
        project = args.source.parent
        if project.name == "originals":
            project = project.parent
    else:
        project = args.source
        formats = {".mov", ".mp4", ".m4v", ".wav", ".m4a", ".mp3", ".mkv", ".webm"}
        sources = [p for p in (project / "originals").glob("*")
                   if p.is_file() and p.suffix.lower() in formats]
    if not sources:
        parser.error("Expected media in <project>/originals/")
    folder = args.out or project / "transcripts"
    folder.mkdir(parents=True, exist_ok=True)
    detector = load_silero_vad()
    for source in sorted(sources, key=lambda p: p.stat().st_size):
        transcribe(source, folder, args.prompt, detector)


if __name__ == "__main__":
    main()
