#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-only
set -e
. /etc/profile
[ "${DEVICE_BUTTERFLY_DUAL_MENU}" = true ] || exit 1
[ -f "$1" ] || exit 1
APP_ROOT=/storage/.config/superdrastic
WORKDIR=${APP_ROOT}/drastic
mkdir -p "${WORKDIR}/config" "${WORKDIR}/system" "${WORKDIR}/savestates"
mkdir -p /storage/roms/nds
if [ -e "${WORKDIR}/backup" ] && [ ! -L "${WORKDIR}/backup" ]; then
  echo "Existing private save folder preserved: ${WORKDIR}/backup" >&2
  exit 1
fi
ln -sfn /storage/roms/nds "${WORKDIR}/backup"
if [ ! -f "${WORKDIR}/config/drastic.cfg" ]; then
  config=/storage/.config/drastic/config/drastic.cfg
  [ -f "$config" ] || config=/usr/config/drastic/config/drastic.cfg
  cp "$config" "${WORKDIR}/config/drastic.cfg"
fi
for directory in system microphone; do
  mkdir -p "${WORKDIR}/${directory}"
  for source in "/usr/config/drastic/${directory}/"*; do
    destination="${WORKDIR}/${directory}/${source##*/}"
    if [ -e "$source" ] && [ ! -e "$destination" ] && [ ! -L "$destination" ]; then
      cp -a "$source" "$destination"
    fi
  done
done
for asset in game_database.xml usrcheat.dat drastic_logo_0.raw drastic_logo_1.raw; do
  ln -sfn "/usr/config/drastic/${asset}" "${WORKDIR}/${asset}"
done
ln -sfn /usr/config/drastic/drastic "${WORKDIR}/drastic"
for bios in nds_bios_arm9.bin nds_bios_arm7.bin; do
  if [ -f "/storage/roms/bios/${bios}" ]; then
    ln -sfn "/storage/roms/bios/${bios}" "${WORKDIR}/system/${bios}"
  fi
done
python3 - "${WORKDIR}/config/drastic.cfg" <<'PYCFG'
from pathlib import Path
import re
import sys
path = Path(sys.argv[1])
text = path.read_text()
for control, button in (('FAST_FORWARD', 12), ('SAVE_STATE', 7), ('LOAD_STATE', 6), ('MENU', 10)):
    for group in ('a', 'b'):
        key = f'controls_{group}[CONTROL_INDEX_{control}]'
        line = key + ' = ' + str(1024 + button)
        pattern = r'^' + re.escape(key) + r'\s*=.*$'
        text = re.sub(pattern, lambda _: line, text, flags=re.M) if re.search(pattern, text, re.M) else text + '\n' + line + '\n'
path.write_text(text)
PYCFG
export DSFLIP_BUTTERFLY_CONTROLS=1 DSFLIP_EXIT_COMBO=0
export DSFLIP_DRASTIC_DIR="$WORKDIR"
export DSFLIP_STATE="${APP_ROOT}/state"
export DSFLIP_DATA="${APP_ROOT}/data" DSFLIP_LOGDIR="${APP_ROOT}/logs"
export DSFLIP_MENU=1 DSFLIP_MENU_FONT=/usr/share/fonts/liberation/LiberationSans-Regular.ttf
export DSFLIP_TOP=DSI-2 DSFLIP_TOUCH=fe5e0000.i2c
export DSFLIP_HANDOVER=vt DSFLIP_VT=12 DSFLIP_FALLBACK=0
export DSFLIP_CPUGOV=0 DSFLIP_GPU_CLOCKS=0 DSFLIP_AUDIO_RATE=0
export DSFLIP_LID=0 DSFLIP_HOME=0 DSFLIP_SHADER=none
export DSFLIP_SHADER_DIR=/usr/lib/superdrastic/shaders
unset LD_PRELOAD
exec /usr/lib/superdrastic/superdrastic-run "${WORKDIR}/drastic" "$1"
