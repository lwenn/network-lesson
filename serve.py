#!/usr/bin/env python3
"""Run the standalone reader on the local loopback interface."""
import argparse
import io
import shutil
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Timer
from urllib.parse import urlsplit
import webbrowser

from archive import PACK, SITE, study_zip

PACK_URL = "/downloads/" + PACK
PACK_LINK = f"""
<a download href="downloads/{PACK}" data-file="zip">
<svg class="ic" aria-hidden="true" viewBox="0 0 24 24"><path d="M12 3v12m-5-5 5 5 5-5M3 15v5h18v-5"/></svg>
<span><b>完整学习包</b><small>ZIP · 离线网页、讲义与实验</small></span></a>
""".encode("utf-8")
MIME = {".css": "text/css", ".html": "text/html", ".js": "text/javascript",
        ".png": "image/png", ".pdf": "application/pdf", ".zip": "application/zip",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


def public_files():
    """Serve only the reader and its downloads. No directory listings."""
    paths = {"/": SITE / "index.html", "/index.html": SITE / "index.html"}
    for folder in ("assets", "downloads"):
        for path in (SITE / folder).rglob("*"):
            if path.is_file() and path.suffix in MIME and path.resolve() == path:
                paths["/" + path.relative_to(SITE).as_posix()] = path
    return paths


class Reader(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.respond(False)

    def do_GET(self):
        self.respond(True)

    def respond(self, body):
        path = urlsplit(self.path).path
        try:
            if path == PACK_URL:
                with tempfile.TemporaryFile() as stream:
                    study_zip(stream)
                    stream.seek(0)
                    self.send_file(stream, "application/zip", PACK, body)
                return
            file = self.server.files.get(path)
            if file is None or not file.is_file() or file.resolve() != file:
                self.send_error(404)
                return
            if file.name == "index.html":
                page = file.read_bytes().replace(b"<!-- STUDY_ARCHIVE -->", PACK_LINK)
                self.send_file(io.BytesIO(page), "text/html", None, body)
                return
            with file.open("rb") as stream:
                self.send_file(stream, MIME[file.suffix],
                               file.name if path.startswith("/downloads/") else None, body)
        except (ConnectionResetError, BrokenPipeError):
            pass

    def send_file(self, stream, kind, download, body):
        size = stream.seek(0, 2)
        stream.seek(0)
        self.send_response(200)
        self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") else ""))
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        if download:
            self.send_header("Content-Disposition", f'attachment; filename="{download}"')
        self.end_headers()
        if body:
            shutil.copyfileobj(stream, self.wfile)

    def log_message(self, fmt, *args):
        if len(args) > 1 and str(args[1]) not in ("200", "304"):
            super().log_message(fmt, *args)


def create_server(port=3000):
    if not (SITE / "index.html").is_file():
        raise FileNotFoundError("site/index.html is missing. Extract the full project or run build.py web.")
    server = ThreadingHTTPServer(("127.0.0.1", port), Reader)
    server.files = public_files()
    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000, help="TCP port, default 3000")
    parser.add_argument("--open", action="store_true", help="Open your default browser")
    options = parser.parse_args()
    if not 0 <= options.port < 65536:
        parser.error("--port must be between 0 and 65535")
    try:
        httpd = create_server(options.port)
    except OSError as error:
        parser.exit(1, f"Cannot start server: {error}\nTry a different port: python serve.py --port 3001\n")
    with httpd:
        url = f"http://127.0.0.1:{httpd.server_port}/"
        print("Linux Network Reader  " + url + "   (Ctrl+C to stop)", flush=True)
        if options.open:
            Timer(0.4, webbrowser.open, args=(url,)).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

