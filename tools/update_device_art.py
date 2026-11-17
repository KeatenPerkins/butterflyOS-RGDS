#!/usr/bin/env python3
"""Render Settings cards from the RG DS device art and existing SVG frames."""
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    master = ROOT / "artwork/device/rgds.png"
    package = ROOT / "overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos"
    for variant in ("files", "white-files"):
        folder = package / variant / "assets/menu"
        for name in ("settings.png", "system-manager-main.png"):
            shutil.copy2(master, folder / name)
        subprocess.run(["rsvg-convert", "-w", "320", "-h", "480", "-o",
                        str(folder / "settings-card.png"), str(folder / "settings.svg")], check=True)


if __name__ == "__main__":
    main()
