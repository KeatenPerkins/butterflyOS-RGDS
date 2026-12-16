#!/usr/bin/env python3
"""Build the pinned RG DS Plus hardware baseline in its own container."""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path
import subprocess
import sys
from stage_theme import stage
from check_optional_tools import check as check_optional_tools, check_ds_backend

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source/rocknix"
BASE = "4fc79d7c6fec6629f1d49a844aaba63f57a7c797"
IMAGE = "5d0f5f3cb6026c55919e2906e0dedde4410d8b30ac041ee0e12e5a2a2a571ca6"



def validate_patch_stack(patches):
    paths = set()
    for patch in patches:
        for line in patch.read_text().splitlines():
            if line.startswith(('+++ b/', '--- a/')):
                relative = Path(line[6:].split('\t')[0])
                if relative.is_absolute() or '..' in relative.parts:
                    raise SystemExit('Invalid patch path')
                paths.add(relative)
    with tempfile.TemporaryDirectory(prefix='rgds-patch-check-') as directory:
        directory = Path(directory)
        for relative in paths:
            source = SOURCE / relative
            if source.is_file():
                target = directory / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
        for patch in reversed(patches):
            subprocess.run(['patch', '--batch', '-R', '-p1', '-d', str(directory),
                            '-i', str(patch)], check=True, stdout=subprocess.DEVNULL)
        for relative in paths:
            original = subprocess.run(['git', 'show', 'HEAD:' + str(relative)],
                                      cwd=SOURCE, capture_output=True)
            target = directory / relative
            if original.returncode == 0:
                if not target.is_file() or target.read_bytes() != original.stdout:
                    raise SystemExit('Unrecorded source edits: ' + str(relative))
            elif target.exists():
                raise SystemExit('Unrecorded source file: ' + str(relative))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pokedaisy-test-runtime', type=Path,
                        help='Bundle a local PokéDaisy preview in this test image')
    args = parser.parse_args()
    preview = args.pokedaisy_test_runtime
    required = ('pokedaisy-linux', 'pokedaisy-ev-editor', 'pokedaisy_gbc_libretro.so',
                'pokedaisy_gba_libretro.so', 'pokedaisy_ds_libretro.so')
    if preview and not all((preview / name).is_file() for name in required):
        parser.error('The preview runtime is missing a required executable or core')
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=SOURCE, text=True).strip()
    if commit != BASE:
        raise SystemExit("Unexpected ROCKNIX source revision")
    subprocess.run(["git", "diff", "--check"], cwd=SOURCE, check=True)
    patches = sorted((ROOT / "patches").glob("*.patch"))
    validate_patch_stack(patches)
    stage()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output = ROOT.parent / "builds" / stamp
    output.mkdir(parents=True)
    env = {key: os.environ[key] for key in ("HOME", "USER", "PATH", "XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS") if key in os.environ}
    env.update(PROJECT="ROCKNIX", DEVICE="RK3566", DEVICE_ROOT="RK3566", ARCH="aarch64",
               ENABLE_32BIT="false", CONCURRENCY_MAKE_LEVEL="16", CONCURRENCY_LOAD="24",
               CUSTOM_IMAGE_NAME="ButterflyOS-RGDS-Plus-bringup-" + stamp,
               DOCKER_EXTRA_OPTS=f"--name bos-rgds-build --memory=14g --memory-swap=22g -v {ROOT / '.git'}:{ROOT / '.git'}:ro")
    command = ["make", "docker-RK3566", "DOCKER_IMAGE=" + IMAGE]
    state = {"status": "running", "source_commit": commit, "container_image": IMAGE,
             "patches": {patch.name: hashlib.sha256(patch.read_bytes()).hexdigest() for patch in patches},
             "overlay": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                         for path in sorted((ROOT / "overlay").rglob("*")) if path.is_file()},
             "started_utc": stamp, "command": command, "workers": 16,
             "memory_limit_gib": 14, "memory_and_swap_limit_gib": 22,
             "log": str(output / "build.log")}
    staged_preview = SOURCE / "projects/ROCKNIX/packages/misc/butterflyos-apps/test-pokedaisy-runtime"
    if staged_preview.exists():
        raise SystemExit("A PokéDaisy test runtime is already staged")
    if preview:
        shutil.copytree(preview, staged_preview)
        state["pokedaisy_test_runtime"] = {
            name: hashlib.sha256((staged_preview / name).read_bytes()).hexdigest()
            for name in required
        }
    state_path = output / "status.json"
    state_path.write_text(json.dumps(state, indent=2) + "\n")
    print(output, flush=True)
    try:
        with (output / "build.log").open("w") as log:
            result = subprocess.run(command, cwd=SOURCE, env=env, stdout=log, stderr=subprocess.STDOUT)
        if result.returncode == 0:
            check_optional_tools(SOURCE / "build.ROCKNIX-RK3566.aarch64/image/system")
            state["optional_tools_check"] = "passed"
            check_ds_backend(SOURCE / "build.ROCKNIX-RK3566.aarch64/image/system")
            state["ds_backend_check"] = "passed"
        state.update(status="built" if result.returncode == 0 else "failed", exit_code=result.returncode)
    except BaseException as error:
        state.update(status="interrupted", error=str(error))
        raise
    finally:
        if preview:
            shutil.rmtree(staged_preview)
        state["finished_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        state_path.write_text(json.dumps(state, indent=2) + "\n")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
