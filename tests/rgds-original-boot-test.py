#!/usr/bin/env python3
"""Run only the pre-write checks from a Lab build's init against a temporary card."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys


def run(build, root):
    init = (build/'splash/init').read_text()
    assert 'update_bootloader ||' not in init
    first = init.index('  case "${UPDATE_TAR##*/}" in', init.index('check_update()'))
    filename = init[first:init.index('  UPDATE_IMG=""', first)]
    first = init.index('    candidate_version=${UPDATE_TAR##*/')
    checks = init[first:init.index('      echo "Update cancelled:', first)]
    # Use the actual filename and compatibility predicates, no mounts or writes.
    script = 'check() {\n' + filename + checks + '      return 1\n    fi\n    echo ACCEPT\n}\ncheck\n'
    for path in ('/sysroot/', '/update/', '/flash/', '/sys/firmware/'):
        script = script.replace(path, './'+path[1:])
    current = '20000101T000000Z'
    candidate = (build/'update-version').read_text().strip()
    version = 'ButterflyOS-RGDS-' + candidate + '.tar'
    plus = version.replace('RGDS-', 'RGDS-Plus-')
    dtb = 'rk3568-anbernic-rg-ds.dtb'
    files = {
        'sysroot/usr/share/butterflyos/update-version': current.encode(),
        'update/usr/share/butterflyos/update-device': b'Anbernic_RG_DS',
        'update/usr/share/butterflyos/update-version': candidate.encode(),
        'update/usr/share/butterflyos/update-kernel-sha256': hashlib.sha256(b'kernel').hexdigest().encode(),
        'update/usr/share/butterflyos/rgds.dtb': b'board',
        'flash/device_trees/'+dtb: b'board',
        'flash/extlinux/extlinux.conf': ('  FDT /device_trees/'+dtb+'\n').encode(),
        'update/etc/os-release': b'HW_ARCH="aarch64"\n',
        'sys/firmware/devicetree/base/model': b'Anbernic RG DS\0',
        'KERNEL': b'kernel', version: b'', plus: b'',
    }
    for name, data in files.items():
        path = root/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(data)

    def accepts(name):
        result = subprocess.run(['sh','-c',script], cwd=root, text=True, capture_output=True,
                                env=dict(UPDATE_TAR='./'+name,UPDATE_DIR='.',UPDATE_KERNEL='KERNEL',
                                         PATH='/usr/bin:/bin'))
        assert not result.stderr, result.stderr
        return 'ACCEPT' in result.stdout

    assert accepts(version)
    assert not accepts(plus)
    for name, invalid in [
        ('KERNEL', b'wrong kernel'),
        ('update/usr/share/butterflyos/update-device', b'Anbernic_RG_DS_Plus'),
        ('update/usr/share/butterflyos/update-version', current.encode()),
        ('sysroot/usr/share/butterflyos/update-version', candidate.encode()),
        ('sysroot/usr/share/butterflyos/update-version', b'20991231T235959Z'),
        ('sys/firmware/devicetree/base/model', b'Anbernic RG DS Plus\0'),
        ('flash/device_trees/'+dtb, b'other board'),
        ('flash/extlinux/extlinux.conf', b'  FDT /device_trees/rk3568-anbernic-rg-ds-plus.dtb'),
        ('update/etc/os-release', b'HW_ARCH="arm"'),
    ]:
        (root/name).write_bytes(invalid)
        assert not accepts(version), name
        (root/name).write_bytes(files[name])
    assert accepts(version)
    print('Original RG DS boot checks passed')


if __name__ == '__main__':
    with TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]), Path(tmp))
