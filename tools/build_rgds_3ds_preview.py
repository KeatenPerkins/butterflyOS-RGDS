#!/usr/bin/env python3
"""Build a local RG DS Plus dev image with the matched Peel standalone runtime."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from build_peel_frontend import SOURCE_NAME, build_frontend
from build_rgds import SOURCE, main as build_image

PACKAGE_SOURCES = (
    SOURCE / "projects/ROCKNIX/packages/emulators/libretro/butterflyos-3ds-lr/sources"
)
RELEASE_SHA256 = "a638133cda9757c07afe4e405bb7ca020fe539ccc992ea2e8f284b2cb3636d8e"
ARCHIVE_RUNTIME = "store/apps/peel3ds/runtime"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Peel 3DS v0.2.3 AArch64 release ZIP")
    args = parser.parse_args()
    archive = args.archive.resolve()
    with archive.open("rb") as contents:
        if hashlib.sha256(contents.read()).hexdigest() != RELEASE_SHA256:
            parser.error("The ZIP does not match the tested AArch64 release")

    staged = PACKAGE_SOURCES / "runtime"
    if staged.exists() or (PACKAGE_SOURCES / "azahar_libretro.so").exists():
        parser.error("A 3DS runtime is already staged")
    PACKAGE_SOURCES.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="butterfly3ds-") as temporary:
        files = ("azahar_libretro.so", "core-options.cfg", "mesa/*", "licenses/*")
        subprocess.run(
            ["unzip", "-q", str(archive), *(f"{ARCHIVE_RUNTIME}/{name}" for name in files),
             "-d", temporary], check=True)
        runtime = Path(temporary) / ARCHIVE_RUNTIME
        toolchain = SOURCE / "build.ROCKNIX-RK3566.aarch64/toolchain"
        build_frontend(archive.with_name(SOURCE_NAME), toolchain, runtime / "peel")
        try:
            shutil.copytree(runtime, staged, symlinks=True)
            for name in ("peel", "azahar_libretro.so"):
                (staged / name).chmod(0o755)
            sys.argv = sys.argv[:1]
            result = build_image()
            if result == 0:
                system = SOURCE / "build.ROCKNIX-RK3566.aarch64/image/system"
                if b"ButterflyOS Edition" not in (system / "usr/lib/butterfly3ds/peel").read_bytes():
                    raise SystemExit("Stale Peel frontend in image")
                for name in ("usr/bin/butterfly3ds-start", "usr/lib/butterfly3ds/peel",
                             "usr/lib/butterfly3ds/mesa/gbm/dri_gbm.so",
                             "usr/share/licenses/butterfly3ds/THIRD-PARTY-NOTICES.txt"):
                    if not (system / name).is_file():
                        raise SystemExit(f"Missing Butterfly3DS image payload: {name}")
            return result
        finally:
            if staged.is_dir():
                shutil.rmtree(staged)


if __name__ == "__main__":
    sys.exit(main())
