"""Lab only: rebuild the pinned kernel's embedded splash without touching its code."""
from pathlib import Path
import subprocess as sp
import sys

base, work = (Path(a).resolve() for a in sys.argv[1:])
package = Path(__file__).resolve().parents[2]/'overlay/projects/ROCKNIX/packages/tools/rocknix-splash'
src, = (base/'build').glob('rocknix-splash-9d295bcb*')
kernel = base/'build/linux-7.2.11'
dest = work/'splash'
dest.mkdir(exist_ok=True)
main = dest/'main.c'
main.write_bytes((src/'main.c.orig').read_bytes())
for patch in sorted((package/'patches').glob('*.patch')):
    sp.run(['patch','--batch','--fuzz=0',main,patch],check=True,cwd=dest)
binary = dest/'rocknix-splash'
sp.run([base/'toolchain/bin/aarch64-rocknix-linux-gnu-gcc-16.2.0','-Os','-s','-I',src,
        main, *(src/(name+'.c') for name in ('fbsplash','svg_parser','svg_renderer','dt_rotation','integrity')),
        '-lm','-o',binary],check=True)
payload = binary.read_bytes()
for model in (b'Anbernic RG DS', b'Anbernic RG DS Plus'):
    assert model+b'\0' in payload
original = (kernel/'usr/initramfs_inc_data').read_bytes()
archive = sp.check_output(['lzop','-dc'],input=original)
assert archive == (kernel/'usr/initramfs_data.cpio').read_bytes()
assert (package/'files/butterflyos-boot-640x480.ppm').read_bytes() in archive
# Preserve newc ownership, permissions and every other entry byte-for-byte.
def replace_entry(archive, target, payload):
    pos = 0
    while True:
        assert archive[pos:pos+6] == b'070701'
        size = int(archive[pos+54:pos+62],16)
        end = pos+110+int(archive[pos+94:pos+102],16)
        name = archive[pos+110:end-1]
        data = (end+3)&~3
        after = (data+size+3)&~3
        if name == target:
            break
        assert name != b'TRAILER!!!'
        pos = after
    return (archive[:pos+54]+('%08x'%len(payload)).encode()+archive[pos+62:data]+
               payload+bytes(-len(payload)%4)+archive[after:])

init = dest/'init'
init.write_bytes(sp.check_output(['cpio','-i','--quiet','--to-stdout','init'],input=archive))
sp.run(['patch','--batch','--fuzz=0',init,Path(__file__).resolve().with_name('ota-init.patch')],check=True)
sp.run(['bash','-n',init],check=True)
updated = replace_entry(archive,b'init',init.read_bytes())
updated = replace_entry(updated,b'usr/bin/rocknix-splash',payload)
updated += bytes(-len(updated)%512)
packed = sp.check_output(['lzop','-9c'],input=updated)
assert len(packed)<=len(original), (len(packed),len(original))
image = (work/'test-kernel').read_bytes()
assert image.count(original)==1
# Linux unpack_to_rootfs skips NUL padding between compressed archives.
result = image.replace(original,packed.ljust(len(original),b'\0'))
assert len(result)==len(image)
offset = image.index(original)
check = sp.check_output(['lzop','-dc'],input=result[offset:offset+len(packed)])
assert check == updated
assert sp.check_output(['cpio','-i','--quiet','--to-stdout','usr/bin/rocknix-splash'],input=check)==payload
assert sp.check_output(['cpio','-i','--quiet','--to-stdout','init'],input=check)==init.read_bytes()
(work/'KERNEL').write_bytes(result)
print('Verified embedded splash and both board names')
