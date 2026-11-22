# SPDX-License-Identifier: GPL-2.0-only
PKG_NAME="superdrastic-sa"
PKG_VERSION="87e45514695da0839aaa8d77d73a0aa73f1a2428"
PKG_SHA256="ce83a9b2f6b563055e9dc969d027abbc2bed8cb8d7324b61374b4b5f2448d3ac"
PKG_LICENSE="MIT"
PKG_SITE="https://github.com/JorreFog/SuperDrastic"
PKG_URL="${PKG_SITE}/archive/${PKG_VERSION}.tar.gz"
PKG_DEPENDS_TARGET="toolchain libdrm SDL2 drastic-sa Python3:host"
PKG_LONGDESC="Optional dual-screen menu and display backend for Linux DraStic"
PKG_TOOLCHAIN="manual"

make_target() {
  cp ${PKG_DIR}/sources/butterfly-controls.c src/
  local flags="${CFLAGS}"
  flags="${flags//-D_LARGEFILE_SOURCE/}"
  flags="${flags//-D_LARGEFILE64_SOURCE/}"
  flags="${flags//-D_FILE_OFFSET_BITS=64/}"
  local rc="src/third_party/rcheevos"
  ${TOOLCHAIN}/bin/python3 src/rast/kerngen.py src/rast/rast_kern.S
  ${CC} ${flags} -DNDEBUG -O2 -shared -fPIC -Wall -Wno-unused-function \
    -DDSFLIP_VERSION=\"$(cat VERSION)\" -DRC_DISABLE_LUA -DRC_CLIENT_SUPPORTS_HASH \
    -I${SYSROOT_PREFIX}/usr/include/libdrm -I${rc}/include -I${rc}/src -Isrc/third_party/stb \
    -o libsuperdrastic.so \
    src/butterfly-controls.c src/dsflip.c src/shader.c src/audio.c src/ra.c src/ui.c src/volume.c \
    src/cpugov.c src/resume.c src/menu.c src/lang.c src/lid.c \
    ${rc}/src/rc_client.c ${rc}/src/rc_compat.c ${rc}/src/rc_util.c ${rc}/src/rc_version.c \
    ${rc}/src/rcheevos/*.c ${rc}/src/rapi/*.c ${rc}/src/rhash/*.c \
    src/rast/rast.c src/rast/b0.c src/rast/fused.c src/rast/fused_neon.c \
    src/rast/fused_asm.c src/rast/defer.c src/rast/hr.c src/rast/comp.c \
    src/rast/rast_kern.S src/rast/spec/*.c ${LDFLAGS} -ldrm -lpthread -lm
}

makeinstall_target() {
  mkdir -p ${INSTALL}/usr/lib/superdrastic/shaders ${INSTALL}/usr/bin
  cp libsuperdrastic.so runner/superdrastic-run VERSION LICENSE THIRD_PARTY.md ${INSTALL}/usr/lib/superdrastic/
  cp shaders/*.frag ${INSTALL}/usr/lib/superdrastic/shaders/
  cp ${PKG_DIR}/scripts/start_superdrastic.sh ${INSTALL}/usr/bin/
  chmod 0755 ${INSTALL}/usr/lib/superdrastic/superdrastic-run ${INSTALL}/usr/bin/start_superdrastic.sh
}
