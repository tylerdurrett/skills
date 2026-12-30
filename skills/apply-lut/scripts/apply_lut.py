#!/usr/bin/env python3
"""Preview or export Apple Log 2 camera files in <project>/originals/."""

import argparse
import json
import math
import mmap
from pathlib import Path
import shutil
import subprocess
import tempfile

from look_library import Look, library

LOG2 = b"logscom.apple.apple-wide-gamut.apple-log"
COLOR = "setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
TO_VIDEO = "scale=in_range=full:out_range=tv:out_color_matrix=bt709"


def probe(path):
    return json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", path,
    ]))["streams"]


def original(path):
    path = path.resolve()
    if not path.is_file() or path.parent.name != "originals":
        raise SystemExit("Choose a camera file inside an originals folder.")
    video = next((s for s in probe(path) if s["codec_type"] == "video"), None)
    if not video or video.get("color_space") != "bt2020nc" or video.get("color_range") not in ("tv", "pc"):
        raise SystemExit("Expected an Apple Log 2 original with known range and BT.2020 matrix.")
    # ffprobe reports the Y'CbCr matrix, but may omit Apple's QuickTime 'logs' atom.
    with path.open("rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
        if data.rfind(LOG2) < 0:
            raise SystemExit("Apple Log 2 tag missing. Check the source before converting.")
    return path, video


def to_rgb(video, size="iw:ih"):
    # Decode the signal into full-range Log RGB. The LUT handles gamut and tone mapping.
    return (f"scale={size}:in_color_matrix=bt2020:in_range={video['color_range']}:"
            "out_range=full,format=gbrp16le")


def filters(look, work, slot=0):
    # Keep user-supplied filenames outside FFmpeg's filtergraph syntax.
    chain = []
    for index, cube in enumerate(look.cubes):
        link = work / f"lut{slot}-{index}.cube"
        link.symlink_to(cube)
        chain.append(f"lut3d=file={link.name}:interp=tetrahedral")
    return ",".join(chain) or "null"


def render(source, output, work, graph, options):
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        result = Path(tmp) / output.name
        subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-stats", "-nostdin",
            "-i", source, "-filter_complex", graph, "-map", "[out]", "-map", "0:a:0?",
            "-map_metadata", "-1", "-fps_mode", "passthrough", "-enc_time_base:v", "filter",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-color_range", "tv", "-movflags", "+faststart+write_colr", *options, result,
        ], cwd=work, check=True)
        v = probe(result)[0]
        if any(v.get(k) != "bt709" for k in ("color_space", "color_primaries", "color_transfer")):
            raise SystemExit("Encoder failed to signal Rec. 709.")
        result.replace(output)
    print(output, flush=True)


def export(source, video, look, work):
    dest = source.parents[1] / "exports" / f"{source.stem} - {look.name}.mov"
    if dest.exists():
        raise SystemExit(f"Export exists. Move it to keep both versions.\n{dest}")
    graph = (f"[0:v:0]{to_rgb(video)},{filters(look, work)},"
             f"{TO_VIDEO},format=p210le,{COLOR}[out]")
    options = ["-c:v", "hevc_videotoolbox", "-profile:v", "main42210", "-tag:v", "hvc1",
               "-q:v", "82", "-c:a", "copy"]
    timecode = video.get("tags", {}).get("timecode")
    if timecode:
        options.extend(["-timecode", timecode])
    render(source, dest, work, graph, options)


def grid(video, count):
    """Keep the synchronized preview within a 4K decoder's pixel budget."""
    w, h = video["width"], video["height"]
    if any(side.get("rotation", 0) % 180 for side in video.get("side_data_list", [])):
        w, h = h, w
    columns = min(count, max(1, round(math.sqrt(count * h / w))))
    rows = math.ceil(count / columns)
    scale = min(1, 1280 / max(w, h), 3840 / (w * columns), 3840 / (h * rows),
                math.sqrt(8294400 / (w * h * columns * rows)))
    return 2 * int(w * scale / 2), 2 * int(h * scale / 2), columns


def preview(source, video, looks, work, seconds):
    folder = source.parents[1] / "previews" / source.stem
    views = [Look("Apple Log 2", "Camera original", ()), *looks]
    width, height, columns = grid(video, len(views))
    # A single tiled stream keeps every view on exactly the same frame during playback.
    rgb = to_rgb(video, f"{width}:{height}")
    inputs = "".join(f"[in{i}]" for i in range(len(views)))
    parts = [f"[0:v:0]{rgb},split={len(views)}{inputs}"]
    layout = []
    for i, look in enumerate(views):
        parts.append(f"[in{i}]{filters(look, work, i)},{TO_VIDEO},format=yuv420p[t{i}]")
        layout.append(f"{i % columns * width}_{i // columns * height}")
    tiles = "".join(f"[t{i}]" for i in range(len(views)))
    parts.append(f"{tiles}xstack=inputs={len(views)}:layout={'|'.join(layout)}:fill=black,{COLOR}[out]")
    options = ["-t", str(seconds), "-c:v", "libx264", "-preset", "veryfast", "-crf", "15",
               "-g", "30", "-c:a", "aac", "-b:a", "192k"]
    render(source, folder / "preview.mp4", work, ";".join(parts), options)
    write_viewer(folder, source, views, width, height, columns)


def write_viewer(folder, source, views, width, height, columns):
    settings = {"clip": source.name, "width": width, "height": height, "columns": columns,
                "views": [{"name": look.name, "note": look.note} for look in views]}
    template = Path(__file__).with_name("viewer.html").read_text()
    page = folder / "index.html"
    page.write_text(template.replace("__SETTINGS__", json.dumps(settings).replace("<", "\\u003c")))
    launcher = folder / "Open LUT Studio.command"
    shutil.copyfile(Path(__file__).with_name("serve.py"), launcher)
    launcher.chmod(0o755)
    print(launcher)


def main(default_originals=None, default_library=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["preview", "export", "list"])
    parser.add_argument("clip", nargs="?", type=Path, help="Camera file in <project>/originals/")
    parser.add_argument("--library", type=Path, default=default_library,
                        help="Shared LUT folder (default: <project>/luts)")
    parser.add_argument("--look", help="export look name (default Rec. 709)")
    parser.add_argument("--seconds", type=float, help="preview length (default 60)")
    args = parser.parse_args()
    if args.look is not None and args.action != "export":
        parser.error("--look is for exports. Previews include every available look.")
    if args.seconds is not None and (args.action != "preview" or
                                     not math.isfinite(args.seconds) or args.seconds <= 0):
        parser.error("--seconds requires preview and a positive duration.")
    if args.clip is None and default_originals:
        files = [p for p in default_originals.glob("*") if p.suffix.lower() in {".mov", ".mp4"}]
        if len(files) == 1:
            args.clip = files[0]
    if args.clip is None:
        parser.error("Specify a camera file inside an originals folder.")
    source, video = original(args.clip)
    looks = library(source.parents[1], args.library)
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        if args.action == "list":
            for look in looks:
                print(look.name, "·", look.note)
        elif args.action == "export":
            name = args.look or "Rec. 709"
            look = next((x for x in looks if x.name.casefold() == name.casefold()), None)
            if not look:
                parser.error("Unknown look. Run the list command to see available names.")
            export(source, video, look, work)
        else:
            preview(source, video, looks, work, args.seconds or 60)


if __name__ == "__main__":
    main()
