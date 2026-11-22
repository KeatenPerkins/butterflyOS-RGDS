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


def main(work):
    stamp = '20261122T200000Z'
    marker = work / 'root/usr/share/butterflyos'
    marker.mkdir(parents=True)
    (marker / 'update-device').write_text(updater.DEVICE + '\n')
    (marker / 'update-version').write_text(stamp + '\n')
    system = work / 'SYSTEM'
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
    subprocess.run([sys.executable, str(ROOT / 'tools/butterflyos-update-package.py'),
                    '--build-tar', str(build), '--tag', tag, '--output', str(output)], check=True)
    raw = (output / 'butterflyos-update.json').read_bytes()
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
    config = dict(manifest='http://192.168.1.21:8000/candidate/butterflyos-update.json',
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

    updater.STAGING = work / 'staged'
    updater.DOWNLOADS = work / 'cache'
    avfs = updater.STAGING / '.tmp/avfs'
    avfs.mkdir(parents=True)
    interrupted = avfs / 'retained-package'
    interrupted.touch()
    disk = updater.shutil.disk_usage('/')
    ample = disk._replace(free=9 * 1024**3)
    with patch.object(updater, 'check_battery'), patch.object(updater.shutil, 'disk_usage', return_value=ample):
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
        main(Path(folder))
    print('RG DS OTA tests passed')
