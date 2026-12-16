#!/usr/bin/env python3
"""Build a local RG DS Plus dev image with EasyCast and EasyPSP."""
import argparse
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile

import build_rgds
import build_rgds_3ds_preview

PACKAGE = Path("projects/ROCKNIX/packages/emulators/standalone/butterflyos-easy-drivers")
RELEASES = (
    ("easycast", "0.3.2",
     "e0b241b37166b418a1d3a71752a19594f2cc517c23f0ceccf6138366bfd00150",
     ("flycast", "lib/libSDL2-2.0.so.0", "defaults/")),
    ("easypsp", "0.0.4",
     "bf3a25f5421b672b775c87648a8e0c5d75b97d501667b6b876f5350d4ead7745",
     ("PPSSPPSDL", "lib/libSDL3.so.0", "lib/libSDL3_ttf.so.0",
      "factory-controls-rg-ds.ini", "assets/")),
)


def stage_release(directory, target, release):
    name, version, expected, include = release
    archive = directory / f"{name}-{version}-bananaos-aarch64.tar.gz"
    if hashlib.sha256(archive.read_bytes()).hexdigest() != expected:
        raise SystemExit(f"{archive} does not match the pinned upstream release")
    prefix = f"runtime/{version}/"
    with tarfile.open(archive) as package:
        for member in package:
            if not member.name.startswith(prefix) or not member.isfile():
                continue
            relative = Path(member.name[len(prefix):])
            if relative.is_absolute() or ".." in relative.parts:
                raise SystemExit(f"Invalid path in {archive}")
            path = relative.as_posix()
            if not any(path == item or (item.endswith("/") and path.startswith(item))
                       for item in (*include, "licenses/")):
                continue
            if relative.name == "Mali-EULA.txt":
                continue
            destination = target / name / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            with package.extractfile(member) as contents, destination.open("wb") as output:
                shutil.copyfileobj(contents, output)
            destination.chmod(0o755 if path == include[0] else 0o644)
    for filename in (item for item in include if not item.endswith("/")):
        if not (target / name / filename).is_file():
            raise SystemExit(f"Missing {name} release file {filename}")
    (target / name / "licenses/SOURCE.txt").write_text(
        f"Emulator source and corresponding library sources\n"
        f"https://github.com/artmanul7/{name}/releases/tag/v{version}\n"
        f"https://github.com/artmanul7/{name}/tree/v{version}\n"
    )


def verify_image_payload(runtime):
    build = build_rgds.SOURCE / "build.ROCKNIX-RK3566.aarch64"
    system = build / "image/system/usr/lib/butterflyos-easy"
    strip = build / "toolchain/bin/aarch64-rocknix-linux-gnu-strip"
    with tempfile.TemporaryDirectory(prefix="butterflyos-easy-verify-") as folder:
        normalized = Path(folder) / "executable"
        for filename in ("easycast/flycast", "easypsp/PPSSPPSDL"):
            original = runtime / filename
            packaged = (system / filename).read_bytes()
            if packaged == original.read_bytes():
                continue
            subprocess.run([str(strip), "-o", str(normalized), str(original)], check=True)
            if packaged != normalized.read_bytes():
                raise SystemExit(f"Mismatch in image payload {filename}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", type=Path, help="Directory containing both pinned release archives")
    parser.add_argument("--peel", type=Path, help="Also bundle the pinned Butterfly3DS release")
    args = parser.parse_args()
    staged = build_rgds.SOURCE / PACKAGE / "sources/runtime"
    if staged.exists():
        parser.error("An EasyCast/EasyPSP runtime is already staged")
    with tempfile.TemporaryDirectory(prefix="butterflyos-easy-") as folder:
        runtime = Path(folder)
        for release in RELEASES:
            stage_release(args.archives, runtime, release)
        try:
            shutil.copytree(runtime, staged)
            sys.argv = sys.argv[:1]
            if args.peel:
                sys.argv.append(str(args.peel))
                result = build_rgds_3ds_preview.main()
            else:
                result = build_rgds.main()
            if result == 0:
                verify_image_payload(staged)
            return result
        finally:
            if staged.is_dir():
                shutil.rmtree(staged)


if __name__ == "__main__":
    sys.exit(main())
