# SPDX-License-Identifier: GPL-2.0-or-later

PKG_NAME="malisx2"
PKG_VERSION="0.6.2"
PKG_SHA256="b5b2596660d5ca59cda975c1c66e5b935047c3946f3fa8433187a5d57c33778a"
PKG_LICENSE="MIT"
PKG_SITE="https://github.com/bmdhacks/malisx2"
PKG_URL="${PKG_SITE}/releases/download/v${PKG_VERSION}/malisx2-${PKG_VERSION}-aarch64.tar.gz"
PKG_ARCH="aarch64"
PKG_DEPENDS_TARGET="toolchain libdrm mesa vulkan-wsi-layer"
PKG_TOOLCHAIN="manual"
PKG_LONGDESC="Experimental Mali Vulkan driver for Azahar on RG DS Plus"

makeinstall_target() {
  local release="${PKG_BUILD}/${PKG_VERSION}"
  local driver_dir="/usr/lib/butterflyos/azahar-vulkan"

  install -Dm755 "${release}/libvulkan_malisx2.so" "${INSTALL}${driver_dir}/libvulkan_malisx2.so" || return 1
  sed "s|\"library_path\": \"[^\"]*\"|\"library_path\": \"${driver_dir}/libvulkan_malisx2.so\"|" \
    "${release}/malisx2_icd.aarch64.json" > "${INSTALL}${driver_dir}/malisx2_icd.json" || return 1
  install -Dm644 "${release}/MANIFEST.json" "${INSTALL}/usr/share/licenses/malisx2/MANIFEST.json" || return 1
  install -m644 "${PKG_DIR}/licenses/"* "${INSTALL}/usr/share/licenses/malisx2/"
}
