#!/usr/bin/env python3
"""Build a narrow, device-specific update archive from completed image outputs.

SPDX-License-Identifier: GPL-2.0-only
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile


def extract_build_pair(build_tar, destination):
    match = re.fullmatch(r"ButterflyOS-RGDS-Plus-bringup-(20[0-9]{6}T[0-9]{6}Z)", build_tar.stem)
    if not match:
        raise ValueError("Expected a completed RG DS Plus build archive")
    with tarfile.open(build_tar, "r:") as archive:
        for name in ("SYSTEM", "KERNEL"):
            expected = build_tar.stem + "/target/" + name
            members = [member for member in archive.getmembers() if member.name == expected]
            if len(members) != 1 or not members[0].isfile() or members[0].size == 0:
                raise ValueError(f"Invalid {name} in build archive")
            with archive.extractfile(members[0]) as source, (destination / name).open("wb") as output:
                shutil.copyfileobj(source, output)
    return match[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--build-tar", type=Path, help="Completed Plus build archive")
    inputs.add_argument("--original-build", type=Path, help="Original RG DS build directory")
    parser.add_argument("--tag", required=True, help="GitHub release tag")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9._-]+", args.tag):
        parser.error("Invalid release tag")
    if args.original_build:
        folder = args.original_build
        stamp = (folder / "update-version").read_text().strip()
        if not re.fullmatch(r"20[0-9]{6}T[0-9]{6}Z", stamp):
            parser.error("Invalid RG DS build timestamp")
        return package(parser, args, folder / "preview.sq", folder / "KERNEL", stamp)
    with tempfile.TemporaryDirectory(prefix="rgds-ota-package-") as folder:
        destination = Path(folder)
        stamp = extract_build_pair(args.build_tar, destination)
        package(parser, args, destination / "SYSTEM", destination / "KERNEL", stamp)


def package(parser, args, system, kernel, stamp):
    def read_stamp(name):
        # Older squashfs-tools releases support extraction but not -cat.
        with tempfile.TemporaryDirectory(prefix="butterflyos-stamp-") as folder:
            destination = Path(folder) / "system"
            relative = "usr/share/butterflyos/" + name
            subprocess.run(["unsquashfs", "-no-progress", "-no-xattrs", "-d", str(destination),
                            str(system), relative], check=True, stdout=subprocess.DEVNULL)
            return (destination / relative).read_text().strip()
    device = read_stamp("update-device")
    version = read_stamp("update-version")
    if args.original_build:
        expected, prefix, metadata = "Anbernic_RG_DS", "ButterflyOS-RGDS-", "butterflyos-update-rgds.json"
        if read_stamp("update-kernel-sha256") != hashlib.sha256(kernel.read_bytes()).hexdigest():
            parser.error("Kernel does not match the original RG DS build")
    else:
        expected, prefix, metadata = "Anbernic_RG_DS_Plus", "ButterflyOS-RGDS-Plus-", "butterflyos-update.json"
    if device != expected or version != stamp:
        parser.error("SYSTEM must contain matching updater identity and build timestamp")
    identity = dict(schema=1, os="ButterflyOS", arch="aarch64", device=device, version=version)
    args.output.mkdir(parents=True, exist_ok=True)
    filename = prefix + version + ".tar"
    archive_path = args.output / filename
    if archive_path.exists() or (args.output / metadata).exists():
        parser.error("Output already exists; choose a fresh output directory")
    root = "ButterflyOS-" + version
    unpacked_size = 0
    with tarfile.open(archive_path, "w") as archive:
        def add_bytes(name, raw):
            nonlocal unpacked_size
            entry = tarfile.TarInfo(root + "/" + name)
            entry.size = len(raw)
            entry.mode = 0o644
            archive.addfile(entry, io.BytesIO(raw))
            unpacked_size += len(raw)
        add_bytes("butterflyos-update.json", (json.dumps(identity) + "\n").encode())
        for name, source in (("SYSTEM", system), ("KERNEL", kernel)):
            entry = archive.gettarinfo(str(source), root + "/target/" + name)
            if not entry.isfile() or entry.size == 0:
                parser.error("SYSTEM and KERNEL must be nonempty regular files")
            with source.open("rb") as stream:
                archive.addfile(entry, stream)
            unpacked_size += entry.size
            digest = hashlib.md5()
            with source.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            add_bytes("target/" + name + ".md5", (digest.hexdigest() + "  target/" + name + "\n").encode())
    digest = hashlib.sha256()
    with archive_path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    manifest = dict(identity, size=archive_path.stat().st_size, unpacked_size=unpacked_size,
                    sha256=digest.hexdigest(),
                    url="https://github.com/KeatenPerkins/butterflyOS-RGDS/releases/download/" + args.tag + "/" + filename)
    (args.output / metadata).write_text(json.dumps(manifest, indent=2) + "\n")
    (args.output / (filename + ".sha256")).write_text(digest.hexdigest() + "  " + filename + "\n")
    print("Upload the .tar, .sha256, and " + metadata + " to release " + args.tag)


if __name__ == "__main__":
    main()
