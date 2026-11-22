#!/usr/bin/env python3
"""Prepare an RG DS PokéDaisy package from an official, stable GitHub release."""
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
API = f'https://api.github.com/repos/{REPOSITORY}/releases'
DOWNLOAD = f'https://github.com/{REPOSITORY}/releases/download'
ASSET = 'pokedaisy-portmaster-aarch64.zip'
PREFIX = 'pokedaisy-portmaster-aarch64/pokedaisy/'
RUNTIME = {'pokedaisy-linux', 'pokedaisy_gbc_libretro.so', 'pokedaisy_gba_libretro.so', 'pokedaisy_ds_libretro.so'}
NOTICES = {'LICENSE', 'NOTICE', 'README.md', 'SOURCE.txt'}
VERSION = re.compile(r'v([0-9]{1,9}\.[0-9]{1,9}\.[0-9]{1,9})')
LIMIT = 128 * 1024**2


class HttpsOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith('https://'):
            raise ValueError('Upstream download redirected away from HTTPS')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'ButterflyOS-PokeDaisy-Packager'})
    return urllib.request.build_opener(HttpsOnly()).open(req, timeout=30)


def candidate(releases):
    if not isinstance(releases, list):
        raise ValueError('Expected an upstream release list')
    for release in releases:
        matched = VERSION.fullmatch(release.get('tag_name', ''))
        if not matched or release.get('draft') or release.get('prerelease'):
            continue
        asset = next((asset for asset in release.get('assets', []) if asset.get('name') == ASSET), None)
        if not asset:
            continue
        url = f'{DOWNLOAD}/{matched[0]}/{ASSET}'
        digest = asset.get('digest') or ''
        size = asset.get('size')
        if (asset.get('browser_download_url') != url or type(size) is not int or
                not 0 < size <= LIMIT or not re.fullmatch(r'sha256:[0-9a-f]{64}', digest)):
            raise ValueError('Official release asset metadata is incomplete or invalid')
        return matched[1], url, digest[7:], size
    raise ValueError('No stable upstream release contains the ARM64 PortMaster asset')


def download(url, digest, size, path):
    sha = hashlib.sha256()
    total = 0
    with request(url) as response, path.open('xb') as output:
        for chunk in iter(lambda: response.read(1024**2), b''):
            total += len(chunk)
            if total > size:
                raise ValueError('Upstream asset exceeds its published size')
            output.write(chunk)
            sha.update(chunk)
    if total != size or sha.hexdigest() != digest:
        raise ValueError('Upstream asset checksum or size mismatch')


def pack(upstream, version, url, digest, output):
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
    for name in RUNTIME:
        elf = files[name]
        if elf[:6] != b'\x7fELF\x02\x01' or elf[18:20] != b'\xb7\x00':
            raise ValueError('Expected an AArch64 ELF: ' + name)

    payload = {'runtime/' + name: (data, 0o755 if name == 'pokedaisy-linux' else 0o644)
               for name, data in files.items()}
    payload['bin/launch.sh'] = (Path(__file__).with_name('pokedaisy-launch.sh').read_bytes(), 0o755)
    payload['upstream.json'] = (json.dumps(dict(url=url, sha256=digest)).encode(), 0o644)
    manifest = dict(schema=1, id='pokedaisy', name='PokéDaisy', version=version, platform='rgds-plus',
                    api=1, kind='binary', entry='bin/launch.sh',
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
    metadata = dict(id='pokedaisy', name='PokéDaisy', version=version, filename=bundle.name, variant=variant,
                    description='Experimental Pokémon companion and emulator for the RG DS Plus.')
    bundle.with_suffix('.metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    return bundle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    with request(API + '?per_page=30') as response:
        releases = json.loads(response.read(8 * 1024**2 + 1))
    version, url, digest, size = candidate(releases)
    with tempfile.TemporaryDirectory() as folder:
        upstream = Path(folder) / ASSET
        download(url, digest, size, upstream)
        print(pack(upstream, version, url, digest, args.output))


if __name__ == '__main__':
    main()
