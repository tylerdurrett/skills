#!/usr/bin/env python3
"""Self-contained Mac launcher. Only the viewer and preview are served on loopback."""

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from urllib.parse import urlsplit
import webbrowser


def serve(folder, open_browser):
    files = {"/": ("index.html", "text/html; charset=utf-8"), "/preview.mp4": ("preview.mp4", "video/mp4")}
    if not all((folder / name).is_file() for name, _ in files.values()):
        raise SystemExit(f"Run preview first. No complete preview in {folder}")

    class Handler(BaseHTTPRequestHandler):
        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            item = files.get(urlsplit(self.path).path)
            if not item or self.headers.get("Host") not in {f"127.0.0.1:{port}", f"localhost:{port}"}:
                return self.send_error(404)
            name, mime = item
            path = folder / name
            size = path.stat().st_size
            start, end = 0, size - 1
            requested = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
            if requested:
                start = int(requested[1])
                if requested[2]:
                    end = min(end, int(requested[2]))
                if start > end:
                    return self.send_error(416)
            self.send_response(206 if requested else 200)
            if requested:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(end - start + 1))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            if self.command == "HEAD":
                return
            try:
                with path.open("rb") as f:
                    f.seek(start)
                    while data := f.read(min(256 * 1024, end + 1 - f.tell())):
                        self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass  # Browsers drop open requests when seeking.

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        port = server.server_port
        url = f"http://127.0.0.1:{port}/"
        print(f"Press Control-C to stop LUT Studio.\n{url}", flush=True)
        if open_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-open", action="store_true", help="just print the local URL")
    args = parser.parse_args()
    serve(Path(__file__).resolve().parent, not args.no_open)
