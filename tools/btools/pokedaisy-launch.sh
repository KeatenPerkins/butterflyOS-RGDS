#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
set -eu

data=/storage/.config/pokedaisy
runtime="${BTOOLS_ROOT:?Launch PokéDaisy through Manage Tools}/runtime"
mkdir -p "$data/roms" "$data/saves" "$data/states"

rom_dirs=
for system in gb gbc gba nds; do
  directory="/storage/roms/$system"
  if [ -d "$directory" ]; then
    rom_dirs="${rom_dirs}${rom_dirs:+:}$directory"
  fi
done

export POCKET_FULLSCREEN=1 POCKET_RGDS_DUAL_SCREEN=1 POCKET_ROM_DIRS="$rom_dirs"
cd "$runtime"
exec ./pokedaisy-linux --data "$data"
