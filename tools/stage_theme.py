#!/usr/bin/env python3
"""Stage the self-contained ButterflyOS theme package and live-test archive."""
from pathlib import Path
import shutil
import tarfile
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
RELATIVE = Path("projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos")


def stage():
    package = ROOT / "overlay" / RELATIVE
    for name in ("files", "white-files"):
        ET.parse(package / name / "theme.xml")
    shutil.copytree(ROOT / "overlay", ROOT / "source/rocknix", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    output = ROOT.parent / "builds/theme-preview"
    output.mkdir(parents=True, exist_ok=True)
    archive = output / "butterflyos-themes.tar.gz"
    with tempfile.TemporaryDirectory(dir=output) as temporary:
        standard = Path(temporary) / "es-theme-butterflyos"
        white = Path(temporary) / "ButterflyOS White"
        shutil.copytree(package / "files", standard)
        shutil.copytree(standard, white)
        shutil.copytree(package / "white-files", white, dirs_exist_ok=True)
        with tarfile.open(archive, "w:gz") as tar:
            tar.add(standard, arcname=standard.name)
            tar.add(white, arcname=white.name)
    print(archive)


if __name__ == "__main__":
    stage()
