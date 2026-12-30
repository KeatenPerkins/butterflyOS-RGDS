#!/bin/bash
# Local, OTA-capable original RG DS test. Do not run as root.
set -euo pipefail
test "$(id -u)" != 0
here=$(dirname "$(realpath "$0")")
img=$(realpath "${1:?Stable Plus 20261227T020153Z img.gz}")
b=$(realpath "${2:?Matching ROCKNIX build.ROCKNIX-RK3566.aarch64 directory}")
k=$b/build/linux-7.2.11
mkdir "${3:?New scratch directory}"
cd "$3"
printf '%s  %s\n' af06ecf8bd4ee00ce60bbd20d2813f27ba3a8d07a8a9a499a9fb3a5f2799bb1d "$img" | sha256sum -c -
gzip -dc "$img" > clean.img
mcopy -i clean.img@@16777216 ::KERNEL test-kernel
cmp test-kernel "$k/arch/arm64/boot/Image"
python3 "$here/splash.py" "$b" "$PWD"
mcopy -i clean.img@@16777216 ::SYSTEM SYSTEM
mtype -i clean.img@@16777216 ::SYSTEM.md5 | sed 's|target/SYSTEM|SYSTEM|' | md5sum -c -
bash "$here/board.sh" "$k" .
unsquashfs -n -no-xattrs -d root SYSTEM
chmod 600 root/usr/cache/shadow
bash "$here/system.sh"
install -m755 "$here/../../overlay/projects/ROCKNIX/packages/misc/butterflyos-apps/sources/btools.py" root/usr/bin/btools
install -m755 "$here/../../overlay/projects/ROCKNIX/packages/emulators/libretro/butterflyos-3ds-lr/sources/restore" root/usr/lib/butterfly3ds/restore
bash "$here/panfrost.sh" "$b" "$PWD"
install -m644 panfrost/panfrost.ko root/usr/lib/kernel-overlays/base/lib/modules/7.2.11/kernel/drivers/gpu/drm/panfrost/panfrost.ko
python3 "$here/wizard.py" "$b" "$PWD/wizard"
install -m755 wizard/emulationstation root/usr/bin/emulationstation
"$b/toolchain/bin/fakeroot" -- bash "$here/squash.sh" "$b/toolchain/bin/mksquashfs"
bash "$here/assemble.sh"
python3 "$here/../butterflyos-update-package.py" --original-build "$PWD" --tag "development-rgds-$(cat update-version)" --output ota
python3 "$here/verify-ota.py" "$PWD"
python3 "$here/../../tests/rgds-original-boot-test.py" "$PWD"
