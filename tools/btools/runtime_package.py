import hashlib
import json
import stat
import zipfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def package(ident, name_label, version, description, payload, output):
    executable = payload[ident]
    if executable[:6] != b'\x7fELF\x02\x01' or executable[18:20] != b'\xb7\x00':
        raise ValueError('Expected a Linux AArch64 executable')
    files = {name: dict(sha256=digest(data), mode=0o755 if name == ident else 0o644)
             for name, data in payload.items()}
    manifest = dict(schema=1, id=ident, name=name_label, version=version, platform='rgds-plus',
                    api=1, runtime_api=1, kind='binary', entry=ident, icon='assets/icon.png', files=files)
    payload['manifest.json'] = json.dumps(manifest, sort_keys=True).encode()
    output.mkdir(parents=True, exist_ok=True)
    bundle = output / f'{ident}-rgds-plus-{version}.zip'
    with zipfile.ZipFile(bundle, 'x') as archive_out:
        for name, data in sorted(payload.items()):
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = (stat.S_IFREG | files.get(name, {}).get('mode', 0o644)) << 16
            archive_out.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
    variant = dict(platforms=['rgds-plus'], architectures=['aarch64'], native=True, api=1,
                   requires=[ident + '-runtime-v1'], sha256=digest(bundle.read_bytes()),
                   size=bundle.stat().st_size, unpacked_size=sum(map(len, payload.values())))
    image_path = bundle.with_suffix('.icon.png')
    image_path.write_bytes(payload['assets/icon.png'])
    metadata = dict(id=ident, name=name_label, version=version, filename=bundle.name, variant=variant,
                    description=description,
                    icon=dict(filename=image_path.name, sha256=digest(payload['assets/icon.png']), size=image_path.stat().st_size))
    bundle.with_suffix('.metadata.json').write_text(json.dumps(metadata, indent=2) + '\n')
    return bundle
