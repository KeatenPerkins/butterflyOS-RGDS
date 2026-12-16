#!/usr/bin/env python3
"""Build only the ButterflyOS pause frontend for the pinned Peel 3DS runtime."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image

TOOLS = Path(__file__).resolve().parent
SOURCE_NAME = "Peel-3DS-v0.2.3-source.tar.gz"
SOURCE_SHA256 = "b2c15e6157677d34a3ef378cc870894f0f3942cf4db107e866640cbe9f81cc40"
TARGET = "aarch64-rocknix-linux-gnu"
EMBLEM = TOOLS.parent / "overlay/projects/ROCKNIX/packages/ui/themes/es-theme-butterflyos/files/assets/menu/butterflyos-emblem.png"


def prepare(archive, root):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Expected the unmodified {SOURCE_NAME}")
    subprocess.run([
        "tar", "-xmf", str(archive.resolve()), "./front", "./standalone", "./zest",
        "./core/externals/libretro-common/libretro-common/include/libretro.h",
        "./core/src/core/frontend/applets/swkbd.h", "./core/src/common",
        "./core/externals/fmt/include", "./core/externals/xxHash/xxhash.h",
    ], cwd=root, check=True)
    for folder, patch in [(root / "front", root / "standalone/play-card/front.patch"),
                          (root, TOOLS / "peel/butterflyos.patch")]:
        subprocess.run(["patch", "--batch", "--fuzz=0", "-p1", "-i", str(patch)],
                       cwd=folder, check=True)
    shutil.copy2(TOOLS / "peel/butterfly-menu.h", root / "front")
    generate_headers(root)


def generate_headers(root):
    shaders = root / "build/zest"
    shaders.mkdir(parents=True, exist_ok=True)
    for shader in (root / "zest/light").glob("*.comp"):
        (shaders / (shader.stem + ".inc")).write_text(json.dumps(shader.read_text()) + "\n")
    # Use the existing ES emblem at its native panel display size.
    with Image.open(EMBLEM) as icon:
        pixels = icon.convert("RGBA").resize((96, 96), Image.LANCZOS).tobytes()
    (root / "build/emblem.inc").write_text(
        "\n".join(",".join(map(str, pixels[i:i+48])) + "," for i in range(0, len(pixels), 48)))


def compile_frontend(root, toolchain):
    prefix = toolchain.resolve() / "bin" / TARGET
    sysroot = toolchain.resolve() / TARGET / "sysroot"
    include = sysroot / "usr/include"
    common = [f"--sysroot={sysroot}", "-mcpu=cortex-a55"]
    def compiler(name):
        # Bypass the container's ccache wrappers when building on the host.
        return next(prefix.parent.glob(f"{TARGET}-{name}-[0-9]*"), f"{prefix}-{name}")
    for name, standard, extra in [
        ("card", "c++17", []), ("keyboard", "c++20", ["-Icore/src", "-Icore/externals/fmt/include"])
    ]:
        subprocess.run([compiler("g++"), *common, f"-std={standard}", "-Os", *extra,
                        "-c", f"standalone/play-card/{name}.cpp", "-o", f"build/{name}.o"],
                       cwd=root, check=True)
    subprocess.run([
        compiler("gcc"), *common, "-O2", "-o", "build/peel", "front/peel.c",
        "zest/light/framegen.c", "build/card.o", "build/keyboard.o", "-Istandalone/play-card",
        "-Izest", "-Icore/externals/xxHash", "-Ibuild/zest", "-Ibuild", "-Icore/externals/libretro-common/libretro-common/include",
        "-isystem", include / "libdrm", "-isystem", include / "freetype2",
        "-Wl,--allow-shlib-undefined", "-l:libGLESv2.so.2", "-ldrm", "-lasound", "-ldl",
        "-lm", "-lpthread", "-lstdc++",
    ], cwd=root, check=True)
    subprocess.run([f"{prefix}-strip", "build/peel"], cwd=root, check=True)


def build_frontend(archive, toolchain, output):
    with tempfile.TemporaryDirectory(prefix="peel-menu-") as tmp:
        root = Path(tmp)
        prepare(archive, root)
        compile_frontend(root, toolchain)
        shutil.copy2(root / "build/peel", output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("archive", "toolchain", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    build_frontend(args.archive, args.toolchain, args.output)
