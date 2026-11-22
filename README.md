# ButterflyOS for Anbernic RG DS Plus

Private development repository for a dedicated RG DS Plus port of ButterflyOS.

Status: a local ROCKNIX-based image boots and has passed initial hardware/gameplay testing. The dual-screen ButterflyOS frontend is under live development. Menu touch and a replacement DS presentation backend are still being qualified. No public ButterflyOS image is released for this device yet.

The Miyoo Flip project remains independent at https://github.com/KeatenPerkins/butterflyOS. This repository uses its own `main` branch, device configuration, build artifacts and eventual release/update channel. Never install a Flip image on the RG DS Plus.

## Initial approach

1. Preserve stock recovery information. The manufacturer provides a stock image; local full-card reads were inconsistent and are not qualified recovery backups.
2. Audit current upstream ROCKNIX RG DS Plus support and device-specific fixes.
3. Establish a working upstream baseline on a separate development card.
4. Add ButterflyOS UI and tools in small, reviewable changes.
5. Validate both displays, touch, controls, audio, wireless, charging, storage and suspend.
6. Test Blink and Bslap interoperability with a Flip using qualified matching software.

See [the development plan](docs/DEVELOPMENT_PLAN.md). Local device backups, user saves, firmware images and captures stay outside Git.

See [the hardware audit](docs/HARDWARE_BASE_AUDIT.md) and [first-build instructions](docs/FIRST_BUILD.md) for the pinned source, local changes and initial test scope.

See [the platform polish plan](docs/PLATFORM_POLISH_PLAN.md) for hotkeys, branding, Stable/Testing updates and media playback qualification.


The latest local UI work includes a dual-screen menu, labeled console grid,
bordered control hints, Save State Manager and a tested live touchscreen handoff.
The next test image enables this UI by default, including first-boot theme links.
See [local image validation](docs/LOCAL_TEST_BUILD.md) and the
[platform plan](docs/PLATFORM_POLISH_PLAN.md). This remains a development port.

The [downloadable Btools design and local testing status](docs/POKEMON_APP_PACKAGING.md)
cover independent app updates and future-device compatibility.

Optional application downloads and their source are published separately in
[ButterflyOS-Tools](https://github.com/KeatenPerkins/ButterflyOS-Tools).
This does not publish an RG DS OS image.
