#!/bin/bash
set -euo pipefail
here=$(dirname "$(realpath "$0")")
k=$(realpath "${1:?Linux build directory}")
dest=$(realpath "${2:?output directory}")
cd "$k"
cpp -nostdinc -I scripts/dtc/include-prefixes -I arch/arm64/boot/dts/rockchip -undef -D__DTS__ -x assembler-with-cpp "$here/board.dts" |
 scripts/dtc/dtc -q -I dts -O dtb -o "$dest/rk3568-anbernic-rg-ds.dtb" -
scripts/dtc/dtc -q -I dtb -O dts "$dest/rk3568-anbernic-rg-ds.dtb" > "$dest/board.txt"
