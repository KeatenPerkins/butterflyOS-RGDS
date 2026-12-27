#!/usr/bin/env python3
"""Package the optional SDL BananaDS build, leaving Bslap and the OS copy alone."""
import argparse
import io
from pathlib import Path
import subprocess
import tempfile

from PIL import Image
from runtime_package import package

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / 'source/rocknix/build.ROCKNIX-RK3566.aarch64'
REVISION = 'b735f96b3acf8bfaba12004c7a7d53a3e95d5355'
ICON = ROOT / 'overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos/files/assets/systems/nds.png'


def pack(output):
    source = BUILD / 'build' / ('bananads-update-' + REVISION)
    icon = io.BytesIO()
    with Image.open(ICON) as image:
        image.thumbnail((160, 160))
        image.save(icon, format='PNG')
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp) / 'bananads'
        subprocess.run([BUILD / 'toolchain/bin/aarch64-rocknix-linux-gnu-strip', '-o', binary,
                        source / '.aarch64-rocknix-linux-gnu/bananads'], check=True)
        payload = {'bananads': binary.read_bytes(), 'assets/icon.png': icon.getvalue(),
                   'licenses/LICENSE': (source / 'bananads/LICENSE').read_bytes(),
                   'licenses/melonDS-LICENSE': (source / 'melonds-source/LICENSE').read_bytes(),
                   'licenses/THIRD_PARTY.md': (source / 'THIRD_PARTY.md').read_bytes(),
                   'revision.txt': (REVISION + '\n').encode()}
    return package('bananads', 'BananaDS – ButterflyOS Edition', '1.0.0',
                   'Updates Nintendo DS games. Bslap uses its own emulator.', payload, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    print(pack(parser.parse_args().output))
