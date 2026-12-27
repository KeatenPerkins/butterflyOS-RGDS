#!/usr/bin/env python3
"""Package the optional RG DS+ Peel runtime without building an OS image."""
import argparse
import hashlib
import io
from pathlib import Path
from runtime_package import package
import sys
import tempfile
import zipfile

from PIL import Image

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
from build_peel_frontend import UPDATE_NAME, build_frontend

ZIP_SHA = 'ae9bb8d1e27944f0eb8b46d57ec277d208789765653983d5df0a74fa52596226'
PREFIX = 'store/apps/peel3ds/runtime/'
ICON = TOOLS.parent / 'overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos/files/assets/systems/3ds.png'
VERSION = '0.3.1'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pack(archive, frontend, output):
    if digest(archive.read_bytes()) != ZIP_SHA:
        raise ValueError('Expected the pinned Peel 0.3.1 AArch64 ZIP')
    icon = io.BytesIO()
    with Image.open(ICON) as image:
        image.thumbnail((160, 160))
        image.save(icon, format='PNG')
    payload = {'peel': frontend.read_bytes(), 'assets/icon.png': icon.getvalue()}
    if b'ButterflyOS Edition' not in payload['peel']:
        raise ValueError('Missing themed frontend')
    with zipfile.ZipFile(archive) as release:
        for member in release.infolist():
            if not member.filename.startswith(PREFIX) or member.is_dir():
                continue
            name = member.filename[len(PREFIX):]
            if name in ('azahar_libretro.so', 'core-options.cfg') or name.startswith(('mesa/', 'licenses/')):
                payload[name] = release.read(member)
    required = {'azahar_libretro.so', 'core-options.cfg', 'mesa/gbm/dri_gbm.so',
                'mesa/libEGL.so.1', 'mesa/libGLESv2.so.2', 'mesa/libgbm.so.1',
                'licenses/THIRD-PARTY-NOTICES.txt'}
    if not required.issubset(payload):
        raise ValueError('Missing runtime files')
    return package('peel', 'Butterfly3DS', VERSION,
                   'Updates Peel in Games. Remove to use the built-in version.', payload, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('archive', 'toolchain', 'output'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        frontend = Path(tmp) / 'peel'
        build_frontend(args.archive.with_name(UPDATE_NAME), args.toolchain, frontend)
        print(pack(args.archive, frontend, args.output))
