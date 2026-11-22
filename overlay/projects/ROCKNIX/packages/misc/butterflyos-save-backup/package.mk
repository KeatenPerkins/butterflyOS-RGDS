# SPDX-License-Identifier: GPL-2.0-or-later
PKG_NAME="butterflyos-save-backup"
PKG_VERSION="1.0-rgds1"
PKG_LICENSE="GPL-2.0-or-later"
PKG_SITE="https://github.com/KeatenPerkins/butterflyOS-RGDS"
PKG_URL=""
PKG_DEPENDS_TARGET="toolchain Python3 util-linux"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Opt-in versioned ordinary-save backups between physical SD cards"

makeinstall_target() {
  install -Dm755 ${PKG_DIR}/sources/butterflyos-save-backup.py ${INSTALL}/usr/bin/butterflyos-save-backup.py
  mkdir -p ${INSTALL}/usr/lib/systemd/system
  install -m 0644 ${PKG_DIR}/system.d/* ${INSTALL}/usr/lib/systemd/system/
}

post_install() {
  enable_service butterflyos-save-backup.timer
}
