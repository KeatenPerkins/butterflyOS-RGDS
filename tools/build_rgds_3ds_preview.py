#!/usr/bin/env python3
"""Build an RG DS Plus test image with the locally rebuilt 3DS prototype."""
import argparse
import hashlib
from pathlib import Path
import shutil
import sys

from build_rgds import SOURCE, main as build_image
from build_peel_core import SOURCE_SHA256

PACKAGE_SOURCES = (
    SOURCE / "projects/ROCKNIX/packages/emulators/libretro/butterflyos-3ds-lr/sources"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prototype", type=Path, help="Extracted ButterflyOS 3DS prototype package")
    args = parser.parse_args()
    core = args.prototype / "runtime/azahar_libretro.so"
    notices = args.prototype / "licenses"
    archive = args.prototype / "source/Peel-3DS-v0.2.0-source.tar.gz"
    if not all(path.is_file() for path in (core, archive)) or not notices.is_dir():
        parser.error("Expected a prototype package with its core, licenses, and source archive")
    if hashlib.sha256(archive.read_bytes()).hexdigest() != SOURCE_SHA256:
        parser.error("Prototype source archive does not match the pinned release")
    staged_core = PACKAGE_SOURCES / core.name
    staged_notices = PACKAGE_SOURCES / notices.name
    if staged_core.exists() or staged_notices.exists():
        parser.error("A 3DS prototype is already staged")
    PACKAGE_SOURCES.mkdir(parents=True, exist_ok=True)
    try:
        shutil.copy2(core, staged_core)
        shutil.copytree(notices, staged_notices)
        sys.argv = sys.argv[:1]
        return build_image()
    finally:
        staged_core.unlink(missing_ok=True)
        if staged_notices.is_dir():
            shutil.rmtree(staged_notices)


if __name__ == "__main__":
    sys.exit(main())
