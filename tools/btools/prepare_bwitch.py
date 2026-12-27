#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Build Bwitch from verified Python 3.14 AArch64 wheel archives."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'bwitch'
LICENSE = HERE.parents[1] / 'overlay/projects/ROCKNIX/packages/misc/butterflyos-pokemon/licenses/GPL-2.0-or-later.txt'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def vendor(cache):
    payload = {}
    for name, expected in json.loads((SOURCE / 'wheels.json').read_text()).items():
        path = cache / name
        if not path.exists():
            package, version = name.split('-')[:2]
            with urllib.request.urlopen(f'https://pypi.org/pypi/{package}/{version}/json', timeout=30) as resp:
                url = next(a['url'] for a in json.load(resp)['urls'] if a['filename'] == name)
            if not url.startswith('https://files.pythonhosted.org/'):
                raise ValueError('Unexpected wheel host')
            with urllib.request.urlopen(url, timeout=60) as resp:
                data = resp.read(32 << 20)
            if digest(data) != expected:
                raise ValueError(name)
            cache.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        if digest(path.read_bytes()) != expected:
            raise ValueError('Wheel verification failed: ' + name)
        with zipfile.ZipFile(path) as wheel:
            for entry in wheel.infolist():
                file = entry.filename
                if entry.is_dir() or file.startswith('pycountry/locales/') or file.endswith(('.pyc', '.pxd', '.pxi', '.pyx')):
                    continue
                target = 'bin/' + file
                if file.startswith('/') or '..' in Path(file).parts or target in payload:
                    raise ValueError(target)
                payload[target] = wheel.read(entry)
    return payload


def pack(output, cache, client_id=None):
    if client_id is None:
        client_id = (SOURCE / 'client-id.txt').read_text().strip()
    if client_id and not re.fullmatch(r'[a-z0-9]{20,50}', client_id):
        raise ValueError('Expected a public Twitch Client ID')
    payload = vendor(cache)
    for source in SOURCE.glob('*.py'):
        payload['bin/' + source.name] = source.read_bytes()
    payload['bin/client-id.txt'] = client_id.encode()
    payload['licenses/COPYING'] = LICENSE.read_bytes()
    icon = (SOURCE / 'icon.png').read_bytes()
    payload['assets/icon.png'] = icon
    version = '0.1.0'
    entry = 'bin/main.py'
    files = {name: dict(sha256=digest(data), mode=0o755 if name == entry else 0o644)
             for name, data in payload.items()}
    manifest = dict(schema=1, id='bwitch', name='Bwitch', version=version, platform='rgds-plus',
                    api=1, kind='python', entry=entry, icon='assets/icon.png', files=files)
    payload['manifest.json'] = json.dumps(manifest, sort_keys=True).encode()
    output.mkdir(parents=True, exist_ok=True)
    bundle = output / f'bwitch-rgds-plus-{version}.zip'
    with zipfile.ZipFile(bundle, 'x') as archive:
        for name, data in sorted(payload.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | files.get(name, {}).get('mode', 0o644)) << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    variant = dict(platforms=['rgds-plus'], architectures=['aarch64'], native=True, api=1,
                   requires=['python3', 'sdl2', 'rocknix-storage-v1'],
                   sha256=digest(bundle.read_bytes()), size=bundle.stat().st_size,
                   unpacked_size=sum(map(len, payload.values())))
    image_path = bundle.with_suffix('.icon.png')
    image_path.write_bytes(icon)
    metadata = dict(id='bwitch', name='Bwitch', version=version, filename=bundle.name, variant=variant,
                    description='Watch public Twitch streams with touch controls and local favorites.',
                    icon=dict(filename=image_path.name, sha256=digest(icon), size=len(icon)))
    bundle.with_suffix('.metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    return bundle


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cache', type=Path, required=True)
    parser.add_argument('--client-id')
    args = parser.parse_args()
    print(pack(args.output, args.cache, args.client_id))
