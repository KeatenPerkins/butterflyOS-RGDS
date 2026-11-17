#!/usr/bin/env python3
"""Run on the development handheld to restore its pre-prototype frontend."""
from pathlib import Path
import shutil
import subprocess

BASE = Path("/storage/.config/emulationstation")
BACKUP = Path("/storage/.cache/butterflyos-dual-ui-before-20261116")
UNIT = Path("/run/systemd/system/essway.service.d/90-butterflyos-ui.conf")


def main():
    for name in ("es_settings.cfg", "es_systems.cfg", "config"):
        if not (BACKUP / name).is_file():
            raise SystemExit("Incomplete rollback backup: " + name)
    if subprocess.run(["pidof", "drastic", "retroarch"], stdout=subprocess.DEVNULL).returncode == 0:
        raise SystemExit("Exit the game before restoring the frontend")
    subprocess.run(["systemctl", "stop", "essway"], check=True)
    try:
        shutil.copy2(BACKUP / "es_settings.cfg", BASE / "es_settings.cfg")
        systems = BASE / "es_systems.cfg"
        systems.unlink(missing_ok=True)
        link = BACKUP / "es_systems.symlink"
        if link.exists():
            systems.symlink_to(link.read_text())
        else:
            shutil.copy2(BACKUP / "es_systems.cfg", systems)
        shutil.copy2(BACKUP / "config", "/storage/.config/sway/config")
        UNIT.unlink(missing_ok=True)
        subprocess.run(["systemctl", "daemon-reload"], check=True)
        subprocess.run(["bash", "-lc", ". /etc/profile; swaymsg reload"], check=True)
    finally:
        subprocess.run(["systemctl", "start", "essway"], check=True)


if __name__ == "__main__":
    main()
