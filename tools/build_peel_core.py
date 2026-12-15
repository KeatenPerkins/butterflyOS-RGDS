#!/usr/bin/env python3
"""Cross-build the Peel r29 emulator core using the RG DS Plus toolchain."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess


SOURCE_SHA256 = "5c18d44e94cd27728feff8556df18e928215ef5e5c77b4b9385e972fa5435da7"
TARGET = "aarch64-rocknix-linux-gnu"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("toolchain", type=Path)
    parser.add_argument("--jobs", type=int, default=8)
    args = parser.parse_args()

    archive = args.archive.resolve()
    output = args.output.resolve()
    toolchain = args.toolchain.resolve()
    digest = hashlib.sha256()
    with archive.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != SOURCE_SHA256:
        parser.error("Expected the published Peel 3DS v0.2.0 source archive")

    output.mkdir()
    source = output / "source"
    source.mkdir()
    subprocess.run(["tar", "-xmf", str(archive), "-C", str(source)], check=True)
    prepared = output / "prepared"
    subprocess.run(
        ["bash", str(source / "standalone/state/build-core.sh"), str(source), str(prepared)],
        env={**os.environ, "PEEL_CHECK_ONLY": "1"}, check=True,
    )

    config = json.loads((source / "r22/rt11-build-command.json").read_text())
    tools = toolchain / "bin"
    sysroot = toolchain / TARGET / "sysroot"
    cross_file = output / "rocknix-aarch64.cmake"
    cross_file.write_text(
        "set(CMAKE_SYSTEM_NAME Linux)\n"
        "set(CMAKE_SYSTEM_PROCESSOR aarch64)\n"
        f'set(CMAKE_C_COMPILER "{tools / (TARGET + "-gcc")}")\n'
        f'set(CMAKE_CXX_COMPILER "{tools / (TARGET + "-g++")}")\n'
        f'set(CMAKE_SYSROOT "{sysroot}")\n'
        "set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)\n"
        "set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)\n"
        "set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)\n"
        "set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)\n"
    )
    options = dict(config["cache"], CMAKE_TOOLCHAIN_FILE=str(cross_file),
                   CMAKE_MAKE_PROGRAM=str(tools / "ninja"), ENABLE_BUILTIN_KEYBLOB="OFF")
    build = output / "build"
    cmake = str(tools / "cmake")
    subprocess.run([cmake, "-S", str(prepared / "core-src"), "-B", str(build), "-G", "Ninja",
                    *[f"-D{key}={value}" for key, value in options.items()]], check=True)
    subprocess.run([cmake, "--build", str(build), "--target", config["target"],
                    "--parallel", str(args.jobs)], check=True)
    runtime = output / "runtime"
    runtime.mkdir()
    core = runtime / "azahar_libretro.so"
    subprocess.run([str(tools / f"{TARGET}-strip"), "-s", "-o", str(core),
                    str(build / "bin/Release/azahar_libretro.so")], check=True)
    symbols = subprocess.check_output([str(tools / f"{TARGET}-readelf"), "--dyn-syms", "-W",
                                       str(core)], text=True)
    for symbol in ("retro_run", "retro_load_game", "peel_state_v1"):
        if not any(line.split()[-1:] == [symbol] for line in symbols.splitlines()):
            raise SystemExit(f"Core is missing {symbol}")
    print(core)


if __name__ == "__main__":
    main()
