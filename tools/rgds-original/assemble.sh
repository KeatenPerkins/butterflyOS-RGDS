#!/bin/bash
set -euo pipefail
name=ButterflyOS-RGDS-$(cat update-version).img
test "$(stat -c %s clean.img)" = 2198863872
dtb=rk3568-anbernic-rg-ds.dtb
grep -q 'model = "Anbernic RG DS";' board.txt
grep -A20 'mmc@fe310000 {' board.txt | grep -q 'status = "disabled"'
grep -A20 'mmc@fe2b0000 {' board.txt | grep -q 'status = "okay"'
unsquashfs -lln preview.sq >newlist
grep -q '^-rwsr-x--- 0/81 .*usr/lib/dbus/dbus-daemon-launch-helper$' newlist
grep -q '^-rwsr-xr-x 0/0 .*usr/bin/busybox$' newlist
grep -q '^---------- 0/0 .*usr/cache/shadow$' newlist
awk '/^[-dl]/{if ($2!="0/0" && $2!="0/81") exit 1}' newlist
test "$(wc -l <newlist)" -gt 60000
cp --reflink=auto clean.img "$name"
fat="$name@@16777216"
mtype -i "$fat" ::extlinux/extlinux.conf | sed 's/rg-ds-plus.dtb/rg-ds.dtb/;s/ systemd.debug_shell=ttyS2//;s/^LABEL ROCKNIX/LABEL ButterflyOS/' > extlinux.conf
grep -Fxq "  FDT /device_trees/$dtb" extlinux.conf
mdel -i "$fat" ::device_trees/rk3568-anbernic-rg-ds-plus.dtb ::SYSTEM
mcopy -i "$fat" "$dtb" ::device_trees/
mcopy -oi "$fat" extlinux.conf ::extlinux/extlinux.conf
mcopy -oi "$fat" KERNEL ::KERNEL
md5sum KERNEL | sed 's|  KERNEL|  target/KERNEL|' > KERNEL.md5
mcopy -oi "$fat" KERNEL.md5 ::KERNEL.md5
mcopy -i "$fat" preview.sq ::SYSTEM
md5sum preview.sq | sed 's|preview.sq|target/SYSTEM|' > SYSTEM.md5
mcopy -oi "$fat" SYSTEM.md5 ::SYSTEM.md5
mtype -i "$fat" ::SYSTEM | cmp - preview.sq
mtype -i "$fat" ::device_trees/"$dtb" | cmp - "$dtb"
mtype -i "$fat" ::extlinux/extlinux.conf | cmp - extlinux.conf
mtype -i "$fat" ::SYSTEM.md5 | cmp - SYSTEM.md5
mtype -i "$fat" ::KERNEL | cmp - KERNEL
mtype -i "$fat" ::KERNEL.md5 | cmp - KERNEL.md5
cmp -n 16777216 clean.img "$name"
cmp -i 2164260864 clean.img "$name"
echo "Verified SD boot, kernel, DTB, SYSTEM, storage and GPT"
pigz -p 6 -1 -c "$name" > "$name.gz"
pigz -dc "$name.gz" | cmp - "$name"
sha256sum "$name.gz" | tee "$name.gz.sha256"
