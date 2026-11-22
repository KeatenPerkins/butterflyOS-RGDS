# RG DS Plus development plan

## Current priorities

See [the user-prioritized parity checklist](FLIP_PARITY_CHECKLIST.md#user-priorities--2026-11-19).
High priority: automatic save backups, Blink, Bdex, Bslap, updater, Media Player
and Settings cleanup. Guides/branding, controllers/emulators, sleep verification,
Wi-Fi/Bluetooth testing and advanced diagnostics are low priority. Hardware
changes are issue-driven; working RG DS behavior should be preserved.


## Verified stock baseline — 2026-11-14

The received device is reachable by SSH. Read-only inspection reports:

- ARM64 Linux 6.1.141, vendor build dated 2026-09-15.
- Buildroot 2024.02; Rockchip RK3568 build configuration.
- A roughly 16 GB card with multiple boot/system/vendor/data partitions.

Published specifications describe 1 GB RAM and two 1024×768 displays, with lower-screen touch. Confirm the actual display topology, touchscreen model, wireless chip, PMIC, charging controls and lid events on this unit before choosing patches.

## Research sources

- https://github.com/ROCKNIX/distribution
- https://github.com/JorreFog/BananaLinux
- https://github.com/JorreFog/ROCKNIXDS
- https://anbernic.com/pages/system-update

ROCKNIX is the intended starting point. BananaLinux can inform hardware and dual-screen decisions; inspect code and licensing before reuse. The existence of a device target does not establish full hardware reliability.

## First hardware milestone

- Export a complete stock-card backup locally and record checksums.
- Establish stock restoration instructions and identify the boot chain.
- Inventory live device tree, DRM connectors/modes, input devices and audio paths.
- Confirm stock suspend, lid wake, charging during suspend and SD-card recovery.
- Build/flash only a device-specific development image to a separate card.

## Product milestones

1. Reliable boot and one usable UI screen.
2. Both screens and calibrated touch in qualified DS emulators.
3. ButterflyOS library, artwork, controls and device-specific settings.
4. Blink/Bdex/Bslap porting and cross-device checks with Miyoo Flip.
5. Sleep, charging, controller reconnect, clean shutdown and storage stress testing.
6. Device-specific updater identity, documentation, recovery and release qualification.

Keep cross-device shared improvements explicit; do not merge Flip hardware scripts or preloader procedures blindly. Emulator distribution and runtime licenses must be checked individually.

Pokémon app extraction is staged as dedicated packages; see POKEMON_TOOLS.md.
The first RG DS Bslap runtime is AArch64 and keeps normal RetroArch separate.
Flip interoperability remains gated pending coordinated compatibility metadata
and real link tests. The optional Tools download/update tab follows qualification.
