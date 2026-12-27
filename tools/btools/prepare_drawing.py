#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Package Bdraw for the existing RG DS Plus optional tool feed."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import zipfile

ID = 'drawing'
NAME = 'Bdraw'
PLATFORM = 'rgds-plus'
SOURCE = Path(__file__).resolve().with_name('drawing')
LICENSE = (SOURCE.parents[2] / 'overlay/projects/ROCKNIX/packages/misc/'
           'butterflyos-pokemon/licenses/GPL-2.0-or-later.txt')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pack(version, output):
    if not re.fullmatch(r'\d{1,9}\.\d{1,9}\.\d{1,9}', version):
        raise ValueError('Use a three-part app version')
    icon = (SOURCE / 'icon.png').read_bytes()
    payload = {
        'bin/main.py': ((SOURCE / 'main.py').read_bytes(), 0o755),
        'bin/canvas.py': ((SOURCE / 'canvas.py').read_bytes(), 0o644),
        'assets/icon.png': (icon, 0o644),
        'licenses/GPL-2.0-or-later.txt': (LICENSE.read_bytes(), 0o644),
    }
    manifest = dict(schema=1, id=ID, name=NAME, version=version, platform=PLATFORM,
                    api=1, kind='python', entry='bin/main.py', icon='assets/icon.png',
                    files={name: dict(sha256=digest(data), mode=mode)
                           for name, (data, mode) in payload.items()})
    payload['manifest.json'] = (json.dumps(manifest, sort_keys=True).encode(), 0o644)
    output.mkdir(parents=True, exist_ok=True)
    bundle = output / f'{ID}-{PLATFORM}-{version}.zip'
    with zipfile.ZipFile(bundle, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, (data, mode) in sorted(payload.items()):
            entry = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | mode) << 16
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
    variant = dict(platforms=[PLATFORM], architectures=['aarch64'], native=False, api=1,
                   requires=['python3', 'sdl2', 'rocknix-storage-v1'],
                   sha256=digest(bundle.read_bytes()), size=bundle.stat().st_size,
                   unpacked_size=sum(len(data) for data, _ in payload.values()))
    icon_file = bundle.with_suffix('.icon.png')
    icon_file.write_bytes(icon)
    metadata = dict(id=ID, name=NAME, version=version, filename=bundle.name, variant=variant,
                    description='Sketch on the lower touchscreen and preview above. Save and reopen PNG drawings.',
                    icon=dict(filename=icon_file.name, sha256=digest(icon), size=len(icon)))
    bundle.with_suffix('.metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    return bundle


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', default='0.2.0')
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    print(pack(args.version, args.output))
