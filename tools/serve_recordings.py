"""Serves listen.html (what the band listener heard in a recording) on http://127.0.0.1:8840 (this PC only).

/media/rec/<file> comes from Videos\\Praise Recordings\\Tests and /media/bg/<file> from Videos\\Praise Backgrounds,
read-only and by file name only, so the big media files stay out of OneDrive. Supports seeking (Range requests).
"""
import http.server
import os
import re
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
VIDEOS = os.path.join(os.path.expanduser("~"), "Videos")
MOUNTS = {
    "/app/": os.path.join(os.path.dirname(HERE), "web"),  # the app's own engine.js, so old patterns look exactly as in church
    "/media/rec/": os.path.join(VIDEOS, "Praise Recordings", "Tests"),
    "/media/bg/": os.path.join(VIDEOS, "Praise Backgrounds"),
}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=HERE, **k)

    def translate_path(self, path):
        p = urllib.parse.unquote(urllib.parse.urlsplit(path).path)
        for prefix, root in MOUNTS.items():
            if p.startswith(prefix):
                return os.path.join(root, os.path.basename(p[len(prefix):]))
        return super().translate_path(path)

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        path = self.translate_path(self.path)
        m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", ""))
        if not m or not os.path.isfile(path):
            return super().do_GET()
        size = os.path.getsize(path)
        s, e = m.groups()
        if s == "":
            start, end = max(0, size - int(e or 0)), size - 1
        else:
            start, end = int(s), min(int(e) if e else size - 1, size - 1)
        if start > end:
            self.send_error(416)
            return
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        with open(path, "rb") as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(1 << 16, left))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                    break
                left -= len(chunk)

    def do_POST(self):
        # Only when started with --debug-dir: saves a PNG the page sends, for checking frames at full size.
        name = os.path.basename(urllib.parse.urlsplit(self.path).path)
        if not DEBUG_DIR or not self.path.startswith("/debug/") or not re.fullmatch(r"[\w-]+\.png", name):
            self.send_error(404)
            return
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        os.makedirs(DEBUG_DIR, exist_ok=True)
        with open(os.path.join(DEBUG_DIR, name), "wb") as f:
            f.write(body)
        self.send_response(204)
        self.end_headers()

    def log_message(self, *a):
        pass


DEBUG_DIR = None


if __name__ == "__main__":
    import sys
    if "--debug-dir" in sys.argv:
        DEBUG_DIR = sys.argv[sys.argv.index("--debug-dir") + 1]
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 8840), Handler)
    print("Recordings on http://127.0.0.1:8840/listen.html", flush=True)
    server.serve_forever()
