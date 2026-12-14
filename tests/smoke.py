"""Verify the reader, its links and the downloads without external packages."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import build_opener, ProxyHandler
from urllib.error import HTTPError
from zipfile import ZipFile
from io import BytesIO
from threading import Thread
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from serve import create_server, PACK_URL
from archive import SITE, DOCS, lab_paths


class CheckPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.files = set(), set(), set()
        self.chapters = self.figures = self.pages = 0

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if "id" in data:
            assert data["id"] not in self.ids, data["id"]
            self.ids.add(data["id"])
        link = data.get("href") or data.get("src")
        if link and link.startswith("#"):
            self.links.add(link[1:])
        elif link and not link.startswith(("https:", "http:", "data:")):
            self.files.add(link)
        if tag == "section":
            self.pages += 1
        if tag == "figure":
            self.figures += 1
        if "chapRow" in data.get("class", "").split() and data.get("data-ch","").isdigit():
            self.chapters += 1


def check():
    parser = CheckPage()
    parser.feed((SITE / "index.html").read_text(encoding="utf-8"))
    assert (parser.pages, parser.chapters, parser.figures) == (227, 20, 62)
    assert not parser.links - parser.ids, parser.links - parser.ids
    assert all(f"s17-{i}" in parser.ids for i in range(1, 24))
    assert all((SITE / f).is_file() for f in parser.files)
    assert all(f"s6-4-{i}" in parser.ids for i in range(1,8))
    assert all(f"a-{i}" in parser.ids for i in range(1,9))
    assert "tcpClinic" in parser.ids
    labs = list(lab_paths())
    with ZipFile(SITE / "downloads/lab.zip") as z:
        assert z.testzip() is None
        for f in labs:
            assert z.read(f.relative_to(ROOT).as_posix()) == f.read_bytes()
    client = build_opener(ProxyHandler({}))
    with create_server(0) as httpd:
        Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            def fetch(url):
                with client.open(f"http://127.0.0.1:{httpd.server_port}/" + url, timeout=40) as r:
                    return r.read()
            assert PACK_URL.encode()[1:] in fetch("")
            for name in parser.files:
                assert fetch(name) == (SITE / name).read_bytes(), name
            for name in ["src/base.py", "serve.py", "lab/README.txt"]:
                try:
                    fetch(name)
                except HTTPError as error:
                    assert error.code == 404
                else:
                    raise AssertionError(name)
            with ZipFile(BytesIO(fetch(PACK_URL[1:]))) as z:
                assert z.testzip() is None
                assert z.read("index.html") == (SITE / "index.html").read_bytes()
                assert all("downloads/" + f in z.namelist() for f in DOCS)
                assert parser.files.issubset(z.namelist())
                assert all(f.relative_to(ROOT).as_posix() in z.namelist() for f in labs)
        finally:
            httpd.shutdown()
    print(f"PASS: {parser.pages} pages, {parser.chapters} chapters, {len(parser.links)} anchors, "
          f"{len(parser.files)} assets, {len(labs)} lab files, both ZIP downloads.")


if __name__ == "__main__":
    check()

