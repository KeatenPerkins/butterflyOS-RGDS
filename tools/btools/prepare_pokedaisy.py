#!/usr/bin/env python3
"""Prepare an RG DS PokéDaisy package from pinned upstream and tested RG DS binaries."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import tempfile
import urllib.request
import zipfile

REPOSITORY = 'lidor30/pokedaisy'
UPSTREAM_TAG = 'v1.6.1'
UPSTREAM_REVISION = '386d577967d27dbbd0aedc8760d091af66bebdeb'
UPSTREAM_SHA256 = '32b74c8f48483c4b06567e60589c9b547259846510f0897d901b96b3e034496d'
ASSET = 'pokedaisy-portmaster-aarch64.zip'
DOWNLOAD = f'https://github.com/{REPOSITORY}/releases/download/{UPSTREAM_TAG}/{ASSET}'
PREFIX = 'pokedaisy-portmaster-aarch64/pokedaisy/'
CUSTOM_RUNTIME = {'pokedaisy-linux', 'pokedaisy_gbc_libretro.so', 'pokedaisy_gba_libretro.so'}
RUNTIME = CUSTOM_RUNTIME | {'pokedaisy_ds_libretro.so'}
NOTICES = {'LICENSE', 'NOTICE', 'README.md', 'SOURCE.txt'}
VERSION = re.compile(r'[0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9}')
ICON = Path(__file__).with_name('assets') / 'pokedaisy.png'
LIMIT = 128 * 1024**2


class HttpsOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith('https://'):
            raise ValueError('Upstream download redirected away from HTTPS')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'ButterflyOS-PokeDaisy-Packager'})
    return urllib.request.build_opener(HttpsOnly()).open(req, timeout=30)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pack(upstream, version, runtime, output):
    if upstream.stat().st_size > LIMIT or digest(upstream.read_bytes()) != UPSTREAM_SHA256:
        raise ValueError('Expected the pinned upstream v1.6.1 ARM64 archive')
    if not VERSION.fullmatch(version) or tuple(map(int, version.split('.'))) <= (1, 6, 1):
        raise ValueError('The RG DS package version must sort above upstream 1.6.1')
    files = {}
    total = 0
    with zipfile.ZipFile(upstream) as archive:
        for entry in archive.infolist():
            if not entry.filename.startswith(PREFIX) or entry.is_dir():
                continue
            name = entry.filename[len(PREFIX):]
            path = PurePosixPath(name)
            if name not in RUNTIME | NOTICES and not name.startswith('licenses/'):
                continue
            kind = stat.S_IFMT(entry.external_attr >> 16)
            if (path.is_absolute() or '..' in path.parts or '\\' in name or
                    path.as_posix() != name or kind not in (0, stat.S_IFREG) or name in files):
                raise ValueError('Invalid upstream archive member: ' + name)
            total += entry.file_size
            if total > LIMIT:
                raise ValueError('Expanded upstream package is too large')
            files[name] = archive.read(entry)
    if not (RUNTIME | NOTICES) <= files.keys():
        raise ValueError('Upstream release is missing an expected binary or license')
    if f'Commit: {UPSTREAM_REVISION}'.encode() not in files['SOURCE.txt']:
        raise ValueError('Upstream source revision does not match the RG DS patch')
    for name in CUSTOM_RUNTIME:
        binary = runtime / name
        if binary.stat().st_size > LIMIT:
            raise ValueError('Local runtime binary exceeds the size limit')
        files[name] = binary.read_bytes()
    for name in RUNTIME:
        elf = files[name]
        if elf[:6] != b'\x7fELF\x02\x01' or elf[18:20] != b'\xb7\x00':
            raise ValueError('Expected an AArch64 ELF: ' + name)

    payload = {'runtime/' + name: (data, 0o755 if name == 'pokedaisy-linux' else 0o644)
               for name, data in files.items()}
    payload['bin/launch.sh'] = (Path(__file__).with_name('pokedaisy-launch.sh').read_bytes(), 0o755)
    payload['upstream.json'] = (json.dumps(dict(url=DOWNLOAD, sha256=UPSTREAM_SHA256,
                                               revision=UPSTREAM_REVISION, rgds_binaries=sorted(CUSTOM_RUNTIME))).encode(), 0o644)
    icon = ICON.read_bytes()
    payload['assets/icon.png'] = (icon, 0o644)
    manifest = dict(schema=1, id='pokedaisy', name='PokéDaisy', version=version, platform='rgds-plus',
                    api=1, kind='binary', entry='bin/launch.sh', icon='assets/icon.png',
                    files={name: dict(sha256=hashlib.sha256(data).hexdigest(), mode=mode)
                           for name, (data, mode) in payload.items()})
    payload['manifest.json'] = (json.dumps(manifest, sort_keys=True).encode(), 0o644)
    output.mkdir(parents=True, exist_ok=True)
    bundle = output / f'pokedaisy-rgds-plus-{version}.zip'
    with zipfile.ZipFile(bundle, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, (data, mode) in sorted(payload.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | mode) << 16
            archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    variant = dict(platforms=['rgds-plus'], architectures=['aarch64'], native=True, api=1,
                   requires=['sdl2', 'rocknix-storage-v1'],
                   sha256=hashlib.sha256(bundle.read_bytes()).hexdigest(), size=bundle.stat().st_size,
                   unpacked_size=sum(len(data) for data, _ in payload.values()))
    icon_file = bundle.with_suffix('.icon.png')
    icon_file.write_bytes(icon)
    metadata = dict(icon=dict(filename=icon_file.name, sha256=digest(icon), size=len(icon)), id='pokedaisy', name='PokéDaisy', version=version, filename=bundle.name, variant=variant,
                    description='Pokémon emulator with a touchscreen companion for GB, GBC and GBA on RG DS Plus.')
    bundle.with_suffix('.metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--version', required=True)
    parser.add_argument('--runtime-dir', required=True, type=Path)
    parser.add_argument('--upstream-archive', type=Path)
    args = parser.parse_args()
    if args.upstream_archive:
        print(pack(args.upstream_archive, args.version, args.runtime_dir, args.output))
        return
    with tempfile.TemporaryDirectory() as folder:
        upstream = Path(folder) / ASSET
        with request(DOWNLOAD) as response:
            data = response.read(LIMIT + 1)
        if len(data) > LIMIT or digest(data) != UPSTREAM_SHA256:
            raise ValueError('Upstream asset checksum or size mismatch')
        upstream.write_bytes(data)
        print(pack(upstream, args.version, args.runtime_dir, args.output))


if __name__ == '__main__':
    main()
