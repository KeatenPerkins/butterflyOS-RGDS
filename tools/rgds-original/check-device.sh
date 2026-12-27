#!/bin/sh
# Read-only. Run over SSH once the original RG DS boots.
set -eu
model=$(tr -d '\000' </proc/device-tree/model)
echo "$model"
test "$model" = "Anbernic RG DS"
test "$(cat /usr/share/butterflyos/update-device)" = Anbernic_RG_DS
test ! -e /sys/class/block/mmcblk0 || { echo 'Unexpected MMC0. Stop and inspect storage.'; exit 1; }
grep MemTotal /proc/meminfo
for dev in /sys/block/mmcblk*/device/type; do echo "$dev $(cat "$dev")"; done
for mode in /sys/class/drm/*DSI*/modes; do echo "$mode"; cat "$mode"; done
for dev in /sys/class/input/event*/device/name; do echo "$dev $(cat "$dev")"; done
cat /proc/asound/cards
for prop in /sys/class/power_supply/*/status /sys/class/power_supply/*/capacity; do
    if test -f "$prop"; then echo "$prop $(cat "$prop")"; fi
done
systemctl --failed --no-pager
