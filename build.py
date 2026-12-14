"""Local publishing commands. See README.md. Running the site requires no build."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from outline import build_outline
from archive import ROOT, SITE, LAB, DOCS, PACK, lab_zip, study_zip

SRC = ROOT / "src"
IMAGES = SITE / "assets/images"
DOWNLOADS = SITE / "downloads"


def python(cwd, module, **options):
    return subprocess.run([sys.executable, "-X", "utf8", "-B", module], cwd=cwd,
                          check=True, **options)


def generate_figures(stage):
    for f in (SRC / "figures").glob("*.py"):
        shutil.copy2(f, stage)
    for name in ("foundations", "graphs", "routeplots", "art3", "kart"):
        python(stage, name + ".py")
    for name in (SRC / "figures/files.txt").read_text(encoding="utf-8").splitlines():
        if not (stage / name).is_file():
            raise RuntimeError(f"Missing illustration: {name}")


def export_pdf(stage):
    soffice = os.environ.get("SOFFICE") or shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise SystemExit("Install LibreOffice or set SOFFICE to the path to soffice.")
    output = stage / "full"
    output.mkdir()
    subprocess.run([soffice, "-env:UserInstallation=" + (stage / "lo-profile").as_uri(),
                    "--headless", "--convert-to", "pdf:writer_pdf_Export",
                    "--outdir", str(output), str(stage / DOCS[0])],
                   cwd=stage, check=True, timeout=240)
    if not (output / DOCS[1]).is_file():
        raise RuntimeError("LibreOffice did not export a PDF.")
    python(stage, "publish.py")


def publish(mode):
    DOWNLOADS.mkdir(parents=True, exist_ok=True)
    IMAGES.mkdir(parents=True, exist_ok=True)
    if mode == "bundle":
        dest = ROOT / "dist"
        dest.mkdir(exist_ok=True)
        study_zip(dest / PACK)
        print(dest / PACK)
        return
    with tempfile.TemporaryDirectory(prefix="netbook-") as tmp:
        stage = Path(tmp)
        ready = []
        if mode in ("figures", "all"):
            generate_figures(stage)
            for name in (SRC / "figures/files.txt").read_text(encoding="utf-8").splitlines():
                ready.append((stage / name, IMAGES / name))
        elif mode != "labs":
            for f in IMAGES.glob("*.png"):
                shutil.copyfile(f, stage / f.name)
        if mode in ("web", "all", "pdf"):
            for f in SRC.iterdir():
                if f.is_file():
                    shutil.copyfile(f, stage / f.name)
            shutil.copytree(LAB, stage / "lab", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            with (stage / "incident.log").open("wb") as log:
                python(stage, "lab/incident.py", stdout=log)
            python(stage, "build.py")
            python(stage, "reader.py")
            (stage / "stage2.html").write_text(build_outline(), encoding="utf-8")
            ready.append((stage / "stage2.html", SITE / "assets/stage2.html"))
            ready.extend([(stage / "index.html", SITE / "index.html"),
                          (stage / "data.js", SITE / "assets/data.js"),
                          (stage / DOCS[0], DOWNLOADS / DOCS[0])])
            if mode in ("pdf", "all"):
                export_pdf(stage)
                ready.extend((stage / name, DOWNLOADS / name) for name in DOCS[1:])
        if mode != "figures":
            lab_zip(stage / "lab.zip")
            ready.append((stage / "lab.zip", DOWNLOADS / "lab.zip"))
        # Never overwrite a working site until the generators and their checks succeed.
        if not all(f.is_file() and f.stat().st_size for f, _ in ready):
            raise RuntimeError("Build incomplete")
        for f, dest in ready:
            shutil.copyfile(f, dest)
    print("Build complete:", mode)
    if mode == "web":
        print("PDF downloads are unchanged. Use python build.py pdf to refresh them.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["web", "pdf", "all", "figures", "labs", "bundle"])
    publish(parser.parse_args().mode)
