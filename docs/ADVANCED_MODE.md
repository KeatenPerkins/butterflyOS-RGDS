# Advanced Mode

**Settings → System Settings → Advanced Mode** controls direct emulator-launcher
tiles in Tools on either RG DS model. It is off by default and persists across boots.
Save and leave System Settings to refresh Tools; a reboot or ROM rescan is not
required.

Normal mode hides the packaged `Start …` entries marked as emulators, including
RetroArch, Hatari, Flycast and PPSSPP. **PortMaster and ScummVM remain visible.**
The ScummVM scanner, M8C, file management, web transfer and other non-emulator
utilities are unchanged. Advanced Mode reveals the launchers again without
moving scripts or rewriting their hidden metadata. Playing games through the
normal Games section is unaffected.

This initial RG DS toggle is scoped to emulator launcher tiles. It does not port
all of the Flip's separate advanced-settings restrictions.

**Welcome & Setup** is also hidden from the Settings menu unless Advanced Mode
is enabled. This affects only the manual shortcut. The first-boot pending marker
and automatic `openWelcome(true)` startup call are unchanged and do not depend
on Advanced Mode. Changing the toggle refreshes the Settings menu as well as
Tools when System Settings closes.

## Game list layout

With Advanced Mode off, open **Settings → User Interface Settings → Game List
Layout**. Choose **List** for a text list inside consoles and Favorites, or
**Grid** for tiles. The Games system picker, Tools, and Media keep their
existing layouts. Grid is the default.
