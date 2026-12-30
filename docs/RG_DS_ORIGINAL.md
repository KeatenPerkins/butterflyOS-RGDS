# Building ButterflyOS for the original Anbernic RG DS

For a normal installation, use the [model download table](../README.md#download-butterflyos). These developer notes cover the original dual-stick RK3568 handheld. Keep its output separate from the RG DS Plus and RG DDS. The updater reads the shared GitHub release feed. Building locally does not publish anything.

## Build

Use the verified Plus stable 20261227T020153Z flash image and its matching compiled ROCKNIX tree. Install `lzop`, GNU `cpio` and `rsvg-convert` first. The script checks the image digest and kernel, rebuilds the splash inside the embedded initramfs, compiles the original model DTB, relinks the compact onboarding wizard from the matching EmulationStation build, adapts a private copy of SYSTEM and verifies the result. Run as the build user with a fresh output directory and at least 16 GiB free.

```sh
bash tools/rgds-original/build.sh /path/to/ButterflyOS-RGDS-Plus-20261227T020153Z.img.gz /path/to/build.ROCKNIX-RK3566.aarch64 /path/to/new-lab
```

This reuses the tested boot area, kernel and userland. The pinned kernel has the original Goodix touch, ADC joystick and AW87391 amplifier drivers. The board override disables the eMMC controller in Linux and requests 500 mA charge current pending validation. This does not control early boot firmware or guarantee charger behavior. Keep Android intact. Manage Tools uses a signed catalog for this model. Keep the second-card formatter disabled on this single-slot device.

## Updating the original model

Lab 01 through 03 need one fresh flash. Back up saves and games before flashing. On Lab 04 or newer, use System Settings to select Stable (default) or Development and run Update ButterflyOS. Keep power connected. The installed timestamp must be older than the update.

Both models use the same GitHub repository. Use one branch for shared work. Publish regular releases for Stable and prereleases tagged `development-*` for Development. Each release can carry either or both sets of files.

| Model | Release metadata | Update file |
|---|---|---|
| RG DS | `butterflyos-update-rgds.json` | `ButterflyOS-RGDS-<stamp>.tar` |
| RG DS+ | `butterflyos-update.json` | `ButterflyOS-RGDS-Plus-<stamp>.tar` |

The original build produces a flash image and a matching `ota/` directory targeting `development-rgds-<stamp>`. Upload the tar, its SHA-256 text file and the matching metadata together. To target another tag, run the command below with a fresh output directory. Keep the existing Plus packaging command and manifest name for older Plus devices. For stable releases also supply each applicable flash image and its checksum.

```sh
python3 tools/butterflyos-update-package.py --original-build /path/to/new-lab --tag "$TAG" --output /path/to/new-feed
```

The original boot installer checks the SYSTEM identity, timestamp, architecture, kernel digest, board model, current DTB and extlinux selection before writing. It preserves the SD bootloader and DTB. A changed board file requires a fresh flash. Installation writes in place and has no automatic rollback. Keep the known-good SD image available during tests.

Before publishing, run `python3 tests/rgds-ota-test.py`. The image build also runs `verify-ota.py` and the pre-write boot tests. Test a newer Development build on hardware, verify games and saves survive, then check Stable and confirm the same timestamp is not offered again.

## Hardware regression checklist

1. Boot stock Android first. Record model, firmware, battery and charging information, both sticks, speaker output and touch behavior. Power down. Use a spare microSD. If stock Android starts with the test card, decline any format request, power off and check the boot path. Do not modify internal firmware.
2. First boot on battery. Check for the ButterflyOS boot logo, then verify that the welcome Wi-Fi list fits with Refresh, Manual and Back visible and tappable. Check both displays and controls. Enable Wi-Fi and SSH with a private password. Run `ssh root@DEVICE sh < tools/rgds-original/check-device.sh`. Verify SD-backed storage, no eMMC, approximately 3 GB RAM, original board ID, both panel modes, audio and no critical service failures. Power off, remove the card and verify Android still boots.
3. Map both touch controllers using corners and center. Verify D-pad, both sticks, M shortcuts, brightness, audio routing, suspend, resume and Wi-Fi. Verify the battery specification before charging tests. Check for excessive current or heat.
4. Adapt the menu, onboarding, game panel, media player and keyboard to 640 × 480. Use one scale transform for drawing and its inverse for touch. Check text, icon margins and scroll hitboxes. Test BananaDS first, then 3DS graphics handoff, RetroArch, standalone emulators and game exit.
5. Move validated changes into model-specific source build profiles. Audit Android storage handling in the initramfs. Gate OTA on exact board identity and negative cross-install tests. Qualify each optional tool at 640 × 480 before enabling its original RG DS catalog variant. Regression-test the Plus on its own card before merging.
