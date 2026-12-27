# SPDX-License-Identifier: GPL-2.0-or-later
PKG_NAME="butterflyos-apps"
PKG_VERSION="0.1.1"
PKG_LICENSE="GPL-2.0-or-later"
PKG_URL=""
PKG_DEPENDS_TARGET="toolchain Python3 openssl SDL2 SDL2_ttf dejavu"
PKG_NEED_UNPACK="${PROJECT_DIR}/${PROJECT}/packages/misc/butterflyos-pokemon/sources/images"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Signed optional Tools catalog and atomic app updates"
makeinstall_target() {
  install -Dm755 ${PKG_DIR}/sources/btools.py ${INSTALL}/usr/bin/btools
  mkdir -p ${INSTALL}/usr/share/butterflyos/apps ${INSTALL}/usr/config/modules
  install -m 0644 ${PKG_DIR}/config/* ${INSTALL}/usr/share/butterflyos/apps/
  local artwork="${PKG_DIR}/../butterflyos-pokemon/sources/images"
  local icons="${INSTALL}/usr/share/butterflyos/apps/icons"
  install -Dm644 "${artwork}/butterfly-link.png" "${icons}/blink.png"
  install -Dm644 "${artwork}/bdex.png" "${icons}/bdex.png"
  install -Dm644 "${artwork}/bslap.png" "${icons}/bslap.png"
  install -Dm644 "${PKG_DIR}/artwork/pokedaisy.png" "${icons}/pokedaisy.png"
  install -Dm644 "${PKG_DIR}/artwork/drawing.png" "${icons}/drawing.png"
  install -Dm644 "${PKG_DIR}/artwork/bwitch.png" "${icons}/bwitch.png"
  install -Dm644 "${PKG_DIR}/artwork/youtube.png" "${icons}/youtube.png"
  local systems="${PKG_DIR}/../../ui/themes/es-theme-butterflyos/files/assets/systems"
  install -Dm644 "${systems}/nds.png" "${icons}/bananads.png"
  install -Dm644 "${systems}/3ds.png" "${icons}/peel.png"
  if [ -d "${PKG_DIR}/test-pokedaisy-runtime" ]; then
    local preview="${INSTALL}/usr/lib/butterflyos/pokedaisy-test"
    mkdir -p "${preview}"
    cp -a "${PKG_DIR}/test-pokedaisy-runtime/." "${preview}/"
    install -Dm755 "${PKG_DIR}/sources/pokedaisy-test.sh" "${INSTALL}/usr/config/modules/PokeDaisy Test Build.sh"
  fi
  mkdir -p ${INSTALL}/usr/lib/systemd/system
  install -m 0644 ${PKG_DIR}/system.d/* ${INSTALL}/usr/lib/systemd/system/
}
post_install() {
  enable_service butterflyos-bdex-web.service
}
