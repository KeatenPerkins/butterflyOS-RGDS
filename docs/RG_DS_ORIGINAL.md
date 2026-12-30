# Original Anbernic RG DS bring-up

Local branch `bringup/rg-ds` from 4909b2b. Lab 01 is a flash-only hardware test for the original dual-stick RK3568 handheld. Keep its output separate from the RG DS Plus and RG DDS. No public feed or release is configured.

## Build

Use the verified Plus stable 20261227T020153Z flash image and its matching compiled ROCKNIX tree. The script checks the image digest and kernel, compiles the original model DTB, relinks the compact onboarding wizard from the matching EmulationStation build, adapts a private copy of SYSTEM and verifies the result. Run as the build user with a fresh output directory and at least 16 GiB free.

```sh
bash tools/rgds-original/build.sh /path/to/ButterflyOS-RGDS-Plus-20261227T020153Z.img.gz /path/to/build.ROCKNIX-RK3566.aarch64 /path/to/new-lab
```

This reuses the tested boot area, kernel and userland. The pinned kernel has the original Goodix touch, ADC joystick and AW87391 amplifier drivers. The board override disables the eMMC controller in Linux and requests 500 mA charge current pending validation. This does not control early boot firmware or guarantee charger behavior. Keep Android intact. The Plus updater, downloadable variants and second-card formatter are unavailable here.

## Test plan

1. Boot stock Android first. Record model, firmware, battery and charging information, both sticks, speaker output and touch behavior. Power down. Use a spare microSD. If stock Android starts with the test card, decline any format request, power off and check the boot path. Do not modify internal firmware.
2. First boot on battery. Confirm the first-boot wizard, both displays and controls. Enable Wi-Fi and SSH with a private password. Run `ssh root@DEVICE sh < tools/rgds-original/check-device.sh`. Verify SD-backed storage, no eMMC, approximately 3 GB RAM, original board ID, both panel modes, audio and no critical service failures. Power off, remove the card and verify Android still boots.
3. Map both touch controllers using corners and center. Verify D-pad, both sticks, M shortcuts, brightness, audio routing, suspend, resume and Wi-Fi. Verify the battery specification before charging tests. Check for excessive current or heat.
4. Adapt the menu, onboarding, game panel, media player and keyboard to 640 × 480. Use one scale transform for drawing and its inverse for touch. Check text, icon margins and scroll hitboxes. Test BananaDS first, then 3DS graphics handoff, RetroArch, standalone emulators and game exit.
5. Move validated changes into model-specific source build profiles. Audit Android storage handling in the initramfs. Gate OTA on exact board identity and negative cross-install tests. Qualify each optional tool at 640 × 480 before enabling its original RG DS catalog variant. Regression-test the Plus on its own card before merging.
