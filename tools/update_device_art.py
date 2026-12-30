#!/usr/bin/env python3
"""Render Settings cards from the matching handheld art and existing SVG frames."""
import argparse
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-root", type=Path, help="Extracted original RG DS image root")
    root = parser.parse_args().original_root
    if root is not None:
        if (root / "usr/share/butterflyos/update-device").read_text().strip() != "Anbernic_RG_DS":
            parser.error("Expected an original RG DS image")
        master = ROOT / "artwork/device/rgds.png"
        themes = root / "usr/share/themes"
        variants = ("es-theme-butterflyos", "ButterflyOS Clean", "ButterflyOS White")
        # The stock tools catalog uses the same filename for both input tests.
        shutil.copy2(master, root / "usr/config/modules/images/rgds.png")
    else:
        master = ROOT / "artwork/device/rgds+.png"
        themes = ROOT / "overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos"
        variants = ("files", "white-files")
    for variant in variants:
        folder = themes / variant / "assets/menu"
        for name in ("settings.png", "system-manager-main.png"):
            shutil.copy2(master, folder / name)
        subprocess.run(["rsvg-convert", "-w", "320", "-h", "480", "-o",
                        str(folder / "settings-card.png"), str(folder / "settings.svg")], check=True)


if __name__ == "__main__":
    main()
