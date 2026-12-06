"""Serves a test copy's web folder (read only) for test pages like transitions.html, on 127.0.0.1 only.
POST /save?name=<file>.png writes a picture into Archive\Design stills\<pictures folder name> (PNG files only).
    python -I tools/serve_dev.py [port] [web folder] [pictures folder name]"""
import http.server
import os
import re
import sys
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8799
WEB = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.environ["LOCALAPPDATA"], "PraiseLyrics", "dev-3.12", "web")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Archive", "Design stills",
                   sys.argv[3] if len(sys.argv) > 3 else "Praise Lyrics looks")


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=WEB, **k)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        name = urllib.parse.parse_qs(u.query).get("name", [""])[0]
        if u.path != "/save" or not re.fullmatch(r"[A-Za-z0-9 ._()-]{1,80}\.png", name):
            self.send_error(400)
            return
        n = int(self.headers.get("Content-Length") or 0)
        data = self.rfile.read(n)
        if not data.startswith(b"\x89PNG"):
            self.send_error(400)
            return
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name), "wb") as f:
            f.write(data)
        self.send_response(204)
        self.end_headers()

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
