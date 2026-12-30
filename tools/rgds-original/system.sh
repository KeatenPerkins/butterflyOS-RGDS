#!/bin/bash
# Run inside the private extraction workspace.
set -euo pipefail
test "$(cat root/usr/share/butterflyos/update-device)" = Anbernic_RG_DS_Plus
q=root/usr/lib/autostart/quirks/devices
ds="$q/Anbernic RG DS"
for file in 050-butterflyos-ui 051-butterflyos-pico8 052-controller-menu 053-gb-palette 054-tool-apps firstboot.d/010-welcome; do
    install -Dm755 "$ds Plus/$file" "$ds/$file"
done
for f in root/usr/bin/{autostart,input_sense} root/usr/lib/autostart/common/{001-sync-modules,010-pico8}; do
    grep -q 'Anbernic RG DS Plus' "$f"
    sed -i 's/Anbernic RG DS Plus/Anbernic RG DS/g' "$f"
    bash -n "$f"
done
# The pinned Plus image already selects EasyCast and EasyPSP for Auto.
# Mirror patch 0051 in the extracted launcher without changing user overrides.
test -x root/usr/lib/butterflyos-easy/easycast/flycast
test -x root/usr/lib/butterflyos-easy/easypsp/PPSSPPSDL
test -x root/usr/bin/butterflyos-easy-start
sed -i '/^  dreamcast:easycast|psp:easypsp)/{n;s@if \[\[ "${QUIRK_DEVICE}" == "Anbernic RG DS Plus" ]]; then@if [[ "${QUIRK_DEVICE}" == "Anbernic RG DS Plus" || "${QUIRK_DEVICE}" == "Anbernic RG DS" ]]; then@;}' root/usr/bin/runemu.sh
grep -A1 -F '  dreamcast:easycast|psp:easypsp)' root/usr/bin/runemu.sh | grep -Fq 'if [[ "${QUIRK_DEVICE}" == "Anbernic RG DS Plus" || "${QUIRK_DEVICE}" == "Anbernic RG DS" ]]; then'
bash -n root/usr/bin/runemu.sh
printf 'Anbernic_RG_DS\n' > root/usr/share/butterflyos/update-device
python3 - <<'PY'
import json
from pathlib import Path
f=Path('root/usr/share/butterflyos/apps/config.json')
c=json.loads(f.read_text())
assert c['profile']['id']=='rgds-plus'
c['profile']['id']='rgds'
c['profile']['features']=['sdl2','python3','bslap-rgds-v1','rocknix-storage-v1','bananads-runtime-v1','peel-runtime-v1']
# Isolate family testing from the production Plus and Flip catalog.
c['catalog_url']='https://github.com/KeatenPerkins/ButterflyOS-Tools/releases/download/rgds-family-preview-1/catalog.json'
f.write_text(json.dumps(c,indent=2)+'\n')
PY
# No second game slot. No internal flash utilities in bring-up.
mv 'root/usr/config/modules/Format 2nd SD Card.sh' ./excluded-format.sh
for f in installtointernal updateabl; do mv "root/usr/bin/$f" "./excluded-$f"; done
# OTA keeps the SD-only board file. Never run the Plus bootloader updater.
here=$(dirname "$(realpath "$0")")
python3 "$here/../update_device_art.py" --original-root root
install -m755 "$here/../../overlay/projects/ROCKNIX/packages/rocknix/sources/scripts/butterflyos-update" root/usr/bin/butterflyos-update
date -u +%Y%m%dT%H%M%SZ > update-version
install -m644 update-version root/usr/share/butterflyos/update-version
sha256sum KERNEL | cut -d' ' -f1 > root/usr/share/butterflyos/update-kernel-sha256
mv root/usr/share/bootloader ./excluded-plus-bootloader
install -Dm644 rk3568-anbernic-rg-ds.dtb root/usr/share/butterflyos/rgds.dtb

# The generic single-touch service Requires=sway.service, pulling Sway in
# before autostart has selected the GPU and mounted its EGL libraries.
# 111-sway-init handles both panels. Let autostart start the UI after it.
units=root/usr/lib/systemd/system
touch_link=$units/rocknix.target.wants/sway-touch.service
test "$(readlink "$touch_link")" = ../sway-touch.service
grep -q 'butterflyos-touch-mode prepare' root/usr/lib/autostart/common/111-sway-init
grep -q 'gpudriver --start' root/usr/lib/autostart/common/003-gpudriver
grep -Fq 'systemctl start ${UI_SERVICE}' root/usr/bin/autostart
unlink "$touch_link"
# Refuse an early start from any other caller until normal GPU setup is done.
# This per-boot marker is created by autostart just before it starts Sway.
install -d "$units/sway.service.d"
printf '%s\n' '[Unit]' 'ConditionPathExists=/run/rocknix/start.games' > "$units/sway.service.d/10-rgds-startup.conf"
