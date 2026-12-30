#!/bin/bash
# Build only the removable GPU module from the verified Lab kernel tree.
set -euo pipefail
base=$(realpath "$1")
k=$base/build/linux-7.2.11
src=$k/drivers/gpu/drm/panfrost
dest=$(realpath "$2")
mkdir "$dest/panfrost"
work=$dest/panfrost
cp "$src"/{Makefile,*.c,*.h} "$work/"
grep -q 'pm_runtime_put_noidle(pfdev->base.dev)' "$work/panfrost_drv.c"
# The pinned Plus tree already carries the runtime PM fix and Plus reset guard.
if ! grep -q 'of_machine_is_compatible("anbernic,rg-ds")' "$work/panfrost_device.c"; then
    sed -i 's/if (!of_machine_is_compatible("anbernic,rg-ds-plus"))/if (!of_machine_is_compatible("anbernic,rg-ds-plus") \&\&\n\t    !of_machine_is_compatible("anbernic,rg-ds"))/' "$work/panfrost_device.c"
fi
export PATH="$base/toolchain/bin:$PATH"
prefix=aarch64-rocknix-linux-gnu-
make -s -j4 -C "$k" M="$work" ARCH=arm64 CROSS_COMPILE="$prefix" CC="${prefix}gcc-16.2.0" modules
"${prefix}strip" --strip-debug "$work/panfrost.ko"
for board in rg-ds rg-ds-plus; do
    strings "$work/panfrost.ko" | grep -Fx "anbernic,$board"
done
for field in vermagic depends softdep alias; do
    diff -u <(modinfo -F "$field" "$src/panfrost.ko" | sort) <(modinfo -F "$field" "$work/panfrost.ko" | sort)
done
