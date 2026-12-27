#!/bin/bash
# Local, flash-only test. Do not run as root.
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
mcopy -i clean.img@@16777216 ::SYSTEM SYSTEM
mtype -i clean.img@@16777216 ::SYSTEM.md5 | sed 's|target/SYSTEM|SYSTEM|' | md5sum -c -
bash "$here/board.sh" "$k" .
unsquashfs -n -no-xattrs -d root SYSTEM
chmod 600 root/usr/cache/shadow
bash "$here/system.sh"
"$b/toolchain/bin/fakeroot" -- bash "$here/squash.sh" "$b/toolchain/bin/mksquashfs"
bash "$here/assemble.sh"
