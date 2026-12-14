"""Create the two downloads from this checkout using the standard library."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
LAB = ROOT / "lab"
PACK = "linux-network-01-20.zip"
DOCS = ("linux-network-01-20.docx", "linux-network-01-20.pdf",
        "linux-network-14-20.pdf", "linux-network-routing.pdf",
        "linux-network-netfilter.pdf", "linux-network-kubernetes.pdf",
        "linux-network-tcp-sysctl.pdf")


def lab_paths():
    # Only distribute the teaching material, never local configurations or caches.
    for relative in (ROOT / "src" / "lab-files.txt").read_text(encoding="utf-8").splitlines():
        f = LAB / relative
        if not f.is_file() or f.resolve() != f or LAB not in f.resolve().parents:
            raise ValueError(f"Invalid lab file: {relative}")
        yield f


def lab_zip(destination):
    with ZipFile(destination, "w", ZIP_DEFLATED) as out:
        for f in lab_paths():
            out.write(f, f.relative_to(ROOT))


def study_zip(destination):
    """A self-contained static reader plus the unpacked experiments."""
    with ZipFile(destination, "w", ZIP_DEFLATED, compresslevel=3) as out:
        for name in ["index.html", "assets/style.css", "assets/reader.js", "assets/data.js", "assets/stage2.html"]:
            out.write(SITE / name, name)
        for name in (ROOT / "src/figures/files.txt").read_text(encoding="utf-8").splitlines():
            f = SITE / "assets/images" / name
            out.write(f, f.relative_to(SITE))
        for name in (*DOCS, "lab.zip"):
            out.write(SITE / "downloads" / name, "downloads/" + name)
        for f in lab_paths():
            out.write(f, f.relative_to(ROOT))

