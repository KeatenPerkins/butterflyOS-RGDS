#!/usr/bin/env python3
"""Configure the existing ES grouping mechanism for the RG DS home screen."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET


def configure(systems_path, settings_path=None):
    tree = ET.parse(systems_path)
    root = tree.getroot()
    for system in root.findall("system"):
        command = system.find("command")
        if command is not None and command.text:
            command.text = command.text.replace("/usr/bin/runemu.sh", "/usr/bin/butterflyos-run-game")
        if system.findtext("hardware") != "System" and system.find("group") is None:
            ET.SubElement(system, "group").text = "games"
        if system.findtext("name") == "nds":
            emulators = system.find("emulators")
            if emulators is not None and emulators.find("emulator[@name='superdrastic']") is None:
                emulator = ET.SubElement(emulators, "emulator", name="superdrastic")
                ET.SubElement(ET.SubElement(emulator, "cores"), "core").text = "superdrastic-sa"
            if emulators is not None:
                for emulator in emulators.findall("emulator"):
                    for core in emulator.findall("cores/core"):
                        selected = emulator.get("name") == "superdrastic" and core.text == "superdrastic-sa"
                        core.set("default", "true" if selected else "false")
        if system.findtext("name") == "mplayer":
            system.find("fullname").text = "Media"
            system.find("path").text = "/storage/media"
            system.find("theme").text = "media"
    for name, title in (("games", "Games"), ("settings", "Settings")):
        if any(system.findtext("name") == name for system in root.findall("system")):
            continue
        system = ET.SubElement(root, "system")
        values = dict(name=name, fullname=title, manufacturer="ButterflyOS", release="2026",
                      hardware="System", path="/storage/.config/butterflyos-" + name,
                      extension=".butterfly", command="/bin/false", platform="ignore", theme=name)
        for key, value in values.items():
            ET.SubElement(system, key).text = value
    tree.write(systems_path, encoding="UTF-8", xml_declaration=True)
    if settings_path is None:
        return
    tree = ET.parse(settings_path)
    root = tree.getroot()
    values = {"ButterflyDualScreen": ("bool", "true"), "HideUniqueGroups": ("bool", "false"),
              "ThemeSet": ("string", "es-theme-butterflyos"),
              "GamelistViewStyle": ("string", "grid"),
              "FullScreenMenu": ("string", "true"),
              "TransitionStyle": ("string", "instant")}
    for key, (kind, value) in values.items():
        for node in list(root):
            if node.get("name") == key:
                root.remove(node)
        ET.SubElement(root, kind, name=key, value=value)
    tree.write(settings_path, encoding="UTF-8", xml_declaration=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("systems", type=Path)
    parser.add_argument("settings", type=Path, nargs="?")
    args = parser.parse_args()
    configure(args.systems, args.settings)
