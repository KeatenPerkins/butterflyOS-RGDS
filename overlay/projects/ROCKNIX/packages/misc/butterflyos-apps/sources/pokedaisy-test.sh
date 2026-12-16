#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-or-later
. /etc/profile
set -eu
export POCKET_FULLSCREEN=1 POCKET_RGDS_DUAL_SCREEN=1
export POCKET_ROM_DIRS=/storage/roms/gb:/storage/roms/gbc:/storage/roms/gba
cd /usr/lib/butterflyos/pokedaisy-test
exec ./pokedaisy-linux --data /storage/.config/pokedaisy
