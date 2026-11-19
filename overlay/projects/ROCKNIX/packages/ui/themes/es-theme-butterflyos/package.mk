# SPDX-License-Identifier: GPL-2.0-only
# Copyright (C) 2026 Keaten Perkins

PKG_NAME="es-theme-butterflyos"
PKG_VERSION="0.1.20-rgds1"
PKG_LICENSE="GPL-2.0-only"
PKG_SITE="https://github.com/KeatenPerkins/butterflyOS"
PKG_URL=""
PKG_LONGDESC="ButterflyOS controller-first EmulationStation theme"
PKG_TOOLCHAIN="manual"
PKG_DEPENDS_TARGET="toolchain Python3 lowerdeck"

makeinstall_target() {
  mkdir -p ${INSTALL}/usr/lib/systemd/system-generators
  install -m 0755 ${PKG_DIR}/sources/butterflyos-boot-order-generator \
    ${INSTALL}/usr/lib/systemd/system-generators/butterflyos-boot-order-generator
  mkdir -p ${INSTALL}/usr/share/butterflyos/game-panel
  install -m 0644 ${PKG_DIR}/sources/game-panel/main.py ${INSTALL}/usr/share/butterflyos/game-panel/
  mkdir -p ${INSTALL}/usr/bin
  install -m 0755 ${PKG_DIR}/sources/butterflyos-menu-hotkey ${INSTALL}/usr/bin/
  mkdir -p ${INSTALL}/usr/lib/systemd/system
  install -m 0644 ${PKG_DIR}/sources/butterflyos-menu-hotkey.service ${INSTALL}/usr/lib/systemd/system/
  cp ${PKG_DIR}/sources/butterflyos-touch-mode ${PKG_DIR}/sources/butterflyos-run-game ${INSTALL}/usr/bin/
  mkdir -p ${INSTALL}/usr/share/themes/${PKG_NAME}
  cp ${PKG_DIR}/files/theme.xml ${INSTALL}/usr/share/themes/${PKG_NAME}/
  cp -R ${PKG_DIR}/files/assets ${INSTALL}/usr/share/themes/${PKG_NAME}/
  # Preserve the default and expose a second audited theme through the normal
  # selector. Identical art is shared by squashfs duplicate-file detection.
  mkdir -p "${INSTALL}/usr/share/themes/ButterflyOS White"
  cp -a ${INSTALL}/usr/share/themes/${PKG_NAME}/. \
    "${INSTALL}/usr/share/themes/ButterflyOS White/"
  cp -a ${PKG_DIR}/white-files/. \
    "${INSTALL}/usr/share/themes/ButterflyOS White/"
}
