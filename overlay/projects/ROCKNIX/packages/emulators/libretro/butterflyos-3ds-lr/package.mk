# SPDX-License-Identifier: GPL-3.0-or-later

PKG_NAME="butterflyos-3ds-lr"
PKG_VERSION="0.2.0"
PKG_LICENSE="GPL-3.0-or-later"
PKG_SITE="https://github.com/ievy3/Peel-3DS"
PKG_DEPENDS_TARGET="toolchain retroarch"
PKG_LONGDESC="Experimental RG DS Plus Azahar core built from Peel 3DS r29 sources"
PKG_TOOLCHAIN="manual"

makeinstall_target() {
  install -Dm755 "${PKG_BUILD}/azahar_libretro.so" "${INSTALL}/usr/lib/libretro/butterflyos_3ds_libretro.so"
  install -Dm644 "${PKG_BUILD}/butterflyos_3ds_libretro.info" "${INSTALL}/usr/lib/libretro/butterflyos_3ds_libretro.info"
  install -Dm644 "${PKG_BUILD}/core-options.cfg" "${INSTALL}/usr/config/butterflyos-3ds/core-options.cfg"
  for notice in "${PKG_BUILD}"/licenses/*; do
    install -Dm644 "${notice}" "${INSTALL}/usr/share/licenses/butterflyos-3ds/${notice##*/}"
  done
}
