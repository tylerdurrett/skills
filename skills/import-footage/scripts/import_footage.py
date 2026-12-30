"""Move selected finished recordings out of incoming, preserving the project's originals."""

import argparse
import hashlib
import math
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path.cwd()
INCOMING = ROOT / "incoming"


def digest(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(block)
    return sha.digest()


def identity(stat):
    return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns


def transfer(source, originals):
    if source.parent.resolve() != INCOMING or source.is_symlink() or not source.is_file():
        raise ValueError("expected a regular file directly in incoming/")
    if source.suffix.lower() not in {".mov", ".mp4", ".m4v", ".wav", ".m4a", ".mp3", ".mkv", ".webm"}:
        raise ValueError("unsupported recording format")
    before = source.stat()
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "csv=p=0", source], capture_output=True, text=True)
    duration = float(probe.stdout.strip() or 0)
    if probe.returncode or not math.isfinite(duration) or duration <= 0:
        raise ValueError("could not confirm a finished recording")
    destination = originals / source.name
    try:
        # Both folders live on the same volume. Link before unlinking so an
        # existing file can never be replaced, even if created concurrently.
        os.link(source, destination, follow_symlinks=False)
        action = "Moved"
    except FileExistsError:
        if destination.is_symlink() or not destination.is_file():
            raise ValueError("destination is not a regular file")
        existing = destination.stat()
        if before.st_size != existing.st_size or digest(source) != digest(destination):
            raise ValueError("different content under the same name, kept both files")
        if identity(existing) != identity(destination.stat()) or destination.is_symlink():
            raise ValueError("project original changed during verification")
        action = "Cleared verified duplicate of"
    if source.is_symlink() or identity(before) != identity(source.stat()):
        raise ValueError("recording changed during import, left incoming file in place")
    source.unlink()
    print(action, destination.relative_to(ROOT))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="Project folder in this checkout")
    parser.add_argument("recordings", nargs="+", type=Path, help="incoming/<filename> ...")
    args = parser.parse_args()
    project = args.project.resolve()
    originals = project / "originals"
    if project != ROOT and ROOT not in project.parents:
        parser.error("choose a project in the current checkout")
    if project == INCOMING or INCOMING in project.parents or originals.is_symlink():
        parser.error("choose a local project outside incoming/ with its own originals/ directory")
    originals.mkdir(exist_ok=True, parents=True)
    failed = False
    for source in args.recordings:
        try:
            transfer(source, originals)
        except (OSError, ValueError) as error:
            print(f"Skipped {source} — {error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
