# SPDX-License-Identifier: GPL-3.0-or-later

PKG_NAME="butterflyos-3ds-lr"
PKG_VERSION="0.2.3-butterfly-menu1"
PKG_LICENSE="GPL-3.0-or-later AND MIT"
PKG_SITE="https://github.com/ievy3/Peel-3DS"
PKG_DEPENDS_TARGET="toolchain"
PKG_LONGDESC="Butterfly3DS standalone runtime with Peel and patched Mesa Panfrost"
PKG_TOOLCHAIN="manual"

makeinstall_target() {
  local runtime="${INSTALL}/usr/lib/butterfly3ds"
  install -d "${runtime}"
  cp -a "${PKG_BUILD}/runtime/." "${runtime}/"
  install -Dm755 "${PKG_BUILD}/start" "${INSTALL}/usr/bin/butterfly3ds-start"
  install -Dm755 "${PKG_BUILD}/launch" "${runtime}/launch"
  install -Dm755 "${PKG_BUILD}/restore" "${runtime}/restore"
  install -d "${INSTALL}/usr/share/licenses/butterfly3ds"
  mv "${runtime}/licenses/"* "${INSTALL}/usr/share/licenses/butterfly3ds/"
  rmdir "${runtime}/licenses"
}
