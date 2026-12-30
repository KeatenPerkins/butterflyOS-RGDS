#!/usr/bin/env python3
"""Render menu cards from the matching handheld art and existing SVG frames."""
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
        cards = {"settings": "settings-card"}
        width, height = 320, 480
        if root is not None:
            # Match the 640x480 carousel exactly. Opacity indicates focus without resampling.
            width, height = 120, 180
            cards.update({name: name for name in ("games", "auto-favorites", "media", "tools")})
            theme = themes / variant / "theme.xml"
            xml = theme.read_text()
            for key, value in (("logoSize", "0.1875 0.68"), ("logoScale", "1.00"),
                               ("minLogoOpacity", "0.60")):
                start = xml.index(f"<{key}>") + len(key) + 2
                xml = xml[:start] + value + xml[xml.index(f"</{key}>", start):]
            theme.write_text(xml)
        for src, dest in cards.items():
            subprocess.run(["rsvg-convert", "-w", str(width), "-h", str(height), "-o",
                            str(folder / (dest + ".png")), str(folder / (src + ".svg"))], check=True)


if __name__ == "__main__":
    main()
