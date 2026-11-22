#!/usr/bin/env python3
"""Verify release candidates without network access or executing app binaries."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import zipfile

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('btools',ROOT/'overlay/projects/ROCKNIX/packages/misc/butterflyos-apps/sources/btools.py')
btools=importlib.util.module_from_spec(spec);spec.loader.exec_module(btools)


def verify(candidate):
    plan=json.loads((candidate/'release-plan.json').read_text())
    assets=candidate/'assets'
    public=candidate/'repository/overlay/projects/ROCKNIX/packages/misc/butterflyos-apps/config/catalog-public.pem'
    for line in (assets/'SHA256SUMS').read_text().splitlines():
        expected,name=line.split('  ',1)
        btools.relative_path(name)
        if hashlib.sha256((assets/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('Release asset checksum mismatch: '+name)
    with tempfile.TemporaryDirectory() as directory:
        manager=btools.Manager(directory,dict(api=1,id='rgds-plus',arch='aarch64',features=['python3','sdl2','rocknix-storage-v1','bslap-rgds-v1']),public)
        raw,signature=(assets/'catalog.json').read_bytes(),(assets/'catalog.json.sig').read_bytes()
        catalog=manager.authenticate(raw,signature)
        if catalog['sequence']!=plan['sequence']:
            raise ValueError('Catalog sequence differs from release plan')
        btools.atomic_json(Path(directory)/'catalog.json',dict(data=raw.decode(),signature=signature.hex()))
        def fetch(url,target,limit,expected=None):
            prefix=f'https://github.com/{plan["repository"]}/releases/download/{plan["tag"]}/'
            if not url.startswith(prefix):
                raise ValueError('Artifact URL is not pinned to this release')
            name=url[len(prefix):]
            btools.relative_path(name)
            data=(assets/name).read_bytes()
            if len(data)>limit or (expected and hashlib.sha256(data).hexdigest()!=expected):
                raise ValueError('Invalid artifact: '+name)
            target.write_bytes(data)
            return len(data)
        manager.fetch=fetch
        for app in catalog['apps']:
            manager.install(app['id'])
            current=manager.state()['apps'][app['id']]['current']
            bundle,manifest=manager.verify(app['id'],current)
            for name in manifest['files']:
                if name=='bin/butterflyos-save-trade' or name.startswith('runtime/'):
                    data=(bundle/name).read_bytes()
                    if data[:4]==b'\x7fELF' and (data[4]!=2 or int.from_bytes(data[18:20],'little')!=183):
                        raise ValueError('Wrong native architecture: '+name)
                    if name=='bin/butterflyos-save-trade' and data[:4]!=b'\x7fELF':
                        raise ValueError('The save helper is not a native executable')
            print(app['name']+': signature, pinned URL, file hashes, architecture and installation passed')
    return plan

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('candidate',type=Path)
    verify(parser.parse_args().candidate)
