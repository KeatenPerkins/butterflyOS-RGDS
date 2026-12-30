#!/usr/bin/env python3
"""Exercise RG DS OTA packaging, channel isolation, and staging with disposable files."""
import hashlib
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'overlay/projects/ROCKNIX/packages/rocknix/sources/scripts'
loader = SourceFileLoader('updater', str(SCRIPTS / 'butterflyos-update'))
updater = module_from_spec(spec_from_loader(loader.name, loader))
loader.exec_module(updater)


def rejected(test, message):
    try:
        test()
    except ValueError as error:
        assert message in str(error), error
    else:
        raise AssertionError('Unexpected acceptance')


def main(work, original):
    ident = 'Anbernic_RG_DS' if original else 'Anbernic_RG_DS_Plus'
    other = 'Anbernic_RG_DS_Plus' if original else 'Anbernic_RG_DS'
    metadata = 'butterflyos-update-rgds.json' if original else 'butterflyos-update.json'
    other_metadata = updater.PROFILES[other][1]
    stamp = '20261122T200000Z'
    marker = work / 'root/usr/share/butterflyos'
    marker.mkdir(parents=True)
    (marker / 'update-device').write_text(ident + '\n')
    (marker / 'update-version').write_text(stamp + '\n')
    updater.IDENTITY = marker
    updater.MODEL = work / 'model'
    with patch.object(updater.os,'uname') as uname:
        uname.return_value.machine = 'aarch64'
        updater.MODEL.write_bytes(updater.PROFILES[other][0] + bytes(1))
        rejected(updater.check_identity, 'hardware')
        updater.MODEL.write_bytes(updater.PROFILES[ident][0] + bytes(1))
        updater.check_identity()
        uname.return_value.machine = 'x86_64'
        rejected(updater.check_identity, 'hardware')
    (marker/'update-kernel-sha256').write_text(hashlib.sha256(b'test kernel').hexdigest())
    (work/'update-version').write_text(stamp)
    system = work / ('preview.sq' if original else 'SYSTEM')
    subprocess.run(['mksquashfs', str(work / 'root'), str(system), '-noappend',
                    '-processors', '1', '-quiet', '-no-progress'], check=True)
    kernel = work / 'KERNEL'
    kernel.write_bytes(b'test kernel')
    name = 'ButterflyOS-RGDS-Plus-bringup-' + stamp
    build = work / (name + '.tar')
    with tarfile.open(build, 'w') as archive:
        archive.add(system, name + '/target/SYSTEM')
        archive.add(kernel, name + '/target/KERNEL')
    tag = 'development-' + stamp
    output = work / 'candidate'
    args = ['--original-build', str(work)] if original else ['--build-tar', str(build)]
    command = [sys.executable, str(ROOT / 'tools/butterflyos-update-package.py'), *args,
               '--tag', tag, '--output', str(output)]
    if original:
        kernel.write_bytes(b'wrong kernel')
        bad = subprocess.run(command, capture_output=True)
        assert bad.returncode and b'Kernel does not match' in bad.stderr
        kernel.write_bytes(b'test kernel')
    subprocess.run(command, check=True)
    raw = (output / metadata).read_bytes()
    manifest = json.loads(raw)
    archive_path = next(output.glob('*.tar'))
    archive_bytes = archive_path.read_bytes()
    updater.validate_manifest(manifest)
    updater.validate_archive(archive_path, manifest)
    rejected(lambda: updater.validate_manifest(dict(manifest, device='Miyoo_Flip_V2')), 'not for')
    rejected(lambda: updater.validate_archive(archive_path, dict(manifest, version='20261122T210000Z')),
             'identity mismatch')

    updater.SYSTEM_CONFIG = work / 'system.cfg'
    updater.DEVELOPMENT_FEED = work / 'development.json'
    config = dict(manifest='http://192.168.1.21:8000/candidate/' + metadata,
                  sha256=hashlib.sha256(raw).hexdigest())
    updater.DEVELOPMENT_FEED.write_text(json.dumps(config))
    assert updater.update_channel() == 'stable'
    updater.SYSTEM_CONFIG.write_text('butterflyos.update.channel=development\n')
    assert updater.update_channel() == 'development'
    with patch.object(updater, 'request', return_value=io.BytesIO(raw)):
        assert updater.find_release('development')['url'].endswith('/' + archive_path.name)
    with patch.object(updater, 'request', return_value=io.BytesIO(raw + b' ')):
        rejected(lambda: updater.find_release('development'), 'metadata SHA-256')
    release = dict(tag_name=tag, prerelease=True, assets=[])
    with patch.object(updater, 'fetch_json', return_value=[release]):
        assert updater.find_release('stable') is None

    updater.DEVELOPMENT_FEED.unlink()
    rejected(lambda: updater.validate_manifest(dict(manifest, device=other)), 'not for')
    rejected(lambda: updater.validate_archive(archive_path, dict(manifest, device=other)), 'identity mismatch')
    other_url = manifest['url'].rsplit('/',1)[0] + '/' + updater.PROFILES[other][2] + stamp + '.tar'
    rejected(lambda: updater.validate_manifest(dict(manifest, url=other_url)), 'official')
    for channel in ('development','stable'):
        dev = channel == 'development'
        tag_name = tag if dev else 'stable-test'
        prefix = manifest['url'].rsplit('/',1)[0].replace(tag,tag_name) + '/'
        expected = dict(manifest, url=prefix+archive_path.name)
        foreign = dict(name=other_metadata,browser_download_url=prefix+other_metadata)
        mixed = dict(tag_name=tag_name, prerelease=dev, assets=[foreign,
            dict(name=metadata,browser_download_url=prefix+metadata),
            dict(name=archive_path.name,browser_download_url=expected['url'])])
        def fetch(url):
            if url.startswith('https://api.github.com/'):
                return [dict(mixed,assets=[foreign]), mixed]
            assert url == prefix+metadata
            return expected
        with patch.object(updater,'fetch_json',side_effect=fetch):
            assert updater.find_release(channel) == expected
            assert updater.find_release('stable' if dev else 'development') is None
    updater.STAGING = work / 'staged'
    updater.DOWNLOADS = work / 'cache'
    avfs = updater.STAGING / '.tmp/avfs'
    avfs.mkdir(parents=True)
    interrupted = avfs / 'retained-package'
    interrupted.touch()
    disk = updater.shutil.disk_usage('/')
    ample = disk._replace(free=9 * 1024**3)
    with patch.object(updater.os, 'sync'), patch.object(updater, 'check_battery'), patch.object(updater.shutil, 'disk_usage', return_value=ample):
        rejected(lambda: updater.stage(manifest), 'already staged')
        assert interrupted.is_file()
        interrupted.unlink()
        with patch.object(updater, 'request', return_value=io.BytesIO(archive_bytes[:-1])):
            rejected(lambda: updater.stage(manifest), 'SHA-256 mismatch')
            assert not list(updater.STAGING.iterdir())
        with patch.object(updater, 'request', return_value=io.BytesIO(archive_bytes)):
            updater.stage(manifest)
        assert (updater.STAGING / archive_path.name).read_bytes() == archive_bytes
        rejected(lambda: updater.stage(manifest), 'already staged')


if __name__ == '__main__':
    with TemporaryDirectory() as folder:
        for original in (False, True):
            main(Path(folder)/str(original), original)
    print('RG DS OTA tests passed')
