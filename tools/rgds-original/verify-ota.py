"""Check a completed original RG DS OTA using its actual packaged updater."""
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tarfile
import tempfile

build = Path(sys.argv[1]).resolve()
feed = build/'ota'
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)/'system'
    subprocess.run(['unsquashfs','-n','-no-xattrs','-d',root,build/'preview.sq',
                    'usr/bin/butterflyos-update','usr/share/butterflyos','usr/share/bootloader/update.sh'],
                   check=True,stdout=subprocess.DEVNULL)
    assert not (root/'usr/share/bootloader/update.sh').exists()
    verify = runpy.run_path(str(root/'usr/bin/butterflyos-update'))['validate_archive']
    api = verify.__globals__
    api['IDENTITY'] = identity = root/'usr/share/butterflyos'
    assert api['device']() == 'Anbernic_RG_DS'
    assert (identity/'rgds.dtb').read_bytes() == (build/'rk3568-anbernic-rg-ds.dtb').read_bytes()
    manifest = api['validate_manifest'](json.loads((feed/api['metadata_name']()).read_bytes()))
    assert manifest['version'] == (identity/'update-version').read_text().strip()
    package = feed/api['archive_name'](manifest['version'])
    assert package.stat().st_size == manifest['size']
    digest = hashlib.sha256()
    with package.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):
            digest.update(block)
    assert digest.hexdigest() == manifest['sha256']
    verify(package,manifest)
    with tarfile.open(package,'r:') as archive:
        for entry in archive:
            name = Path(entry.name).name
            if name in ('KERNEL','SYSTEM'):
                with archive.extractfile(entry) as stream, (build/('preview.sq' if name=='SYSTEM' else name)).open('rb') as expected:
                    for block in iter(lambda:stream.read(1024*1024),b''):
                        assert block == expected.read(len(block))
                    assert not expected.read(1)
print('Packaged updater, model, DTB, manifest, hashes and flash/OTA payload parity passed')
