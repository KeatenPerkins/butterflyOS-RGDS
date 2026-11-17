#!/usr/bin/env python3
"""Build the pinned RG DS Plus hardware baseline in its own container."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from stage_theme import stage

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source/rocknix"
BASE = "4fc79d7c6fec6629f1d49a844aaba63f57a7c797"
IMAGE = "5d0f5f3cb6026c55919e2906e0dedde4410d8b30ac041ee0e12e5a2a2a571ca6"


def main():
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=SOURCE, text=True).strip()
    if commit != BASE:
        raise SystemExit("Unexpected ROCKNIX source revision")
    subprocess.run(["git", "diff", "--check"], cwd=SOURCE, check=True)
    patches = sorted((ROOT / "patches").glob("*.patch"))
    for patch in patches:
        subprocess.run(["git", "apply", "--reverse", "--check", str(patch)], cwd=SOURCE, check=True)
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
    state_path = output / "status.json"
    state_path.write_text(json.dumps(state, indent=2) + "\n")
    print(output, flush=True)
    try:
        with (output / "build.log").open("w") as log:
            result = subprocess.run(command, cwd=SOURCE, env=env, stdout=log, stderr=subprocess.STDOUT)
        state.update(status="built" if result.returncode == 0 else "failed", exit_code=result.returncode)
    except BaseException as error:
        state.update(status="interrupted", error=str(error))
        raise
    finally:
        state["finished_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        state_path.write_text(json.dumps(state, indent=2) + "\n")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
